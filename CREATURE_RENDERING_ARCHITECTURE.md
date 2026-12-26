# CREATURE RENDERING ARCHITECTURE — how a creature gets from "picked" to pixels

Baseline: `repo_base` (= production `85b272be`). Line numbers refer to that tree (`make_short.py` 7,519 lines, `toon.py` 21,765 lines). `toon.py` is built in layers: several functions are defined twice (e.g. `draw_creature` at 2468 and again at 16144, `BODIES` at 4090 and 16622); the later definition wins at import time. Keep that in mind when editing.

## 1. End-to-end path (one box per code location)

```
daily.yml  -> `python make_short.py plan`  -> plan_main()  (make_short.py 6949)   -> plan/plan.json
           -> `python make_short.py build` -> build_main() (7049)
                 plan["series"] == "folklore" -> build_folk_main(plan) (6317)
                 else                          -> hybrid builder inside build_main (7075 ->)
```

### 1a. Selection (who is the star)
| Series | Selection code | Pool | Result |
|---|---|---|---|
| Impossible Animals (hybrid) | `pick_idea()` (706) calls `painted_pair(history)` (693) on every attempt; if it returns a pair it **overrides** the random pair | `ANIMALS` list, 32 names (100-106); `painted_pairs()` (toon 11067) = painted hybrids whose `<name>sprites` imports | only `dreadmane` (lion+scorpion) and `nightstalker` (wolf+owl) import in production, so all new hybrid episodes are those two pairs until the history key `pair@place` runs out of the 12 `PLACES` |
| Dark Folklore | Gemini picks one word from `FOLK_ANIMALS` (3805): bull, wolf, bear, fox, snake, owl, lion, cheetah, crocodile, bat; invalid words are replaced by `wolf` (4397-4398, 4613-4614) or `crocodile` (4739) | 10 animals x 14 body templates (`BODIES`) | `folk_creature(animal, design)` |
| Folklore "Lost World" (prehistoric) | same, story types `PRE_TYPES` (volcano, meteor, dragon, river, quake, temple, blight...) -> `PRE_BODIES` (4110, 4150) map type to a body: volcano/meteor/quake -> `theropod`, dragon/temple -> `dragon`, river -> `serpent`, blight -> `beast` | tracker lines `main_dinosaur`/`secondary_dinosaur` (e.g. "Tyrannosaurus rex", "Sauropod") are **metadata only** — `grep main_dinosaur make_short.py` finds just the tracker schema (463, 4684); nothing turns them into a sprite name |

### 1b. Creature record ("spec") construction — the decision point
Every drawn creature is a dict `sp`. Painted or code-drawn is decided by the *spec factory* plus the rule in section 1c.

| Factory (toon.py) | Used by | Produces | Painted when |
|---|---|---|---|
| `animal_spec(name)` (549) | prey, parents, folk base | `kind` from `ANIMALS` table (quad/bird/swim/float/snake/bug/crab), `hybrid=False` | a `<name>sprites` module imports |
| `pure_spec(name)` (11052) | hybrid builder (`sa, sb`, make_short 7127), feed scenes | for names in `SPECIES` (8566) a `chimera` built from `pure_design(name)`; else `animal_spec` | `hybrid` is False, so the sprite rule below still applies: painted iff the name has a sprite |
| `hybrid_spec_from(design_hybrid(a,b), painted=…)` (11059, 9512) | hybrid star (7130-7132), **rivals** (7276) | `chimera_spec(g)`; adds `painted=<hybrid name>` only if a painted hybrid was passed and loads | only the 2 reachable painted hybrids; all rivals are code-drawn |
| `folk_creature(name, design)` (4101) | folk star (6435) | `_folk_creature_base` (body template, `hybrid=True`); then **override** to a painted legend if `body in (beast,None)` and `FOLK_MONSTERS[name]` has a loadable sprite, else `name+'#dark'` if the animal itself has a sprite | beast bodies only |
| `rex_spec()`, `trike_spec()`, `sauro_spec()` via `dino_spec(kind,…)` (2312-2329) | prehistoric scenes (valley, erupt, clash, reign, habitat, quake, duel; fly-over target make_short 6584) | `{"name": "theropod"/"ceratops"/"sauropod", "kind": same, "hybrid": False}` | **never** — see 3.1 |
| `prey_spec(text)` (2529) | hunt/chase/pounce scenes | owl, `jelly`, shark, lizard, recoloured **wolf** for deer-like prey, `hare` | the recoloured wolf only (and the colour is ignored by the painting) |

### 1c. The one rule that decides painted vs code-drawn
```python
# toon.py 2488 (draw_creature) and 7314 (_lion_layer path)
if LION_SPRITE["on"] and (not sp["hybrid"] or sp.get("painted")) and hasattr(img_draw, "_image") and _sprite_set(_spr_name(sp)):
    _lion_paste(...)          # 7202: the painting
else:
    KINDS[sp["kind"]](pen, sp, phase, st)   # the code-drawn body
```
`_spr_name(sp)` = `sp["painted"]` or `sp["name"]` (6741). So a creature is painted **iff** (it is not flagged `hybrid`, or it carries an explicit `painted` key) **and** a module named `<name>sprites` can be imported from the process's import path.

### 1d. Loader (toon.py)
- `_sprite_set(name)` (6785): returns `{"frames": [PIL RGBA…], "width", "wind"}` from `FRAMES_B64` in `<name>sprites.py`. Names are normalised through a small alias table (6800-6803: `t_rex`→`trex`, `trike`, `stego`, `brachio`, `croc`, `gator`, `lion`→`lionwalk`, `mammoth`→`elephant`, `grizzly`→`bear`, `stag`→`deer`, `hyaena`→`hyena`). **There is no alias for `theropod`, `ceratops` or `sauropod`.**
- `name#dark` → `_dark_frames` (6694): painted animal made colder with a burnt-in red eye (`EYE_AT`) — used for folk `beast` bodies of animals that have a sprite.
- `name#two` / `name#twin` → `_defect_frames` (6746): birth-defect variants, only for `PAINTED_HYBRIDS`.
- `_sprite_blend`, `_match_walk_to_poses` (6846, 6819): colour-match the walk to the pose art.
- `_pose_set(name)` (7071) imports `<name>posessprites` (`POSES`, `AIR`). `lion` uses `lionposessprites`.
- **Import path:** plain `importlib.import_module`, i.e. the repo root only. `hyb2/` is not on `sys.path` in production (no `hyb2` reference anywhere in `make_short.py`/`toon.py`; `daily.yml` just runs from the repo root). That is why 7 painted hybrids are locked. (The dev copy `stage2/repo/toon.py` line 14 adds `hyb2` to the path; production does not.)
- `GAIT`, `FEET`, `FOOT_W` (6897-6905): per-species foot-lock tables built by `rigwalk.py`/`gait/`; `gait_on(name)` (6921) turns on planted-foot ground speed. **`wolf` is absent from all three tables** (see audit1.json), so it walks at generic ground speed.

### 1e. Pose and action path
`_pose_pick(st)` (7094) turns scene state (`lunge, anticipate, roar, crouch, swipe, sting, howl, dodge, flee, cower, defend, charge, rear, stomp, swat`) into a pose name; `_pose_smooth` eases it; `_pose_blend` (7169) cross-fades the painted pose image onto the walk frame. If the species has no pose of that name, the walk frame plays with a code transform (head dip, lean). Pose names per creature are in the inventory; e.g. `babayaga` has none, `stegosaurus` has 7.

### 1f. Scene drawers (all end up in `draw_creature` or `_lion_layer`)
`walk_scene` (3940), `hunt_scene` (4018), `person_chase_scene` (5190), `feed_scene` (11221), `pounce_scene` (11317), `chase_scene` (14022), `rival_scene` (14119), `entrance_scene` (15245), the prehistoric set (`valley_scene` 7786, `erupt_scene` 7823, `clash_scene` 8140, `reign_scene` 8234, `habitat_scene` 14179, `quake_scene` 14204, `duel_scene` 15419), `river_scene` (20671; draws the **top-down code spinosaurus**, `draw_spino_top` 18610, `_spino_canvas` 20185). The star is painted in any of these only if its spec is eligible by 1c; supporting actors in the prehistoric scenes are always code specs (3.1).

## 2. How production episodes were (and are) distributed
(history.json, 161 lines; baseline counts)
- 65 hybrid stories: only 7 use a painted hybrid (dreadmane 3, nightstalker 4); the other 58 are generated chimeras — in addition `pure_spec` draws a parent painted when it is one of the 7 painted animals in the list (bear, cheetah, crocodile, elephant, fox, lion, wolf).
- 57 folk stories: bodies recorded for 50: beast 6, serpent 6, theropod 6, dragon 5, stalker 4 (now banned -> beast), crawler 4, swarm 4, owlman 3, bloom 3, djinn 2, arachnid 2, orb 2, tendril 2, hollow 1. Painted legends appeared only for `beast` bodies of mapped animals: crocodile 3, bear 1, wolf 1 (+ up to 7 older keys with no body recorded).
- 9 tracker lines (prehistoric): T. rex 6-7 times main, Spinosaurus 2.

## 3. Where generic code-drawn creatures are used although painted art exists (the leaks)
### 3.1 Dinosaurs: painted art exists, name never matches
`rex_spec()` returns `name="theropod"`; `_sprite_set("theropod")` tries `importlib.import_module("theropodsprites")`, fails, caches `None` (`_SPR_SETS`). Measured with the real code: `rex_spec/trike_spec/sauro_spec -> sprite False, is_painted False` (`audit2.py` output). Painted `trex`, `triceratops`, `brachiosaurus` (kind-equivalents) are therefore never drawn in valley/erupt/clash/reign/habitat/quake/duel scenes or in the fly-over target (make_short 6584). Painted `stegosaurus` and `spinosaurus` have no code counterpart and no scene calls for them at all.
### 3.2 Painted ordinary animals that nothing can select (14)
Not in `ANIMALS`, `FOLK_ANIMALS`, `RIVAL_ANIMALS` (835, except `rhino`) or prey: rhino, porcupine, zebra, deer, tiger, leopard, panther, hyena, alligator, and the 5 dinosaurs. `FOLK_MONSTERS` mentions hyena and deer, but `FOLK_ANIMALS` does not, so those links are dead.
### 3.3 Painted hybrids locked in `hyb2/` (7)
Covered in 1d. Poses for all seven sit at the repo root, so `_pose_set` works, but `_sprite_set` fails -> `painted_pairs()` omits them.
### 3.4 Rivals
`rival_scene(..., toon.hybrid_spec_from(toon.design_hybrid(_rv, other)))` (make_short 7276): the rival is always a *chimera* named after lion, crocodile, bear, wolf, gorilla, scorpion, rhino or eagle, even though lion/crocodile/bear/wolf/rhino have paintings with roar/bite poses. `pure_spec(_rv)` would make them painted.
### 3.5 Prey
`prey_spec` returns a recoloured `wolf` for deer/antelope/gazelle prey: it is the painted wolf (colour override has no effect on a painting) although a painted `deer` exists. Owl/shark/lizard/hare have no art.
### 3.6 Folk body templates
`theropod` body (6 of 50 stories) is a code-drawn T-rex-like monster while painted `trex` and `spinosaurus` exist; `serpent`, `dragon`, `crawler`, `owlman`, … have no art. `beast` with animal snake/owl/bat (9+3+7 = 19 of 57 stories name those animals) falls to the code-drawn chimera because no sprite named snake/owl/bat exists.
### 3.7 `polar bear`
In `ANIMALS` but spelled `polar bear` -> key `polar_bear` -> no module; a recoloured `bear` painting would be PARTIAL.

## 4. Known rendering problems found while tracing
1. Walk sprites are small for their on-screen width (drawn at ~1000 px width of the 1080 frame): wolf 355x219, stegosaurus 318x198, brachiosaurus 370x276, deer 376x450 -> 2.5-3x upscale, visibly soft.
2. `wolf` has no GAIT/FEET/FOOT_W.
3. `babayaga` has no pose file.
4. The two-legged walkers (trex, spinosaurus) have two feet in FEET; code that assumes four feet crashed in the dev copy (fixed only in dev).
5. `gait/` and `hyb2/` contain stale copies of `toon.py` (1.26 MB and 1.25 MB, vs 1.30 MB at root) and `rigwalk.py`. They are never imported; a future edit of the wrong `toon.py` would silently do nothing.
6. `lionsprites.py` (4 frames) is unused; `lion` resolves to `lionwalksprites.py` (25 frames).
7. Only the base64 modules exist as art; no PNG sheets in the repo except `hyb2/hybrid2_sheet.png`.
8. `repo_base/__pycache__/` holds Python 3.13 caches dated 20 Dec (created by earlier dev runs, not part of the GitHub repo as far as I can tell).
9. Folk `beast` painted override picks between at most two mapped legends by a CRC of the design (4107-4112), so each animal word yields only 1-2 distinct painted monsters.

## 5. Dev-vs-production differences already made (so Stage 2 does not redo them)
Dev copy `stage2/repo` (not production) already contains: hyb2 import path, `naturestories.py`, `variety.py`, the 5 dinosaur stars + rhino/porcupine as Wildlife/Dinosaur-format stars (gated off by `NIGHTREEL_NATURE_FORMATS`), natural sizing, quill porcupine, 13 daylight places. None of that reaches the dinosaur *supporting* roles (3.1), rivals (3.4), prey (3.5) or folk bodies (3.6) — those are still open.
