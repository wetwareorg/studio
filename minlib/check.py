"""Checks for minlib. Standard library; the render check needs Chrome (google-chrome) and skips without it.

1. Every MinSet element named in wetwareorg/research bio-interface-minlib (MINSET below) is defined in minlib.js.
2. No file loads anything from another origin (Discord Activities and sandboxed iframes block it).
3. Data never reaches innerHTML/outerHTML/insertAdjacentHTML/document.write (text only).
4. The demo renders every element with content in headless Chrome. Without Chrome the check fails unless --allow-skip-render is passed.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MINSET = ["record", "timeline", "panel", "range", "forecast", "scale", "disclose", "consent"]
fails = []
js = (HERE / "minlib.js").read_text(encoding="utf-8")
for name in MINSET:
    if f"'bio-{name}':" not in js:
        fails.append(f"bio-{name} not defined")
for f in ["minlib.js", "minlib.css", "demo.html"]:
    text = (HERE / f).read_text(encoding="utf-8")
    for url in re.findall(r"""(?:src|href|url\(|import\s*\(?|from)\s*=?\s*["']?(https?:)?//[^\s"')]+""", text):
        fails.append(f"{f}: external load")
    if re.search(r"https?://", re.sub(r"<!--.*?-->|(?<!:)//[^\n]*|/\*.*?\*/", "", text, flags=re.S)):
        fails.append(f"{f}: absolute URL")
if re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", js):
    fails.append("minlib.js writes HTML")
chrome = shutil.which("google-chrome") or shutil.which("chromium")
if chrome:
    dom = subprocess.run([chrome, "--headless=new", "--no-sandbox", "--allow-file-access-from-files", "--virtual-time-budget=3000",
                          "--dump-dom", (HERE / "demo.html").as_uri()], capture_output=True, text=True, timeout=60).stdout
    for name in MINSET:
        m = re.search(rf"<bio-{name}[^>]*>(.*?)</bio-{name}>", dom, re.S)
        if not m or "<div" not in m.group(1) and "<ol" not in m.group(1) and "<nav" not in m.group(1):
            fails.append(f"bio-{name} did not render")
    for want in ["unsourced", "outside own baseline", "no data", "model output", "Research and education only"]:
        if want not in dom:
            fails.append(f"demo missing {want!r}")
elif "--allow-skip-render" in sys.argv:
    print("skip: no Chrome for the render check (--allow-skip-render)")
else:
    fails.append("no Chrome: render check not run (pass --allow-skip-render to skip)")
print("\n".join(fails) or f"ok: {len(MINSET)} elements")
sys.exit(1 if fails else 0)
