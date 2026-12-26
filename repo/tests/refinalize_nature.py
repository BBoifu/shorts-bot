"""Re-runs only the final film pass (build_video + quality gate) for a star whose scenes, voice, captions and mix are already in episodes/<star>/work."""
import os, sys, pathlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); os.environ.setdefault("GEMINI_API_KEY", "x"); os.environ["DRY_RUN"] = "1"
star = sys.argv[1]; base = pathlib.Path(ROOT).parent / "episodes" / star
import json, make_short as m
m.WORK, m.OUT = base / "work", base / "output"; os.chdir(ROOT)
m.NATURE_MODE[0] = True
n = len(list(m.WORK.glob("toon_s*.mp4")))
durs = [m.audio_seconds(m.WORK / f"toon_s{i}.mp4") for i in range(n)]       # each scene file is exactly as long as its sentence slot
scenes = [{"kind": "hold" if i == len(durs) - 1 else "scene", "dur": d, "clip": f"toon_s{i}.mp4", "plate": None} for i, d in enumerate(durs)]
m.HUD.update(kind=None, a="", b="")
m.build_video(scenes, {"h": {"plate": None, "sprite": None, "clip": None}}, "mix.wav", "captions.ass", m.OUT / "short.mp4")
print("REFINALIZED", star)
