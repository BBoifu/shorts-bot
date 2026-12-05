import os, sys, re, tempfile, pathlib
os.environ["DRY_RUN"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import make_short as m
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok = ok and bool(c)
td = pathlib.Path(tempfile.mkdtemp()); m.WORK = td
words = [(i * 0.4, i * 0.4 + 0.35, w) for i, w in enumerate("Never swim the midnight river when the moon is high and quiet".split())]
total = 10.0
okc = m.write_captions(words, total, td / "c.ass", card="LATE CRETACEOUS, 95 MILLION YEARS AGO  ·  LOST WORLD #48", card_big="What Hunts the Spinosaurus?")
txt = (td / "c.ass").read_text()
check("captions written", okc)
check("a next-episode line is added with the following number", "NEXT: LOST WORLD #49" in txt)
check("it starts at the end of the speech", re.search(r"Dialogue: 1,0:00:09\.9\d,0:00:11\.2\d,.*NEXT", txt) is not None)
rep = m.title_card_png("LOST WORLD", "48", "What Hunts the Spinosaurus in the Midnight Swamp?", "LATE CRETACEOUS, 95 MILLION YEARS AGO", td / "t.png")
check("the title card still passes its own layout check", not rep["problems"])
from PIL import Image
im = Image.open(td / "t.png").convert("RGBA")
check("the card has a dark pool behind the text", im.getpixel((540, 1000 - 70))[3] > 100 or im.getpixel((540, 640))[3] > 100)
print("ALL LOST WORLD POLISH CHECKS PASSED" if ok else "SOME CHECKS FAILED"); sys.exit(0 if ok else 1)
