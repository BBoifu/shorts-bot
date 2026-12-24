"""Landmark pose morph for the painted wolf (DEV ONLY, Step 5 experiment).

Idea: every painted pose has ~32 hand-marked anatomy points. To go from pose A to pose B we do NOT fade two pictures.
We build the in-between *skeleton* (limbs turn about their joints and keep their length, the head turns as one piece, the spine may
compress), warp BOTH pictures onto that in-between skeleton and blend them. Paws can be pinned to the ground (2-bone-style IK), so a
planted paw never slides. Nothing here touches the artwork files; it only reads the poses.
World coordinates: x right, y DOWN, y = 0 is the ground (paw soles), so things above the ground have negative y.
"""
import json, math, os
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = json.load(open(os.path.join(HERE, "wolf_landmarks_raw.json")))
NAMES = RAW["names"]
POSES = [k for k in RAW if k not in ("_note", "names")]
HEAD_RIGID = ["nose", "head_top", "earN_tip", "earF_tip", "eye"]
HEAD_LOCAL = ["chin", "throat"]
LEGS = {"NF": ("shoulder", "NF_elbow", "NF_wrist", "NF_paw"), "FF": ("shoulder", "FF_elbow", "FF_wrist", "FF_paw"),
        "NH": ("hip", "NH_knee", "NH_hock", "NH_paw"), "FH": ("hip", "FH_knee", "FH_hock", "FH_paw")}
TAIL = ("tail_base", "tail_mid", "tail_tip")
LEG_JOINTS = {n for ch in LEGS.values() for n in ch[1:]}
LINEAR = [n for n in NAMES if n not in HEAD_RIGID + HEAD_LOCAL and n not in LEG_JOINTS and n not in TAIL[1:]]
PAWS = {"NF": "NF_paw", "FF": "FF_paw", "NH": "NH_paw", "FH": "FH_paw"}
KEY_PLANTED = {"walk": ("FF", "NH"), "crouch": ("NF", "FF", "NH", "FH"), "coil": ("NF", "FF", "FH"), "jump": ("NH", "FH"), "bite": ("NF", "FF", "NH")}

IMG = {}            # pose -> PIL RGBA (set by attach)
L = {}              # pose -> {name: np.array([x, y_ground])}  in pixels, y measured from the paw soles (negative = up)
GY = {}             # pose -> local y of the ground (paw soles), in image pixels
_TRI = {}


def attach(images):
    """images: {pose: PIL RGBA}. Snaps the paw points to the real paw soles and builds ground-based coordinates."""
    for p in POSES:
        IMG[p] = images[p].convert("RGBA")
        al = np.asarray(IMG[p].getchannel("A")) > 128
        pts = {n: np.array(v, float) for n, v in zip(NAMES, RAW[p])}
        for leg, pn in PAWS.items():
            x, y = pts[pn]
            x0, x1, y0, y1 = int(max(x - 16, 0)), int(min(x + 17, al.shape[1])), int(max(y - 14, 0)), int(min(y + 15, al.shape[0]))
            win = al[y0:y1, x0:x1]
            rows = np.nonzero(win.any(1))[0]
            if len(rows):
                yb = rows.max()
                xs = np.nonzero(win[max(yb - 3, 0):yb + 1].any(0))[0]
                pts[pn] = np.array([x0 + xs.mean(), y0 + yb + 0.5])
        gy = float(np.mean([pts[PAWS[l]][1] for l in KEY_PLANTED[p]]))      # the ground sits under the paws that carry the weight in that picture
        GY[p] = gy
        L[p] = {n: np.array([v[0], v[1] - gy]) for n, v in pts.items()}
        _TRI[p] = None


def _ang(v):
    return math.atan2(v[1], v[0])


def _lerp_ang(a, b, u):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + d * u


def interp(A, B, u, dxA=0.0, dxB=0.0, lift=0.0, pins=None, compress=0.0, tail_lag=0.0):
    """In-between skeleton (world coords). pins = {'NF': (x, y), ...}: those paws stay exactly there (legs bend to keep them)."""
    a = {n: L[A][n] + np.array([dxA, 0.0]) for n in NAMES}
    b = {n: L[B][n] + np.array([dxB, 0.0]) for n in NAMES}
    out = {}
    for n in LINEAR:
        out[n] = a[n] * (1 - u) + b[n] * u
    # head: five points move as one rigid piece (the head turns, it does not shrink); chin and throat move in the head's own frame
    ha = np.array([a[n] for n in HEAD_RIGID]); hb = np.array([b[n] for n in HEAD_RIGID])
    ca, cb = ha.mean(0), hb.mean(0)
    th = math.atan2(sum((p - ca)[0] * (q - cb)[1] - (p - ca)[1] * (q - cb)[0] for p, q in zip(ha, hb)), sum(np.dot(p - ca, q - cb) for p, q in zip(ha, hb)))
    th = (th + math.pi) % (2 * math.pi) - math.pi
    c = ca * (1 - u) + cb * u

    def rot(v, t):
        return np.array([v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t)])
    for n in HEAD_RIGID:
        out[n] = c + rot(a[n] - ca, th * u)
    for n in HEAD_LOCAL:
        la, lb = a[n] - ca, rot(b[n] - cb, -th)
        out[n] = c + rot(la * (1 - u) + lb * u, th * u)
    # limbs and tail: each bone turns about its joint and keeps (interpolated) length
    chains = dict(LEGS); chains["tail"] = TAIL
    lens = {}
    for key, ch in chains.items():
        p = out[ch[0]].copy(); ls = []
        for i in range(1, len(ch)):
            va, vb = a[ch[i]] - a[ch[i - 1]], b[ch[i]] - b[ch[i - 1]]
            ang = _lerp_ang(_ang(va), _ang(vb), u)
            if key == "tail":
                ang += tail_lag * (1.0 if i == 1 else 1.6)
            ln = np.hypot(*va) * (1 - u) + np.hypot(*vb) * u
            p = p + np.array([math.cos(ang), math.sin(ang)]) * ln
            out[ch[i]] = p.copy(); ls.append(ln)
        lens[key] = ls
    if compress:                                   # the body sinks onto bent legs (squash): everything above the paws moves down together
        for n in out:
            out[n] = out[n] + np.array([0.0, compress])
    if lift:
        for n in out:
            out[n] = out[n] + np.array([0.0, -lift])
    pinned = {}
    for leg, pin in (pins or {}).items():
        if pin is None:
            continue
        ch = LEGS[leg]
        pts = [out[n].copy() for n in ch]
        w_ = float(pin[2]) if len(pin) > 2 else 1.0
        if w_ <= 0.0:
            continue
        tgt = np.array(pin[:2], float) * w_ + pts[-1] * (1 - w_)         # w<1: the leg is only partly held (taking the weight / letting go)
        ls = lens[leg]
        root = pts[0]
        if np.hypot(*(tgt - root)) >= sum(ls) - 1e-6:          # cannot reach: straight leg toward the pin (the paw leaves the ground)
            d = (tgt - root) / (np.hypot(*(tgt - root)) + 1e-9)
            q = [root]
            for l_ in ls:
                q.append(q[-1] + d * l_)
            pinned[leg] = False
        else:
            q = [x.copy() for x in pts]
            for _ in range(24):
                q[-1] = tgt.copy()
                for i in range(len(q) - 2, -1, -1):
                    dd = q[i] - q[i + 1]; q[i] = q[i + 1] + dd / (np.hypot(*dd) + 1e-9) * ls[i]
                q[0] = root.copy()
                for i in range(1, len(q)):
                    dd = q[i] - q[i - 1]; q[i] = q[i - 1] + dd / (np.hypot(*dd) + 1e-9) * ls[i - 1]
            pinned[leg] = bool(np.hypot(*(q[-1] - tgt)) < 0.5) and w_ >= 0.999
        for n, v in zip(ch, q):
            out[n] = v
    out["_pinned"] = pinned
    return out


TORSO_PTS = ["nose", "head_top", "earN_tip", "earF_tip", "eye", "chin", "throat", "nape", "withers", "back_mid", "loin", "rump", "chest",
             "belly_front", "belly_rear", "tail_base", "shoulder", "hip"]
LEG_ORDER = ["NF", "NH", "FF", "FH"]                 # nearer legs first (they own the pixels they cover)
DRAW_ORDER = ["FH", "FF", "tail", "torso", "NH", "NF"]     # back to front
CAPS = {0: 30, 1: 24, 2: 20, 3: 30}                  # widest believable half-width at root, elbow/knee, wrist/hock, paw
_PARTS = {}


def _ray(al, c, n, cap):
    """How far the picture stays opaque from c along direction n (pixels)."""
    h, w = al.shape
    d = 0; miss = 0
    while d < cap:
        x, y = int(round(c[0] + n[0] * (d + 1))), int(round(c[1] + n[1] * (d + 1)))
        if not (0 <= x < w and 0 <= y < h) or al[y, x] < 0.5:
            miss += 1
            if miss >= 2:
                break
        else:
            miss = 0
        d += 1
    return max(d - miss + 1, 2)


def _normals(pts):
    """Unit normal at each joint of a chain (left of the travel direction)."""
    out = []
    n = len(pts)
    for i in range(n):
        a = pts[i] - pts[i - 1] if i > 0 else pts[1] - pts[0]
        b = pts[i + 1] - pts[i] if i < n - 1 else pts[i] - pts[i - 1]
        a = a / (np.hypot(*a) + 1e-9); b = b / (np.hypot(*b) + 1e-9)
        t = a + b
        t = t / (np.hypot(*t) + 1e-9)
        out.append(np.array([-t[1], t[0]]))
    return out


def _strip_pts(ch_pts, nrm, wl, wr):
    """Ladder points: for each joint (and a cap past the end) the left and right contour point."""
    P = []
    for c, n, l, r in zip(ch_pts, nrm, wl, wr):
        P.append(c + n * l); P.append(c - n * r)
    return P


def _build(p):
    if p in _PARTS:
        return _PARTS[p]
    im = IMG[p]; w, h = im.size
    al = np.asarray(im.getchannel("A")).astype(np.float32) / 255.0
    px = {n: np.array([v[0], v[1] + GY[p]]) for n, v in L[p].items()}          # source pixels
    parts = {}
    chains = dict(LEGS); chains["tail"] = TAIL
    owner = np.full((h, w), -1, np.int16)
    order = LEG_ORDER + ["tail"]
    for oi, key in enumerate(order):
        ch = chains[key]
        c = [px[n] for n in ch]
        # one extra cap rung beyond the last joint
        d_end = c[-1] - c[-2]; d_end = d_end / (np.hypot(*d_end) + 1e-9)
        cap_len = 9.0 if key != "tail" else 14.0
        c_all = c + [c[-1] + d_end * cap_len]
        if key != "tail":
            c_all[-2] = c[-1] + d_end * -5.0          # the paw point is the sole; measure the paw width a little above it
            c_all[-1] = c[-1] + d_end * 1.5
        nrm = _normals(c_all)
        wl, wr = [], []
        for j, (cj, nj) in enumerate(zip(c_all, nrm)):
            cap = CAPS[min(j, 3)] if key != "tail" else 34
            if key != "tail" and j >= len(c_all) - 2:
                cap = CAPS[3]
            wl.append(_ray(al, cj, nj, cap)); wr.append(_ray(al, cj, -nj, cap))
        # smooth the widths a little so one rough measurement cannot pinch the strip
        wl2 = [wl[0]] + [0.25 * wl[i - 1] + 0.5 * wl[i] + 0.25 * wl[i + 1] for i in range(1, len(wl) - 1)] + [wl[-1]]
        wr2 = [wr[0]] + [0.25 * wr[i - 1] + 0.5 * wr[i] + 0.25 * wr[i + 1] for i in range(1, len(wr) - 1)] + [wr[-1]]
        wl2 = [x + WPAD for x in wl2]; wr2 = [x + WPAD for x in wr2]
        P = _strip_pts(c_all, nrm, wl2, wr2)
        P = np.array(P)
        tris = []
        for j in range(len(c_all) - 1):
            l0, r0, l1, r1 = 2 * j, 2 * j + 1, 2 * j + 2, 2 * j + 3
            tris += [[l0, r0, l1], [r0, r1, l1]]
        m = np.zeros((h, w), np.uint8)
        for t in tris:
            cv2.fillConvexPoly(m, np.round(P[t]).astype(np.int32), 1)
        m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        sel = (m > 0) & (owner < 0)
        owner[sel] = oi
        parts[key] = {"kind": "strip", "chain": ch, "n_rungs": len(c_all), "wl": wl2, "wr": wr2, "tris": np.array(tris), "src": P,
                      "cap": (cap_len, key), "mask_idx": oi}
    for key in order:
        parts[key]["mask"] = (owner == parts[key]["mask_idx"]).astype(np.float32)
    # torso + head: Delaunay mesh over the body landmarks, with anchors pushed out from the hull
    from scipy.spatial import Delaunay, ConvexHull
    bp = np.array([px[n] for n in TORSO_PTS])
    hull = ConvexHull(bp); cen = bp.mean(0)
    anch = []
    for v in bp[hull.vertices]:
        d = v - cen; anch.append(v + d / (np.hypot(*d) + 1e-9) * ANCH)
    anch = np.array(anch)
    pts = np.vstack([bp, anch])
    tris = Delaunay(pts).simplices
    poly = np.round(anch).astype(np.int32)
    m = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(m, cv2.convexHull(poly), 1)
    parts["torso"] = {"kind": "mesh", "src": pts, "tris": tris, "mask": m.astype(np.float32), "n_body": len(bp), "n_anchor": len(anch), "hull_v": hull.vertices}
    _PARTS[p] = parts
    return parts


def _tris(p):
    return _build(p)


def _dst_points(p, lm, part_key):
    parts = _build(p)
    pt = parts[part_key]
    if part_key == "torso":
        nb = pt["n_body"]
        src_b = pt["src"][:nb]
        dst_b = np.array([lm[n] for n in TORSO_PTS])
        base_b = np.array([[v[0], v[1] - GY[p]] for v in src_b])
        disp = dst_b - base_b
        anch_src = pt["src"][nb:]
        out = [dst_b]
        for a_ in anch_src:
            ab = np.array([a_[0], a_[1] - GY[p]])
            d2 = ((base_b - ab) ** 2).sum(1) + 1.0
            wgt = 1.0 / d2 ** 1.5; wgt /= wgt.sum()
            out.append((ab + (wgt[:, None] * disp).sum(0))[None, :])
        return np.vstack(out)
    ch = pt["chain"]
    c = [lm[n] for n in ch]
    d_end = c[-1] - c[-2]; d_end = d_end / (np.hypot(*d_end) + 1e-9)
    cap_len, key = pt["cap"]
    c_all = list(c)
    if key != "tail":
        c_all = c + [c[-1] + d_end * -5.0, c[-1] + d_end * 1.5]
        c_all = c_all[:len(c) - 0] if False else c_all
    # the strip has len(c)+1 rungs in the source (joints + cap). legs: [shoulder, elbow, wrist, paw-5, paw+1.5]; keep the same layout
    if key != "tail":
        c_all = c[:-1] + [c[-1] + d_end * -5.0, c[-1] + d_end * 1.5]
    else:
        c_all = c + [c[-1] + d_end * cap_len]
    nrm = _normals(c_all)
    return np.array(_strip_pts(c_all, nrm, pt["wl"], pt["wr"]))


def _warp_part(arr, src, dst, tris, size, mask):
    W, H = size
    out = np.zeros((H, W, 4), np.float32)
    flips = 0
    arrm = arr * mask[..., None]
    for t in tris:
        s = src[t].astype(np.float32); d = dst[t].astype(np.float32)
        a_src = float((s[1] - s[0])[0] * (s[2] - s[0])[1] - (s[1] - s[0])[1] * (s[2] - s[0])[0])
        a_dst = float((d[1] - d[0])[0] * (d[2] - d[0])[1] - (d[1] - d[0])[1] * (d[2] - d[0])[0])
        if a_src * a_dst <= 0:
            flips += 1
            continue
        x, y, w, h = cv2.boundingRect(d)
        if w < 1 or h < 1 or x > W or y > H or x + w < 0 or y + h < 0:
            continue
        M = cv2.getAffineTransform(s, d - np.array([x, y], np.float32))
        patch = cv2.warpAffine(arrm, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        m = np.zeros((h, w), np.float32)
        cv2.fillConvexPoly(m, np.round((d - np.array([x, y], np.float32)) * 16).astype(np.int32), 1.0, lineType=cv2.LINE_AA, shift=4)
        xa, ya, xb, yb = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        if xb <= xa or yb <= ya:
            continue
        pm_ = patch[ya - y:yb - y, xa - x:xb - x]; mm = m[ya - y:yb - y, xa - x:xb - x, None]
        out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - mm) + pm_ * mm
    return out, flips


def warp_layers(p, lm, x0, y0, size):
    """Picture of pose p bent onto skeleton lm, one premultiplied float RGBA layer per part."""
    parts = _build(p)
    arr = np.asarray(IMG[p]).astype(np.float32) / 255.0
    arr[..., :3] *= arr[..., 3:4]
    layers = {}; flips = 0
    for key in DRAW_ORDER:
        pt = parts[key]
        dst = _dst_points(p, lm, key) - np.array([x0, y0])
        layers[key], f = _warp_part(arr, pt["src"], dst, pt["tris"], size, pt["mask"])
        flips += f
    return layers, flips


def warp(p, lm, x0, y0, size, tx=0.0):
    layers, flips = warp_layers(p, lm, x0, y0, size)
    out = np.zeros_like(layers["torso"])
    for key in DRAW_ORDER:
        out = out * (1 - layers[key][..., 3:4]) + layers[key]
    return out, flips


def _clean(out):
    a_ = out[..., 3:4]
    return out * (np.clip((a_ - 0.25) / 0.5, 0.0, 1.0) / np.maximum(a_, 1e-4))


ANCH = 70.0
WPAD = 2.0
LEG_WIN = (0.40, 0.60)      # legs and tail are shapes: they swap pictures quickly (no see-through double legs); body and head cross-fade smoothly


def to_image(arr):
    a = arr.copy(); al = a[..., 3:4]
    rgb = np.where(al > 1e-4, a[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray(np.clip(np.concatenate([rgb, al], 2) * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def frame(A, B, u, dxA=0.0, dxB=0.0, lift=0.0, pins=None, compress=0.0, tail_lag=0.0, bounds=(-60, -330, 520, 80), blend_u=None):
    """Render one in-between picture. Returns (PIL RGBA canvas, landmarks, info). canvas top-left = world (bounds[0], bounds[1])."""
    lm = interp(A, B, u, dxA, dxB, lift, pins, compress, tail_lag)
    x0, y0, x1, y1 = bounds
    size = (int(x1 - x0), int(y1 - y0))
    la, fa = warp_layers(A, lm, x0, y0, size)
    lb, fb = warp_layers(B, lm, x0, y0, size)
    s_body = ease(u) if blend_u is None else blend_u
    s_leg = ease((u - LEG_WIN[0]) / (LEG_WIN[1] - LEG_WIN[0])) if blend_u is None else blend_u
    out = np.zeros_like(la["torso"])
    for key in DRAW_ORDER:
        s_ = s_body if key == "torso" else s_leg
        out = out * (1 - (la[key] * (1 - s_) + lb[key] * s_)[..., 3:4]) + la[key] * (1 - s_) + lb[key] * s_
    out = _clean(out)
    wa = _clean(np.sum([la[k] for k in DRAW_ORDER], 0)); wb = _clean(np.sum([lb[k] for k in DRAW_ORDER], 0))
    return to_image(out), lm, {"flips": fa + fb, "alpha_a": np.clip(wa[..., 3], 0, 1), "alpha_b": np.clip(wb[..., 3], 0, 1), "s": s_body}
