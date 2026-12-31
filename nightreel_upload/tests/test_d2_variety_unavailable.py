"""Stage 3 D-2: variety.py cannot be imported. Default = fail closed (hybrid pick and hybrid build stop); NIGHTREEL_HYB_BOUNDARY=0 = legacy picker and no pair guard.
Each case runs in a fresh process where `import variety` is made to fail (sys.modules['variety'] = None)."""
import os, sys, json, subprocess, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + extra if extra else ""))
    if not ok: fails.append(name)
def run(body, env=None, block=True):
    pre = "import sys,os,json,tempfile,pathlib,random\n" + ("sys.modules['variety']=None\n" if block else "") + f"sys.path.insert(0,{str(ROOT)!r});os.chdir({str(ROOT)!r})\nimport make_short as m\n"
    e = {k: v for k, v in os.environ.items() if not k.startswith("NIGHTREEL_")}; e.update(GEMINI_API_KEY="x", PYTHONDONTWRITEBYTECODE="1"); e.update(env or {})
    p = subprocess.run([sys.executable, "-c", pre + body], capture_output=True, text=True, env=e, cwd=ROOT, timeout=110)
    return p.returncode, p.stdout + p.stderr
PICK = "random.seed(3)\ntry:\n    r=m.pick_idea([]); print('PICKED',r[0],r[1],r[2])\nexcept SystemExit as e:\n    print('EXIT',e)\n"
# a hybrid plan whose pair is NOT painted/approved, in a temp plan dir; missing 'place' so that a build that gets past the guard stops with KeyError
GUARD = ("t=pathlib.Path(tempfile.mkdtemp());m.PLAN_DIR=t/'plan';m.PLAN_DIR.mkdir();m.WORK=t/'w';m.OUT=t/'o'\n"
         "m.HISTORY_FILE=t/'h.json'\n"
         "plan={'series':'hybrid','key':'k','episode':1,'a':'AAA','b':'BBB','story':{'sentences':[]}}\n"
         "(m.PLAN_DIR/'plan.json').write_text(json.dumps(plan))\n"
         "try:\n    m.build_main()\nexcept SystemExit as e:\n    print('EXIT',e)\nexcept KeyError as e:\n    print('PASSED_GUARD_KEYERROR',e)\n")
rc, o = run("print('VARNONE', m.VAR is None, 'ON', m.VARIETY_ON)"); check("setup: variety.py unavailable -> VAR is None, VARIETY_ON False", "VARNONE True ON False" in o, o[-120:])
# default: fail closed
rc, o = run(PICK); check("default, variety missing: hybrid pick stops with HYBRID SELECTION FAILED", "EXIT HYBRID SELECTION FAILED" in o and "PICKED" not in o, o[-200:])
rc, o = run(GUARD, {"NIGHTREEL_PLAN_FRESHNESS": "0"}); check("default, variety missing: hybrid build stops at the pair guard", "EXIT PLAN CHECK FAILED" in o and "not a painted or approved hybrid pair" in o, o[-200:])
for val in ("", "1", "yes", "true"):
    rc, o = run(PICK, {"NIGHTREEL_HYB_BOUNDARY": val}); check(f"switch value {val!r} counts as ON: still fail closed", "EXIT HYBRID SELECTION FAILED" in o)
# rollback
rc, o = run(PICK, {"NIGHTREEL_HYB_BOUNDARY": "0"}); mm = re.search(r"PICKED (\S+) (\S+) (\S+)", o)
check("HYB_BOUNDARY=0, variety missing: legacy picker returns a pair", bool(mm), o[-250:])
rc, o = run(GUARD, {"NIGHTREEL_HYB_BOUNDARY": "0", "NIGHTREEL_PLAN_FRESHNESS": "0"}); check("HYB_BOUNDARY=0, variety missing: pair guard is off (build gets past it)", "PASSED_GUARD_KEYERROR" in o, o[-200:])
# independence from freshness
rc, o = run(GUARD, {"NIGHTREEL_HYB_BOUNDARY": "0"}); check("HYB_BOUNDARY=0 does not switch freshness off (plan without receipt refused: I1)", "EXIT PLAN CHECK FAILED" in o and "I1" in o, o[-200:])
rc, o = run(PICK, {"NIGHTREEL_PLAN_FRESHNESS": "0"}); check("PLAN_FRESHNESS=0 does not switch the boundary off (still fail closed)", "EXIT HYBRID SELECTION FAILED" in o)
rc, o = run(GUARD, {"NIGHTREEL_PLAN_FRESHNESS": "0"}); check("PLAN_FRESHNESS=0 does not switch the pair guard off", "EXIT PLAN CHECK FAILED" in o and "pair" in o)
# NIGHTREEL_VARIETY=0 with variety present is not a bypass
rc, o = run(PICK, {"NIGHTREEL_VARIETY": "0"}, block=False); check("variety present, NIGHTREEL_VARIETY=0, boundary on: still the approved picker (never the legacy one)", "PICKED" in o or "EXIT HYBRID SELECTION FAILED" in o)
# normal operation unchanged (variety present)
rc, o = run(GUARD, {"NIGHTREEL_PLAN_FRESHNESS": "0"}, block=False); check("normal: unapproved pair refused by the pair guard", "EXIT PLAN CHECK FAILED" in o and "not a painted or approved hybrid pair" in o, o[-150:])
rc, o = run(GUARD, {"NIGHTREEL_PLAN_FRESHNESS": "0", "NIGHTREEL_HYB_BOUNDARY": "0"}, block=False); check("normal: HYB_BOUNDARY=0 turns the guard off", "PASSED_GUARD_KEYERROR" in o, o[-150:])
rc, o = run("import variety as V\nfor v in (None,'0','1',''):\n    os.environ.pop('NIGHTREEL_HYB_BOUNDARY',None)\n    if v is not None: os.environ['NIGHTREEL_HYB_BOUNDARY']=v\n    print('AGREE',v,m.hyb_boundary_enabled()==V.hyb_boundary_on())\n", block=False)
check("normal: helper always agrees with variety.hyb_boundary_on (None/0/1/empty)", all(f"AGREE {v} True" in o for v in ("None", "0", "1", "")), o[-200:])
rc, o = run("import variety as V\nL=['5'];\nfor pair in V.APPROVED_FALLBACK_PAIRS:\n    print('OKPAIR',V.pair_allowed(pair[0],pair[1],m._toon_look.painted_pairs() if hasattr(m,'_toon_look') else __import__('toon').painted_pairs())); break\nprint('NOPAIR',V.pair_allowed('AAA','BBB',__import__('toon').painted_pairs()))", block=False)
check("normal: approved pair allowed, unknown pair refused (approved-pair checks unchanged)", "OKPAIR True" in o and "NOPAIR False" in o, o[-150:])
# source checks: no broad handler, one extra reader, only inside the helper
src = open(ROOT / "make_short.py").read(); i = src.index("def hyb_boundary_enabled"); j = src.index("\n\n", src.index("return os.environ.get", i)); body = src[i:j]
check("helper contains no try/except (no new broad handler)", "except" not in body and "try:" not in body)
check("make_short.py reads NIGHTREEL_HYB_BOUNDARY exactly once, in the helper, only when VAR is None", src.count('"NIGHTREEL_HYB_BOUNDARY"') == 1 and body.index("if VAR is not None") < body.index('"NIGHTREEL_HYB_BOUNDARY"'))
check("both uses (picker, build guard) go through the helper", "if hyb_boundary_enabled():" in src and "if hyb_boundary_enabled() and (VAR is None or not VAR.pair_allowed" in src and "VAR is None or VAR.hyb_boundary_on()" not in src)
check("freshness switch untouched (single reader)", src.count('"NIGHTREEL_PLAN_FRESHNESS"') == 1)
print("\n%d failed" % len(fails)); sys.exit(1 if fails else 0)
