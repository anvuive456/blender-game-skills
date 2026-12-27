"""Kiểm tra .gltf trước khi đưa vào game: python3 check_gltf.py a.gltf [b.gltf ...] [--clips Attack,Idle,Run]

In số tam giác, xương, animation (đúng thứ tự file) và dung lượng. Thoát mã 1 nếu thiếu file hoặc sai thứ tự animation.
"""

import json
import sys
from pathlib import Path
from urllib.parse import unquote

args = sys.argv[1:]
want = None
if "--clips" in args:
    at = args.index("--clips")
    want = args[at + 1].split(",")
    del args[at : at + 2]
failed = False
for name in args:
    path = Path(name)
    data = json.loads(path.read_text())
    accessors = data.get("accessors", [])
    parts = [p for mesh in data.get("meshes", []) for p in mesh["primitives"]]
    triangles = sum(accessors[p["indices"]]["count"] // 3 for p in parts if "indices" in p)
    linked = [unquote(item["uri"]) for key in ("buffers", "images") for item in data.get(key, []) if not item.get("uri", "data:").startswith("data:")]
    lost = [uri for uri in linked if not (path.parent / uri).exists()]
    clips = [(a["name"], round(max(accessors[s["input"]]["max"][0] for s in a["samplers"]), 3)) for a in data.get("animations", [])]
    spots = [accessors[p["attributes"]["POSITION"]] for p in parts]
    # glTF: Y là trục cao.
    low, high = (min(a["min"][1] for a in spots), max(a["max"][1] for a in spots)) if spots else (0, 0)
    size = sum((path.parent / uri).stat().st_size for uri in linked if uri not in lost) / 1e6
    print(f"{path.name}: {triangles} tam giác, {len(parts)} primitive, {sum(len(s['joints']) for s in data.get('skins', []))} xương, cao {low:.2f}..{high:.2f} m, {size:.1f} MB")
    print("  animation:", ", ".join(f"{i}={n} ({t}s)" for i, (n, t) in enumerate(clips)) or "không có")
    if any("COLOR_0" not in p["attributes"] for p in parts):
        print("  chú ý: có primitive không mang màu đỉnh (COLOR_0), bóng khe sẽ không hiện")
    if lost:
        print("  LỖI: thiếu file", lost)
        failed = True
    if want and [n for n, _ in clips] != want:
        print("  LỖI: thứ tự animation khác", want)
        failed = True
sys.exit(failed)
