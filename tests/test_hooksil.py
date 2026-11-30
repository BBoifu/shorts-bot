import os, sys
os.environ["OUT_RES"] = "1080"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import toon, make_short as m
import numpy as np
c = toon.folk_creature("wolf", None)
toon.HOOK_SIL["sp"] = None
a = np.asarray(toon.hook_frame(0.9, (255, 0, 0), neyes=2), np.float32)
toon.HOOK_SIL["sp"] = c
b = np.asarray(toon.hook_frame(0.9, (255, 0, 0), neyes=2), np.float32)
assert abs(a - b).mean() > 0.2 and b.shape == a.shape
toon.HOOK_SIL["sp"] = {"kind": "nonsense"}           # a bad spec must never break the hook
toon.hook_frame(0.9, (255, 0, 0), neyes=2)
toon.HOOK_SIL["sp"] = None
snd = {k: "x.wav" for k in ("eerie", "rumble", "victim", "distant", "growl", "roar", "scream", "boom", "heart")}
for mode in ("roar", "drone", "people"):
    assert m.hook_sound_events(snd, mode)
assert m.hook_sound_kind({"kind": "djinn"}, {}) == "drone"
assert m.hook_sound_kind({"kind": "beast"}, {"text": "villagers disappeared"}) == "people"
assert m.hook_sound_kind({"kind": "beast"}, {}) == "roar"
print("hooksil ok")
