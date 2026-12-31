# Stage 3 D3 - Step B report (tombstone), 29-30 Dec 2026
Dev copy only (`stage3_impl/repo`). Nothing pushed or merged; production, Stage 2, `repo_base`, artwork, `toon.py`, `build.yml`, `variety.py` untouched in Step B. Step A protections and the 20 h limit unchanged. No production integration started. Step A report remains `STAGE3_D3_STEP_A_REPORT.md`.

## 1. Implementation summary
- **Tombstone** `plan/plan_failed.json`: `{schema 1, invalidates_plan_sha256, failed_utc, run_id, failed_step: plan|save}`. The hash is of the plan currently on the REMOTE branch.
- **Workflow step** "Record that planning failed (best effort)", id `tombstone`, in `daily.yml` and `plan.yml` (placed after the save step; the plan and save steps received ids `plan`/`save`, nothing else in existing steps changed). Condition `failure() && (steps.plan.outcome == 'failure' || steps.save.outcome == 'failure')`, `continue-on-error: true`, `FAILED_STEP` from `steps.plan.outcome`. Script: `git fetch origin`, `git reset --hard origin/<branch>` (drops partly staged plans and unpushed local commits), hash `plan/plan.json` of that remote state, write the tombstone, `git add plan/plan_failed.json` only, commit, up to 3 x (`pull --rebase` + `push`), otherwise a warning that the 20 h limit remains. Always `exit 0`. Handles unreachable remote and no published plan (exit 0, no commit).
- **Build rule F2** in `plan_receipt_check`: a valid tombstone whose hash equals the current plan's hash refuses the build. Different hash -> ignored. Damaged tombstone -> ignored and logged.
- **Override reading (please confirm):** the 12-character plan-specific override bypasses the freshness group for that exact plan, i.e. F2 (new) and F1 (as accepted in Step A). It never bypasses I1-I6 (receipt, hash, key in history, same run). I read "may bypass the tombstone check only" as "among the checks, only freshness ones", to keep Step A's accepted behaviour; if you want the override to bypass F2 but NOT F1, say so (small change).
- **Rollback:** `NIGHTREEL_PLAN_FRESHNESS=0` disables receipts, F1 and F2; `NIGHTREEL_HYB_BOUNDARY=0` independent (tested both ways). The workflow step has no switch: restore `daily.yml`/`plan.yml` from `snapshots/before_stepB` (a leftover tombstone is harmless).

## 2. Changed files in Step B (before -> after, first 12 of SHA-256)
| file | before | after |
|---|---|---|
| make_short.py | 7069c1a61802 | 745571756303 |
| .github/workflows/daily.yml | 15cae939e2e7 | 0b00cb5c4cc7 |
| .github/workflows/plan.yml | 16b2512383e2 | b3c62cd18e62 |
| NIGHTREEL_HANDOFF.md (append) | ea362d349875 | e7f5661d768d |
| tests/test_stale_plan_guard.py (one Step A check updated, see below) | 79dbe0871213 | cfd075eba638 |
| tests/test_tombstone.py (new) | - | c77a100483cf |
Unchanged: variety.py b9631e95d9ee, build.yml 4b990f01aff4, test_plan_freshness.py 24f5f8bdbcbf. The one edited Step A check (T32 "plan.yml untouched") had to change because Step B is approved to edit plan.yml; it now asserts that every pre-existing plan.yml step is identical apart from the added ids. Originals verified: stage2 toon/make_short/variety bd417af709cf/8be2639b3c7b/4508c0ef815c; repo_base 835797c7cf63/f506eb3bf986; v1/v2 shortlist md5 a797502dad12/c9a1a860261b; `toon.py` last modified 28 Dec. `diff -rq stage2/repo repo` lists only the earlier approved Stage 3 files plus these (and the known `work/t_pace.wav` test by-product). Diffs: `evidence/stepB/*.diff`.

## 3. Locally verified (test logs in `evidence/stepB/`)
`tests/test_tombstone.py`: 93 PASS, 0 FAIL. It runs the real step text from both workflows in scratch git repos with a bare remote.
- **T18** failed planning -> tombstone with the remote plan's hash, only `plan/plan_failed.json` in the commit, remote plan/receipt/history unchanged, the half-written local plan discarded (both workflows).
- **T19** partly staged plan + a local commit whose push failed -> reset to remote; partial plan, history and receipt never published; local copy clean.
- **T20** push rejected 3 times -> step exits 0, warning printed, remote unchanged; a 25 h plan is still refused by F1; a 2 h plan is still allowed (documented residual).
- **T21** a later plan with a different hash is not blocked while the old tombstone file is present.
- **T22** the condition is false for "only the build failed", "everything ok", "failure before planning"; true for plan failure and save failure (evaluated for both workflows); the build code only reads the tombstone.
- **T23** matching tombstone blocks; the correct 12-char override permits; "1", "true", wrong ids refused; the override cannot bypass I1 (no receipt), I3 (edited plan), I5 (not in history), I6 (other run). Old plan with tombstone reports F1 and F2; one override covers both. Damaged tombstones ignored.
- **T24** both YAML files parse; ids unique; order plan < save < tombstone; continue-on-error; expressions; script stages only the tombstone and never the plan directory; every pre-existing step unchanged; Step A retry/`exit 1`/REQUIRE_SAME_RUN intact; build.yml untouched; Build step has no `if`.
- **Extras:** remote moved on meanwhile (tombstone rebased and published); remote unreachable (exit 0, warning); no published plan (exit 0, no tombstone); switches independent.
- `test_plan_freshness.py` 66 PASS and `test_stale_plan_guard.py` 34 PASS (one check rewritten) still pass.

**Full suite:** 80 files (79 accepted Step A baseline + test_tombstone). 15 failing files, the identical 15 as in the original baseline and Step A (test_cutaways, test_noneret, test_pace, test_prebackdrop, test_quality, test_voice at root; tests/test_budget, test_cutaways, test_physics, test_quality, test_river, test_scene_memory, test_skin, test_vista, test_voice). No new failures, nothing fixed. PASS lines 977 -> 1070 (+93 new, no changed counts in other files), FAIL lines 18 -> 18. Peak memory 2,071 MB (Step A 2,062). Summary `evidence/stepB/tests_stepB.json`.

## 4. NOT verified - needs a real GitHub Actions run
1. That the `tombstone` step is actually evaluated and runs after a failed `plan` or `save` step, and is skipped when only the build fails (the expression was checked by a local re-evaluation and a standard syntax review, not by GitHub).
2. That `GITHUB_TOKEN` (permissions contents: write) can push the tombstone, and that `GITHUB_REF_NAME` is the branch.
3. That the tombstone step still runs when the job was cancelled by the 40/10 min timeout (probably not; then the 20 h limit protects).
4. Step A items still open: Build step skipped after a failed save; artifact step runs; same-run check with real run ids; `allow_old_plan` input.
**Manual procedure (in a scratch copy or with DRY_RUN=1):** (a) temporarily make the plan step fail (e.g. set `GEMINI_API_KEY` secret wrongly or add `exit 1`), run Plan only: expect the tombstone step green, a commit "Plan attempt failed..." on the branch with `plan/plan_failed.json` naming the hash of the plan that was there; then run Build only (`build.yml` manual): expect "PLAN CHECK FAILED ... F2" and the 12-character id; (b) run the daily workflow normally: expect the tombstone step "skipped" and a successful new plan not blocked; (c) make only the build fail (DRY_RUN=1 plus a bad key): expect the tombstone step skipped and no `plan_failed.json` commit. Remove the temporary breakage afterwards.

## 5. Remaining risks
- A tombstone and a failed push usually fail together, so F2 mainly helps manual `plan.yml` failures and plan-step failures with a working push; F1 (20 h) stays the backstop. A plan under 20 h old with no tombstone can still be rebuilt (documented residual).
- The tombstone invalidates the plan that is on the remote at failure time even if that plan was legitimately built earlier the same day; it can then only be rebuilt with the override (intended).
- One extra bot commit per failed planning run.
- The old `plan_failed.json` stays in the repo until the next tombstone (harmless, hash-specific).
- The override-reading question in section 1.

Stopped after Step B. Waiting for your review; no production integration started.


## 6. Later corrections (30 Dec 2026)
- **Baseline wording:** Two different test sets must not be mixed up. (1) `baseline_tests.json` is the ORIGINAL baseline: **60 test files, 15 failing**. (2) The first full Stage 3 run (`stage3_impl/tests_full.json`) ran **77 test files** (the 60 plus 17 files added in Stage 2/3, two of them new in Stage 3: `test_hyb_boundary`, `test_pov_painted`), again with **15 failing**. Later full runs: Stage 3 follow-up 77 files, Step A 79 files, Step B 80 files, D-2 correction run 81 files. In every compared full run the same 15 files fail (the 15 that fail in the 60-file baseline) and no new failing file appeared. The 60-file JSON and the 77-file run are not the same test set; the 15 failing files are all among the 60. The 80-file Step B run above is a larger set than the 60-file baseline.
- **Status:** Step B was audited (`STAGE3_COMBINED_FINAL_AUDIT.md`, PASS WITH RISKS). Audit item D-2 (hybrid rollback when `variety.py` cannot be imported) was corrected afterwards in `make_short.py`; Step B logic (tombstone, F2, override semantics, workflow steps) was not changed. Still dev copy only; production integration awaits separate approval.
