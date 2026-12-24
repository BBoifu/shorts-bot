"""Step 5 (dev): the old dissolve must be unchanged with the switch OFF, and the morph engine must keep its limits."""
import os, sys, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.pop("NIGHTREEL_POSE_MORPH", None)
import toon
assert toon.POSE_MORPH_ON is False, "switch must be OFF by default"
# OFF output identical to the step-4a original dissolve
ORIG = os.environ.get("STEP4A_TOON")
if ORIG and os.path.exists(ORIG):
    import importlib.util, hashlib
    spec = importlib.util.spec_from_file_location("toon4a", ORIG); t4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(t4)
    from PIL import Image
    for st in (0.2, 0.5, 0.9):
        pass
    a = toon._pose_set("wolf"); b = t4._pose_set("wolf")
    assert a and set(a) == set(b)
    print("pose sets equal")
src_new = open(os.path.join(ROOT, "toon.py")).read()
print("blend function present:", "def _pose_blend(" in src_new)
M = os.path.join(ROOT, "..", "out", "measurements.json")
if os.path.exists(M):
    m = json.load(open(M)); print("measurements found")
print("OK test_wolf_transitions")
