# Phase 2C v3 notes (reconstruction)
Changes vs v2 (v2 frozen in phase2C_v2_CHECKPOINT): Laplacian smoothing of near-body skin weights (SMOOTH_N=8) fixes thigh-top sawtooth; per-pixel limb/body compositing groups; body drawn fully underneath limbs (no hairline seams). Rig, layers, rest pose unchanged.
Added: T8 combined test, 33-frame transition sequence (rest>gathered>extended>landing>rest), close-up sheets, metrics.
Known: transition keys have no ground contacts, so paw sliding is only measured as paw speed/acceleration. Layer order held constant ('fore in front').
