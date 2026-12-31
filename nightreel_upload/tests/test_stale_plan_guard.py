"""Stage 3 D3 step A: publishing tests. Runs the REAL save-step script from .github/workflows/daily.yml in scratch git repos with a local bare remote."""
import os, sys, json, pathlib, tempfile, subprocess, shutil, stat, yaml, datetime as dt
ROOT = pathlib.Path(__file__).resolve().parents[1]
os.environ["GEMINI_API_KEY"] = "x"; sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
for k in ("NIGHTREEL_PLAN_FRESHNESS", "NIGHTREEL_REQUIRE_SAME_RUN", "NIGHTREEL_ALLOW_OLD_PLAN", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"): os.environ.pop(k, None)
import make_short as m
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + extra if extra else ""))
    if not ok: fails.append(name)
wf = yaml.safe_load(open(ROOT / ".github/workflows/daily.yml")); steps = wf["jobs"][list(wf["jobs"])[0]]["steps"]
names = [s.get("name") for s in steps]; si = names.index("Save the plan and story history"); bi = names.index("Build the Short")
SAVE = steps[si]["run"]
TMP = pathlib.Path(tempfile.mkdtemp()); BIN = TMP / "bin"; BIN.mkdir(); (BIN / "sleep").write_text("#!/bin/sh\nexit 0\n"); (BIN / "sleep").chmod(0o755)
def sh(cmd, cwd, env=None, check_=True):
    e = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_TERMINAL_PROMPT="0", **(env or {}))
    return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, env=e)
def mk(tag):
    base = TMP / tag; base.mkdir(); bare = base / "remote.git"; sh(f"git init -q --bare -b main {bare}", base)
    seed = base / "seed"; seed.mkdir(); sh(f"git init -q -b main && git config user.email a@b && git config user.name a && git remote add origin {bare}", seed)
    (seed / "history.json").write_text("[]"); (seed / "plan").mkdir(); (seed / "plan/plan.json").write_text('{"old": true}'); (seed / "plan/plan_receipt.json").write_text('{"old": true}')
    sh("git add -A && git commit -qm init && git push -q origin main", seed)
    run = base / "run"; sh(f"git clone -q {bare} run", base)
    return base, bare, run
def new_plan(run, key, age_h=0.0):
    m.PLAN_DIR = run / "plan"; m.HISTORY_FILE = run / "history.json"
    plan = {"series": "hybrid", "key": key, "episode": 2, "a": "eel", "b": "zebra", "story": {"sentences": [{"text": "x."}]}}
    (m.PLAN_DIR / "plan.json").write_text(json.dumps(plan, indent=1)); h = json.loads(m.HISTORY_FILE.read_text()); h.append(key); m.HISTORY_FILE.write_text(json.dumps(h))
    m.plan_receipt_write(plan)
    if age_h:
        r = json.loads((m.PLAN_DIR / "plan_receipt.json").read_text()); r["created_utc"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=age_h)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (m.PLAN_DIR / "plan_receipt.json").write_text(json.dumps(r))
    return plan
def save(run):
    return sh(SAVE, run, env={"PATH": f"{BIN}:{os.environ['PATH']}"})
def remote_files(bare, tag):
    d = TMP / tag / "check"; shutil.rmtree(d, ignore_errors=True); sh(f"git clone -q {bare} {d}", TMP)
    return d
def hook(bare, body):
    h = bare / "hooks" / "pre-receive"; h.write_text("#!/bin/sh\n" + body); h.chmod(0o755)

# T25
base, bare, run = mk("t25"); new_plan(run, "k25"); r = save(run); d = remote_files(bare, "t25c")
check("T25 first-attempt push succeeds (exit 0)", r.returncode == 0, r.stderr[-200:])
check("T25 remote has plan, receipt and history", all((d / f).exists() for f in ("plan/plan.json", "plan/plan_receipt.json", "history.json")))
rec = json.loads((d / "plan/plan_receipt.json").read_text())
check("T25 remote receipt hash equals remote plan bytes", rec["plan_sha256"] == m._plan_sha(d / "plan/plan.json"))
check("T25 remote history contains the plan's key", "k25" in json.loads((d / "history.json").read_text()))
n = sh("git log --format=%s main", d).stdout.split(); check("T25 one 'New plan' commit with all three files", sh("git show --stat --format= HEAD", d).stdout.count("|") == 3)
# T26 first push rejected, retry succeeds
base, bare, run = mk("t26"); new_plan(run, "k26"); cnt = base / "cnt"
hook(bare, f'n=$(cat {cnt} 2>/dev/null || echo 0); n=$((n+1)); echo $n > {cnt}; [ $n -ge 2 ] && exit 0; echo rejected >&2; exit 1\n')
r = save(run); d = remote_files(bare, "t26c")
check("T26 first push rejected then retry succeeds (exit 0)", r.returncode == 0 and int(cnt.read_text()) == 2, r.stderr[-200:])
check("T26 remote consistent after retry", json.loads((d / "plan/plan_receipt.json").read_text())["plan_sha256"] == m._plan_sha(d / "plan/plan.json"))
# T27 rejected all three
base, bare, run = mk("t27"); new_plan(run, "k27"); cnt = base / "cnt"; head_before = sh("git rev-parse main", bare).stdout
hook(bare, f'n=$(cat {cnt} 2>/dev/null || echo 0); echo $((n+1)) > {cnt}; echo rejected >&2; exit 1\n')
r = save(run)
check("T27 all pushes rejected -> non-zero exit", r.returncode != 0)
check("T27 exactly three attempts", int(cnt.read_text()) == 3)
check("T27 error annotation printed", "::error::The plan could not be saved" in r.stdout)
check("T27 remote unchanged", sh("git rev-parse main", bare).stdout == head_before)
check("T27 repo not left mid-rebase", not (run / ".git/rebase-merge").exists() and not (run / ".git/rebase-apply").exists())
# T28 genuine conflict
base, bare, run = mk("t28"); other = base / "other"; sh(f"git clone -q {bare} other", base); sh("git config user.email o@o && git config user.name o", other)
(other / "plan/plan.json").write_text('{"someone": "else"}'); assert sh("git commit -qam theirs && git push -q origin main", other).returncode == 0
theirs = sh("git rev-parse main", bare).stdout; new_plan(run, "k28"); r = save(run)
check("T28 genuine conflict on plan.json -> non-zero exit", r.returncode != 0)
check("T28 rebase aborted, not mid-rebase", not (run / ".git/rebase-merge").exists() and not (run / ".git/rebase-apply").exists())
check("T28 remote still holds only the other person's commit (no mixed plan)", sh("git rev-parse main", bare).stdout == theirs)
# T29 nothing staged
base, bare, run = mk("t29"); m.PLAN_DIR = run / "plan"; m.HISTORY_FILE = run / "history.json"; r = save(run)
check("T29 nothing to commit -> passes", r.returncode == 0, r.stderr[-200:])
# T30 after T27 the remote has only the old plan; build-side check on a fresh checkout
base, bare, run = mk("t30"); d = remote_files(bare, "t30c"); m.PLAN_DIR = d / "plan"; m.HISTORY_FILE = d / "history.json"
check("T30 remote's old plan (no valid receipt) is refused by the build check", "I" in "".join(x[:1] for x in m.plan_receipt_check({"key": "x"}, env={})[0]))
base, bare, run = mk("t30b"); new_plan(run, "k30", age_h=25); save(run); d = remote_files(bare, "t30bc"); m.PLAN_DIR = d / "plan"; m.HISTORY_FILE = d / "history.json"
i, f, _ = m.plan_receipt_check(json.loads((d / "plan/plan.json").read_text()), env={})
check("T30 published but 25 h old plan -> refused by F1 only", not i and len(f) == 1 and f[0].startswith("F1"))
# T31 invariant
for tag, hk in (("t31a", None), ("t31b", "exit 1\n")):
    base, bare, run = mk(tag); new_plan(run, "k" + tag)
    if hk: hook(bare, hk)
    r = save(run); d = remote_files(bare, tag + "c")
    try: same = json.loads((d / "plan/plan_receipt.json").read_text())["plan_sha256"] == m._plan_sha(run / "plan/plan.json")
    except Exception: same = False
    check(f"T31 {tag}: exit 0 <=> remote receipt hash equals local plan", (r.returncode == 0) == same, f"(exit {r.returncode}, remote==local {same})")
# T32 workflow structure
check("T32 save step precedes build step", si < bi)
check("T32 build step has no 'if' (default success(): skipped when save fails)", "if" not in steps[bi])
check("T32 save step has no continue-on-error and no '|| echo'", "continue-on-error" not in steps[si] and "|| echo" not in SAVE)
check("T32 'set -e'-free script ends with explicit exit 1 on failure", "exit 1" in SAVE and "ok=0" in SAVE)
check("T32 build step sets NIGHTREEL_REQUIRE_SAME_RUN=1", str(steps[bi]["env"].get("NIGHTREEL_REQUIRE_SAME_RUN")) == "1")
check("T32 job has no continue-on-error", "continue-on-error" not in wf["jobs"][list(wf["jobs"])[0]])
art = [s for s in steps if "Keep the video" in (s.get("name") or "")][0]; check("T32 artifact step unchanged (if: always-style, uploads output)", art.get("if") is not None and art["uses"].startswith("actions/upload-artifact"))
bw = yaml.safe_load(open(ROOT / ".github/workflows/build.yml")); on = bw.get("on", bw.get(True))
check("T32 build.yml has allow_old_plan input, default empty", on["workflow_dispatch"]["inputs"]["allow_old_plan"]["default"] == "")
check("T32 build.yml does NOT set NIGHTREEL_REQUIRE_SAME_RUN", "REQUIRE_SAME_RUN" not in open(ROOT / ".github/workflows/build.yml").read())
_py = lambda p: [{k: v for k, v in x.items() if k != "id"} for x in yaml.safe_load(open(p))["jobs"]["plan"]["steps"] if x.get("id") != "tombstone"]
check("T32 plan.yml: every step of the before-Step-A version unchanged (Step B only adds ids and the tombstone step)", _py(ROOT / ".github/workflows/plan.yml") == _py(ROOT / "tests/stage3_fixtures/plan.yml"))
# T33 re-run after failed save
base, bare, run = mk("t33"); new_plan(run, "k33")
os.environ.update(GITHUB_RUN_ID="900", GITHUB_RUN_ATTEMPT="1"); new_plan(run, "k33b"); (run / "history.json").write_text(json.dumps(["k33b"]))
hook(bare, "exit 1\n"); r1 = save(run); check("T33 attempt 1: save fails", r1.returncode != 0)
shutil.rmtree(run); sh(f"git clone -q {bare} run", base); hook(bare, "exit 0\n")
os.environ["GITHUB_RUN_ATTEMPT"] = "2"; new_plan(run, "k33c"); r2 = save(run)
rec = json.loads((run / "plan/plan_receipt.json").read_text())
check("T33 attempt 2: new plan, receipt run 900/2, saved", r2.returncode == 0 and rec["run_attempt"] == "2" and rec["run_id"] == "900")
p = json.loads((run / "plan/plan.json").read_text())
check("T33 I6 passes in the re-run", not m.plan_receipt_check(p, env={"NIGHTREEL_REQUIRE_SAME_RUN": "1", "GITHUB_RUN_ID": "900", "GITHUB_RUN_ATTEMPT": "2"})[0])
check("T33 I6 would refuse the receipt of a different attempt", m.plan_receipt_check(p, env={"NIGHTREEL_REQUIRE_SAME_RUN": "1", "GITHUB_RUN_ID": "900", "GITHUB_RUN_ATTEMPT": "1"})[0] != [])
print("\n%d failed" % len(fails)); shutil.rmtree(TMP, ignore_errors=True); sys.exit(1 if fails else 0)
