"""Step 5 wolf experiment renderer (DEV ONLY). Renders the whole action sequence two ways at 30 fps:
  NEW  = landmark pose morph with pinned paws and a real jump arc
  OLD  = the existing method: the untouched pictures cross-faded (same timing, same body path, no warping, no paw pinning)
and writes MP4s, frame sheets, comparisons and measurements."""
import sys, os, json, math, subprocess, time, resource
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "repo"))
import numpy as np
from PIL import Image, ImageDraw
import toon, posemorph as pm, wolf_sequence as ws

OUT = os.path.join(HERE, "..", "out"); os.makedirs(OUT, exist_ok=True)
FPS = 30
BOUNDS = (-120, -420, 760, 40)               # world window (native pose pixels)
CW, CH = BOUNDS[2] - BOUNDS[0], BOUNDS[3] - BOUNDS[1]
LEAD, FADE, TAIL = 0.80, 0.25, 0.80
T_TOTAL = LEAD + FADE + ws.END + TAIL
ps = toon._pose_set("wolf"); spr = toon._sprite_set("wolf")
pm.attach({k: v[0] for k, v in ps.items()}); ws.init()
K_WALKER = toon._pose_scale_k("wolf", spr["frames"])        # poses are drawn at this fraction of the walking picture's size
WALK_S = 1.0 / K_WALKER


def world_to_canvas(x, y):
    return x - BOUNDS[0], y - BOUNDS[1]


def walker_layer(t, center_x):
    fr = spr["frames"]
    k = toon._sprite_pick(fr, True, t * 6.0)
    im = fr[k]
    im = im.resize((int(im.width * WALK_S), int(im.height * WALK_S)), Image.LANCZOS)
    al = np.asarray(im.getchannel("A")) > 128
    rows = np.nonzero(al.any(1))[0]; bottom = rows.max() + 1
    cv = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    x = int(round(center_x - im.width / 2 - BOUNDS[0])); y = int(round(0 - bottom - BOUNDS[1] + 2))      # paw soles on the ground line
    cv.alpha_composite(im, (x, y)) if 0 <= x and x + im.width <= CW else cv.paste(im, (x, y), im)
    return cv


def dissolve_frame(d):
    """The OLD way: the two untouched pictures, moved with the body, cross-faded."""
    s = pm.ease(d["u"])
    outs = []
    for key, dx in ((d["A"], d["dxA"]), (d["B"], d["dxB"])):
        off = d["dxA"] * (1 - d["u"]) + d["dxB"] * d["u"]               # same body path as the new method, but the picture is not bent
        base = off + (0.0)
        im = pm.IMG[key]
        cv = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        x = int(round(base - BOUNDS[0])); y = int(round(-pm.GY[key] - d["lift"] + d["compress"] - BOUNDS[1]))
        cv.paste(im, (x, y), im)
        outs.append(cv)
    if d["A"] == d["B"]:
        return outs[0]
    a = np.asarray(outs[0]).astype(np.float32) / 255; b = np.asarray(outs[1]).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:4]; b[..., :3] *= b[..., 3:4]
    arr = a * (1 - s) + b * s
    return pm.to_image(arr)


def morph_frame(d):
    img, lm, info = pm.frame(d["A"], d["B"], d["u"], d["dxA"], d["dxB"], d["lift"], d["pins"], d["compress"], d["tail_lag"], bounds=BOUNDS)
    return img, lm, info


def blend_rgba(a, b, w):
    A = np.asarray(a).astype(np.float32) / 255; B = np.asarray(b).astype(np.float32) / 255
    A[..., :3] *= A[..., 3:4]; B[..., :3] *= B[..., 3:4]
    return pm.to_image(A * (1 - w) + B * w)


def scene(creature, lift, d_extra=None, debug=None):
    """Flat studio: dark gradient, ground band, contact shadow, creature, optional debug ticks. Returns 1280x720 RGB."""
    S = 1.45
    W, H = 1280, 720
    bg = np.zeros((H, W, 3), np.float32)
    top = np.array([16, 22, 38], np.float32); mid = np.array([30, 40, 58], np.float32)
    ys = np.linspace(0, 1, H)[:, None, None]
    bg[:] = top * (1 - ys) + mid * ys
    img = Image.fromarray(bg.astype(np.uint8))
    gy_view = int((0 - BOUNDS[1]) * S) + 40               # ground line in the view
    d = ImageDraw.Draw(img)
    d.rectangle((0, gy_view, W, H), fill=(22, 28, 40))
    d.line((0, gy_view, W, gy_view), fill=(90, 100, 120), width=2)
    big = creature.resize((int(CW * S), int(CH * S)), Image.LANCZOS)
    ox = 40; oy = 40
    # contact shadow under the body (smaller and fainter when the wolf is in the air)
    al = np.asarray(creature.getchannel("A")) > 128
    cols = np.nonzero(al.any(0))[0]
    if len(cols):
        cx = (cols.min() + cols.max()) / 2 * S + ox; wsh = (cols.max() - cols.min()) * S * 0.46 * (1 - min(0.5, lift / 160))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        a = int(110 * (1 - min(0.7, lift / 120)))
        sd.ellipse((cx - wsh, gy_view - 7, cx + wsh, gy_view + 9), fill=(0, 0, 0, a))
        img = Image.alpha_composite(img.convert("RGBA"), sh)
    else:
        img = img.convert("RGBA")
    img.alpha_composite(big, (ox, oy))
    if debug:
        dd = ImageDraw.Draw(img)
        for leg, (x, planted) in debug.items():
            X = int((x - BOUNDS[0]) * S + ox)
            dd.line((X, gy_view - 10, X, gy_view + 14), fill=(255, 60, 60, 255) if planted else (120, 120, 120, 255), width=3)
            dd.text((X + 4, gy_view + 16), leg, fill=(255, 255, 255, 255))
    return img.convert("RGB")


def build_all():
    frames = {"new": [], "old": []}
    meta = []
    n = int(round(T_TOTAL * FPS))
    t_start = time.time()
    for i in range(n):
        t = i / FPS
        tm = t - (LEAD + FADE)                                     # time on the action timeline
        cx0 = ws.paw_x("walk", "NH", ws.DX["walk0"]) * 0 + pm.IMG["walk"].width / 2 + ws.DX["walk0"]
        cx1 = pm.IMG["walk"].width / 2 + ws.DX["walk1"]
        rec = {"i": i, "t": t}
        if t < LEAD:                                               # real walking picture
            L = walker_layer(t, cx0)
            new = old = L; d = None; lm = None; lift = 0.0
        else:
            tt = min(max(tm, 0.0), ws.END - 1e-6)
            d = ws.describe(tt)
            m_img, lm, info = morph_frame(d)
            o_img = dissolve_frame(d)
            lift = d["lift"]
            if t < LEAD + FADE:                                    # old-style dissolve from the walking picture (same for both methods)
                w = pm.ease((t - LEAD) / FADE); L = walker_layer(t, cx0)
                new = blend_rgba(L, m_img, w); old = blend_rgba(L, o_img, w)
            elif tm > ws.END - FADE:                               # and back into the walking picture at the end
                w = pm.ease((tm - (ws.END - FADE)) / FADE); L = walker_layer(t, cx1)
                new = blend_rgba(m_img, L, w); old = blend_rgba(o_img, L, w)
            elif tm >= ws.END:
                L = walker_layer(t, cx1); new = old = L
            else:
                new, old = m_img, o_img
            if tm >= ws.END:
                new = old = walker_layer(t, cx1); d = None; lm = None
        rec["seg"] = d["seg"] if d else ("walker" if t < LEAD else "walker_out")
        rec["tm"] = tm
        pawinfo = {}
        if d is not None and lm is not None:
            for leg in ws.LEGS:
                p = lm[leg + "_paw"]; pin = d["pins"].get(leg)
                planted = bool(lm["_pinned"].get(leg, False)) and pin is not None and pin[2] >= 0.999 and abs(pin[1]) < 0.5
                pawinfo[leg] = {"x": float(p[0]), "y": float(p[1]), "planted": planted}
            rec["withers"] = [float(lm["withers"][0]), float(lm["withers"][1])]
        rec["paws"] = pawinfo; rec["lift"] = lift
        dbg = {k: (v["x"], v["planted"]) for k, v in pawinfo.items()}
        frames["new"].append((new, lift, dbg)); frames["old"].append((old, lift, None))
        meta.append(rec)
        if i % 30 == 0:
            print(f"  frame {i}/{n}  {time.time() - t_start:.0f}s", flush=True)
    return frames, meta, time.time() - t_start


def write_mp4(path, rgb_frames, fps=FPS):
    h, w = rgb_frames[0].size[1], rgb_frames[0].size[0]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(fps), path], stdin=subprocess.PIPE)
    for f in rgb_frames:
        p.stdin.write(np.asarray(f.convert("RGB")).tobytes())
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    t0 = time.time()
    frames, meta, secs = build_all()
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    print(f"render {secs:.0f}s, peak {peak} MB, {len(meta)} frames")
    import pickle
    pickle.dump({"meta": meta, "secs": secs, "peak": peak}, open(os.path.join(OUT, "meta.pkl"), "wb"))
    pickle.dump({k: {n: np.array(v) for n, v in pm.L[k].items()} for k in pm.POSES}, open(os.path.join(OUT, "landmarks.pkl"), "wb"))
    D = []
    for i in range(len(meta)):
        tm = i / FPS - (LEAD + FADE); dd = ws.describe(min(max(tm, 0.0), ws.END - 1e-6))
        D.append({k: dd[k] for k in ("A", "B", "u", "dxA", "dxB")} | {"s": pm.ease(dd["u"])})
    pickle.dump(D, open(os.path.join(OUT, "descr.pkl"), "wb"))
    sc_new = [scene(c, l, debug=None) for c, l, dbg in frames["new"]]
    sc_old = [scene(c, l) for c, l, dbg in frames["old"]]
    sc_dbg = [scene(c, l, debug=dbg) for c, l, dbg in frames["new"]]
    write_mp4(os.path.join(OUT, "wolf_sequence_NEW_morph_30fps.mp4"), sc_new)
    write_mp4(os.path.join(OUT, "wolf_sequence_OLD_dissolve_30fps.mp4"), sc_old)
    write_mp4(os.path.join(OUT, "wolf_sequence_NEW_paw_debug_30fps.mp4"), sc_dbg)
    # side by side: OLD left, NEW right, 960x540 each
    sbs = []
    for a, b in zip(sc_old, sc_new):
        im = Image.new("RGB", (1920, 540)); im.paste(a.resize((960, 540), Image.LANCZOS), (0, 0)); im.paste(b.resize((960, 540), Image.LANCZOS), (960, 0))
        d = ImageDraw.Draw(im); d.text((12, 8), "OLD: cross-fade of the still pictures", fill=(255, 255, 255)); d.text((972, 8), "NEW: landmark morph, pinned paws, jump arc", fill=(255, 255, 255))
        sbs.append(im)
    write_mp4(os.path.join(OUT, "wolf_sequence_OLD_vs_NEW_side_by_side_30fps.mp4"), sbs)
    os.makedirs(os.path.join(OUT, "frames_new"), exist_ok=True); os.makedirs(os.path.join(OUT, "frames_old"), exist_ok=True)
    for i, (a, b) in enumerate(zip(sc_old, sc_new)):
        b.save(os.path.join(OUT, "frames_new", f"f{i:04d}.png")); a.save(os.path.join(OUT, "frames_old", f"f{i:04d}.png"))
    print("done", time.time() - t0)
