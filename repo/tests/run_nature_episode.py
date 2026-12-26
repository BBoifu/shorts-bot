"""Pushes one star's stand-in story (tests/nature_test_stories.py) through the REAL episode builder build_nature_main (voice -> captions -> scenes -> sound -> film -> quality gate).
Usage: python tests/run_nature_episode.py <star>.  Output: stage2/episodes/<star>/output/short.mp4 (+ work files).
Gemini cannot be reached from the dev sandbox, so: the story is a hand-written stand-in and the voice is a robotic stand-in (NIGHTREEL_TEST_VOICE=flite)."""
import os, sys, json, pathlib, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
os.environ.setdefault("GEMINI_API_KEY", "x"); os.environ["NIGHTREEL_TEST_VOICE"] = "flite"; os.environ["DRY_RUN"] = "1"
star = sys.argv[1]
base = pathlib.Path(ROOT).parent / "episodes" / star
(base / "work").mkdir(parents=True, exist_ok=True); (base / "output").mkdir(parents=True, exist_ok=True)
import make_short as m
m.WORK, m.OUT, m.DRY_RUN = base / "work", base / "output", True
os.chdir(ROOT)
import nature_test_stories as T
story = T.STORIES[star]
plan = {"series": "folklore", "key": f"folk:{star}:{story['legend_name']}|natural|{story['story_type']}|||", "episode": 1, "story": story}
(base / "plan.json").write_text(json.dumps(plan, indent=1))
t = time.time()
m.build_nature_main(plan)
print("EPISODE_DONE", star, "%.0fs" % (time.time() - t), flush=True)
