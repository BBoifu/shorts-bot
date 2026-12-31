"""Stage 3 D3 step A: plan receipt, integrity, 20 h freshness, override, same-run, restamp, switches, pair guard."""
import os, sys, json, pathlib, tempfile, datetime as dt, subprocess, random, shutil
ROOT = pathlib.Path(__file__).resolve().parents[1]
os.environ["GEMINI_API_KEY"] = "x"; sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
for k in ("NIGHTREEL_PLAN_FRESHNESS", "NIGHTREEL_HYB_BOUNDARY", "NIGHTREEL_ALLOW_OLD_PLAN", "NIGHTREEL_REQUIRE_SAME_RUN", "NIGHTREEL_PLAN_MAX_AGE_H", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"):
    os.environ.pop(k, None)
import make_short as m, variety as V, toon
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + extra if extra else ""))
    if not ok: fails.append(name)
UTC = dt.timezone.utc
NOW = dt.datetime.now(UTC)
def iso(t): return t.strftime("%Y-%m-%dT%H:%M:%SZ")
def setup(key="eel+zebra@a swamp", hist=True, receipt=True, age_h=1.0, series="hybrid", plan_extra=None):
    t = pathlib.Path(tempfile.mkdtemp())
    m.PLAN_DIR = t / "plan"; m.PLAN_DIR.mkdir(); m.HISTORY_FILE = t / "history.json"
    plan = {"series": series, "key": key, "episode": 3, "a": "eel", "b": "zebra", "story": {"sentences": [{"text": "One two three."}]}}
    plan.update(plan_extra or {})
    (m.PLAN_DIR / "plan.json").write_text(json.dumps(plan, indent=1))
    if hist: m.HISTORY_FILE.write_text(json.dumps([key]))
    if receipt:
        m.plan_receipt_write(plan)
        r = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text()); r["created_utc"] = iso(NOW - dt.timedelta(hours=age_h))
        (m.PLAN_DIR / "plan_receipt.json").write_text(json.dumps(r, indent=1))
    m._PLAN_CHECKED[0] = False
    return plan
def chk(plan, env=None, now=None): return m.plan_receipt_check(plan, now=now or NOW, env=env if env is not None else {})
def runcheck(plan):
    m._PLAN_CHECKED[0] = False
    try: m.plan_check_or_exit(plan); return None
    except SystemExit as e: return str(e)
def codes(l): return sorted(x.split(":")[0] for x in l)

# T1 successful planning: receipt after plan+history, all consistent
p = setup(); i, f, info = chk(p)
check("T1 fresh complete plan passes (no integrity, no freshness problems)", not i and not f, str(info.get("age_h")))
check("T1 receipt hash equals plan bytes", info["plan_sha256"] == m._plan_sha(m.PLAN_DIR / "plan.json"))
check("T1 runcheck passes", runcheck(p) is None)
src = open(ROOT / "make_short.py").read()
pm = src[src.index("def plan_main():"):src.index("def build_main")] if "def build_main" in src[src.index("def plan_main():"):] else src[src.index("def plan_main():"):]
check("T1 receipt is written after save_history and both plan.json writes",
      pm.rindex("plan_receipt_write(plan)") > max(pm.rindex("save_history"), pm.rindex('write_text(json.dumps(plan')), "(source order)")
check("T1 receipt removed at the start of planning", pm.index("plan_receipt_remove()") < pm.index("load_history()"))
# T2/T3 failed planning leaves older plan
p = setup(age_h=24); i, f, _ = chk(p)
check("T2 24 h old plan refused by F1", not i and codes(f) == ["F1"])
check("T2 runcheck exits with the override id in the message", "NIGHTREEL_ALLOW_OLD_PLAN" in (runcheck(p) or "") and "PLAN CHECK FAILED" in (runcheck(p) or ""))
p = setup(age_h=2); i, f, _ = chk(p)
check("T3 2 h old plan allowed (documented residual)", not i and not f)
# T4 stop between plan write and receipt
p = setup(receipt=False)
check("T4 plan without receipt refused (I1)", codes(chk(p)[0]) == ["I1"])
p = setup(); m.plan_receipt_remove()
check("T4 receipt removed at start of a new attempt -> refused", codes(chk(p)[0]) == ["I1"])
# T5 state matrix
p = setup(hist=False); check("T5 history missing key refused (I5)", "I5" in codes(chk(p)[0]))
p = setup(); m.HISTORY_FILE.write_text(json.dumps(["other"])); check("T5 history with other key refused (I5)", "I5" in codes(chk(p)[0]))
p = setup(); m.HISTORY_FILE.unlink(); check("T5 no history file refused (I5)", "I5" in codes(chk(p)[0]))
p = setup(age_h=30, hist=False); i, f, _ = chk(p); check("T5 old + history missing: both reported", "I5" in codes(i) and codes(f) == ["F1"])
# T6 edits
p = setup(); (m.PLAN_DIR / "plan.json").write_text(json.dumps(dict(p, episode=99), indent=1))
check("T6 edited plan refused (I3)", "I3" in codes(chk(p)[0]))
p = setup(age_h=30); (m.PLAN_DIR / "plan.json").write_text(json.dumps(dict(p, episode=99), indent=1))
pid = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text())["plan_sha256"][:12]
os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = pid; r = runcheck(p)
check("T6 edited plan refused even with the override", r and "I3" in r, "")
os.environ.pop("NIGHTREEL_ALLOW_OLD_PLAN")
p = setup(); rr = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text()); rr["plan_sha256"] = "0" * 64
(m.PLAN_DIR / "plan_receipt.json").write_text(json.dumps(rr)); check("T6 edited receipt refused (I3)", "I3" in codes(chk(p)[0]))
p1 = setup(key="k1"); r1 = (m.PLAN_DIR / "plan_receipt.json").read_text(); p2 = setup(key="k2")
(m.PLAN_DIR / "plan_receipt.json").write_text(r1); m.HISTORY_FILE.write_text(json.dumps(["k1", "k2"]))
check("T6 swapped receipt from another plan refused (I3)", "I3" in codes(chk(p2)[0]))
# T7 legacy
p = setup(receipt=False, age_h=0); os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = "abcdef123456"
check("T7 legacy plan refused; override cannot help", "PLAN CHECK FAILED" in (runcheck(p) or "") and "I1" in (runcheck(p) or "")); os.environ.pop("NIGHTREEL_ALLOW_OLD_PLAN")
# T8 malformed
p = setup()
for name, txt in (("bad json", "{nope"), ("wrong schema", json.dumps({"schema": 2, "plan_sha256": "a", "created_utc": "x", "run_id": "1", "run_attempt": "1"})),
                  ("missing field", json.dumps({"schema": 1, "plan_sha256": "a", "created_utc": iso(NOW), "run_id": "1"})), ("list", "[]")):
    (m.PLAN_DIR / "plan_receipt.json").write_text(txt); check(f"T8 {name} refused (I2)", codes(chk(p)[0]) == ["I2"])
p = setup(); rr = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text()); rr["created_utc"] = iso(NOW + dt.timedelta(hours=3)); (m.PLAN_DIR / "plan_receipt.json").write_text(json.dumps(rr))
check("T8 future date refused (I4)", "I4" in codes(chk(p)[0]))
rr["created_utc"] = "yesterday"; (m.PLAN_DIR / "plan_receipt.json").write_text(json.dumps(rr)); check("T8 bad date refused (I4)", "I4" in codes(chk(p)[0]))
# T9/T10 override
p = setup(age_h=30); pid = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text())["plan_sha256"][:12]
os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = pid; check("T9 old plan + correct 12-hex id passes", runcheck(p) is None)
os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = pid.upper(); check("T9 id is case-insensitive", runcheck(p) is None)
for bad in ("1", "true", "yes", pid[:11], "0" * 12, "x" * 12):
    os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = bad; r = runcheck(p)
    check(f"T10 override {bad!r} refused and message shows the correct id", r and pid in r)
os.environ.pop("NIGHTREEL_ALLOW_OLD_PLAN")
# T11 same run
p = setup(); rr = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text()); rr["run_id"], rr["run_attempt"] = "555", "2"; (m.PLAN_DIR / "plan_receipt.json").write_text(json.dumps(rr))
S = {"NIGHTREEL_REQUIRE_SAME_RUN": "1"}
check("T11 same run id+attempt passes", not chk(p, dict(S, GITHUB_RUN_ID="555", GITHUB_RUN_ATTEMPT="2"))[0])
check("T11 different run id refused (I6)", "I6" in codes(chk(p, dict(S, GITHUB_RUN_ID="556", GITHUB_RUN_ATTEMPT="2"))[0]))
check("T11 different attempt refused (I6)", "I6" in codes(chk(p, dict(S, GITHUB_RUN_ID="555", GITHUB_RUN_ATTEMPT="1"))[0]))
check("T11 missing run id fails closed (I6)", "I6" in codes(chk(p, dict(S))[0]))
check("T11 not required -> no I6", "I6" not in codes(chk(p, {})[0]))
# T12 local / clips push
p = setup(age_h=3); check("T12 3 h old plan (clips push) passes", runcheck(p) is None)
p = setup(age_h=30); check("T12 30 h old plan refused", runcheck(p) is not None)
os.environ["NIGHTREEL_PLAN_MAX_AGE_H"] = "48"; check("T12 max-age variable respected", runcheck(p) is None); os.environ.pop("NIGHTREEL_PLAN_MAX_AGE_H")
# T13 folklore / nature
for s, extra in (("folklore", {"story": {"format": "wildlife", "sentences": []}}), ("folklore", {})):
    p = setup(key="folk:a:b", series=s, age_h=25, plan_extra=extra); check(f"T13 {s} plan covered by freshness", runcheck(p) is not None)
    p = setup(key="folk:a:b", series=s, age_h=1, plan_extra=extra); check(f"T13 {s} fresh passes", runcheck(p) is None)
bm = src[src.index("def build_main"):]
check("T13 pair guard comes after the folklore/nature dispatch (hybrid only)", bm.index("plan_check_or_exit(plan)") < bm.index("pair_allowed"))
# T14 story shortening restamp
p = setup(); before = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text())
pl = json.loads((m.PLAN_DIR / "plan.json").read_text()); pl["story"]["sentences"] = [{"text": "Short."}]; (m.PLAN_DIR / "plan.json").write_text(json.dumps(pl, indent=1))
check("T14 rewrite without restamp is refused (I3)", "I3" in codes(chk(p)[0]))
m.plan_receipt_restamp(); after = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text())
check("T14 restamp makes the rewritten plan valid", not chk(pl)[0] and after["story_fit_rewrites"] == 1)
check("T14 restamp keeps time, run, key", all(after[k] == before[k] for k in ("created_utc", "run_id", "run_attempt", "key")))
code = ("import os,sys,json;os.environ['GEMINI_API_KEY']='x';sys.path.insert(0,%r);import make_short as m,pathlib;m.PLAN_DIR=pathlib.Path(%r);m.HISTORY_FILE=pathlib.Path(%r);"
        "pl=json.loads((m.PLAN_DIR/'plan.json').read_text());m.plan_check_or_exit(pl);print('CHILD OK')") % (str(ROOT), str(m.PLAN_DIR), str(m.HISTORY_FILE))
r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
check("T14 fresh child process (safe-mode retry) accepts the restamped plan", "CHILD OK" in r.stdout, r.stderr[-200:])
m.plan_receipt_restamp(); check("T14 second rewrite restamps again (count 2)", json.loads((m.PLAN_DIR / "plan_receipt.json").read_text())["story_fit_rewrites"] == 2)
# T15 pair guard separate
pp = toon.painted_pairs()
poor = [(a, b) for a in V.ANIMAL for b in V.ANIMAL if a < b and tuple(sorted((a, b))) not in V.APPROVED_FALLBACK_PAIRS and tuple(sorted((a, b))) not in {tuple(sorted(v)) for v in pp.values()}]
check("T15 unapproved pair refused by pair_allowed", not V.pair_allowed(*poor[0], pp))
check("T15 approved pair allowed", all(V.pair_allowed(a, b, pp) for a, b in list(V.APPROVED_FALLBACK_PAIRS)[:5]))
check("T15 painted pair allowed", all(V.pair_allowed(a, b, pp) for a, b in list(pp.values())[:5]))
check("T15 fresh plan + unapproved pair: freshness passes but pair guard refuses", runcheck(setup()) is None and not V.pair_allowed(*poor[0], pp))
check("T15 stale plan + allowed pair: freshness refuses", runcheck(setup(age_h=30)) is not None and V.pair_allowed(*list(V.APPROVED_FALLBACK_PAIRS)[0], pp))
os.environ["NIGHTREEL_HYB_BOUNDARY"] = "0"; check("T15 pair guard off with NIGHTREEL_HYB_BOUNDARY=0", V.pair_allowed(*poor[0], pp)); os.environ.pop("NIGHTREEL_HYB_BOUNDARY")
os.environ["NIGHTREEL_HYB_BOUNDARY"] = "0"; check("T15 boundary off does NOT disable freshness", runcheck(setup(age_h=30)) is not None); os.environ.pop("NIGHTREEL_HYB_BOUNDARY")
os.environ["NIGHTREEL_PLAN_FRESHNESS"] = "0"; check("T15 freshness off does NOT disable the pair guard", not V.pair_allowed(*poor[0], pp)); os.environ.pop("NIGHTREEL_PLAN_FRESHNESS")
# T16 switches
check("T16 default ON", m.plan_freshness_on() and V.hyb_boundary_on())
os.environ["NIGHTREEL_PLAN_FRESHNESS"] = "0"; check("T16 off: reader sees it mid-process", not m.plan_freshness_on())
p = setup(age_h=99, receipt=False); check("T16 off: nothing is checked (legacy/old plan builds)", runcheck(p) is None)
before = set(os.listdir(m.PLAN_DIR)); m.PLAN_DIR.joinpath("plan_receipt.json").exists()
m.plan_receipt_restamp(); check("T16 off: restamp writes nothing", set(os.listdir(m.PLAN_DIR)) == before)
check("T16 off: plan_main writes no receipt (source gate)", "if plan_freshness_on():\n        plan_receipt_write(plan)" in pm)
os.environ.pop("NIGHTREEL_PLAN_FRESHNESS"); check("T16 back on mid-process", m.plan_freshness_on())
check("T16 single reader each (one os.environ read of each switch)", src.count('"NIGHTREEL_PLAN_FRESHNESS"') == 1 and open(ROOT / "variety.py").read().count('"NIGHTREEL_HYB_BOUNDARY"') == 1)
print("\n%d failed" % len(fails)); sys.exit(1 if fails else 0)
