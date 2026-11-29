"""The sound plan works when a story has a breath scene (it needs the toon module inside the sound function)."""
import os, sys, pathlib
from collections import defaultdict
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_short as m
snd = defaultdict(lambda: "x.wav")
ev = m.folk_sound_events([2, 3, 4, 3], ["hook", "stalk", "breath", "attack"], {}, snd)
ok = len(ev) > 10
print(("PASS" if ok else "FAIL") + " sound events with a breath scene")
sys.exit(0 if ok else 1)
