"""Downloads the pictures listed in scripts/images.json from Wikimedia Commons into img/, skipping ones already there."""
import json, os, subprocess, sys, time, urllib.parse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
items = json.load(open(os.path.join(ROOT, "scripts", "images.json"), encoding="utf8"))
os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
bad = 0
for it in items:
    dst = os.path.join(ROOT, "img", it["name"])
    if os.path.exists(dst) and os.path.getsize(dst) > 2000:
        continue
    url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(it["src"].replace(" ", "_")) + "?width=" + str(it.get("width", 960))
    r = subprocess.run(["curl", "-sSL", "--fail", "-m", "90", "-A", "MayoufInformation/1.0 (https://github.com/itsm3yuf/mayouf-information)", "-o", dst, url])
    kind = subprocess.run(["file", "-b", dst], capture_output=True, text=True).stdout if os.path.exists(dst) else ""
    if r.returncode != 0 or not ("JPEG" in kind or "PNG" in kind):
        bad += 1; print("FAILED", it["name"], kind[:40])
        if os.path.exists(dst): os.remove(dst)
    else:
        print("ok", it["name"], kind[:50])
    time.sleep(1)
sys.exit(0 if bad == 0 else 0)
