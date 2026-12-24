"""Step 5 measurements: planted-paw sliding (model + rendered pixels, separate from body movement), frame-to-frame size/shape change."""
import sys, os, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
OUT = os.path.join(HERE, "..", "out")
PL = pickle.load(open(os.path.join(OUT, "landmarks.pkl"), "rb"))
M = pickle.load(open(os.path.join(OUT, "meta.pkl"), "rb")); meta = M["meta"]
LEGS = ("NF", "FF", "NH", "FH")
BOUNDS = (-120, -420, 760, 40); S = 1.45; OX = 40; OY = 40
GYV = int((0 - BOUNDS[1]) * S) + 40


def load_alpha_proxy(path):
    """Silhouette of the wolf in a rendered scene frame: pixels brighter than the studio background (the wolf is mid-grey)."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    lum = a.mean(2)
    m = (lum > 58)
    m[GYV + 4:, :] = False                              # below the ground line is floor (and the contact shadow)
    return m


LEAD, FADE, END = 0.80, 0.25, 5.60


def in_fade(i):
    t = i / 30.0; tm = t - (LEAD + FADE)
    return t < LEAD + FADE or tm > END - FADE


def runs(flags):
    out = []; s = None
    for i, f in enumerate(flags):
        if f and s is None:
            s = i
        if (not f or i == len(flags) - 1) and s is not None:
            e = i if not f else i + 1
            out.append((s, e)); s = None
    return out


def paw_report():
    res = {"model": {}, "pixels": {}}
    # ---- model level: where the paw sole is in the skeleton while the paw is flagged as planted
    for leg in LEGS:
        fl = [bool(r["paws"].get(leg, {}).get("planted")) and not in_fade(r["i"]) for r in meta]
        xs = [r["paws"].get(leg, {}).get("x") for r in meta]; ys = [r["paws"].get(leg, {}).get("y") for r in meta]
        spans = []
        for s, e in runs(fl):
            if e - s < 3:
                continue
            x = np.array(xs[s:e]); y = np.array(ys[s:e])
            spans.append({"frames": [s, e - 1], "secs": round((e - s) / 30, 2), "max_x_drift_px": round(float(x.max() - x.min()), 3), "max_y_dev_px": round(float(np.abs(y).max()), 3)})
        res["model"][leg] = spans
    # ---- rendered pixels: sole position of the planted paw read from the picture itself (lowest opaque pixels near the paw)
    for leg in LEGS:
        fl = [bool(r["paws"].get(leg, {}).get("planted")) and not in_fade(r["i"]) for r in meta]
        spans = []
        for s, e in runs(fl):
            if e - s < 3:
                continue
            xs = []
            for i in range(s, e):
                m = load_alpha_proxy(os.path.join(OUT, "frames_new", f"f{i:04d}.png"))
                px = meta[i]["paws"][leg]["x"]; X = int((px - BOUNDS[0]) * S + OX)
                win = m[GYV - 22:GYV + 1, max(X - 22, 0):X + 23]
                ys_, xs_ = np.nonzero(win)
                if len(xs_) < 6:
                    xs.append(None); continue
                low = ys_ >= ys_.max() - 5
                xs.append((xs_[low].mean() + max(X - 22, 0) - OX) / S + BOUNDS[0])
            v = [x for x in xs if x is not None]
            spans.append({"frames": [s, e - 1], "secs": round((e - s) / 30, 2), "samples": len(v), "max_x_drift_px": round(float(max(v) - min(v)), 2) if v else None})
        res["pixels"][leg] = spans
    # ---- the OLD cross-fade: where the paw appears to be (weighted mix of the two untouched pictures, which also move with the body)
    import pickle as _p
    res["old_model"] = {}
    D = _p.load(open(os.path.join(OUT, "descr.pkl"), "rb"))
    for leg in LEGS:
        fl = [bool(r["paws"].get(leg, {}).get("planted")) and not in_fade(r["i"]) for r in meta]
        spans = []
        for s0, e0 in runs(fl):
            if e0 - s0 < 3:
                continue
            xs = []
            for i in range(s0, e0):
                d = D[i]
                sb = d["s"]; off = d["dxA"] * (1 - d["u"]) + d["dxB"] * d["u"]
                xa = PL[d["A"]][leg + "_paw"][0] + off; xb = PL[d["B"]][leg + "_paw"][0] + off
                xs.append(xa * (1 - sb) + xb * sb)
            spans.append({"frames": [s0, e0 - 1], "max_x_drift_px": round(float(max(xs) - min(xs)), 2)})
        res["old_model"][leg] = spans
    # ---- body motion separately (withers position) over the same frames, for context
    wx = [r.get("withers", [None, None])[0] for r in meta]
    res["body"] = {"withers_x_total_travel_px": round(float(max(x for x in wx if x is not None) - min(x for x in wx if x is not None)), 1)}
    return res


def shape_report(kind):
    n = len(meta)
    A = []; BB = []; C = []; masks = []
    for i in range(n):
        m = load_alpha_proxy(os.path.join(OUT, f"frames_{kind}", f"f{i:04d}.png"))
        masks.append(m)
        ys, xs = np.nonzero(m)
        if len(xs) == 0:
            A.append(0); BB.append((0, 0)); C.append((0, 0)); continue
        A.append(int(m.sum())); BB.append((int(xs.max() - xs.min()), int(ys.max() - ys.min()))); C.append((float(xs.mean()), float(ys.mean())))
    rows = []
    for i in range(1, n):
        a0, a1 = max(A[i - 1], 1), A[i]
        dA = (a1 - a0) / a0 * 100
        dW = BB[i][0] - BB[i - 1][0]; dH = BB[i][1] - BB[i - 1][1]
        m0, m1 = masks[i - 1], masks[i]
        # shape change with the translation removed: shift m1 by the centroid difference, then 1-IoU
        dx = int(round(C[i - 1][0] - C[i][0])); dy = int(round(C[i - 1][1] - C[i][1]))
        sh = np.roll(np.roll(m1, dx, 1), dy, 0)
        iou = float((m0 & sh).sum() / max((m0 | sh).sum(), 1))
        rows.append({"f": i, "dArea_pct": round(dA, 2), "dW_px": dW, "dH_px": dH, "shape_change": round(1 - iou, 3)})
    return rows


if __name__ == "__main__":
    out = {"paws": paw_report()}
    for kind in ("new", "old"):
        out["frames_" + kind] = shape_report(kind)
    json.dump(out, open(os.path.join(OUT, "measurements.json"), "w"), indent=1)
    for kind in ("new", "old"):
        r = out["frames_" + kind]
        da = sorted(r, key=lambda x: -abs(x["dArea_pct"]))[:4]; sc = sorted(r, key=lambda x: -x["shape_change"])[:4]
        print(kind, "max |dArea|%:", [(x["f"], x["dArea_pct"]) for x in da], "| max shape change:", [(x["f"], x["shape_change"]) for x in sc])
    print(json.dumps(out["paws"], indent=1)[:3500])
