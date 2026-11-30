import os, sys
os.environ["OUT_RES"] = "1080"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_short as m
b = ["hook", "walk", "stalk", "attack", "aftermath"]
t = ["x", "they walked home", "it hid in the tall grass and waited", "it bit him", "silence"]
r = m.limit_ambush(list(b), t)
assert r[2] == "ambush" and r[0] == "hook" and r[-1] == "aftermath" and r[3] == "attack", r
r2 = m.limit_ambush(["hook", "walk", "attack", "aftermath"], ["x", "it ran at him in the grass", "it bit", "z"])
assert "ambush" not in r2                      # an action sentence is never turned into hiding
r3 = m.limit_ambush(["hook", "breath", "stalk", "aftermath"], ["x", "it waited", "it hid", "z"])
assert "ambush" not in r3                      # not next to the breath scene
import toon
assert callable(toon.ambush_scene)
print("ambush ok")
