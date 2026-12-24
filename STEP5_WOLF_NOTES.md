# Step 5 — wolf pose-morph experiment (DEV ONLY, not for production)

Status: experiment finished, waiting for owner review. Nothing integrated. Lion / other creatures not touched.
I cannot watch video: everything below is judged from frames, frame sheets and numbers.

## What was built
- code/posemorph.py: ~32 landmarks per pose (walk, crouch, coil, jump, bite), limb bends/joints bent about their joints, paw pins (IK), part-based mesh warp (far legs, tail, torso+head, near legs).
- code/wolf_sequence.py: choreography walk -> crouch -> coil (7 px compress, tail lag, tremble) -> launch -> rise -> fall (parabola, 78 px) -> landing (11 px squash) -> bite -> recover -> walk.
- repo/toon.py: only added `NIGHTREEL_POSE_MORPH` (default OFF) and a list of transitions where morph is judged OK. `_pose_blend` (the old dissolve) is untouched; OFF output = step 4a. The morph is NOT yet wired into the live render path.
- repo/tests/test_wolf_transitions.py (new). Existing tests step1/2/3/3b/3c, aiscenes, hires: all PASS.
- Render: 223 frames at 30 fps, ~29 s warp (52 s total), peak ~990 MB.

## Paw sliding (planted paws) — out/measurements.json
- Model (where the skeleton puts the paw): max drift 0.0–0.44 px in every planted span.
- Rendered pixels (noisy because the paw outline changes shape): about 0.2–2.5 px; one span near launch (frames ~90–106, far hind paw) was ~6 px before and is NOT fully resolved.
- Old dissolve (same spans, estimated): up to 9.8 px (NH), 6.8 px (FF), 7 px (FH).
## Size / shape change
- Per-frame area and shape change in measurements.json (frames_new / frames_old). Walker-dissolve windows at start/end (frames ~10–27, ~195–205) are the old dissolve in both and should be ignored. Largest NEW area jump 5–7 %, OLD up to 9 %.

## Remaining visual defects (honest)
1. Launch (frames ~104–114, coil->jump): far legs show translucent flaps / folded strips. Here the morph looks WORSE than the dissolve on the legs (dissolve shows a ghost wolf, morph shows broken legs). Recommend keeping the dissolve for coil->jump.
2. Crouch->coil (frame ~84): far legs messy / multiple.
3. Tail: hard stepped cut at the tail in recover frames ~174–188 (tail picture swap). Better than before in frames 126–168 after widening the body mesh.
4. Small holes (~700 px of ~38000 per picture are still not covered), thin halos on leg strips, far-leg landmarks are estimates.
5. Walker<->pose dissolve at start/end is still the old dissolve (stride mismatch).
6. Landing sets all four pins at once; tail settle is a simple lag.
## Recommendation
Use morph only for walk>crouch, jump>bite, bite>walk (`POSE_MORPH_OK`); keep dissolve for crouch>coil and coil>jump until legs are fixed. Not ready for production.
