"""Stage 2 (dev): creature selection and story-concept variety for NightReel. Pure Python (no heavy imports) so it can be tested fast.
Everything here is switched by NIGHTREEL_VARIETY (default ON in this dev copy; =0 restores the old behaviour in make_short.py)."""
import math
import os
import random
import re
from collections import Counter

# ---------------------------------------------------------------- reconciled inventory (unique names, one category each)
ORDINARY_PAINTED = ("alligator", "bear", "cheetah", "crocodile", "deer", "elephant", "fox", "hyena", "leopard", "lion", "panther", "porcupine",
                    "rhino", "tiger", "wolf", "zebra")                                     # 16   (lionwalk = a second walk set of lion, not a creature)
DINOSAURS = ("brachiosaurus", "spinosaurus", "stegosaurus", "triceratops", "trex")        # 5
PAINTED_FOLKLORE = ("ammit", "babayaga", "blackshuck", "chupacabra", "kitsune", "nuckelavee", "wendigo")   # 7
PAINTED_HYBRIDS = {"dreadmane": ("lion", "scorpion"), "nightstalker": ("wolf", "owl"), "cheetahjelly": ("cheetah", "jellyfish"),
                   "bearcrab": ("bear", "crab"), "tigermoth": ("moth", "tiger"), "wolfsnake": ("snake", "wolf"),
                   "elephantbeetle": ("beetle", "elephant"), "zebraeel": ("eel", "zebra"), "hyenavulture": ("hyena", "vulture")}   # 9
PROCEDURAL_FOLKLORE = ("beast", "arachnid", "serpent", "wraith", "owlman", "crawler", "hollow", "djinn", "dragon", "theropod",
                       "swarm", "tendril", "orb", "bloom")                                # 14 (+ "stalker": banned, never picked)
OTHER_PROCEDURAL = ("chimera (any sensible pair of the animal list)", "swim", "float/hover kinds", "fly_scene creatures")


def inventory():
    return {"ordinary_painted_animals": list(ORDINARY_PAINTED), "dinosaurs_prehistoric": list(DINOSAURS),
            "painted_folklore": list(PAINTED_FOLKLORE), "painted_hybrids": list(PAINTED_HYBRIDS),
            "procedural_folklore": list(PROCEDURAL_FOLKLORE), "other_procedural": list(OTHER_PROCEDURAL)}


# ---------------------------------------------------------------- animals: body group, size (1 tiny .. 5 huge), where they live
G = dict
ANIMAL = {
    # land predators
    "cheetah": G(g="cat", s=3, h={"savanna", "desert"}), "wolf": G(g="cat", s=3, h={"forest", "arctic", "mountain", "savanna"}),
    "lion": G(g="cat", s=4, h={"savanna", "desert"}), "tiger": G(g="cat", s=4, h={"jungle", "forest", "swamp"}),
    "fox": G(g="cat", s=2, h={"forest", "arctic", "desert", "mountain"}), "hyena": G(g="cat", s=3, h={"savanna", "desert"}),
    # big land animals
    "bear": G(g="big", s=4, h={"forest", "mountain", "arctic"}), "polar bear": G(g="big", s=4, h={"arctic"}),
    "elephant": G(g="big", s=5, h={"savanna", "jungle"}), "gorilla": G(g="big", s=4, h={"jungle", "mountain"}),
    "camel": G(g="big", s=4, h={"desert"}), "zebra": G(g="big", s=4, h={"savanna"}),
    # reptiles / amphibians
    "crocodile": G(g="rept", s=4, h={"swamp", "river", "jungle", "savanna"}), "lizard": G(g="rept", s=2, h={"desert", "jungle", "volcano"}),
    "gecko": G(g="rept", s=1, h={"desert", "jungle", "cave"}), "chameleon": G(g="rept", s=2, h={"jungle", "forest"}),
    "turtle": G(g="rept", s=3, h={"swamp", "river", "ocean", "jungle"}), "snake": G(g="rept", s=3, h={"desert", "jungle", "swamp", "savanna"}),
    "frog": G(g="amph", s=1, h={"swamp", "jungle", "river"}), "axolotl": G(g="amph", s=1, h={"swamp", "river"}, water=True),
    # birds and bats
    "owl": G(g="bird", s=2, h={"forest", "mountain", "arctic", "desert"}), "eagle": G(g="bird", s=3, h={"mountain", "desert", "forest"}),
    "hummingbird": G(g="bird", s=1, h={"jungle", "forest"}), "penguin": G(g="bird", s=3, h={"arctic", "ocean"}),
    "vulture": G(g="bird", s=3, h={"desert", "savanna", "mountain"}), "bat": G(g="bat", s=2, h={"cave", "jungle", "forest", "desert"}),
    # insects, arachnids, crustaceans
    "ant": G(g="insect", s=1, h={"desert", "jungle", "forest", "savanna"}), "dragonfly": G(g="insect", s=1, h={"swamp", "river", "jungle"}),
    "moth": G(g="insect", s=1, h={"forest", "jungle", "cave"}), "beetle": G(g="insect", s=1, h={"desert", "forest", "jungle", "volcano"}),
    "spider": G(g="arach", s=1, h={"forest", "cave", "jungle", "desert"}), "scorpion": G(g="arach", s=1, h={"desert", "cave", "savanna"}),
    "crab": G(g="crust", s=1, h={"ocean", "swamp", "river"}),
    # water animals
    "octopus": G(g="aqua", s=3, h={"ocean"}, water=True), "jellyfish": G(g="aqua", s=2, h={"ocean"}, water=True),
    "shark": G(g="aqua", s=4, h={"ocean"}, water=True), "whale": G(g="aqua", s=5, h={"ocean", "arctic"}, water=True),
    "seal": G(g="seal", s=3, h={"arctic", "ocean"}), "eel": G(g="aqua", s=2, h={"ocean", "river", "swamp"}, water=True),
}
LAND_GROUPS = {"cat", "big", "rept", "amph", "bird", "bat", "insect", "arach", "crust", "seal"}
_OK = [("cat", "cat"), ("cat", "big"), ("big", "big"), ("cat", "bird"), ("cat", "bat"), ("cat", "rept"), ("cat", "arach"), ("big", "bird"),
       ("big", "rept"), ("big", "seal"), ("cat", "seal"), ("rept", "rept"), ("rept", "amph"), ("rept", "bird"), ("rept", "arach"), ("rept", "insect"),
       ("amph", "amph"), ("amph", "insect"), ("amph", "aqua"), ("bird", "bird"), ("bird", "bat"), ("bird", "insect"), ("bird", "arach"),
       ("bat", "insect"), ("bat", "arach"), ("bat", "rept"), ("insect", "insect"), ("insect", "arach"), ("arach", "arach"), ("arach", "crust"),
       ("crust", "crust"), ("crust", "aqua"), ("crust", "rept"), ("aqua", "aqua"), ("seal", "aqua"), ("seal", "bird"), ("rept", "aqua"), ("seal", "rept")]
OK_GROUP = {tuple(sorted(p)) for p in _OK}


def sensible_pair(a, b):
    """A procedural hybrid must make anatomical sense: compatible body plans, sizes no more than two steps apart, and not the same animal."""
    if a == b or a not in ANIMAL or b not in ANIMAL:
        return False
    A, B = ANIMAL[a], ANIMAL[b]
    if tuple(sorted((A["g"], B["g"]))) not in OK_GROUP:
        return False
    if abs(A["s"] - B["s"]) > 2:
        return False
    return True


# ---------------------------------------------------------------- places: what each one is (tags) and the extra places added in this stage
# place tuple = (name, background description, ambience search, light on the creature, colour grade)  (same shape as PLACES in make_short.py)
NEW_PLACES = [
    ("the African savanna at dusk", "golden grassland with acacia trees under a huge orange sunset", "savanna night ambience", "low warm sunset light with long shadows", "warm"),
    ("a dense tropical jungle", "thick green jungle with hanging vines and shafts of light", "jungle ambience", "dim green light through the canopy", "green"),
    ("a boreal forest in winter", "dark pines heavy with snow under a grey sky", "winter forest wind", "flat cold grey light", "cool"),
    ("the Arctic tundra", "a flat frozen plain with patches of snow and a low sun", "arctic wind", "pale low light with long blue shadows", "cool"),
    ("a coral reef", "a bright shallow reef with coral towers and drifting fish", "underwater ambience", "blue-green light rippling from above", "teal"),
    ("a kelp forest", "tall dark kelp swaying in murky green water", "underwater ambience", "dim green-gold light filtering down", "teal"),
    ("a canyon in the desert", "red rock walls and a dry riverbed under a harsh sun", "canyon wind", "hard orange sunlight with deep shadows", "red"),
    ("a cave full of glowing crystals", "a huge dark cave with faintly glowing crystals", "cave dripping ambience", "dim blue light from the crystals", "cool"),
    ("a misty mountain bamboo forest", "bamboo and fog on steep green slopes", "bamboo forest wind", "soft diffused green-grey light", "green"),
    ("a slow tropical river", "a wide brown river with mangrove roots and heat haze", "river jungle ambience", "hot hazy afternoon light", "green"),
    ("a rocky coast at night", "black cliffs and crashing waves under a full moon", "ocean waves night", "cold silver moonlight", "cool"),
    ("a salt flat under the stars", "a white cracked salt plain mirroring the night sky", "desert night wind", "pale starlight", "cool"),
    ("a high alpine meadow", "wildflowers on a steep slope below glaciers", "mountain wind birds", "bright thin mountain light", "cool"),
    ("a field of geysers and hot springs", "steaming turquoise pools and spouting geysers", "geyser steam ambience", "warm light through drifting steam", "warm"),
    ("a flooded forest at night", "tree trunks standing in black still water", "night swamp frogs", "dim blue moonlight on water", "green"),
    ("a glacier", "huge blue ice walls and crevasses", "ice cracking wind", "cold blue light reflected from the ice", "cool"),
    ("an abandoned ruined temple in the jungle", "moss-covered stone steps swallowed by roots", "jungle night ambience", "dim green light and mist", "green"),
    ("a rocky shore with tide pools", "wet black rocks, tide pools and sea spray", "ocean waves seagulls", "grey overcast light", "teal"),
]
PLACE_TAGS = {
    "the Sahara desert": {"desert"}, "Antarctica": {"arctic"}, "the deep ocean": {"ocean", "water"},
    "a land of active volcanoes": {"volcano"}, "Mars": {"alien"}, "the clouds of Venus": {"alien", "sky"},
    "an icy moon like Europa": {"alien", "arctic", "water"}, "a rainforest after a flood": {"jungle", "water", "swamp"},
    "a mountain peak above the clouds": {"mountain", "sky"}, "a planet with two suns": {"alien"},
    "a swamp full of toxic mud": {"swamp", "water"}, "the edge of a black hole": {"alien", "space"},
    "the African savanna at dusk": {"savanna"}, "a dense tropical jungle": {"jungle"}, "a boreal forest in winter": {"forest", "arctic"},
    "the Arctic tundra": {"arctic"}, "a coral reef": {"ocean", "water"}, "a kelp forest": {"ocean", "water"},
    "a canyon in the desert": {"desert", "savanna"}, "a cave full of glowing crystals": {"cave"}, "a misty mountain bamboo forest": {"forest", "mountain", "jungle"},
    "a slow tropical river": {"river", "jungle", "swamp", "water"}, "a rocky coast at night": {"ocean", "water"}, "a salt flat under the stars": {"desert"},
    "a high alpine meadow": {"mountain", "forest"}, "a field of geysers and hot springs": {"volcano", "arctic"},
    "a flooded forest at night": {"swamp", "water", "forest"}, "a glacier": {"arctic"},
    "an abandoned ruined temple in the jungle": {"jungle", "forest"}, "a rocky shore with tide pools": {"ocean", "water"},
}


def place_tags(name):
    return PLACE_TAGS.get(name, set())


def place_fit(animals, place):
    """0 = nonsense, 1 = acceptable (alien or neutral place), 3 = a natural home of at least one parent. Water-bound parents need water."""
    tags = place_tags(place)
    infos = [ANIMAL[x] for x in animals if x in ANIMAL]
    if any(i.get("water") for i in infos) and not ({"water", "ocean"} & tags):
        return 0
    if any(i["g"] in ("seal",) for i in infos) and not ({"water", "ocean", "arctic"} & tags):
        return 0
    home = any(i["h"] & tags for i in infos)
    if home:
        return 3
    if "alien" in tags or "space" in tags:
        # nothing that is bound to water, and no sea animals on dry alien rock
        return 1
    return 0.5 if any(i["g"] in ("bird", "bat", "insect") for i in infos) else 0


def _recent(history, pred, n):
    out = []
    for k in history:
        v = pred(k)
        if v:
            out.append(v)
    return out[-n:]


def _hybrid_key(k):
    if not isinstance(k, str) or k.startswith(("folk:", "scenes|", "track|", "concept|")) or "@" not in k:
        return None
    pair, place = k.split("@", 1)
    ab = pair.split("+")
    return (tuple(sorted(ab)), place) if len(ab) == 2 else None


# ---------------------------------------------------------------- Stage 3: hybrid selection boundary
# Owner decision (28 Dec 2026): generated (procedural) hybrid heroes may only come from the 34 pairs the owner reviewed and rated "provisional".
# The 26 pairs rated POOR and the 371 never-reviewed pairs are never used, not even as an emergency fallback.  Painted hybrids are always allowed.
# Source lists: hyb_boundary/approved_fallback_34.csv (and excluded_poor_26.csv).  NIGHTREEL_HYB_BOUNDARY=0 restores the old, unrestricted behaviour.

def hyb_boundary_on():
    """The single place that reads NIGHTREEL_HYB_BOUNDARY (read on every call, so make_short.py and this module can never disagree). Default: ON."""
    return os.environ.get("NIGHTREEL_HYB_BOUNDARY", "1") != "0"


APPROVED_FALLBACK_PAIRS = frozenset([
    ('ant', 'axolotl'), ('ant', 'eagle'), ('axolotl', 'frog'), ('axolotl', 'octopus'), ('bear', 'chameleon'), ('bear', 'cheetah'),
    ('beetle', 'snake'), ('beetle', 'turtle'), ('camel', 'chameleon'), ('camel', 'fox'), ('camel', 'hyena'), ('chameleon', 'polar bear'),
    ('chameleon', 'turtle'), ('cheetah', 'gecko'), ('crab', 'octopus'), ('crab', 'spider'), ('crocodile', 'eel'), ('dragonfly', 'snake'),
    ('eagle', 'gecko'), ('eel', 'shark'), ('elephant', 'penguin'), ('elephant', 'seal'), ('fox', 'seal'), ('fox', 'tiger'), ('frog', 'lizard'),
    ('frog', 'octopus'), ('gecko', 'hyena'), ('jellyfish', 'shark'), ('lion', 'lizard'), ('lion', 'tiger'), ('lizard', 'zebra'),
    ('octopus', 'whale'), ('scorpion', 'snake'), ('seal', 'whale'),
])


class NoValidHybridError(RuntimeError):
    """No allowed hybrid pair and place is left under the selection rules.  Raised instead of quietly picking something else."""


def pair_allowed(a, b, painted_pairs):
    """True for a painted pair or one of the 34 approved generated pairs (always True when the rollback switch NIGHTREEL_HYB_BOUNDARY=0 is set)."""
    if not hyb_boundary_on():
        return True
    pr = tuple(sorted((a, b)))
    return pr in {tuple(sorted(x)) for x in painted_pairs.values()} or pr in APPROVED_FALLBACK_PAIRS


# ---------------------------------------------------------------- hybrid selection
def hybrid_candidates(painted_pairs, places):
    """All (pair, place, weight_kind) combinations that make sense. painted_pairs: {name: (a, b)} that really load."""
    out = []
    pp = {tuple(sorted(v)): n for n, v in painted_pairs.items()}
    pairs = dict(pp)                       # pair -> painted name (None for procedural pairs)
    names = sorted(ANIMAL)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if sensible_pair(a, b) and tuple(sorted((a, b))) not in pairs:
                if hyb_boundary_on() and tuple(sorted((a, b))) not in APPROVED_FALLBACK_PAIRS:
                    continue                                       # not one of the 34 approved generated pairs
                pairs[tuple(sorted((a, b)))] = None
    return pairs, pp


def pick_hybrid(history, painted_pairs, places, rng=random, painted_share=0.6):
    """Returns (key, a, b, place_tuple, info). Painted hybrids first (about 60% of hybrid episodes), sensible procedural pairs for the rest.
    No parent animal from the last 3 hybrids, no pair twice in the last 12, and the least-used creature/place get the best chance."""
    past = [x for x in (_hybrid_key(k) for k in history) if x]
    recent_pairs = [p for p, _ in past[-12:]]
    recent_animals = Counter(x for p, _ in past[-3:] for x in p)
    for k in [k for k in history if isinstance(k, str) and k.startswith("folk:")][-2:]:      # the neighbouring folklore videos' animals count as recent too
        recent_animals[k.split(":", 2)[1]] += 1
    uses = Counter(p for p, _ in past)
    place_uses = Counter(pl for _, pl in past)
    place_recent = [pl for _, pl in past[-4:]]
    pairs, pp = hybrid_candidates(painted_pairs, places)
    want_painted = rng.random() < painted_share and bool(pp)

    def pool(painted_only):
        cands = []
        for pr, pname in pairs.items():
            if painted_only != (pname is not None):
                continue
            if pr in recent_pairs:
                continue
            if any(recent_animals[x] for x in pr):
                continue
            for pl in places:
                nm = pl[0]
                if nm in place_recent:
                    continue
                f = place_fit(pr, nm)
                if painted_only:
                    f = f if f else 0.6                    # the owner's painted hybrids are never blocked, but a natural home is favoured
                if f <= 0:
                    continue
                w = f / (1.0 + uses[pr]) ** 2 / (1.0 + place_uses[nm]) ** 1.5
                cands.append((pr, pname, pl, w))
        return cands
    c = pool(want_painted) or pool(not want_painted)
    if not c:
        if hyb_boundary_on():                                    # never relax the rules or reach outside the approved pairs: stop visibly
            raise NoValidHybridError(f"no allowed hybrid pair is available (approved pairs: {len(pairs)}, last {len(recent_pairs)} pairs and the parents of the last 3 are blocked)")
        recent_pairs.clear(); recent_animals.clear(); place_recent.clear()      # old behaviour (NIGHTREEL_HYB_BOUNDARY=0): relax the recency rules
        c = pool(True) or pool(False)
    tot = sum(x[3] for x in c)
    r = rng.random() * tot
    for pr, pname, pl, w in c:
        r -= w
        if r <= 0:
            break
    a, b = pr
    return f"{a}+{b}@{pl[0]}", a, b, pl, {"painted": pname, "fit": place_fit(pr, pl[0])}


# ---------------------------------------------------------------- folklore: which animal and which body
# animals that have a real legend tradition AND a painting (dark-folklore look) or a real painted monster
FOLK_ANIMALS_EXT = ["bull", "wolf", "bear", "fox", "snake", "owl", "lion", "cheetah", "crocodile", "bat",
                    "tiger", "leopard", "panther", "hyena", "alligator", "deer"]
BODY_FOR_ANIMAL = {"snake": ("serpent", "dragon"), "owl": ("owlman", "beast"), "bat": ("owlman", "beast"), "crocodile": ("beast", "serpent", "theropod"),
                   "alligator": ("beast", "serpent")}


def balanced_choice(options, recent, window=12, hard_block=3, rng=random):
    """Least-used first. The last `hard_block` picks are blocked while any other option exists; the rest is weighted 1/(1+uses)^2."""
    options = list(options)
    if not options:
        return None
    blocked = set(recent[-hard_block:])
    open_ = [o for o in options if o not in blocked] or options
    cnt = Counter(recent[-window:])
    w = [1.0 / (1 + cnt[o]) ** 2 for o in open_]
    return rng.choices(open_, weights=w)[0]


def balanced_order(options, recent, window=12, hard_block=3):
    """The options as a list: only those used least often in the last `window` picks, and not among the last `hard_block`."""
    options = list(options)
    cnt = Counter(recent[-window:])
    free = [o for o in options if o not in recent[-hard_block:]] or options
    m = min(cnt[o] for o in free)
    return [o for o in free if cnt[o] <= m + 0] or free


# ---------------------------------------------------------------- story concept
PREMISES = {
    "discovery": ("the creature finds something that was never meant to be found (a buried object, a hidden spring, a strange egg, a fallen meteor fragment) and must decide what to do with it", None),
    "survival": ("a hard season (drought, deep winter, flood, famine) pushes the creature to the edge, and what it does to live changes the land", None),
    "territory": ("the creature's ground is claimed by something else, and the story is the fight for one stretch of land", None),
    "migration": ("the creature must cross a dangerous distance to reach somewhere it has only sensed, and the journey is the story", {"land", "water", "sky"}),
    "encounter": ("an unexpected meeting with a creature that is neither prey nor rival, and neither understands the other", None),
    "exploration": ("the creature's curiosity leads it into a place no one of its kind has entered (a cave, a wreck, a crater, a ruin)", None),
    "mystery": ("something is wrong in the land (animals vanishing, lights, silence, strange tracks) and the creature is both the cause and the one who follows the clues", None),
    "protect": ("the creature guards something small or helpless (young, an egg, a spring, an old nest) against a bigger threat", None),
    "rivalry": ("two of a kind compete for one prize in a contest that is not only about strength", None),
    "outcast": ("the creature is driven out by its own kind and has to find where it belongs", None),
    "hunt_fails": ("a hunt goes wrong: the prey is cleverer, or the land itself turns against the hunter", {"predator"}),
    "ritual": ("a seasonal event only this creature takes part in (a gathering, a molt, a rite of the night) goes off its normal course", None),
    "guardian": ("the creature has watched over one place for a very long time, and today something comes to take it", None),
    "storm": ("a sudden natural event (storm, quake, eruption, whiteout, tide) forces creatures that would never meet into the same shelter", None),
}
MOTIVES = ["hunger it cannot ignore", "defending its territory", "protecting something small", "curiosity that overrides fear",
           "loneliness", "pride and the need to prove itself", "fear of something it cannot see", "thirst or cold", "a call it cannot explain",
           "revenge for something taken", "the instinct to follow its own kind", "guilt over an earlier mistake"]
EVENTS = {
    "indoor": ["the power cuts out for exactly one minute", "a sound from the floor above that should be empty", "a door that was locked is now open", "every light flickers in order, one after another", "a knock that repeats in a pattern"],
    "village": ["a bell that rings with no one near it", "every dog in the village falling silent at once", "a fire that starts in the wrong place", "a market night that goes wrong"],
    "road": ["a car that will not start", "fog on a road with no side turnings", "headlights that do not move", "a stranger waiting at the crossing"],
    "desert": ["a sandstorm that erases every landmark", "a mirage that leads somewhere real", "a dry well found at the worst moment", "heat so strong the ground shimmers"],
    "savanna": ["a grass fire racing downwind", "a river that is suddenly dry", "a stampede of something much bigger", "a night with no moon and no sound"],
    "arctic": ["a whiteout that hides the horizon", "thin ice that cracks underfoot", "a seal hole that is not what it seems", "a night that lasts too long"],
    "ocean": ["a current that drags everything one way", "a sound from the deep that stops all other sound", "a drifting wreck", "a storm that turns the surface black"],
    "water": ["a flood rising faster than anything can climb", "a whirlpool that appears from nowhere", "a tide that does not return", "a fog that swallows the shoreline"],
    "jungle": ["a flash flood through the undergrowth", "a tree that falls and opens the sky", "a silence that spreads from one side of the forest", "glowing spores in the dark"],
    "forest": ["a fire on the ridge", "a deep fog that muffles every step", "a snowfall that buries the tracks", "a branch breaking where nothing should be"],
    "swamp": ["a bubbling pool that does not stop", "mist that moves against the wind", "rising water at night", "lights over the mud"],
    "mountain": ["a rockslide", "a bridge of ice that is melting", "a thin air that makes every move slow", "an avalanche heard but not yet seen"],
    "cave": ["a tunnel that is longer than it should be", "a light that moves in the dark", "dripping that turns into a rhythm", "a ceiling that groans"],
    "volcano": ["an eruption that is early", "a river of lava changing course", "ash that blots out the sun", "ground that glows from below"],
    "river": ["a flood wave from upstream", "a log jam that blocks the only crossing", "water that suddenly turns still", "a shadow moving under the surface"],
    "alien": ["a meteor shower", "a gravity shift that lifts loose stones", "a double sunrise that burns the ground", "a signal from the sky", "a dust storm of glowing grains"],
    "space": ["a pulse of light from the dark", "a tide of gravity that bends the stars", "a silence heavier than the void"],
    "sky": ["a lightning storm all around", "a wall of cloud that closes in", "a downdraft that drops everything"],
    "volcano_alt": [],
}
OTHER_KINDS = {"predator": "a rival of its own kind", "prey": "a small animal that is more clever than it looks", "ally": "an unexpected helper from another species",
               "bystander": "a herd or flock that watches and keeps its distance", "stranger": "a creature of a kind it has never seen", "none": ""}
PROGRESSION = {"slow_build": "a slow build of small signs, then one sharp turn", "reversal": "it seems one way for most of the story, then the meaning flips",
               "chase": "a pursuit that keeps changing who is chasing whom", "standoff": "two sides facing each other while tension rises, ending in one move",
               "revelation": "the truth is held back and shown in the last third", "cycle": "the story ends where it began, but changed"}
ENDINGS = {"victory": "it wins, but the cost is visible", "truce": "an uneasy truce between old enemies", "loss": "a loss that stays with it",
           "unresolved": "the question is left open on purpose", "change": "the creature itself is changed by what happened",
           "escape": "it escapes, and something stays behind", "warning": "a warning for anything that comes after", "irony": "a quiet irony the creature does not see"}
STORY_AXES = ("premise", "motive", "event", "encounter", "progression", "ending")

CLASS_NOT_PREMISE = {"heavy": {"hunt_fails"}, "floating": {"migration"}, "limbless": set(), "swarm": {"outcast", "rivalry"}}
CLASS_NO_ENCOUNTER = {"swarm": {"ally"}, "floating": {"ally"}}


def creature_class(kind, animals=(), body=None):
    """predator / heavy / water / winged / limbless / floating / swarm / dino: a rough class used only for story compatibility."""
    if body in ("swarm",):
        return "swarm"
    if body in ("orb", "tendril", "wraith", "djinn", "bloom"):
        return "floating"
    if body in ("serpent",):
        return "limbless"
    if body in ("owlman", "dragon"):
        return "winged"
    if body in ("theropod",):
        return "dino"
    ai = [ANIMAL.get(a, {}) for a in animals]
    if any(i.get("water") for i in ai):
        return "water"
    if any(i.get("g") in ("big",) for i in ai) or any(a in ("brachiosaurus", "stegosaurus", "triceratops", "elephant", "rhino") for a in animals):
        return "heavy"
    if any(i.get("g") in ("bird", "bat") for i in ai):
        return "winged"
    return "predator"


def _concept_hist(history_concepts):
    return [c for c in history_concepts if c]


def make_concept(env_tags, cls, history_concepts, rng=random, rivals=()):
    """A creative angle for one story, built from six axes, never repeating the recent ones and compatible with the creature class and place.
    history_concepts: list of dicts (oldest first) from earlier episodes. Returns a dict with the six choices and a prompt text block."""
    hist = _concept_hist(history_concepts)

    def pick(axis, options, block=4, window=10):
        recent = [h.get(axis) for h in hist if h.get(axis)]
        return balanced_choice(options, recent, window=window, hard_block=block, rng=rng)
    prem_opts = [k for k, (txt, need) in PREMISES.items() if k not in CLASS_NOT_PREMISE.get(cls, set())
                 and (need is None or cls in need or ("predator" in need and cls in ("predator", "winged", "dino", "water")))]
    premise = pick("premise", prem_opts, block=4)
    # the event comes from the place the creature is in
    env_opts = []
    for t in sorted(env_tags):
        env_opts += EVENTS.get(t, [])
    if not env_opts:
        env_opts = ["a sudden storm", "a long silence", "a noise from nowhere"]
    event = pick("event", env_opts, block=3, window=14)
    motive = pick("motive", MOTIVES, block=4)
    enc_opts = [k for k in OTHER_KINDS if k not in CLASS_NO_ENCOUNTER.get(cls, set())]
    encounter = pick("encounter", enc_opts, block=2)
    prog = pick("progression", list(PROGRESSION), block=2)
    # the ending must not match the previous two, and not repeat the same (progression, ending) pair lately
    end_opts = [k for k in ENDINGS if not any(h.get("progression") == prog and h.get("ending") == k for h in hist[-12:])] or list(ENDINGS)
    ending = pick("ending", end_opts, block=3)
    c = {"premise": premise, "motive": motive, "event": event, "encounter": encounter, "progression": prog, "ending": ending, "class": cls}
    c["text"] = concept_text(c, rivals)
    return c


def concept_text(c, rivals=()):
    enc = OTHER_KINDS[c["encounter"]]
    if c["encounter"] in ("predator", "stranger", "prey") and rivals:
        enc = f"{enc} (for example {rivals[0]})"
    lines = [f"STORY CONCEPT (this video's own angle; it is what makes this story different from the others):",
             f"- Premise: {PREMISES[c['premise']][0]}.",
             f"- What drives the creature: {c['motive']}.",
             f"- The main event or complication: {c['event']}."]
    if enc:
        lines.append(f"- Another creature it meets: {enc}.")
    lines += [f"- How the story moves: {PROGRESSION[c['progression']]}.",
              f"- How it ends: {ENDINGS[c['ending']]}.",
              "Treat these as the creative angle, not as sentences to copy. They must not break any rule above: if a part clashes with the legend's facts, the plot "
              "shape or the word limit, keep the rules and adapt the angle. Never mention the concept itself. Quality of the telling comes first."]
    return "\n".join(lines)


# ---------------------------------------------------------------- concept memory lines inside history.json
CONCEPT_TAG = "concept|"


def concept_entry(series, episode, c):
    return f"{CONCEPT_TAG}{series}|{episode}|" + ",".join(f"{a}={c[a]}" for a in ("premise", "motive", "event", "encounter", "progression", "ending")
                                                        ).replace("|", "/")


def parse_concepts(raw):
    out = []
    for k in raw:
        if isinstance(k, str) and k.startswith(CONCEPT_TAG):
            parts = k.split("|", 3)
            if len(parts) == 4:
                d = {"series": parts[1]}
                for kv in re.split(r",(?=\w+=)", parts[3]):
                    if "=" in kv:
                        a, v = kv.split("=", 1)
                        d[a] = v
                out.append(d)
    return out


TYPE_ENV = {"sea": {"ocean", "water"}, "lake": {"water", "swamp"}, "river": {"river", "jungle", "water"}, "lava": {"volcano"}, "volcano": {"volcano"},
            "storm": {"sky", "mountain"}, "tsunami": {"ocean", "water"}, "quake": {"cave", "mountain"}, "temple": {"jungle", "forest"},
            "blight": {"forest", "swamp"}, "meteor": {"alien", "desert"}, "dragon": {"mountain", "volcano"}, "titan": {"forest", "mountain"},
            "basement": {"indoor"}, "camera": {"indoor"}, "nightshift": {"indoor"}, "monitor": {"indoor"}, "corridor": {"indoor"}, "ceiling": {"indoor"},
            "knock": {"indoor"}, "nextdoor": {"indoor"}, "lamp": {"indoor"}, "mirror": {"indoor"}, "woods": {"forest"}, "road": {"road"},
            "caravan": {"desert", "road"}, "harvest": {"village", "forest"}, "blizzard": {"arctic", "mountain"}, "festival": {"village"},
            "follower": {"road", "forest"}, "guest": {"village"}, "return": {"village"}, "bargain": {"village", "forest"}, "neighbour": {"village"},
            "hunter": {"forest", "mountain"}, "child": {"village", "forest"}, "crossing": {"river", "road"}, "rule": {"village"}, "bloodline": {"village", "forest"},
            "reflection": {"village", "swamp"}}


def env_for_type(stype, fmt=None):
    return set(TYPE_ENV.get(stype, {"forest", "village"}))


def rivals_for(env_tags, exclude=(), rng=random):
    """One animal that really lives in this place (for 'it meets a rival / a stranger'); empty when none fits."""
    c = [n for n, i in ANIMAL.items() if n not in exclude and (i["h"] & env_tags) and i["s"] >= 2]
    return [rng.choice(c)] if c else []


def recent_animal_stream(history):
    """Animals in order of appearance across BOTH series (a folklore animal, or both parents of a hybrid), oldest first."""
    out = []
    for k in history:
        if not isinstance(k, str) or k.startswith(("scenes|", "track|", "concept|")):
            continue
        if k.startswith("folk:"):
            out.append(k.split(":", 2)[1])
        else:
            h = _hybrid_key(k)
            if h:
                out += list(h[0])
    return out
