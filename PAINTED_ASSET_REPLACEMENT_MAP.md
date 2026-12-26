# PAINTED ASSET REPLACEMENT MAP

Classes: **REPLACE** = suitable painted art exists (and works with the existing walk/pose engine); **PARTIAL** = some art, important parts missing; **KEEP PROCEDURAL** = no suitable painted art; **INVESTIGATE** = not enough evidence. Evidence = file:line in `repo_base` (production `85b272be`) or a measured result from running the real loaders (`audit1.json`, `audit2.json`).

Two different kinds of problem are mixed up in this task, so they are in two tables:
- **Table 1** = a creature that is drawn *procedurally* today.
- **Table 2** = painted art that is *unreachable* (not a replacement; it needs registering/selecting).

## Table 1 — creatures currently drawn procedurally

### 1A. Dinosaurs and prehistoric supporting cast
| Creature (spec / code) | Where it is drawn | Class | Painted candidate | Reason / evidence |
|---|---|---|---|---|
| `rex_spec()` T-rex (`toon.py` 2318, kind `theropod`) | `valley_scene` 7786, `erupt_scene` 7823, `clash_scene` 8140, `reign_scene` 8234, `habitat_scene` 14179, `duel_scene` 15419 (rival), fly-over target make_short 6584 | **REPLACE** | `trex` (9 walk frames 696x370, 8 poses incl. bite, roar, run, jump) | Painting exists and loads (`audit1.json`). The spec is named `theropod`, so `_sprite_set` returns None (`audit2.py`: `rex_spec -> is_painted False`). Roar/bite/run poses cover clash and chase beats. Risk: scene code positions heads/jaws by `HEAD_AT['theropod']` (2308) — painted creatures use `sprite_head_anchor` instead (2561), so anchors must be re-checked per scene. |
| `trike_spec()` Triceratops (2323, kind `ceratops`) | `valley_scene` (`trike_spec()` called at toon.py 7790) | **REPLACE** | `triceratops` (690x360, 10 poses; no bite) | Same name mismatch. No bite pose, but a plant-eater needs `defend/stomp/swat`, all present. |
| `sauro_spec()` sauropod (2327) | `valley_scene`, `erupt_scene` 7828, `habitat_scene` 14181, `quake_scene` 14207, fly-over target 6584 | **REPLACE** | `brachiosaurus` (370x276, 12 poses) | Brachiosaurus is a sauropod. Frame is small (370x276), so it needs the higher-res Stage-4 check before replacing at large size; works as a background herd member now. |
| Stegosaurus / Spinosaurus as supporting cast | none (no code body exists, no scene asks for them) | **n/a (add)** | `stegosaurus`, `spinosaurus` | Painted only; nothing procedural to replace. Candidate extras for herd/valley scenes (Stage 2 adds as optional). |
| River top-down Spinosaurus (`draw_spino_top` 18610, `_spino_canvas` 20185, `river_scene` 20671) | Folk `river` stories (`PRE_BODIES['river']`), 2 tracker episodes | **PARTIAL** | painted `spinosaurus` side view | The river scenes are a bird's-eye / swimming view with a bending body and bite/blood layers; the painting is a side-view walker with 8 poses and no swim frames. Replace only the side/profile shots (`rivside`, `rivgrab`, `rivfight`, `rivrip`); keep the top-down body. Needs INVESTIGATE of which river beats use a profile view. |
| Pterosaur `_ptero` (7744) | `valley_scene`, `erupt_scene`, `clash_scene`, `reign_scene`… | **KEEP PROCEDURAL** | none | No pterosaur art in repo (flying group has none painted). |
| Folk body `theropod` (6 of 50 stories) | `draw_theropod` 2306, `_sk_theropod` skeleton overlay | **PARTIAL** | `trex#dark` / `spinosaurus#dark` (red-eye dark filter `_dark_frames` 6694 already works for any painted name) | The painting gives body/legs/head; the monster identity features (glowing cracks, spines, eye count from `design`) are code layers (4152-4160) and would be lost or need overlay support. Painting is a real species, so some folk legends (a mutated T-rex) fit, others do not. Decide per `design`: use painted when `cracks` is false. |
| Folk body `dragon` (5 stories) | `draw_dragon`, `_sk_dragon` | **KEEP PROCEDURAL** | none | No dragon/wyvern/winged art. (Spinosaurus sail is not a dragon.) |

### 1B. Rivals and prey (support characters inside hybrid episodes)
| Creature | Where | Class | Candidate | Reason / evidence |
|---|---|---|---|---|
| Rival `lion`, `crocodile`, `bear`, `wolf` | `rival_scene` via `hybrid_spec_from(design_hybrid(_rv, …))` (make_short 7276) -> `kind chimera`, `hybrid` code body | **REPLACE** | `pure_spec(name)` painted (`lion`, `crocodile`, `bear`, `wolf`) | `RIVAL_ANIMALS` (835). Measured: `pure_spec('lion'|'crocodile'|'bear'|'wolf') -> is_painted True`. Poses `roar`, `bite`, `slash`, `swipe` exist. Rival must still look "rival-sized" (scale param). |
| Rival `rhino` | same | **REPLACE** | painted `rhino` (12 poses: charge, rear, stomp) | Painted rhino loads; needs a charge-capable rival scene (`mode`). |
| Rival `tiger` (matched by text, 7272) | same | **REPLACE** | painted `tiger` (7 poses; no slash) | `tiger` is accepted by the text matcher but drawn as a chimera. |
| Rival `gorilla`, `scorpion`, `eagle`, `snake`, `shark`, `dragon` | same | **KEEP PROCEDURAL** | none | No art for these. |
| Prey "deer-like" (`prey_spec` 2529) | hunt/chase/pounce scenes | **REPLACE** | painted `deer` (11 poses: flee, dodge, cower) | Currently a recoloured `wolf` painting (`animal_spec("wolf")`, colour ignored) although `deer` art exists. Deer 376x450 frames are small. |
| Prey owl / shark / lizard / hare / jelly | same | **KEEP PROCEDURAL** | none | No art. (`bat`/`owl` painted hybrid `nightstalker` is a monster, not a prey.) |

### 1C. Named animals in the hybrid series (`ANIMALS`, 32)
Painted already when used as a parent: bear, cheetah, crocodile, elephant, fox, lion, wolf (7). The other 25 are code-drawn:
| Animal | Class | Reason |
|---|---|---|
| polar bear | **PARTIAL** | `bear` painting exists; polar bear would need a recolour/proportion pass (no white-fur art). Current code `kind quad` white bear. Risk: a recoloured painting must not look like a different animal. |
| gorilla, camel, seal, turtle, gecko, lizard, chameleon, frog, axolotl | **KEEP PROCEDURAL** | no art in repo (quads/low crawlers; nearest painted animals are different species) |
| penguin, owl, eagle, bat, hummingbird, dragonfly | **KEEP PROCEDURAL** | flying/bird kinds: no bird art, no wing frames in any painted set (`_lion_layer` refuses `wings>0`, 7314) |
| shark, whale, octopus, jellyfish | **KEEP PROCEDURAL** | no swimming art; painted `cheetahjelly` is a hybrid, not a jellyfish |
| scorpion, spider, ant, crab | **KEEP PROCEDURAL** | no art. Painted hybrids that contain them (`dreadmane` scorpion, `bearcrab`, `elephantbeetle`) are one-off monsters, not general scorpions/crabs |
| snake | **KEEP PROCEDURAL** | no snake art; `wolfsnake` (locked) is a wolf-bodied hybrid |

### 1D. Procedural hybrids (every pair not painted)
| Item | Class | Reason |
|---|---|---|
| Generated chimeras `design_hybrid(a,b)` for the other ~490 pairs | **KEEP PROCEDURAL** | The whole point of the series is a new combination; 9 paintings exist. A painted-parts compositor is a new feature, not a replacement. Option for later: **INVESTIGATE** head/body transplant from painted parents (e.g. both parents painted). |
| Chimera used for lost-world "monster" creatures (`kind chimera`) | **KEEP PROCEDURAL** | same |

### 1E. Folklore body templates (code-drawn)
| Body | Stories | Class | Reason |
|---|---|---|---|
| beast (animal in the 7 mapped) | 5 painted already | done | `FOLK_MONSTERS` (4096) |
| beast (animal snake/owl/bat) | 1 snake beast; 19 of 57 stories use these animal words | **KEEP PROCEDURAL** | no art for snake/owl/bat; `babayaga`/`kitsune` are other animals |
| serpent | 6 | KEEP PROCEDURAL | no snake art |
| theropod | 6 | PARTIAL | see 1A |
| dragon | 5 | KEEP PROCEDURAL | no art |
| crawler | 4 | KEEP PROCEDURAL | multi-legged crawler; no painted spider/insect |
| swarm | 4 | KEEP PROCEDURAL | particle cloud |
| owlman | 3 | **INVESTIGATE** | human-shaped owl; `nightstalker` (wolf+owl) has an owl head but is a quadruped; no humanoid art |
| bloom, orb, tendril, hollow, djinn, wraith | 8 combined | KEEP PROCEDURAL | non-animal forms |
| arachnid | 2 | KEEP PROCEDURAL | no spider art |
| stalker (banned) | 4 old | KEEP PROCEDURAL | already redirected to `beast` (4092) |

## Table 2 — painted art that exists but cannot be reached (registration / selection work, not replacement)
| Asset | Problem | Evidence | Fix type (Stage 2) |
|---|---|---|---|
| 7 painted hybrids: cheetahjelly, bearcrab, tigermoth, wolfsnake, elephantbeetle, zebraeel, hyenavulture | walk modules live in `hyb2/`; import path is repo root only | `audit1.json`: `walk_hyb2=1, loads=0`; no `hyb2` in `make_short.py`/`toon.py`; dev copy adds the path at `stage2/repo/toon.py:14` | add `hyb2` to the loader path (or move files) — **REGISTER**; then `painted_pair()` will rotate 9 pairs |
| Painted ordinary animals never selected: rhino, porcupine, zebra, deer, tiger, leopard, panther, hyena, alligator | not in any pool (`ANIMALS`, `FOLK_ANIMALS`, `RIVAL_ANIMALS`, prey) | grep + `audit2.json` | **SELECT** (add as stars/support/rivals); dev Stage 2 did rhino/porcupine as Wildlife stars only |
| Painted dinosaurs trex, spinosaurus, triceratops, stegosaurus, brachiosaurus | no code produces those names | grep `main_dinosaur` = schema only; `rex_spec` named `theropod` | **REPLACE** (1A) + **SELECT** |
| `FOLK_MONSTERS['hyena']`, `['deer']` | animal words not in `FOLK_ANIMALS`, so dead entries | make_short 3805 vs toon 4096 | **SELECT** (add words) or drop the dead entries |
| `babayaga` poses | pose file missing | `audit1.json: pose_root=0` | **ASSET** (see missing report) |
| `wolf` GAIT/FEET | no foot-lock data | `toon.GAIT` has no `wolf` | owned by the **wolf gallop project — do not touch in this programme**; report only |
| `lionsprites.py` (4 frames) | unused old set | `lion` aliases to `lionwalk` (toon 6801); no import of `lionsprites` | none; leave (never delete earlier work) |

## Summary counts
- Procedural representations audited: 3 dinosaur specs + 1 river view + 1 pterosaur + 2 folk bodies with a painted option + 8 rival names + 5 prey types + 25 code-drawn named animals + 14 folk bodies + generated chimeras.
- **REPLACE: 8 table rows** (T-rex, Triceratops, sauropod; rival lion/crocodile/bear/wolf as one row; rival rhino; rival tiger; deer prey; plus the registration items in Table 2), **PARTIAL: 3** (river-view Spinosaurus, folk theropod body, polar bear), **INVESTIGATE: 2** (owlman, painted-parent chimera transplant, plus which river beats use a profile view), **KEEP PROCEDURAL: all other entries** (flying, swimming, insects/arachnids, snakes, most folk bodies, generated chimeras).
