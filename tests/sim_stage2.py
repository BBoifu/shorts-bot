"""Stage 2 selection simulation: runs the real pick_idea / folk_variety / concept code over N episodes (no Gemini, no rendering).
ASSUMPTION (declared in the report): when the real pipeline asks Gemini for the folklore animal, it follows the soft preference 70% of the time;
the other 30% it picks any animal from the list at random. Hybrid choices are NOT assumed: pick_idea is fully deterministic code."""
import sys, os, json, random, math
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault("GEMINI_API_KEY", "x")
import make_short as m
import variety as V
import toon

OLD_PAIRS = {"dreadmane": ("lion", "scorpion"), "nightstalker": ("wolf", "owl")}      # what production can load today


def simulate(n, start_history, seed, new=True, follow_pref=0.7):
    random.seed(seed)
    mem = list(start_history)
    m.VARIETY_ON = new
    orig_raw, orig_pp = m._raw_history, toon.painted_pairs
    m._raw_history = lambda: list(mem)
    if not new:
        toon.painted_pairs = lambda: dict(OLD_PAIRS)
    orig_fa = list(m.FOLK_ANIMALS)
    m.FOLK_ANIMALS[:] = (V.FOLK_ANIMALS_EXT if new else ["bull", "wolf", "bear", "fox", "snake", "owl", "lion", "cheetah", "crocodile", "bat"])
    eps = []
    try:
        for i in range(n):
            hist = [k for k in mem if not m._is_mem(k)]
            series = "folklore" if len(hist) % 2 == 1 else "hybrid"
            episode = 1 + sum(1 for k in hist if k.startswith("folk:") == (series == "folklore"))
            m.CONCEPT[0] = None
            if series == "folklore":
                var = m.folk_variety(hist)
                animal = None
                if new and var.get("animal_pref") and random.random() < follow_pref:
                    animal = random.choice(var["animal_pref"])
                else:
                    animal = random.choice(m.FOLK_ANIMALS)
                body = random.choice(var["bodies"])
                key = f"folk:{animal}:L{i}|{body}|{var['type']}|{random.choice(var['palettes'])}|{var['region']}|{var['origin']}"
                rec = {"i": i, "series": series, "animal": animal, "body": body, "type": var["type"], "format": var["format"], "key": key}
            else:
                try:
                    key, a, b, place = m.pick_idea(hist)
                except RuntimeError as e_:
                    eps.append({"i": i, "series": "CRASH", "error": str(e_)})
                    break
                if new:
                    tags = V.place_tags(place[0])
                    m._set_concept("hybrid", tags, V.creature_class(None, (a, b)), rivals=V.rivals_for(tags, (a, b)))
                pp = {tuple(sorted(v)): k for k, v in (toon.painted_pairs()).items()}
                rec = {"i": i, "series": series, "a": a, "b": b, "pair": f"{a}+{b}", "place": place[0], "painted": pp.get(tuple(sorted((a, b)))), "key": key}
            if m.CONCEPT[0]:
                rec["concept"] = {k: v for k, v in m.CONCEPT[0].items() if k != "text"}
                mem.append(V.concept_entry(series, episode, m.CONCEPT[0]))
            mem.append(key)
            eps.append(rec)
    finally:
        m._raw_history, toon.painted_pairs = orig_raw, orig_pp
        m.FOLK_ANIMALS[:] = orig_fa
        m.VARIETY_ON = True
    return eps


def stats(eps):
    hy = [e for e in eps if e["series"] == "hybrid"]; fo = [e for e in eps if e["series"] == "folklore"]
    s = {"crash": next((e["error"] + f" (at episode {e['i'] + 1})" for e in eps if e["series"] == "CRASH"), None), "episodes": len(eps), "hybrid_episodes": len(hy), "folklore_episodes": len(fo)}
    s["hybrid_pairs"] = Counter(e["pair"] for e in hy).most_common()
    s["hybrid_painted_share"] = round(sum(1 for e in hy if e["painted"]) / max(1, len(hy)), 3)
    s["hybrid_places"] = Counter(e["place"] for e in hy).most_common()
    s["folk_animals"] = Counter(e["animal"] for e in fo).most_common()
    s["folk_bodies"] = Counter(e["body"] for e in fo).most_common()
    s["folk_formats"] = Counter(e["format"] for e in fo).most_common()
    cc = [e["concept"] for e in eps if e.get("concept")]
    for ax in ("premise", "motive", "encounter", "progression", "ending"):
        s["concept_" + ax] = Counter(c[ax] for c in cc).most_common()
    s["concept_combos_unique"] = f"{len(set(tuple(sorted((k, v) for k, v in c.items() if k != 'class')) for c in cc))}/{len(cc)}"
    def share(counter):
        t = sum(c for _, c in counter) or 1
        return round(counter[0][1] / t, 3) if counter else 0
    def ent(counter):
        t = sum(c for _, c in counter) or 1
        return round(-sum(c / t * math.log(c / t) for _, c in counter) / math.log(max(2, len(counter))), 3) if counter else 0
    s["hybrid_top_share"], s["hybrid_norm_entropy"] = share(s["hybrid_pairs"]), ent(s["hybrid_pairs"])
    s["folk_animal_top_share"], s["folk_animal_norm_entropy"] = share(s["folk_animals"]), ent(s["folk_animals"])
    s["folk_body_top_share"], s["folk_body_norm_entropy"] = share(s["folk_bodies"]), ent(s["folk_bodies"])
    return s


def checks(eps, start_history):
    """Repetition + environment checks on a simulated run."""
    out = {"pair_repeat_within_12": 0, "parent_repeat_within_3_hybrids": 0, "same_animal_in_adjacent_videos": 0, "same_premise_in_last_3": 0,
           "same_body_in_last_3_folk": 0, "env_incompatible_hybrids": 0, "nonsensical_procedural_pairs": 0, "same_place_in_last_4": 0}
    hy, fo = [], []
    prev_animals = []
    for e in eps:
        if e["series"] == "CRASH":
            continue
        if e["series"] == "hybrid":
            pr = tuple(sorted((e["a"], e["b"])))
            if pr in [h for h in hy[-12:]]:
                out["pair_repeat_within_12"] += 1
            if any(x in set(sum([list(h) for h in hy[-3:]], [])) for x in pr):
                out["parent_repeat_within_3_hybrids"] += 1
            if e["place"] in [p for p in [x["place"] for x in eps if x["series"] == "hybrid" and x["i"] < e["i"]][-4:]]:
                out["same_place_in_last_4"] += 1
            if not e["painted"] and not V.sensible_pair(e["a"], e["b"]):
                out["nonsensical_procedural_pairs"] += 1
            if not e["painted"] and V.place_fit((e["a"], e["b"]), e["place"]) <= 0:
                out["env_incompatible_hybrids"] += 1
            hy.append(pr)
            cur = {e["a"], e["b"]}
        else:
            if e["body"] in [f["body"] for f in fo[-3:]]:
                out["same_body_in_last_3_folk"] += 1
            fo.append(e)
            cur = {e["animal"]}
        if prev_animals and (cur & prev_animals[-1]):
            out["same_animal_in_adjacent_videos"] += 1
        prev_animals.append(cur)
    prem = [e["concept"]["premise"] for e in eps if e.get("concept")]
    for i in range(1, len(prem)):
        if prem[i] in prem[max(0, i - 3):i]:
            out["same_premise_in_last_3"] += 1
    return out


def real_history():
    return json.load(open(os.path.join(ROOT, "history.json")))


if __name__ == "__main__":
    res = {}
    for label, new, hist in (("NEW_30_from_real_history", True, real_history()), ("OLD_30_from_real_history", False, real_history()),
                              ("NEW_30_fresh", True, []), ("NEW_300_long_run", True, real_history()), ("OLD_300_long_run", False, real_history())):
        n = 300 if "300" in label else 30
        eps = simulate(n, hist, seed=11, new=new)
        res[label] = {"stats": stats(eps), "checks": checks(eps, hist), "episodes": [{k: v for k, v in e.items() if k != "key"} for e in eps]}
        print(label, "done")
    json.dump(res, open(os.path.join(ROOT, "..", "sim_results.json"), "w"), indent=1, default=str)
    print("written")
