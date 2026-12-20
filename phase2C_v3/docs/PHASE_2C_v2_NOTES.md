# Phase 2C v2 - gathered-phase fixes (starts from phase2C_v1; Phase 2B baseline untouched)
Root causes found by bisecting T6b (one bone group at a time):
1. Transparent edge texels of one limb erased painted pixels of another limb where they overlapped (winner-take-all raster) -> square notches at paws.
   Fix: triangles are drawn in groups (folded, body, near hind, near fore, far legs) and alpha-composited; limb order selectable per pose ('front').
2. Leg weights leaked into belly/flank and rump above the hip -> belly pulled, flat 'flap' at thigh top.
   Fix: per-leg zone gates (zone polygons + 26px smooth falloff); hind zone starts below the hip.
3. Chest/brisket artwork missing behind the shoulder when the arm swings back -> exposed gap. Fix: small rounded brisket underlay (inside U layer).
4. Far-fore leg had a flat/spiky top. Fix: rounded cap extruded from the leg's own top rows, hidden under N.
Rig-time cleanup: 495 faint stray pixels (alpha<60, all outside the outline) not rendered; v2 art untouched; one opaque outline pixel restored.
Underlay is hidden at rest (max diff 0) and follows torso bones only.
Remaining: stress pose thigh top still slightly flat; far-fore cap has a pale extrusion strip (hidden); poses are test poses, not the approved gallop poses.
