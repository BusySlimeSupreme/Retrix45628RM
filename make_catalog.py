#!/usr/bin/env python3
# Reads every .rak in this folder and writes catalog.txt, index.txt and the store icons.
import glob, os, re, zipfile
CATS = {}
if os.path.exists("categories.txt"):
    for l in open("categories.txt", encoding="utf-8"):
        if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); CATS[k.strip()] = v.strip()
def clean(s, n): return s.replace("|", "/").strip()[:n]
old = [l.split("|")[0] for l in open("catalog.txt", encoding="utf-8")] if os.path.exists("catalog.txt") else []
rows = []
for f in sorted(glob.glob("*.rak")):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", f):
        print("skipped (rename it, no spaces or symbols):", f); continue
    try:
        z = zipfile.ZipFile(f)
        text = z.read("manifest.txt").decode("utf-8")
        m = dict(l.split("=", 1) for l in text.splitlines() if "=" in l and not l.startswith("#"))
        m = {k.strip(): v.strip() for k, v in m.items()}
        if m.get("kind") == "settings": continue
        cat = CATS.get(m["id"]) or m.get("category") or "Apps"
        rows.append("|".join([f, m["id"], clean(m.get("name", f[:-4]), 40), clean(m.get("version", "1.0"), 15),
                              str(os.path.getsize(f)), clean(cat, 11), clean(m.get("desc", ""), 150)]))
        if "icon.png" in z.namelist():
            open(f[:-4] + ".png", "wb").write(z.read("icon.png"))
    except Exception as e:
        print("skipped (broken package):", f, e)
for f in old:
    png = os.path.basename(f)[:-4] + ".png"
    if f.endswith(".rak") and not os.path.exists(f) and os.path.exists(png): os.remove(png)
open("catalog.txt", "w", encoding="utf-8").write("".join(r + "\n" for r in rows))
open("index.txt", "w", encoding="utf-8").write("".join(r.split("|")[0] + "\n" for r in rows))
print(len(rows), "apps listed")
