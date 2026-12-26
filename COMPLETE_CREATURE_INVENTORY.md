# COMPLETE CREATURE INVENTORY — NightReel (Stage 1 audit, read-only)

Baseline audited: `/mnt/user-data/outputs/nightreel_dev/repo_base` (= production commit `85b272be`, "New plan"). Nothing was modified; all probing ran on a scratch copy. Stage-2/render-readiness dev work is noted where it differs, but it is **not** the baseline.

How the data was gathered: file listing of the repo, then `import toon` on a scratch copy and calling the real loaders (`_sprite_set`, `_pose_set`, `animal_spec`, `pure_spec`, `folk_creature`, `rex_spec`…) for every name (scripts: `audit1.py`, `audit2.py`, output `audit1.json`, `audit2.json`, kept in the session scratchpad), then reading `history.json` (161 lines: 65 hybrid stories, 57 folklore stories, 9 trackers, 30 scene-memory lines). **Nothing here was rendered or watched.**

## 0. Totals

| Group | Count | Painted | Code-drawn |
|---|---|---|---|
| Ordinary animals with painted walk sprite + poses | 16 (alligator, bear, cheetah, crocodile, deer, elephant, fox, hyena, leopard, lion, panther, porcupine, rhino, tiger, wolf, zebra) | 16 | |
| Dinosaurs with painted art | 5 (trex, spinosaurus, triceratops, stegosaurus, brachiosaurus) | 5 | 3 generic code-drawn dinosaur kinds (theropod, ceratops, sauropod) + pterosaur + dragon |
| Painted hybrids | 9 (2 reachable in production, 7 locked in `hyb2/`) | 9 | every other pair is a generated chimera (`design_hybrid`, kind `chimera`) |
| Painted folklore monsters | 7 (ammit, babayaga, blackshuck, chupacabra, kitsune, nuckelavee, wendigo) | 7 | 14 body templates |
| Code-drawn named animals (`ANIMALS` in `make_short.py` 100-106) | 32, of which 7 also have paintings (bear, cheetah, crocodile, elephant, fox, lion, wolf) | 7 | 25 |
| Walking-sprite modules at repo root | 31 files (30 painted creatures + the `lionwalk` alias; `sheet_to_sprites.py` is a tool, not art); **36** pose modules (babayaga and lionwalk have none; the 7 hyb2 hybrids have poses at the root but no walk file there) | | |
| Total sprite module size | 75.9 MB of base64 (`*sprites.py`) | | |

**Important fact about the source artwork:** the original painted sheets (PNG) are **not in the repo**. Each creature exists only as base64 PNG frames inside `<name>sprites.py` (walk) and `<name>posessprites.py` (poses). The only sheet image in the repo is `hyb2/hybrid2_sheet.png`. Re-cutting or re-painting needs the owner's original sheets (`SHEET_PROMPT.txt`, `HYBRID_SHEET_PROMPT.txt`, `FOLKLORE_SHEET_PROMPT.txt` describe how they were made). The wolf 2.5D project art lives in the separate `nightreel_wolf25d*` folders (off-limits).

Column notes: **Walking sprite** = frames loaded by the real loader and size of frame 0. **Loader/production connection** for all painted creatures: loaded by `toon._sprite_set(name)` -> `importlib.import_module(name+'sprites')`; drawn by `_lion_paste` (`toon.py` 2488) / `_lion_layer` (7314); GAIT/FEET/FOOT_W in `toon.py` 6897-6899; poses by `_pose_set`/`_pose_pick`. Individual exceptions are given in the problems column.

## 1. Ordinary animals — painted (reachable in production only if marked)

| Creature | Category | Source artwork (base64 module) | Walking sprite | Action poses | Other assets / render method | Main character? | In production episodes? (history.json, 161 lines) | Missing / problems |
|---|---|---|---|---|---|---|---|---|
| lion | Ordinary animal | `lionwalksprites.py` (alias; `lionsprites.py` is old/unused); poses `lionposessprites.py` | 25 frames 660x451px | 8: bite, coil, crouch, jump, roar, run, slash | `lionwalk` alias = 25-frame walk; `lionrig.py`; `lionsprites.py` is an older 4-frame set that nothing imports (the `lion` alias maps to `lionwalksprites`, toon.py 6801) | Yes (already used) | Parent in 9 hybrid episodes; folk map (ammit, blackshuck); dreadmane parent (3 eps) | None big; second walk set (`lionsprites.py`, 9 frames) is the old one |
| wolf | Ordinary animal | `wolfsprites.py`; poses `wolfposessprites.py` | 9 frames 355x219px | 8: bite, coil, crouch, jump, roar, run, slash | Wolf gallop project is separate (`nightreel_wolf25d`) | Yes | Parent in 10 hybrid eps; 14 folk stories (animal word); nightstalker parent (4 eps) | **No `GAIT`/`FEET`/`FOOT_W` entry** (checked `toon.GAIT`): walk plays with the generic ground speed, not foot-locked. Smallest walk frames of any quad (355x219) -> soft when scaled to 1000 px wide |
| cheetah | Ordinary animal | `cheetahsprites.py`; poses `cheetahposessprites.py` | 9 frames 690x374px | 10: bite, charge, coil, crouch, gallop, jump, run, slash, swipe | `gallop` pose is cheetah-only | Yes | Parent in 4 hybrid eps; folk map (chupacabra, ammit) but 0 folk stories | None found |
| crocodile | Ordinary animal (swimming/crawling) | `crocodilesprites.py`; poses `crocodileposessprites.py` | 9 frames 688x156px | 9: bite, coil, crouch, jump, roar, run, slash, swat | `alligator` is a separate painted set | Yes | Parent in 10 hybrid eps; folk animal word in 15 stories (only 3 `beast` bodies get the painting) | Frame 688x156 (very wide, low): no swim/water pose; no submerge assets |
| elephant | Ordinary animal | `elephantsprites.py`; poses `elephantposessprites.py` | 9 frames 564x378px | 10: charge, coil, defend, rear, roar, run, slash, stomp, swat |  | Yes | Parent in 3 hybrid eps | None found |
| fox | Ordinary animal | `foxsprites.py`; poses `foxposessprites.py` | 9 frames 670x356px | 8: bite, coil, crouch, defend, dodge, jump, run |  | Yes | Parent in 2 hybrid eps; 2 folk stories | Pose set has no roar/slash |
| bear | Ordinary animal | `bearsprites.py`; poses `bearposessprites.py` | 9 frames 612x378px | 10: bite, charge, coil, crouch, jump, roar, run, slash, swipe |  | Yes (folk) | 0 hybrid episodes use plain `bear` (list has `polar bear` which has no art); 3 folk stories (1 beast) | `polar bear` has no painting (could reuse `bear` recoloured -> PARTIAL) |
| rhino | Ordinary animal | `rhinosprites.py`; poses `rhinoposessprites.py` | 9 frames 597x381px | 12: charge, coil, cower, crouch, defend, rear, roar, run, slash, stomp, swat |  | Yes - **but unreachable** | 0. Not in `ANIMALS`, `FOLK_ANIMALS` or any story list; only `RIVAL_ANIMALS` names it, and rivals are drawn as chimeras | **Orphan:** no selection path in production |
| porcupine | Ordinary animal | `porcupinesprites.py`; poses `porcupineposessprites.py` | 9 frames 636x420px | 10: coil, cower, crouch, defend, flee, run, slash, stomp, swat |  | Yes - **unreachable** | 0 | Orphan; its quills read poorly against some backgrounds (fixed only in the dev copy, not production) |
| zebra | Ordinary animal | `zebrasprites.py`; poses `zebraposessprites.py` | 9 frames 572x444px | 12: coil, cower, crouch, defend, dodge, flee, jump, rear, run, slash, swat | Parent of painted hybrid `zebraeel` | Yes - **unreachable** | 0 (PARENT_ALIAS maps hybrid parent `zebra`->bull) | Orphan |
| deer | Ordinary animal | `deersprites.py`; poses `deerposessprites.py` | 9 frames 376x450px | 11: coil, cower, crouch, defend, dodge, flee, jump, run, slash, swat |  | Yes - **unreachable** | 0 (`FOLK_MONSTERS['deer']` exists but `deer` is not in `FOLK_ANIMALS`) | Orphan; walk frames 376x450 are small |
| tiger | Ordinary animal | `tigersprites.py`; poses `tigerposessprites.py` | 9 frames 692x402px | 7: bite, coil, crouch, jump, roar, run | Parent of `tigermoth` | Yes - **unreachable** | 0 (tiger is only named by `RIVAL`/`_named` text match; drawn as chimera) | Orphan |
| leopard | Ordinary animal | `leopardsprites.py`; poses `leopardposessprites.py` | 9 frames 686x398px | 10: bite, charge, coil, crouch, jump, roar, run, slash, swipe |  | Yes - **unreachable** | 0 | Orphan |
| panther | Ordinary animal | `panthersprites.py`; poses `pantherposessprites.py` | 9 frames 632x408px | 10: bite, charge, coil, crouch, jump, roar, run, slash, swipe |  | Yes - **unreachable** | 0 | Orphan |
| hyena | Ordinary animal | `hyenasprites.py`; poses `hyenaposessprites.py` | 9 frames 674x438px | 7: bite, charge, coil, crouch, jump, run | Parent of `hyenavulture` | Yes - **unreachable** | 0 (folk map only) | Orphan |
| alligator | Ordinary animal (swimming/crawling) | `alligatorsprites.py`; poses `alligatorposessprites.py` | 9 frames 656x208px | 10: bite, coil, crouch, jump, roar, roll, run, slash, swat |  | Yes - **unreachable** | 0 | Orphan |

## 2. Dinosaurs

| Creature | Category | Source artwork (base64 module) | Walking sprite | Action poses | Other assets / render method | Main character? | In production episodes? (history.json, 161 lines) | Missing / problems |
|---|---|---|---|---|---|---|---|---|
| trex | Dinosaur | `trexsprites.py`; poses `trexposessprites.py` | 9 frames 696x370px | 8: bite, coil, crouch, jump, roar, run, slash | `CALL_ALIAS` t_rex->theropod roar profile only | Yes - **unreachable by name** | 0 painted appearances. Prehistoric episodes (9 tracker lines, 6x `Tyrannosaurus rex`) draw the T-rex with the code-drawn `rex_spec()` (kind `theropod`) | Painting is never selected: the name `trex` is not produced by any story code; `rex_spec()` is named `theropod`, which has no sprite module. 2 feet in FEET (two-legged walker) |
| spinosaurus | Dinosaur | `spinosaurussprites.py`; poses `spinosaurusposessprites.py` | 9 frames 692x282px | 8: bite, coil, crouch, jump, roar, run, slash |  | Yes - **unreachable** | 0 painted. River episodes use `draw_spino_top`/`_spino_canvas` (`toon.py` 18610, 20185) code-drawn top-down; 2 tracker lines name Spinosaurus | River scenes are a separate code-drawn drawing; painted side-view unused |
| triceratops | Dinosaur | `triceratopssprites.py`; poses `triceratopsposessprites.py` | 9 frames 690x360px | 10: coil, crouch, defend, jump, roar, run, slash, stomp, swat |  | Yes - **unreachable** | 0 painted; `trike_spec()` (kind `ceratops`) is code-drawn | same name-mismatch |
| stegosaurus | Dinosaur | `stegosaurussprites.py`; poses `stegosaurusposessprites.py` | 9 frames 318x198px | 7: coil, crouch, roar, run, slash, swat |  | Yes - **unreachable** | 0 | Smallest dinosaur frames (318x198) -> soft; no prehistoric scene asks for it at all |
| brachiosaurus | Dinosaur | `brachiosaurussprites.py`; poses `brachiosaurusposessprites.py` | 9 frames 370x276px | 12: charge, coil, crouch, defend, rear, roar, run, slash, stomp, swat, trample |  | Yes - **unreachable** | 0 painted; `sauro_spec()` (kind `sauropod`) is code-drawn and used for sauropods | Frames 370x276 (small) |

## 3. Painted hybrids (Impossible Animals series)

| Creature | Category | Source artwork (base64 module) | Walking sprite | Action poses | Other assets / render method | Main character? | In production episodes? (history.json, 161 lines) | Missing / problems |
|---|---|---|---|---|---|---|---|---|
| dreadmane | Painted hybrid (lion+scorpion) | `dreadmanesprites.py`; poses `dreadmaneposessprites.py` | 9 frames 690x686px | 9: bite, coil, crouch, jump, roar, run, slash, sting | Birth defects `#two`/`#twin` made from the painting | Yes | **3** episodes (`lion+scorpion` x3 in history) | none |
| nightstalker | Painted hybrid (wolf+owl) | `nightstalkersprites.py`; poses `nightstalkerposessprites.py` | 9 frames 1279x701px | 8: bite, coil, crouch, jump, roar, run, slash |  | Yes | **4** episodes (`owl+wolf` x4) | none |
| cheetahjelly | Painted hybrid (cheetah+jellyfish) | `hyb2/cheetahjellysprites.py`; poses `cheetahjellyposessprites.py` | 9-frame set exists but NOT loadable | 8: bite, coil, crouch, jump, roar, run, sting | `sting` pose | Yes in dev, **no in production** | 0 | Walk sprites only in `hyb2/`, never imported at the repo root -> `painted_pairs()` returns nothing for it |
| bearcrab | Painted hybrid (bear+crab) | `hyb2/bearcrabsprites.py`; poses `bearcrabposessprites.py` | 9-frame set exists but NOT loadable | 8: charge, crouch, jump, roar, run, slash, swipe |  | same | 0 | locked in `hyb2/` |
| tigermoth | Painted hybrid (moth+tiger) | `hyb2/tigermothsprites.py`; poses `tigermothposessprites.py` | 9-frame set exists but NOT loadable | 8: bite, coil, crouch, jump, roar, run, slash |  | same | 0 | locked in `hyb2/`; parent `moth` has no code body (alias butterfly) |
| wolfsnake | Painted hybrid (snake+wolf) | `hyb2/wolfsnakesprites.py`; poses `wolfsnakeposessprites.py` | 9-frame set exists but NOT loadable | 8: bite, coil, crouch, jump, roar, run, slash |  | same | 0 | locked in `hyb2/` |
| elephantbeetle | Painted hybrid (beetle+elephant) | `hyb2/elephantbeetlesprites.py`; poses `elephantbeetleposessprites.py` | 9-frame set exists but NOT loadable | 12: charge, coil, cower, crouch, defend, rear, roar, run, slash, stomp, swat |  | same | 0 | locked in `hyb2/` |
| zebraeel | Painted hybrid (eel+zebra) | `hyb2/zebraeelsprites.py`; poses `zebraeelposessprites.py` | 9-frame set exists but NOT loadable | 11: coil, cower, crouch, defend, dodge, flee, jump, run, slash, swat |  | same | 0 | locked in `hyb2/` |
| hyenavulture | Painted hybrid (hyena+vulture) | `hyb2/hyenavulturesprites.py`; poses `hyenavultureposessprites.py` | 9-frame set exists but NOT loadable | 9: bite, coil, crouch, jump, roar, run, slash, swipe |  | same | 0 | locked in `hyb2/` |

## 4. Painted folklore monsters

| Creature | Category | Source artwork (base64 module) | Walking sprite | Action poses | Other assets / render method | Main character? | In production episodes? (history.json, 161 lines) | Missing / problems |
|---|---|---|---|---|---|---|---|---|
| blackshuck | Folklore (hound) | `blackshucksprites.py`; poses `blackshuckposessprites.py` | 9 frames 846x522px | 8: bite, coil, crouch, jump, roar, run, slash |  | Yes | Only when folk `body == beast` and animal wolf/lion | Only reachable in 1 of 14 body templates |
| babayaga | Folklore | `babayagasprites.py`; poses - | 9 frames 1056x584px | none |  | Yes | same, animal wolf/hyena | **No pose file** (`babayagaposessprites.py` missing) -> no roar/bite poses; walks only |
| kitsune | Folklore (fox) | `kitsunesprites.py`; poses `kitsuneposessprites.py` | 9 frames 1056x600px | 10: bite, coil, crouch, dodge, howl, jump, roar, run, slash |  | Yes | animal fox, beast body |  |
| chupacabra | Folklore | `chupacabrasprites.py`; poses `chupacabraposessprites.py` | 9 frames 766x446px | 8: bite, coil, crouch, jump, roar, run, slash |  | Yes | animal fox/cheetah/crocodile/hyena, beast |  |
| wendigo | Folklore | `wendigosprites.py`; poses `wendigoposessprites.py` | 9 frames 976x710px | 9: bite, coil, crouch, jump, roar, run, slash, swat |  | Yes | animal bull/bear/deer, beast |  |
| nuckelavee | Folklore | `nuckelaveesprites.py`; poses `nuckelaveeposessprites.py` | 9 frames 816x718px | 11: bite, charge, coil, crouch, jump, rear, roar, run, slash, stomp |  | Yes | animal bull/bear, beast |  |
| ammit | Folklore | `ammitsprites.py`; poses `ammitposessprites.py` | 9 frames 1238x536px | 9: bite, charge, coil, crouch, jump, roar, run, slash |  | Yes | animal lion/cheetah/crocodile, beast |  |

History: of 57 folklore stories only **5** of the 50 whose body is stored were `beast` with a painted-map animal (crocodile 3, bear 1, wolf 1); 7 older keys do not record the body. So painted legends appeared in at most 12 of 57 episodes; the other 45+ were code-drawn bodies.

## 5. Folklore / mythological body templates (code-drawn) — `toon.BODIES` (4090, 16622)

All are `sp['hybrid']=True` code creatures (`folk_creature` -> `_folk_creature_base`, `toon.py` ~4101-4160). They are drawn by `KINDS[kind]` in `draw_creature`. No painted equivalent unless noted. Counts are folk stories in `history.json` (50 with body stored): 
| Body | Drawer | Uses | Painted equivalent? | Class |
|---|---|---|---|---|
| beast | `draw_beast` / skeletal folk / painted legend override | 6 | YES for wolf/fox/bull/bear/lion/cheetah/crocodile/hyena/deer via FOLK_MONSTERS; none for snake/owl/bat | |
| serpent | `draw_serpent` (1795) | 6 | no painted snake | |
| theropod | `draw_theropod` (2306) | 6 | **painted trex/spinosaurus exist** | |
| dragon | `draw_dragon` | 5 | none (no dragon/wyvern art) | |
| stalker (banned) | `draw_stalker`; banned -> beast | 4 | n/a | |
| crawler | `draw_crawler` (1875) | 4 | none | |
| swarm | `draw_swarm` (16618) | 4 | none (cloud of insects) | |
| owlman | `KINDS['owlman']` | 3 | none; wolf+owl hybrid `nightstalker` is related | |
| bloom | `draw_bloom` | 3 | none (plant) | |
| djinn | `draw_djinn` (6191) | 2 | none | |
| arachnid | `draw_arachnid` | 2 | none (spider) | |
| orb | `draw_orb` | 2 | none | |
| tendril | `draw_tendril` | 2 | none | |
| hollow | `draw_hollow` (6195) | 1 | none | |
| wraith | `draw_wraith` | 0 | none | |

## 6. Code-drawn named animals (`ANIMALS` in `toon.py` 511-545 and `make_short.py` 100-106)

Categories follow `kind`. 'Painted?' = a walk sprite exists and `_is_painted` is true (checked in `audit2.json`). Hybrid-series appearances = number of the 65 hybrid stories that name it as a parent.

| Animal | Group | `kind` / drawer | Hybrid eps as parent | Painted? | Notes |
|---|---|---|---|---|---|
| camel | Ordinary | quad | 3 | no (code-drawn) | no art in repo |
| octopus | Swimming | float | 3 | no (code-drawn) | no art in repo |
| penguin | Ordinary/walker bird | bird | 7 | no (code-drawn) | no art in repo |
| axolotl | Swimming | quad | 2 | no (code-drawn) | no art in repo |
| bat | Flying | bird (flying) | 5 | no (code-drawn) | no art in repo |
| cheetah | Ordinary | quad | 4 | YES (when drawn via animal_spec/pure_spec) | sprite exists; see replacement map |
| crocodile | Ordinary | quad | 10 | YES (when drawn via animal_spec/pure_spec) | sprite exists; see replacement map |
| polar bear | Ordinary | quad | 1 | no (code-drawn) | no art in repo |
| jellyfish | Swimming | float | 3 | no (code-drawn) | no art in repo |
| owl | Flying | bird | 7 | no (code-drawn) | no art in repo |
| chameleon | Crawling | quad(low) | 5 | no (code-drawn) | no art in repo |
| elephant | Ordinary | quad | 3 | YES (when drawn via animal_spec/pure_spec) | sprite exists; see replacement map |
| shark | Swimming | swim | 1 | no (code-drawn) | no art in repo |
| scorpion | Crawling/multi-legged | bug | 3 | no (code-drawn) | no art in repo |
| frog | Crawling | quad(low) | 4 | no (code-drawn) | no art in repo |
| eagle | Flying | bird | 4 | no (code-drawn) | no art in repo |
| wolf | Ordinary | quad | 10 | YES (when drawn via animal_spec/pure_spec) | sprite exists; see replacement map |
| snake | Snake/limbless | snake | 3 | no (code-drawn) | no art in repo |
| turtle | Crawling | quad(low) | 4 | no (code-drawn) | no art in repo |
| spider | Crawling/multi-legged | bug | 1 | no (code-drawn) | no art in repo |
| whale | Swimming | swim | 2 | no (code-drawn) | no art in repo |
| gecko | Crawling | quad(low) | 0 | no (code-drawn) | no art in repo |
| dragonfly | Flying | bird | 4 | no (code-drawn) | no art in repo |
| lion | Ordinary | quad | 9 | YES (when drawn via animal_spec/pure_spec) | sprite exists; see replacement map |
| gorilla | Ordinary | quad | 7 | no (code-drawn) | no art in repo |
| fox | Ordinary | quad | 2 | YES (when drawn via animal_spec/pure_spec) | sprite exists; see replacement map |
| seal | Swimming/Ordinary | quad(low) | 4 | no (code-drawn) | no art in repo |
| ant | Crawling/multi-legged | bug | 4 | no (code-drawn) | no art in repo |
| crab | Crawling/multi-legged | crab | 5 | no (code-drawn) | no art in repo |
| hummingbird | Flying | bird | 6 | no (code-drawn) | no art in repo |
| lizard | Crawling | quad(low) | 4 | no (code-drawn) | no art in repo |
| bear | Ordinary | quad | 0 | YES (when drawn via animal_spec/pure_spec) | sprite exists; see replacement map |

Extra code-drawn creatures outside `ANIMALS`: `hare` and `jelly` (prey, `toon.prey_spec` 2529), `butterfly`, `mantis`, `anglerfish`, `armadillo`, `flamingo`, `giraffe`, `hippo`, `kangaroo`, `peacock` etc. in `toon.SPECIES` (line 8566; used as chimera parent designs; none painted except bear, cheetah, crocodile, elephant, fox, lion, porcupine, rhino), pterosaur `_ptero` (7744), humans (not in scope).

## 7. Category index (every creature in one place)

- **Ordinary animals (painted):** alligator, bear, cheetah, crocodile, deer, elephant, fox, hyena, leopard, lion, panther, porcupine, rhino, tiger, wolf, zebra
- **Ordinary animals (code-drawn only):** camel, penguin, polar bear, gorilla, seal, hare (prey), turtle, gecko, lizard, chameleon, frog, axolotl, giraffe, hippo, kangaroo, flamingo, peacock, armadillo
- **Dinosaurs (painted, orphaned):** trex, spinosaurus, triceratops, stegosaurus, brachiosaurus
- **Dinosaurs (code-drawn, used):** `rex_spec` theropod, `trike_spec` ceratops, `sauro_spec` sauropod, `_ptero` pterosaur, river-top spinosaurus
- **Painted hybrids:** dreadmane, nightstalker (reachable); cheetahjelly, bearcrab, tigermoth, wolfsnake, elephantbeetle, zebraeel, hyenavulture (locked in hyb2)
- **Folklore (painted):** blackshuck, babayaga, kitsune, chupacabra, wendigo, nuckelavee, ammit
- **Folklore / mythological (code-drawn):** serpent, wraith, owlman, crawler, hollow, djinn, dragon, swarm, tendril, orb, bloom, arachnid, stalker(banned), code-drawn `beast` for snake/owl/bat
- **Procedural hybrids:** any `design_hybrid(a,b)` chimera (`kind chimera`, `draw_chimera` toon.py 11016) for the 32x31/2 ANIMALS pairs without a painting; rival opponents
- **Snakes / limbless:** snake (kind snake), serpent folk body, river serpent; wolfsnake (painted hybrid, locked)
- **Flying:** bat, owl, eagle, dragonfly, hummingbird, pterosaur, bird chimeras; nothing painted
- **Swimming:** shark, whale, octopus, jellyfish, seal, axolotl; crocodile/alligator are painted but only as walkers
- **Crawling / multi-legged:** scorpion, spider, ant, crab, `crawler`, `arachnid`; painted: none (cheetahjelly/bearcrab/elephantbeetle/tigermoth are hybrids of these but locked)
- **Other unusual:** jelly prey, bloom, orb, tendril, swarm, hollow
