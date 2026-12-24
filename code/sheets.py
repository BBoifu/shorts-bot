import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
GYV = int((0 + 420) * 1.45) + 40
CWID, CHIGH = 560, 420


def crop(kind, i, w=CWID, h=CHIGH):
    im = Image.open(os.path.join(OUT, f"frames_{kind}", f"f{i:04d}.png")).convert("RGB")
    a = np.asarray(im).astype(np.int16).mean(2) > 58
    a[GYV + 4:, :] = False
    xs = np.nonzero(a.any(0))[0]
    cx = int((xs.min() + xs.max()) / 2) if len(xs) else 640
    x0 = min(max(cx - w // 2, 0), 1280 - w); y0 = GYV + 30 - h
    return im.crop((x0, y0, x0 + w, y0 + h))


def sheet(kind, idx, cols, path, scale=1.0, label=True):
    ims = [crop(kind, i) for i in idx]
    w, h = int(CWID * scale), int(CHIGH * scale)
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new("RGB", (w * cols, h * rows))
    for k, im in enumerate(ims):
        im = im.resize((w, h), Image.LANCZOS)
        if label:
            ImageDraw.Draw(im).text((6, 4), f"f{idx[k]}", fill=(255, 255, 0))
        sh.paste(im, ((k % cols) * w, (k // cols) * h))
    sh.save(path, quality=88)


def compare(idx, path, scale=0.8):
    rows = []
    w, h = int(CWID * scale), int(CHIGH * scale)
    sh = Image.new("RGB", (w * len(idx), h * 2 + 18), (0, 0, 0))
    for c, i in enumerate(idx):
        for r, kind in enumerate(("old", "new")):
            im = crop(kind, i).resize((w, h), Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 4), f"{'OLD' if kind == 'old' else 'NEW'} f{i}", fill=(255, 255, 0))
            sh.paste(im, (c * w, r * (h + 9)))
    sh.save(path, quality=88)


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "review"), exist_ok=True)
    R = os.path.join(OUT, "review")
    n = len(os.listdir(os.path.join(OUT, "frames_new")))
    sheet("new", list(range(0, n, 3)), 8, os.path.join(R, "FULL_frame_sheet_NEW_every3rd.jpg"), 0.42)
    compare([40, 52, 64, 76, 84, 92], os.path.join(R, "compare_1_walk_crouch_coil_OLD_vs_NEW.jpg"))
    compare([100, 106, 110, 114, 118, 122], os.path.join(R, "compare_2_launch_rise_OLD_vs_NEW.jpg"))
    compare([126, 130, 134, 137, 140, 144], os.path.join(R, "compare_3_fall_landing_OLD_vs_NEW.jpg"))
    compare([150, 162, 168, 174, 180, 188], os.path.join(R, "compare_4_bite_recover_OLD_vs_NEW.jpg"))
    print("ok", n)
