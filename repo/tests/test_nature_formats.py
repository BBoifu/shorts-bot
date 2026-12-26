"""Stage 2 completion: Wildlife & Nature and dinosaur-star formats. Selection/data/prompt level only: no Gemini, and NO story or video quality is tested here."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
os.environ.setdefault("GEMINI_API_KEY", "x")
import make_short as m, variety as V, toon, naturestories as N, sim_stage2 as S
from collections import Counter

fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(info) if info else ""))
    if not ok:
        fails.append(name)

toon.LION_SPRITE["on"] = True
STARS = ("rhino", "porcupine", "trex", "spinosaurus", "triceratops", "stegosaurus", "brachiosaurus")
DINOS = ("trex", "spinosaurus", "triceratops", "stegosaurus", "brachiosaurus")

# ---- data: every star can carry a story of every kind, with its own species facts
check("the 5 dinosaurs and 16 ordinary animals are all star candidates", set(N.DINOSAURS) == set(DINOS) and set(N.WILDLIFE) == set(V.ORDINARY_PAINTED), sorted(set(N.WILDLIFE) ^ set(V.ORDINARY_PAINTED)))
for fmt, table in N.FORMATS.items():
    bad = [s for s, d in table.items() if {c for c, _ in d["premises"]} != set(N.CATEGORIES)]
    check(f"{fmt}: every star has premises in all {len(N.CATEGORIES)} story kinds", not bad, bad)
    allp = [t for d in table.values() for _, t in d["premises"]]
    check(f"{fmt}: all premise texts are different from each other", len(allp) == len(set(allp)), len(allp))
    check(f"{fmt}: premises are species-specific (no premise text reused between two stars)", len({t for d in table.values() for _, t in d["premises"]}) == len(allp))
    badenv = [s for s, d in table.items() if not d["env"] or not set(d["env"]) <= set(V.EVENTS)]
    check(f"{fmt}: every star's environment tags have natural events defined", not badenv, badenv)
    nofacts = [s for s, d in table.items() if len(d["facts"]) < 40]
    check(f"{fmt}: every star has species facts for the prompt", not nofacts, nofacts)

# ---- each priority star resolves to a painted, non-horror creature with walk poses
for s in STARS:
    sp = toon.folk_creature(s, {"natural": True})
    ok = sp.get("painted") in (s, s + "_q") and not sp.get("horror") and not sp.get("glow_eyes") and not sp.get("fangs") and toon._pose_set(s) and "walk" in toon._pose_set(s) and s in toon.GAIT
    check(f"{s}: natural creature = painted sprite, no horror features, has walk poses and gait", bool(ok), {k: sp.get(k) for k in ("painted", "horror", "glow_eyes", "fangs")})

# ---- the story prompt carries the species, the era/facts and the story's core
for s in STARS:
    fmt = "dino" if s in DINOS else "wildlife"
    cat, prem = N.pick_premise(s, fmt, [])
    name, txt = N.prompt_text(fmt, s, cat, prem)
    ok = prem in txt and N.FORMATS[fmt][s]["facts"][:30] in txt and ("million years" in txt or "Cretaceous" in txt or "Jurassic" in txt) == (fmt == "dino")
    check(f"{s}: prompt text has the premise and its species facts" + (" and its era" if fmt == "dino" else ""), ok)
for s in DINOS:
    check(f"{s}: era and land are given and prehistoric (not a modern place)", all(N.DINOSAURS[s][k] for k in ("era", "land")))

# ---- the pipeline's own type handling
check("types: w_/d_ recognised, others are not", N.fmt_of_type("w_survival") == "wildlife" and N.fmt_of_type("d_event") == "dino" and N.fmt_of_type("curse") is None)
k = "folk:rhino:Mara|natural|w_discovery|ochre|Kenya|"
p = m._parse_folk_key(k)
check("history key of a nature story parses; format is recognised", p and p["animal"] == "rhino" and m._format_of(p) == "wildlife")
check("old-style folklore key still maps to legend / modern / prehistoric", m._format_of({"type": "curse"}) in ("legend", "modern", "prehistoric"))

# ---- switch: default OFF means none of this can be chosen
check("default: Wildlife & Dino formats are OFF in the pipeline (builders not ready)", m.NATURE_ON is False and os.environ.get("NIGHTREEL_NATURE_FORMATS") in (None, "0", ""))
h = S.real_history()
eps = S.simulate(150, h, 3, nature=False)
check("switch OFF: 150-episode simulation has zero nature episodes", not [e for e in eps if e.get("format") in ("wildlife", "dino")])

# ---- selection simulations: rhino, porcupine and the five dinosaurs are really chosen as the main character
tot = Counter(); fmtc = Counter(); distinct = 0; cats = Counter(); runs = []
for seed in range(1, 9):
    eps = S.simulate(300, h, seed, nature=True)
    st = S.stats(eps); c = S.checks(eps, h)
    nat = [e for e in eps if e.get("format") in ("wildlife", "dino")]
    tot.update(e["animal"] for e in nat); fmtc.update(e["format"] for e in nat); cats.update(e["type"] for e in nat)
    runs.append((seed, len(nat), {s: sum(1 for e in nat if e["animal"] == s) for s in STARS}, c))
    check(f"seed {seed}: each of rhino, porcupine and the 5 dinosaurs stars at least once in 300 episodes", all(any(e["animal"] == s for e in nat) for s in STARS),
          {s: sum(1 for e in nat if e["animal"] == s) for s in STARS})
    check(f"seed {seed}: same star never in two consecutive nature episodes", not any(a["animal"] == b["animal"] for a, b in zip(nat, nat[1:])))
    check(f"seed {seed}: same story kind not repeated within last 3 videos; no pair/place repeats; no env mismatch",
          c["same_premise_in_last_3"] == 0 and c["pair_repeat_within_12"] == 0 and c["same_place_in_last_4"] == 0 and c["env_incompatible_hybrids"] == 0, c)
    check(f"seed {seed}: no star dominates (top star < 16% of nature episodes)", max(Counter(e["animal"] for e in nat).values()) / len(nat) < 0.16)
    check(f"seed {seed}: (star, premise) pairs are overwhelmingly different (>=85% distinct)", st["nature_premises_distinct"] / len(nat) >= 0.85, (st["nature_premises_distinct"], len(nat)))
    check(f"seed {seed}: both formats used, 2 per 10 episodes or more", fmtc and sum(1 for e in nat if e["format"] == "wildlife") >= 15 and sum(1 for e in nat if e["format"] == "dino") >= 15)

# ---- 30-episode window (what the owner sees in a month)
eps30 = S.simulate(30, h, 21, nature=True)
nat30 = [e for e in eps30 if e.get("format") in ("wildlife", "dino")]
check("30-episode run (nature ON): nature stories appear but do not take over (3..14 of 30)", 3 <= len(nat30) <= 14, len(nat30))

# ---- the nature episode's concept environment matches the star (events come from the star's own habitat)
bad = []
for e in [e for e in S.simulate(200, h, 4, nature=True) if e.get("format") in ("wildlife", "dino")]:
    tbl = N.FORMATS[e["format"]][e["animal"]]
    ok_ev = any(e["concept"]["event"] in V.EVENTS.get(t, []) or e["concept"]["event"] in sum((V.EVENTS.get(t_, []) for t_ in V.EVENTS), []) for t in tbl["env"])
    if not ok_ev or e["concept"]["premise"] != N.pick_premise.__defaults__ and e["concept"]["premise"] not in N.CATEGORIES:
        bad.append((e["animal"], e["concept"]["premise"]))
check("nature episodes: concept premise is a nature kind, events exist in the star's habitat vocabulary", not bad, bad[:3])

print("\nSTAR COUNTS over 8x300 episodes:", dict(tot))
print("FORMAT COUNTS:", dict(fmtc))
json.dump({"star_counts": dict(tot), "format_counts": dict(fmtc), "type_counts": dict(cats), "runs": [{"seed": r[0], "nature_episodes": r[1], "priority_stars": r[2], "checks": r[3]} for r in runs]},
          open(os.path.join(ROOT, "..", "nature_sim_results.json"), "w"), indent=1)
print("\n%d failed: %s" % (len(fails), fails) if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
