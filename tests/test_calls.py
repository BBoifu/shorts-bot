import os, sys, pathlib, subprocess, re
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import make_short as m
import toon
m.WORK = pathlib.Path(os.environ.get("TMPDIR", "/tmp")) / "calls_test"; m.WORK.mkdir(exist_ok=True)
fail = 0
for n in m.CALLS:                                   # every call renders, is loud and is not silent
    try:
        m.synth_call(n, f"{n}.wav", "roar")
        r = subprocess.run(["ffmpeg", "-i", str(m.WORK / f"{n}.wav"), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
        mean = float(re.search(r"mean_volume: (-?[\d.]+)", r).group(1))
        if mean < -20: fail += 1; print("TOO QUIET", n, mean)
    except Exception as e:
        fail += 1; print("FAIL", n, str(e)[-100:])
bodies = ("arachnid", "serpent", "wraith", "owlman", "crawler", "djinn", "hollow", "dragon", "swarm", "tendril", "orb", "bloom", "theropod", "ceratops", "sauropod")
for b in bodies:                                    # every monster body type has its own call
    if not m.call_profile(b): fail += 1; print("NO CALL FOR BODY", b)
for a in sorted(toon.SPECIES):                      # every animal has a call, directly or through an alias
    if not m.call_profile(a): fail += 1; print("NO CALL FOR ANIMAL", a)
s = {"roar": "r.wav", "growl": "g.wav", "scream": "s.wav"}
if m.apply_creature_voice(s, ["beast", "wolf"]) != "wolf" or s["roar"] != "cv_roar.wav": fail += 1; print("apply failed")
print("ALL CREATURE-CALL CHECKS PASSED" if not fail else "SOME CHECKS FAILED")
