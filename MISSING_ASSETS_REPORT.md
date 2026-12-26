# MISSING ASSETS REPORT

Evidence: file listing of `repo_base`, loaders run on a scratch copy (`audit1.json`), `toon.py`/`make_short.py` reads. "Missing" means missing from the repo as shipped; the owner's original sheet PNGs may exist on the owner's PC.

## 1. Art that does not exist at all (would need new painting, or stay procedural)
| Group | Creatures used by the pipeline | Why it matters |
|---|---|---|
| Birds / flyers | owl, eagle, bat, hummingbird, dragonfly, penguin, pterosaur (`_ptero` 7744), bird chimeras | 6 of 32 hybrid animals, 10 folk animal words include bat/owl (10 of 57 folk stories). No painted frames have wings; `_lion_layer` explicitly skips painting when `wings>0` or flying (toon 7314) |
| Swimmers | shark, whale, octopus, jellyfish, seal, axolotl | 6 of 32 hybrid animals; no swim cycle in any painted set; crocodile/alligator are painted **walkers** only |
| Snakes / limbless | snake (9 folk stories), serpent folk body (6), river serpent | no snake painting; `wolfsnake` hybrid is locked |
| Insects, arachnids, crabs | scorpion, spider, ant, crab, `crawler`, `arachnid`, swarm | 4 of 32 hybrid animals + 6 folk bodies |
| Reptiles / amphibians (small) | lizard, gecko, chameleon, frog, turtle | 5 of 32 |
| Large mammals not painted | gorilla, camel, polar bear, seal, giraffe/hippo/kangaroo (in `SPECIES`) | gorilla alone is a parent in 7 of 65 hybrid stories |
| Dinosaurs not painted | Iguanodon, Hadrosaur, Sauropod (generic), Ankylosaur, Raptor | tracker lines already name Iguanodon/Hadrosaur/Sauropod (`history.json`); the sauropod stand-in could be Brachiosaurus |
| Marine/flying reptiles | plesiosaur, mosasaur, pterosaur | prehistoric stories mention flying reptiles ("dragon" type) |
| Mythical | dragon, wyvern, djinn, wraith | folk bodies `dragon` (5 stories), `djinn` (2), `wraith` |
| Young animals | calf/cub/hatchling of any species | Stage-2 dev "family" scene reused a shrunk adult painting |

## 2. Art that exists but is incomplete
| Creature | Missing | Evidence |
|---|---|---|
| babayaga | whole pose set | no `babayagaposessprites.py` (`audit1.json: pose_root=0`) |
| wolf | foot-lock data (GAIT, FEET, FOOT_W) | not present in `toon.py` 6897-6899 (belongs to the wolf gallop project; do not change here) |
| Pose gaps for core actions (walk/run/crouch/roar/bite/jump/slash) | elephant: crouch, bite, jump; brachiosaurus, rhino, stegosaurus, porcupine: bite, jump; deer: roar, bite; zebra: roar, bite; fox, hyena: roar, slash; cheetah: roar; tiger: slash; triceratops: bite; porcupine: roar | `audit1.json` pose lists. Many are legitimate for the species (herbivores do not bite) but the story engine can ask for `roar`/`bite` anyway and then falls back to a code transform of the walk frame |
| Walk-cycle length | every non-lion creature has 9 walk frames; lion has 25 | `nframes` in `audit1.json`; short cycles show repetition |
| Resolution | wolf 355x219, stegosaurus 318x198, brachiosaurus 370x276, deer 376x450, (all others 560-1280 wide) drawn at ~1000 px | frame sizes in `audit1.json`; 2.5-3x upscale |
| Lion | the old `lionsprites.py` 4-frame set is dead; fine | |
| Crocodile / alligator | no water/submerged/swim frames; frame 688x156 | |
| Painted hybrids (9) | no per-hybrid roar scene beyond poses; `babayaga`-like gaps not present | |

## 3. Assets present but unreachable (not missing, but equal to missing in production)
`hyb2/*` (7 hybrid walk sets, about 10.6 MB), dinosaurs (5), rhino, porcupine, zebra, deer, tiger, leopard, panther, hyena, alligator (9) — see the replacement map, Table 2.

## 4. Capabilities no painted creature has (needed for Stages 5-6 of the roadmap)
- Eating / drinking / grazing, turning in place, lying down or sleeping, falling, dying, shaking off water, tail/ear idle loops. (In dev the "graze/turn" beats are code deformations of the walk frames.)
- Contact with environment: wading, splash, dust, footprints in mud/snow (water band is drawn in front, not interacting).
- Flying wings, swim strokes, snake slither, multi-leg crawl.
- Two-creature interaction frames (grapple, bite-on-prey, nuzzle); `rival_scene` composes two separate paintings.

## 5. Source files missing from the repo
- Original sheet PNGs for all creatures except `hyb2/hybrid2_sheet.png`; so a better re-cut (higher resolution, extra frames) needs the owner's originals.
- No per-creature metadata file (anchors for head/eye/mouth/feet are scattered: `EYE_AT` ~6690, `PAINTED_HYBRIDS` head boxes, `FEET`, `sprite_head_anchor`).
- No automated test that every `*sprites.py` file is reachable/registered (the `hyb2` problem was found only by reading).
- Existing tests that already fail in the baseline and hide regressions: `test_budget`, `test_cutaways`, `test_physics`, `test_quality`, `test_river`, `test_scene_memory`, `test_skin`, `test_vista`, `test_voice` (the same 9 fail before and after the Stage-2 dev work).
