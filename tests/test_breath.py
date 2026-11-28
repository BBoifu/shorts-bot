"""The heavy-breath push-in: used once, only on a waiting/watching sentence, never first/last, only heavy creatures, and it really moves."""
import os, sys, pathlib, subprocess
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import numpy as np
import make_short as ms, toon
from PIL import Image
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)

T = ["The village slept.", "A shape stood at the edge of the trees and watched the lights.", "It waited, breathing slowly.", "Then it lunged at the door.", "Nobody was left.", "The woods are quiet now."]
b = ms.limit_breath(["walk", "stalk", "stalk", "attack", "aftermath", "stalk"], [t.lower() for t in T])
check(f"one breath scene, on the waiting sentence right before the attack ({b})", b.count("breath") == 1 and b[2] == "breath")
b2 = ms.limit_breath(["walk", "stalk", "attack", "aftermath"], ["x", "it lunged at him and ran", "it bit him", "gone"])
check("no waiting sentence: no breath scene", "breath" not in b2)
b3 = ms.limit_breath(["stalk", "stalk", "stalk", "stalk"], ["it waited", "it watched", "it stood still", "it waited"])
check("never the first or the last scene, and only once", b3[0] != "breath" and b3[-1] != "breath" and b3.count("breath") == 1)
b5 = ms.limit_breath(["walk", "stalk", "stalk", "attack", "aftermath"], ["a", "b", "they waited for the sun", "c", "d"])
check("people waiting is not the creature breathing", "breath" not in b5)
b4 = ms.limit_breath(["walk", "attack", "stalk", "stalk", "aftermath"], ["a", "it waited and then bit him", "b", "c", "d"])
check("an attack sentence is never replaced", b4[1] == "attack")
check("a rex may breathe like this", toon.breath_ok(toon.rex_spec()))
check("a flyer or a swimmer may not", not toon.breath_ok({"kind": "bird", "traits": ["flying"]}) and not toon.breath_ok({"kind": "swim"}))
check("the scene is a story scene (no random cutaway in front of it)", "breath" in ms.STORY_SCENES)
sents = [{"text": t, "speaker": "narrator"} for t in T]
bb = ms.assign_beats(sents, modern=False)
check(f"assign_beats uses it at most once ({bb})", bb.count("breath") <= 1 and bb[0] != "breath" and bb[-1] != "breath")
# the scene itself: it breathes (the chest rises and falls), the camera creeps in, steam appears
w = toon.World("a misty Irish village at night", 3)
out = "/tmp/bt_test_breath.mp4"
toon.breath_scene(out, 2.6, w, toon.rex_spec(), cwd=pathlib.Path("/tmp"))
def frame(t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", out, "-frames:v", "1", "-vf", "scale=180:-1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).astype(float).reshape(-1, 180)
f0, f1, f2 = frame(0.1), frame(1.3), frame(2.5)
check("the picture changes over the shot (push-in + breath)", np.abs(f0 - f2).mean() > 3)
check("it is not black or blank", f1.mean() > 15)
print("ALL BREATH CHECKS PASSED" if ok else "SOME BREATH CHECKS FAILED")
sys.exit(0 if ok else 1)
