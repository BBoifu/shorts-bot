import os, sys
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import make_short as m
bad = ["The creature copies the voice of the boy's mother from the dark.",
       "It mimics his dead wife and calls him outside.",
       "A voice like my father's was calling from the field.",
       "The thing lured him out with a perfect imitation of his son.",
       "It sounded exactly like my mother calling me."]
good = ["It crept through the reeds without a sound.", "The old rule says never open the door after dark.",
        "A low growl rolled across the field.", "My brother called out from the barn, and we ran."]
fail = 0
for t in bad:
    if not m.has_mimicry(t): fail += 1; print("MISSED", t)
for t in good:
    if m.has_mimicry(t): fail += 1; print("FALSE ALARM", t)
S = [{"text": "Hook line.", "speaker": "narrator"}, {"text": "It copies the voice of a mother.", "speaker": "narrator"},
     {"text": "Open the door, dear.", "speaker": "mimic"}, {"text": "It crept closer.", "speaker": "narrator"},
     {"text": "It never came back.", "speaker": "narrator"}]
out = m._strip_mimicry(S)
if len(out) != 3 or any(x["speaker"] == "mimic" for x in out): fail += 1; print("STRIP FAILED", out)
try:
    m._strip_mimicry([{"text": "It mimics a child's voice.", "speaker": "narrator"}, {"text": "x", "speaker": "narrator"}]); fail += 1; print("HOOK NOT REJECTED")
except ValueError:
    pass
for d in (m.STORY_TYPES, m.MODERN_TYPES):
    if "mimic" in d: fail += 1; print("mimic story type still present")
for h in m.HOOKS:
    if m.has_mimicry(h): fail += 1; print("hook mentions mimicry:", h[:60])
for t_ in ("Watch the jungle path in the background of this video, for the Tiyanak waits.", "The camera shakes as it nears."):
    if not m.has_meta(t_): fail += 1; print("META MISSED", t_)
if m.has_meta("The jungle path was empty and the Tiyanak waited."): fail += 1; print("META FALSE ALARM")
print("ALL NO-MIMICRY CHECKS PASSED" if not fail else "SOME CHECKS FAILED")
