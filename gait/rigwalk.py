"""rigwalk.py - walk a PAINTED animal from the owner's design sheet.

The animal is cut out of the design sheet (so every shade, fur tuft, face and outline stays exactly as the owner's artist drew it),
then 'skinned': each of the four legs is a bone chain (hip/shoulder -> knee/elbow -> wrist/hock -> toe) and the picture is bent
around those bones with linear-blend skinning, driven by a real diagonal-walk foot path.  Writes <name>sprites.py in the same
format as sheet_to_sprites.py, so the bot uses it like any painted sheet.

    python rigwalk.py cheetah            (specs live in RIGS below, joint coordinates are in the cut-out crop)
"""
import base64, io, math, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

SHEET = None
BG = np.array([48, 60, 86], float)

# crop box on the design sheet and leg bones (x, y in crop pixels): near = the leg on the viewer's side
RIGS = {
    "wendigo": dict(sheet="folklore_sheet.png", scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(30, 60, 540, 440),
                legs={"HN": [(140, 230), (60, 255), (20, 300), (40, 352)], "HF": [(170, 240), (150, 295), (125, 320), (150, 352)], "FN": [(250, 215), (270, 255), (310, 310), (330, 352)], "FF": [(300, 210), (340, 260), (365, 300), (370, 335)]}, width=[26, 18, 12, 10]),
    "blackshuck": dict(sheet="folklore_sheet.png", scale=2, mode="outline", chroma=27, lum_lo=12, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(430, 170, 870, 440),
                legs={"HN": [(140, 130), (90, 185), (60, 225), (55, 245)], "HF": [(180, 130), (160, 190), (175, 225), (200, 245)], "FN": [(265, 130), (275, 185), (297, 225), (312, 247)], "FF": [(330, 135), (355, 200), (380, 230), (395, 245)]}, width=[26, 18, 12, 10]),
    "nuckelavee": dict(sheet="folklore_sheet.png", scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(860, 60, 1290, 440),
                legs={"HN": [(115, 225), (50, 265), (35, 310), (50, 352)], "HF": [(150, 245), (105, 290), (115, 320), (145, 352)], "FN": [(255, 230), (305, 275), (330, 310), (355, 352)], "FF": [(240, 240), (280, 290), (265, 325), (250, 340)]}, width=[26, 18, 12, 10]),
    "chupacabra": dict(sheet="folklore_sheet.png", scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(1245, 195, 1665, 440),
                legs={"HN": [(125, 115), (95, 165), (85, 200), (100, 222)], "HF": [(150, 120), (150, 170), (160, 205), (172, 222)], "FN": [(240, 120), (270, 170), (300, 200), (325, 215)], "FF": [(245, 125), (255, 170), (265, 205), (272, 218)]}, width=[26, 18, 12, 10]),
    "kitsune": dict(sheet="folklore_sheet.png", scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(10, 500, 560, 820),
                legs={"HN": [(255, 185), (200, 250), (185, 285), (185, 300)], "HF": [(300, 175), (295, 235), (300, 265), (330, 288)], "FN": [(415, 175), (430, 230), (460, 275), (490, 300)], "FF": [(395, 180), (370, 240), (345, 275), (350, 297)]}, width=[26, 18, 12, 10]),
    "babayaga": dict(sheet="folklore_sheet.png", scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(530, 510, 1080, 825),
                legs={"HN": [(180, 150), (105, 215), (90, 255), (110, 285)], "HF": [(215, 165), (225, 225), (235, 260), (260, 287)], "FN": [(345, 160), (385, 220), (420, 260), (452, 287)], "FF": [(360, 165), (370, 225), (385, 260), (415, 288)]}, width=[26, 18, 12, 10]),
    "ammit": dict(sheet="folklore_sheet.png", scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(1030, 535, 1665, 825),
                legs={"HN": [(210, 150), (150, 205), (150, 235), (175, 262)], "HF": [(285, 160), (245, 210), (255, 240), (305, 260)], "FN": [(410, 160), (430, 215), (450, 245), (478, 263)], "FF": [(470, 165), (505, 215), (535, 245), (562, 260)]}, width=[26, 18, 12, 10]),
    "nightstalker": dict(sheet="nightstalker_sheet.png", scale=1, mode="outline", chroma=24, lum_hi=240, holes=6000, stride=60, lift=34, box=(70, 250, 1350, 960), bsig=14.0,
                         legs={"HN": [(340, 450), (270, 540), (220, 610), (280, 675)], "HF": [(600, 450), (570, 550), (620, 630), (680, 665)],
                               "FN": [(930, 440), (950, 540), (1000, 620), (1055, 680)], "FF": [(1040, 440), (1110, 540), (1170, 620), (1240, 675)]},
                         width=[60, 44, 30, 28]),
    "dreadmane": dict(sheet="dreadmane_sheet.png", scale=1, stride=60, lift=34, box=(170, 120, 1350, 940), bsig=14.0,
                      legs={"HN": [(250, 500), (130, 600), (60, 690), (100, 765)], "HF": [(430, 520), (350, 650), (450, 720), (520, 765)],
                            "FN": [(930, 560), (990, 650), (1050, 720), (1130, 770)], "FF": [(770, 560), (760, 640), (810, 720), (890, 770)]},
                      width=[60, 44, 30, 28]),
    "fox": dict(box=(380, 20, 760, 250),
                legs={"HN": [(150, 100), (130, 148), (120, 172), (138, 187)], "HF": [(178, 100), (184, 120), (176, 160), (200, 187)],
                      "FN": [(240, 105), (236, 145), (234, 172), (250, 187)], "FF": [(262, 105), (272, 140), (294, 172), (308, 187)]},
                width=[22, 16, 11, 11]),
    "leopard": dict(box=(1130, 270, 1500, 500),
                    legs={"HN": [(130, 95), (105, 140), (92, 155), (110, 206)], "HF": [(168, 100), (176, 118), (143, 160), (172, 204)],
                          "FN": [(250, 108), (243, 138), (244, 182), (262, 206)], "FF": [(290, 108), (300, 140), (320, 180), (340, 205)]},
                    width=[26, 19, 12, 11]),
    "tiger": dict(box=(380, 530, 760, 760),
                  legs={"HN": [(115, 100), (95, 150), (84, 175), (100, 208)], "HF": [(168, 100), (176, 120), (148, 170), (185, 203)],
                        "FN": [(240, 112), (236, 142), (232, 185), (252, 207)], "FF": [(288, 112), (300, 145), (318, 185), (334, 206)]},
                  width=[30, 22, 14, 13]),
    "hyena": dict(box=(1130, 520, 1500, 760),
                  legs={"HN": [(118, 105), (100, 152), (74, 172), (70, 222)], "HF": [(150, 108), (160, 128), (130, 185), (160, 222)],
                        "FN": [(235, 110), (232, 150), (245, 190), (268, 222)], "FF": [(255, 115), (255, 150), (222, 195), (222, 222)]},
                  width=[28, 20, 14, 13]),
    "panther": dict(box=(760, 520, 1130, 750), mode="outline",
                    legs={"HN": [(118, 105), (100, 150), (72, 170), (84, 215)], "HF": [(165, 112), (172, 128), (130, 175), (175, 215)],
                          "FN": [(235, 110), (228, 140), (230, 180), (250, 215)], "FF": [(290, 115), (298, 145), (312, 188), (335, 215)]},
                    width=[30, 22, 14, 13]),
    "bear": dict(stride=20, lift=9, box=(870, 130, 1100, 290), sheet="refsheet2.png", scale=3,
                 legs={"HN": [(48, 80), (33, 103), (28, 120), (40, 134)], "HF": [(70, 88), (72, 102), (82, 122), (92, 132)],
                       "FN": [(122, 70), (113, 102), (122, 125), (134, 135)], "FF": [(152, 72), (160, 102), (168, 126), (178, 134)]},
                 width=[16, 12, 9, 9]),
    "rhino": dict(stride=16, lift=8, box=(640, 130, 860, 290), sheet="refsheet2.png", scale=3, mode="outline", chroma=27, lum_hi=170,
                  legs={"HN": [(45, 75), (40, 105), (35, 122), (38, 133)], "HF": [(70, 85), (68, 105), (80, 125), (88, 133)],
                        "FN": [(115, 72), (118, 100), (126, 122), (140, 134)], "FF": [(130, 80), (122, 105), (112, 122), (115, 132)]},
                  width=[16, 12, 9, 9]),
    "elephant": dict(stride=16, lift=8, mode="outline", chroma=27, lum_hi=170, box=(760, 250, 1130, 500),
                     legs={"HN": [(85, 140), (82, 175), (80, 215), (88, 243)], "HF": [(125, 185), (125, 205), (122, 225), (130, 243)],
                           "FN": [(180, 140), (178, 185), (178, 220), (185, 243)], "FF": [(215, 180), (222, 205), (228, 225), (235, 243)]},
                     width=[34, 24, 20, 20]),
    "deer": dict(stride=22, lift=12, bsig=6.0, flex=0.35, box=(0, 250, 380, 500),
                 legs={"HN": [(128, 150), (120, 178), (112, 200), (112, 240)], "HF": [(148, 152), (160, 172), (138, 205), (156, 242)],
                       "FN": [(205, 150), (202, 180), (203, 215), (207, 242)], "FF": [(218, 155), (215, 185), (217, 215), (222, 242)]},
                 width=[18, 11, 8, 8]),
    "porcupine": dict(box=(760, 10, 1130, 250),
                      legs={"HN": [(100, 165), (88, 188), (80, 202), (98, 214)], "HF": [(140, 175), (142, 192), (150, 202), (165, 213)],
                            "FN": [(260, 170), (275, 190), (290, 205), (303, 215)], "FF": [(235, 172), (232, 190), (228, 203), (240, 213)]},
                      width=[22, 15, 11, 11]),
    "zebra": dict(mode="outline", chroma=30, lum_hi=250, box=(1500, 520, 1900, 760),
                  legs={"HN": [(130, 140), (118, 160), (97, 178), (88, 224)], "HF": [(150, 145), (158, 165), (145, 188), (162, 226)],
                        "FN": [(245, 150), (243, 175), (243, 205), (250, 230)], "FF": [(258, 150), (260, 180), (262, 205), (268, 230)]},
                  width=[18, 12, 9, 9]),
    "trex": dict(mode="outline", chroma=27, lum_hi=170, box=(0, 780, 400, 1000), stride=26, lift=14,
                 legs={"HN": [(165, 125), (130, 160), (107, 180), (120, 212)], "HF": [(200, 130), (200, 158), (195, 182), (230, 212)]},
                 width=[30, 22, 14, 14]),
    "spinosaurus": dict(mode="outline", chroma=27, lum_hi=170, box=(380, 780, 760, 1000), stride=22, lift=12,
                        legs={"HN": [(180, 135), (172, 162), (175, 182), (188, 192)], "HF": [(215, 140), (212, 162), (222, 180), (235, 192)]},
                        width=[24, 18, 12, 12]),
    "triceratops": dict(mode="outline", chroma=27, lum_hi=170, box=(760, 780, 1130, 1000), stride=16, lift=9, flex=0.5,
                        legs={"HN": [(112, 150), (105, 175), (100, 195), (112, 208)], "HF": [(150, 155), (152, 178), (152, 196), (172, 208)],
                              "FN": [(212, 140), (222, 172), (226, 195), (240, 208)], "FF": [(238, 150), (250, 175), (262, 195), (272, 208)]},
                        width=[30, 24, 18, 16]),
    "stegosaurus": dict(mode="outline", chroma=27, lum_hi=170, box=(1130, 830, 1318, 1000), stride=10, lift=6, flex=0.4,
                        legs={"HN": [(95, 110), (88, 125), (85, 133), (100, 140)], "HF": [(138, 112), (140, 125), (142, 133), (150, 140)],
                              "FN": [(158, 112), (155, 127), (158, 135), (168, 141)], "FF": [(172, 118), (172, 130), (176, 136), (182, 141)]},
                        width=[14, 10, 8, 8]),
    "brachiosaurus": dict(mode="outline", chroma=27, lum_hi=170, box=(1280, 800, 1500, 1000), stride=14, lift=8, flex=0.4,
                          legs={"HN": [(88, 125), (86, 148), (84, 165), (92, 173)], "HF": [(110, 142), (110, 158), (112, 168), (118, 173)],
                                "FN": [(125, 125), (124, 148), (124, 165), (130, 173)], "FF": [(155, 135), (158, 152), (160, 166), (168, 173)]},
                          width=[22, 16, 12, 12]),
    "crocodile": dict(mode="outline", chroma=27, lum_hi=170, box=(0, 1130, 380, 1230), stride=9, lift=5, flex=0.4,
                      legs={"HN": [(150, 40), (140, 56), (135, 64), (148, 70)], "HF": [(165, 45), (170, 57), (172, 64), (190, 70)],
                            "FN": [(255, 40), (260, 58), (268, 66), (280, 71)], "FF": [(235, 48), (235, 60), (240, 66), (250, 69)]},
                      width=[14, 10, 8, 8]),
    "alligator": dict(box=(380, 1105, 760, 1230), stride=9, lift=5, flex=0.4, mode="outline", chroma=27, lum_hi=140,
                      legs={"HN": [(120, 55), (100, 77), (98, 91), (115, 101)], "HF": [(150, 75), (140, 87), (145, 97), (165, 100)],
                            "FN": [(225, 60), (232, 80), (240, 94), (256, 102)], "FF": [(255, 70), (260, 82), (268, 92), (275, 100)]},
                      width=[18, 13, 10, 10]),
    "cheetah": dict(
        box=(1500, 270, 1900, 500),
        legs={"HN": [(150, 98), (140, 138), (114, 160), (124, 203)],
              "HF": [(184, 100), (196, 134), (156, 162), (188, 202)],
              "FN": [(264, 118), (262, 140), (271, 185), (283, 204)],
              "FF": [(288, 108), (306, 148), (322, 172), (336, 200)]},
        width=[26, 20, 14, 13],
    ),
    "cheetahjelly": dict(sheet="hybrid2_sheet.png", bgd=((26, 33, 55), 28), scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(0, 30, 430, 410),
                legs={'HN': [(170, 250), (110, 288), (95, 322), (62, 362)], 'HF': [(185, 255), (140, 290), (125, 325), (112, 360)], 'FN': [(320, 255), (290, 300), (250, 328), (235, 362)], 'FF': [(335, 258), (355, 300), (375, 330), (388, 362)]},
                width=[22, 16, 11, 10]),
    "bearcrab": dict(sheet="hybrid2_sheet.png", bgd=((26, 33, 55), 28), scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(425, 110, 820, 410),
                legs={'HN': [(120, 195), (105, 235), (100, 265), (88, 285)], 'HF': [(160, 205), (150, 240), (155, 265), (165, 285)], 'FN': [(250, 185), (260, 225), (285, 265), (300, 285)], 'FF': [(330, 190), (350, 230), (370, 255), (385, 270)]},
                width=[36, 26, 18, 16]),
    "tigermoth": dict(sheet="hybrid2_sheet.png", bgd=((26, 33, 55), 28), scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(840, 90, 1250, 410),
                legs={'HN': [(150, 200), (100, 245), (80, 275), (100, 298)], 'HF': [(190, 210), (180, 250), (185, 280), (195, 298)], 'FN': [(260, 220), (250, 255), (270, 285), (290, 300)], 'FF': [(290, 210), (330, 245), (350, 275), (370, 298)]},
                width=[28, 20, 13, 12]),
    "wolfsnake": dict(sheet="hybrid2_sheet.png", bgd=((26, 33, 55), 28), scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(1260, 150, 1672, 410),
                legs={'HN': [(135, 165), (105, 205), (85, 230), (95, 245)], 'HF': [(160, 170), (160, 210), (190, 235), (210, 245)], 'FN': [(265, 165), (262, 205), (268, 235), (285, 245)], 'FF': [(300, 160), (335, 190), (355, 220), (365, 242)]},
                width=[26, 18, 12, 10]),
    "elephantbeetle": dict(sheet="hybrid2_sheet.png", bgd=((26, 33, 55), 28), scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(20, 495, 570, 820),
                legs={'HN': [(70, 160), (50, 220), (35, 265), (45, 300)], 'HF': [(140, 175), (150, 225), (160, 265), (175, 303)], 'FN': [(270, 190), (285, 230), (290, 265), (292, 302)], 'FF': [(345, 200), (380, 230), (415, 265), (435, 303)]},
                width=[44, 32, 24, 22]),
    "zebraeel": dict(sheet="hybrid2_sheet.png", bgd=((26, 33, 55), 28), scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(565, 500, 1110, 820),
                legs={'HN': [(165, 200), (150, 245), (135, 280), (130, 303)], 'HF': [(205, 195), (235, 240), (265, 270), (290, 300)], 'FN': [(350, 200), (350, 250), (355, 280), (365, 303)], 'FF': [(400, 200), (430, 245), (455, 275), (478, 300)]},
                width=[26, 18, 12, 10]),
    "hyenavulture": dict(sheet="hybrid2_sheet.png", bgd=((26, 33, 55), 28), scale=2, mode="outline", chroma=26, lum_hi=235, holes=500, stride=24, lift=13, bsig=6.0, box=(1105, 495, 1672, 820),
                legs={'HN': [(165, 205), (130, 245), (105, 280), (125, 308)], 'HF': [(215, 210), (205, 250), (235, 285), (255, 308)], 'FN': [(340, 210), (335, 255), (345, 285), (365, 308)], 'FF': [(400, 215), (430, 255), (455, 285), (470, 308)]},
                width=[26, 18, 12, 10]),
}


def load_sheet(name="refsheet.png"):
    global SHEET
    if name != "refsheet.png":
        import os
        for p in (name, "../" + name):
            if os.path.exists(p):
                return Image.open(p).convert("RGB")
        raise SystemExit("put " + name + " next to this script")
    if SHEET is None:
        import os
        for p in ("refsheet.png", "../refsheet.png"):
            if os.path.exists(p):
                SHEET = Image.open(p).convert("RGB")
                break
        else:
            raise SystemExit("put the design sheet next to this script as refsheet.png")
    return SHEET


def cutout(crop, mode=None, chroma_max=14, lum_hi=125, holes=350, lum_lo=38, bgd=None):
    a = np.asarray(crop).astype(float)
    if mode == 'outline':
        return cutout_outline(crop, lum_hi, chroma_max, holes, lum_lo, bgd)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.sqrt(((a - BG) ** 2).sum(2))
    chroma = b - r
    animal = ((chroma < chroma_max) & (d > 40)) | (d > 120)
    animal = ndi.binary_opening(animal, iterations=1)
    lab, n = ndi.label(animal)
    if n:
        sizes = ndi.sum(animal, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.04 * sizes.max()])
        animal = keep
    animal = ndi.binary_fill_holes(animal)
    soft = ndi.gaussian_filter(animal.astype(float), 0.8)
    out = np.dstack([a, np.clip(soft * 255 * 1.15, 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def cutout_outline(crop, lum_hi=125, chroma_max=27, holes_max=350, lum_lo=38, bgd=None):
    """dark animals (panther): fur is nearly the background colour, so use 'less blue than the sky' plus the bright outline, and fill."""
    a = np.asarray(crop).astype(float)
    r, g, bl = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(2)
    fur = ((bl - r) < chroma_max) & (lum > lum_lo) & (lum < lum_hi)
    if bgd:                                           # flat known background colour: anything clearly different from it is the animal
        col, thr = bgd
        dist = np.sqrt(((a - np.array(col, float)) ** 2).sum(2))
        fur = (ndi.gaussian_filter(dist, 1.0) > thr) & (lum < lum_hi)
    rim = (lum > 150) & ((bl - r) < 40)
    m = fur | rim
    m = ndi.binary_closing(m, iterations=2)
    holes = ndi.binary_fill_holes(m) & ~m
    hl, hn = ndi.label(holes)
    for i in range(1, hn + 1):                       # fill small holes (spots, eyes); keep the big gap between the legs open
        if (hl == i).sum() < holes_max:
            m |= hl == i
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    if n:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = lab == (1 + int(np.argmax(sizes)))
    soft = ndi.gaussian_filter(m.astype(float), 0.8)
    return Image.fromarray(np.dstack([a, np.clip(soft * 255 * 1.15, 0, 255)]).astype(np.uint8), "RGBA")


def _seg_dist(P, A, B):
    """distance from points P (h,w,2) to segment AB and the parameter t along it."""
    AB = np.array(B, float) - np.array(A, float)
    L2 = max(1e-6, float((AB ** 2).sum()))
    t = np.clip(((P[..., 0] - A[0]) * AB[0] + (P[..., 1] - A[1]) * AB[1]) / L2, 0, 1)
    cx, cy = A[0] + AB[0] * t, A[1] + AB[1] * t
    return np.hypot(P[..., 0] - cx, P[..., 1] - cy), t


def _ik(hip, tgt, a, b, bend):
    dx, dy = tgt[0] - hip[0], tgt[1] - hip[1]
    d = min(max(math.hypot(dx, dy), abs(a - b) + 1e-3), a + b - 1e-3)
    ang = math.atan2(dy, dx)
    A = math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
    j = ang + bend * A
    return (hip[0] + math.cos(j) * a, hip[1] + math.sin(j) * a)


def _rot(v, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def pose_leg(rest, phase, stride, lift, bend, flexk=1.0):
    """posed joints of one leg for a gait phase p in [0,1): stance 0..0.62 slides the foot back, swing lifts it forward."""
    hip, knee, hock, toe = [np.array(j, float) for j in rest]
    L1 = np.hypot(*(knee - hip)); L2 = np.hypot(*(hock - knee)); L3 = np.hypot(*(toe - hock))
    p = phase % 1.0
    st = 0.62
    if p < st:
        dx = stride * (0.5 - p / st); dy = 0.0
    else:
        u = (p - st) / (1 - st)
        dx = stride * (-0.5 + u); dy = lift * math.sin(u * math.pi) ** 0.8
    ptoe = toe + np.array([dx, -dy])
    # metatarsus flexes a bit: toes trail behind during swing, lean forward at touch-down
    flex = (0.0 if p < st else -0.5 * math.sin((p - st) / (1 - st) * math.pi)) + 0.25 * (p / st - 0.5 if p < st else 0)
    mt = _rot(toe - hock, flex * flexk)
    phock = ptoe - np.array(mt)
    pknee = np.array(_ik(hip, phock, L1, L2, bend))
    return [hip, pknee, phock, ptoe]


def render_frame(src, rig, phase, stride=28, lift=15, tail=None):
    H, W = src.height, src.width
    arr = np.asarray(src).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    P = np.dstack([xx, yy])
    D = np.zeros((H, W, 2), np.float32)
    offs = {"HN": 0.5, "HF": 0.0, "FN": 0.75, "FF": 0.25}
    wd = rig["width"]
    # per-leg weights
    leg_w = {}
    for name, rest in rig["legs"].items():
        ds = []
        for j in range(3):
            d, t = _seg_dist(P, rest[j], rest[j + 1])
            r = wd[j] + (wd[j + 1] - wd[j]) * t
            ds.append((d / r))
        dd = np.min(ds, axis=0)
        hipd = np.hypot(P[..., 0] - rest[0][0], P[..., 1] - rest[0][1])
        L1 = math.hypot(rest[1][0] - rest[0][0], rest[1][1] - rest[0][1])
        gate = np.clip(0.15 + 0.85 * (hipd / (L1 * (1.9 if name[1] == 'F' else 1.1))), 0.15, 1.0)
        ygate = np.clip((P[..., 1] - (rest[0][1] - 10)) / 28.0, 0.0, 1.0)
        leg_w[name] = np.exp(-(dd ** 2) * 1.6) * gate * ygate
    ssum = sum(leg_w.values()) + 0.18
    for name, rest in rig["legs"].items():
        wleg = leg_w[name] / ssum
        hind = name[0] == "H"
        far = rig.get('far', (0.42, 0.6))
        amp = (far[0] if hind else far[1]) if name[1] == 'F' else 1.0
        posed = pose_leg(rest, phase + offs[name], stride * amp, lift * amp, bend=(1 if hind else -1), flexk=rig.get('flex', 1.0))
        # bone weights inside the leg
        bw = []
        for j in range(3):
            d, t = _seg_dist(P, rest[j], rest[j + 1])
            bw.append(np.exp(-(d / (rig.get('bsig', 10.0))) ** 2))
        bsum = sum(bw) + 1e-6
        disp = np.zeros((H, W, 2), np.float32)
        for j in range(3):
            a0 = np.array(rest[j + 1], float) - np.array(rest[j], float)
            a1 = np.array(posed[j + 1], float) - np.array(posed[j], float)
            ang = math.atan2(a1[1], a1[0]) - math.atan2(a0[1], a0[0])
            c, s = math.cos(ang), math.sin(ang)
            rx = P[..., 0] - rest[j][0]; ry = P[..., 1] - rest[j][1]
            nx = c * rx - s * ry + posed[j][0]; ny = s * rx + c * ry + posed[j][1]
            disp += (bw[j] / bsum)[..., None] * np.dstack([nx - P[..., 0], ny - P[..., 1]])
        D += wleg[..., None] * disp
    D[..., 0] = ndi.gaussian_filter(D[..., 0], 2.2); D[..., 1] = ndi.gaussian_filter(D[..., 1], 2.2)
    # inverse warp: output pixel p takes the source at x = p - D(x)
    X = P.copy()
    for _ in range(4):
        dx = ndi.map_coordinates(D[..., 0], [X[..., 1], X[..., 0]], order=1, mode="nearest")
        dy = ndi.map_coordinates(D[..., 1], [X[..., 1], X[..., 0]], order=1, mode="nearest")
        X = P - np.dstack([dx, dy])
    out = np.zeros_like(arr)
    for ch in range(4):
        out[..., ch] = ndi.map_coordinates(arr[..., ch], [X[..., 1], X[..., 0]], order=1, mode="constant", cval=0)
    # fill whatever the moving thighs uncover with the original body above the knees (it is the same fur colour)
    gy = min(j[0][1] for j in rig["legs"].values()) + rig.get("fill", -8)
    gate = np.clip((gy - yy) / 6.0, 0, 1)[..., None]
    base = arr * gate
    a_o = out[..., 3:4] / 255.0
    a_b = base[..., 3:4] / 255.0
    outrgb = out[..., :3] * a_o + base[..., :3] * a_b * (1 - a_o)
    outa = a_o + a_b * (1 - a_o)
    res = np.dstack([outrgb / np.maximum(outa, 1e-4), outa * 255])
    solid = res[..., 3] > 90
    lab, n = ndi.label(solid)
    if n > 1:
        sizes = ndi.sum(solid, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z > 0.06 * sizes.max()])
        keep = ndi.binary_dilation(keep, iterations=2)
        res[..., 3] = np.where(keep, res[..., 3], 0)
    return Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), "RGBA")


def make_frames(name, n=8, scale=None):
    rig = RIGS[name]
    scale = scale or rig.get('scale', 2)
    sheet = load_sheet(rig.get('sheet', 'refsheet.png'))
    crop = sheet.crop(rig["box"])
    src = cutout(crop, rig.get('mode'), rig.get('chroma', 14), rig.get('lum_hi', 125), rig.get('holes', 350), rig.get('lum_lo', 38), rig.get('bgd'))
    frames = [src] + [render_frame(src, rig, i / n, stride=rig.get('stride', 28), lift=rig.get('lift', 15)) for i in range(n)]
    bb = None
    for f in frames:
        b = f.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    frames = [f.crop(bb) for f in frames]
    if scale != 1:
        frames = [f.resize((f.width * scale, f.height * scale), Image.LANCZOS) for f in frames]
    return frames


def write_sprites(name, frames, width=1000.0, wind=1.0):
    parts = []
    for f in frames:
        b = io.BytesIO(); f.save(b, "WEBP", quality=90, alpha_quality=100, method=6)
        parts.append(base64.b64encode(b.getvalue()).decode())
    fn = f"{name}sprites.py"
    with open(fn, "w") as fh:
        fh.write(f'"""Painted-sheet walk for {name}: {len(frames)} poses (first = standing), facing right. Made by rigwalk.py from the design sheet."""\n')
        fh.write(f"WIDTH = {width}\nWIND = {wind}\nFRAMES_B64 = [\n" + ",\n".join('"' + p + '"' for p in parts) + "\n]\n")
    return fn


def preview(name, frames, path=None):
    pick = [0, 1, 3, 5, 7]
    pick = [k for k in pick if k < len(frames)]
    w = frames[0].width
    bg = Image.new("RGBA", (w * len(pick), frames[0].height), (48, 60, 86, 255))
    for i, k in enumerate(pick):
        bg.alpha_composite(frames[k], (i * w, 0))
    bg.save(path or f"{name}_rig_preview.png")


GAIT_MUL = 1.8
if __name__ == "__main__" and "--gait" in sys.argv:
    nm = sys.argv[1]
    rg = RIGS[nm]; base = rg.get("stride", 28)
    rg["stride"] = base * GAIT_MUL * (0.8 if nm in ("crocodile", "alligator") else 1.0)
    rg["lift"] = rg.get("lift", 15) * 1.5
    rg["far"] = (0.8, 0.8)
    fr = make_frames(nm); preview(nm, fr); print(write_sprites(nm, fr))
    sys.exit(0)
if __name__ == "__main__":
    nm = sys.argv[1]
    fr = make_frames(nm, scale=1 if "--fast" in sys.argv else None)
    preview(nm, fr)
    if "--nowrite" not in sys.argv:
        print(write_sprites(nm, fr))
