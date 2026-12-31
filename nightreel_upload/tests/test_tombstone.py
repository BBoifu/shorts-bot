"""Stage 3 D3 step B: tombstone (plan/plan_failed.json). Runs the REAL failure step text from daily.yml and plan.yml in scratch git repos with a bare remote."""
import os, sys, json, pathlib, tempfile, subprocess, shutil, yaml, datetime as dt, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
os.environ["GEMINI_API_KEY"] = "x"; sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
for k in ("NIGHTREEL_PLAN_FRESHNESS", "NIGHTREEL_HYB_BOUNDARY", "NIGHTREEL_REQUIRE_SAME_RUN", "NIGHTREEL_ALLOW_OLD_PLAN", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"): os.environ.pop(k, None)
import make_short as m, variety as V
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + extra if extra else ""))
    if not ok: fails.append(name)
def load(w):
    d = yaml.safe_load(open(ROOT / f".github/workflows/{w}.yml")); return d, d["jobs"][list(d["jobs"])[0]]["steps"]
WF = {w: load(w) for w in ("daily", "plan")}
def tstep(w): return [s for s in WF[w][1] if s.get("id") == "tombstone"][0]
TMP = pathlib.Path(tempfile.mkdtemp()); BIN = TMP / "bin"; BIN.mkdir(); (BIN / "sleep").write_text("#!/bin/sh\nexit 0\n"); (BIN / "sleep").chmod(0o755)
UTC = dt.timezone.utc; NOW = dt.datetime.now(UTC)
def iso(t): return t.strftime("%Y-%m-%dT%H:%M:%SZ")
def sh(cmd, cwd, env=None):
    e = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_TERMINAL_PROMPT="0", **(env or {}))
    return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, env=e)
def mk(tag, age_h=1.0, key="kOLD"):
    base = TMP / tag; base.mkdir(); bare = base / "remote.git"; sh(f"git init -q --bare -b main {bare}", base)
    seed = base / "seed"; seed.mkdir(); sh(f"git init -q -b main && git config user.email a@b && git config user.name a && git remote add origin {bare}", seed)
    (seed / "plan").mkdir(); (seed / "history.json").write_text(json.dumps([key]))
    plan = {"series": "hybrid", "key": key, "episode": 1, "a": "eel", "b": "zebra", "story": {"sentences": [{"text": "x."}]}}
    (seed / "plan/plan.json").write_text(json.dumps(plan, indent=1))
    m.PLAN_DIR = seed / "plan"; m.HISTORY_FILE = seed / "history.json"; m.plan_receipt_write(plan)
    r = json.loads((seed / "plan/plan_receipt.json").read_text()); r["created_utc"] = iso(NOW - dt.timedelta(hours=age_h)); (seed / "plan/plan_receipt.json").write_text(json.dumps(r, indent=1))
    sh("git add -A && git commit -qm init && git push -q origin main", seed)
    sh(f"git clone -q {bare} run", base); run = base / "run"; return base, bare, run
def runstep(w, run, failed="plan", extra=None):
    env = {"PATH": f"{BIN}:{os.environ['PATH']}", "GITHUB_REF_NAME": "main", "GITHUB_RUN_ID": "777", "FAILED_STEP": failed}; env.update(extra or {})
    open(run.parent / "step.sh", "w").write(tstep(w)["run"])
    return sh(f"bash -e {run.parent / 'step.sh'}", run, env)
def clone(bare, tag):
    d = TMP / tag; shutil.rmtree(d, ignore_errors=True); sh(f"git clone -q {bare} {d}", TMP); return d
def sha(p): return m._plan_sha(p)
def hook(bare, body):
    h = bare / "hooks" / "pre-receive"; h.write_text("#!/bin/sh\n" + body); h.chmod(0o755)

for w in ("daily", "plan"):
    # T18 planning failure -> tombstone for the REMOTE plan; dirty working tree (a freshly written, unpublished new plan) is discarded
    base, bare, run = mk(f"t18{w}"); remote_hash = sha(run / "plan/plan.json")
    (run / "plan/plan.json").write_text('{"half": "written new plan"}'); (run / "plan/junk.txt").write_text("x")
    r = runstep(w, run, "plan"); d = clone(bare, f"t18c{w}")
    check(f"T18[{w}] step exits 0", r.returncode == 0, r.stderr[-200:])
    tb = json.loads((d / "plan/plan_failed.json").read_text())
    check(f"T18[{w}] tombstone names the remote plan's hash", tb["invalidates_plan_sha256"] == remote_hash and tb["schema"] == 1 and tb["run_id"] == "777" and tb["failed_step"] == "plan" and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", tb["failed_utc"]))
    files = sh("git show --name-only --format=%s HEAD", d).stdout.split("\n"); check(f"T18[{w}] the tombstone commit contains only plan/plan_failed.json", [x for x in files[1:] if x] == ["plan/plan_failed.json"], str(files))
    check(f"T18[{w}] remote plan.json/receipt/history unchanged", sha(d / "plan/plan.json") == remote_hash and not (d / "plan/junk.txt").exists())
    # T19 partly staged + local commit whose push failed
    base, bare, run = mk(f"t19{w}"); remote_head = sh("git rev-parse main", bare).stdout.strip(); remote_hash = sha(run / "plan/plan.json")
    sh("git config user.email l@l && git config user.name l", run)
    (run / "plan/plan.json").write_text('{"local": "committed but never pushed"}'); sh("git add plan && git commit -qm 'New plan'", run)
    (run / "history.json").write_text('["kOLD","kPARTIAL"]'); sh("git add history.json", run)       # partly staged on top
    (run / "plan/plan_receipt.json").write_text('{"partial": true}'); sh("git add plan/plan_receipt.json", run)
    r = runstep(w, run, "save"); d = clone(bare, f"t19c{w}")
    check(f"T19[{w}] exit 0", r.returncode == 0)
    check(f"T19[{w}] remote has the tombstone for the OLD plan only", json.loads((d / "plan/plan_failed.json").read_text())["invalidates_plan_sha256"] == remote_hash and json.loads((d / "plan/plan_failed.json").read_text())["failed_step"] == "save")
    check(f"T19[{w}] partial plan, partial history and partial receipt were not published", sha(d / "plan/plan.json") == remote_hash and "kPARTIAL" not in (d / "history.json").read_text() and "partial" not in (d / "plan/plan_receipt.json").read_text())
    check(f"T19[{w}] remote history is exactly tombstone commit on top of the old head", sh("git rev-parse HEAD~1", d).stdout.strip() == remote_head)
    check(f"T19[{w}] local copy reset to remote state (no leftover local commit)", sh("git status --porcelain", run).stdout.strip() == "" and sha(run / "plan/plan.json") == remote_hash)
    # T20 tombstone push fails
    base, bare, run = mk(f"t20{w}", age_h=25); head = sh("git rev-parse main", bare).stdout; cnt = base / "cnt"
    hook(bare, f'n=$(cat {cnt} 2>/dev/null || echo 0); echo $((n+1)) > {cnt}; exit 1\n'); r = runstep(w, run, "plan")
    check(f"T20[{w}] push failure: step still exits 0 (original workflow result is not changed by this step)", r.returncode == 0)
    check(f"T20[{w}] warning says the 20 hour limit remains", "20 hour freshness limit still" in r.stdout and "::warning::" in r.stdout)
    check(f"T20[{w}] three push attempts, remote unchanged", int(cnt.read_text()) == 3 and sh("git rev-parse main", bare).stdout == head)
    d = clone(bare, f"t20c{w}"); m.PLAN_DIR = d / "plan"; m.HISTORY_FILE = d / "history.json"; pl = json.loads((d / "plan/plan.json").read_text())
    i, f, _ = m.plan_receipt_check(pl, now=NOW, env={}); check(f"T20[{w}] age limit still refuses the 25 h old plan (F1 only, no F2)", not i and [x[:2] for x in f] == ["F1"])
    base, bare, run = mk(f"t20b{w}", age_h=2); d = clone(bare, f"t20bc{w}"); m.PLAN_DIR = d / "plan"; m.HISTORY_FILE = d / "history.json"
    check(f"T20[{w}] documented residual: 2 h old plan, no tombstone published -> allowed", m.plan_receipt_check(json.loads((d / "plan/plan.json").read_text()), now=NOW, env={})[1] == [])
    # extras: remote moved on meanwhile; fetch impossible; no remote plan
    base, bare, run = mk(f"t18x{w}"); other = base / "other"; sh(f"git clone -q {bare} other", base); sh("git config user.email o@o && git config user.name o", other)
    (other / "README.md").write_text("x"); sh("git add -A && git commit -qm other && git push -q origin main", other); r = runstep(w, run, "plan"); d = clone(bare, f"t18xc{w}")
    check(f"T18x[{w}] remote moved on meanwhile: tombstone still published (rebased)", r.returncode == 0 and (d / "plan/plan_failed.json").exists() and (d / "README.md").exists())
    base, bare, run = mk(f"t18y{w}"); shutil.rmtree(bare); r = runstep(w, run, "plan")
    check(f"T18y[{w}] remote unreachable: exit 0 with the 20 h warning", r.returncode == 0 and "20 hour freshness limit still" in r.stdout)
    base, bare, run = mk(f"t18z{w}"); sh("git rm -q plan/plan.json plan/plan_receipt.json && git -c user.email=a@b -c user.name=a commit -qm rm && git push -q origin main", run); r = runstep(w, run, "plan"); d = clone(bare, f"t18zc{w}")
    check(f"T18z[{w}] no published plan: nothing to invalidate, exit 0, no tombstone", r.returncode == 0 and not (d / "plan/plan_failed.json").exists())

# T21 later successful plan with a different hash is not blocked by the old tombstone; T23 matching tombstone blocks; override
_N = [0]
def build_state(age_h=1.0):
    _N[0] += 1; base, bare, run = mk(f"bs{_N[0]}", age_h=age_h); runstep("daily", run, "plan"); d = clone(bare, f"bsc{_N[0]}"); m.PLAN_DIR = d / "plan"; m.HISTORY_FILE = d / "history.json"; return d
def runcheck(plan):
    m._PLAN_CHECKED[0] = False
    try: m.plan_check_or_exit(plan); return None
    except SystemExit as e: return str(e)
d = build_state(); old = json.loads((d / "plan/plan.json").read_text()); oldhash = sha(d / "plan/plan.json")
r = runcheck(old); check("T23 matching tombstone blocks the build (F2 message, id shown)", r and "F2" in r and oldhash[:12] in r)
check("T23 integrity part is clean, only freshness part reports F2", m.plan_receipt_check(old, now=NOW, env={})[0] == [] and [x[:2] for x in m.plan_receipt_check(old, now=NOW, env={})[1]] == ["F2"])
os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = oldhash[:12]; check("T23 correct plan-specific override permits it (logged)", runcheck(old) is None); 
for bad in ("1", "true", "0" * 12, oldhash[:11]):
    os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = bad; check(f"T23 wrong override {bad!r} still blocked", runcheck(old) is not None)
os.environ.pop("NIGHTREEL_ALLOW_OLD_PLAN")
# new successful plan, different hash, tombstone file still present
new = dict(old, key="kNEW", episode=2); (d / "plan/plan.json").write_text(json.dumps(new, indent=1)); (d / "history.json").write_text(json.dumps(["kOLD", "kNEW"])); m.plan_receipt_write(new)
check("T21 later successful plan (different hash) is not blocked by the old tombstone", (d / "plan/plan_failed.json").exists() and runcheck(new) is None)
check("T21 tombstone matches exactly one hash", sha(d / "plan/plan.json") != oldhash)
# overrides cannot bypass integrity, even with a matching tombstone
d = build_state(); old = json.loads((d / "plan/plan.json").read_text()); oldhash = sha(d / "plan/plan.json"); os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = oldhash[:12]
(d / "plan/plan.json").write_text(json.dumps(dict(old, episode=99), indent=1)); r = runcheck(old); check("T23 override cannot bypass I3 (edited plan)", r and "I3" in r)
d = build_state(); old = json.loads((d / "plan/plan.json").read_text()); os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = oldhash[:12]
(d / "plan/plan_receipt.json").unlink(); r = runcheck(old); check("T23 override cannot bypass I1 (no receipt)", r and "I1" in r)
d = build_state(); old = json.loads((d / "plan/plan.json").read_text()); os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = oldhash[:12]; (d / "history.json").write_text("[]"); r = runcheck(old); check("T23 override cannot bypass I5 (key not in history)", r and "I5" in r)
d = build_state(); old = json.loads((d / "plan/plan.json").read_text()); os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = oldhash[:12]
r = m.plan_receipt_check(old, now=NOW, env={"NIGHTREEL_REQUIRE_SAME_RUN": "1", "GITHUB_RUN_ID": "1", "GITHUB_RUN_ATTEMPT": "1"}); check("T23 I6 (other run) is an integrity problem regardless of override", any(x.startswith("I6") for x in r[0]))
os.environ.pop("NIGHTREEL_ALLOW_OLD_PLAN")
# damaged tombstones are ignored; F1 stays
d = build_state(age_h=25); old = json.loads((d / "plan/plan.json").read_text())
for name, txt in (("bad json", "{x"), ("wrong schema", json.dumps({"schema": 2, "invalidates_plan_sha256": oldhash})), ("no hash", json.dumps({"schema": 1})), ("list", "[]")):
    (d / "plan/plan_failed.json").write_text(txt); i, f, info = m.plan_receipt_check(old, now=NOW, env={})
    check(f"T23x damaged tombstone ({name}) ignored; 25 h plan still refused by F1 only", not i and [x[:2] for x in f] == ["F1"])
d = build_state(); old = json.loads((d / "plan/plan.json").read_text()); (d / "plan/plan_failed.json").write_text("{x")
check("T23x damaged tombstone on a fresh plan does not block it", runcheck(old) is None)
d = build_state(age_h=25); old = json.loads((d / "plan/plan.json").read_text()); i, f, _ = m.plan_receipt_check(old, now=NOW, env={})
check("T23x old plan with matching tombstone: both F1 and F2 reported", not i and sorted(x[:2] for x in f) == ["F1", "F2"])
oh = sha(d / "plan/plan.json"); os.environ["NIGHTREEL_ALLOW_OLD_PLAN"] = oh[:12]; check("T23x one override covers both F1 and F2 for that exact plan", runcheck(old) is None); os.environ.pop("NIGHTREEL_ALLOW_OLD_PLAN")
# switches independent
d = build_state(); old = json.loads((d / "plan/plan.json").read_text())
os.environ["NIGHTREEL_HYB_BOUNDARY"] = "0"; check("SW boundary off does not disable the tombstone check", runcheck(old) is not None); os.environ.pop("NIGHTREEL_HYB_BOUNDARY")
os.environ["NIGHTREEL_PLAN_FRESHNESS"] = "0"; check("SW freshness off: tombstone not checked (whole receipt system off)", runcheck(old) is None); os.environ.pop("NIGHTREEL_PLAN_FRESHNESS")
check("SW freshness back on: blocked again", runcheck(old) is not None)

# T22 build-only failure -> no tombstone
def expr(step):
    e = step["if"].strip()
    assert e.startswith("${{") and e.endswith("}}"); return e[3:-2].strip()
def evaluate(e, outcomes, any_failed):
    py = e.replace("&&", " and ").replace("||", " or ").replace("failure()", str(any_failed)); py = re.sub(r"steps\.(\w+)\.outcome", lambda mm: repr(outcomes.get(mm.group(1), "skipped")), py)
    return bool(eval(py.replace("'failure'", "'failure'")))
for w in ("daily", "plan"):
    e = expr(tstep(w))
    for name, oc, anyf, want in (("everything ok", {"plan": "success", "save": "success"}, False, False),
                                 ("only the build failed", {"plan": "success", "save": "success", "build": "failure"}, True, False),
                                 ("plan failed", {"plan": "failure", "save": "skipped"}, True, True), ("save failed", {"plan": "success", "save": "failure"}, True, True),
                                 ("install step failed (before planning)", {"plan": "skipped", "save": "skipped"}, True, False)):
        check(f"T22[{w}] condition for '{name}' -> {want}", evaluate(e, oc, anyf) == want)
    check(f"T22[{w}] the condition never mentions the build step", "build" not in e.lower())
base, bare, run = mk("t22"); head = sh("git rev-parse main", bare).stdout
check("T22 build failure alone: step not run -> remote has no tombstone", not evaluate(expr(tstep("daily")), {"plan": "success", "save": "success"}, True) and "plan_failed.json" not in sh("git ls-tree -r --name-only main", bare).stdout and sh("git rev-parse main", bare).stdout == head)
_src = open(ROOT / "make_short.py").read(); _a, _b = _src.index("def plan_receipt_check"), _src.index("def plan_check_or_exit")
check("T22 make_short.py only READS the tombstone (single mention, inside plan_receipt_check, no write)", _src.count('"plan_failed.json"') == 1 and _a < _src.index('"plan_failed.json"') < _b and "plan_failed.json\").write" not in _src and "tf.write" not in _src)

# T24 workflows
bsnap = ROOT / "tests/stage3_fixtures"
for w in ("daily", "plan"):
    d, steps = WF[w]; names = [s.get("name") for s in steps]; ids = [s.get("id") for s in steps if s.get("id")]
    check(f"T24[{w}] YAML parses, ids unique {ids}", len(ids) == len(set(ids)) and {"plan", "save", "tombstone"} <= set(ids))
    ti = [s.get("id") for s in steps].index("tombstone"); pi = [s.get("id") for s in steps].index("plan"); si = [s.get("id") for s in steps].index("save")
    check(f"T24[{w}] order plan < save < tombstone", pi < si < ti)
    t = steps[ti]; check(f"T24[{w}] continue-on-error true, condition uses failure() and the two outcomes", t.get("continue-on-error") is True and "failure()" in t["if"] and "steps.plan.outcome == 'failure'" in t["if"] and "steps.save.outcome == 'failure'" in t["if"])
    check(f"T24[{w}] FAILED_STEP expression", t["env"]["FAILED_STEP"] == "${{ steps.plan.outcome == 'failure' && 'plan' || 'save' }}")
    run_ = t["run"]
    check(f"T24[{w}] script: fetch, reset to remote, hash from remote plan, stage ONLY the tombstone, never the plan dir", "git fetch origin" in run_ and "git reset -q --hard \"origin/$branch\"" in run_ and "sha256sum plan/plan.json" in run_ and "git add plan/plan_failed.json" in run_ and not re.search(r"git add (-A|\.|plan( |$)|--all)", run_.replace("git add plan/plan_failed.json", "")))
    check(f"T24[{w}] script always ends exit 0 and prints the 20 h fallback warning", run_.rstrip().endswith("exit 0") and "20 hour freshness limit still" in run_)
    check(f"T24[{w}] no use of secrets/tokens in the step", "secrets." not in run_)
    check(f"T24[{w}] permissions contents: write present", d["permissions"]["contents"] == "write")
    # Step A protections still there / unchanged steps
    old = yaml.safe_load(open(bsnap / f"{w}.yml")); osteps = old["jobs"][list(old["jobs"])[0]]["steps"]
    def strip(s): return {k: v for k, v in s.items() if k != "id"}
    check(f"T24[{w}] every pre-existing step is unchanged (apart from the added id)", [strip(s) for s in steps if s.get("id") != "tombstone"] == [strip(s) for s in osteps])
check("T24 daily: save step still has the Step A retry and 'exit 1'; build still REQUIRE_SAME_RUN; artifact step unchanged", "for i in 1 2 3" in [s for s in WF["daily"][1] if s.get("id") == "save"][0]["run"] and "exit 1" in [s for s in WF["daily"][1] if s.get("id") == "save"][0]["run"] and str([s for s in WF["daily"][1] if s.get("name") == "Build the Short"][0]["env"]["NIGHTREEL_REQUIRE_SAME_RUN"]) == "1")
check("T24 build.yml untouched by step B", open(ROOT / ".github/workflows/build.yml").read() == open(bsnap / "build.yml").read())
check("T24 the Build step has no 'if' (default success(): skipped after a failed save)", "if" not in [s for s in WF["daily"][1] if s.get("name") == "Build the Short"][0])
check("T24 max age still 20 h", m.plan_max_age_h() == 20.0)
print("\n%d failed" % len(fails)); shutil.rmtree(TMP, ignore_errors=True); sys.exit(1 if fails else 0)
