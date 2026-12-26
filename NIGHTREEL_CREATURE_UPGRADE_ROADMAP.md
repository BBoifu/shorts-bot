# NIGHTREEL CREATURE UPGRADE — ROADMAP (8 stages) and safest Stage-2 order

Stage 1 (this audit) is read-only and complete when you approve. Nothing below starts without your approval of each stage.

## Standing constraints for every stage
Dev copy only; production only with your explicit per-step approval; small patches each with an on/off switch and rollback; before/after frames and MP4 at 30 fps; run the whole test suite one by one and compare with the 9 known baseline failures; never delete earlier work; do not touch the wolf gallop project; no secrets in files.

## Which baseline do we build on? (decision needed)
Production `85b272be` (`repo_base`) vs the dev Stage-2 tree (`stage2/repo`, accepted by you for selection/story/history work; contains hyb2 loading, nature formats gated off, dino stars, quill porcupine, 13 places). Recommendation: build on `stage2/repo` and re-run this audit's four probe scripts there at the start of Stage 2 (cheap) so the map above is checked against that code.

## Stage 2 — Painted artwork integration
Replace procedural creatures where suitable painted art exists (the REPLACE rows) and register the unreachable art (Table 2). No new animation.
**Safest implementation order** (each step is one small patch behind a switch, with before/after frames):
1. **Safety net first:** render a fixed set of *before* frames (one per affected scene type: valley, erupt, clash, reign, habitat, quake, duel, rival, hunt-with-prey) from the unmodified code, and add a new test that lists every `*sprites.py` and reports reachable/unreachable (it would have caught `hyb2`). Zero behaviour change.
2. **Registration only:** make `hyb2` loadable (dev already has the 6-line path change). Verify `painted_pairs()` returns 9; no scene code changes. Risk: the hybrid series starts rotating 9 pairs; check `pick_idea` history keys and `hybrids.json`.
3. **Rivals -> `pure_spec` for lion, crocodile, bear, wolf, rhino, tiger** (one function, `make_short.py` 7276; one switch). Check head/jaw anchors in `rival_scene` against `sprite_head_anchor`.
4. **Prey deer** (`prey_spec` 2529): swap the recoloured wolf for `deer`. Check that deer frames (376x450) are not scaled up too far.
5. **Dinosaur stand-ins** (the largest change, affects 7+ prehistoric scene functions): add painted spec factories `rex_spec/trike_spec/sauro_spec` returning `animal_spec('trex'|'triceratops'|'brachiosaurus')` when a switch is on. Do one scene function at a time (valley first: most frequent), compare frames, then the rest. Re-validate `HEAD_AT`-based camera pushes and biting/roar positions (they use the kind table).
6. **Folk `theropod` body** -> painted `trex#dark` only when the design has no cracks; keep the code body otherwise (PARTIAL).
7. **River view**: decide per beat (INVESTIGATE) — likely no change.
8. **Selection changes last** (adding rhino/zebra/etc. as stars or `FOLK_ANIMALS`/`RIVAL_ANIMALS` entries). It changes story variety and costs Gemini prompt changes, so it comes after the visuals are proven.
9. Full-suite test, 7-creature + prehistoric contact sheets, one complete test episode per series, performance and peak-memory report.
Not in Stage 2: wolf gait tables (belongs to the gallop project), new art, animation changes.

## Stage 3 — Visual verification and creature coverage
Contact sheets for every creature in every scene function; automated checks (cropping/edge margin, floating feet, outline colour, scale vs. camera); coverage matrix creature x scene x pose; resolve the small-frame creatures (wolf, stegosaurus, brachiosaurus, deer). Dependency: Stage 2 integration. Risk: I cannot watch video; reviews rely on frame sheets and numbers, so the matrix needs your eyes for the final call.

## Stage 4 — Complete movement-reference library
Per-creature reference clips/pose lists, footfall patterns (gait tables incl. `wolf` once the gallop project allows), real-animal reference notes. Dependency: Stage 3 coverage list. Risk: needs reference footage; the sandbox cannot download from many sites — you may need to provide references.

## Stage 5 — Species-specific animation improvements
Better walk/run cycles, turns, eating/drinking, roars, tails, ears; 25-frame walks for the 9-frame creatures. Dependency: Stage 4 references; may require re-cut art (original sheets from the owner). Risk: the biggest quality and render-time risk; each species is its own mini-project; must follow your rules (realistic, nothing floating, detailed faces).

## Stage 6 — Environmental interaction
Footprints, dust, splash/wading, grass/water overlap, shadows on slopes, creatures passing behind foreground. Dependency: Stage 5 (feet contact points) and the foot-lock tables. Risk: render budget (the 40-minute GitHub run limit, ~10 min encodes already seen on a 2-core box).

## Stage 7 — Cinematic camera and scene quality
Camera moves per creature size/type, framing safeguards, close-ups with enough resolution. Dependency: Stages 3 and 5 (resolution and framing data). Risk: camera changes affect all series at once (universal upgrades rule), so every series needs regression frames.

## Stage 8 — Full production QA and integration
Full suite, one episode per series, performance/memory budget, manifest + SHA256 of delivered files, then production rollout in steps only with your approval. Dependency: all previous. Risk: production cannot be tested here (Gemini, TTS, upload blocked in the sandbox), so the first production run must be a DRY_RUN build.

## Cross-stage dependencies and risks
| Risk | Affects | Mitigation |
|---|---|---|
| Two `toon.py` layers and stale copies (`gait/`, `hyb2/`) | every code stage | edit only root `toon.py`; add a test that fails if a duplicate def changes behaviour |
| Name mismatch pattern (`theropod` vs `trex`) may exist elsewhere | Stage 2-3 | the reachability test from step 1 |
| Painted frames are small for several creatures | Stage 3, 7 | resolution check before enlarging any scene |
| Existing failing tests hide breakage | all | keep the baseline-failure list; compare, never ignore |
| Dev and production diverge (nature formats, variety) | Stage 2 | choose the baseline now; merge dev work deliberately |
| Wolf gallop project overlap (wolf GAIT, wolf in rivals) | Stage 2, 5 | do not change wolf art/gait; rivals only swap to the existing painted wolf if you approve |
| Render time | Stages 5-7 | measure every step; use the existing time-budget system |

## Open items I am reminding you about (from earlier work)
Review of gallop Stage 5 fix1; Phase 2C v3; re-send of the approved wolf walk; `DRY_RUN` variable still defaults to 1; first production run with the new code; whether the earlier GitHub file zips were uploaded; closing-hold patch full-build test; scorpion foot gap/tail glitch; production log issues (Gemini 503, `gemini-2.5-flash` fallback 404, TTS "Speech metadata not supported", story-too-long rebuild, emergency half-frame mode); handoff manifest/SHA256 not regenerated; the Stage-2 render-readiness results still await your approval.
