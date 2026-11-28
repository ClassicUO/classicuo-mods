#!/usr/bin/env python3
"""Mirror every mods/*.json zip into site/ for GitHub Pages, which serves files with CORS headers.

usage: build_pages.py <pages base url>
Writes site/mods/<name>/<version>/<zip> and site/index.json (index.json plus a "mirror" URL per entry).
"""
import glob, hashlib, json, os, sys, urllib.request

base = sys.argv[1].rstrip("/")
entries = sorted((json.load(open(p)) for p in glob.glob("mods/*.json")), key=lambda e: e["name"])
for e in entries:
    rel = f"mods/{e['name']}/{e['version']}/{os.path.basename(e['download'])}"
    data = urllib.request.urlopen(e["download"]).read()
    got = hashlib.sha256(data).hexdigest()
    if got != e["sha256"]:
        sys.exit(f"{e['name']} {e['version']}: sha256 {got} != registry {e['sha256']}")
    os.makedirs(os.path.dirname(f"site/{rel}"), exist_ok=True)
    open(f"site/{rel}", "wb").write(data)
    e["mirror"] = f"{base}/{rel}"
    print(f"{e['name']} {e['version']}: {len(data)} bytes")
json.dump({"mods": entries}, open("site/index.json", "w"), indent=2)
