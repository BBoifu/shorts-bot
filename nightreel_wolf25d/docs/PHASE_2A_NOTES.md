# Phase 2A - cleaned artwork (v1) - RECONSTRUCTION, not the lost file
- Source (never modified): original_art/wolf_run.png (396x221, from wolfposessprites.py in repo BBoifu/shorts-bot @85b272b).
- Output: art_clean/wolf_run_clean_v1.png ; code: code/clean_art.py (backup code/clean_art_v1.py).
- Method: remove only "exterior" light pixels: reachable from the background within 3 steps without crossing a dark outline pixel, lighter than the outline, with a dark outline pixel within 2 px behind them; plus isolated bright specks (>=5/8 empty neighbours). The dark outline, the pale rim highlight inside it, fur and all colours are untouched.
- Checks: 1737 px changed (all alpha -> 0); 0 changed deeper than 3 px from the edge; 0 RGB values changed on kept pixels; area 36808 -> ~35.5k px.
- Status: waiting for owner approval before Phase 2B (layer separation).

## v2 (targeted second pass, 2026-12-19)  - owner asked for a final check of remaining pale pixels
- art_clean/wolf_run_clean_v2.png = v1 + code/clean_art_v2.py (backup clean_art_v2_backup.py). v1 and the original are untouched.
- Rule: exterior pixel (reachable from background in <=2 steps without crossing a dark outline pixel, L<65), a dark outline pixel right behind it, and luma >= 92 (clearly pale). 425 pixels made transparent.
- Audit: 0 dark outline px removed, 0 changed deeper than 2 px from the v1 edge, 0 RGB values changed, inner pale rim highlight untouched (it lies behind the outline).
- Rejected: an aggressive variant (also removing mid-tone 65-92 pixels, 968 px) - it left stair-stepped edges on light backgrounds. Kept as art_clean/wolf_run_clean_v2_aggressive_rejected.png for reference only.
- Status: artwork frozen; waiting for owner approval of v1 or v2 before Phase 2B.
