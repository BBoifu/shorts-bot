"""Long folklore/modern shots are split with a new camera; reveal scenes are not."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import make_short as m
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n)
    ok = ok and bool(c)
sh = m.plan_shots(["stalk", "door", "stalk"], [3, 14, 3], "legend", None, texts=["a", "b", "c"])
d = [x for x in sh if x["beat"] == "door"]
check("14 s door shot becomes two shots, same total", len(d) == 2 and abs(sum(x["dur"] for x in d) - 14) < 1e-6)
check("second half uses a new camera", d[1]["repeat"])
sh = m.plan_shots(["stalk", "mirror", "stalk"], [3, 14, 3], "legend", None, texts=["a", "b", "c"])
check("reveal scene is not restarted", len([x for x in sh if x["beat"] == "mirror"]) == 1)
print("ALL LONGSHOT CHECKS PASSED" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
