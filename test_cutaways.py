"""Cutaway shots only appear on sentences that are about what they show, and the title card never names an animal the story is not about."""
import os, sys, pathlib, importlib.util, random
os.environ["DRY_RUN"] = "1"
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("ms", HERE / "make_short.py"); ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
ok = True
def check(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)

check("a lantern cutaway does not fit 'The latch gave way,'", not ms.cut_fits("lantern", "The latch gave way,"))
check("a lantern cutaway fits 'He raised the lantern.'", ms.cut_fits("lantern", "He raised the lantern."))
check("an eyes cutaway fits 'With golden eyes.'", ms.cut_fits("eyes", "With golden eyes."))
check("a wide establishing shot does not fit 'The latch gave way,'", not ms.cut_fits("establish", "The latch gave way,"))
check("with no text the old behaviour stays", ms.cut_fits("lantern", None))
beats = ["walk", "omen", "door", "window", "stalk", "attack", "aftermath", "stalk"]
texts = ["Name after midnight.", "An asteroid fell.", "The latch gave way,", "Glass window.", "It came across the dark field at night.", "It leaned inside.", "Only a heap.", "Who speaks its name?"]
bad = 0
for seed in range(60):
    sh = ms.plan_shots(beats, [5.0] * 8, "legend", None, rnd=random.Random(seed), texts=texts)
    for s in sh:
        if s["insert"] and not ms.cut_fits(s["beat"], texts[s["i"]]):
            bad += 1
check(f"over 60 random plans no cutaway lands on a sentence it does not fit ({bad})", bad == 0)
n_ins = sum(1 for seed in range(60) for s in ms.plan_shots(beats, [5.0] * 8, "legend", None, rnd=random.Random(seed), texts=texts) if s["insert"])
check(f"cutaways still happen where they fit ({n_ins})", n_ins > 0)
sh = ms.plan_shots(beats, [5.0] * 8, "legend", None, rnd=random.Random(1), texts=texts)
check("every sentence still has its main shot, in order", [s["i"] for s in sh if not s["insert"]] == list(range(8)))
check("the card says the story's title when the story is not about the animal", ms.card_word("wolf", "The Cloud That Walked Like a Man", "An asteroid fell near the pasture, bringing an ash-colored swarm.") == "The Cloud That Walked Like a Man")
check("the card keeps the animal when the story is about it", ms.card_word("wolf", "Night of the Wolf", "The wolf came down from the hills.") == "wolf")
check("the card falls back to the animal when there is no title", ms.card_word("wolf", "", "Nothing here.") == "wolf")

# ---- titles: each series asks for a hook title, and titles are cleaned
src = pathlib.Path(ms.__file__).read_text()
check("all four series prompts use their own title rule (no placeholder left)", all('"title": "{' + n + '}"' in src for n in ("TITLE_HYBRID", "TITLE_FOLK", "TITLE_MODERN", "TITLE_PRE")) and "catchy title under 70" not in src)
check("the hybrid rule asks for a 'What if' question naming both animals", "What If a Polar Bear Could Fly" in ms.TITLE_HYBRID)
check("the folklore rule asks for the real legend name", "REAL legend" in ms.TITLE_FOLK)
check("hashtags and quotes are removed from a title", ms.fix_title('"Why Does It Knock? #Shorts #scary"') == "Why Does It Knock?")
check("a long title is cut at a word under 70 characters", len(ms.fix_title("What If a Gigantic Prehistoric Monster Woke Up Inside the Volcano Tonight")) <= 70 and not ms.fix_title("What If a Gigantic Prehistoric Monster Woke Up Inside the Volcano Tonight").endswith(" "))
check("an empty title stays empty (the caller falls back)", ms.fix_title(None) == "")
check("the uploaded title still ends with #Shorts", src.count('+ " #Shorts"') >= 3)

# ---- shorter, hook-first, looping stories
check("stories are asked for 86-104 words with a full story shape (hook, context, escalation, twist, end)", "86 to 104 words" in src and "STORY SHAPE" in src and "ARC_RULES" in src)
check("the word cap for a returned story is lowered", ms.STORY_WORD_CAP <= 140)
check("a hook rule forbids scene-setting openings", "no weather" in ms.HOOK_RULE and "FIRST sentence" in ms.HOOK_RULE)
check("a loop rule makes the last sentence echo the first", "LAST sentence" in ms.LOOP_RULE and "FIRST" in ms.LOOP_RULE)
check("the folklore, modern and hybrid prompts carry both rules", src.count("{HOOK_RULE}") >= 3 and src.count("{LOOP_RULE}") >= 4)
check("the title card is on screen only for the first 3 seconds", ms.CARD_OFF <= 3.0 and ms.CARD_ON < 1.0)
check("no hook idea starts with a calm scene any more", not any("calm detail" in h for h in ms.HOOKS))

# ---- the title-card check must look while the card is fully on (it once looked at 2.6 s, after the card had faded out)
check("the title card is fully visible for at least half a second", (ms.CARD_OFF - 0.7) - (ms.CARD_ON + 0.8) >= 0.5)
check("the card check samples inside the fully-visible time", ms.CARD_ON + 0.8 <= (ms.CARD_ON + 0.8 + ms.CARD_OFF - 0.7) / 2 <= ms.CARD_OFF - 0.7 and "2.6], size=(270, 480)" not in src)
check("the card check's 'before' sample is before the card starts", "t_off = max(0.0, CARD_ON - 0.2)" in src)

# ---- the title-card visibility check judges the card's own letters, not how bright the scene is
import numpy as _np
from PIL import Image as _Img, ImageDraw as _Dr
_card = _Img.new("RGBA", (1080, 1920), (0, 0, 0, 0)); _Dr.Draw(_card).text((300, 800), "THE TAPPING STARTS", fill=(255, 255, 255, 255), font=None)
_card = _card.resize((1080, 1920)); _td = pathlib.Path(__import__("tempfile").mkdtemp()) / "c.png"
_d2 = _Dr.Draw(_card)
for k in range(0, 600, 48):
    _d2.rectangle((200 + k, 900, 224 + k, 980), fill=(255, 255, 255, 255))
_card.save(_td)
_cm = ms.card_text_mask(_td)
check("the card's letters are found", _cm is not None)
_bx = (40, 200, 240, 260)
_dark = _np.full((480, 270), 30.0, _np.float32); _lit = _dark.copy(); _lit[_cm[0]] = 250.0
check("letters on a dark picture score high", ms.card_score(_lit, _cm, _bx) > 100)
check("a dark picture with no card scores about zero", abs(ms.card_score(_dark, _cm, _bx)) < 5)
_bright = _np.full((480, 270), 245.0, _np.float32)
check("a bright scene with no card scores about zero (this is what failed on GitHub)", abs(ms.card_score(_bright, _cm, _bx)) < 5)
_bl = _bright.copy(); _bl[_cm[0]] = 255.0; _bl[_cm[1] & ~_cm[0]] = 215.0
check("the card is still found on a bright scene when it has its shadow pool", ms.card_score(_bl, _cm, _bx) > 25)
check("a missing card file does not crash the check", ms.card_text_mask(pathlib.Path("/nonexistent.png")) is None)

# ---- the title-card check on a REAL card (made by title_card_png) must work: the letters are found, a bright lamp behind the title does not fool it
import numpy as np, tempfile
from PIL import Image
_wd = pathlib.Path(tempfile.mkdtemp())
_rep = ms.title_card_png("DARK FOLKLORE", 36, "Why Does the Tapping Start at 3:07?", "OHIO", _wd / "titlecard.png")
_bx = tuple(int(v / 4) for v in _rep["boxes"]["title"])
_cm2 = ms.card_text_mask(_wd / "titlecard.png")
check("the real card's letters are found (the check can use the strong method)", _cm2 is not None)
_card = np.asarray(Image.open(_wd / "titlecard.png").convert("RGBA").resize((270, 480)), np.float32)
def _frame(with_card, lamp):
    f = np.full((480, 270), 20.0, np.float32)
    if lamp:
        f[_bx[1]:_bx[3]:6, _bx[0]:_bx[2]] = 250.0
    if with_card:
        a = _card[..., 3:4] / 255.0
        f = f * (1 - a[..., 0]) + _card[..., :3].mean(2) * a[..., 0]
    return f
for lamp in (False, True):
    s_on, s_off = ms.card_score(_frame(True, lamp), _cm2, _bx), ms.card_score(_frame(False, lamp), _cm2, _bx)
    check(f"card on screen is found{' with a lamp behind it' if lamp else ''} (score {s_on:.0f}, before {s_off:.0f})", s_on >= 25 and s_on > s_off + 12)
    check(f"no card is caught{' even with a lamp behind' if lamp else ''}", not (ms.card_score(_frame(False, lamp), _cm2, _bx) >= 25))
print("ALL CUTAWAY CHECKS PASSED" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
