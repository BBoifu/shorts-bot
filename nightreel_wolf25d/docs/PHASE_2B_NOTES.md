# Phase 2B - layer separation (source: art_clean/wolf_run_clean_v2.png, approved)
Layers: N (near body incl. near legs/head/neck/tail), Fh (far hind), Ff (far fore) + hidden extensions under N.
Polygons: layers/masks/polygons.json. Script: code/separate_layers.py, code/preview_2b.py.
Check: assembled == v2 exactly (premultiplied max diff 0). Extension pixels are hidden under N (reconstruction, small: 307 / 111 px).
No underlay U layer yet (decide in 2C only if gathered pose exposes the flank). No skeleton built.
