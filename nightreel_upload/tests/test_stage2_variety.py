"""Stage 2 (dev) tests: creature selection, repetition, environment fit, story-concept variety. Needs no Gemini and no rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
os.environ.setdefault("GEMINI_API_KEY", "x")
import make_short as m, variety as V, toon, sim_stage2 as S
from collections import Counter

fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(info) if info else ""))
    if not ok:
        fails.append(name)

# ---- inventory reconciles with the files on disk
inv = V.inventory()
painted = set(inv["ordinary_painted_animals"]) | set(inv["dinosaurs_prehistoric"]) | set(inv["painted_folklore"]) | set(inv["painted_hybrids"])
files = {f[:-10] for f in os.listdir(ROOT) if f.endswith("sprites.py") and not f.endswith("posessprites.py")} - {"sheet_to_", "lionwalk"}
hyb2 = {f[:-10] for f in os.listdir(os.path.join(ROOT, "hyb2")) if f.endswith("sprites.py")}
check("inventory: 37 unique painted creatures, no overlap between categories", len(painted) == 37 and sum(len(inv[k]) for k in ("ordinary_painted_animals", "dinosaurs_prehistoric", "painted_folklore", "painted_hybrids")) == 37)
check("inventory: every sprite file on disk is listed exactly once", (files | hyb2) == painted, sorted((files | hyb2) ^ painted))
missing_draw = [b for b in V.PROCEDURAL_FOLKLORE if b not in toon.KINDS]
check("inventory: all 14 procedural folklore bodies have a drawing function in toon.KINDS", not missing_draw, missing_draw)

# ---- all nine painted hybrids load; the switch turns it back
check("all 9 painted hybrids load (hyb2 on the path)", set(toon.painted_pairs()) == set(V.PAINTED_HYBRIDS), sorted(toon.painted_pairs()))

# ---- the 7 newly reachable hybrids are loadable (load level only: NOT a render test)
bad = []
for name, (a_, b_) in V.PAINTED_HYBRIDS.items():
    sp, ps = toon._sprite_set(name), toon._pose_set(name)
    if not (sp and len(sp["frames"]) >= 9 and ps and "walk" in ps and name in toon.GAIT and name in toon.FOOT_W and m.painted_hybrid_for(*sorted((a_, b_)), 1) == name):
        bad.append(name)
check("every painted hybrid loads: 9+ walk frames, pose set with walk, gait entry, found by painted_hybrid_for", not bad, bad)

# ---- anatomy rules
check("sensible_pair: wolf+owl ok, ant+whale no, camel+crab no, lion+jellyfish (procedural) no", V.sensible_pair("wolf", "owl") and not V.sensible_pair("ant", "whale")
      and not V.sensible_pair("camel", "crab") and not V.sensible_pair("lion", "jellyfish"))
check("place_fit: whale on Mars = 0, camel in the Sahara = 3", V.place_fit(("whale", "octopus"), "Mars") == 0 and V.place_fit(("camel", "lizard"), "the Sahara desert") == 3)

# ---- simulation
real = S.real_history()
new30 = S.simulate(30, real, 11, True)
new300 = S.simulate(300, real, 5, True)
# Stage 3: the old picker is no longer reachable by default (hybrid boundary); the comparison with the OLD logic uses the rollback switch.
os.environ["NIGHTREEL_HYB_BOUNDARY"] = "0"
old30 = S.simulate(30, real, 11, False)
old300 = S.simulate(300, real, 5, False)
del os.environ["NIGHTREEL_HYB_BOUNDARY"]
sn, so = S.stats(new300), S.stats(old300)
cn, co = S.checks(new300, real), S.checks(old300, real)
check("OLD logic crashes (ran out of ideas) in a long run, NEW does not", so["crash"] is not None and sn["crash"] is None, so["crash"])
check("all 9 painted hybrids selected in the 300-episode run", {p for p, _ in sn["hybrid_pairs"] if True} >= {"+".join(sorted(v)) for v in V.PAINTED_HYBRIDS.values()})
check("hybrids: at least 40 distinct pairs in 150 hybrid episodes (old: 2)", len(sn["hybrid_pairs"]) >= 40, len(sn["hybrid_pairs"]))
check("hybrids: no pair takes more than 8% of hybrid episodes", sn["hybrid_top_share"] <= 0.08, sn["hybrid_top_share"])
check("painted hybrids get about half of the hybrid episodes", 0.4 <= sn["hybrid_painted_share"] <= 0.65, sn["hybrid_painted_share"])
animals = {a for a, _ in sn["folk_animals"]}
check("folklore: all 16 allowed animals appear", animals == set(V.FOLK_ANIMALS_EXT), sorted(set(V.FOLK_ANIMALS_EXT) - animals))
check("folklore: no animal above 11% of folklore episodes", sn["folk_animal_top_share"] <= 0.11, sn["folk_animal_top_share"])
bodies = {b for b, _ in sn["folk_bodies"]}
check("folklore: at least 13 of 14 body shapes appear", len(bodies) >= 13, sorted(set(V.PROCEDURAL_FOLKLORE) - bodies))
check("folklore: no body above 14%", sn["folk_body_top_share"] <= 0.14, sn["folk_body_top_share"])
check("repetition: no pair in the last 12 hybrids, no parent in the last 3 hybrids", cn["pair_repeat_within_12"] == 0 and cn["parent_repeat_within_3_hybrids"] == 0, cn)
check("repetition: no same place in the last 4 hybrids", cn["same_place_in_last_4"] == 0)
check("repetition: same animal in adjacent videos at most 2% of episodes", cn["same_animal_in_adjacent_videos"] <= 6, cn["same_animal_in_adjacent_videos"])
check("environment: no hybrid with a water-bound parent on a dry place, no nonsensical procedural pair", cn["env_incompatible_hybrids"] == 0 and cn["nonsensical_procedural_pairs"] == 0)
check("story concepts: premise never repeats within 3 episodes; every episode has a different combination", cn["same_premise_in_last_3"] == 0 and sn["concept_combos_unique"].split("/")[0] == sn["concept_combos_unique"].split("/")[1], sn["concept_combos_unique"])
for ax, lim in (("premise", 0.12), ("progression", 0.25), ("ending", 0.20), ("encounter", 0.30)):
    top = sn["concept_" + ax][0][1] / sum(c for _, c in sn["concept_" + ax])
    check(f"story concepts: top {ax} share <= {lim}", top <= lim, round(top, 3))
check("story concepts: all 14 premises used", len(sn["concept_premise"]) == 14, len(sn["concept_premise"]))
# does not just swap one repetitive group for another: top-3 share of hybrids and folk animals
import random as _r
_r.seed(1)
base = sorted(sum(sorted(Counter(_r.choices(range(16), k=150)).values(), reverse=True)[:3]) / 150 for _ in range(500))[475]     # 95th percentile of pure random picking
t3h = sum(c for _, c in sn["hybrid_pairs"][:3]) / sum(c for _, c in sn["hybrid_pairs"])
t3f = sum(c for _, c in sn["folk_animals"][:3]) / sum(c for _, c in sn["folk_animals"])
check("no new dominant group: top-3 hybrid pairs < 25% (by design the 9 painted hybrids take half: 3 x 5.5% = 17% expected); top-3 folk animals not above what pure random picking gives (95th percentile)", t3h < 0.25 and t3f <= base, (round(t3h, 3), round(t3f, 3), round(base, 3)))

# ---- switch OFF restores the old behaviour
m.VARIETY_ON = False
check("switch OFF: variety_hint has no concept block", "STORY CONCEPT" not in m.variety_hint())
m.VARIETY_ON = True
m.CONCEPT[0] = V.make_concept({"desert"}, "predator", [])
check("switch ON: variety_hint carries the concept block", "STORY CONCEPT" in m.variety_hint())
m.CONCEPT[0] = None

# ---- a concept entry survives a round trip through history.json lines
c = V.make_concept({"ocean", "water"}, "water", [])
back = V.parse_concepts([V.concept_entry("hybrid", 3, c)])
check("concept memory line round-trips", back and all(back[0][k] == c[k] for k in ("premise", "motive", "event", "encounter", "progression", "ending")))
check("concept memory lines are not counted as stories", m._is_mem(V.concept_entry("hybrid", 3, c)))

# ---- painted folklore: every painted folk animal really resolves to a painting
toon.LION_SPRITE["on"] = True
miss = []
for a in V.FOLK_ANIMALS_EXT:
    sp = toon.folk_creature(a, {"body": "beast", "palette": "ash", "eyes": "red", "size": "medium"})
    if a in ("snake", "owl", "bat"):
        continue
    if not sp.get("painted"):
        miss.append(a)
check("painted folklore: all painted animals in the folk list resolve to a painting", not miss, miss)

print("\nFAILED:" if fails else "\nALL PASS", fails)
sys.exit(1 if fails else 0)
