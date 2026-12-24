"""Wolf action sequence for the Step 5 experiment: choreography (timing, root motion, paw pins) only. DEV ONLY.
walk -> crouch -> coil (anticipation) -> launch -> flight (rise, apex, fall) -> landing -> bite -> recover -> walk."""
import math
import numpy as np
import posemorph as pm

FPS = 30
PLANTED = {"walk": ("FF", "NH"), "crouch": ("NF", "FF", "NH", "FH"), "coil": ("NF", "FF", "FH"), "bite": ("NF", "FF", "NH")}
LEGS = ("NF", "FF", "NH", "FH")
STEP_WIN = (0.15, 0.80)


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def paw_x(key, leg, dx):
    return float(pm.L[key][leg + "_paw"][0] + dx)


def align_dx(A, dxA, B):
    d = [paw_x(A, l, dxA) - pm.L[B][l + "_paw"][0] for l in PLANTED[A] if l in PLANTED[B]]
    return float(np.mean(d)) if d else dxA


def body_align_dx(A, dxA, B):
    """Put B's body (withers/loin middle) where A's body is, for airborne transitions."""
    ca = (pm.L[A]["withers"] + pm.L[A]["loin"] + pm.L[A]["chest"]) / 3
    cb = (pm.L[B]["withers"] + pm.L[B]["loin"] + pm.L[B]["chest"]) / 3
    return float(dxA + ca[0] - cb[0])


# ---- keys on the timeline (seconds). world x offsets are decided here so that planted paws agree between neighbours.
T = {}
DX = {}
def init():
    """Call after posemorph.attach(): decides the world offsets so planted paws of neighbouring poses agree."""
    FLIGHT_DX = globals()["FLIGHT_DX"]
    DX["walk0"] = 0.0
    DX["crouch"] = align_dx("walk", DX["walk0"], "crouch")
    DX["coil"] = align_dx("crouch", DX["crouch"], "coil")
    # flight: the body travels this far between take-off and landing (ballistic: constant horizontal speed)
    pass
    DX["jump"] = body_align_dx("coil", DX["coil"], "jump")           # jump picture lined up on the coil body at take-off
    DX["bite_air"] = body_align_dx("jump", DX["jump"], "bite")
    DX["bite"] = DX["bite_air"] + FLIGHT_DX                           # where the bite picture stands after landing
    DX["walk1"] = align_dx("bite", DX["bite"], "walk")
    init_cur()



FLIGHT_DX = 150.0

CUR = {}


def _end_positions(A, dxA, B, dxB, cur):
    out = {}
    for leg in LEGS:
        pa = leg in PLANTED[A]; pb = leg in PLANTED[B]
        PB = paw_x(B, leg, dxB)
        if pa and pb:
            out[leg] = cur.get(leg, paw_x(A, leg, dxA)) if abs(cur.get(leg, paw_x(A, leg, dxA)) - PB) < 8.0 else PB
        elif pb:
            out[leg] = PB
    return out


def init_cur():
    CUR.clear()
    cur = {l: paw_x("walk", l, DX["walk0"]) for l in PLANTED["walk"]}
    CUR["hold_walk"] = dict(cur); CUR["walk_crouch"] = dict(cur)
    cur = _end_positions("walk", DX["walk0"], "crouch", DX["crouch"], cur)
    CUR["hold_crouch"] = dict(cur); CUR["crouch_coil"] = dict(cur)
    cur = _end_positions("crouch", DX["crouch"], "coil", DX["coil"], cur)
    CUR["hold_coil"] = dict(cur); CUR["launch"] = dict(cur)
    CUR["hold_bite"] = {l: paw_x("bite", l, DX["bite"]) for l in PLANTED["bite"]}
    CUR["recover"] = dict(CUR["hold_bite"])
    cur = _end_positions("bite", DX["bite"], "walk", DX["walk1"], dict(CUR["hold_bite"]))
    CUR["hold_walk2"] = dict(cur)


SEG = [  # name, t0, t1
    ("hold_walk", 0.00, 0.30), ("walk_crouch", 0.30, 1.00), ("hold_crouch", 1.00, 1.40), ("crouch_coil", 1.40, 2.10),
    ("hold_coil", 2.10, 2.40), ("launch", 2.40, 2.55), ("rise", 2.55, 3.00), ("fall", 3.00, 3.45), ("land", 3.45, 3.70),
    ("hold_bite", 3.70, 4.20), ("recover", 4.20, 5.10), ("hold_walk2", 5.10, 5.60)]
END = 5.60


def paw_pin_pos(key, leg, dx):
    return (paw_x(key, leg, dx), 0.0)


def ground_transition(A, dxA, B, dxB, v, cur=None):
    """pins for a ground-to-ground move, v in 0..1 through the move."""
    pins = {}
    for leg in LEGS:
        pa = leg in PLANTED[A]; pb = leg in PLANTED[B]
        PA = paw_pin_pos(A, leg, dxA); PB = paw_pin_pos(B, leg, dxB)
        if cur and leg in cur:
            PA = (cur[leg], 0.0)                                  # the paw is where it really stands now
        if pa and pb:
            if abs(PA[0] - PB[0]) < 8.0:
                pins[leg] = (PA[0], 0.0, 1.0)                 # stays exactly where it is (the next picture's paw is bent a few px to fit it)
            else:                                              # a real step: the paw lifts, travels, plants again
                k = smooth((v - STEP_WIN[0]) / (STEP_WIN[1] - STEP_WIN[0]))
                x = PA[0] + (PB[0] - PA[0]) * k
                lift = min(16.0, 3.0 + 0.2 * abs(PB[0] - PA[0])) * math.sin(math.pi * k) if 0 < k < 1 else 0.0
                pins[leg] = (x, -lift, 1.0)
        elif pa:                                               # leaving the ground: held until 25% then lets go smoothly
            pins[leg] = (PA[0], 0.0, 1.0 - smooth((v - 0.25) / 0.30))
        elif pb:                                               # arriving: free, then takes the weight over the last third
            pins[leg] = (PB[0], 0.0, smooth((v - 0.62) / 0.30))
    return pins


def describe(t):
    """Everything the renderer needs at time t: kwargs for pm.frame plus bookkeeping."""
    seg = next((s for s in SEG if s[1] <= t < s[2]), SEG[-1])
    name, t0, t1 = seg
    v = (t - t0) / (t1 - t0)
    d = {"seg": name, "t": t, "A": "walk", "B": "walk", "u": 0.0, "dxA": 0.0, "dxB": 0.0, "lift": 0.0, "compress": 0.0, "pins": {}, "tail_lag": 0.0}

    def hold(key, dx, extra=None):
        d.update(A=key, B=key, u=0.0, dxA=dx, dxB=dx)
        cur = CUR.get(name, {})
        d["pins"] = {l: (cur.get(l, paw_x(key, l, dx)), 0.0, 1.0) for l in PLANTED[key]}
        # a held pose is alive: a slow breath (about 1.2 px) and a gentle tail sway
        d["compress"] = 1.2 * math.sin(2 * math.pi * (t - t0) / 1.6)
        d["tail_lag"] = 0.05 * math.sin(2 * math.pi * (t - t0) / 1.9)
        if extra:
            d.update(extra)

    if name == "hold_walk":
        hold("walk", DX["walk0"])
    elif name == "walk_crouch":
        k = smooth(v)
        d.update(A="walk", B="crouch", u=k, dxA=DX["walk0"], dxB=DX["crouch"], pins=ground_transition("walk", DX["walk0"], "crouch", DX["crouch"], v, CUR["walk_crouch"]))
        d["compress"] = 2.0 * math.sin(math.pi * k)
    elif name == "hold_crouch":
        hold("crouch", DX["crouch"])
    elif name == "crouch_coil":
        k = smooth(v)
        d.update(A="crouch", B="coil", u=k, dxA=DX["crouch"], dxB=DX["coil"], pins=ground_transition("crouch", DX["crouch"], "coil", DX["coil"], v, CUR["crouch_coil"]))
        # anticipation: the body first sinks and rocks BACK a little, then gathers forward into the coil
        d["compress"] = 7.0 * math.sin(math.pi * min(1.0, v * 1.15)) ** 1.5
        d["tail_lag"] = -0.10 * math.sin(math.pi * v)
    elif name == "hold_coil":
        hold("coil", DX["coil"])
        d["compress"] = 3.0 + 1.5 * math.sin(2 * math.pi * (t - t0) / 0.28)        # the gathered body trembles with held energy
    elif name == "launch":
        # push-off: the body unfolds toward the jump picture while the hind paw is still on the ground
        k = smooth(v)
        dxj = DX["jump"]
        d.update(A="coil", B="jump", u=0.30 * k, dxA=DX["coil"], dxB=dxj)
        cu = CUR["launch"]
        d["pins"] = {"FH": (cu["FH"], 0.0, 1.0 - smooth((v - 0.55) / 0.45)),
                     "NF": (cu["NF"], 0.0, 1.0 - smooth((v - 0.15) / 0.5)),
                     "FF": (cu["FF"], 0.0, 1.0 - smooth((v - 0.15) / 0.5))}
        d["compress"] = 3.0 * (1 - k)
        d["lift"] = 6.0 * smooth((v - 0.5) / 0.5)
    elif name in ("rise", "fall"):
        tt = (t - 2.55) / (3.45 - 2.55)                         # 0..1 through the whole flight
        H = 78.0
        lift = 6.0 + (H - 6.0) * 4 * tt * (1 - tt) if tt < 1 else 0.0       # parabola, starts at the 6 px of the push-off
        x_common = FLIGHT_DX * tt                                # constant horizontal speed
        if name == "rise":
            u = 0.30 + 0.70 * smooth(v)
            d.update(A="coil", B="jump", u=u, dxA=DX["coil"] + x_common, dxB=DX["jump"] + x_common)
        else:
            d.update(A="jump", B="bite", u=0.92 * smooth(v), dxA=DX["jump"] + x_common, dxB=DX["bite_air"] + x_common)
        d["lift"] = lift
        d["tail_lag"] = (-0.12 if name == "rise" else 0.10) * math.sin(math.pi * v)
    elif name == "land":
        # touch-down: the bite picture takes the weight, the body sinks on bent legs and comes back up
        dxb = DX["bite"]
        d.update(A="jump", B="bite", u=0.92 + 0.08 * smooth(min(1.0, v * 3.0)), dxA=DX["jump"] + FLIGHT_DX, dxB=DX["bite_air"] + FLIGHT_DX)
        d["pins"] = {l: (*paw_pin_pos("bite", l, dxb), smooth(v * 4.0)) for l in PLANTED["bite"]}
        d["compress"] = 11.0 * math.sin(math.pi * min(1.0, v * 1.0)) ** 0.8 * (1 - 0.0 * v)
        d["lift"] = 0.0
        d["tail_lag"] = 0.16 * math.sin(math.pi * v * 1.4) * (1 - v)
    elif name == "hold_bite":
        hold("bite", DX["bite"])
    elif name == "recover":
        k = smooth(v)
        d.update(A="bite", B="walk", u=k, dxA=DX["bite"], dxB=DX["walk1"], pins=ground_transition("bite", DX["bite"], "walk", DX["walk1"], v, CUR["recover"]))
        d["compress"] = 3.0 * math.sin(math.pi * k)
        d["tail_lag"] = 0.10 * math.sin(math.pi * v) * (1 - v)
    elif name == "hold_walk2":
        hold("walk", DX["walk1"])
    return d
