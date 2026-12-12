"""The series counters work in ffmpeg, and the scare lands after the calm."""
import sys, os
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_short as m, toon
for kind in ("distance", "rec", "impact", "herd", "dna"):
    m.HUD.update(kind=kind, a="cheetah", b="jellyfish")
    assert m.hud_filter(0.5, 55.0, toon.HOOK_LEN), f"counter {kind} did not render in ffmpeg"
assert m.hud_kind_for({"story_type": "tsunami"}, "folk", False) == "impact"
assert m.hud_kind_for({}, "prehistoric", False) == "herd"
assert m.hud_kind_for({}, "folk", True) == "rec"
assert m.hud_kind_for({}, "folk", False) == "distance"
snd = {k: k for k in ("eerie", "roar", "heart", "rumble", "victim", "distant", "boom", "whoosh")}
for mode in ("roar", "drone", "people"):
    ev = m.hook_sound_events(snd, mode)
    roar = [e for e in ev if e["file"] == "roar"][0]
    assert roar["at"] >= toon.HOOK_CALM, (mode, roar)          # the roar waits for the flash
    assert any(e["file"] == "heart" and e["at"] < toon.HOOK_CALM for e in ev)    # a heartbeat in the calm
print("ALL COUNTER AND HOOK-SOUND CHECKS PASSED")
