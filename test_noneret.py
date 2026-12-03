"""A scene that returns nothing (walk_scene did) must not crash the build: the folk loop reads its hits with `or {}`, and the walk scene returns a dict."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DRY_RUN"] = "1"
src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "make_short.py"), encoding="utf-8").read()
tsrc = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "toon.py"), encoding="utf-8").read()
bad = 0
def check(name, ok):
    global bad
    print(("PASS " if ok else "FAIL ") + name)
    bad += 0 if ok else 1
check("every folk scene call reads its hits safely", src.count('_scene")(out, dur, w, cur, cwd=WORK) or {}).get("hits", [])') == 2 and '_scene")(out, dur, w, cur, cwd=WORK).get(' not in src)
i = tsrc.index("def walk_scene(")
j = tsrc.index("\ndef ", i + 10)
check("walk_scene returns a dict", "    return {}\n" in tsrc[i:j])
check("voice clips are cached between retries", "_gemini_tts_raw" in src and "VOICE_CACHE" in src)
print("ALL NONE-RETURN CHECKS PASSED" if not bad else "SOME CHECKS FAILED")
