"""Local-first native tools shared by Jack and Jill. Python 3.10+; Playwright optional.
Run only at the authorized local executor. This CLI does not grant authority."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
import uuid
from fractions import Fraction
from urllib.parse import urlsplit

VERSION = 1

def digest(data):
    return hashlib.sha256(data).hexdigest()

def record(root, workspace, relative, data):
    """Preserve bytes already read by an authorized structured executor."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    identifier = str(uuid.uuid4())
    entry = root / identifier
    entry.mkdir(mode=0o700)
    meta = dict(version=VERSION, id=identifier, workspace=str(Path(workspace).resolve()),
                path=str(relative), sha256=digest(data), size=len(data),
                captured_unix=int(time.time()), coverage="structured-file-bytes")
    for name, content in [("payload", data), ("record.json", json.dumps(meta).encode())]:
        with (entry / name).open("xb") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
    return meta

def records(root):
    root = Path(root)
    result = []
    if not root.exists():
        return result
    for p in sorted(root.iterdir()):
        if p.is_symlink() or not p.is_dir():
            continue
        try:
            if any((p / n).is_symlink() for n in ("record.json", "payload")):
                raise ValueError("linked recovery record")
            m = json.loads((p / "record.json").read_text(encoding="utf-8"))
            if m["id"] != p.name or m["version"] != VERSION:
                raise ValueError("invalid record")
            data = (p / "payload").read_bytes()
            if len(data) != m["size"] or digest(data) != m["sha256"]:
                raise ValueError("payload integrity mismatch")
            result.append(m)
        except (OSError, ValueError, KeyError) as e:
            result.append({"id": p.name, "status": "unresolved", "error": str(e)})
    return result

def restore(root, identifier, destination):
    """Operator-only restoration to an explicit NEW path, never overwrite."""
    if str(uuid.UUID(identifier)) != identifier:
        raise ValueError("invalid recovery id")
    root = Path(root)
    entry = root / identifier
    if entry.is_symlink() or any((entry / n).is_symlink() for n in ("record.json", "payload")):
        raise ValueError("linked recovery record")
    m = json.loads((entry / "record.json").read_text(encoding="utf-8"))
    data = (entry / "payload").read_bytes()
    if m["id"] != identifier or m["version"] != VERSION or digest(data) != m["sha256"] or len(data) != m["size"]:
        raise ValueError("recovery integrity mismatch")
    dest = Path(destination)
    # The operator supplies the destination. Refuse existing files (including symlinks).
    # Use same-directory staging and atomic hard link so a partial file never appears.
    tmp = dest.parent / (".native-restore-" + str(uuid.uuid4()))
    try:
        with tmp.open("xb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, dest)
    finally:
        if tmp.exists():
            tmp.unlink()
    return {"path": str(dest), "sha256": m["sha256"], "size": len(data)}

def calculate(op, a, b):
    if not all(re.fullmatch(r"[+-]?\d+(?:/\d+|\.\d+)?", x) and len(x) <= 1000 for x in (a,b)):
        raise ValueError("expected decimal, integer or fraction")
    x, y = Fraction(a), Fraction(b)
    operations = {"add": lambda:x+y, "subtract":lambda:x-y, "multiply":lambda:x*y, "divide":lambda:x/y}
    return {"exact": True, "value":str(operations[op]())}

def screenshot(source, workspace, output, width, height):
    # Active rendering is NOT a read-only security boundary. Caller must authorize
    # unrestricted browser execution. Never use user profiles or disable sandbox.
    from playwright.sync_api import sync_playwright
    workspace = Path(workspace).resolve(strict=True)
    output = Path(output)
    if output.exists() or output.suffix.lower() != ".png":
        raise ValueError("output must be a new PNG path")
    if not 1 <= width <= 4096 or not 1 <= height <= 4096:
        raise ValueError("viewport exceeds supported 1–4096 dimensions")
    parsed = urlsplit(source)
    if parsed.scheme in ("http", "https"):
        if parsed.hostname not in ("localhost", "127.0.0.1", "::1") or parsed.username or parsed.password:
            raise ValueError("only local development URLs are supported")
        url = source
    else:
        path = (workspace / source).resolve(strict=True)
        if not path.is_relative_to(workspace) or not path.is_file():
            raise ValueError("source must be an existing workspace file")
        url = path.as_uri()
    with sync_playwright() as pw:
        # Resolve once at the provider boundary, never ask the model to search.
        bundled = Path(pw.chromium.executable_path)
        executable = str(bundled) if bundled.is_file() else None
        if not executable:
            executable = next((p for name in ("chromium","chromium-browser","google-chrome","msedge") if (p:=shutil.which(name))), None)
        if not executable and os.name=="nt":
            candidates = [Path(base)/suffix for base in (os.environ.get("PROGRAMFILES"),os.environ.get("PROGRAMFILES(X86)"),os.environ.get("LOCALAPPDATA")) if base for suffix in ("Microsoft/Edge/Application/msedge.exe","Google/Chrome/Application/chrome.exe")]
            executable = next((str(p) for p in candidates if p.is_file()),None)
        # No retries with weakened security. If no browser is found, Playwright
        # emits its standard actionable missing-install diagnostic.
        options = {"executable_path":executable} if executable else {}
        browser = pw.chromium.launch(chromium_sandbox=True, **options)
        try:
            context = browser.new_context(viewport={"width":width, "height":height}, service_workers="block")
            # Reduce accidental HTTP access; this is not OS-level containment.
            def route(r):
                u = urlsplit(r.request.url)
                if u.scheme in ("http","https") and u.hostname not in ("localhost","127.0.0.1","::1"):
                    r.abort()
                else:
                    r.continue_()
            context.route("**/*", route)
            page = context.new_page()
            page.goto(url, wait_until="load", timeout=30000)
            page.evaluate("document.fonts.ready")
            data = page.screenshot(type="png", timeout=30000, animations="allow")
        finally:
            browser.close()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or len(data)<24:
        raise ValueError("capture did not return PNG")
    actual_width = int.from_bytes(data[16:20],"big")
    actual_height = int.from_bytes(data[20:24],"big")
    with output.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    return {"path":str(output),"sha256":digest(data),"width":actual_width,"height":actual_height,
            "provider":"playwright/chromium","browser":executable or "playwright default","readiness":"load and fonts.ready","format":"png"}

def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action",required=True)
    p=sub.add_parser("math");p.add_argument("op",choices=["add","subtract","multiply","divide"]);p.add_argument("a");p.add_argument("b")
    p=sub.add_parser("screenshot");p.add_argument("--source",required=True);p.add_argument("--workspace",required=True);p.add_argument("--output",required=True);p.add_argument("--width",type=int,default=1280);p.add_argument("--height",type=int,default=900)
    p=sub.add_parser("temp");p.add_argument("root")
    p=sub.add_parser("image-info");p.add_argument("path")
    p=sub.add_parser("recycle-list");p.add_argument("root")
    p=sub.add_parser("recycle-restore");p.add_argument("root");p.add_argument("id");p.add_argument("destination")
    p=sub.add_parser("recycle-capture");p.add_argument("root");p.add_argument("workspace");p.add_argument("path")
    a=parser.parse_args(argv)
    try:
        if a.action=="math": result=calculate(a.op,a.a,a.b)
        elif a.action=="screenshot": result=screenshot(a.source,a.workspace,a.output,a.width,a.height)
        elif a.action=="temp":
            root=Path(a.root).resolve()
            root.mkdir(parents=True,exist_ok=True,mode=0o700)
            path=root/str(uuid.uuid4())
            path.mkdir(mode=0o700)
            result={"path":str(path),"lifetime":"operator-managed"}
        elif a.action=="image-info":
            data=Path(a.path).read_bytes()
            if len(data)<33 or data[:8]!=b"\x89PNG\r\n\x1a\n" or data[12:16]!=b"IHDR" or data[8:12]!=b"\x00\x00\x00\x0d":
                raise ValueError("only PNG header metadata supported")
            result={"format":"png","width":int.from_bytes(data[16:20],"big"),"height":int.from_bytes(data[20:24],"big"),"size":len(data),"sha256":digest(data),"validation":"header only; not decoded"}
        elif a.action=="recycle-list": result=records(a.root)
        elif a.action=="recycle-restore": result=restore(a.root,a.id,a.destination)
        else:
            root=Path(a.workspace).resolve(strict=True)
            p=root/a.path
            # Operator-only baseline capture of a specific file, not arbitrary shell interception.
            if Path(a.path).is_absolute() or ".." in Path(a.path).parts or any(x.is_symlink() for x in [p,*p.parents] if x!=root and x.is_relative_to(root)) or not p.is_file() or not p.resolve().is_relative_to(root):
                raise ValueError("expected regular workspace file")
            data=p.read_bytes()
            if p.read_bytes()!=data: raise ValueError("file changed during capture")
            result=record(a.root,root,a.path,data)
        print(json.dumps({"version":VERSION,"status":"completed","result":result},ensure_ascii=False))
        return 0
    except Exception as e:
        print(json.dumps({"version":VERSION,"status":"failed","error":str(e),"hint":"For screenshot, install Playwright and its Chromium browser explicitly; sandbox failures are not bypassed." if a.action=="screenshot" else None}))
        return 1

if __name__=="__main__":
    sys.exit(main())
