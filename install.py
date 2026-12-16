#!/usr/bin/env python3
"""STRIARK Camera for SPARKX i7. Run locally on macOS, Linux or Windows using Python 3 and OpenSSH."""
import argparse
import ipaddress
from pathlib import Path
import re
import subprocess
import sys
import urllib.request

VERSION = "1.2.0-beta.1"
ROOT=Path(__file__).resolve().parent
OPENER=urllib.request.build_opener(urllib.request.ProxyHandler({}))

def build_page(original, addon):
    old_call="xhttp.open('POST', '/call/webrtc_local');"
    local_call="xhttp.open('POST', 'http://' + window.location.hostname + ':8000/call/webrtc_local');"
    markers=(old_call,"</body>","el.srcObject = event.streams[0];","el.controls = true;","el.muted = true;")
    for marker in markers:
        if original.count(marker)!=1:
            raise RuntimeError("Vendor camera page signature not recognized: "+marker)
    if "RTCPeerConnection" not in original:
        raise RuntimeError("Unsupported camera transport.")
    pattern=r"<video\b[^>]*\bid\s*=\s*(['\"])remoteVideos\1[^>]*>"
    if len(re.findall(pattern,original,flags=re.IGNORECASE))!=1:
        raise RuntimeError("Unexpected vendor video element.")
    page=re.sub(pattern,'<video id="remoteVideos" autoplay muted playsinline>',original,count=1,flags=re.IGNORECASE)
    return (page.replace(old_call,local_call,1)
        .replace("el.srcObject = event.streams[0];","el.muted = true; el.playsInline = true; el.srcObject = event.streams[0];",1)
        .replace("el.controls = true;","el.controls = false; el.play().catch(function() {});",1)
        .replace("</body>",addon+"\n</body>",1))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ip",help="IPv4 address of your printer (required)")
    parser.add_argument("--lang",choices=("auto","en","ru","es"),default="auto",help="UI language; auto uses browser language.")
    actions=parser.add_mutually_exclusive_group()
    actions.add_argument("--check",action="store_true",help="Read-only signatures/layout check.")
    actions.add_argument("--rollback",metavar="BACKUP_ID",help="Restore a completed v1.2 transaction; refuses changed files.")
    args=parser.parse_args()
    host=str(ipaddress.IPv4Address(args.ip))
    if ipaddress.IPv4Address(host).is_unspecified or ipaddress.IPv4Address(host).is_multicast:
        raise RuntimeError("Use the printer's IPv4 address.")
    print("STRIARK Camera "+VERSION+" — "+host,flush=True)
    html=None
    if not args.rollback:
        addon=(ROOT/"src"/"camera.html").read_text(encoding="utf-8")
        with OPENER.open("http://"+host+":8000/",timeout=8) as response:
            html=build_page(response.read().decode("utf-8"),addon)
    remote=(ROOT/"src"/"remote.py").read_text(encoding="utf-8")
    bindings="\n".join(k+" = "+repr(v) for k,v in dict(HOST=host,HTML=html,
        CHECK=args.check,ROLLBACK=args.rollback,UI_LANG=args.lang).items())
    subprocess.run(["ssh","-T","root@"+host,"python3","-"],
        input=(bindings+"\n"+remote).encode("utf-8"),check=True)

if __name__=="__main__":
    try: main()
    except (Exception,KeyboardInterrupt) as e:
        print("STOP:",e,file=sys.stderr)
        sys.exit(1)
