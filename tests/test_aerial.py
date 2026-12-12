import os, sys
os.environ["OUT_RES"] = "1080"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_short as m, toon
b = m.limit_aerial(["hook", "walk", "stalk", "attack", "aftermath"], ["x", "they walked into the dark forest", "it waited", "it bit", "z"])
assert b[1] == "aerial" and b[0] == "hook" and b[3] == "attack", b
b2 = m.limit_aerial(["hook", "walk", "attack", "aftermath"], ["x", "they entered the house", "it bit", "z"])
assert "aerial" not in b2
assert "aerial" not in m.limit_aerial(["hook", "walk", "stalk", "aftermath"], ["x", "the forest", "y", "z"], "river")
import numpy as np
from PIL import Image
im = Image.fromarray(np.full((64, 48, 3), 200, np.uint8))
g = toon._aerial_grade(im, "night", 0.5)
assert np.asarray(g).mean() < 120 and g.size == im.size
f = toon.river_frame(0.1, 1, size=(270, 480))
assert f.size == (270, 480)
f2 = toon.river_frame(0.3, 1, size=(270, 480))       # the Spinosaurus on the bank, entering
f3 = toon.river_frame(0.99, 1, size=(270, 480))      # the monster surfacing
toon.HOOK_SIL.update(mon=True, sp=None)
toon.hook_frame(toon.HOOK_CALM + 0.9, (120, 240, 230), neyes=4)
toon.HOOK_SIL["mon"] = False
print("aerial ok")
