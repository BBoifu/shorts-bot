# Phase 2C v1 - skeleton + skinning (RECONSTRUCTION; original rig code was lost)
Baseline: ../nightreel_wolf25d_APPROVED_phase2B_baseline (read-only, SHA256_baseline.txt). Nothing there was changed.
Code: code/wolf_rig.py (joints, FK, weights, mesh, renderer), run_tests.py, weight_preview.py, make_underlay.py,
 make_rig_layers.py, separate_layers_v2c_tuftfix.py. Layers: layers/ (2B + fixes), layers_rig/ (what the rig renders).
Changes vs 2B: (1) 27 near-thigh fringe pixels returned from Fh to N; (2) hidden far-leg extension no longer leaves a 1px seam;
(3) U flank underlay added (behind N, inside N only, from real belly painting); (4) rig-time removal of 495 ghost specks (alpha<60) from N,
 77 opaque far-leg fringe pixels moved from N to Fh. Rest render differs from v2 only at those specks.
Skeleton: 19 bones + 2 driven assist bones (SC shoulder, HA hip, 0.45 x leg angle). Angles relative to parent, + = clockwise.
Known issues: gathered stress pose (T6b) tears at belly/foreleg junction; small notches at overlapping paws; far-fore top end flat when swung.
