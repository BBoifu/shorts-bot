import os, sys, time
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import toon
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok = ok and bool(c)
toon.HR_SCALE = 1.5
toon.RUN_END[0] = None
P = toon.RENDER_PLAN
def reset():
    P.update(total=55.0, hr_wall=0.0, hr_vid=0.0, lo_wall=0.0, lo_vid=0.0, fast_wall=0.0, fast_vid=0.0, done=0.0, mark=None)
reset()
check("a short first scene may be sharp", toon._scene_mode(2.0) == "hr")
check("a 4.2 s first scene (310 s on 4 Dec) is no longer a gamble", toon._scene_mode(4.2) != "hr")
check("a 4.5 s clip before any data is drawn normally", toon._scene_mode(4.5) == "lo")
reset(); P.update(hr_wall=100.0, hr_vid=2.5, done=2.5)
check("sharp scenes are fine while the run has room", toon._scene_mode(2.0) == "hr")
reset(); P.update(hr_wall=300.0, hr_vid=13.0, done=13.0)
check("after 14 s of sharp video the rest is drawn normally", toon._scene_mode(2.0) == "lo")
reset(); toon.RUN_END[0] = time.time() + 60
check("with no time left the emergency mode is used", toon._scene_mode(3.0) == "fast")
toon.RUN_END[0] = None
import make_short as m
check("a per-minute voice limit is waited for (39 s + a margin)", m.tts_wait_seconds("limit: 3 requests per minute on Free Tier. Please retry in 39s") == 40.5)
check("a daily quota is never waited for", m.tts_wait_seconds("You exceeded your current quota, please check your plan and billing details") is None)
check("a wait longer than 50 s is not worth it", m.tts_wait_seconds("3 requests per minute. Please retry in 120s") is None)
print("ALL CLOCK CHECKS PASSED" if ok else "SOME CHECKS FAILED"); sys.exit(0 if ok else 1)
