"""Rendering-readiness tests for the Wildlife & Nature / dinosaur-star formats (no Gemini, no video rendering; the rendered episodes are checked separately)."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
os.environ.setdefault("GEMINI_API_KEY", "x")
import numpy as np
from PIL import Image, ImageDraw
import make_short as m, toon, naturestories as N, nature_test_stories as T

fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(info) if info else ""))
    if not ok:
        fails.append(name)

toon.LION_SPRITE["on"] = True
toon.EMERGE["dur"] = 0
STARS = ("rhino", "porcupine", "trex", "spinosaurus", "triceratops", "stegosaurus", "brachiosaurus")

# ---- 1. framing: the WHOLE body stays inside the picture over the whole walk cycle and over the whole zoom range the nature scenes use
def extent(sp, cx, z, facing):
    L, R, T_, B = [], [], [], []
    for k in range(18):                                          # two strides of walk phase
        im = Image.new("RGBA", (toon.W, toon.H), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
        toon.draw_creature(d, sp, cx, toon.GROUND + 20, k * 0.35, facing, z, {"t": k * 0.05, "moving": True})
        ys, xs = np.where(np.asarray(im)[..., 3] > 20)
        L.append(xs.min()); R.append(xs.max()); T_.append(ys.min()); B.append(ys.max())
    return min(L), max(R), min(T_), max(B)
ext = {}
for s in STARS:
    sp = toon.folk_creature(s, {"natural": True})
    e = [extent(sp, toon.NATURE_CX, z, f) for z in (0.95, 1.0, 1.08, 1.12) for f in (1, -1)]
    left, right, top = min(x[0] for x in e), max(x[1] for x in e), min(x[2] for x in e)
    ext[s] = (int(left), int(right), int(top))
    check(f"{s}: whole body inside the frame (margin >= 40 px each side, top >= 40 px) at every zoom 0.95-1.12, both directions, 2 strides", left >= 40 and right <= toon.W - 40 and top >= 40, ext[s])
    check(f"{s}: creature spec is natural and painted", sp.get("natural") and sp.get("painted", "").startswith(s) and not sp.get("horror"))

# ---- 2. group scenes: the lead and the second animal never overlap and both stay inside the frame
for s in STARS:
    sp = toon.folk_creature(s, {"natural": True}); hab = m.NATURE_HABITAT[s]
    ot = toon.folk_creature(hab["partner"], {"natural": True})
    def box(spec, width, cx, facing):
        z = width / (1000.0 * spec.get("scale", 1.0))
        return extent(spec, cx, z, facing)
    lw = 1000.0 * sp["scale"] * 0.52
    a = box(sp, lw, 300, 1); b = box(ot, 400, 830, -1)
    check(f"{s} meets {hab['partner']}: both inside the frame and a gap between them at the standoff", a[0] >= 20 and b[1] <= toon.W - 20 and b[0] - a[1] >= 10, (a[:2], b[:2]))
    cb = box(sp, 300, 860, 1); ab = box(sp, lw / 0.52 * 0.78 * 0.80, 470, 1)
    check(f"{s}: family scene fits the frame", ab[0] >= 20 and cb[1] <= toon.W - 20, (ab[:2], cb[:2]))

# ---- 3. porcupine: quills added around the painting, painting itself untouched, proportions kept
base = toon._sprite_set("porcupine"); toon.ensure_quill_porcupine(); q = toon._sprite_set("porcupine_q")
same_w = all(a.size[0] == b.size[0] for a, b in zip(base["frames"], q["frames"])) and all(b.size[1] == a.size[1] + toon.QUILL_PAD for a, b in zip(base["frames"], q["frames"]))
check("porcupine_q: same width, only taller by the headroom for the new quills", same_w)
ok_pix = True; added = []
for a, b in zip(base["frames"], q["frames"]):
    aa = np.asarray(a); bb = np.asarray(b)[toon.QUILL_PAD:]
    solid = aa[..., 3] > 250
    # where the painting is solid, the result shows the painting (new quills may only lie over it where drawn in front, a small share of the body)
    same = (np.abs(aa[..., :3].astype(int) - bb[..., :3].astype(int)).sum(-1) < 12) & solid
    ok_pix &= same.sum() / max(solid.sum(), 1) > 0.80
    added.append(1 - same.sum() / max(solid.sum(), 1))
check("porcupine_q: at least 80% of the painted pixels are exactly the owner's painting in every frame", ok_pix, [round(x, 2) for x in added][:3])
top_a = [np.nonzero(np.asarray(f)[..., 3].max(1) > 40)[0].min() for f in base["frames"]]
check("porcupine_q: feet and gait tables moved with the headroom (feet y +pad)", toon.FEET["porcupine_q"][0][0][2] == toon.FEET["porcupine"][0][0][2] + toon.QUILL_PAD and toon.GAIT["porcupine_q"] == toon.GAIT["porcupine"])
# silhouette: along the whole back (not just the fan behind the head) quills now stand clearly above the old outline
def top_profile(f, pad=0):
    al = np.asarray(f)[..., 3] > 40
    return np.array([(np.nonzero(al[:, x])[0].min() - pad) if al[:, x].any() else 9999 for x in range(al.shape[1])], float)
shares = []
for a, b in zip(base["frames"], q["frames"]):
    ta, tb = top_profile(a), top_profile(b, toon.QUILL_PAD)
    w_ = len(ta); sl = slice(int(w_ * 0.05), int(w_ * 0.45))        # the back, behind the old quill fan
    shares.append(float(np.mean((ta[sl] - tb[sl]) >= 25)))
check("porcupine silhouette: quills stand >= 25 px above the old outline along most of the back (a coat, not one fan)", min(shares) >= 0.5, [round(x, 2) for x in shares][:4])

# ---- 4. environments: every star has real daylight places, and the seven look different
toon.TOD["name"] = "day"
sig = {}
for s in STARS:
    hab = m.NATURE_HABITAT[s]
    for pl in hab["base"] + [hab["water"], hab["storm"]]:
        check(f"{s}: place exists and is a daylight nature place: {pl}", pl in toon.PLACES and toon.PLACES[pl].get("nature") or pl in ("a forest floor",) and pl in toon.PLACES, pl)
    im = np.asarray(toon.World(hab["base"][0], 3).frame(0, 0.0).convert("RGB").resize((54, 96)), np.float32)
    sig[s] = im
check("every star's main place has a daylight sky (bright upper third)", all(sig[s][:32].mean() > 120 for s in STARS), {s: int(sig[s][:32].mean()) for s in STARS})
dist = {(a, b): float(np.abs(sig[a] - sig[b]).mean()) for i, a in enumerate(STARS) for b in STARS[i + 1:]}
check("the seven main places differ from each other (mean pixel difference >= 6 for every pair except the two Late Cretaceous / two Jurassic cousins)", all(v >= 6 for k, v in dist.items() if k not in (("trex", "triceratops"), ("stegosaurus", "brachiosaurus"))), {f"{a}/{b}": round(v, 1) for (a, b), v in dist.items() if v < 9})
check("silhouette kinds used by the places are real (acacia, trunks, boulders, cycads, araucaria, reeds)", {toon.PLACES[p]["sil"] for p in toon.NATURE_PLACES} <= {"acacia", "trunks", "boulders", "cycads", "araucaria", "reeds"})
check("era: no modern savanna or woodland place used for a dinosaur, no prehistoric place for the rhino and porcupine",
      all(("Cretaceous" in p or "Jurassic" in p) for s in ("trex", "spinosaurus", "triceratops", "stegosaurus", "brachiosaurus") for p in m.NATURE_HABITAT[s]["base"] + [m.NATURE_HABITAT[s]["water"]])
      and not any(("Cretaceous" in p or "Jurassic" in p) for s in ("rhino", "porcupine") for p in m.NATURE_HABITAT[s]["base"] + [m.NATURE_HABITAT[s]["water"]]))
check("period fit: T. rex/Triceratops = Late Cretaceous places, Stegosaurus/Brachiosaurus = Jurassic, Spinosaurus = Cretaceous river/swamp",
      all("Late Cretaceous" in p or "Cretaceous river" in p for s in ("trex", "triceratops") for p in m.NATURE_HABITAT[s]["base"] + [m.NATURE_HABITAT[s]["water"]])
      and all("Jurassic" in p for s in ("stegosaurus", "brachiosaurus") for p in m.NATURE_HABITAT[s]["base"] + [m.NATURE_HABITAT[s]["water"]])
      and all("Cretaceous" in p for p in m.NATURE_HABITAT["spinosaurus"]["base"] + [m.NATURE_HABITAT["spinosaurus"]["water"]]))
check("Spinosaurus: river and wetland only", all(("river" in p or "swamp" in p) for p in m.NATURE_HABITAT["spinosaurus"]["base"]))

# ---- 5. the builder is wired into the real pipeline
src = open(os.path.join(ROOT, "make_short.py")).read()
check("build_main dispatches wildlife/dino plans to build_nature_main", 'in ("wildlife", "dino"):\n            return build_nature_main(plan)' in src)
check("nature episodes are always daylight and use the nature look (set inside build_nature_main)", 'toon.TOD["name"] = "day"' in src and 'toon.LOOK["name"] = "nature"' in src)
for s in STARS:
    st = T.STORIES[s]
    w = sum(len(x["text"].split()) for x in st["sentences"])
    check(f"{s}: stand-in story has the shape ask_nature returns and is within the prompt's word limit", w <= 110 and 8 <= len(st["sentences"]) <= 10 and st["animal"] == s and N.fmt_of_type(st["story_type"]) == st["format"], w)
    bt = m.nature_beats(st["sentences"], s)
    check(f"{s}: scene kinds follow the sentences ({len(set(bt))} different kinds, none repeated except plain walks)", len(set(bt)) >= 4 and all(a != b or a == "walk" for a, b in zip(bt, bt[1:])), bt)
    check(f"{s}: story is built on a premise category its own table has", st["story_type"][2:] in {c for c, _ in N.FORMATS[st['format']][s]["premises"]})
    e = m.plan_scene_entry({"story": st}, "folklore", 1)
    check(f"{s}: the scene memory line can be made for it", bool(e) and e.startswith("scenes|"), (e or "")[:50])
cats = {T.STORIES[s]["story_type"] for s in STARS}
check("the seven stand-in stories use at least 5 different story kinds", len(cats) >= 5, sorted(cats))
check("beats never use horror scene kinds", all(b in ("walk", "graze", "turn", "face", "family", "meet", "water", "event") for s in STARS for b in m.nature_beats(T.STORIES[s]["sentences"], s)))
print("\n%d failed: %s" % (len(fails), fails) if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
