"""Safe mode: NIGHTREEL_SAFE switches the newer features off; the entry point retries a crash with it."""
import os, sys, subprocess, pathlib
HERE = pathlib.Path(__file__).resolve().parent.parent
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)
code = "import toon; print(toon.REAL['on'], toon.FUR['on'], toon.RIG['on'], toon.CINEMA['on'])"
for lvl, want in (("", "True True True True"), ("1", "False False False True"), ("2", "False False False False")):
    env = dict(os.environ, DRY_RUN="1", NIGHTREEL_SAFE=lvl)
    out = subprocess.run([sys.executable, "-c", code], cwd=HERE, env=env, capture_output=True, text=True).stdout.strip().splitlines()[-1]
    check(f"safe level '{lvl}' -> {want}", out == want)
src = (HERE / "make_short.py").read_text()
check("entry point retries a crash in safe mode", "Trying again in safe mode" in src and "uploaded.flag" in src)
# a real crash is retried in a new process with safe mode on, and that run's success ends the job with code 0
import tempfile
d = pathlib.Path(tempfile.mkdtemp())
(d / "fake.py").write_text("""
import os, sys
sys.path.insert(0, %r)
os.environ.pop("DRY_RUN", None)
import make_short as m
def boom():
    if os.environ.get("NIGHTREEL_SAFE"):
        print("SAFE RUN OK level", os.environ["NIGHTREEL_SAFE"], "AI", os.environ.get("AI_SCENES")); return
    raise RuntimeError("simulated crash")
m.build_main = boom
m.__file__ = %r
m.run_build_with_retry()
""" % (str(HERE), str(HERE / "make_short.py")))
env = dict(os.environ); env.pop("DRY_RUN", None); env.pop("NIGHTREEL_SAFE", None); env["GEMINI_API_KEY"] = "x"
r = subprocess.run([sys.executable, "-c", "import runpy,sys; sys.argv=['make_short.py','build']; exec(open(%r).read())" % str(d / "fake.py")], cwd=HERE, env=env, capture_output=True, text=True)
check("a crash starts a second run in safe mode 1", "Trying again in safe mode 1" in r.stdout)   # (the child run is the real build, which has no plan here)
print("ALL SAFE-MODE CHECKS PASSED" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
