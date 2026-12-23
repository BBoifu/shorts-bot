Upload to GitHub (BBoifu/shorts-bot), replacing the old ones:
  toon.py        -> repo root
  make_short.py  -> repo root
  tests/test_step1.py, test_step2.py, test_step3.py, test_step3b.py, test_step3c.py -> tests/ folder (new files)
These include everything from the earlier nightreel_github_files.zip (Steps 1-3) plus step 4a (shorter title card, story-matching place, bigger counter, light on the creature).
Not tested on a full real run (Gemini is blocked in my workspace). Watch the first run.
Rollback: set a repo variable/secret env in the workflow: NIGHTREEL_CARD_FAST=0, NIGHTREEL_STORY_PLACE=0, NIGHTREEL_BIG_HUD=0, NIGHTREEL_KEYLIGHT=0 (and NIGHTREEL_KILL_CUT=0, NIGHTREEL_FLAT_VEIL=0, NIGHTREEL_NO_CONTACT=0, NIGHTREEL_NO_FGOVERLAP=0 for Steps 1-3). Or just re-upload the old files.
