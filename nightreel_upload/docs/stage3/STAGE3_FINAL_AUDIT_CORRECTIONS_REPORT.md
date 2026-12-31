# Stage 3 final audit corrections (D-2, D-3, D-4) - 30 Dec 2026
Dev copy only. Nothing pushed, merged or deployed; no live GitHub check; production, Stage 2, `repo_base`, artwork, `build.yml`, `daily.yml`, `plan.yml`, `variety.py`, `toon.py` untouched. `STAGE3_COMBINED_FINAL_AUDIT.md` is unchanged (SHA-256 prefix ffc95b84e659, last written 06:47, before this work).

## 1. D-2 root cause and correction
**Path investigated.** `make_short.py` imports `variety` in a try/except (line ~136); on failure `VAR = None`. Two places then used `VAR is None` as "boundary on" without reading `NIGHTREEL_HYB_BOUNDARY`: `pick_idea` (`if VAR is None or VAR.hyb_boundary_on():` -> boundary branch -> `RuntimeError` -> "HYBRID SELECTION FAILED") and the `build_main` pair guard (`if VAR is None or not VAR.pair_allowed(...)`). The only reader of the switch lives in `variety.py`, so when that module was missing nothing could read it and the rollback could never work. Confirmed on the old code: with the switch at 0 and variety blocked, the pick and the build both still stopped (3 of the new tests fail there).
**Correction (`make_short.py`, +9/-2 lines).** New `hyb_boundary_enabled()`: if `VAR` is loaded it returns `VAR.hyb_boundary_on()` (still the single reader); only when `VAR is None` it reads `NIGHTREEL_HYB_BOUNDARY` directly (default ON). `pick_idea` uses it; the guard became `if hyb_boundary_enabled() and (VAR is None or not VAR.pair_allowed(...))`. Result: boundary on + no variety.py = fail closed exactly as before; switch 0 + no variety.py = legacy picker and no pair guard. No new try/except, approved-pair rules and `pair_allowed` unchanged, freshness/receipt/tombstone/override untouched, no dependency on `NIGHTREEL_PLAN_FRESHNESS`.
**Limit (stated, not widened):** other `VAR.` uses in folklore/nature code (e.g. `FOLK_ANIMALS_EXT`) were already unguarded when variety.py is missing; they are not on the hybrid path and I did not touch them.
**Test edited:** `tests/test_hyb_boundary.py` had the property "make_short.py never reads the variable itself" (the D1 single-reader rule). It now says: read exactly once, inside `hyb_boundary_enabled`, and only when `VAR` is None. The D1 guarantee (two live readers can never disagree) still holds because the direct read is used only when variety.py is not loaded.

## 2. Focused tests - `tests/test_d2_variety_unavailable.py`: 21 PASS, 0 FAIL
Each case runs in a fresh process with `sys.modules['variety']=None`: default -> pick stops with HYBRID SELECTION FAILED and hybrid build stops at the pair guard; switch values "", "1", "yes", "true" count as ON; switch 0 -> legacy picker returns a pair and the build gets past the guard; switch 0 does not turn freshness off (I1 still refuses a plan without receipt); `PLAN_FRESHNESS=0` does not turn the boundary or the guard off; with variety present: unapproved pair refused, switch 0 turns the guard off, helper agrees with `variety.hyb_boundary_on()` for unset/0/1/empty, approved pair allowed and unknown pair refused; source checks (no try/except in helper, one direct read, both uses go through it, freshness switch reader unchanged). `test_hyb_boundary` (27 PASS) and `test_plan_freshness` (66), `test_stale_plan_guard` (34), `test_tombstone` (93) all still pass inside the full run.

## 3. Full regression (81 files = 80 Step B + 1 new)
Failing files: 15, identical to Step B and to the 15 failing in the 60-file `baseline_tests.json`; no new failing file, none fixed, every baseline file keeps its return code, per-file PASS/FAIL counts identical for all 80 earlier files. PASS lines 1,070 -> 1,091 (+21), FAIL lines 18 -> 18. Peak memory 2,071 MB (unchanged). Summary `evidence/d2fix/tests_d2fix.json`. Limitations: tests ran on the 2-core sandbox (the D-2 and hyb_boundary tests are slow when run alongside the suite); `repo/refs/profiles.json` is rewritten by a test with identical content (equal to Stage 2); GitHub-only behaviour is still unverified (see the Step A/B reports).

## 4. D-3 / D-4 documentation
- `STAGE3_CLOSURE_REPORT.md` (both copies, still identical): section 11.4 now has a status history (original proposal, completed Step A/B implementation, current accepted status, original sentence kept and marked superseded); section 4 has the baseline wording note.
- `STAGE3_D3_STEP_A_REPORT.md`: status note under the title, test-count pointer, new section 8 baseline wording. `STAGE3_D3_STEP_B_REPORT.md`: new section 6 (baseline wording, status, D-2). `NIGHTREEL_HANDOFF.md`: appended section (status, D-2 root cause/fix, baseline wording).
- Baseline wording used everywhere: `baseline_tests.json` = 60 files, 15 failing; first Stage 3 full run = 77 files; then 77 / 79 / 80 / 81; the same 15 fail in every compared run; the two sets are not the same.

## 5. Changed files and SHA-256 (before -> after)
| file | before | after |
|---|---|---|
| repo/make_short.py | 7455717563030e4437278794cebe0160effde2b4d74521e238524d985a89378d | 2d6c071441959cce17f21734ada408bd34b9798907163c71da8d6e3dbe944120 |
| repo/tests/test_hyb_boundary.py | 89ab9d6660ad782bad7d42a96ee9d46480ef1fa1ed4964ba1301c0176e6f3605 | 4be736e04ed4003fff13b06f92a9d659410fec334bede39215f3ea76f90cbc95 |
| repo/tests/test_d2_variety_unavailable.py (new) | - | 25be0c5be32951757ca1888542f68ede9cd2da2f6867abd03918095d9464db89 |
| repo/NIGHTREEL_HANDOFF.md (append) | e7f5661d768d2a48f70db01b8b7aa136447a7a02039a751fcf5ea63c35615990 | 264884f4ca03765884663df2ee7698d1b5d5340a2f00eb68174b0a189f677f72 |
| repo/STAGE3_CLOSURE_REPORT.md = stage3_planning/STAGE3_CLOSURE_REPORT.md | 5b398d97c6aa0908ce399c2687f4d958a24d89cbfaab409e090a52dfd1fc507a | 8debcd30929b5f6102b091572b483323f29253bcf3385d19854948ae7f854b7a |
| stage3_planning/STAGE3_D3_STEP_A_REPORT.md | 900cf734d4480521c13c141e69dc877303a9861d7e0c88cd4b4945b23011caac | 4f13ff40c7c5ce6c80313871867102b1bc082d89147195aed8bccdf0a1544b8d |
| stage3_planning/STAGE3_D3_STEP_B_REPORT.md | 22938a8f333e7e60baac5293fbc5b0df97e1a480479304b75eab23a8c6cea26f | a53c9caf4877254d7fb7e71104e090112cb2609d11a6ad3bf01f54501f6ef2ca |
| stage3_planning/STAGE3_FINAL_AUDIT_CORRECTIONS_REPORT.md (this report, new) | - | not self-hashed |
Unchanged (12-char): variety.py b9631e95d9ee, toon.py 65898127ddde, build.yml 4b990f01aff4, daily.yml 0b00cb5c4cc7, plan.yml b3c62cd18e62, test_plan_freshness 24f5f8bdbcbf, test_stale_plan_guard cfd075eba638, test_tombstone c77a100483cf, test_stage2_variety 03502df8404b. Originals: stage2 toon/make_short/variety bd417af709cf/8be2639b3c7b/4508c0ef815c; repo_base 835797c7cf63/f506eb3bf986. Snapshot before the work: `stage3_impl/snapshots/before_d2fix/`. Diffs: `evidence/d2fix/*.diff`.

## 6. Risk summary
- D-2 closed for the hybrid path. Remaining from the audit: D-1 (override + story shortening + safe-mode retry refuses the child, fail-safe), concurrency race on tombstones, `cancelled` jobs leave no tombstone, receipt forgeable by someone with write access - unchanged because not approved here.
- With the switch at 0 and variety.py missing, the legacy picker needs no variety data, but nature/folklore code that calls `VAR` would still fail; out of scope.
- All GitHub-Actions-only behaviour remains unverified.
Stopped. Waiting for owner approval before any production-integration review.
