# Nightreel Stage 3 - Combined final audit (read-only), 30 Dec 2026
No existing file was edited. Probes ran on a throw-away copy in the session scratchpad (`.../scratchpad/audit`, byte-identical to `make_short.py`), never in the repo. No GitHub access was used.

## 1. Verdict: PASS WITH RISKS
The dev copy matches the recorded hashes, the code and workflows behave as the Step A/B reports say wherever it can be tested here, and no new test failures exist. One small defect (D-1) and several risks below. Ready for a separate production-integration review, with the GitHub-only checks in section 5 done first.

## 2. Verified implementation summary (file:line in `stage3_impl/repo`)
- **POV triceratops 0.70, hybrid boundary, visible failure, D1/D2/D5:** `toon.py` (7 diff lines vs Stage 2), `variety.py` `hyb_boundary_on` :160 (single reader), `pair_allowed` :179, `make_short.py` `pick_idea` :752-760 (boundary on -> `sys.exit("HYBRID SELECTION FAILED...")`, no old-picker fallback, `NIGHTREEL_VARIETY=0` no longer bypasses). Corrected paths and D5 wording are in `STAGE3_CLOSURE_REPORT.md` sections 10-11.
- **Receipt (Step A):** helpers `make_short.py` :7591-7735; removed at start of planning :7794-7795; written LAST :7868-7869, after `vmem_save_concept` :7860 and `save_history` :7861. Checks I1-I6, F1 (20 h, `plan_max_age_h` :7600).
- **Build gate:** `build_main` :7902; `plan_check_or_exit` :7909 runs before the series dispatch, so folklore/nature/hybrid are all covered; pair guard :7920 (hybrid only, after dispatch). Exits use `sys.exit`, which `run_build_with_retry` (:8369-8392) re-raises (never retried).
- **Override** :7727-7731: first 12 hex of the plan's receipt hash, bypasses F1/F2 only; integrity returns before it is read (:7723-7725).
- **Story shortening:** `build_with_story_fit` :7756 restamps the receipt.
- **Tombstone (Step B):** F2 in `plan_receipt_check` :7700-7711 (hash equality with the real plan bytes; damaged file ignored and logged :7733). Workflow step `tombstone` in `daily.yml` :48-85 and `plan.yml` :32-end: `failure() && (steps.plan.outcome == 'failure' || steps.save.outcome == 'failure')`, `continue-on-error: true`, fetch + hard reset to remote, hash of remote plan, `git add plan/plan_failed.json` only, 3 push attempts, always `exit 0` with the 20 h fallback warning.
- **Publishing (daily.yml):** save step id `save` :28-47: 3 attempts, `rebase --abort`, `exit 1` :46; Build step :86 has no `if` and carries `NIGHTREEL_REQUIRE_SAME_RUN` :95; artifact step :98-99 `if: always()`, `if-no-files-found: ignore`. `build.yml` input `allow_old_plan` :12, env :45.

## 3. Lifecycle trace (A, B, C, E)
1. **Plan starts:** receipt deleted (local workspace). If planning dies at any point before :7869 there is no receipt; nothing is committed by a failed `plan` step.
2. **Plan succeeds:** plan.json, memory, history, then receipt (atomic). Real `plan_main` run (stubbed story, scratch copy): plan.json + receipt written, key present in history, `plan_receipt_check` clean (integrity [], freshness []).
3. **Publishing:** daily: save step commits plan+receipt+history together, 3 attempts; failure -> job step fails -> Build skipped (GitHub default `success()`; see section 5). plan.yml: single push, failure fails the step.
4. **Failure of plan/save:** tombstone step marks the PUBLISHED plan only (reset to remote first); push failure leaves F1 as protection.
5. **Build:** integrity -> F1/F2 (override) -> pair guard -> render. Build-only failure: condition false (both plan/save succeeded), no tombstone.
6. **No contradictory conditions found:** integrity runs before freshness; freshness is hash- and age-based; the pair guard is independent and runs after both; the override cannot reach integrity or the pair guard; a new plan has a new hash so an old tombstone never matches; the tombstone hash is the remote plan's hash, the build compares real bytes of the plan it holds, so after Step A's I3 they are the same thing.

## 4. Defects, contradictions, notes
- **D-1 (minor, fail-safe, CONFIRMED by probe): override + story shortening + safe-mode retry.** If an old plan was allowed with the override, the story is then shortened, and the build crashes so that `run_build_with_retry` starts the child process (:8392 copies the environment), `plan_receipt_restamp` (:7643) has changed the receipt hash, so in the child `pid` differs from the override value and F1 refuses: "PLAN CHECK FAILED ... F1 ... override value you gave is not this plan's id". Result: no video is made (safe), but the retry cannot recover. Only with `DRY_RUN=0`; with DRY_RUN the retry path is not used (:8372). Possible fix (not applied): keep the original hash in the receipt and accept either.
- **D-2 (minor, rollback independence):** `build_main` :7920 refuses hybrid plans when `VAR is None` (variety.py not importable), even with `NIGHTREEL_HYB_BOUNDARY=0`. Needs a broken variety.py; `NIGHTREEL_VARIETY=0` does NOT set `VAR` to None (:136-140), so that case is fine. Documented in `pick_idea`'s comment but not in the Step A/B reports.
- **D-3 (documentation, stale text, not wrong at the time of writing):** `STAGE3_CLOSURE_REPORT.md` 11.4 still says "D3 ... Nothing implemented"; Step A report line 2/14/44 still say Step B not started / no tombstone / residual (section 7 appended at the end points to Step B); handoff Step A section ("Step B tombstone would close it") precedes the Step B section. Append-only history is consistent but a reader could be misled; a one-line status index is advisable.
- **D-4 (baseline wording):** "original baseline 77 files" is not literally `baseline_tests.json`, which has 60 files (15 failing). 77 is the first full Stage 3 run (60 + 15 Stage 2 test files + `test_hyb_boundary` + `test_pov_painted`). The failing set is identical in all runs.
- **No edits found outside scope:** `diff -rq stage2/repo stage3_impl/repo` lists only the approved Stage 3 files and the known `work/t_pace.wav` test by-product.

## 5. Residual and new risks
Known: a plan under 20 h old with no published tombstone can be rebuilt; the tombstone and a failed save push usually fail together (F1 is then the only guard); receipt proves "made by planning", not human approval (anyone with write access can forge one); `hybrids.json` not committed; no concurrency group.
New / sharpened by this audit:
1. **Concurrent runs** (no `concurrency:` group): a failing run's tombstone can name a plan another run published a moment earlier; that run's build would then be refused by F2 (fail-safe, may lose a day).
2. A tombstone also invalidates a plan that was already built successfully that day (intended; only the override rebuilds it).
3. Job cancelled by timeout gives outcome `cancelled`, not `failure`, so no tombstone (F1 only).
4. D-1 and D-2 above. 5. Timestamps depend on runner clocks (I4 allows 10 min of skew).

## 6. Test comparison (from the JSON summaries; nothing re-run, no repo file touched)
| run | files | failing files | PASS lines | FAIL lines | peak MB |
|---|---|---|---|---|---|
| `baseline_tests.json` (original) | 60 | 15 | n/a | n/a | n/a |
| Stage 3 first run | 77 | 15 | 867 | 18 | 2,060 |
| Stage 3 follow-up | 77 | 15 | 877 | 18 | 2,070 |
| Step A | 79 | 15 | 977 | 18 | 2,062 |
| Step B | 80 | 15 | 1,070 | 18 | 2,071 |
The failing set equals the baseline's 15 in every run (root: test_cutaways, test_noneret, test_pace, test_prebackdrop, test_quality, test_voice; tests/: test_budget, test_cutaways, test_physics, test_quality, test_river, test_scene_memory, test_skin, test_vista, test_voice). Every baseline file keeps its return code. **No new failures, no regressions, none fixed.** New files: Stage 3 `test_hyb_boundary` (27), `test_pov_painted` (9); Step A `test_plan_freshness` (66), `test_stale_plan_guard` (34); Step B `test_tombstone` (93).

## 7. Hash audit (first 12 of SHA-256), all match the reports
make_short.py 745571756303; variety.py b9631e95d9ee; daily.yml 0b00cb5c4cc7; plan.yml b3c62cd18e62; build.yml 4b990f01aff4; handoff e7f5661d768d; test_plan_freshness 24f5f8bdbcbf; test_stale_plan_guard cfd075eba638; test_tombstone c77a100483cf; test_hyb_boundary 89ab9d6660ad; test_stage2_variety 03502df8404b; STAGE3_CLOSURE_REPORT 5b398d97c6aa (both copies equal). toon.py 65898127ddde: not recorded in any report, equals Stage 2 + the 7 approved diff lines. Untouched originals: stage2 toon/make_short/variety bd417af709cf/8be2639b3c7b/4508c0ef815c; repo_base 835797c7cf63/f506eb3bf986. Step A and B reports: 900cf734d448 / 22938a8f333e (Step A report changed after its first delivery by the appended section 7).

## 8. Needs a real GitHub Actions run (not verifiable here)
1. Build step skipped and no upload when the save step fails; the artifact step still runs and does not fail.
2. The tombstone step condition: runs after a failed plan/save, skipped for build-only failure and successful runs; its `FAILED_STEP` expression; `GITHUB_TOKEN` push rights; `GITHUB_REF_NAME` branch.
3. `NIGHTREEL_REQUIRE_SAME_RUN` with real run id/attempt, including "Re-run all jobs".
4. `build.yml` `allow_old_plan` input on dispatch, empty on push; 20 h refusal on a clips push.
5. First build after deployment: committed plan ep. 65 has no receipt and is refused until a fresh Plan.
6. Repo variable `DRY_RUN` value; any `NIGHTREEL_*` repo variables (unknowable here).
Procedures: Step A report section 4 and Step B report section 4.

## 9. Ready for production-integration review?
Yes, as a separate review, after the owner decides on D-1 (fix or accept), D-2/D-3 (document) and with the section 8 checks planned in a scratch run or DRY_RUN=1. Do not deploy before that.

## 10. Files inspected
Code/workflows: `stage3_impl/repo/{make_short.py, variety.py, toon.py (diff only), .github/workflows/daily.yml, plan.yml, build.yml}`. Tests (read/diffed, results from recorded JSON): `tests/test_plan_freshness.py, test_stale_plan_guard.py, test_tombstone.py, test_hyb_boundary.py, test_pov_painted.py, test_stage2_variety.py`. Docs: `stage3_impl/repo/NIGHTREEL_HANDOFF.md`, `stage3_planning/{STAGE3_CLOSURE_REPORT.md, STAGE3_D3_STEP_A_REPORT.md, STAGE3_D3_STEP_B_REPORT.md, STAGE3_D3_STALE_PLAN_PROPOSAL.md}`, `stage3_impl/repo/STAGE3_CLOSURE_REPORT.md`. Evidence/hashes: `baseline_tests.json`, `step1/baseline_tests.json`, `stage3_impl/{tests_full,tests_full_followup,tests_stepA,tests_stepB}.json`, `stage3_impl/snapshots/{before_stepA,before_stepB}/SHA256.txt`. Comparison only: `stage2/repo/{toon,make_short,variety}.py`, `repo_base/{toon,make_short}.py`, the v1/v2 shortlist reports (md5). Scratch probes: `.../scratchpad/audit/e2e.py` (outside the repo).
