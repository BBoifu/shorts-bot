"""AI-painted scenes with cinematic motion.

For a story sentence it asks a free image service for ONE painted still of exactly what the sentence says, then turns the still into a
moving shot (slow push, drifting fog, flicker, vignette, faint handheld shake). Everything is optional: if there is no key, the service is
busy, the picture is bad or anything at all goes wrong, it returns None and the drawn scene is used instead, so a video is never lost.
"""
import base64
import io
import math
import os
import random
import subprocess
import time
import urllib.parse

import numpy as np
import requests
from PIL import Image, ImageFilter

OW, OH = (1080, 1920) if os.environ.get("OUT_RES", "1440") == "1080" else (1440, 2560)
FPS = 30
RW, RH = OW // 2, OH // 2          # frames are made at half size (the painted pictures are about that big) and scaled up by ffmpeg: 4x faster

AI = {"on": os.environ.get("AI_SCENES", "1") != "0", "max": int(os.environ.get("AI_MAX", "14")), "used": 0, "fails": 0,
      "provider": None}
IMAGE_MODELS = [m for m in os.environ.get("AI_IMAGE_MODELS", "gemini-2.5-flash-image,gemini-2.0-flash-preview-image-generation").split(",") if m]
MAX_FAILS = 3          # after this many failures in a row the service is treated as down for the rest of the run

STYLE = {
    "folklore": "dark folklore illustration, painterly cinematic horror concept art, moody low light, deep shadows, volumetric fog, "
                "rich detail, dramatic composition, muted desaturated colours with one cold accent light, vertical 9:16 framing, "
                "no text, no watermark, no captions, no border",
    "modern": "cinematic found-footage horror still, realistic, dim practical lighting, film grain, deep shadows, unsettling, "
              "vertical 9:16 framing, no text, no watermark, no captions, no border",
    "prehistoric": "prehistoric survival horror concept art, painterly, huge ancient creatures, mist and ash in the air, dramatic low light, "
                   "vertical 9:16 framing, no text, no watermark, no captions, no border",
}


def build_prompt(sentence, setting, creature_desc, kind="folklore", beat=""):
    """The picture is made from the sentence itself, so what you see is what is being said."""
    s = " ".join(str(sentence).split())[:300]
    parts = [f"Illustrate exactly this sentence, showing every subject, animal, object and action it names, clearly visible: {s}"]
    if setting:
        parts.append(f"Place: {setting}")
    if creature_desc:
        parts.append(f"The creature, if it is in the scene: {creature_desc}")
    if beat in ("attack",):
        parts.append("a violent, frightening moment, the creature lunging")
    elif beat in ("reveal", "omen"):
        parts.append("the frightening thing is only half seen")
    parts.append(STYLE.get(kind, STYLE["folklore"]))
    return ". ".join(parts)


def _decode_gemini(resp):
    for c in (resp.get("candidates") or []):
        for p in ((c.get("content") or {}).get("parts") or []):
            d = p.get("inlineData") or p.get("inline_data")
            if d and d.get("data"):
                return base64.b64decode(d["data"])
    return None


def _from_gemini(prompt, key):
    for m in IMAGE_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
        body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]}}
        try:
            r = requests.post(url, params={"key": key}, json=body, timeout=90)
            if r.status_code != 200:
                continue
            raw = _decode_gemini(r.json())
            if raw:
                return raw, "gemini:" + m
        except Exception:
            continue
    return None


def _from_pollinations(prompt):
    try:
        url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt[:900]) +
               f"?width=720&height=1280&nologo=true&seed={random.randint(1, 10 ** 6)}")
        r = requests.get(url, timeout=90)
        if r.status_code == 200 and len(r.content) > 5000:
            return r.content, "pollinations"
    except Exception:
        pass
    return None


def good_image(img):
    """Rejects an empty, flat or broken picture (a failed service often returns a blank or a tiny error image)."""
    try:
        if img.width < 400 or img.height < 400:
            return False
        a = np.asarray(img.convert("L").resize((64, 64)), np.float32)
        return float(a.std()) > 12.0 and 8.0 < float(a.mean()) < 235.0
    except Exception:
        return False


def paint_still(prompt, dest, key=None, fetchers=None):
    """Returns the saved path or None. `fetchers` (a list of functions prompt -> (bytes, name)) lets tests stand in for the web."""
    if not AI["on"] or AI["used"] >= AI["max"] or AI["fails"] >= MAX_FAILS:
        return None
    fs = fetchers
    if fs is None:
        fs = []
        if key:
            fs.append(lambda p: _from_gemini(p, key))
        fs.append(_from_pollinations)
    for f in fs:
        try:
            got = f(prompt)
        except Exception:
            got = None
        if not got:
            continue
        raw, name = got
        try:
            img = Image.open(io.BytesIO(raw)).convert("RGB")
        except Exception:
            continue
        if not good_image(img):
            continue
        img.save(dest)
        AI["used"] += 1
        AI["fails"] = 0
        AI["provider"] = name
        return dest
    AI["fails"] += 1
    return None


def _cover(img, w, h, pad=1.0):
    """Scales the picture to fill w x h (cropping the extra), optionally larger by `pad` so there is room to move the camera."""
    r = max(w * pad / img.width, h * pad / img.height)
    return img.resize((int(img.width * r + 1), int(img.height * r + 1)), Image.LANCZOS)


def _noise_layer(w, h, seed):
    rnd = np.random.RandomState(seed)
    small = rnd.rand(h // 40 + 2, w // 40 + 2).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    return np.asarray(im, np.float32) / 255.0


def frames(img_path, dur, seed=1, mode="push", mood="dark"):
    """Yields RGB frames (uint8, RH x RW x 3) for `dur` seconds: a slow push (or a pull / drift), fog sliding across, a flicker, a vignette."""
    img = Image.open(img_path).convert("RGB")
    rnd = random.Random(seed)
    n = max(int(dur * FPS), 2)
    base = _cover(img, RW, RH, 1.22)
    bw, bh = base.size
    z0, z1 = {"push": (1.0, 1.16), "pull": (1.16, 1.0), "drift": (1.06, 1.1), "rise": (1.04, 1.12)}.get(mode, (1.0, 1.14))
    px0, px1 = rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04)
    py0, py1 = (0.03, -0.03) if mode == "rise" else (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03))
    fog = _noise_layer(RW * 2, RH, seed)
    fog2 = _noise_layer(RW * 2, RH, seed + 7)
    yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    vig = 1.0 - 0.55 * np.clip(((xx / RW - 0.5) ** 2 * 1.6 + (yy / RH - 0.5) ** 2 * 1.0) * 2.2, 0, 1)
    vig = vig[..., None]
    for k in range(n):
        u = k / (n - 1)
        e = u * u * (3 - 2 * u)
        z = z0 + (z1 - z0) * e
        cw, ch = RW * 1.22 / z, RH * 1.22 / z
        shake = 0.0016 * math.sin(k * 0.9 + seed) + 0.0011 * math.sin(k * 2.3)
        cx = bw / 2 + (px0 + (px1 - px0) * e + shake) * bw
        cy = bh / 2 + (py0 + (py1 - py0) * e + shake * 0.7) * bh
        cw, ch = min(cw, bw), min(ch, bh)
        cx = min(max(cx, cw / 2), bw - cw / 2)                        # the window always stays inside the picture
        cy = min(max(cy, ch / 2), bh - ch / 2)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        fr = np.asarray(base.resize((RW, RH), Image.BILINEAR, box=box), np.float32)
        off = int(u * RW * 0.6)
        f = 0.5 * fog[:, off:off + RW] + 0.5 * fog2[:, RW - off // 2:RW - off // 2 + RW]
        lowfog = np.clip((yy / RH - 0.35) * 1.6, 0, 1)                   # more mist near the ground
        fr = fr * (1.0 - 0.16 * f[..., None]) + 40.0 * (0.20 + 0.45 * f[..., None]) * lowfog[..., None] * 0.55
        flick = 1.0 + 0.035 * math.sin(k * 0.55 + seed) + 0.02 * math.sin(k * 1.9) + (0.05 if rnd.random() < 0.015 else 0.0)
        fr = fr * vig * flick
        fr += np.random.RandomState(k + seed * 100).randn(RH, RW, 1).astype(np.float32) * 3.0   # film grain
        yield np.clip(fr, 0, 255).astype(np.uint8)


def write_clip(img_path, out, dur, cwd=None, seed=1, mode="push"):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}", "-r", str(FPS), "-i", "-",
           "-vf", f"scale={OW}:{OH}:flags=bicubic", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-an", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=cwd)
    try:
        for fr in frames(img_path, dur, seed, mode):
            proc.stdin.write(fr.tobytes())
    finally:
        proc.stdin.close()
        proc.wait()
    return proc.returncode == 0


MODES = ["push", "drift", "pull", "rise"]


def scene_clip(sentence, setting, creature_desc, kind, beat, out, dur, j, key=None, cwd=None, still_path=None, fetchers=None):
    """The whole job for one shot. Returns True when `out` is a finished AI-painted clip, else False (use the drawn scene)."""
    try:
        if not AI["on"]:
            return False
        dest = still_path or (os.path.join(cwd or ".", f"ai_still_{j}.png"))
        got = paint_still(build_prompt(sentence, setting, creature_desc, kind, beat), dest, key=key, fetchers=fetchers)
        if not got:
            return False
        mode = "push" if beat in ("attack", "reveal", "omen") else MODES[j % len(MODES)]
        return bool(write_clip(got, out, dur, cwd=cwd, seed=j + 3, mode=mode))
    except Exception:
        return False
