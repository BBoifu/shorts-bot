# Stage 2 report: creature selection and story variety (DEV ONLY, nothing integrated)
Base: `step4a` dev repo (production + dev steps 1-4a). Wolf gallop project, production and the approved walk were not touched. Stage 3 not started.

## 1. Corrected inventory (37 unique painted creatures, each in one category)
| Category | Count | Members |
|---|---|---|
| Ordinary painted animals | 16 | alligator, bear, cheetah, crocodile, deer, elephant, fox, hyena, leopard, lion, panther, porcupine, rhino, tiger, wolf, zebra |
| Dinosaurs / prehistoric (painted) | 5 | brachiosaurus, spinosaurus, stegosaurus, triceratops, trex |
| Painted folklore creatures | 7 | ammit, babayaga, blackshuck, chupacabra, kitsune, nuckelavee, wendigo |
| Painted hybrids | 9 | dreadmane (lion+scorpion), nightstalker (wolf+owl), cheetahjelly, bearcrab, tigermoth, wolfsnake, elephantbeetle, zebraeel, hyenavulture |
| Procedural folklore bodies | 14 | beast, arachnid, serpent, wraith, owlman, crawler, hollow, djinn, dragon, theropod, swarm, tendril, orb, bloom (stalker banned) |
| Other procedural | - | chimera (any sensible pair of 32+ animals), swim, float/hover kinds, fly_scene creatures |
My Stage 1 "30" counted dreadmane and nightstalker twice (and lionwalk is only a second walk set of lion). The test `inventory: every sprite file on disk is listed exactly once` checks this against the files.

## 2. What changed (changed-file list)
- NEW `variety.py`: inventory, anatomy rules for procedural hybrids, place fit, hybrid picker, balanced picker, story-concept generator, concept memory lines.
- `make_short.py` (dev): `pick_idea` uses the new picker; 18 new places (12 -> 30); folklore animal list 10 -> 16 (added tiger, leopard, panther, hyena, alligator, deer: all have a painting and real legends); body choice balanced over the last 12 folklore episodes; soft "animals not used lately" hint in the prompt; story concept block added to every story prompt via `variety_hint()`; `concept|` memory lines in history.json.
- `toon.py` (dev): 4 lines add `hyb2/` to the import path so all 9 painted hybrids load (production loads only 2).
- NEW `tests/sim_stage2.py`, `tests/test_stage2_variety.py`.
- Switches: `NIGHTREEL_VARIETY=0` (old selection and prompts), `NIGHTREEL_HYB2=0` (old hybrid loading). Verified: with both off, PLACES=12, FOLK_ANIMALS=10, 2 painted hybrids.
- Rollback hazard: after a run, history.json contains `concept|...` lines. Old production code (before this change) would count them as stories and break the hybrid/folklore alternation. Roll back with the switch, not by reverting the files, or delete those lines first.

## 3. How selection works now
Hybrids: ~50-60% of hybrid episodes use one of the 9 painted hybrids, the rest use a procedural pair that passes anatomy rules (compatible body plans, size within 2 steps, same animal never). Painted hybrids are never blocked; a natural home is favoured. Rules: no pair twice in the last 12, no parent animal from the last 3 hybrids or from the last 2 folklore videos, no place in the last 4, least-used pairs and places weighted up. Procedural pairs need a natural home or an alien place; water animals need water.
Folklore: bodies chosen least-used-first over the last 12, never in the last 3 (where the pool allows); animal hint = 3 least-used of 16 across both series.
Story concept (new): six axes (premise 14, creature drive 12, main event from the place, other creature 6, progression 6, ending 8) chosen with recency rules and compatibility by creature class and place; written into the prompt as a creative angle that never overrides the legend facts, plot shape or word limit.

## 4. Tests (actually run, no Gemini)
`tests/test_stage2_variety.py`: 33 checks, ALL PASS (output in `stage2_test_output.txt`). `tests/sim_stage2.py`: simulation using the real `pick_idea`, `folk_variety` and concept code; full numbers in `sim_results.json`.
| 300-episode run from the real history (150 hybrid + 150 folklore) | OLD (production logic) | NEW |
|---|---|---|
| Result | **crashes at episode 107: "Ran out of unused ideas"** | no crash |
| Distinct hybrid pairs | 2 (lion+scorpion 27, owl+wolf 26) | 71, all 9 painted used 7-10 times each |
| Top single pair share | 51% | 6.7% |
| Pair repeated within last 12 hybrids | 51 times | 0 |
| Same place within last 4 hybrids | 9 | 0 |
| Distinct folklore animals | 10 allowed, top 17% | 16 allowed, all used, top 9.3% |
| Distinct body shapes | 12 | 14 (top share 12%) |
| Nonsensical procedural pairs / water animal on dry place | 0 (none were procedural) | 0 / 0 |
| Same animal in adjacent videos | 15 | 2 |
| Same folklore body within last 3 folklore | 7 | 12 (see limits) |
| Distinct places used | 12 | 30 |
30-episode run from the real history (what you would see next): NEW 15 different hybrid pairs in 15 hybrid episodes (9 painted-hybrid share 60%), 9 folklore animals, 11 body shapes, 15 places; OLD: 2 pairs, 7 animals, 9 bodies, 12 places. Story concepts: 30 of 30 episodes had a different combination; every premise appears (top premise 8.7%), endings, progressions and encounters spread evenly (top shares 14%, 17%, 18%).
Not just swapping one group for another: top-3 hybrid pairs 21% (painted hybrids take half by design, ~5.5% each), top-3 folk animals 29% vs 31% for pure random picking, no animal above 9.3%.
Existing tests: 41 of 50 pass in stage2; the 9 failures (test_budget, test_cutaways, test_physics, test_quality, test_river, test_scene_memory, test_skin, test_vista, test_voice) fail identically in the step4a baseline, so they are not new. (A first parallel run was partly killed by memory; I re-ran those 9 one by one in both copies.)

## 5. NOT tested / needs a real GitHub Actions run
- **Story quality is NOT validated.** No story was generated. I do not know if Gemini follows the concept block or the animal hint, or if a concept ever hurts a story. Sample concepts looked plausible but they were only read, not turned into stories.
- Whether Gemini's animal choice matches the legend and the body (existing behaviour: animal and body are chosen independently, e.g. a tiger legend can get an arachnid body). The simulation assumes Gemini follows the hint 70% of the time; hybrid choices assume nothing.
- The 7 newly reachable painted hybrids load (frames, poses, gait entries) but I did NOT render an episode with them. They were never in production; they may show art or movement problems. Same for the 18 new places: their backdrop prompts and ambience search queries were never run.
- The new folklore animals tiger, leopard, panther, alligator use the existing "dark painted animal" path; resolves to a painting in tests, not rendered here.
- Painted hybrid + place: a hybrid may still appear in a place that is not its natural home (weight 0.5-0.6 vs 3). That is allowed on purpose (your painted hybrids are never blocked).

## 6. Known limits and decisions I need from you
1. **Dinosaurs (5) and rhino, porcupine have no way to be the main creature yet.** Prehistoric stories are fixed scripted scenes (7 plots) that pick their own visuals; letting trex/triceratops/stegosaurus/brachiosaurus star needs scene work that depends on their movement (Stage 3). Rhino, porcupine (and zebra, elephant outside their hybrids) have no legend-style story format. Decision: add a non-horror "wild animal" story format for them, or leave them as supporting animals?
2. Procedural hybrids are code-drawn chimeras, so most hybrid episodes will not use your painted art: 9 painted pairs cover about half. More painted hybrids need new sheets.
3. Folklore bodies are still 14 templates; only `beast` uses paintings. More body variety needs new drawings (Stage 3).
4. Same folklore body inside the last 3 folklore episodes still happens 8% of the time because some story types allow only 1-2 bodies.
5. Prehistoric plot templates (7) were not touched; only the concept block is added to them.
