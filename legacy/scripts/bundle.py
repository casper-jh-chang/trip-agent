"""Inline every local asset (map rasters, vector layers, illustrations) into one HTML file that opens from disk."""
import base64, json, os, sys
SRC, OUT = sys.argv[1], sys.argv[2]
t = open(os.path.join(SRC, "index.html"), encoding="utf-8").read()

def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(os.path.join(SRC, path), "rb").read()).decode()

A = {f"map/day{d}.webp": b64(f"map/day{d}.webp", "image/webp") for d in range(1, 6)}
import re as _re
for k in sorted(set(_re.findall(r'"k": "(\w+)"', t))):
    A[f"art/{k}.webp"] = b64(f"art/{k}.webp", "image/webp")
V = {d: json.load(open(os.path.join(SRC, f"map/day{d}.vec.json"))) for d in range(1, 6)}

def rep(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a)
    t = t.replace(a, b)

rep('<img src="map/overview.webp"', '<img src="' + b64("map/overview.webp", "image/webp") + '"')
rep("im.src = `map/day${d.day}.webp`;", "im.src = __A[`map/day${d.day}.webp`];")
rep('<img src="art/${h.k}.webp"', '<img src="${__A[`art/${h.k}.webp`]}"')
rep("fetch(`map/day${d.day}.vec.json`).then(r => r.json())", "Promise.resolve(__V[d.day])")
shim = "<script>const __A = " + json.dumps(A) + ";\nconst __V = " + json.dumps(V, separators=(",", ":")) + ";</script>\n"
i = t.index("<script")
t = t[:i] + shim + t[i:]
open(OUT, "w", encoding="utf-8").write(t)
print("wrote", OUT, round(len(t) / 1e6, 1), "MB")
