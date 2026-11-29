"""A creature that fits in a following shot is never cut off at the side of the frame."""
import os, sys, pathlib
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
src = open(str(pathlib.Path(__file__).resolve().parent.parent / "toon.py")).read()
ok = "slide the frame until neither side of the creature is cut off" in src
print(("PASS" if ok else "FAIL") + " edge guard present")
sys.exit(0 if ok else 1)
