# NIGHTREEL HANDOFF
Last updated: 9 Dec 2026 (IST). Written so a new session can carry on without the old chat.

---------------------------------------------------------------
## 0. RULES THE OWNER KEEPS REPEATING (read these first, obey them always)
**Story and pictures**
1. Every scene must follow the story sentence by sentence, NO MATTER what the story says. The picture shows what the sentence says. Run `tests/test_match.py` after every change. (A passing test is not proof: see section 5, the 9 Dec video passed the test and still mismatched.)
2. If a sentence has an action (a bell drops, rain falls, it dissolves), that action is shown on screen, not a generic walk.
3. Never show the same shot twice in a row to fill time.
4. No gore on quiet or unrelated sentences.

**Movement and look**
5. All movement must be very realistic. NO FLOATING characters or props: feet touch the ground, with a shadow.
6. Creatures need detail and a clearly visible face. No human-like traits on creatures (no hands). No mimicry of human voices by monsters, ever.
7. Humans: highly detailed clothing, the face/head stays black as it is.
8. The ground, props and background must suit the characters and animals (same detail level).
9. Real POV and camera angles. No cartoon hosts.
10. Only men OR only women voices in one episode, unless the two narrator hosts are present.
11. Every monster has its own loud, iconic roar/screech (own synthesized sounds).

**Process**
12. Universal upgrades apply to ALL series (Dark Folklore and Impossible Animals).
13. Never delete earlier changes.
14. Every delivered file must be a COMPLETE current copy, and say only which files to replace.
15. Obey stop and pause immediately.
16. BEFORE ANY HUGE CHANGE: read this handoff file, check the current files (working copy vs delivered copy), and continue from the next step in section 6.
17. Videos are 30 fps. Review every video at frame level: movement, lighting, shadows, effects, close-ups, spotlight, story match.

**How to talk to the owner**
18. Be straight forward. Say plainly what looks good and what does not. Say whether the owner's ideas are good or not, and why. No flattery.
19. Short, plain, honest answers. The owner is a beginner on Windows (IST time zone) on the free Claude plan.
20. Remind the owner about pending items.

---------------------------------------------------------------
## 1. THE GOAL
"Nightreel": a free, fully automated daily YouTube Shorts generator that runs on GitHub Actions (repo BBoifu/shorts-bot).
- Series 1, Dark Folklore: legends, modern horror, nature disasters, prehistoric.
- Series 2, Impossible Animals: hybrids ("What if a cheetah met a jellyfish?").
- Everything is drawn by code (no stock footage), voiced by Gemini TTS, with original music and sound.
- Quality target: a captivating first 3 seconds, a story that is matched to the pictures, detailed designed creatures, realistic movement, and a finished upload inside the 40-minute run limit.

## 2. WHERE THINGS STARTED
- Working pipeline: story written, voice made, scenes drawn by a ~21,000-line code-drawn 2D engine, mixed with sound, uploaded.
- Animals were code-drawn shapes. Humans were plain black silhouettes. Grounds were flat. Only the lion had a painted sprite (lionsprites.py).
- Monsters could mimic human voices to lure victims (owner wanted that removed).
- The owner then redesigned the creatures on a sheet image and wants every monster to look like that, with the humans and grounds matching.

## 3. FILES INVOLVED
Repo files (upload to GitHub):
- `toon.py` (engine) and `make_short.py` (pipeline), main folder, replace both every time.
- `lionsprites.py` (painted lion, unchanged).
- `tests/test_nomimic.py`, `tests/test_calls.py`, `tests/test_lampstory.py`, `tests/test_actionfix.py` (new or changed tests).
- Others in the repo and unchanged: `aiscenes.py`, `refs.py`, `narrator.json`, `sheet_to_sprites.py`, `lionsprites.py`, the rest of `tests/`.
Optional, not for the daily run: `sheet_to_sprites.py` (tool for the owner's PC), `NIGHTREEL_WORKFLOW.txt` (instructions), `SHEET_PROMPT.txt`, `START_WITH_THESE.txt`.
Never upload scratch files: toon.new.py, toon.orig.py, *_part.py, work/, output/, plan.
Working copy used by Claude: `scratchpad/bot`. Delivery folder: `scratchpad/deliver_final43`.

## 4. WHAT CHANGED (all delivered, all tests below passed)
- Birds: real wings and tail, eagle body shape.
- Faces: richer face block (whole face visible, like the lion).
- Mimicry removed: `has_mimicry`, `_strip_mimicry`, prompt rule "NO MIMICRY"; mimic story types removed; test_nomimic.
- Story focus: every sentence is the story itself (no meta/host chatter); `has_meta` filter; host-line rule.
- Signature sounds: `CALLS` profile per monster, `synth_call`, `apply_creature_voice` (hybrid uses first parent's roar and scream, second parent's growl); test_calls.
- Legend name on the title card.
- Humans: clothed with role palettes (traveller, farmer, hunter, priest, shepherd, doctor, soldier, worker, girl); head stays black. Lookback scene shoulder wears a coat and scarf.
- Ground: `GROUND_DETAIL` / `_ground_detail` (pebbles, grass, cracks) applied to all scenes that draw their own ground.
- Props: grass, rock, grave and the foreground / near layers now two-tone with lit edge, cracks, moss; grass clumps stand on an earth mound.
- Hook: first story scene gets a quick push-in (`toon.OPEN_PUSH`, set in make_short for scene 0). The old 1.7 s hook (fang flash, glitch, glowing eyes) already existed.
- 9 Dec (step 1, partly done): `fix_hybrid_actions` in make_short.py. A quiet sentence can no longer get the 'hunt' (bloody claw) shot, and the same shot type is never used twice in a row. New test: tests/test_actionfix.py. NOT YET SEEN in a real video. The 'bell drops' and 'rain dissolves' moments still have no dedicated scene.
- 10 Dec: first painted creature besides the lion: WOLF (wolfsprites.py, from the owner's 8-pose green-screen sheet). sheet_to_sprites.py now removes green-screen spill at the edges. Shadow of a painted creature now starts at its real feet (sprite creatures only). tests/test_fur.py now uses fox (a painted wolf ignores fur recolouring).
- FAIL / open: the painted wolf's shadow still sits ~20px (screen) below its feet in my test render; foreground grass clumps are still near-black (lightening them made test_hires fail, so it was reverted). Painted creatures have a thick white halo outline from the sheet's off-white outline plus our rim.
- 10 Dec, from the owner's reference video (a hallway-dancer horror short): (1) NEW HOOK: 1.2 s uneasy calm (small eyes creep closer, heartbeat, one blink) THEN the fang flash, torn picture and a lunge. toon.HOOK_CALM, HOOK_LEN=2.82, `_HC` overrides; hook sounds (roar, boom) now land at HOOK_CALM. (2) SERIES COUNTER in the corner via ffmpeg drawtext, tested once before use so a failure never costs the video: folklore legends 'IT IS xx M AWAY', modern horror 'REC CAM 03 + time', nature disasters 'IMPACT IN 00:xx', prehistoric 'HERD xx ALIVE', hybrids DNA bar. (3) Two new story endings: choice (A or B in the comments) and rules. Tests updated for the new hook timing (cinema2, eyes, features, aerial) and new tests/test_hud.py. NOT YET SEEN in a real video.
- NOT DONE from the reference list: the 'rule card' scene (paper note with a crossed-out rule), extreme close-up cutaway shots, door-sliver / feet-POV / floor-plan / window-across-the-street camera views, and character acting. These are the next items.
- Tests that passed on the final files: match, look, rig, features, hires, eyes, fur, water, timeofday, cutaways, quality, nomimic, calls.

## 5. WHAT FAILED, AND WHY
Marked FAIL means it did not work, or it worked in tests but not in the real video.

- **FAIL: Cut-out of the owner's redesign poster.** A generic "remove the background" cut lost grey and brown bodies. Why: the poster has a busy background. Real workflow needs one flat contrasting background colour (documented in NIGHTREEL_WORKFLOW.txt).
- **FAIL: "Redesigned animals appear in the daily video".** The 9 Dec cheetah + jellyfish video has NO redesigned animal. Why: only the lion has a painted sprite. Every other creature is still the old code-drawn shape until the owner makes walk-cycle sheets (flat plain background, 8 poses facing right, 4x2 grid) and they are converted. Claude did not say this clearly enough earlier.
- **FAIL: Hybrid looks like a cheetah + jellyfish.** In the video it is a thick pale body with stegosaurus-style spikes, four pillar legs, tiny head. The jellyfish bell is not on the body. It blends into the orange dune with only a thin white outline. Why: the old code-drawn "chimera" body.
- **FAIL: Story-to-picture match in the 9 Dec video** (test_match passed anyway, because it checks keywords, not what is truly on screen):
  - "dies out into total, heavy silence" (16 to 19 s) showed a bloody claw and a giant fanged mouth, repeated side by side (looks glitched, gore on a quiet line).
  - "drops a glowing, see-through bell over its head" and "a single drop of rain dissolves it" (30 to 47 s): the creature just walks. No bell, no rain, no dissolving. The gazelle looks like a pale fish on the ground. The two sentences are the same shot played twice with a cut between.
  - "through acacia trees" shows no acacia trees.
  - Footprints scene: prints are big bear-like pads, not cheetah.
- **FAIL: Lighting and shadow polish.** Shadow under the feet is very faint, there is no spotlight or rim-light moment, and close-ups appear only in the glitchy mouth shot.
- **FAIL (still open): First scene too slow.** 136 to 205 s for scene 1, which pushes later scenes into half-quality ("lo") mode. Last logged run: 23.8 min total, so it still fits the limit.
- **FAIL: Black grass clumps in the lookback frame** still looked almost solid black when last checked. Not re-checked after the earth-mound fix.
- **Pre-existing test failures** (they also fail on older code, not caused by recent edits): pace, skin (dino), river, vista, scene_memory.
- **Not checked at all:** indoor scenes (bedroom, hallway, stairs, basement, cctv) and ocean, lava, tornado scenes for flat floors. Aftermath line "only dropped wooden toys remained" shows the creature, not toys.
- **Process failures, fixed:** pebble ellipse crash (negative size, fixed with max()); first ground version too bright and lime (colours now derived from the base); two scene images overwriting each other in the test harness (names now include the place); running tests in parallel on 2 CPUs got processes killed (137): run tests one at a time.
- **Not done, on purpose:** a silent beat before the roar in the opening hook (needs re-timing all hook sounds; risk of out-of-sync roar).
- **Not verified:** the owner said no short was posted at 9:00 on 9 Dec. Claude could not see GitHub (no access). The later log showed a run that finished and uploaded as private.

## 6. NEXT STEP
Owner chose: fix the 9 Dec video problems. Order:
1. (PARTLY DONE, see section 4) Stop gore, claws and mouth close-ups from being used on quiet sentences. The picture must follow the sentence. Check by LOOKING at frames, not only by test_match.
2. Redraw the hybrid properly: cheetah-shaped body, see-through glowing bell on top, tendrils, spots, strong contrast against the background, real shadow, rim light.
3. Turn "bell drops over the gazelle" and "rain dissolves it" into real scenes. Never repeat one shot back to back.
4. Make the first scene cheaper (target under about 60 s).
5. Add shadows, spotlight and close-ups; keep movement grounded (no floating).
6. Re-run all tests one at a time, then render sample frames and LOOK at them before delivering.
Owner's pending items: make walk-cycle sheets for painted creatures (existing animals only), upload the delivered files, then send the next video plus the log.
Remaining reminders: reptile, dinosaur and bird faces; snake, gorilla, frog, turtle, seal and camel reshaping; hybrids using the new buff body; indoor and ocean floors; aftermath toys.

## 11 Dec - hook face close-up + hi-res squeeze bug
- Calm part of the hook (first 1.2 s) now shows a close-up of the real creature's face (hook_face_frame), creeping closer, then flash + lunge. Painted creatures centre on the head (sprite_head_anchor).
- BUG FOUND (old, every video): Image.fromarray under hi-res put the old jump-scare flash frames into the top-left quarter. FIXED with _raw(Image.fromarray, ...) in _hook_glitch and hook_face_frame.
- Tests run sequentially: cinema2, eyes, features, aerial, hud, hires, match, nomimic, calls, look, rig, quality all PASS.
- STILL OPEN: rule-card scene, extreme close-up cutaways, varied camera views, one-character story shape for all series, hybrid body redraw, wolf shadow gap, dark grass, slow first scene.

## 11 Dec - paintanimals.py (code-drawn painted-look animals)
- NEW paintanimals.py: draws animals from a skeleton (leg IK, diagonal walk), cel shading, fur strokes, markings, detailed face, off-white outline. Writes <name>sprites.py like sheet_to_sprites.py. `python paintanimals.py cheetah` (~5 min). Species: wolf fox cheetah leopard tiger hyena. Only cheetah generated+delivered so far (cheetahsprites.py).
- Status: readable and much better than old code-drawn cheetah, but STILL STIFF vs painted refs: neck is a sausage, legs tube-like, tail tip blobby. FAIL: not painted-quality yet.
- Hook close-up on this cheetah is framed wrong (face cut off at right): sprite_head_anchor was tuned on the wolf. TODO.

## 11 Dec (later) - painter vs owner's design sheet
- paintanimals.py improved: neck flows into body, new face (almond eye, nose, mouth, ears), tapered tail curves, deeper chest + belly tuck, legs melt into body, standing stance, mottled shading, irregular tiger stripes. Compare tool: cmp.py (scratch) renders painter next to the sheet crop.
- Checked twice against the sheet (cheetah, wolf, tiger): right animal and proportions, but only ~55-60% match. FAIL: still smooth cartoon, thigh/shoulder circles visible, no angular hock, tail tuft/ruff not ragged like the painted ones. NOT approved by owner. cheetahsprites.py delivered earlier is OUTDATED (needs regenerating: python paintanimals.py cheetah).
- Painter only covers felines/canids/hyena. Not covered: bear, deer, elephant, rhino, zebra, dinosaurs, reptiles, sea, insects, monsters.

## 11 Dec (latest) - NEW METHOD: rigwalk.py (walk the owner's painted design-sheet animals)
- The code-drawn painter (paintanimals.py) only reached ~40-60% match: FAIL as a way to copy the sheet's look. Kept as a fallback only.
- rigwalk.py cuts the animal out of the owner's design sheet (refsheet.png, 1900x2080) and bends the 4 legs with linear-blend skinning on a real diagonal-walk foot path. Same face/fur/shading as the sheet. `python rigwalk.py cheetah` writes cheetahsprites.py (frame 0 = standing, then 8 walk frames).
- Leg joint coordinates per animal are in RIGS (crop pixels). Only cheetah done. To add an animal: add box + 4 leg chains (HN near hind, HF far hind, FN near fore, FF far fore), run, check preview.
- toon.sprite_head_anchor: now pulls the head centre toward the nose (long-necked painted animals).
- Tests passing: look hires fur match features cinema2 eyes calls rig quality.
- Known flaws: walk is a 'puppet bend' (small distortion at near hind thigh); sheet art is low-res so it looks soft when zoomed; upload refsheet.png next to rigwalk.py to run it.

## 11 Dec (evening) - rigwalk: cats + wolf-likes done
- Cheetah approved by owner. Added fox, leopard, tiger, hyena, panther to RIGS in rigwalk.py and generated foxsprites.py, leopardsprites.py, tigersprites.py, hyenasprites.py, panthersprites.py (+ cheetahsprites.py regenerated). Wolf and lion already painted by owner (wolfsprites.py, lionsprites.py).
- Fixes: far-hind knee joint placed high in the body (else a floating 'stub' under the belly); y-gate so body stripes don't ripple; dark animals use cutout_outline (fur is nearly the sky colour).
- tests/test_fur.py now uses "bear" (painted sprites ignore fur recolouring). All other tests pass.
- Known flaws: panther has a small dark chunk under the belly on some frames; walk is a puppet-bend (slight distortion at thigh); sheet art is low-res.
- NEXT: bear, rhino, deer, zebra, elephant, porcupine (4-legged, same method); dinosaurs; then hybrids built from cut-out parts; non-legged animals need other motion.

## 11 Dec (night) - rigwalk: bear, rhino, elephant, deer, porcupine, zebra
- Added to RIGS and generated bearsprites.py, rhinosprites.py, elephantsprites.py, deersprites.py, porcupinesprites.py, zebrasprites.py.
- Bear + rhino bodies are MISSING in refsheet.png (the first sheet), so they are cut from refsheet2.png (the 1536x1024 sheet, lower resolution). refsheet2.png must sit next to rigwalk.py to regenerate them.
- Dark / low-contrast animals (rhino, elephant, zebra, panther) use mode="outline" cutout; deer uses small bone sigma + less foot flex; heavy animals use short stride.
- test_fur.py now uses "bison" (bear is painted now). All other tests pass.
- Flaws: bear/rhino softer (small source); porcupine spikes and elephant trunk do not move; zebra legs slightly puppet-like.
- NEXT: dinosaurs (T-Rex, spinosaurus, triceratops, stegosaurus, brachiosaurus), crocodile/alligator, then hybrids from cut parts; flying/legless animals need other motion.

## 12 Dec - rigwalk: dinosaurs + crocodilians
- Added/generated trexsprites, spinosaurussprites, triceratopssprites, stegosaurussprites, brachiosaurussprites, crocodilesprites, alligatorsprites. T-Rex and Spinosaurus are two-legged (arms/sail static).
- toon._sprite_set now has an alias table (t-rex/tyrannosaurus->trex, croc, gator, mammoth->elephant, grizzly->bear, stag->deer, black panther->panther, ...). Add new aliases there.
- All tests pass (fur look hires match rig quality features calls eyes cinema2 aerial hud nomimic).
- Painted so far: wolf lion cheetah fox leopard tiger hyena panther bear rhino elephant deer porcupine zebra trex spinosaurus triceratops stegosaurus brachiosaurus crocodile alligator.
- NEXT: hybrids built from cut-out parts; non-legged / flying animals (snake, frog, turtle, crab, jellyfish, shark, dolphin, bat, wasp, pteranodon, spider, scorpion, dragon, wraith, monsters) need other motion.

## 12 Dec - hybrids from painted parts: tested, NOT good enough, NOT in the bot
- Owner sent two concept hybrids (Dreadmane = lion+scorpion, Nightstalker = wolf+owl) as the quality target: one painted body, features blended in. Owner wants every hybrid to look DIFFERENT (no repeated pattern).
- Tried (scratch only, not delivered): `hybridparts.py` (cut head/tail of painted animal B onto painted animal A) = ~35-40% of the target, visible neck seams.
  `hybridfx.py` (code-painted plates / wing / ruff / quills / sting tail on a walking painted body) = ~25-30%, looks like stuck-on cardboard.
- Conclusion: code cannot paint the concept-picture look. Plan: owner makes many hybrid concept pictures (same format as the two sent: side view, legs apart, plain dark background); rigwalk.py rigs each; the bot picks a different one each episode. Rigging cost is small. Prompt template to be written for the owner.
- Dreadmane (sheet: dreadmane_sheet.png) and Nightstalker (nightstalker_sheet.png) are ready to rig as the first two; leg joints not yet marked.

## 12 Dec (later) - PAINTED HYBRIDS are now in the bot
- Decision: hybrids are the owner's concept pictures (ChatGPT) rigged with rigwalk.py. Code-drawn / head-swap hybrids were tried and rejected (25-40% match).
- Done: `dreadmanesprites.py` (lion+scorpion) and `nightstalkersprites.py` (wolf+owl). Sheets kept as dreadmane_sheet.png, nightstalker_sheet.png (rigs in rigwalk.py RIGS; nightstalker uses mode=outline, holes=6000).
- toon.py: `PAINTED_HYBRIDS` table (name -> parents + head box), `painted_pairs()`, `hybrid_spec_from(g, painted=name)`, `_spr_name(sp)`; the 4 sprite guards now also accept `sp["painted"]`; `_sprite_set("name#two")` / `("name#twin")` build the BIRTH DEFECTS from the painting itself (second head / smaller twin trailing it).
- make_short.py: `painted_pair(history)` makes pick_idea prefer a pair that exists as a painting (least used first); `painted_hybrid_for(a,b,episode)` gives the painting, and EVERY 3RD hybrid episode (episode % 3 == 0) the defect version (alternating two heads / twin). Owner asked "every 3 episodes".
- Adding a new painted hybrid: cut it with rigwalk (add RIGS entry), add one line to PAINTED_HYBRIDS (name: (parent a, parent b, head box fractions)). Parents must be in make_short ANIMALS.
- Owner's prompt for new sheets: HYBRID_SHEET_PROMPT.txt (7 hybrids per sheet + one birth-defect sheet).
- Limits: tail/wings/spikes do not move; sprite files are ~7-8 MB each; 2 hybrids only so far (pairs repeat until more sheets arrive).
- 13 tests pass (fur look hires match rig quality features calls eyes cinema2 aerial hud nomimic). Rendered walk_scene with dreadmane, nightstalker#twin: fine.
- NEXT (owner asked): redesign the Dark Folklore creatures (legends) in the same painted style - owner has not seen them yet.

## 12 Dec (evening) - Dark Folklore monsters now use the paintings
- toon.folk_creature wraps `_folk_creature_base`: when the folklore animal exists as a painting (wolf, lion, cheetah, bear, fox, crocodile, plus the rig animals) the monster is drawn as `<name>#dark` = painted sprite drained of colour, darkened, red glow ring (`_dark_frames`). Bull, snake, owl, bat (no painting) still use the old code-drawn monster.
- Honest status: looks like a real dark animal, NOT yet frightening (no glowing eyes, no horns/extra eyes). Real monsters need the owner's folklore sheet (FOLKLORE_SHEET_PROMPT.txt) -> rig -> add like painted hybrids.
- NEXT: red glowing eyes on `#dark` sprites (use sprite_head_anchor); folklore sheet from owner; replace bull/snake/owl/bat.

## 12 Dec (night) - red glowing eyes on the cursed folklore paintings
- `_dark_frames(frames, name)` now also burns a red glowing eye (`_eye_glow`) at the painting's eye (`EYE_AT` table; fractions of the frame; lion has one per frame). Checked by eye on lion, wolf, cheetah, fox, crocodile, tiger, bear, panther, leopard, hyena. A new painted animal used for folklore needs an `EYE_AT` entry (wolf and bear are auto-detected).
- 13 tests pass. Still open: horns / extra eyes / bone for real monsters (needs the folklore sheet), bull/snake/owl/bat still code-drawn.

## 12 Dec (late) - the owner's FOLKLORE SHEET is rigged and in the bot
- 7 painted legends: wendigo, blackshuck, nuckelavee, chupacabra, kitsune, babayaga, ammit (`<name>sprites.py`, scale 2, rigs in rigwalk.py from `folklore_sheet.png`; outline mode; holes=500; blackshuck lum_lo=12).
- toon.py `FOLK_MONSTERS` maps the animal a story names -> which legends it can be (wolf: blackshuck/babayaga, fox: kitsune/chupacabra, bull: wendigo/nuckelavee, bear, lion, cheetah, crocodile, hyena, deer); the legend is picked from the monster's design (crc32), so it is stable within an episode. They carry their own glowing eyes (no `#dark`). Snake/owl/bat and the theropod/dragon bodies are still code-drawn.
- test_hires.py now uses folk_creature("snake") because bull/wolf etc. are paintings now.
- Limits: tails/antlers/fox tails don't move; blackshuck has a thin ground-shadow strip kept at the feet; small blue slivers between some legs. Each sprite file is ~3.5-5.8 MB.
- NEXT: more folklore sheets (snake, owl, bat, dragon-like, flying/swimming legends need other motion); upload + run the bot, send video + logs.

## 12 Dec (night 2) - owner's ENVIRONMENT-INTEGRATED CREATURE PROMPT (master prompt, in the owner's chat)
- Key rules from it: animals must NOT be crushed black (keep base colours), no reddish halo / glow ring, no thick white sticker outline, no baked ground shadow, transparent background, scene adds contact shadows, ambient occlusion, directional + reflected light (e.g. teal in forests), dust, grass displacement, splashes.
- Done now: `#dark` folklore grade is lighter (colours stay readable) and the red halo ring is gone (red glowing eye stays).
- NOT done yet: scene-lighting tint on painted sprites (teal reflected light on edges, warm/cool grade by scene), contact shadow + ambient occlusion under painted feet, dust/grass/splash on walking, thinner cream rim, the ground-shadow strip on blackshuck. Do these next.

## 12 Dec (night 3) - sprite files shrunk
- GitHub web upload gave HTTP 400 on big sprite files, so all rigwalk sprites were re-encoded from lossless to lossy WEBP quality 90 (alpha quality 100): 53 MB -> 15 MB, visible-pixel difference ~4/255. rigwalk.write_sprites now writes lossy. wolf/lion untouched.


## Hybrid sheet 2 (13 Dec 2026): 7 more painted hybrids
- Owner's sheet `hybrid2_sheet.png` (1672x941): cheetah+jellyfish, bear+crab, tiger+moth, wolf+snake, elephant+beetle, zebra+eel, hyena+vulture.
- Rigged with rigwalk.py (RIGS keys: cheetahjelly, bearcrab, tigermoth, wolfsnake, elephantbeetle, zebraeel, hyenavulture). New rig option `bgd=((r,g,b), threshold)` = flat known sheet background colour (this sheet is darker than the old ones); it removed the dark halo.
- toon.py: PAINTED_HYBRIDS now has 9 pairs (head boxes are estimates). New PARENT_ALIAS (moth->butterfly, beetle->scorpion, eel->snake, hyena->wolf, vulture->eagle, tiger->lion, zebra->bull) so the code-drawn design does not crash for parents toon.py has no body for. The painting is what is shown.
- Birth defect (every 3rd hybrid episode): the TWIN looks good on all 7. The TWO-HEADS lump is weak (second head barely visible), same known flaw as before.
- Tests: all 13 pass one at a time. Real walk_scene render of all 7 + bearcrab#two + tigermoth#twin looked fine.
- NOT seen yet: a real GitHub Actions run. Known flaws: tails/wings/tendrils/claws don't move; elephantbeetle has a few loose fragments near the legs; bear+crab claws barely swing; wolfsnake keeps a thin baked ground strip.
- Files changed: toon.py, rigwalk.py, 7 new `*sprites.py`, hybrid2_sheet.png. make_short.py unchanged.


## Natural gait (13 Dec 2026)  - owner asked for far more natural movement
- Cause found: rigwalk strides were ~5% of body length, the walk cycle was played forward-and-back (feet slid), and the world scrolled ~3x faster than the planted feet.
- All 35 rigwalk sprite files re-made (`python rigwalk.py <name> --gait`: stride x1.8, lift x1.5, far legs 0.8). Playback is now a true loop (blended between poses) in toon.py `_gait_frame`.
- toon.py: `GAIT` (planted-foot travel per sprite), `GAIT_T=1.15s` per cycle, `gait_ground()` (chim_ground returns it for painted walkers so feet do not slide), `gait_steps()` (footfall times, 4 per cycle, used by walk_scene), `_gait_warp()` (bob + pitch on each footfall with feet planted, tail swing and wing/tendril flutter, table `SECOND`).
- lion and wolf (owner's own sprites) keep the old playback.
- Only walk_scene uses the new ground speed + footfalls. Other scenes (hunt, pounce...) still use old timing.
- Known: front legs show some smearing at the larger stride; far legs still slide ~20%; no new poses (crouch, pounce, bite) exist yet - that needs pose sheets.
- Bug fixed same day: my red-eye function was named _eye_glow like an older one (crashed emerging scenes); now _red_eye_glow.


## Compositing upgrade, stage 1 (13 Dec 2026)  - from the owner's "natural creature integration" prompt (Phases 1-8)
Done (painted walkers only = every rigwalk sprite; lion/wolf untouched):
- Paw contact shadows (`_paw_shadows`): one dark tight shadow under every planted foot, faint on the ground under a lifted foot. Foot positions come from `FEET` (the rig's own foot track, x / down / y per pose) and the lowest real pixel of the painted foot.
- Footfall dust / prints now land under the foot that really touches down (walk_scene `_fxx`: HF, FN, HN, FF in turn).
- Removed the scribbled fur/feather strokes that `_detail_layers` drew over the paintings (it made them look hatched) for painted walkers.
- Thinner pale rim and lighter outline darkening for painted walkers (`_pw` flag in `_lit_draw_creature`): the painting's own cream outline stays.
- Tail swing no longer moves the feet (feet stay planted in `_gait_warp`).
- Pose blending removed (it showed ghost legs): nearest of the 8 poses, GAIT_T = 1.0 s per cycle.
- Real renders checked in dark forest, bright grassland and foggy/night swamp (tigermoth), plus dreadmane in grassland. All 13 tests pass.
NOT done yet: scene tint / dark protection before look_grade, foreground grass that overlaps and bends at the feet, mud/water interaction at contacts, crouch / pounce / bite poses (need pose sheets), one remaining floating dark smear under feathered tails (the old cast shadow of the tail silhouette), rim colour matched to scene light.

## Lion leg rig + edge fix (Dec 13)
- Old rig bent the whole picture with one warp (torn paws, ghost copies). New segrig.py cuts each shin/paw as a rigid piece rotated about its own knee/hock (thigh stays). Test sprite: lionwalksprites.py (painted="lionwalk"); GAIT/FEET registered in toon.py. Other 35 sprites still use the OLD rig.
- GAIT_T 1.0 -> 1.5 s (slower walk). GAIT_RATE["v"] speeds it up for a run (only a faster walk; real gallop/pounce/slash need new pose art).
- Edge: painted walkers get alpha tightened + edge colour bleed in _lit_draw_creature; _lion_layer pastes with alpha_composite.
- Known: flat grey ground slab under one paw, faint smudge on lifted hind knee, no 3/4 turn art, no pounce/slash poses, light not matched per scene.
- Rejected: code-drawn lion (owner dislikes it). Keep painted references.
- Lighting stage (Dec 13): painted walkers now mix in the scene's ambient colour (stronger low on the body) and sink belly/legs into shadow (_lit_draw_creature, _pw branch). SECOND['lionwalk']=(0.045,0.014) = tail swing + mane flutter.
- Smooth walk (Dec 13): lionwalk now has 24 walk poses (25 frames, made by mk24.py) instead of 8; the engine takes any pose count (len(fr) in (9,25)), footfall pose = 1+(N/4)*(n%4). GAIT['lionwalk']=60 (matches the render stride). Body bob/pitch in _gait_warp halved (was the 'bouncing'). Other animals still have 8 poses.
- Lion action poses (Dec 13): `lion` now uses the new painted lion (alias lion -> lionwalksprites; old lionsprites.py kept, unused). `lionposessprites.py` holds 8 painted poses (walk, run, crouch, coil, jump, bite, roar, slash) cut from the owner's Gemini pose pictures and colour-matched (colormatch.py, cut_poses.py = the tools). toon.py: _pose_set/_pose_pick/_pose_blend cross-fade the walk into a pose from the story state: lunge>0.12 -> jump (bite if roar>0.6), anticipate -> coil, roar>0.45 -> roar, crouch>0.15 -> crouch. Paw shadows are off while a pose is held. Not yet used: run (gallop pose, needs a leap sequence), slash (upright, humanoid-looking: redo as a four-legged swipe).
- Workflow for the next animal: Gemini, same chat, 1 reference image -> standing, lifted paw, 2-pose images (NOT 8-pose sheets, the style drifts) -> colormatch.py -> cut_poses.py -> a <name>posessprites.py -> same engine hook.
- Known: pose paintings are a little lighter than the walk art; sparkle/white fringe dots on a few cut-outs; walk only has the lion's own pose set (24 poses).
- Wolf poses (Dec 13): wolfposessprites.py (walk, run, crouch, coil, jump, bite, roar=howl, slash) from the owner's Gemini sheet, colour-matched to the new standing wolf. _pose_set is now generic (<name>posessprites.py), hooked into BOTH the gait branch and the plain sprite branch of _lion_paste. New _is_painted(sp) replaces the "name in GAIT" test in the painted-look rules (own outline, scene light, no scribbled fur), so any animal with a pose file gets them. Animal rotation list (hybrid / folklore / prehistoric mixed) is in chat: wolf, Black Shuck, T. rex, Dreadmane, Kitsune, Triceratops, Tiger, Wendigo, Stegosaurus, Nightstalker, Chupacabra, Spinosaurus, Cheetah-jellyfish, Ammit, Brachiosaurus, Bear-crab, Nuckelavee, Alligator, Tiger-moth, Crocodile, Wolf-snake, Elephant-beetle, Zebra-eel, Hyena-vulture, then the parents.
- Wolf still uses the owner's 9-frame walk (not the 24-pose segment rig); the walk is the old style. Pose art is a little finer than the walk art.
- Black Shuck poses (Dec 13): blackshuckposessprites.py added the same way as the wolf (mkposes.py makes <name>posessprites.py from poses.pkl; colormatch.py -> cut_poses.py -> mkposes.py).
- T. rex poses (Dec 13): trexposessprites.py (same pipeline). Standing/walk still the old rigwalk 9-frame sprite.
- Dreadmane poses (Dec 13): dreadmaneposessprites.py from TWO Gemini sheets (8-pose + 2x2) = walk,run,jump,slash,roar,crouch,coil,sting,bite. _pose_pick also reads st['sting'] and st['swipe'] (no scene sets them yet: wire sting/swipe in the attack scenes). Pose roles: ALPHA animals get scary/attack poses, PREY get scared/flee poses, big herbivores get defend/charge poses (prompts in chat). Each pose in a sheet must have a different silhouette (describe body, legs, tail, head per pose).
- Kitsune poses (Dec 14): kitsuneposessprites.py (walk,jump,run,crouch,coil,roar,bite,slash,dodge,howl). _pose_pick now also reads st['howl','dodge','flee','cower','defend','charge','rear','stomp','swat'] -> a pose of that name if the animal has one (scenes do not set these yet).
- Triceratops poses (Dec 14): triceratopsposessprites.py from TWO Gemini sheets (walk, defend=alarm, stomp, crouch/coil=lowered horns, jump/run=charge, slash/swat=horn sweep, roar). Back-turned pose skipped (not side view).
- Tiger poses (Dec 14): tigerposessprites.py (walk,run,crouch,coil,jump,bite,roar). Upright 'rearing slash' pose skipped (human-like). Pose cut uses manual boxes per pose because poses overlap grid cells.
- Wendigo poses (Dec 14): wendigoposessprites.py (walk,run,crouch,coil,jump,slash/swat=antler gore,bite=skull lunge,roar=scream).

## Stegosaurus action poses (animal 9)
`stegosaurusposessprites.py`: walk, crouch/coil = tail raised ready, slash/swat = tail swing, run = retreat gallop, roar = bellow. Skipped: alarm rear (horse-like), stomp (messy head), cornered (hidden head). Defender role: scenes should set `swat`/`defend`/`stomp` keys (not wired yet). 13 tests pass.

## Nightstalker action poses (animal 10)
`nightstalkerposessprites.py` (8 poses): walk, run, crouch, coil, jump (wings spread), bite, roar (howl), slash. All used. 13 tests pass.

## Chupacabra action poses (animal 11)
`chupacabraposessprites.py` (8 poses): walk, run, crouch, coil, jump, bite, roar (screech), slash. All used. 13 tests pass.

## Spinosaurus action poses (animal 12)
`spinosaurusposessprites.py` (8 poses): walk, run, crouch (ambush), coil (charge wind-up), jump (lunging snap), bite (crushing), roar, slash (tail whip). Grey body ~ grey sheet bg, so cut thresholds are low (30/14); a faint ground-shadow sliver remains under feet in coil. Sparkle watermark painted out by hand. 13 tests pass.

## Cheetah-jellyfish action poses (animal 13)
`cheetahjellyposessprites.py` (8 poses): walk, run, crouch, coil, jump (bell visible), bite, roar (bell puffed), sting (tentacle whip, faces camera, used only for the `sting` key). 13 tests pass.

## Ammit action poses (animal 14)
`ammitposessprites.py`: walk, run + charge (same art), crouch, coil, jump, bite, roar, slash (claw rake). 13 tests pass.

## Brachiosaurus defender poses (animal 15)
`brachiosaurusposessprites.py`: walk, crouch (grazing), defend (alert freeze), stomp (+coil), charge (+run), swat (+slash, tail swing), rear (+roar, rear-up bellow), trample (spare). Needs scenes to set `defend/stomp/charge/swat/rear` keys (not wired yet). Cut fix: grey body = grey sheet bg, so cut.py fills enclosed holes (binary_fill_holes) and zeroes bg-colour only outside. 13 tests pass.

## Bear-crab action poses (animal 16)
`bearcrabposessprites.py`: walk, run (+charge), crouch, jump, slash (+swipe, claw swipe), roar. No coil/bite: sheet poses 4 and 8 were upright werewolf-like, skipped (rule: no human-like traits). 13 tests pass.

## Nuckelavee action poses (animal 17)
`nuckelaveeposessprites.py`: walk, run(+charge), crouch, coil, jump, bite, roar(+rear, rearing scream), stomp(+slash). Cut fix: pixels within 30 of the sheet grey become transparent (animal is brown) to remove grey blobs behind spines/antlers. 13 tests pass.

## Alligator action poses (animal 18)
`alligatorposessprites.py`: walk, run, crouch (flat ambush), coil (C-shape, faces camera), jump (+bite, lunge), roll (belly-up death roll, spare), roar, slash (+swat, tail whip). Grey body on grey sheet -> uses the fill-holes cut. 13 tests pass.

## Tiger-moth action poses (animal 19)
`tigermothposessprites.py`: all 8 (walk, run, crouch, coil, jump (wing-beat leap), bite, roar (wings spread), slash). Known flaw: the far wing is a bit blotchy (its colour is close to the grey sheet, so the grey knockout nibbles it). 13 tests pass.

## Crocodile action poses (animal 20)
`crocodileposessprites.py`: all 8 (walk, run, crouch, coil, jump, bite, roar, slash(+swat tail whip)). Known: the half-way blend (anticipate 0.5) shows vertical striping on the body, from the OLD crocodile walk sprite under warp, not the pose art. 13 tests pass.

## Wolf-snake action poses (animal 21)
`wolfsnakeposessprites.py`: all 8 (walk, run, crouch, coil (S-curve, head toward camera), jump, bite, roar (hissing howl), slash (tail lash + claw swipe)). 13 tests pass.

## Elephant-beetle defender poses (animal 22)
`elephantbeetleposessprites.py`: walk, crouch (foraging), defend (alert freeze, trunk up), stomp (+coil), charge (+run), swat (+slash, horn sweep, head-on view), roar (+rear, trumpet), cower (shell shield). Scenes must set `defend/stomp/charge/swat/rear/cower` (not wired yet). Cut: fill enclosed holes, then knock out only pixels within 14 of sheet grey. 13 tests pass.

## Zebra-eel PREY poses (animal 23)
`zebraeelposessprites.py`: walk, crouch (grazing), defend (+coil, alert freeze), dodge (startled rear-up), flee (+run, full flight), jump (leaping escape), cower, swat (+slash, back-kick). Prey keys `dodge/flee/cower/defend` not yet set by scenes (wiring pending). 13 tests pass.

## Hyena-vulture action poses (animal 24)
`hyenavultureposessprites.py`: all 8 (walk, run, crouch, coil, jump (wing leap), bite (beak tearing a small carcass), roar (cackle), slash(+swipe)). 13 tests pass.

## PACKAGE 2 (everything after nightreel_update.zip) -- files to replace/add in the repo root
toon.py (newer), NIGHTREEL_HANDOFF.md, and these pose files: kitsune, triceratops, tiger, wendigo, stegosaurus, nightstalker, chupacabra, spinosaurus, cheetahjelly, ammit, brachiosaurus, bearcrab, nuckelavee, alligator, tigermoth, crocodile, wolfsnake, elephantbeetle, zebraeel, hyenavulture (all `<name>posessprites.py`).

## Elephant (parent) defender poses (animal 25) -- PACKAGE 3 (after nightreel_update2.zip)
`elephantposessprites.py`: walk, defend (alert, trunk up), stomp (+coil), charge (+run; just a trot, weak), swat (+slash, tusk sweep, head-on), roar (+rear, trumpet). Skipped: pose 2 (same as walk) and pose 8 (weak trunk slam). 13 tests pass.

## Bear (parent) alpha poses (animal 26)
`bearposessprites.py`: all 8 (walk, run(+charge), crouch (just a lowered walk), coil, jump (pounce), bite, roar, slash(+swipe)). Known flaws: poses 1/3/4 are similar; the watermark star sat on the slash pose's front paw, so its paw is partly eaten (faint outline left); the half-way blend into the OLD bear walk shows a stray yellow bit. 13 tests pass.

## Cheetah (parent) alpha poses (animal 27)
`cheetahposessprites.py`: walk, run (stretched gallop), charge/gallop (gathered gallop), crouch, coil, jump (leap), bite, slash(+swipe). The old cheetah walk sprite is much cruder than these poses (a painted walk would help). 13 tests pass.

## Zebra (parent) PREY poses (animal 28)
`zebraposessprites.py`: walk, crouch (graze), defend (+coil, alert), dodge (+rear, startled rear-up), flee (+run, gallop), jump (leaping escape), cower, swat (+slash, back-kick). Ground shadows trimmed below the hooves; watermark star removed by hand; faint pale speckle remains along some body edges. 13 tests pass.

## PACKAGE 3 (after nightreel_update2.zip): toon.py, NIGHTREEL_HANDOFF.md, elephantposessprites.py, bearposessprites.py, cheetahposessprites.py, zebraposessprites.py

## Hyena (parent) alpha poses (animal 29) -- PACKAGE 4 (after nightreel_update3.zip)
`hyenaposessprites.py`: walk, run(+charge), crouch, coil, jump, bite. NO roar/slash: sheet poses 7 and 8 were upright werewolf-like (human arm, distorted face), skipped per the no-human-traits rule. Ask Gemini for four-legged roar and swipe later. The half-way blend into the OLD hyena walk shows ghosting. 13 tests pass.

## Leopard (parent) alpha poses (animal 30) -- PACKAGE 4
`leopardposessprites.py`: all 8 (walk, run(+charge), crouch, coil, jump, bite, roar, slash(+swipe)). Watermark star removed by colour test. 13 tests pass. PACKAGE 4 = toon.py, NIGHTREEL_HANDOFF.md, hyenaposessprites.py, leopardposessprites.py (+ later animals).

## Panther (parent) alpha poses (animal 31) -- PACKAGE 4
`pantherposessprites.py`: walk, run(+charge), crouch, coil, jump (+slash, +swipe: claws spread), bite, roar. Sheet pose 8 skipped (both front legs raised like arms). 13 tests pass.

## Rhino (parent) defender poses (animal 32) -- PACKAGE 4
`rhinoposessprites.py`: walk, crouch (graze), defend (alert), stomp (+coil), charge (+run, leap), swat (+slash, horn reach), roar (+rear), cower (head-lowered stand). Known: thin teal cracks (tiny holes) in the grey skin in some poses (grey body on grey sheet); roar pose draws small fangs. 13 tests pass.

## Deer (parent) PREY poses (animal 33) -- PACKAGE 4
`deerposessprites.py` (from the 2nd Gemini sheet): walk, crouch (graze), defend (+coil, alert), dodge (startled leap), flee (+run), jump (bounding escape), cower, swat (+slash, antler jab). NOTE: scale S must be set against the NATIVE sprite frame size (deer 380x450), NOT the 2x reference picture (first attempt was 2x too big). 13 tests pass.

## Fox (parent) trickster poses (animal 34) -- PACKAGE 4
`foxposessprites.py` (8 poses): walk, run, crouch (stalk), coil (mousing wind-up), jump (high pounce), bite, dodge (startled twist), defend (alert freeze). Watermark star removed by colour test. 13 tests pass.

## PACKAGE 4 contents: toon.py, NIGHTREEL_HANDOFF.md, hyenaposessprites.py, leopardposessprites.py, pantherposessprites.py, rhinoposessprites.py, deerposessprites.py, foxposessprites.py

## Porcupine (parent) defender poses (animal 35) -- PACKAGE 5 (last parent)
`porcupineposessprites.py`: walk, crouch (forage), coil (alert), defend (quills raised), stomp, cower (backward charge, head turned away), swat (+slash, tail rattle, faces camera), run (+flee, scurry). Poses 1/3/5 are similar. The watermark star on the scurry pose's front leg was inpainted, leaving a soft smudge on that paw. 13 tests pass.

## STATUS after animal 35: all 35 animals have pose sheets except Baba Yaga (human). TO DO: (1) bot run to verify; (2) wire scene keys (sting, swipe, howl, dodge, flee, cower, defend, charge, rear, stomp, swat); (3) hyena roar/slash sheet; (4) lion leftovers.

## Seamless-motion fix (2026-12-15, package 6)
Found from the owner's two videos + logs:
- Ghost/see-through flashes of a bigger, different lion over the hybrid (1-3 frames, repeating): the old walk picture was cross-faded with the new painted pose; different size, colour and art, and the pose state flickered around thresholds.
- Fixed in toon.py: `_pose_smooth` (one smooth weight per creature, min hold, no flicker, one pose at a time), `_pose_scale_k` (poses scaled to the walker's size by body area, lion excluded), `_match_walk_to_poses` (old walk frames colour-matched to the painted `walk` pose), sharper short dissolve in `_pose_blend`.
- requirements.txt now has scipy (log 2 showed "edge clean skipped: No module named scipy" ~1200 times).
- STILL TO DO: only the lion has a real rigged walk; others still use old 8-pose walk frames. Mixed hr/lo/fast render tiers per scene (time budget) make scenes look different. Wire scene keys (sting, swipe, howl, dodge, flee, cower, defend, charge, rear, stomp, swat). Log 2: model gemini-2.5-flash gives 404.

## Own walk cycles (package 7)
Owner: "I don't want to keep asking Gemini - you do it." Walk cycles are now made from each animal's painted `walk` pose with `newwalk.py` (mesh-warp rig, same as rigwalk, joints hand-placed on the painted pose: legs HN,HF,FN,FF = [hip,knee,hock,toe]). It writes `<name>sprites.py` and adds gait/feet to `newwalkdata.json`, which toon.py loads over GAIT/FEET/FOOT_W.
DONE: dreadmane (the Lion+Scorpion hybrid). TO DO: every other animal with a pose sheet (same recipe; old walk frames stay until redone). Old dreadmane walk kept as /tmp copy only; not needed.


## Stage 3 (production-safety work) -- integrated as a Stage-3-ONLY patch (prepared 30 Dec 2026, awaiting owner approval to apply)
Scope in production: hybrid picker boundary (34 approved fallback pairs + painted pairs, `NIGHTREEL_HYB_BOUNDARY`, D-1 stays documented), plan receipt/integrity, 20 h freshness, 12-character override, same-run check, tombstone, publish-before-build, pair guard, D-2 (missing variety.py). Tests: tests/test_hyb_boundary.py, test_plan_freshness.py, test_stale_plan_guard.py, test_tombstone.py, test_d2_variety_unavailable.py (+ tests/stage3_fixtures/, hyb_boundary/ data). Reports: docs/stage3/.
NOT included: the painted POV triceratops scale 0.70 (needs the Stage 2 painted-dinosaur code, which production does not have), all other Stage 2 changes (naturestories.py, painted rivals/prey/dino/folklore theropod, nature formats, scene redo/reuse switches), the `variety_memory.json` line in the workflows.
`tests/test_stage2_variety.py` got the Stage 3 edit (the old-picker simulation runs with NIGHTREEL_HYB_BOUNDARY=0).
The sections below were written in the development copy and keep their original wording ("dev copy only"); where they mention the POV triceratops or Stage 2, read the scope above.

## Stage 3 D3 Step A - plan receipt, 20 h freshness, publish-before-build (29 Dec 2026, DEV COPY ONLY, not in production)
Problem: a failed Plan step left an old `plan/plan.json` that the Build step could happily make and upload again; and `daily.yml` built even when `git push` of the plan failed.
What changed (files: `make_short.py`, `variety.py`, `.github/workflows/daily.yml`, `.github/workflows/build.yml`, new tests):
- `plan_main` writes `plan/plan_receipt.json` LAST (after plan.json, vmem, history), atomically; it is deleted at the start of each planning attempt. Fields: schema, plan_sha256, created_utc, run_id/attempt, series, key, episode.
- `build_main` calls `plan_check_or_exit` first (all series). Integrity checks that can NEVER be overridden: I1 receipt exists, I2 valid format, I3 hash equals plan.json bytes, I4 date not in the future, I5 key is in history.json, I6 (daily job only, `NIGHTREEL_REQUIRE_SAME_RUN=1`) receipt made by this run id + attempt. Freshness F1: plan older than 20 h (`NIGHTREEL_PLAN_MAX_AGE_H`) is refused.
- Deliberate rebuild of an old plan: set `NIGHTREEL_ALLOW_OLD_PLAN` (build.yml input `allow_old_plan`) to the first 12 characters of that plan's hash (the refusal message prints it). Bypasses F1 only. "1" or any other value is refused. Plans without a receipt (old format) are refused: run Plan again. There is no tombstone yet (Step B, needs separate approval).
- `build_with_story_fit` restamps the receipt after it shortens a story, so the safe-mode retry (new process) still passes.
- Separate pair guard `variety.pair_allowed` in `build_main`: a hybrid plan whose pair is not painted/approved is refused (switch `NIGHTREEL_HYB_BOUNDARY=0`).
- `daily.yml` save step: add plan + history (+variety_memory), commit, then up to 3 x (`git pull --rebase && git push`) with 10/20/30 s waits; if all fail the step fails, so the Build and upload steps are skipped (no more `|| echo`).
Rollback switches (independent, each read through one function on every use): `NIGHTREEL_PLAN_FRESHNESS=0` = no receipt written, nothing checked; `NIGHTREEL_HYB_BOUNDARY=0` = no pair guard / boundary. The workflow change (retry/fail on push) has no switch: revert `daily.yml` from the before_stepA snapshot.
Known limits: a plan under 20 h old left by a failed Plan step can still be rebuilt (documented residual; Step B tombstone would close it); the "skipped build when save fails" behaviour is GitHub's default step logic and must be confirmed in one real run; the first build after deployment needs a fresh Plan because the committed plan has no receipt.
Tests: `tests/test_plan_freshness.py`, `tests/test_stale_plan_guard.py` (runs the real save-step text against local bare git remotes).


## Stage 3 D3 Step B - tombstone (29 Dec 2026, DEV COPY ONLY, not in production)
Adds to Step A (nothing in Step A was removed or weakened; 20 h limit unchanged):
- `plan/plan_failed.json` = `{schema 1, invalidates_plan_sha256, failed_utc, run_id, failed_step: plan|save}`. It names the exact plan (hash of the plan on the REMOTE branch) that a later failed planning/saving attempt invalidated.
- New workflow step "Record that planning failed (best effort)" (id `tombstone`) in `daily.yml` and `plan.yml`, placed after the save step; the plan and save steps got ids `plan` / `save`. Condition: `failure() && (steps.plan.outcome == 'failure' || steps.save.outcome == 'failure')`, so it never runs when only the build fails. `continue-on-error: true`, script always ends `exit 0`. It fetches the remote branch, `git reset --hard origin/<branch>` (discards partly staged plans and unpushed local commits), hashes the remote plan, stages ONLY `plan/plan_failed.json`, commits, and tries `pull --rebase` + `push` three times. If publishing fails it prints a warning that the 20 hour limit remains the protection.
- Build rule F2 (in `plan_receipt_check`): a valid tombstone whose hash equals the current plan's hash refuses the build. A tombstone for a different hash is ignored; a damaged tombstone is ignored (logged). F2 belongs with F1 (freshness): the 12-character plan-specific override bypasses F1/F2 for that exact plan and NEVER integrity checks I1-I6.
- Rollback: `NIGHTREEL_PLAN_FRESHNESS=0` switches off receipts, F1 and F2 (tombstone files are then ignored); `NIGHTREEL_HYB_BOUNDARY=0` is independent. The workflow step has no switch: revert `daily.yml` / `plan.yml` from `snapshots/before_stepB`; a leftover `plan_failed.json` is harmless (matches one old hash only).
- Not verified locally: real GitHub Actions evaluation of the step condition/outcomes, the step actually running after a failure, push permissions with `GITHUB_TOKEN`. Needs one owner-triggered run (see Step A/B report).
- Tests: `tests/test_tombstone.py` (T18-T24 plus extras). `tests/test_stale_plan_guard.py` T32 for plan.yml now compares the pre-existing steps (Step B adds ids and one step).


## Stage 3 final audit corrections (30 Dec 2026, DEV COPY ONLY)
- **Current status of D3:** Step A accepted; Step B implemented and verified locally; combined audit = PASS WITH RISKS (`stage3_planning/STAGE3_COMBINED_FINAL_AUDIT.md`, kept unchanged as the historical audit). Earlier sections above that say "Step B not started"/"no tombstone yet" describe the state at that time. Nothing is pushed or in production; production integration needs its own approval.
- **D-2 fixed (`make_short.py`):** root cause: `pick_idea` and the `build_main` pair guard treated "variety.py could not be imported" (`VAR is None`) as "boundary on" without looking at `NIGHTREEL_HYB_BOUNDARY`, so the rollback switch could not work in that case. New `hyb_boundary_enabled()`: answer comes from `variety.hyb_boundary_on()` (the single reader) when variety.py is loaded; only when it is not loaded the variable is read directly (default ON = fail closed). `pick_idea` and the guard use it. Boundary on + no variety.py: picking and hybrid builds still stop with a clear message. `NIGHTREEL_HYB_BOUNDARY=0` + no variety.py: the legacy picker runs and the pair guard is off. No new exception handler; approved-pair rules, freshness, receipt, tombstone and override unchanged; independent of `NIGHTREEL_PLAN_FRESHNESS`. Test: `tests/test_d2_variety_unavailable.py`. `tests/test_hyb_boundary.py` property "make_short.py does not read the variable itself" was updated to "only inside `hyb_boundary_enabled`, only when VAR is None".
- **Baseline wording:** the original `baseline_tests.json` has 60 files (15 failing); the first Stage 3 full run had 77 files, later runs 79 (Step A), 80 (Step B), 81 (D-2 correction). The same 15 files fail in every full run; no new failing file. The 60-file baseline and the larger runs are different file sets.
