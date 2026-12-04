"""The charcoal look: only slender figures in dark stories, the tall-figure scene only then, and the extras it brings along."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_short as m, toon
bad = []
S = lambda t: {"text": t}
dark = [S("It came at night."), S("The fog was thick in the cellar."), S("I hid in the dark."), S("Silence."), S("Then it moved."), S("Morning came.")]
day = [S("It was a sunny day."), S("I went to the market.")] * 3
for a, want in (("snake", True), ("spider", True), ("giraffe", True), ("wolf", False), ("bear", False), ("bull", False), ("lion", False), ("crocodile", False)):
    sp = toon.folk_creature(a, {})
    if m.is_slender(sp) != want:
        bad.append(f"{a}: slender should be {want}")
    if m.charcoal_wanted(sp, day):
        bad.append(f"{a}: a daytime story must never get the charcoal look")
    if m.charcoal_wanted(sp, dark) != want:
        bad.append(f"{a}: charcoal in a dark story should be {want}")
m.CHARCOAL_ON[0] = False
if m.extra_said("a tall figure stood at the edge of the trees", []) == "stalker":
    bad.append("the tall figure scene must not appear without the charcoal look")
m.CHARCOAL_ON[0] = True
if m.extra_said("a tall figure stood at the edge of the trees", []) != "stalker":
    bad.append("the tall figure scene should appear when the sentence describes a figure standing far off")
m.CHARCOAL_ON[0] = False
for fn in ("stalker_scene", "_tall_figure", "charcoal_look"):
    if not hasattr(toon, fn):
        bad.append("toon." + fn + " is missing")
for lst in ("SCENE_FUNCS", "MODERN_SCENES", "STORY_SCENES", "SCENES", "EXTRA_SCENES"):
    if "stalker" not in getattr(m, lst):
        bad.append("stalker missing from " + lst)
if "fps=15" not in m.CHARCOAL_GRADE:
    bad.append("the hand-drawn 15 fps jitter is missing")
print("ALL CHARCOAL CHECKS PASSED" if not bad else "FAILED:\n" + "\n".join(bad))
