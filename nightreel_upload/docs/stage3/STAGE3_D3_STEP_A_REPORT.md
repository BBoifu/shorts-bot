# Stage 3 D3 - Step A report (29 Dec 2026)
Dev copy only: `stage3_impl/repo`. Not pushed (no GitHub access from here), not in production. Stage 2, `repo_base`, artwork, `toon.py` untouched during Step A. Step B (tombstone) NOT started.

> **Status note (30 Dec 2026).** The line above, and the statements below that say "no tombstone", "Step B not started" or that a plan under 20 h can still be rebuilt, describe Step A AS DELIVERED on 29 Dec and are kept as history. **Current accepted status:** Step A accepted by the owner; Step B (tombstone) was implemented afterwards in the same dev copy and verified (`STAGE3_D3_STEP_B_REPORT.md`, section 7 below); the combined audit (`STAGE3_COMBINED_FINAL_AUDIT.md`) gave PASS WITH RISKS; audit item D-2 was then corrected. Still dev copy only, not pushed, production integration not approved.

## 1. What was implemented
1. Plan receipt `plan/plan_receipt.json`, written last by `plan_main` (atomic), deleted at the start of every planning attempt; SHA-256 of plan.json bytes.
2. Build refuses (before any voice/render/upload, all series) if: I1 no receipt, I2 damaged receipt, I3 hash mismatch (edited/swapped), I4 future date, I5 plan key not in history.json, I6 (daily job only) receipt not from this run id+attempt. None can be overridden.
3. 20-hour limit (F1, `NIGHTREEL_PLAN_MAX_AGE_H`).
4. Override: `NIGHTREEL_ALLOW_OLD_PLAN` = first 12 hex of that plan's hash. Bypasses F1 only; logged. "1"/wrong/other-plan values refused, message prints the right id.
5. `daily.yml`: build step gets `NIGHTREEL_REQUIRE_SAME_RUN=1`; save step rewritten (3 attempts of pull --rebase + push, 10/20/30 s waits, rebase aborted between attempts, `exit 1` if all fail, so build and upload are skipped).
6. `build.yml`: optional `allow_old_plan` dispatch input (default empty) -> `NIGHTREEL_ALLOW_OLD_PLAN`.
7. Separate pair guard `variety.pair_allowed` in `build_main` (hybrid plans only; independent of freshness).
8. Story-shortening restamps the receipt so the safe-mode retry (new process) passes.
9. Tests + handoff append (append-only).
Decisions kept: 20 h; legacy plans refused; edited plans refused even with override; no adoption command, no tombstone, no consumed marker; `plan.yml`, concurrency untouched.

## 2. Changed files (vs `before_stepA`; all in `stage3_impl/repo`)
| file | before (12) | after (12) |
|---|---|---|
| make_short.py | 0e517eedf410 | 7069c1a61802 |
| variety.py | 8cf2dc844be2 | b9631e95d9ee |
| .github/workflows/daily.yml | ef909e62807e | 15cae939e2e7 |
| .github/workflows/build.yml | c359fc155277 | 4b990f01aff4 |
| NIGHTREEL_HANDOFF.md (append) | 6530f494f28c | ea362d349875 |
| tests/test_plan_freshness.py (new) | - | new |
| tests/test_stale_plan_guard.py (new) | - | new |
Unchanged in Step A: plan.yml (16b2512383e2), STAGE3_CLOSURE_REPORT.md, toon.py (last modified 28 Dec, before Step A), test_hyb_boundary.py, test_stage2_variety.py. Diff vs `stage2/repo` shows only the earlier approved Stage 3 files plus these; `work/t_pace.wav` is a known test by-product. Originals verified unchanged: stage2 toon/make_short/variety bd417af709cf / 8be2639b3c7b / 4508c0ef815c; repo_base 835797c7cf63 / f506eb3bf986; v1/v2 shortlist md5 a797502dad12 / c9a1a860261b. Diffs: `stage3_impl/evidence/stepA/*.diff`.

## 3. Test results
- `test_plan_freshness.py`: 66 PASS, 0 FAIL (T1-T16). A real `plan_main` run with a stubbed story produced plan + receipt (hash matched).
- `test_stale_plan_guard.py`: 34 PASS, 0 FAIL (T25-T33). It runs the real save-step text from daily.yml against local bare git remotes.
- Full suite (T17): 79 files (77 + 2 new; see the baseline wording note at the end of this report). Failing files: 15, identical to the previous Stage 3 run and to the original baseline (list in the Stage 3 closure report). No new failures; pass lines 877 -> 977 (+100 = the new files); fail lines 18 -> 18. Peak memory 2,062 MB (previous 2,070 MB). Not fixed on purpose.
- Failed publishing prevents build/upload: save script exits non-zero after exactly 3 attempts, remote unchanged, repo not left mid-rebase (T27, T28); the "Build the Short" step has no `if`/`continue-on-error` and follows the save step, so with GitHub's default `success()` it is skipped when the save step fails (T32 checks the YAML; the skipping itself is GitHub behaviour, see section 4). The "Keep the video for download" step is different: it has `if: always()`, so it still RUNS after a failed save. It uploads `output/` with `if-no-files-found: ignore`; no video exists then, so it finds no video and does not fail (the only file there could be `output/PROMPTS.md` written by the Plan step, which is not a video). It is not skipped and is unchanged by Step A. Successful publishing: remote has plan, receipt, history in one commit and receipt hash = plan bytes (T25, T26, T31).
- Rollback: `NIGHTREEL_PLAN_FRESHNESS=0` = nothing written/checked, pair guard still on; `NIGHTREEL_HYB_BOUNDARY=0` = pair guard off, freshness still on; changed mid-process is honoured; one reader each (T15, T16).
Evidence: `stage3_impl/evidence/stepA/` (diffs, test logs, `tests_stepA.json` full-suite summary).

## 4. NOT verified here (needs one real GitHub run)
1. That GitHub skips "Build the Short" and the upload when the save step fails. Basis: documented default `success()` and no `if` on the step; the sandbox cannot run Actions. (The artifact step "Keep the video for download" is expected to still run because of `if: always()`; it should find no video and not fail, which also needs confirming.) **Procedure:** in a scratch/forked copy (or temporarily), make the save step fail (e.g. add `exit 1` at its end), run the daily workflow with DRY_RUN=1, confirm the Build step shows "skipped", the upload (YouTube) never happens, and the artifact step runs without error, then remove the test change.
2. `NIGHTREEL_REQUIRE_SAME_RUN` with real `GITHUB_RUN_ID/ATTEMPT` values: run daily with DRY_RUN=1, open the Build log, look for "Plan receipt OK ... planned by run <id>". Then "Re-run all jobs" and confirm it passes with the new attempt number.
3. `build.yml`: push to `clips/**` within 20 h of a plan passes; after 20 h it stops with the PLAN CHECK message; Run workflow with `allow_old_plan` = the 12 characters from that message builds it (use DRY_RUN=1).
4. The committed plan (episode 65) has no receipt, so the first build after deployment will refuse it: run Plan (or daily) first. Expected, not a bug.
5. Repo variable DRY_RUN value (unknowable from here).

## 5. Remaining risks
- Plan younger than 20 h left by a failed Plan step can still be rebuilt (accepted residual; only Step B tombstone closes it).
- Receipt proves "made by Nightreel planning", not "a human approved it"; anyone with repo write access can forge a matching receipt.
- Hybrid `hybrids.json` still not committed by live workflows (out of scope).
- Retry waits add up to 60 s on a failing push; push conflicts on `plan/plan.json` fail the job by design (re-run).
- Tests cover Actions logic by extraction, not by GitHub itself.

Stopped after Step A. Awaiting your decision on: production integration, Step B.


## 6. Corrections after review (29 Dec 2026)
- Section 3 and 4 now state that "Build the Short" is skipped when the save step fails, while "Keep the video for download" (`if: always()`, `if-no-files-found: ignore`) still runs and is not claimed to be skipped.
- Code zip repackaged without any `../` paths; `tests_stepA.json` now at `evidence/stepA/tests_stepA.json`. No application code, workflow or test changed.

## 7. Later (30 Dec 2026)
Step B (tombstone) was implemented afterwards in the dev copy; see `STAGE3_D3_STEP_B_REPORT.md`. It edited `plan.yml` and `daily.yml` (ids plus one step) and one Step A test check. Nothing above was rewritten.


## 8. Baseline wording (corrected 30 Dec 2026)
Two different test sets must not be mixed up. (1) `baseline_tests.json` is the ORIGINAL baseline: **60 test files, 15 failing**. (2) The first full Stage 3 run (`stage3_impl/tests_full.json`) ran **77 test files** (the 60 plus 17 files added in Stage 2/3, two of them new in Stage 3: `test_hyb_boundary`, `test_pov_painted`), again with **15 failing**. Later full runs: Stage 3 follow-up 77 files, Step A 79 files, Step B 80 files, D-2 correction run 81 files. In every compared full run the same 15 files fail (the 15 that fail in the 60-file baseline) and no new failing file appeared. The 60-file JSON and the 77-file run are not the same test set; the 15 failing files are all among the 60.
Where section 3 above says "identical to ... the original baseline" it means: the same 15 failing files as in the 60-file `baseline_tests.json`; the 79-file Step A run is a larger file set.
