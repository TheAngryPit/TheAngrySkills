import hashlib
import sys
from pathlib import Path

build = Path(sys.argv[1])
wasm = (build / "ui.wasm").read_bytes()
if not wasm.startswith(b"\0asm"):
    raise ValueError("Missing WebAssembly module")
code = (build / "web.js").read_text(encoding="utf-8")
if any(path in code for path in (str(build), "/private/var/", "/Users/", "/Volumes/")):
    raise ValueError("Unexpected local path in bundle")
code = code.replace("</script", r"<\/script")
html = Path("view.html").read_text(encoding="utf-8").replace("__APP__", code)
license_text = (build / "source/LICENSE").read_text(encoding="utf-8")
html += f"\n<!-- Blood UI Web 0.0.26. WASM SHA-256 {hashlib.sha256(wasm).hexdigest()}\n{license_text} -->\n"
for marker in ("WASM64", "DATA64", "PLAIN64", "REVISION64"):
    if html.count(marker) != 1:
        raise ValueError(marker)
target = Path("../../skills/core/aegis-html-ledger/scripts")
(target / "ledger.wasm").write_bytes(wasm)
(target / "web.html").write_bytes(html.encode())
