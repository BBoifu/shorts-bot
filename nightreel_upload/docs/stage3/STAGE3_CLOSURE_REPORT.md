> **Integration note (prepared 30 Dec 2026):** this report was written for the development copy, which also contained Stage 2. In the Stage-3-only production patch, item "POV triceratops painted at 0.70" (toon.py and the make_short.py POV prey line) is NOT included, because production has no painted-dinosaur code (Stage 2 patches 3-7). All other items below are included. See STAGE3_ONLY_INTEGRATION_FILE_LIST.md.

# NightReel — Stage 3 closure report

Work was done only in `nightreel_dev/stage3_impl/repo`, a copy of `stage2/repo`. `stage2/repo`, `repo_base`, production, artwork and all earlier reports are unchanged (hashes in section 7). I cannot push to GitHub from this session: the files are delivered here, and you upload them.
Tags: [V] verified (file or measurement named) · [A] assumption. I cannot watch video; visual statements come from still frames and numbers.

## 1. Exact files changed (stage3_impl/repo vs stage2/repo, from `diff -rq`)
| File | Change |
|---|---|
| `toon.py` | +5 / −2 diff lines [corrected 29 Dec; originally "7 lines" = 7 diff lines in total]: "pov" added to the default `NIGHTREEL_PAINTED_DINO_SCENES`; new `POV_TRIKE_SCALE` (0.70, env `NIGHTREEL_POV_TRIKE_SCALE`); `_dino` uses it for the triceratops in "pov" only |
| `make_short.py` | +14 / −1 diff lines [corrected; originally "15 lines"]: POV prey `toon.trike_spec(scene="pov")` (0.4 tuple unchanged); `pick_idea` boundary branch (no old picker, exits with a clear message); follow-up D1: the branch reads the switch only through `VAR.hyb_boundary_on()` |
| `variety.py` | +31 / −2 diff lines [corrected; first delivery was +26 / −2, "28 lines"; follow-up D1 added `hyb_boundary_on()` and removed the import-time constant `HYB_BOUNDARY`]: `import os`, `hyb_boundary_on()`, `APPROVED_FALLBACK_PAIRS` (34), `NoValidHybridError`, candidate filter, no relaxation when the boundary is on |
| `hyb_boundary/approved_fallback_34.csv`, `excluded_poor_26.csv` | new data files (copies of your rated lists) |
| `tests/test_pov_painted.py` (35 lines), `tests/test_hyb_boundary.py` (103 lines after follow-up D1; 74 in the first delivery) | new tests |
| `STAGE3_CLOSURE_REPORT.md` (repo root) | [added 29 Dec; it was copied into the repo root after the first file list was written and was missing from it] copy of this report |
| `tests/test_stage2_variety.py` | +7 / −2 diff lines [corrected; originally "5 lines"]: the "OLD logic" comparison now runs with the rollback switch (see section 4) |
| `NIGHTREEL_HANDOFF.md` | Stage 3 section appended (nothing removed) |
`work/t_pace.wav` also differs: a scratch file `test_pace.py` rewrites on every run. No artwork, sprite, config or workflow file changed. Snapshots with SHA256 of the originals: `stage3_impl/snapshots/before/`.

## 2. Step 1 — POV triceratops, painted at 0.70
- Behaviour [V `tests/test_pov_painted.py`, 9/9 PASS]: prehistoric POV prey is the painted triceratops at 0.70; valley 0.78, rex and sauropod 0.91 unchanged; 0.4 tuple unchanged.
- Rollback [V]: `NIGHTREEL_PAINTED_DINO=0`, or remove "pov" from `NIGHTREEL_PAINTED_DINO_SCENES`.
- Evidence (`stage3_impl/evidence/step1/`, 80 frames in `frames/`, 4 POV scenes × day/night × 5 frames × off/on):
  - Switch off vs Stage 2 code frames: **0 differing pixels in all four paths** [V `frame_identity_table.txt`] — rollback is exact.
  - `preypov_scene` and `sidepov_scene`: on = off, 0 pixels differ (prey is ignored there).
  - `monsterpov_scene` and `shadow_scene`: the prey changes. Before/after sheets: `step1_before_after_monsterpov_scene.jpg`, `step1_before_after_shadow_scene.jpg`. By eye the painted triceratops sits on the same spot, and in monsterpov the silhouette is a recognisable triceratops.
  - In-scene size vs the old code trike [V `in_scene_measurements_070.txt`]: area 1.06–1.07×, width 0.91×, height 0.85–0.86×; day and night identical. Its lowest pixel is 13–17 px above the old one, because the old code drawing's feet sat that far below its ground line.

## 3. Step 2 — hybrid boundary
- Rules [V `tests/test_hyb_boundary.py`, 17/17 PASS]: painted hybrids plus exactly the 34 approved generated pairs; 26 POOR and 371 unreviewed never; share 0.6, pair window 12, parent block 3 unchanged (source check plus 1,800 seeded picks with 0 violations).
- Three routes closed:
  1. Emergency clear in `pick_hybrid` — now raises `NoValidHybridError`; no rule relaxation.
  2. `pick_idea` catch-all fallback to the old random picker — removed; any error ends the run with "HYBRID SELECTION FAILED: …".
  3. `NIGHTREEL_VARIETY=0` — no longer reaches the old picker for hybrids.
- Fail visibly [V] [CORRECTED 29 Dec; the original explanation was inaccurate, see section 10.2]: `pick_idea` is called only during **planning** (`plan_main`, `make_short.py:7669`), not in the build retry path. It calls `sys.exit(...)`; nothing in `plan_main` or `__main__` catches SystemExit, so `python make_short.py plan` ends with an error and in `daily.yml` the plan step (no `continue-on-error`) stops the job, so the Build step is skipped. The only `pick_idea` call in the build path would be the legacy `main()` (`make_short.py:3993`), which is never called.
- My interpretation [D, tell me if you disagree]: "no valid pair" includes the case where the recency rules block everything. I do not relax them (that would break window 12 / block 3). In 1,800 simulated picks this never occurred.
- Rollback: `NIGHTREEL_HYB_BOUNDARY=0` restores the old behaviour exactly (tested; set it before the process starts, and since the 29 Dec follow-up it is also read consistently if changed later, see 10.1). This switch is deliberate and visible; with it unset, the boundary is always on.
- Before/after (`work/boundary_before_clean.json`, `boundary_after_clean.json`; 6 seeds × 300 episodes, hybrid-only history):
| Picks | Before (Stage 2) | After |
|---|---|---|
| `pick_hybrid`, 1,800 | painted 949, approved 56, **POOR 57, unreviewed 738** (44% outside) | painted 954, approved 846, **0 outside** |
| `pick_idea` default, 600 | painted 371, approved 16, **POOR 18, unreviewed 195** | painted 365, approved 235, **0 outside** |
| picker error | old picker used | run stops with message |
| all places blocked | rules relaxed, picks anyway | `NoValidHybridError` |
| `NIGHTREEL_VARIETY=0`, 300 | old picker (painted only in this probe) | boundary picker: painted 194, approved 106 |
Painted share is 53% (954/1,800), same as the earlier 52.5% simulation [V]. Honest note: before, routes 2 and 3 returned painted pairs in my probe; they could reach any random animal pair only when the painted list failed to load, which is exactly when they would have been used.

## 4. Tests against the baseline
Runner: every `test_*.py` in the repo root and `tests/` (same set as `tools/run_all_tests.py`), full output saved in `stage3_impl/tests_full/`, summary `stage3_impl/tests_full.json`. The run was cut at 39 files by a sandbox restart and resumed from file 40; each test ran once.
- Files: 77 (60 in the original `baseline_tests.json` + 17 added in Stage 2/3). **15 fail; the same 15 as the original baseline** [V]: `test_cutaways`, `test_noneret`, `test_pace`, `test_prebackdrop`, `test_quality`, `test_voice` (root); `tests/` budget, cutaways, physics, quality, river, scene_memory, skin, vista, voice.
- **Regressions vs the original baseline: none. Newly fixed: none.** Assertion lines: 867 PASS / 18 FAIL (all 18 in the already-failing files).
**Baseline wording [corrected 30 Dec 2026].** Two different test sets must not be mixed up. (1) `baseline_tests.json` is the ORIGINAL baseline: **60 test files, 15 failing**. (2) The first full Stage 3 run (`stage3_impl/tests_full.json`) ran **77 test files** (the 60 plus 17 files added in Stage 2/3, two of them new in Stage 3: `test_hyb_boundary`, `test_pov_painted`), again with **15 failing**. Later full runs: Stage 3 follow-up 77 files, Step A 79 files, Step B 80 files, D-2 correction run 81 files. In every compared full run the same 15 files fail (the 15 that fail in the 60-file baseline) and no new failing file appeared. The 60-file JSON and the 77-file run are not the same test set; the 15 failing files are all among the 60.
- Note: the earlier "9 failing files" count was for the 58 files in `tests/` only; the original baseline also had 6 failing root-level files. Same files, different counting.
- Transparent record: my first full run showed one new failure, `tests/test_stage2_variety.py`, "OLD logic crashes in a long run, NEW does not". Cause: that test relied on `NIGHTREEL_VARIETY=0` reaching the old picker, which is exactly bypass 3, now closed. I changed the test so its OLD-logic comparison runs with `NIGHTREEL_HYB_BOUNDARY=0` (5 lines); it now passes (all checks). The failed first output is kept as `tests_full/FIRST_RUN_test_stage2variety_FAILED.txt`.
- New tests: `test_pov_painted` 9/9, `test_hyb_boundary` 17/17. Peak child memory in the suite 2,060 MB (baseline 2,051 MB) [V]. Render time of the POV scenes: 25–52 s per 2.4 s clip on this loaded 2-core box, in line with the earlier runs [A, the machine was busy].

## 5. Final status of all 12 audited issues
| Issue | Status | Basis |
|---|---|---|
| S3-01 generated chimera heroes | **Partly mitigated, NOT resolved.** Generated heroes are now limited to the 34 approved pairs (still flat vector art, about 47% of hybrid episodes). Blocked on new painted hybrids, which you stopped. | Section 3; `STAGE3_CLOSURE_REVIEW_AND_PATH.md` |
| S3-02 painted dinos ignore scene colour | **Open, deferred** (tint not approved). | – |
| S3-03 inconsistent pale rim | **Open, dropped by your decision** (accepted as painted style; no further attempt). | – |
| S3-04 painterly creatures vs flat scenery/code monsters | **Open, deferred.** | – |
| S3-05 natural-size policy | **Open, policy unchanged** (800 px kept; your decision whether it is a defect remains). | – |
| S3-06 POV triceratops (and folklore bodies) | **POV part resolved** (step 1). Folklore non-beast bodies stay procedural by design — open, not a defect fix. | Section 2 |
| S3-07 lion style difference | **Open, accepted as design choice** (not changed). | – |
| S3-08 partner size ratios | **Open, unverified, deferred.** | – |
| S3-09 tiny/hidden dinosaurs | **Open, deferred** (camera/composition). | – |
| S3-10 red glow in clash | **Open, cause not found, deferred.** | – |
| S3-11 night look of nature formats | **Open, unverified, deferred.** | – |
| S3-12 unused painted art | **Open, deferred** (content change). | – |
So: 1 resolved (S3-06 POV part), 1 mitigated (S3-01), 10 open.

## 6. Remaining blockers and recommended next steps
- **Blocker for S3-01:** only painted hybrids remove the flat generated heroes. Until then the 34-pair pool is the standing state.
- **Your upload step:** copy `toon.py`, `make_short.py`, `variety.py`, `hyb_boundary/`, the two new tests, the edited `tests/test_stage2_variety.py` and the handoff file into your repo. I did not render a full episode or run the GitHub workflow [V not done]; a first live run should be watched for the "Variety: hybrid …" log line.
- **Decision for you:** whether a "HYBRID SELECTION FAILED" stop is acceptable if it ever happens (it did not in 1,800 simulated picks).
- Suggested next stage (needs your approval): your roadmap's next item. Candidates from this review: dinosaur tint (S3-02), scenery/monster style (S3-04), or more painted hybrids later.

## 7. Production untouched — checks [V]
SHA256 (first 12): `stage2/repo/toon.py` bd417af709cf, `make_short.py` 8be2639b3c7b, `variety.py` 4508c0ef815c; `repo_base/toon.py` 835797c7cf63, `make_short.py` f506eb3bf986 — all equal to before this task. v1 shortlist report md5 a797502dad12, v2 c9a1a860261b — unchanged. No file outside `stage3_impl/` and `stage3_planning/` was created or changed after the closure review. No artwork or sprite file changed.

## 8. Files
Report `stage3_planning/STAGE3_CLOSURE_REPORT.md`; code `stage3_impl/repo/`; evidence `stage3_impl/evidence/step1/`; picker evidence and scripts `stage3_impl/work/`; test output `stage3_impl/tests_full/`, `tests_full.json`; package `stage3_impl/stage3_closure_package.zip`.

## 10. Follow-up corrections (29 Dec 2026, owner decisions D1, D2, D5, D6)
The text above is kept as delivered, with bracketed corrections where a statement was wrong. Original wording of what was corrected:

### 10.1 D1 — rollback switch consistency (defect found in verification, now fixed)
Found: `variety.py` read `NIGHTREEL_HYB_BOUNDARY` once at import (`HYB_BOUNDARY`) while `make_short.py` read it on every call, so a change after import left the two modules disagreeing. Fix: `variety.py` has one function `hyb_boundary_on()` (reads the variable on every call, default ON); the import-time constant was removed; `make_short.py:753` uses `VAR is None or VAR.hyb_boundary_on()` and no longer reads the variable itself (if `variety.py` cannot be imported, the boundary stays on and the run stops). Tests (`tests/test_hyb_boundary.py`): default ON; empty value stays ON; set before start = OFF; no module constant and no second reader in `make_short.py`; with rollback ON an unapproved pair IS selected (99 of 300 empty-history picks through `pick_idea`, 99 of 300 through `pick_hybrid`); switching back to 1 in the same process restores the boundary immediately (0 unapproved of 300); both modules agree after changing the variable post-import. The weaker original rollback check (exit code only) is kept and supplemented. Snapshots of the pre-follow-up files: `stage3_impl/snapshots/before_followup/`.

### 10.2 D2 — failure path
Original (inaccurate) statement in section 3: "`pick_idea` calls `sys.exit(...)`. SystemExit is not retried by the safe-mode retry in `run_build_with_retry`, so the run stops at once, nothing is rendered or uploaded, and no other series is substituted. Note [A]: I did not run the GitHub workflow; that a failed step stops the daily job follows from the existing `python make_short.py build` step having no `continue-on-error`."
What is accurate: the behaviour (the run stops, nothing is rendered or uploaded, no other series is chosen) is as claimed, but the path is different. The picker runs in `plan_main` (`make_short.py:7669`, called from `__main__` at 8240); `run_build_with_retry` (8210) never calls `pick_idea`, and its `except SystemExit: raise` (8220) is therefore not on this path. The step that stops the job is the plan step (`python make_short.py plan`, `.github/workflows/daily.yml` and `daily.yml`, which have no `continue-on-error`), not the build step. The only other call, in legacy `main()` (3993), is never invoked. The remaining weakness is the stale `plan.json` (proposal D3, not implemented).

### 10.3 D5 — file table
Original table: toon.py "7 lines", make_short.py "15 lines", variety.py "28 lines", test_stage2_variety.py "5 lines". These were counts of diff lines (added plus removed), not changed lines, and the last was wrong (it is 9 diff lines: +7/−2). The table above now gives added/removed counts. `STAGE3_CLOSURE_REPORT.md` in the repo root was missing from the original table. `work/t_pace.wav` still differs from Stage 2 only because `test_pace.py` rewrites it on every run.

### 10.4 D6 — units in section 2
Section 2 gave positions in render pixels. The render layer is 1080×1920 and the final frame 1440×2560 (factor 1.333). In final-frame pixels the painted triceratops sits about 34–38 px left of the old one and its lowest pixel is 16–23 px higher. The earlier verification message wrongly used a factor 1.2. Full-clip findings are in section 11.2.

## 11. Follow-up verification results (29 Dec 2026)

### 11.1 Tests after the D1 change
Full run of all 77 test files (same runner and file set as section 4; it was interrupted twice by sandbox restarts and resumed, each test ran once). Output: `stage3_impl/tests_full_followup/`, summary `stage3_impl/tests_full_followup.json`.
- **15 files fail, exactly the same 15 as the original `baseline_tests.json`** (list in section 4). **Regressions vs the original baseline: none.** Return codes identical to the first Stage 3 run for all 77 files.
- Assertion lines: 877 PASS / 18 FAIL (first Stage 3 run: 867 / 18; the extra 10 PASS are the new D1 checks in `test_hyb_boundary`, now 27 PASS, 0 FAIL). `test_pov_painted` 9/9, `test_stage2_variety` 31 PASS, 0 FAIL. Peak child memory 2,070 MB (baseline 2,051 MB).
- Test by-products: `test_sprite_reachability` and the nature simulation write `s2b/` and `nature_sim_results.json` into `stage3_impl/` (outside the repo copy); Stage 2 has the same by-products.

### 11.2 D6 — full moving POV clips (72 frames at 30 fps, 2.4 s, day and night)
Evidence: `stage3_impl/evidence/followup_clips/` (8 mp4 clips, per-frame JSON, `clip_analysis_72_frames.txt`, contact sheets `clip_mon_day.jpg`, `clip_mon_night.jpg`, `clip_sh_day.jpg`, `clip_sh_night.jpg`). Stills and numbers only; I cannot watch the video.
- **Placement/framing, monsterpov_scene:** the painted silhouette follows the same path as the old one for all 72 frames. It is 13–57 px left (mean 34) and its feet 0–25 px higher (mean 16); the painted bbox stays inside x 367–1119 of 1440. Frame-to-frame jumps equal the old ones (centre 8.0 vs 8.7 px, feet 5.3 vs 5.3 px): no new jitter.
- **Bottom edge (pre-existing, not caused by the change):** in monsterpov the creature runs off the bottom edge as it approaches (old code from frame 47, painted from frame 53; 25 vs 19 frames). From about frame 48 the monster's spiked body covers the prey and by frame 71 it is not visible in either version (`clip_mon_day.jpg`, f48–f71), so the clipping is hidden.
- **Scale:** monsterpov width 0.89–0.91×, area 0.90–1.12× of the old one (0.91 at frame 0, 1.08–1.12 from frame 48; the area ratio drifts with the perspective growth, scale 0.18→0.80). shadow_scene constant: width 0.90–0.91×, area 1.06–1.07×.
- **Ground contact, shadow_scene:** the creature is static in both versions (`moving: False`), so the clip shows one standing pose for 72 frames. Painted feet are 22 px higher than the old drawing's lowest pixel, a constant offset; at frames 0, 14, 28 (day, `clip_sh_day.jpg`) the feet sit on the ground shadow without visible floating. The monster shadow passes over the prey in both versions (frames 28–71).
- **Concerns:** (1) at night the painted triceratops is brown on near-black and is less readable than the lighter-toned code one in frames 0–28 of `clip_sh_night.jpg`; the measured mean luminance in the region is close (16.8 vs 17.8) so this is a contrast judgement, not a measured defect. (2) Painted triceratops is static in shadow_scene, so no foot sliding can occur, but the painted legs also do not move; the old one did not either. (3) Whether the 22 px higher feet or the 34 px left shift matter in the final composition is your visual call; nothing was changed.
- Not checked: clips longer than 2.4 s, other worlds/seeds, the real episode audio-timed cut.

### 11.3 D4 — GitHub environment (what could and could not be verified)
- **Not verifiable:** repository variables, secrets, organisation variables and runner/environment settings of `BBoifu/shorts-bot`. The GitHub token in this session is invalid, the Actions API returned HTTP 403 ("not permitted through this proxy") and the repository is not enabled for this session. I do not claim they are safe.
- **Verified in files only:** neither the dev copy's nor `repo_base`'s workflows (`daily.yml`, `build.yml`, `plan.yml`, root `daily.yml`) set or reference any `NIGHTREEL_*` variable; the only variable mapped from repository settings is `DRY_RUN` (`${{ vars.DRY_RUN || '1' }}`). A repository variable only reaches the program if a workflow maps it into `env:`, and none maps `NIGHTREEL_HYB_BOUNDARY`. Still unverifiable from here: the live `main` branch of GitHub after commit `85b272be`, and any step or environment-level `env:` added there.
- **What you can check yourself:** Settings → Secrets and variables → Actions (Variables tab, and organisation variables) for any `NIGHTREEL_HYB_BOUNDARY`; and the current workflow files on `main` for an `env:` block containing it.

### 11.4 D3 — stale plan
**Status history (corrected 30 Dec 2026; the original wording is kept below):**
- *Original proposal (29 Dec, Revisions 1-4):* `stage3_planning/STAGE3_D3_STALE_PLAN_PROPOSAL.md`. When this section was first written it read: "Proposal only ... Nothing implemented." That was true then and is no longer true.
- *Completed implementation (dev copy only):* Step A (plan receipt + SHA-256 integrity, 20 h freshness, 12-character plan-specific override, same-run check in `daily.yml`, publish-before-build with 3 attempts, `build.yml` input `allow_old_plan`, pair guard, receipt restamp after story shortening) - see `STAGE3_D3_STEP_A_REPORT.md`. Step B (failure tombstone `plan/plan_failed.json`, F2 build check, best-effort step in `daily.yml` and `plan.yml`) - see `STAGE3_D3_STEP_B_REPORT.md`. Combined read-only audit: `STAGE3_COMBINED_FINAL_AUDIT.md` (PASS WITH RISKS). Audit item D-2 was corrected afterwards (rollback switch when `variety.py` cannot be imported; see the handoff).
- *Current accepted status:* D3 Step A accepted by the owner; Step B implemented and verified locally, audited. All of it exists ONLY in `stage3_impl/repo`: nothing is pushed, nothing is in production, GitHub-only behaviour is unverified, and production integration is awaiting a separate owner approval.
- *Original text, kept for history:* Proposal only: `stage3_planning/STAGE3_D3_STALE_PLAN_PROPOSAL.md`. Nothing implemented. [superseded]

## STOP
Stage 3 is closed for your review. Nothing further starts without your explicit approval.
