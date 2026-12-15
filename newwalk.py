"""Walk cycles made straight from an animal's painted 'walk' pose (the same painting as its action poses), so walk and poses are one art.
build(name, rig, stride, lift) writes <name>sprites.py (9 frames: standing + 8 walk) and returns the gait numbers; data go to newwalkdata.json."""
import json, os, math, numpy as np
from PIL import Image
import rigwalk as r
OFFS = {"HN": 0.5, "HF": 0.0, "FN": 0.75, "FF": 0.25}
DATA = "newwalkdata.json"

def build(name, src, rig, stride, lift, width=1000.0, wind=1.0):
    frames = [src] + [r.render_frame(src, rig, i / 8, stride=stride, lift=lift) for i in range(8)]
    bb = None
    for f in frames:
        b = f.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    frames = [f.crop(bb) for f in frames]
    Wc = frames[0].width
    feet = []
    for k in range(9):
        row = []
        for lg, rest in rig["legs"].items():
            toe = rest[3]
            if k == 0:
                px, py, dn = toe[0], toe[1], 1
            else:
                far = rig.get("far", (0.42, 0.6))
                amp = (far[0] if lg[0] == "H" else far[1]) if lg[1] == "F" else 1.0
                ph = (k - 1) / 8 + OFFS[lg]
                pl = r.pose_leg(rest, ph, stride * amp, lift * amp, bend=(1 if lg[0] == "H" else -1), flexk=rig.get("flex", 1.0))
                px, py = pl[3]; dn = 1 if py >= toe[1] - 4 else 0
            row.append([round((px - bb[0]) / Wc, 4), dn, int(round(py - bb[1]))])
        feet.append(row)
    r.write_sprites(name, frames, width, wind)
    d = json.load(open(DATA)) if os.path.exists(DATA) else {}
    d[name] = {"gait": stride, "feet": feet, "foot_w": rig.get("foot_w", 0.057)}
    json.dump(d, open(DATA, "w"))
    return frames
