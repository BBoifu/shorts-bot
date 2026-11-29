"""Modern stories: what the narrator says (swam, dug, flew, drove, ...) decides the scene, even in a house story."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_short as m
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
cases = [("She ran through the forest.", "woods"), ("It swam across the black lake.", "lake"), ("The creature dug beneath the grave.", "dig"),
         ("The boat sank in the storm.", "ocean"), ("The thing flew over the village.", "fly"), ("He drove down the empty road.", "road"),
         ("The mirror cracked.", "mirror")]
for text, want in cases:
    pad = [{"text": "Night fell."}, {"text": text}, {"text": "Silence."}]
    got = m.assign_beats(pad, modern=True)[1]
    check(f"'{text}' -> {want}", got == want)
print("ALL ACTION CHECKS PASSED" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
