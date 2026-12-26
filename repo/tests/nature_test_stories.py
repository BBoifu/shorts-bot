"""HAND-WRITTEN STAND-INS for what Gemini would return (Gemini cannot be reached from the development sandbox).
They have exactly the shape ask_nature() returns, follow the same arc and word limit its prompt asks for (8-10 sentences, 80-100 words), and are built on
each star's own species premise from naturestories.py. They exist ONLY to push each star through the real episode builder; they are NOT evidence that
Gemini writes good nature stories."""
def S(texts): return [{"text": t, "delivery": "calm", "speaker": "narrator", "voice": ""} for t in texts]
def story(star, fmt, cat, legend, region, title, texts, partner):
    return {"legend_name": legend, "region": region, "title": title, "narrator": {"gender": "male", "persona": "a calm, warm nature-film storyteller"},
            "sentences": S(texts), "tracker": {}, "monster": {"natural": True, "size": "medium", "body": ""}, "animal": star,
            "story_type": ("w_" if fmt == "wildlife" else "d_") + cat, "format": fmt, "origin": "", "time": "2:48", "hero": "traveller", "people": "alone"}

STORIES = {
 "rhino": story("rhino", "wildlife", "event", "Old Grey", "the dry season, East African plains", "The rhino who waited for the rain", [
  "The dry season had lasted so long the grass crackled like paper.",
  "An old white rhino walked the path to the last waterhole, as she had for years.",
  "Her eyes are weak, but her nose and ears read the whole plain.",
  "She lifted her head, smelling something besides dust.",
  "At the waterhole, zebras stood tense, watching her come.",
  "She drank beside them, slowly, and they let her.",
  "Then the sky turned grey, and thunder rolled across the plain.",
  "The first rain in months drummed on her back, and she stood in it, head low.",
  "Would you have waited for the rain, or kept on walking?"], "zebra"),
 "porcupine": story("porcupine", "wildlife", "encounter", "Bristle", "a sunlit woodland, late afternoon", "The porcupine that said no to a leopard", [
  "In the sunlit woodland, the quiet was an illusion.",
  "A crested porcupine slipped from her burrow to search for roots and bark.",
  "She found a fallen tree and began to gnaw its bark.",
  "Her quills are not for hunting, only for being left alone.",
  "A rustle behind her made her freeze and listen.",
  "A leopard stepped out of the shade, calm and patient.",
  "She turned her back, raised every quill and rattled them in warning.",
  "The big cat studied the wall of spikes, and padded away.",
  "Would you pick a fight with that?"], "leopard"),
 "trex": story("trex", "dino", "territory", "Old King", "Late Cretaceous North America, 67 million years ago", "The tyrant of the floodplain", [
  "Sixty-seven million years ago, this floodplain belonged to one animal.",
  "A Tyrannosaurus walked its territory at dawn, as it had for years.",
  "Its forward-facing eyes judge distance, and its nose finds meat from far away.",
  "At the river it stopped to drink.",
  "Across the bank, a herd of Triceratops raised their heads.",
  "A young bull lowered its three horns and stood its ground.",
  "The hunter weighed those horns against the heavy body behind them.",
  "Today, it seemed, hunger could wait for easier prey.",
  "Would you have walked away from a fight like that?"], "triceratops"),
 "spinosaurus": story("spinosaurus", "dino", "survival", "Sail", "the river delta of Cretaceous North Africa", "The sail that ruled the river", [
  "In the river deltas of ancient Africa, the best hunter was half land animal, half fisher.",
  "A Spinosaurus waded into the shallows at first light, its sail catching the sun.",
  "Its long narrow jaws are lined with cone shaped teeth made for slippery fish.",
  "It stood very still in the water, listening for ripples.",
  "A giant crocodile slid off the bank and watched.",
  "The sail swayed, a warning that the river already had a king.",
  "The crocodile sank away, and the big fish began to run.",
  "The Spinosaurus struck, and the water exploded around its jaws.",
  "How would you fish in a river full of giants?"], "crocodile"),
 "triceratops": story("triceratops", "dino", "family", "Three Horns", "a Late Cretaceous floodplain, 68 million years ago", "A herd, a calf, and a shadow in the trees", [
  "A Triceratops mother led her herd across the floodplain, her calf at her side.",
  "The calf stayed close, its small horns just beginning to show.",
  "They stopped to feed on ferns beside the conifer forest.",
  "Then something made the matriarch lift her head and listen.",
  "Between the trees, a Tyrannosaurus stood watching them.",
  "The adults closed ranks, calves in the middle, horns facing out.",
  "The hunter looked at the wall of horns and frills, and thought better of it.",
  "It turned away, and the herd walked on, the calf beside its mother.",
  "Would you stand with the herd or run?"], "trex"),
 "stegosaurus": story("stegosaurus", "dino", "discovery", "Plates", "a Late Jurassic floodplain, 150 million years ago", "The Stegosaurus that found a hidden valley", [
  "A young Stegosaurus left the dry plain, looking for greener ground.",
  "Its back plates caught the sun, warming its body as it walked.",
  "Over a ridge lay a valley of ferns and cycads.",
  "It lowered its small head and began to feed.",
  "A shadow crossed the ferns, and it stopped to listen.",
  "A Brachiosaurus walked past, taller than the trees.",
  "The giant ignored the small plated animal, and the two shared the valley.",
  "Its tail spikes stayed ready, all the same.",
  "Would you have followed the green or stayed on the plain?"], "brachiosaurus"),
 "brachiosaurus": story("brachiosaurus", "dino", "migration", "Long Neck", "the Late Jurassic, 150 million years ago", "The long walk of the tallest herd", [
  "The land was drying out, and the tallest herd on Earth had to move.",
  "A Brachiosaurus led its family along an old trail beneath towering conifers.",
  "Its neck lifts its head higher than any other animal could reach.",
  "The young walked in the middle, safe among giant legs.",
  "At the river, they waded across the shallow bend, one by one.",
  "On the far side, the highest treetops were still green.",
  "The herd stretched up and began to feed on the needles.",
  "The long walk was over, and the family stood together in the shade.",
  "How far would you walk to find food for your family?"], "stegosaurus"),
}
