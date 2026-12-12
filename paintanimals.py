"""Code-drawn *painted-look* animals, made to match the owner's painted references (wolf, lion).

Run:  python paintanimals.py cheetah          -> writes cheetahsprites.py (same format as sheet_to_sprites.py) + cheetah_preview.png
      python paintanimals.py --list

The animal is built from a skeleton (spine, neck, four 2-3 bone legs, tail) and walked with real
leg IK (diagonal walk), then painted with cel shading (base / shadow / light rim), fur tufts,
markings, a detailed face (almond eye with iris+highlight, nose, mouth line, ears) and a thin
off-white outline - the look of the painted sheets.  The result is a normal `<name>sprites.py`,
so the rest of the bot treats it exactly like a painted sheet (facing right, frame 0 = standing).
"""
import base64, io, math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

import os
SS = int(os.environ.get('PA_SS','3'))            # supersample
W, H = 1500, 780
GY = 735
OX = 640

# ----------------------------------------------------------------------------------------------
SPECIES = {
    # L spine length, hh hip height, sh shoulder height, D chest depth, ... colours are RGB
    "wolf": dict(L=250, hh=205, sh=208, D=132, neck=70, head=54, snout=58, ear=("point", 40), tail=("bush", 190, 24),
                 leg=(56, 66, 58), body=(128, 126, 122), belly=(196, 190, 176), dark=(86, 84, 82), eye=(232, 170, 40),
                 mark=None, ruff=1.0, nose=(26, 24, 26), stride=100, lift=34, tuck=0.5, lk=0.92, nup=0.25, nfw=0.70),
    "fox": dict(L=270, hh=210, sh=222, D=100, neck=80, head=58, snout=60, ear=("point", 62), tail=("bush", 215, 40),
                leg=(48, 56, 48), body=(205, 104, 38), belly=(240, 226, 204), dark=(56, 36, 28), eye=(240, 190, 40),
                mark="socks", ruff=0.7, nose=(20, 18, 20), stride=96, lift=34, tip=(244, 240, 232)),
    "cheetah": dict(L=290, hh=190, sh=184, D=116, neck=120, head=40, snout=27, ear=("round", 19), tail=("long", 330, 8.5),
                    leg=(66, 76, 64), body=(218, 162, 72), belly=(236, 214, 170), dark=(46, 34, 26), eye=(236, 180, 50),
                    mark="spots", ruff=0.15, nose=(30, 24, 26), stride=125, lift=36, tear=True, tuck=0.4, lk=0.92, nup=0.62, nfw=0.50),
    "leopard": dict(L=335, hh=235, sh=250, D=124, neck=98, head=58, snout=40, ear=("round", 28), tail=("long", 330, 22),
                    leg=(52, 66, 52), body=(206, 150, 62), belly=(238, 220, 176), dark=(50, 36, 28), eye=(190, 200, 80),
                    mark="rosettes", ruff=0.2, nose=(60, 40, 44), stride=118, lift=36),
    "tiger": dict(L=290, hh=205, sh=200, D=140, neck=80, head=62, snout=38, ear=("round", 24), tail=("long", 330, 12),
                  leg=(58, 74, 58), body=(222, 112, 38), belly=(246, 232, 205), dark=(28, 22, 20), eye=(220, 190, 60),
                  mark="stripes", ruff=0.6, nose=(150, 80, 80), stride=105, lift=34, tuck=0.35, lk=1.12, nup=0.45, nfw=0.60),
    "hyena": dict(L=300, hh=232, sh=275, D=118, neck=88, head=66, snout=50, ear=("round", 40), tail=("short", 120, 22),
                  leg=(54, 62, 54), body=(172, 150, 100), belly=(206, 190, 150), dark=(52, 42, 36), eye=(60, 40, 20),
                  mark="spots", ruff=0.9, nose=(20, 18, 20), stride=100, lift=34),
}


def _smooth(pts, closed=True, n=14):
    """Catmull-Rom through the points."""
    P = list(pts)
    out = []
    m = len(P)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = P[(i - 1) % m] if closed or i > 0 else P[0]
        p1 = P[i]
        p2 = P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed or i + 2 < m else P[-1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(P[-1])
    return out


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _ik2(a, b, hip, tgt, bend):
    """two-bone IK: returns the joint position. bend=+1/-1 chooses which way the joint points (screen coordinates, y down)."""
    dx, dy = tgt[0] - hip[0], tgt[1] - hip[1]
    d = max(1e-3, min(math.hypot(dx, dy), a + b - 1e-3))
    d = max(d, abs(a - b) + 1e-3)
    ang = math.atan2(dy, dx)
    cosA = (a * a + d * d - b * b) / (2 * a * d)
    A = math.acos(max(-1, min(1, cosA)))
    j = ang + bend * A
    return (hip[0] + math.cos(j) * a, hip[1] + math.sin(j) * a)


_NOISE = {}


def _noise(shape, sigma, seed):
    key = (shape, sigma, seed)
    if key not in _NOISE:
        from scipy.ndimage import gaussian_filter
        r = np.random.RandomState(seed).standard_normal(shape).astype(np.float32)
        r = gaussian_filter(r, sigma)
        _NOISE[key] = r / (r.std() + 1e-6)
    return _NOISE[key]


def ragged(mask, amp, sigma, seed=4):
    """Fur-tufted edge: grow the mask into a noisy band and trim it a little."""
    a = np.asarray(mask)
    n = _noise(a.shape, sigma, seed)
    big = np.asarray(mask.filter(ImageFilter.MaxFilter(2 * int(amp) + 1)))
    small = np.asarray(mask.filter(ImageFilter.MinFilter(2 * int(amp * 0.5) + 1)))
    out = np.where(n > 0.25, big, a)
    res = Image.fromarray(out.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 128 else 0)
    return res


class Painter:
    def __init__(self, sp):
        self.sp = sp
        self.W, self.H = W * SS, H * SS

    # ---- coordinate helpers (world: x right, y up from ground; 'px' = screen at supersample) ----
    def P(self, x, y):
        return ((OX + x) * SS, (GY - y) * SS)

    def layer(self):
        return Image.new("L", (self.W, self.H), 0)

    def stamp_chain(self, mask, pts, radii, shape="round"):
        d = ImageDraw.Draw(mask)
        n = len(pts)
        for i in range(n - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            r0, r1 = radii[i], radii[i + 1]
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2.0))
            for s in range(steps + 1):
                t = s / steps
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                r = (r0 + (r1 - r0) * t) * SS
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def poly(self, mask, pts, fill=255):
        ImageDraw.Draw(mask).polygon(pts, fill=fill)

    # ---- painting a part: base + shadow + light + edge ----
    def paint(self, canvas, mask, base, shade=0.72, light=1.12, edge=0.45, under=None, lightdir=(0.0, -1.0), thick=1.0, mottle=False):
        sp = self.sp
        base = np.array(base, float)
        m = np.asarray(mask).astype(np.float32) / 255.0
        if m.max() <= 0:
            return
        # shadow: part of the mask not covered when shifted toward the light
        sh = int(9 * SS * thick)
        shifted_down = ImageChops.offset(mask, int(-lightdir[0] * sh), int(-lightdir[1] * sh))
        lit = np.asarray(ImageChops.subtract(mask, shifted_down)).astype(np.float32) / 255.0
        # shade = mask minus mask shifted along the light direction
        sh_m = np.asarray(ImageChops.subtract(mask, ImageChops.offset(mask, int(lightdir[0] * sh * 1.2), int(lightdir[1] * sh * 1.2)))).astype(np.float32) / 255.0
        sh_m = np.asarray(Image.fromarray((sh_m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * SS))).astype(np.float32) / 255.0
        lit = np.asarray(Image.fromarray((lit * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0 * SS))).astype(np.float32) / 255.0
        col = np.zeros((self.H, self.W, 3), np.float32) + base
        if under is not None:
            um = np.asarray(under).astype(np.float32) / 255.0
            ub = np.array(sp["belly"], float)
            col = col * (1 - um[..., None]) + ub * um[..., None]
        col = col * (1 - 0.55 * sh_m[..., None] * (1 - shade)) + 0 * col
        col = col * (1 - sh_m[..., None] * (1 - shade))
        col = col * (1 - lit[..., None]) + np.minimum(255, col * light + 14) * lit[..., None]
        if mottle:
            nz = _noise(col.shape[:2], 5.0 * SS, 21)
            lev = np.where(nz > 0.6, 1.07, np.where(nz < -0.6, 0.90, 1.0)).astype(np.float32)
            col = col * lev[..., None]
        # edge line, a darker version of the colour
        er = np.asarray(mask.filter(ImageFilter.MinFilter(2 * SS + 1))).astype(np.float32) / 255.0
        ed = np.clip(m - er, 0, 1)
        col = col * (1 - ed[..., None] * (1 - edge)) 
        rgba = np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8)
        part = Image.fromarray(rgba, "RGBA")
        canvas.alpha_composite(part)
        return col

    def fur_strokes(self, canvas, mask, base, n, ang=95, length=22, seed=1, dark=0.8, lightc=1.15, spread=18):
        rnd = random.Random(seed)
        m = np.asarray(mask)
        ys, xs = np.nonzero(m > 200)
        if len(ys) == 0:
            return
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for _ in range(n):
            k = rnd.randrange(len(ys))
            x, y = xs[k], ys[k]
            a = math.radians(ang + rnd.uniform(-spread, spread))
            L = length * SS * rnd.uniform(0.6, 1.2)
            f = dark if rnd.random() < 0.6 else lightc
            c = tuple(int(max(0, min(255, v * f))) for v in base) + (rnd.randint(70, 130),)
            d.line([x, y, x + math.cos(a) * L, y + math.sin(a) * L], fill=c, width=max(1, int(1.6 * SS)))
        a = lay.split()[3]
        a = ImageChops.multiply(a, mask)
        lay.putalpha(a)
        canvas.alpha_composite(lay)

    # ---- the animal ----
    def render(self, phase, standing=False, seed=7):
        sp = self.sp
        L, hh, sh, D = sp["L"], sp["hh"], sp["sh"], sp["D"]
        rnd = random.Random(seed)
        canvas = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        stride, lift = sp["stride"], sp["lift"]
        hip = (0.0, hh - 0.05 * D)          # hip joint (world)
        shd = (L, sh - 0.12 * D)            # shoulder joint
        # leg phases: lateral-sequence walk. far side first (behind the body)
        offs = {"HL": 0.0, "FL": 0.25, "HR": 0.5, "FR": 0.75}
        base_col = sp["body"]
        far_col = tuple(int(c * 0.66) for c in base_col)
        leg_far = tuple(int(c * 0.72) for c in sp["dark"] if True)
        # body breathing/bob (very small, frame specific)
        bob = 0 if standing else 3 * math.cos(phase * 4 * math.pi)

        def leg(kind, side):
            p = (phase + offs[kind[0] + side]) % 1.0
            anchor = hip if kind[0] == "H" else shd
            if standing:
                dx = {"HR": -34, "FR": 30, "HL": 18, "FL": -22}[kind[0] + side]
                return anchor, (anchor[0], anchor[1] + bob), (anchor[0] + dx + (18 if kind[0] == "F" else -6), 0.0)
            ax = anchor[0] + (8 if kind[0] == "F" and side == "L" else 0) - (10 if kind[0] == "H" and side == "L" else 0)
            ay = anchor[1] + bob
            stance = 0.62
            if p < stance:
                fx = ax + stride * (0.45 - p / stance) + (18 if kind[0] == "F" else -6)
                fy = 0.0
            else:
                u = (p - stance) / (1 - stance)
                fx = ax + stride * (-0.55 + 1.0 * u) + (18 if kind[0] == "F" else -6)
                fy = lift * math.sin(u * math.pi) ** 0.8
            return anchor, (ax, ay), (fx, fy)

        def draw_leg(kind, side, col, mask_out):
            anchor, (ax, ay), (fx, fy) = leg(kind, side)
            S = SS
            if kind[0] == "F":
                upper, lower = (sh - 0.10 * D) * 0.50, (sh - 0.10 * D) * 0.52
                paw = 26
                wrist = (fx - 3, fy + paw * 0.55 + 6)
                elbow = None
                A = (ax, ay)
                # screen coordinates for IK (y down)
                a_s, w_s = (A[0], -A[1]), (wrist[0], -wrist[1])
                j = _ik2(upper, lower, a_s, w_s, bend=+1 if True else -1)
                elbow = (j[0], -j[1])
                chain = [(ax, ay), elbow, wrist, (fx + 2, fy + 8)]
                rad = [30 * (D / 125), 17, 12, 13] if kind[0] == "F" else None
            else:
                up, lo = (hh) * 0.52, (hh) * 0.46
                mt = 56
                hock_target_x = fx - 0.2 * mt
                hock = (fx - 30 * (1 if fy < 4 else 0.6), fy + mt * (0.92 if fy < 4 else 0.8))
                a_s, h_s = (ax, -ay), (hock[0], -hock[1])
                j = _ik2(up, lo, a_s, h_s, bend=-1)
                knee = (j[0], -j[1])
                chain = [(ax, ay), knee, hock, (fx, fy + 8)]
                rad = [40 * (D / 125), 20, 11, 12]
            # make the thickness scale a bit with species size
            k = sp.get('lk', D / 125.0)
            if kind[0] == "F":
                rad = [27 * k, 16 * k, 11.5 * k, 12 * k]
            else:
                rad = [40 * k, 18 * k, 10.5 * k, 11.5 * k]
            pts = [self.P(*c) for c in chain]
            # sample the chain smoothly
            sm = _smooth(pts, closed=False, n=10)
            n = len(sm)
            radii = []
            # radius by arc position through the 3 segments
            for i in range(n):
                t = i / max(1, n - 1) * (len(rad) - 1)
                a = int(min(len(rad) - 2, t))
                radii.append(rad[a] + (rad[a + 1] - rad[a]) * (t - a))
            self.stamp_chain(mask_out, sm, radii)
            # paw
            px, py = self.P(fx + 8, fy + 6)
            pw = (23 * k + 4) * SS
            ph = (12 * k + 3) * SS
            ImageDraw.Draw(mask_out).ellipse([px - pw, py - ph - 2 * SS, px + pw * 0.9, py + ph], fill=255)
            return chain, (fx, fy)

        lay_parts = []
        # ---- far legs ----
        for kind, side in (("H", "L"), ("F", "L")):
            m = self.layer()
            chain, foot = draw_leg(kind, side, None, m)
            col = tuple(int(c * 0.70) for c in sp["body"])
            dk = sp["dark"]
            if sp.get("mark") == "socks":
                col = tuple(int(c * 0.6) for c in dk)
            else:
                col = tuple(int(c * 0.66) for c in sp["body"])
            self.paint(canvas, m, col, shade=0.8, edge=0.5)
            self.toes(canvas, foot, far=True)
        # ---- tail ----
        self.tail(canvas, phase, standing, rnd)
        # ---- body ----
        body = self.layer()
        hb = hh + 0.55 * D
        top = [(-0.30 * L, hh + 0.05 * D), (-0.22 * L, hh + 0.36 * D), (0.02 * L, hh + 0.52 * D),
               (0.30 * L, hb - 0.02 * D + 0.1 * (sh - hh)), (0.62 * L, hb + 0.44 * (sh - hh) + 0.02 * D),
               (L - 0.02 * L, sh + 0.55 * D), (L + 0.20 * D, sh + 0.40 * D)]
        front = [(L + 0.40 * D, sh + 0.02 * D), (L + 0.36 * D, sh - 0.40 * D), (L + 0.06 * D, sh - 0.66 * D)]
        tk = sp.get('tuck', 0.0)
        bottom = [(L - 0.30 * D, sh - 0.70 * D), (0.66 * L, hh - 0.30 * D + 0.30 * D * tk), (0.34 * L, hh - 0.40 * D + 0.45 * D * tk),
                  (0.08 * L, hh - 0.28 * D + 0.30 * D * tk)]
        back = [(-0.16 * L, hh - 0.10 * D), (-0.28 * L, hh + 0.02 * D)]
        if sp["ruff"] > 0.4:
            zz = []
            for i, (x, y) in enumerate(front + bottom[:1]):
                zz.append((x + (7 if i % 2 else 0) * sp["ruff"], y - (6 if i % 2 else 0)))
            fz = []
            x0, y0 = L + 0.38 * D, sh - 0.05 * D
            x1, y1 = L + 0.02 * D, sh - 0.66 * D
            for i in range(9):
                t = i / 8
                fz.append((x0 + (x1 - x0) * t + (9 if i % 2 == 0 else -1) * sp["ruff"], y0 + (y1 - y0) * t - (0 if i % 2 == 0 else 7)))
            front = fz
        outline = top + front + bottom + back
        if sp["ruff"] > 0.5:
            # fluffy chest tufts
            outline = self.tufts(outline, 3, 4, sp["ruff"] * 9)
        pts = [self.P(x, y + bob) for x, y in outline]
        sm = _smooth(pts, closed=True, n=12)
        self.poly(body, sm)
        bd = ImageDraw.Draw(body)
        # haunch (thigh) and shoulder masses so the legs grow out of the body
        hx0, hy0 = self.P(-0.02 * L, hh + 0.02 * D + bob)
        rx, ry = 0.44 * D * SS, 0.52 * D * SS
        bd.ellipse([hx0 - rx, hy0 - ry, hx0 + rx, hy0 + ry], fill=255)
        sx0, sy0 = self.P(L + 0.02 * D, sh + 0.04 * D + bob)
        rx, ry = 0.40 * D * SS, 0.50 * D * SS
        bd.ellipse([sx0 - rx, sy0 - ry, sx0 + rx, sy0 + ry], fill=255)
        self.poly(body, self.neck_poly(phase, standing, bob))
        # belly colour on the lower third + chest
        strip = int(0.30 * D * SS)
        under = ImageChops.subtract(body, ImageChops.offset(body, 0, -strip))
        under = under.filter(ImageFilter.GaussianBlur(3 * SS)).point(lambda v: 255 if v > 128 else 0)
        under = ImageChops.multiply(under, body)
        if sp.get("mark") in ("socks",):
            pass
        # dark saddle on the back for wolf / hyena
        self.paint(canvas, body, base_col, shade=0.76, light=1.12, edge=0.55, under=under, mottle=True)
        self.body_marks(canvas, body, rnd, bob)
        arcs = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ad = ImageDraw.Draw(arcs)
        ac = tuple(int(c * 0.70) for c in base_col) + (150,)
        cx1, cy1 = self.P(-0.02 * L, hh + 0.02 * D + bob)
        e1 = (0.50 * D * SS, 0.60 * D * SS)
        ad.arc([cx1 - e1[0], cy1 - e1[1], cx1 + e1[0], cy1 + e1[1]], -70, 75, fill=ac, width=int(3 * SS))
        cx2, cy2 = self.P(L + 0.02 * D, sh + 0.04 * D + bob)
        e2 = (0.44 * D * SS, 0.56 * D * SS)
        ad.arc([cx2 - e2[0], cy2 - e2[1], cx2 + e2[0], cy2 + e2[1]], 100, 250, fill=ac, width=int(3 * SS))
        arcs.putalpha(ImageChops.multiply(arcs.split()[3], body))
        canvas.alpha_composite(arcs)
        self.fur_strokes(canvas, body, base_col, 420, ang=100, length=20, seed=3 + int(phase * 10))
        # ---- near legs ----
        for kind, side in (("H", "R"), ("F", "R")):
            m = self.layer()
            chain, foot = draw_leg(kind, side, None, m)
            m = ImageChops.subtract(m, body.filter(ImageFilter.MinFilter(2 * SS + 1)))      # the top of the leg melts into the body
            col = sp["body"]
            if sp.get("mark") == "socks":
                col = tuple(int(c * 0.75) for c in sp["dark"])
            elif sp["body"][0] > 150 and sp.get("mark") in ("spots", "stripes", "rosettes"):
                col = tuple(int(c * 0.98) for c in sp["body"])
            else:
                col = tuple(int(c * 0.86) for c in sp["body"])
            under_leg = None
            self.paint(canvas, m, col, shade=0.76, edge=0.5, under=None, mottle=True)
            self.leg_marks(canvas, m, chain, kind, rnd)
            self.toes(canvas, foot, far=False)
        # ---- neck + head ----
        self.head(canvas, phase, standing, bob, rnd)
        return canvas

    def tufts(self, outline, i0, i1, amp):
        out = []
        for i, p in enumerate(outline):
            out.append(p)
            if i0 <= (i - len(outline) + 10) < i1 + 8 and i % 1 == 0 and False:
                pass
        return out

    def toes(self, canvas, foot, far):
        k = self.sp["D"] / 125.0
        fx, fy = foot
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        col = (28, 22, 20, 190 if not far else 120)
        for i in range(3):
            x, y = self.P(fx + 6 + i * 8 * k + 4, fy + 5)
            d.line([x, y - 9 * SS, x + 1 * SS, y + 2 * SS], fill=col, width=max(1, int(1.8 * SS)))
        canvas.alpha_composite(lay)

    def tail(self, canvas, phase, standing, rnd):
        sp = self.sp
        kind, ln, th = sp["tail"]
        L = sp["L"]
        sway = 0 if standing else math.sin(phase * 2 * math.pi)
        base = (-0.26 * L, sp["hh"] + 0.12 * sp["D"])
        cp = {"long": [(0, 0), (-0.10, 0.03), (-0.24, -0.02), (-0.38, -0.12), (-0.50, -0.26), (-0.60, -0.31)],
              "bush": [(0, 0), (-0.10, -0.01), (-0.22, -0.07), (-0.34, -0.17), (-0.44, -0.30)],
              "short": [(0, 0), (-0.07, -0.03), (-0.13, -0.09)]}[kind]
        scale = ln / 330.0 * (330.0 / L) if kind == "long" else ln / 190.0 * (270.0 / L)
        pts = []
        m = len(cp)
        for i, (cx, cy) in enumerate(cp):
            t = i / (m - 1)
            pts.append((base[0] + cx * L * scale, base[1] + cy * L * scale + sway * 0.05 * L * t * scale))
        n = len(pts)
        sc = [self.P(*p) for p in pts]
        sm = _smooth(sc, closed=False, n=8)
        m = self.layer()
        rad = []
        for i in range(len(sm)):
            t = i / (len(sm) - 1)
            if kind == "bush":
                r = th * (0.5 + 1.35 * math.sin(min(1.0, t / 0.85) * math.pi) ** 0.8) * (1 - 0.9 * max(0, t - 0.80) / 0.20) + 1.5
            elif kind == "long":
                r = th * (1.0 - 0.18 * t) * (1.25 if t > 0.88 else 1)
            else:
                r = th * (1 - 0.4 * t)
            rad.append(r)
        self.stamp_chain(m, sm, rad)
        col = tuple(int(c * 0.9) for c in sp["body"])
        self.paint(canvas, m, col, shade=0.76, edge=0.5)
        # tip colour
        tipc = sp.get("tip") or sp["dark"] if sp["tail"][0] in ("bush", "long") else None
        if tipc:
            tm = self.layer()
            k0 = int(len(sm) * (0.80 if kind == "bush" else 0.88))
            self.stamp_chain(tm, sm[k0:], rad[k0:])
            tm = ImageChops.multiply(tm, m)
            self.paint(canvas, tm, tuple(int(0.2*a+0.8*b) for a,b in zip(tipc, sp['belly'] if kind == 'bush' and not sp.get('tip') else tipc)), shade=0.8, edge=0.9)
        if kind == "long" and sp.get("mark") in ("spots", "rosettes", "stripes"):
            lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for i in range(6, len(sm) - 6, 14):
                x, y = sm[i]
                r = rad[i] * 1.0
                d.ellipse([x - r * 0.35, y - r, x + r * 0.35, y + r], fill=sp["dark"] + (255,))
            lay.putalpha(ImageChops.multiply(lay.split()[3], m))
            canvas.alpha_composite(lay)

    def body_marks(self, canvas, body, rnd, bob):
        sp = self.sp
        mk = sp.get("mark")
        if not mk or mk == "socks":
            return
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        dk = sp["dark"] + (235,)
        L, hh, sh, D = sp["L"], sp["hh"], sp["sh"], sp["D"]
        r2 = random.Random(11)
        if mk in ("spots", "rosettes"):
            for _ in range(62 if mk == "spots" else 70):
                x = r2.uniform(-0.28 * L, L + 0.1 * D)
                y = r2.uniform(hh - 0.2 * D, sh + 0.55 * D)
                sx, sy = self.P(x, y + bob)
                r = r2.uniform(5.0, 10.5 if mk == "spots" else 12) * SS
                if mk == "spots":
                    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=dk)
                else:
                    d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=dk, width=int(3 * SS))
                    d.ellipse([sx - r * 0.35, sy - r * 0.35, sx + r * 0.35, sy + r * 0.35], fill=(120, 80, 36, 200))
        elif mk == "stripes":
            for i in range(26):
                x = -0.30 * L + i * (1.38 * L) / 26 + r2.uniform(-8, 8)
                y0 = sh + 0.62 * D + r2.uniform(-4, 4)
                ln = r2.uniform(0.45, 1.25) * D
                lean = r2.uniform(-24, -6)
                w0 = r2.uniform(5, 10) * SS
                pts = []
                for j in range(6):
                    t = j / 5
                    pts.append(self.P(x + lean * t + 6 * math.sin(t * 3 + i), y0 - t * ln))
                # tapered stripe: wide at the spine, pointed below
                for j in range(5):
                    ww = w0 * (1 - j / 5) ** 0.8
                    d.line([pts[j], pts[j + 1]], fill=dk, width=max(1, int(ww)))
            # a few short broken stripes lower on the flank
            for i in range(14):
                x = -0.2 * L + r2.uniform(0, 1.3 * L)
                y = hh - 0.05 * D + r2.uniform(-0.3, 0.4) * D
                a1 = self.P(x, y)
                a2 = self.P(x - r2.uniform(8, 22), y - r2.uniform(14, 34))
                d.line([a1, a2], fill=dk, width=int(r2.uniform(3, 6) * SS))
        lay.putalpha(ImageChops.multiply(lay.split()[3], body))
        canvas.alpha_composite(lay)

    def leg_marks(self, canvas, m, chain, kind, rnd):
        sp = self.sp
        mk = sp.get("mark")
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        r2 = random.Random(5 + (1 if kind[0] == "F" else 0))
        if mk in ("spots", "rosettes"):
            for _ in range(14):
                t = r2.uniform(0.05, 0.8)
                seg = min(len(chain) - 2, int(t * (len(chain) - 1)))
                a, b = chain[seg], chain[seg + 1]
                x, y = a[0] + (b[0] - a[0]) * r2.random() + r2.uniform(-5, 5), a[1] + (b[1] - a[1]) * r2.random()
                sx, sy = self.P(x, y)
                r = r2.uniform(2.6, 5.0) * SS
                d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=sp["dark"] + (230,))
        elif mk == "stripes":
            for i in range(4):
                a, b = chain[1], chain[2]
                t = 0.15 + i * 0.22
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                sx, sy = self.P(x, y)
                d.line([sx - 13 * SS, sy - 3 * SS, sx + 13 * SS, sy + 3 * SS], fill=sp["dark"] + (235,), width=int(5 * SS))
        elif mk == "socks":
            d.rectangle([0, 0, self.W, self.H], fill=(0, 0, 0, 0))
        lay.putalpha(ImageChops.multiply(lay.split()[3], m))
        canvas.alpha_composite(lay)

    def head_pos(self, phase, standing, bob):
        sp = self.sp
        L, sh, D = sp["L"], sp["sh"], sp["D"]
        bobh = (0 if standing else 3.5 * math.sin(phase * 4 * math.pi + 0.8))
        nb = (L + 0.10 * D, sh + 0.40 * D + bob)
        nl = sp["neck"]
        return nb, nb[0] + sp.get('nfw', 0.78) * nl + 0.20 * sp["head"], nb[1] + sp.get('nup', 0.22) * nl + bobh

    def neck_poly(self, phase, standing, bob):
        """A tapered neck that flows from the withers/chest into the skull (added to the body mask, so there is no seam)."""
        sp = self.sp
        L, sh, D, hr = sp["L"], sp["sh"], sp["D"], sp["head"]
        nb, hx, hy = self.head_pos(phase, standing, bob)
        mx, my = (nb[0] + hx) / 2, (nb[1] + hy) / 2
        wb = 0.50 * D            # half thickness at the base
        wm = 0.50 * D + 0.04 * hr
        top = [(L - 0.30 * D, sh + 0.45 * D + bob), (L - 0.02 * D, sh + 0.62 * D + bob), (mx - 0.10 * hr, my + wm * 0.95), (hx - 0.78 * hr, hy + 0.60 * hr)]
        bot = [(hx - 0.40 * hr, hy - 0.78 * hr), (mx + 0.28 * hr, my - wm * 0.95), (L + 0.38 * D, sh - 0.12 * D + bob), (L + 0.20 * D, sh - 0.55 * D + bob), (L - 0.20 * D, sh - 0.40 * D + bob)]
        return _smooth([self.P(x, y) for x, y in top + bot], True, 12)

    def head(self, canvas, phase, standing, bob, rnd):
        sp = self.sp
        nb, hx, hy = self.head_pos(phase, standing, bob)
        hr = sp["head"]
        hxp, hyp = self.P(hx, hy)
        R = hr * SS
        s = sp["snout"] / hr          # snout length in head radii
        feline = sp["ear"][0] == "round"

        def hp(x, y):
            return (hxp + x * R, hyp + y * R)

        # --- head outline: forehead -> bridge -> nose -> lips -> chin -> jaw -> cheek -> skull
        if feline:
            pts = [(-0.80, -0.50), (-0.35, -0.90), (0.20, -0.88), (0.62, -0.62), (0.62 + 0.45 * s, -0.46), (0.70 + s, -0.30), (0.80 + s, -0.12),
                   (0.74 + s, 0.10), (0.55 + 0.7 * s, 0.30), (0.48 + 0.6 * s, 0.52), (0.20 + 0.3 * s, 0.70), (-0.20, 0.82), (-0.70, 0.78), (-1.00, 0.35)]
        else:
            pts = [(-0.80, -0.45), (-0.35, -0.90), (0.18, -0.88), (0.52, -0.66), (0.50 + 0.5 * s, -0.40), (0.62 + s, -0.22), (0.72 + s, -0.10),
                   (0.68 + s, 0.10), (0.50 + 0.7 * s, 0.26), (0.40 + 0.6 * s, 0.44), (0.15 + 0.3 * s, 0.60), (-0.25, 0.80), (-0.75, 0.88), (-1.02, 0.35)]
        sk = self.layer()
        ImageDraw.Draw(sk).polygon(_smooth([hp(*q) for q in pts], True, 10), fill=255)
        # cheek ruff for canids (jagged fur tufts at the back of the cheek)
        if sp["ruff"] > 0.5:
            ch = [hp(-0.55, 0.30), hp(-1.12, 0.45), hp(-0.92, 0.62), hp(-1.15, 0.85), hp(-0.7, 0.88), hp(-0.55, 1.08), hp(-0.2, 0.9), hp(0.0, 0.6)]
            ImageDraw.Draw(sk).polygon(ch, fill=255)
        # light muzzle + chin + throat
        mz = self.layer()
        mzp = [hp(0.15, 0.00), hp(0.55 + 0.7 * s, 0.00), hp(0.80 + s, 0.10), hp(0.55 + 0.7 * s, 0.30), hp(0.48 + 0.6 * s, 0.52), hp(0.1, 0.78), hp(-0.7, 0.95), hp(-0.7, 0.4)]
        ImageDraw.Draw(mz).polygon(_smooth(mzp, True, 6), fill=255)
        mz = mz.filter(ImageFilter.GaussianBlur(2.2 * SS)).point(lambda v: 255 if v > 128 else 0)
        mz = ImageChops.multiply(mz, sk)
        # --- ears
        et, es = sp["ear"]
        ear = self.layer()
        inner = self.layer()
        if et == "point":
            tri = [hp(-0.62, -0.50), hp(-0.40, -0.55 - es / hr * 1.25), hp(0.12, -0.74)]
            ImageDraw.Draw(ear).polygon(_smooth(tri, True, 6), fill=255)
            ti = [hp(-0.50, -0.58), hp(-0.38, -0.55 - es / hr * 0.95), hp(0.02, -0.72)]
            ImageDraw.Draw(inner).polygon(_smooth(ti, True, 6), fill=255)
            icol = (70, 46, 48)
        else:
            cx, cy = hp(-0.45, -0.86)
            r = es * SS * 0.72
            ImageDraw.Draw(ear).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
            r2 = r * 0.52
            ImageDraw.Draw(inner).ellipse([cx - r2 * 0.9, cy - r2 * 0.7, cx + r2 * 0.9, cy + r2 * 1.15], fill=255)
            icol = (44, 32, 32)
        self.paint(canvas, ear, tuple(int(c * 0.86) for c in sp["body"]), shade=0.75, edge=0.45)
        self.paint(canvas, inner, icol, shade=0.85, edge=0.8)
        self.paint(canvas, sk, sp["body"], shade=0.78, edge=0.5, under=mz, thick=0.8)
        self.fur_strokes(canvas, sk, sp["body"], 70, ang=0, length=11, seed=9, spread=40)
        # --- markings
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        dk = sp["dark"] + (255,)
        if sp.get("mark") == "socks":
            d.polygon([hp(0.42 + 0.6 * s, -0.40), hp(0.66 + s, -0.22), hp(0.60 + s, -0.05), hp(0.42 + 0.5 * s, -0.12)], fill=dk)
        if sp.get("tear"):
            # a tapering tear line from the inner eye corner down to the lip
            t0, t1, t2 = hp(0.44, -0.20), hp(0.40 + 0.2 * s, 0.14), hp(0.50 + 0.5 * s, 0.28)
            d.polygon([(t0[0] - 3.6 * SS, t0[1]), (t0[0] + 3.6 * SS, t0[1]), (t1[0] + 3 * SS, t1[1]), (t2[0] + 1 * SS, t2[1]), (t1[0] - 2.4 * SS, t1[1])], fill=dk)
        if sp.get("mark") in ("spots", "rosettes"):
            r3 = random.Random(2)
            for _ in range(22):
                x, y = r3.uniform(-0.85, 0.35), r3.uniform(-0.8, 0.15)
                px, py = hp(x, y)
                r = r3.uniform(1.4, 2.8) * SS
                d.ellipse([px - r, py - r, px + r, py + r], fill=sp["dark"] + (225,))
            for i in range(3):      # whisker-pad dots
                for j in range(2):
                    px, py = hp(0.40 + 0.35 * s + j * 0.12 + i * 0.05, 0.02 + i * 0.07)
                    d.ellipse([px - 1.2 * SS, py - 1.2 * SS, px + 1.2 * SS, py + 1.2 * SS], fill=(50, 38, 36, 190))
        if sp.get("mark") == "stripes":
            for i in range(4):
                x0 = -0.7 + i * 0.30
                a, b2 = hp(x0, -0.92), hp(x0 + 0.14, -0.30)
                d.polygon([(a[0] - 2 * SS, a[1]), (a[0] + 2 * SS, a[1]), (b2[0], b2[1])], fill=dk)
            for i in range(3):
                a, b2 = hp(0.2 + i * 0.2, 0.12 + i * 0.08), hp(-0.25 + i * 0.1, 0.22 + i * 0.12)
                d.line([a, b2], fill=dk, width=int(3.2 * SS))
        lay.putalpha(ImageChops.multiply(lay.split()[3], sk))
        canvas.alpha_composite(lay)
        # --- features: nose, mouth, eye
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        nx, ny = hp(0.80 + s, -0.16)
        nw = 0.20 * R if feline else 0.17 * R
        nose = [(nx - nw * 1.4, ny - nw * 0.9), (nx + nw * 0.1, ny - nw * 0.7), (nx + nw * 0.35, ny - nw * 0.1), (nx - nw * 0.2, ny + nw * 0.8), (nx - nw * 1.3, ny + nw * 0.3)]
        d.polygon(_smooth(nose, True, 6), fill=sp["nose"] + (255,))
        d.ellipse([nx - nw * 0.95, ny - nw * 0.6, nx - nw * 0.35, ny - nw * 0.25], fill=(210, 210, 215, 130))
        # philtrum + mouth line with the corner lifted a little under the eye
        m0 = hp(0.78 + s, -0.02)
        mouth = [m0, hp(0.72 + 0.9 * s, 0.14), hp(0.50 + 0.6 * s, 0.22), hp(0.25 + 0.3 * s, 0.26), hp(0.02, 0.22), hp(-0.10, 0.12)]
        d.line([(nx - nw * 0.2, ny + nw * 0.7), m0], fill=(26, 20, 20, 255), width=int(1.8 * SS))
        d.line(_smooth(mouth, False, 8), fill=(26, 20, 20, 255), width=int(2.0 * SS), joint="curve")
        # eye
        ex, ey = hp(0.28 if feline else 0.22, -0.36)
        ew, eh = R * 0.27, R * 0.135
        almond = [(ex - ew, ey + eh * 0.55), (ex - ew * 0.35, ey - eh * 0.95), (ex + ew * 0.55, ey - eh * 0.95), (ex + ew * 1.05, ey - eh * 0.1), (ex + ew * 0.35, ey + eh * 0.95), (ex - ew * 0.45, ey + eh * 0.95)]
        d.polygon(_smooth(almond, True, 8), fill=(244, 238, 222, 255))
        # iris + pupil clipped to the almond
        eyeL = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(eyeL).polygon(_smooth(almond, True, 8), fill=255)
        iris = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        di = ImageDraw.Draw(iris)
        ir = eh * 1.25
        icx, icy = ex + ew * 0.18, ey + eh * 0.05
        di.ellipse([icx - ir, icy - ir, icx + ir, icy + ir], fill=sp["eye"] + (255,))
        di.ellipse([icx - ir * 0.78, icy - ir * 0.2, icx + ir * 0.78, icy + ir], fill=tuple(int(c * 0.72) for c in sp["eye"]) + (140,))
        di.ellipse([icx - ir * 0.32, icy - ir * 0.62, icx + ir * 0.32, icy + ir * 0.62], fill=(10, 8, 8, 255))
        di.ellipse([icx - ir * 0.62, icy - ir * 0.62, icx - ir * 0.14, icy - ir * 0.16], fill=(255, 255, 255, 240))
        iris.putalpha(ImageChops.multiply(iris.split()[3], eyeL))
        d.line(_smooth(almond[:4], False, 8), fill=(18, 12, 12, 255), width=int(2.4 * SS))          # upper lid
        d.line([almond[0], hp(0.28 - 0.95, -0.42)] if False else [almond[0], (almond[0][0] - R * 0.16, almond[0][1] + R * 0.02)], fill=(18, 12, 12, 255), width=int(1.8 * SS))
        d.line([almond[3], (almond[3][0] + R * 0.04, almond[3][1] + R * 0.06)], fill=(18, 12, 12, 200), width=int(1.6 * SS))
        # a soft brow ridge, not a frown
        bx0, by0 = hp(0.02, -0.62)
        bx1, by1 = hp(0.58, -0.58)
        d.line([(bx0, by0), ((bx0 + bx1) / 2, by0 - R * 0.05), (bx1, by1)], fill=(24, 18, 16, 110), width=int(2.4 * SS))
        canvas.alpha_composite(lay)
        canvas.alpha_composite(iris)
        lay2 = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d2 = ImageDraw.Draw(lay2)
        d2.line(_smooth(almond[:4], False, 8), fill=(18, 12, 12, 255), width=int(2.4 * SS))
        canvas.alpha_composite(lay2)

    # ---- finishing: off-white outline, downsample ----
    def finish(self, canvas):
        a = canvas.split()[3]
        a = a.point(lambda v: 255 if v > 100 else 0)
        grown = a.filter(ImageFilter.MaxFilter(2 * int(1.6 * SS) + 1))
        rim = ImageChops.subtract(grown, a)
        out = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ol = Image.new("RGBA", canvas.size, (236, 232, 222, 235))
        ol.putalpha(rim)
        out.alpha_composite(ol)
        out.alpha_composite(canvas)
        out = out.resize((out.width // SS, out.height // SS), Image.LANCZOS)
        return out


def make_frames(name, n=8):
    sp = SPECIES[name]
    pa = Painter(sp)
    frames = []
    standing = pa.finish(pa.render(0.0, standing=True))
    frames.append(standing)
    for i in range(n):
        frames.append(pa.finish(pa.render(i / n)))
    # one common crop: feet on the same bottom line
    bb = None
    for f in frames:
        b = f.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    return [f.crop(bb) for f in frames]


def write_sprites(name, frames, width=1000.0, wind=1.0):
    parts = []
    for f in frames:
        b = io.BytesIO()
        f.save(b, "WEBP", lossless=True, quality=100, method=6)
        parts.append(base64.b64encode(b.getvalue()).decode())
    fn = f"{name}sprites.py"
    with open(fn, "w") as fh:
        fh.write(f'"""Code-drawn painted-look {name}: {len(frames)} poses (first = standing), facing right. Made by paintanimals.py."""\n')
        fh.write(f"WIDTH = {width}\nWIND = {wind}\nFRAMES_B64 = [\n" + ",\n".join('"' + p + '"' for p in parts) + "\n]\n")
    return fn


def preview(name, frames):
    bg = Image.new("RGBA", (frames[0].width * 3, frames[0].height), (40, 50, 60, 255))
    for i, k in enumerate([0, 2, 5]):
        bg.alpha_composite(frames[k], (i * frames[0].width, 0))
    bg.save(f"{name}_preview.png")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "--list":
        print(" ".join(SPECIES))
        sys.exit(0)
    for nm in [a for a in sys.argv[1:] if not a.startswith('--')]:
        fr = make_frames(nm)
        preview(nm, fr)
        if "--nowrite" not in sys.argv:
            print(write_sprites(nm, fr))
