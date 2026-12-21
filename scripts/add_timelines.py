#!/usr/bin/env python3
"""Attach evolutionary timeline metadata (origin_mya, end_mya, origin_label, end_label) to all 142 organisms."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "organisms_enriched.json"

# id -> (origin_mya, end_mya, origin_label, end_label)
# end_mya == 0 means extant ("Present")
TIMELINES = {
    # Computera
    "computera_robot": (0.00005, 0, "1970s (Modern robotics)", "Present"),
    "computera_chip": (0.000068, 0, "1958 (Integrated circuit)", "Present"),
    "computera_tubes": (0.00008, 0.00006, "1940s (ENIAC / Colossus)", "1960s (Transistor era)"),

    # Mammals
    "lion": (1.8, 0, "~1.8 Ma (Early Pleistocene)", "Present"),
    "bear": (20, 0, "~20 Ma (Early Miocene)", "Present"),
    "seal": (23, 0, "~23 Ma (Early Miocene)", "Present"),
    "horse": (4.0, 0, "~4 Ma (Pliocene, Equus)", "Present"),
    "wolf": (1.0, 0, "~1 Ma (Pleistocene)", "Present"),
    "rhinoceros": (40, 0, "~40 Ma (Late Eocene)", "Present"),
    "sperm_whale": (23, 0, "~23 Ma (Early Miocene)", "Present"),
    "gemsbok": (2.5, 0, "~2.5 Ma (Early Pleistocene)", "Present"),
    "hippopotamus": (16, 0, "~16 Ma (Middle Miocene)", "Present"),
    "camel": (45, 0, "~45 Ma (Middle Eocene, Camelidae)", "Present"),
    "elephant": (7, 0, "~7 Ma (Late Miocene, Loxodonta)", "Present"),
    "aardvark": (20, 0, "~20 Ma (Early Miocene)", "Present"),
    "dugong": (23, 0, "~23 Ma (Early Miocene)", "Present"),
    "bat": (52, 0, "~52 Ma (Early Eocene)", "Present"),
    "hedgehog": (15, 0, "~15 Ma (Middle Miocene)", "Present"),
    "shrew": (38, 0, "~38 Ma (Late Eocene)", "Present"),
    "mole": (34, 0, "~34 Ma (Early Oligocene)", "Present"),
    "ring_tailed_lemur": (10, 0, "~10 Ma (Late Miocene, Lemuridae)", "Present"),
    "golden_lion_tamarin": (15, 0, "~15 Ma (Middle Miocene, Callitrichidae)", "Present"),
    "chimpanzee": (6, 0, "~6 Ma (Late Miocene, Pan split)", "Present"),
    "human": (0.3, 0, "~300 ka (Middle Pleistocene)", "Present"),
    "tree_shrew": (34, 0, "~34 Ma (Oligocene)", "Present"),
    "varying_hare": (2.5, 0, "~2.5 Ma (Pleistocene, Lepus)", "Present"),
    "rat": (2.6, 0, "~2.6 Ma (Pliocene–Pleistocene, Rattus)", "Present"),
    "koala": (25, 0, "~25 Ma (Late Oligocene)", "Present"),
    "kangaroo": (12, 0, "~12 Ma (Middle Miocene)", "Present"),
    "platypus": (110, 0, "~110 Ma (Early Cretaceous, Monotremes)", "Present"),

    # Birds
    "bearded_vulture": (5, 0, "~5 Ma (Pliocene)", "Present"),
    "lesser_flamingo": (30, 0, "~30 Ma (Oligocene, Flamingos)", "Present"),
    "ostrich": (20, 0, "~20 Ma (Early Miocene, Struthio)", "Present"),
    "shoveler_duck": (5, 0, "~5 Ma (Pliocene, Anatidae)", "Present"),
    "toucan": (20, 0, "~20 Ma (Early Miocene)", "Present"),
    "king_penguin": (60, 0, "~60 Ma (Paleocene, Penguins)", "Present"),
    "sinornis": (125, 120, "~125 Ma (Early Cretaceous)", "~120 Ma (Early Cretaceous)"),

    # Reptiles & Dinosaurs
    "iguana": (35, 0, "~35 Ma (Late Eocene)", "Present"),
    "eastern_coral_snake": (25, 0, "~25 Ma (Oligocene, Elapidae)", "Present"),
    "tyrannosaurus": (68, 66, "~68 Ma (Late Cretaceous)", "~66 Ma (End-Cretaceous)"),
    "tuatara": (240, 0, "~240 Ma (Middle Triassic, Rhynchocephalia)", "Present"),
    "mugger_crocodile": (5, 0, "~5 Ma (Pliocene, Crocodylus)", "Present"),
    "wuerhosaurus": (135, 112, "~135 Ma (Early Cretaceous)", "~112 Ma (Early Cretaceous)"),
    "camarasaurus": (155, 145, "~155 Ma (Late Jurassic)", "~145 Ma (Late Jurassic)"),
    "star_tortoise": (55, 0, "~55 Ma (Early Eocene, Testudinidae)", "Present"),

    # Amphibians
    "apodan": (220, 0, "~220 Ma (Late Triassic, Caecilians)", "Present"),
    "newt": (65, 0, "~65 Ma (Paleocene, Salamandridae)", "Present"),
    "arrow_poison_frog": (40, 0, "~40 Ma (Eocene, Dendrobatidae)", "Present"),

    # Fishes & Early Chordates
    "tiktaalik": (375, 375, "~375 Ma (Late Devonian)", "~375 Ma (Late Devonian)"),
    "acanthostega": (365, 365, "~365 Ma (Late Devonian)", "~365 Ma (Late Devonian)"),
    "eusthenopteron": (385, 375, "~385 Ma (Late Devonian)", "~375 Ma (Late Devonian)"),
    "lungfish": (410, 0, "~410 Ma (Early Devonian)", "Present"),
    "coelacanth": (410, 0, "~410 Ma (Early Devonian)", "Present"),
    "rainbow_trout": (15, 0, "~15 Ma (Miocene, Oncorhynchus)", "Present"),
    "clownfish": (12, 0, "~12 Ma (Middle Miocene)", "Present"),
    "paddlefish": (125, 0, "~125 Ma (Early Cretaceous)", "Present"),
    "sturgeon": (200, 0, "~200 Ma (Early Jurassic)", "Present"),
    "skate": (150, 0, "~150 Ma (Late Jurassic)", "Present"),
    "whitetip_shark": (16, 0, "~16 Ma (Miocene, Carcharhinus)", "Present"),
    "dunkleosteus": (382, 358, "~382 Ma (Late Devonian)", "~358 Ma (End-Devonian)"),
    "pteraspis": (419, 407, "~419 Ma (Early Devonian)", "~407 Ma (Early Devonian)"),
    "cephalaspis": (415, 398, "~415 Ma (Early Devonian)", "~398 Ma (Early Devonian)"),
    "lamprey": (360, 0, "~360 Ma (Late Devonian)", "Present"),
    "lancelet": (525, 0, "~525 Ma (Early Cambrian)", "Present"),
    "larvacean": (505, 0, "~505 Ma (Middle Cambrian, Tunicates)", "Present"),
    "sea_squirt": (518, 0, "~518 Ma (Early Cambrian, Tunicates)", "Present"),

    # Echinoderms
    "sea_urchin": (450, 0, "~450 Ma (Late Ordovician)", "Present"),
    "sea_cucumber": (450, 0, "~450 Ma (Late Ordovician)", "Present"),
    "brittlestar": (480, 0, "~480 Ma (Early Ordovician)", "Present"),
    "crinoid": (485, 0, "~485 Ma (Early Ordovician)", "Present"),
    "starfish": (480, 0, "~480 Ma (Early Ordovician)", "Present"),

    # Arthropods & Ecdysozoa
    "fly": (240, 0, "~240 Ma (Middle Triassic, Diptera)", "Present"),
    "cricket": (250, 0, "~250 Ma (Early Triassic)", "Present"),
    "cockroach": (320, 0, "~320 Ma (Carboniferous, Blattodea)", "Present"),
    "butterfly": (100, 0, "~100 Ma (Mid-Cretaceous)", "Present"),
    "bee": (120, 0, "~120 Ma (Early Cretaceous)", "Present"),
    "dragonfly": (300, 0, "~300 Ma (Late Carboniferous, Odonata)", "Present"),
    "ladybird": (125, 0, "~125 Ma (Early Cretaceous)", "Present"),
    "ant": (140, 0, "~140 Ma (Early Cretaceous)", "Present"),
    "silverfish": (400, 0, "~400 Ma (Early Devonian, Zygentoma)", "Present"),
    "crab": (200, 0, "~200 Ma (Early Jurassic)", "Present"),
    "shrimp": (200, 0, "~200 Ma (Early Jurassic)", "Present"),
    "scorpion": (435, 0, "~435 Ma (Early Silurian)", "Present"),
    "spider": (386, 0, "~386 Ma (Middle Devonian)", "Present"),
    "harvestman": (410, 0, "~410 Ma (Early Devonian)", "Present"),
    "red_velvet_mite": (410, 0, "~410 Ma (Early Devonian, Acari)", "Present"),
    "flat_millipede": (428, 0, "~428 Ma (Middle Silurian, Millipedes)", "Present"),
    "centipede": (418, 0, "~418 Ma (Late Silurian)", "Present"),
    "trilobite": (521, 252, "~521 Ma (Early Cambrian)", "~252 Ma (End-Permian)"),
    "velvetworm": (520, 0, "~520 Ma (Early Cambrian)", "Present"),
    "nematode": (400, 0, "~400 Ma (Early Devonian, fossil record)", "Present"),
    "priapulid": (535, 0, "~535 Ma (Early Cambrian)", "Present"),

    # Molluscs, Annelids & Brachiopods
    "lampshell": (518, 0, "~518 Ma (Early Cambrian, Lingulida)", "Present"),
    "ragworm": (505, 0, "~505 Ma (Middle Cambrian, Polychaetes)", "Present"),
    "gigantoproductus": (346, 326, "~346 Ma (Early Carboniferous)", "~326 Ma (Carboniferous)"),
    "earthworm": (200, 0, "~200 Ma (Early Jurassic, Oligochaeta)", "Present"),
    "peanut_worm": (520, 0, "~520 Ma (Early Cambrian)", "Present"),
    "horseshoe_worm": (518, 0, "~518 Ma (Early Cambrian)", "Present"),
    "banded_snail": (66, 0, "~66 Ma (Paleogene, Helicidae)", "Present"),
    "whelk": (115, 0, "~115 Ma (Early Cretaceous)", "Present"),
    "nudibranch": (150, 0, "~150 Ma (Late Jurassic, Heterobranchia)", "Present"),
    "nautilus": (500, 0, "~500 Ma (Late Cambrian, Nautiloids)", "Present"),
    "ammonite": (409, 66, "~409 Ma (Early Devonian)", "~66 Ma (End-Cretaceous)"),
    "octopus": (330, 0, "~330 Ma (Carboniferous, Octopodiformes)", "Present"),
    "mussel": (480, 0, "~480 Ma (Early Ordovician, Mytilidae)", "Present"),
    "cockle": (210, 0, "~210 Ma (Late Triassic, Cardiidae)", "Present"),
    "rudist": (160, 66, "~160 Ma (Late Jurassic)", "~66 Ma (End-Cretaceous)"),
    "moss_animal": (480, 0, "~480 Ma (Early Ordovician)", "Present"),

    # Basal Animals & Eukarya
    "flatworm": (550, 0, "~550 Ma (Ediacaran, lineage)", "Present"),
    "coral": (535, 0, "~535 Ma (Early Cambrian, Anthozoa)", "Present"),
    "sea_anemone": (540, 0, "~540 Ma (Early Cambrian, Anthozoa)", "Present"),
    "jellyfish": (505, 0, "~505 Ma (Middle Cambrian)", "Present"),
    "sponge": (660, 0, "~660 Ma (Cryogenian)", "Present"),
    "amoeba": (750, 0, "~750 Ma (Neoproterozoic, Amoebozoa)", "Present"),

    # Fungi
    "jelly_fungus": (150, 0, "~150 Ma (Jurassic, Agaricomycetes)", "Present"),
    "white_saddle": (100, 0, "~100 Ma (Cretaceous, Pezizales)", "Present"),
    "bay_bolete": (50, 0, "~50 Ma (Eocene, Boletaceae)", "Present"),
    "fly_agaric": (60, 0, "~60 Ma (Paleocene, Amanita)", "Present"),

    # Plants & Algae
    "sunflower": (50, 0, "~50 Ma (Eocene, Asteraceae)", "Present"),
    "hemp": (28, 0, "~28 Ma (Oligocene, Cannabis)", "Present"),
    "carrot": (60, 0, "~60 Ma (Paleocene, Apiaceae)", "Present"),
    "rose": (55, 0, "~55 Ma (Eocene, Rosaceae)", "Present"),
    "turkey_oak": (56, 0, "~56 Ma (Early Eocene, Quercus)", "Present"),
    "tomato": (52, 0, "~52 Ma (Early Eocene, Solanaceae)", "Present"),
    "magnolia": (95, 0, "~95 Ma (Late Cretaceous)", "Present"),
    "lily": (65, 0, "~65 Ma (Paleocene, Liliaceae)", "Present"),
    "oat": (66, 0, "~66 Ma (Late Cretaceous, Poaceae)", "Present"),
    "orchid": (80, 0, "~80 Ma (Late Cretaceous)", "Present"),
    "bay_laurel": (100, 0, "~100 Ma (Mid-Cretaceous, Lauraceae)", "Present"),
    "water_lily": (125, 0, "~125 Ma (Early Cretaceous)", "Present"),
    "welwitschia": (112, 0, "~112 Ma (Early Cretaceous)", "Present"),
    "ginkgo": (270, 0, "~270 Ma (Early Permian)", "Present"),
    "bracken_fern": (55, 0, "~55 Ma (Eocene, Pteridium)", "Present"),
    "scots_pine": (140, 0, "~140 Ma (Early Cretaceous, Pinus)", "Present"),
    "liverwort": (470, 0, "~470 Ma (Middle Ordovician)", "Present"),
    "moss": (450, 0, "~450 Ma (Late Ordovician)", "Present"),
    "sea_lettuce": (750, 0, "~750 Ma (Neoproterozoic, Ulvophyceae)", "Present"),
    "stonewort": (440, 0, "~440 Ma (Early Silurian)", "Present"),
    "eyelash_weed": (1600, 0, "~1.6 Ga (Mesoproterozoic, Red algae)", "Present"),

    # Archaea & Bacteria
    "archaeon": (3500, 0, "~3.5 Ga (Paleoarchean)", "Present"),
    "cyanobacteria": (2700, 0, "~2.7–3.5 Ga (Archean)", "Present"),
    "spirochaete": (3000, 0, "~3.0 Ga (Archean, bacterial lineage)", "Present"),
}


def main():
    orgs = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    missing = []
    for o in orgs:
        t = TIMELINES.get(o["id"])
        if not t:
            missing.append(o["id"])
            continue
        o["origin_mya"], o["end_mya"], o["origin_label"], o["end_label"] = t
    if missing:
        raise SystemExit(f"Missing timelines for: {missing}")
    DATA_FILE.write_text(json.dumps(orgs, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Updated all {len(orgs)} organisms with evolutionary timelines.")


if __name__ == "__main__":
    main()
