"""Turn a creature reference sheet into a painted character for the shorts bot.

Usage (Windows, in the folder with toon.py):
    pip install pillow numpy scipy
    python sheet_to_sprites.py my_sheet.png wolf
    -> writes wolfsprites.py   (keep it next to toon.py; the bot then uses it for every "wolf" in every series)

The sheet: ONE flat-colour background, creature seen from the SIDE and FACING RIGHT, the same creature drawn 4 times in a 2x2 grid:
    top-left = standing, the other three = walking poses.  Use  --grid 3x2  (columns x rows) etc. for a different layout; the first cell is always the standing pose.
Options:  --width 1000   how wide the creature is on screen (lion = 1000; bigger animal = bigger number)
          --wind 1.0     how much mane/crest/feathers lean with the wind (0 = none)
"""
import argparse, base64, io, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def cut(sheet, cols, rows):
    im = sheet.convert("RGB")
    a = np.asarray(im).astype(int)
    H, W = a.shape[:2]
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(edge, axis=0)
    d = np.abs(a - bg).sum(2)
    near = ndi.binary_opening(d <= 18, iterations=1)
    lab, n = ndi.label(near)
    sz = ndi.sum(near, lab, range(1, n + 1))
    bgm = np.isin(lab, [i for i, s in enumerate(sz, 1) if s > 120])
    bgm = ndi.binary_dilation(bgm, iterations=2)
    fg = ndi.binary_opening(~bgm, iterations=2)
    l3, n3 = ndi.label(fg)
    s3 = ndi.sum(fg, l3, range(1, n3 + 1))
    fg = np.isin(l3, [i for i, s in enumerate(s3, 1) if s > 3000])
    alpha = (ndi.gaussian_filter(fg.astype(float), 0.8) * 255).clip(0, 255)
    lum = a.sum(2) / 3
    ch, cw = H // rows, W // cols
    out = []
    for r in range(rows):
        for c in range(cols):
            y0, x0 = r * ch, c * cw
            al = alpha[y0:y0 + ch, x0:x0 + cw].copy()
            lm = lum[y0:y0 + ch, x0:x0 + cw]
            # painted ground shadow: remove dark pixels below the lowest bright paw/foot
            bright = (lm >= 70) & (al > 128)
            lo = int(ch * 0.75)
            fl = np.full(cw, lo)
            for x in range(cw):
                ys = np.nonzero(bright[lo:, x])[0]
                if len(ys):
                    fl[x] = lo + ys.max() + 3
            fl = ndi.maximum_filter1d(fl, 25)
            for x in range(cw):
                seg = slice(fl[x], ch)
                al[seg, x] = np.where(lm[seg, x] < 110, 0, al[seg, x])
            lab2, n2 = ndi.label(al > 40)
            if n2:
                s2 = ndi.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
                al = al * np.isin(lab2, [i for i, s in enumerate(s2, 1) if s > 2000])
            rgb = a[y0:y0 + ch, x0:x0 + cw].astype(float)
            k = int(np.argmax(bg))                                   # the background's strongest colour channel (green for a green screen)
            if bg[k] - np.sort(bg)[1] > 40:                          # a strongly coloured screen: remove its colour spill from the edges
                other = [i for i in (0, 1, 2) if i != k]
                cap = rgb[..., other].max(axis=2) + 6
                rgb[..., k] = np.minimum(rgb[..., k], cap)
                near_edge = ndi.binary_dilation(al < 250, iterations=3) & (al > 0)       # the soft rim of the cut-out
                gone = near_edge & ((a[y0:y0 + ch, x0:x0 + cw][..., k] - a[y0:y0 + ch, x0:x0 + cw][..., other].max(axis=2)) > 35)
                al = np.where(gone, 0, al)
            al = ndi.minimum_filter(al, size=3) * 0.0 + np.minimum(al, ndi.minimum_filter(al, size=3) * 0.5 + al * 0.5)   # shave the half-pixel fringe
            rgba = np.dstack([rgb.clip(0, 255).astype("uint8"), al.clip(0, 255).astype("uint8")])
            q = Image.fromarray(rgba, "RGBA")
            bb = q.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
            if bb:
                out.append(q.crop(bb))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet"); ap.add_argument("name")
    ap.add_argument("--grid", default="2x2"); ap.add_argument("--width", type=float, default=1000.0); ap.add_argument("--wind", type=float, default=1.0)
    ap.add_argument("--cycle", action="store_true", help="the sheet is a pure walk cycle (e.g. 8 poses): pose 1 is also used as the standing pose")
    o = ap.parse_args()
    cols, rows = [int(x) for x in o.grid.lower().split("x")]
    frames = cut(Image.open(o.sheet), cols, rows)
    if len(frames) < 1:
        sys.exit("No creature found - is the background one flat colour?")
    if o.cycle:
        frames = [frames[0]] + frames
    mw = max(f.width for f in frames)
    parts = []
    for f in frames:
        b = io.BytesIO(); f.save(b, "WEBP", lossless=True, quality=100, method=6); parts.append(base64.b64encode(b.getvalue()).decode())
    key = "".join(ch if ch.isalnum() else "_" for ch in o.name.lower()).strip("_")
    fn = f"{key}sprites.py"
    with open(fn, "w") as fh:
        fh.write(f'"""Painted character for {o.name}: {len(frames)} poses (first = standing), facing right. Made by sheet_to_sprites.py."""\n')
        fh.write(f"WIDTH = {o.width}\nWIND = {o.wind}\nFRAMES_B64 = [\n" + ",\n".join('"' + p + '"' for p in parts) + "\n]\n")
    print(f"wrote {fn}: {len(frames)} poses, widest {mw}px")
    prev = Image.new("RGB", (sum(f.width + 10 for f in frames), max(f.height for f in frames)), (70, 90, 120)); x = 0
    for f in frames:
        prev.paste(f, (x, 0), f); x += f.width + 10
    prev.save(f"{key}_preview.png"); print(f"preview: {key}_preview.png (check the cut-outs look clean)")


if __name__ == "__main__":
    main()
