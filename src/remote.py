"""Remote installer, executed on an explicitly selected printer over SSH.
Only the operator's installed files are patched, no vendor firmware is distributed.
The wrapper supplies HOST, HTML, CHECK, ROLLBACK, UI_LANG.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "1.2.0-beta.3"
NAME = "SPARKX i7 Camera"
# Reviewed local firmware fingerprints, not firmware or private printer data.
VIDEO_DELETE_SIGNATURES = {
    Path("/usr/bin/web-server"): "27dc21dee771a55c153329efb8ed78165ed63c430f1abad4ae4aa7b8f37ef056",
    Path("/usr/bin/master-server"): "289a31c0d36c1fdaf2203c09ebfe2cbed21300f4eb4fd0f76fea7333ead3b572",
}
DELETE_MARKER = "const VIDEO_DELETE_VERIFIED = false;"

def configure_video_delete(html):
    if html.count(DELETE_MARKER) != 1:
        raise RuntimeError("Expected exactly one video deletion safety marker.")
    try:
        enabled = all(hashlib.sha256(path.read_bytes()).hexdigest() == expected
                      for path, expected in VIDEO_DELETE_SIGNATURES.items())
    except OSError:
        enabled = False
    if enabled:
        html = html.replace(DELETE_MARKER, "const VIDEO_DELETE_VERIFIED = true;")
    return html, enabled

CONF = Path("/etc/nginx/nginx.conf")
WEBCAM = Path("/usr/share/moonraker/components/webcam.py")
PAGE = Path("/usr/share/fluidd/striark-camera.html")
MEDIA = Path("/mnt/UDISK/creality/userdata/delay_image")
DATA = MEDIA.parent
BACKUPS = Path("/mnt/UDISK/striark-backup")
NGINX = "/usr/sbin/nginx"
MOONRAKER = "/etc/init.d/moonraker"
PATHS = {"nginx.conf": CONF, "webcam.py": WEBCAM, "striark-camera.html": PAGE}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

OLD = '        return {k: v for k, v in self.__dict__.items() if k[0] != "_"}'
NEW = '        data = {k: v for k, v in self.__dict__.items() if k[0] != "_"}\n        data.setdefault("enabled", True)\n        data.setdefault("aspect_ratio", "16:9")\n        data.setdefault("icon", "mdiWebcam")\n        data.setdefault("target_fps_idle", 5)\n        data.setdefault("extra_data", {})\n        data.setdefault("uid", str(uuid.uuid5(uuid.NAMESPACE_URL, self.name)))\n        return data'

BEGIN = '# BEGIN STRIARK CAMERA MEDIA v1.1'
END = '# END STRIARK CAMERA MEDIA v1.1'
ROUTES = r"""
        # BEGIN STRIARK CAMERA MEDIA v1.1
        location ~ ^/striark-media/video/([0-9]+)\.mp4$ {
            alias /mnt/UDISK/creality/userdata/delay_image/video/$1.mp4;
            types { video/mp4 mp4; }
            default_type video/mp4;
            limit_except GET { deny all; }
            add_header X-Content-Type-Options nosniff;
        }
        location ~ ^/striark-media/cover/([0-9]+)\.png$ {
            alias /mnt/UDISK/creality/userdata/delay_image/cover/$1.png;
            types { image/png png; }
            default_type image/png;
            limit_except GET { deny all; }
            add_header X-Content-Type-Options nosniff;
        }
        location /striark-media/ { return 404; }
        # END STRIARK CAMERA MEDIA v1.1
"""

def request(port, endpoint, payload=None, method=None, headers=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request("http://"+HOST+":"+str(port)+endpoint,
        data=data, method=method, headers=headers or {"Content-Type":"application/json"})
    return OPENER.open(req, timeout=6)

def api(endpoint, payload=None, method=None):
    with request(7125, endpoint, payload, method) as response:
        result = json.load(response)
    if "result" not in result or "error" in result:
        raise RuntimeError("Moonraker API did not return a result.")
    return result["result"]

def read_camera():
    matches = [c for c in api("/server/webcams/list")["webcams"] if c.get("name")==NAME]
    if len(matches)>1:
        raise RuntimeError("Multiple camera entries with the STRIARK name; refusing to modify them.")
    if not matches:
        return None
    c=matches[0]
    if (c.get("source")!="database" or c.get("service")!="iframe"
            or urllib.parse.urlsplit(c.get("stream_url","")).path!="/striark-camera.html"):
        raise RuntimeError("Camera name conflicts with an unrelated entry; no changes.")
    return c

def settings(c):
    if c is None: return None
    keys=("name","service","stream_url","snapshot_url","location","target_fps",
          "flip_horizontal","flip_vertical","rotation")
    return {k:c[k] for k in keys if k in c}

def desired_camera(previous):
    c=settings(previous) if previous is not None else dict(
        name=NAME,service="iframe",location="printer",target_fps=15,
        flip_horizontal=False,flip_vertical=False,rotation=0)
    query={"v":VERSION}
    if UI_LANG!="auto": query["lang"]=UI_LANG
    url="http://"+HOST+":4408/striark-camera.html?"+urllib.parse.urlencode(query)
    c.update(stream_url=url,snapshot_url=url)
    return c

def camera_matches(actual, expected):
    if expected is None: return actual is None
    return actual is not None and all(actual.get(k)==v for k,v in expected.items())

def set_camera(expected):
    actual=read_camera()
    if camera_matches(actual,expected): return
    if expected is None:
        if actual is not None:
            # JSON DELETE body preserves names literally; only our own validated entry is removed.
            api("/server/webcams/item",{"name":NAME},method="DELETE")
    else:
        if expected.get("name")!=NAME:
            raise RuntimeError("Unexpected backup camera name.")
        api("/server/webcams/item",expected)
    if not camera_matches(read_camera(),expected):
        raise RuntimeError("Camera registration could not be verified.")

def guard():
    st=api("/printer/objects/query?print_stats&idle_timeout&virtual_sdcard")["status"]
    if (st["print_stats"]["state"].lower() not in ("standby","complete","cancelled")
            or st["idle_timeout"]["state"].lower()=="printing"
            or st["virtual_sdcard"]["is_active"]):
        raise RuntimeError("Printer busy. Wait until idle, and do not start a print during installation.")
    si=api("/server/info")
    if si.get("klippy_state")!="ready" or not si.get("klippy_connected"):
        raise RuntimeError("Klipper is not ready.")

def build_conf(original):
    if BEGIN in original or END in original:
        if original.count(ROUTES.strip())==1 and original.count(BEGIN)==1 and original.count(END)==1:
            return original
        raise RuntimeError("Existing STRIARK routes differ; refusing to overwrite.")
    if "/striark-media/" in original:
        raise RuntimeError("Unrecognized media route already exists.")
    matches=list(re.finditer(r"(?m)^[ \t]*listen[ \t]+4408[ \t]+default_server[ \t]*;[ \t]*(?:#[^\r\n]*)?$",original))
    if len(matches)!=1:
        raise RuntimeError("Unexpected nginx 4408 listen directive.")
    pos=matches[0].end()
    return original[:pos]+"\n"+ROUTES+original[pos:]

def build_webcam(original):
    if NEW in original and original.count(NEW)==1:
        return original
    if ("class WebCam:" in original and "import uuid" in original
            and 'name = web_request.get_str("name")' in original
            and "self.enabled:" not in original and "self.aspect_ratio:" not in original
            and original.count(OLD)==1):
        return original.replace(OLD,NEW,1)
    raise RuntimeError("Unknown Moonraker webcam implementation. No patch applied.")

def snapshot():
    return {name:path.read_bytes() if path.is_file() else None for name,path in PATHS.items()}

def digest(data):
    return None if data is None else hashlib.sha256(data).hexdigest()

def hashes(data):
    return {name:digest(value) for name,value in data.items()}

def atomic(path, content):
    if content is None:
        if path.exists(): path.unlink()
        return
    mode=path.stat().st_mode & 0o777 if path.exists() else 0o644
    fd,name=tempfile.mkstemp(prefix="."+path.name+".striark-",dir=str(path.parent))
    tmp=Path(name)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(content); f.flush(); os.fsync(f.fileno())
        os.chmod(tmp,mode)
        os.replace(str(tmp),str(path))
    finally:
        if tmp.exists(): tmp.unlink()

def nginx_test(conf):
    subprocess.run([NGINX,"-t","-c",str(conf)],check=True,timeout=12)

def stage_nginx(data):
    fd,name=tempfile.mkstemp(prefix=".striark-nginx-check-",dir=str(CONF.parent))
    try:
        with os.fdopen(fd,"wb") as f: f.write(data)
        nginx_test(Path(name))
    finally:
        os.unlink(name)

def reload_nginx():
    nginx_test(CONF)
    subprocess.run([NGINX,"-s","reload","-c",str(CONF)],check=True,timeout=12)
    time.sleep(1)

def restart_moonraker():
    subprocess.run([MOONRAKER,"restart"],check=True,timeout=30)
    for _ in range(30):
        try:
            info=api("/server/info")
            if info.get("klippy_state")=="ready" and info.get("klippy_connected"):
                return
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("Moonraker did not return ready after restart.")

def media_verify():
    for kind,suffix,mime in (("video",".mp4","video/mp4"),("cover",".png","image/png")):
        directory=MEDIA/kind
        samples=sorted(p for p in directory.iterdir()
            if p.is_file() and re.fullmatch(r"[0-9]+"+re.escape(suffix),p.name) and p.stat().st_size>0) if directory.is_dir() else []
        if not samples:
            print("No saved "+kind+" samples yet; playback requires a completed recording.",flush=True)
            continue
        sample=samples[-1]
        endpoint="/striark-media/"+kind+"/"+sample.name
        with request(4408,endpoint,method="HEAD") as resp:
            if (resp.status!=200 or resp.headers.get_content_type()!=mime
                    or int(resp.headers["Content-Length"])!=sample.stat().st_size):
                raise RuntimeError("Media HEAD check failed for "+kind)
        if kind=="video" and sample.stat().st_size>=32:
            with request(4408,endpoint,headers={"Range":"bytes=0-31"}) as resp:
                if resp.status!=206 or len(resp.read(33))!=32:
                    raise RuntimeError("HTTP Range seek check failed.")
        print("Verified "+kind+" HTTP route.",flush=True)
    try:
        with request(4408,"/striark-media/delay_image_info.json") as rsp:
            raise RuntimeError("Unexpected media path returned HTTP "+str(rsp.status))
    except urllib.error.HTTPError as e:
        if e.code!=404: raise RuntimeError("Unexpected blocked media response "+str(e.code))

def verify_install(target, cam):
    with request(4408,urllib.parse.urlsplit(cam["stream_url"]).path+"?"+urllib.parse.urlsplit(cam["stream_url"]).query) as resp:
        if resp.status!=200 or resp.read()!=target["striark-camera.html"]:
            raise RuntimeError("Updated camera page not served byte-for-byte.")
    media_verify()
    actual=read_camera()
    if not camera_matches(actual,cam) or not actual.get("enabled") or not actual.get("uid") or not actual.get("aspect_ratio"):
        raise RuntimeError("Missing webcam compatibility fields or registration.")

def apply(target, cam):
    current=snapshot()
    change_conf=current["nginx.conf"]!=target["nginx.conf"]
    change_webcam=current["webcam.py"]!=target["webcam.py"]
    # Remove a newly created camera before reverting to the legacy webcam implementation.
    if cam is None: set_camera(None)
    for name,path in PATHS.items():
        if current[name]!=target[name]: atomic(path,target[name])
    if change_webcam: restart_moonraker()
    if change_conf: reload_nginx()
    if cam is not None: set_camera(cam)
    print("Moonraker restarted:",change_webcam,"| nginx reloaded:",change_conf,flush=True)

def save_backup(before, before_cam, after, after_cam):
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    backup=BACKUPS/("camera-"+VERSION+"-"+stamp)
    backup.mkdir(parents=True,mode=0o700,exist_ok=False)
    for name,content in before.items():
        if content is not None:
            (backup/name).write_bytes(content)
    manifest={"format":1,"version":VERSION,"complete":False,
              "before":hashes(before),"after":hashes(after),
              "before_camera":before_cam,"after_camera":after_cam}
    atomic(backup/"manifest.json",json.dumps(manifest,indent=2).encode())
    print("Backup:",backup,flush=True)
    return backup,manifest

def transaction(before,before_cam,after,after_cam,verify):
    if before==after and camera_matches(read_camera(),after_cam):
        if verify: verify_install(after,after_cam)
        print("Already in the requested state; no changes.",flush=True)
        return
    if after["nginx.conf"]!=before["nginx.conf"]: stage_nginx(after["nginx.conf"])
    if after["webcam.py"]!=before["webcam.py"]: compile(after["webcam.py"],str(WEBCAM),"exec")
    guard()
    backup,manifest=save_backup(before,before_cam,after,after_cam)
    try:
        apply(after,after_cam)
        if verify: verify_install(after,after_cam)
        if hashes(snapshot())!=manifest["after"] or not camera_matches(read_camera(),after_cam):
            raise RuntimeError("Installed state did not verify.")
        # A successful transaction can subsequently be rolled back if still unchanged.
        manifest["complete"]=True
        atomic(backup/"manifest.json",json.dumps(manifest,indent=2).encode())
    except (Exception,KeyboardInterrupt):
        print("Transaction failed; restoring previous state.",flush=True)
        try:
            apply(before,before_cam)
            if hashes(snapshot())!=manifest["before"] or not camera_matches(read_camera(),before_cam):
                raise RuntimeError("Restored state did not verify.")
            print("Previous state restored.",flush=True)
        except Exception as restore_error:
            print("RESTORE NEEDS ATTENTION:",restore_error,"Backup:",backup,flush=True)
        raise
    print("Rollback ID:",backup.name,flush=True)

def read_backup(name):
    if not re.fullmatch(r"camera-1\.2\.0-beta\.[123]-[0-9]{8}-[0-9]{6}-[0-9]{6}",name):
        raise RuntimeError("Provide an exact v1.2 backup ID, not a path.")
    directory=BACKUPS/name
    # Never follow a backup directory outside the backup root.
    if directory.is_symlink() or directory.parent.resolve()!=BACKUPS.resolve():
        raise RuntimeError("Unexpected backup path.")
    manifest=json.loads((directory/"manifest.json").read_text())
    if manifest.get("format")!=1 or manifest.get("complete") is not True:
        raise RuntimeError("Not a completed compatible backup.")
    if set(manifest["before"])!=set(PATHS) or set(manifest["after"])!=set(PATHS):
        raise RuntimeError("Unexpected manifest entries.")
    before={}
    for name,d in manifest["before"].items():
        p=directory/name
        if p.is_symlink(): raise RuntimeError("Backup may not contain symlinks.")
        before[name]=None if d is None else p.read_bytes()
    if hashes(before)!=manifest["before"] or before["nginx.conf"] is None or before["webcam.py"] is None:
        raise RuntimeError("Backup integrity check failed.")
    for key in ("before_camera","after_camera"):
        c=manifest[key]
        if c is not None and (c.get("name")!=NAME or c.get("service")!="iframe"
                or urllib.parse.urlsplit(c.get("stream_url","")).path!="/striark-camera.html"):
            raise RuntimeError("Unexpected camera in manifest.")
    return manifest,before

def main():
    if not all(p.is_file() for p in (CONF,WEBCAM,Path(NGINX),Path(MOONRAKER))) or not PAGE.parent.is_dir():
        raise RuntimeError("Unknown printer layout. No changes.")
    if not DATA.is_dir() or not os.path.ismount("/mnt/UDISK"):
        raise RuntimeError("Creality data/backup volume not available.")
    if PAGE.is_symlink() or CONF.is_symlink() or WEBCAM.is_symlink():
        raise RuntimeError("Unrecognized symlink layout.")
    before=snapshot(); before_entry=read_camera(); before_cam=settings(before_entry)
    nginx_test(CONF)
    if ROLLBACK:
        manifest,after=read_backup(ROLLBACK)
        if hashes(before)!=manifest["after"] or not camera_matches(before_entry,manifest["after_camera"]):
            raise RuntimeError("Current files or camera differ from the completed backup state. Manual review required.")
        guard()
        transaction(before,before_cam,after,manifest["before_camera"],False)
        print("Rollback completed.",flush=True)
        return
    # Refuse to overwrite an unknown page at the reserved project path.
    if before["striark-camera.html"] is not None and b'id="lightButton"' not in before["striark-camera.html"]:
        raise RuntimeError("Unknown page at reserved STRIARK URL; no changes.")
    after=dict(before)
    after["nginx.conf"]=build_conf(before["nginx.conf"].decode("utf-8")).encode()
    after["webcam.py"]=build_webcam(before["webcam.py"].decode("utf-8")).encode()
    compile(after["webcam.py"],str(WEBCAM),"exec")
    html, delete_enabled=configure_video_delete(HTML)
    after["striark-camera.html"]=html.encode("utf-8")
    print("Native video deletion:", "enabled (reviewed binaries)" if delete_enabled else "disabled (unrecognized binaries)", flush=True)
    after_cam=desired_camera(before_entry)
    print("Known firmware layout and camera signatures verified.",flush=True)
    print("Known hardware test: SPARKX i7 firmware 1.1.5.10 (earlier v1.1.1). Other firmware unverified.",flush=True)
    print("Changes:",
          "Moonraker patch:",before["webcam.py"]!=after["webcam.py"],
          "| nginx routes:",before["nginx.conf"]!=after["nginx.conf"],
          "| camera HTML:",before["striark-camera.html"]!=after["striark-camera.html"],
          "| camera registration:",not camera_matches(before_entry,after_cam),flush=True)
    if CHECK:
        print("CHECK ONLY: no printer configuration or camera settings modified.",flush=True)
        return
    guard()
    transaction(before,before_cam,after,after_cam,True)
    print("STRIARK Camera "+VERSION+" registered:",after_cam["stream_url"],flush=True)
    print("Refresh Fluidd or OrcaSlicer. Verify live video, controls and playback manually.",flush=True)

if __name__=="__main__":
    main()
