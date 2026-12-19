"""Offline tests. No printer, network, vendor code or credentials required."""
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

installer=load("installer",ROOT/"install.py")
remote=load("remote",ROOT/"src"/"remote.py")

# Synthetic structural fixtures, not the vendor web page or firmware.
VENDOR_FIXTURE="""<html><body><video id='remoteVideos'></video><script>
var pc=new RTCPeerConnection({});
function requestOffer(xhttp){ xhttp.open('POST', '/call/webrtc_local'); }
pc.ontrack=function(event){ var el=document.getElementById('remoteVideos');
el.srcObject = event.streams[0]; el.autoplay=true; el.controls = true; el.muted = true; };
</script></body></html>"""
WEBCAM_FIXTURE='''import uuid
class WebCam:
    def from_request(self, web_request):
        name = web_request.get_str("name")
        return name
    def as_dict(self):
'''+remote.OLD+"\n"
NGINX_FIXTURE="""http {
    server {
        listen 4408 default_server;
        root /usr/share/fluidd;
        location / { try_files $uri /index.html; }
        location /websocket { proxy_pass http://apiserver/websocket; }
    }
}
"""

class StructuralTests(unittest.TestCase):
    def test_page_and_lang(self):
        addon=(ROOT/"src"/"camera.html").read_text(encoding="utf-8")
        html=installer.build_page(VENDOR_FIXTURE,addon)
        self.assertIn('<video id="remoteVideos" autoplay muted playsinline>',html)
        self.assertIn('el.play().catch(function() {});',html)
        self.assertEqual(html.count('id="recordButton"'),1)
        langs=json.loads(re.search(r"const LANGUAGES = (\{.*?\});\s*const requestedLang",addon,re.S)[1])
        self.assertEqual(set(langs),{"en","ru","es"})
        self.assertEqual(set(langs["en"]),set(langs["es"]))
        self.assertEqual(set(langs["en"]),set(langs["ru"]))
        self.assertNotIn("xhttp.open('POST', '/call/webrtc_local')",html)
        if shutil.which("node"):
            with tempfile.TemporaryDirectory() as tmp:
                for i,js in enumerate(re.findall(r"<script>(.*?)</script>",html,re.S)):
                    f=Path(tmp)/(str(i)+".js"); f.write_text(js,encoding="utf-8")
                    subprocess.run(["node","--check",str(f)],check=True)
    @unittest.skipUnless(shutil.which("node"),"Node.js not installed")
    def test_native_video_delete_ui(self):
        subprocess.run(["node",str(ROOT/"tests"/"test_video_delete.cjs")],check=True)

    def test_video_deletion_fingerprint_gate(self):
        import hashlib
        marker=remote.DELETE_MARKER
        with tempfile.TemporaryDirectory() as tmp:
            web=Path(tmp)/"web-server"; master=Path(tmp)/"master-server"
            web.write_bytes(b"synthetic web"); master.write_bytes(b"synthetic master")
            sigs={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (web,master)}
            with patch.object(remote,"VIDEO_DELETE_SIGNATURES",sigs):
                html,enabled=remote.configure_video_delete(marker)
                self.assertTrue(enabled)
                self.assertIn("const VIDEO_DELETE_VERIFIED = true;",html)
                master.write_bytes(b"unrecognized")
                self.assertEqual(remote.configure_video_delete(marker),(marker,False))
                master.unlink()
                self.assertEqual(remote.configure_video_delete(marker),(marker,False))
                with self.assertRaises(RuntimeError):
                    remote.configure_video_delete("unknown page")

    def test_reject_unrecognized_page(self):
        with self.assertRaises(RuntimeError):
            installer.build_page(VENDOR_FIXTURE.replace("el.controls = true;","el.controls = false;"),"")
    def test_nginx_preserves_other_locations(self):
        result=remote.build_conf(NGINX_FIXTURE)
        self.assertIn("location /websocket",result)
        self.assertIn("location /striark-media/ { return 404; }",result)
        self.assertIn(r"^/striark-media/video/([0-9]+)\.mp4$",result)
        self.assertIn(r"^/striark-media/cover/([0-9]+)\.png$",result)
        self.assertEqual(result,remote.build_conf(result))
        with self.assertRaises(RuntimeError):
            remote.build_conf(result.replace("return 404","return 403"))
        with self.assertRaises(RuntimeError):
            remote.build_conf(NGINX_FIXTURE.replace("4408","8000"))
    def test_moonraker_patch_idempotence(self):
        patch=remote.build_webcam(WEBCAM_FIXTURE)
        compile(patch,"mock_webcam.py","exec")
        self.assertEqual(patch,remote.build_webcam(patch))
        self.assertIn('data.setdefault("enabled", True)',patch)
        with self.assertRaises(RuntimeError):
            remote.build_webcam(WEBCAM_FIXTURE.replace("import uuid","import random"))
    def test_camera_conflict(self):
        with patch.object(remote,"api",return_value={"webcams":[{"name":remote.NAME,"source":"config"}]}):
            with self.assertRaises(RuntimeError): remote.read_camera()
        with patch.object(remote,"api",return_value={"webcams":[{"name":"another camera","source":"database"}]}):
            self.assertIsNone(remote.read_camera())

class LocalCliTests(unittest.TestCase):
    def test_preflight_sends_utf8_python_over_ssh(self):
        argv=["install.py","192.0.2.1","--check","--lang","ru"]
        with patch.object(installer.sys,"argv",argv), \
                patch.object(installer.OPENER,"open") as opener, \
                patch.object(installer.subprocess,"run") as run:
            opener.return_value.__enter__.return_value.read.return_value=VENDOR_FIXTURE.encode("utf-8")
            installer.main()
        args,kwargs=run.call_args
        self.assertEqual(args[0],["ssh","-T","root@192.0.2.1","python3","-"])
        self.assertTrue(kwargs["check"])
        self.assertIsInstance(kwargs["input"],bytes)
        script=kwargs["input"].decode("utf-8")
        self.assertIn("CHECK = True",script)
        self.assertIn("UI_LANG = 'ru'",script)
        self.assertIn("HOST = '192.0.2.1'",script)
        compile(script,"remote_payload.py","exec")

    def test_rollback_needs_no_camera_http_fetch(self):
        argv=["install.py","192.0.2.1","--rollback","synthetic-id"]
        with patch.object(installer.sys,"argv",argv), \
                patch.object(installer.OPENER,"open") as opener, \
                patch.object(installer.subprocess,"run") as run:
            installer.main()
        opener.assert_not_called()
        args,kwargs=run.call_args
        self.assertEqual(args[0],["ssh","-T","root@192.0.2.1","python3","-"])
        self.assertIn("ROLLBACK = 'synthetic-id'",kwargs["input"].decode("utf-8"))
        self.assertIn("HTML = None",kwargs["input"].decode("utf-8"))

    def test_on_printer_preflight_uses_same_payload_without_ssh(self):
        argv=["install.py","192.0.2.1","--on-printer","--check","--lang","ru"]
        with patch.object(installer.sys,"argv",argv), \
                patch.object(installer,"require_on_printer") as guard, \
                patch.object(installer.OPENER,"open") as opener, \
                patch.object(installer.subprocess,"run") as run:
            opener.return_value.__enter__.return_value.read.return_value=VENDOR_FIXTURE.encode("utf-8")
            installer.main()
        guard.assert_called_once_with("192.0.2.1")
        args,kwargs=run.call_args
        self.assertEqual(args[0],[installer.sys.executable,"-"])
        script=kwargs["input"].decode("utf-8")
        self.assertIn("HOST = '192.0.2.1'",script)
        self.assertIn("CHECK = True",script)
        self.assertIn("UI_LANG = 'ru'",script)
        compile(script,"local_payload.py","exec")

    def test_on_printer_rollback_uses_same_payload_without_camera_fetch(self):
        argv=["install.py","192.0.2.1","--on-printer","--rollback","synthetic-id"]
        with patch.object(installer.sys,"argv",argv), \
                patch.object(installer,"require_on_printer") as guard, \
                patch.object(installer.OPENER,"open") as opener, \
                patch.object(installer.subprocess,"run") as run:
            installer.main()
        guard.assert_called_once_with("192.0.2.1")
        opener.assert_not_called()
        args,kwargs=run.call_args
        self.assertEqual(args[0],[installer.sys.executable,"-"])
        self.assertIn("ROLLBACK = 'synthetic-id'",kwargs["input"].decode("utf-8"))

    def test_on_printer_rejects_non_root_without_network(self):
        argv=["install.py","192.0.2.1","--on-printer","--check"]
        with patch.object(installer.sys,"argv",argv), \
                patch.object(installer.sys,"platform","linux"), \
                patch.object(installer.os,"geteuid",return_value=1000,create=True), \
                patch.object(installer.OPENER,"open") as opener, \
                patch.object(installer.subprocess,"run") as run:
            with self.assertRaisesRegex(RuntimeError,"authorized root"):
                installer.main()
        opener.assert_not_called()
        run.assert_not_called()

    def test_on_printer_rejects_missing_volume(self):
        with patch.object(installer.sys,"platform","linux"), \
                patch.object(installer.os,"geteuid",return_value=0,create=True), \
                patch.object(installer.os.path,"ismount",return_value=False), \
                patch.object(installer.socket,"socket") as sock:
            with self.assertRaisesRegex(RuntimeError,"volume"):
                installer.require_on_printer("192.0.2.1")
        sock.assert_not_called()

    def test_on_printer_rejects_loopback_and_nonlocal_addresses(self):
        with patch.object(installer.sys,"platform","linux"), \
                patch.object(installer.os,"geteuid",return_value=0,create=True), \
                patch.object(installer.os.path,"ismount",return_value=True), \
                patch.object(installer.socket,"socket") as sock:
            with self.assertRaisesRegex(RuntimeError,"LAN IPv4"):
                installer.require_on_printer("127.0.0.1")
            sock.assert_not_called()
            sock.return_value.__enter__.return_value.bind.side_effect=OSError("not local")
            with self.assertRaisesRegex(RuntimeError,"must belong"):
                installer.require_on_printer("192.0.2.1")

    def test_on_printer_accepts_local_bind(self):
        with patch.object(installer.sys,"platform","linux"), \
                patch.object(installer.os,"geteuid",return_value=0,create=True), \
                patch.object(installer.os.path,"ismount",return_value=True), \
                patch.object(installer.socket,"socket") as sock:
            installer.require_on_printer("192.0.2.1")
        sock.return_value.__enter__.return_value.bind.assert_called_once_with(("192.0.2.1",0))

class TransactionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        self.backups=root/"backups"
        self.paths={n:root/n for n in ("nginx.conf","webcam.py","striark-camera.html")}
        self.paths["nginx.conf"].write_bytes(NGINX_FIXTURE.encode("utf-8"))
        self.paths["webcam.py"].write_bytes(WEBCAM_FIXTURE.encode("utf-8"))
        self.current_camera=None
        self.before={n:p.read_bytes() if p.exists() else None for n,p in self.paths.items()}
        self.after=dict(self.before)
        self.after["nginx.conf"]=remote.build_conf(NGINX_FIXTURE).encode()
        self.after["webcam.py"]=remote.build_webcam(WEBCAM_FIXTURE).encode()
        self.after["striark-camera.html"]=b"owned camera page"
        self.cam={"name":remote.NAME,"service":"iframe","stream_url":"http://192.0.2.1:4408/striark-camera.html?v=test",
                  "snapshot_url":"http://192.0.2.1:4408/striark-camera.html?v=test"}
        def mock_set(c): self.current_camera=c
        edits=dict(PATHS=self.paths,CONF=self.paths["nginx.conf"],WEBCAM=self.paths["webcam.py"],
                   PAGE=self.paths["striark-camera.html"],BACKUPS=self.backups)
        for attr,val in edits.items():
            p=patch.object(remote,attr,val); p.start(); self.addCleanup(p.stop)
        for attr,kwargs in [("read_camera",{"side_effect":lambda:self.current_camera}),
                            ("set_camera",{"side_effect":mock_set}),
                            ("guard",{}),("stage_nginx",{}),("restart_moonraker",{}),
                            ("reload_nginx",{}),("verify_install",{})]:
            p=patch.object(remote,attr,**kwargs); p.start(); self.addCleanup(p.stop)

    def test_fresh_install_and_rollback(self):
        remote.transaction(self.before,None,self.after,self.cam,True)
        self.assertEqual(remote.snapshot(),self.after)
        self.assertEqual(self.current_camera,self.cam)
        backup=next(self.backups.iterdir())
        manifest,before=remote.read_backup(backup.name)
        self.assertTrue(manifest["complete"])
        self.assertEqual(before,self.before)
        self.assertEqual(remote.hashes(remote.snapshot()),manifest["after"])
        remote.transaction(self.after,self.cam,before,manifest["before_camera"],False)
        self.assertEqual(remote.snapshot(),self.before)
        self.assertIsNone(self.current_camera)

    def test_automatic_restore_on_verification_failure(self):
        remote.verify_install.side_effect=RuntimeError("simulated HTTP failure")
        with self.assertRaises(RuntimeError):
            remote.transaction(self.before,None,self.after,self.cam,True)
        self.assertEqual(remote.snapshot(),self.before)
        self.assertIsNone(self.current_camera)
        manifest=json.loads((next(self.backups.iterdir())/"manifest.json").read_text())
        self.assertFalse(manifest["complete"])

    def test_updates_do_not_restart_unchanged_services(self):
        remote.transaction(self.before,None,self.after,self.cam,True)
        remote.restart_moonraker.reset_mock(); remote.reload_nginx.reset_mock()
        updated=dict(self.after); updated["striark-camera.html"]=b"new layout"
        remote.transaction(self.after,self.cam,updated,self.cam,True)
        remote.restart_moonraker.assert_not_called()
        remote.reload_nginx.assert_not_called()

    def test_previous_beta_backup_compatibility(self):
        remote.transaction(self.before,None,self.after,self.cam,True)
        backup=next(self.backups.iterdir())
        legacy=backup.with_name(backup.name.replace(remote.VERSION,"1.2.0-beta.1"))
        backup.rename(legacy)
        manifest_path=legacy/"manifest.json"
        manifest=json.loads(manifest_path.read_text())
        manifest["version"]="1.2.0-beta.1"
        manifest_path.write_text(json.dumps(manifest))
        remote.read_backup(legacy.name)
        with self.assertRaises(RuntimeError):
            remote.read_backup(legacy.name.replace("beta.1","beta.9"))

    def test_tampered_backup_refused(self):
        remote.transaction(self.before,None,self.after,self.cam,True)
        backup=next(self.backups.iterdir())
        (backup/"nginx.conf").write_text("changed")
        with self.assertRaises(RuntimeError): remote.read_backup(backup.name)
        with self.assertRaises(RuntimeError): remote.read_backup("../elsewhere")

if __name__=="__main__":
    unittest.main()
