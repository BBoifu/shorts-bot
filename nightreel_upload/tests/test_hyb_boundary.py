"""Stage 3 step 2: the hybrid selection boundary. Only painted hybrids + the 34 approved generated pairs may ever be chosen; the 26 POOR and the 371
unreviewed pairs never; share 0.6 / pair window 12 / parent block 3 unchanged; no old-picker bypass; no valid pair -> the run stops visibly."""
import os, sys, csv, random, subprocess, pathlib, json, re, collections
ROOT = pathlib.Path(__file__).resolve().parents[1]
os.environ["GEMINI_API_KEY"] = "x"; sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
import toon, variety as V, make_short as m
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + extra if extra else ""))
    if not ok: fails.append(name)
def pairs_of(f):
    return {tuple(sorted((r["parent_a"], r["parent_b"]))) for r in csv.DictReader(open(ROOT / "hyb_boundary" / f))}
OK34, POOR26 = pairs_of("approved_fallback_34.csv"), pairs_of("excluded_poor_26.csv")
check("approved list has 34 pairs and equals the code constant", len(OK34) == 34 and set(V.APPROVED_FALLBACK_PAIRS) == OK34)
check("POOR list has 26 pairs, none approved", len(POOR26) == 26 and not (POOR26 & OK34))
check("every approved pair is a sensible pair", all(V.sensible_pair(a, b) for a, b in OK34))
PP = toon.painted_pairs(); PLACES = m.PLACES + [p for p in V.NEW_PLACES if p[0] not in [q[0] for q in m.PLACES]]
painted = {tuple(sorted(v)) for v in PP.values()}
pairs, pp = V.hybrid_candidates(PP, PLACES)
proc = {k for k, v in pairs.items() if v is None}
check("candidate pool = painted pairs + exactly the 34 approved", proc == OK34 and len(pairs) == len(painted) + 34, f"({len(painted)} painted + {len(proc)} generated)")
check("no POOR pair in the pool", not (set(pairs) & POOR26))
ALL = {tuple(sorted((a, b))) for a in V.ANIMAL for b in V.ANIMAL if a < b and V.sensible_pair(a, b)}
check("the 371 never-reviewed pairs are outside the pool", len((ALL - painted - OK34 - POOR26) & set(pairs)) == 0)
# long seeded runs
bad, painted_n, tot, gap_viol, parent_viol = 0, 0, 0, 0, 0
for seed in range(6):
    rng = random.Random(seed); hist = []
    for ep in range(300):
        key, a, b, pl, info = V.pick_hybrid(hist, PP, PLACES, rng=rng)
        pr = tuple(sorted((a, b)))
        if pr not in painted and pr not in OK34: bad += 1
        past = [x for x in (V._hybrid_key(k) for k in hist) if x]
        if pr in [p for p, _ in past[-12:]]: gap_viol += 1
        if any(x in pr for p, _ in past[-3:] for x in p): parent_viol += 1
        painted_n += 1 if info["painted"] else 0; tot += 1
        hist.append(key)
check("1800 picks: always painted or approved", bad == 0, f"(bad={bad})")
check("1800 picks: pair window 12 respected", gap_viol == 0, f"(violations={gap_viol})")
check("1800 picks: parent block 3 respected", parent_viol == 0, f"(violations={parent_viol})")
share = painted_n / tot
check("painted share still about the stage 2 level (0.45-0.60)", 0.45 <= share <= 0.60, f"(measured {share:.3f})")
src = open(ROOT / "variety.py").read()
check("constants unchanged in source: share 0.6, window 12, parent block 3", "painted_share=0.6" in src and "past[-12:]" in src and "past[-3:]" in src)
# no valid pair: every place blocked by recency -> error, not a silent pick
one = [PLACES[0]]; hist = [f"bat+crocodile@{PLACES[0][0]}"] * 4
try:
    V.pick_hybrid(hist, PP, one, rng=random.Random(1)); raised = False
except V.NoValidHybridError:
    raised = True
check("no valid pair -> NoValidHybridError (no relaxation, no outside pair)", raised)
# the real pick_idea
def run_snippet(code, env):
    e = dict(os.environ, **env); e["GEMINI_API_KEY"] = "x"
    r = subprocess.run([sys.executable, "-c", "import os,sys,json,random\nsys.path.insert(0,%r);os.chdir(%r)\nimport make_short as m,variety as V,toon\n" % (str(ROOT), str(ROOT)) + code],
                       capture_output=True, text=True, env=e, cwd=str(ROOT))
    return r
ok_pairs = json.dumps(sorted(["+".join(p) for p in OK34 | painted]))
snip_ok = "random.sample=lambda *a,**k:(_ for _ in ()).throw(AssertionError('old picker used'))\nallowed=set(%s)\nbad=0\nfor s in range(40):\n    random.seed(s)\n    k,a,b,pl=m.pick_idea([])\n    bad+= ('+'.join(sorted((a,b))) not in allowed)\nprint('JSON'+json.dumps({'bad':bad,'n':40}))\n" % ok_pairs
for tag, env in (("default", {}), ("NIGHTREEL_VARIETY=0 (bypass 3)", {"NIGHTREEL_VARIETY": "0"})):
    r = run_snippet(snip_ok, env)
    try: res = json.loads(r.stdout.split("JSON", 1)[1])
    except Exception: res = {"bad": -1}
    check(f"pick_idea {tag}: 40 picks all allowed, old picker never used", res["bad"] == 0, r.stderr[-200:] if res["bad"] else "")
snip_exc = "V.pick_hybrid=lambda *a,**k:(_ for _ in ()).throw(ValueError('boom'))\nrandom.sample=lambda *a,**k:(_ for _ in ()).throw(AssertionError('old picker used'))\nm.pick_idea([])\n"
r = run_snippet(snip_exc, {})
check("picker error -> run stops with a clear message (bypass 2 closed)", r.returncode != 0 and "HYBRID SELECTION FAILED" in (r.stdout + r.stderr) and "old picker used" not in r.stderr)
snip_blk = "m.PLACES=[m.PLACES[0]]\nh=['bat+crocodile@'+m.PLACES[0][0]]*4\nm.pick_idea(h)\n"
r = run_snippet(snip_blk, {})
check("no valid pair -> run exits with an error, nothing is made (bypass 1 closed)", r.returncode != 0 and "HYBRID SELECTION FAILED" in (r.stdout + r.stderr))
r = run_snippet(snip_blk, {"NIGHTREEL_HYB_BOUNDARY": "0"})
check("rollback NIGHTREEL_HYB_BOUNDARY=0 (set before start): blocked-pool case no longer stops", r.returncode == 0)
# --- consistency of the switch (D1): one reader, called on every use
snip_default = "print('JSON'+json.dumps({'v':V.hyb_boundary_on(),'src':'HYB_BOUNDARY' in dir(V)}))"
r = run_snippet(snip_default, {}); res = json.loads(r.stdout.split("JSON", 1)[1])
check("default (variable unset): boundary ON", res["v"] is True)
r = run_snippet(snip_default, {"NIGHTREEL_HYB_BOUNDARY": ""}); res = json.loads(r.stdout.split("JSON", 1)[1])
check("empty value is not 0: boundary stays ON", res["v"] is True)
r = run_snippet(snip_default, {"NIGHTREEL_HYB_BOUNDARY": "0"}); res = json.loads(r.stdout.split("JSON", 1)[1])
check("rollback set before start: variety.py reports boundary OFF", res["v"] is False)
check("no second copy of the switch is kept in variety.py (no module constant)", "HYB_BOUNDARY =" not in src and "HYB_BOUNDARY = " not in src)
msrc = open(ROOT / "make_short.py").read()
_i = msrc.index("def hyb_boundary_enabled"); _body = msrc[_i:msrc.index("\n\n", msrc.index("return os.environ.get", _i))]
check("make_short.py reads the variable itself only inside hyb_boundary_enabled and only when variety.py is not loaded (D-2)", msrc.count('"NIGHTREEL_HYB_BOUNDARY"') == 1 and _body.index("if VAR is not None") < _body.index('"NIGHTREEL_HYB_BOUNDARY"'))
# rollback ON must really allow an unapproved pair (both through pick_hybrid and through pick_idea), and OFF->ON must restore the boundary at once
snip_open = ("import collections\nallowed=set(%s)\nlog=[]\n"
             "def run(label,n):\n    out=0\n    for s in range(n):\n        random.seed(s); k,a,b,pl=m.pick_idea([])\n        out+= ('+'.join(sorted((a,b))) not in allowed)\n    return out\n"
             "res={}\nres['unapproved_picks_rollback_on']=run('r',300)\n"
             "os.environ['NIGHTREEL_HYB_BOUNDARY']='1'\nres['unapproved_picks_after_switch_back']=run('b',300)\n"
             "os.environ['NIGHTREEL_HYB_BOUNDARY']='0'\nres['module_agrees_off']=(V.hyb_boundary_on() is False)\n"
             "res['pick_hybrid_unapproved_rollback_on']=sum(('+'.join(sorted(V.pick_hybrid([],toon.painted_pairs(),m.PLACES,rng=random.Random(s))[1:3])) not in allowed) for s in range(300))\n"
             "os.environ['NIGHTREEL_HYB_BOUNDARY']='1'\nres['module_agrees_on']=(V.hyb_boundary_on() is True)\n"
             "res['pick_hybrid_unapproved_boundary_on']=sum(('+'.join(sorted(V.pick_hybrid([],toon.painted_pairs(),m.PLACES,rng=random.Random(s))[1:3])) not in allowed) for s in range(300))\n"
             "print('JSON'+json.dumps(res))\n") % ok_pairs
r = run_snippet(snip_open, {"NIGHTREEL_HYB_BOUNDARY": "0"})
try: res = json.loads(r.stdout.split("JSON", 1)[1])
except Exception: res = {}
check("ROLLBACK ON: an unapproved pair IS selectable through pick_idea", res.get("unapproved_picks_rollback_on", 0) > 0, f"({res.get('unapproved_picks_rollback_on')} of 300)")
check("switching back to 1 in the same process restores the boundary immediately in pick_idea", res.get("unapproved_picks_after_switch_back") == 0)
check("ROLLBACK ON: an unapproved pair IS selectable through pick_hybrid directly", res.get("pick_hybrid_unapproved_rollback_on", 0) > 0, f"({res.get('pick_hybrid_unapproved_rollback_on')} of 300)")
check("make_short and variety agree on both settings (changed after import)", res.get("module_agrees_off") is True and res.get("module_agrees_on") is True)
check("boundary ON again: pick_hybrid never returns an unapproved pair", res.get("pick_hybrid_unapproved_boundary_on") == 0)
print("ALL HYBRID BOUNDARY CHECKS PASSED" if not fails else "FAILED: " + "; ".join(fails))
sys.exit(1 if fails else 0)
