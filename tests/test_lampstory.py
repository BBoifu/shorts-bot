import os, sys
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import make_short as m
T = ["The brass lamp from the flea market granted three wishes, but every single one had a price.",
     "I was there that night in the quiet parlor when the last wish finally came true.",
     "My younger sister had vanished into thin air after our wealth was restored.",
     "I went down to the dark basement to find her, sweeping my flashlight across the walls.",
     "I found her sitting by the coal bin, smiling blankly as something reddish fed her hope.",
     "Open the door, brother, it is so warm in here.",
     "Mama, open the door!",
     "A crimson djinn with gold eyes and a bone spine reared up from the lamp smoke.",
     "It leaps from shadow to shadow and never crosses a lit place, leaving me shivering in the dark.",
     "The brass lamp is still on my shelf, and the clock still says 7:05."]
S = [{"text": t, "speaker": "narrator"} for t in T]
S[5]["speaker"] = "person"; S[6]["speaker"] = "person"
for x_, b_ in zip(S, ["lamp", "lamp", "hallway", "basement", "mirror", "door", "door", "lamp", "lamp", "jump"]):
    x_["beat"] = b_      # what the story writer asked for: the lamp in 4 places, so one must be repaired
fails = 0
for k in range(12):
    m.random.seed(k)
    b = m.assign_modern_beats([dict(x) for x in S], "lamp")
    ok = b[7] == "lamp"
    if not ok:
        fails += 1
        print("FAIL seed", k, b)
print("PASS the djinn sentence keeps the lamp picture in every run" if not fails else "SOME CHECKS FAILED")
