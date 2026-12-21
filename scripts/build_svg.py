#!/usr/bin/env python3
"""Generate a high-resolution, self-contained, Wikipedia-linked Tree of Life SVG."""

import base64
import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "organisms_enriched.json"
CLADES_FILE = ROOT / "data" / "clades_and_domains.json"
OUT_SVG = ROOT / "tree-of-life.svg"

SCALE = 4.0
W = int(915 * SCALE)   # 3660
H = int(1068 * SCALE)  # 4272

CLADE_COLORS = {
    "computera":     "#0f766e",
    "mammals":       "#dc2626",
    "birds":         "#dc2626",
    "reptiles":      "#dc2626",
    "amphibians":    "#dc2626",
    "fish":          "#e03a1e",
    "chordates":     "#ea580c",
    "echinoderms":   "#ea580c",
    "arthropods":    "#0284c7",
    "molluscs":      "#9333ea",
    "basal_animals": "#d97706",
    "eukarya":       "#b91c1c",
    "fungi":         "#854d0e",
    "plants":        "#15803d",
    "archaea":       "#1e3a8a",
    "bacteria":      "#1e3a8a",
}

# Major tree trunk & branch skeletons in original 915x1068 coordinates
# Format: (d_path_in_orig_coords, color, stroke_width_in_orig_coords, extra_attrs)
BRANCHES = [
    # Root & Domains (Navy)
    ("M 436 1018 C 440 990, 456 968, 484 940", "#1e3a8a", 8.5, ""),
    ("M 448 982 C 415 972, 378 968, 340 968", "#1e3a8a", 4.5, ""),  # to Archaea
    ("M 456 976 C 500 968, 550 968, 590 968", "#1e3a8a", 4.5, ""),  # to Bacteria

    # Eukarya -> Animals (Gold trunk)
    ("M 492 890 C 510 860, 520 820, 522 775", "#eab308", 7.5, ""),
    ("M 518 825 C 488 830, 466 845, 442 864", "#eab308", 3.0, ""),  # Sponge
    ("M 521 798 C 480 806, 425 815, 374 836", "#eab308", 3.2, ""),  # Cnidaria
    ("M 476 808 C 460 800, 464 795, 468 790", "#eab308", 2.4, ""),  # Coral
    ("M 412 824 C 378 848, 352 868, 334 890", "#eab308", 2.6, ""),  # Jellyfish
    ("M 522 775 C 475 768, 430 778, 384 788", "#d97706", 2.8, ""),  # Flatworm

    # Fungi (Brown branch)
    ("M 518 880 C 538 845, 560 826, 588 810", "#854d0e", 5.5, ""),
    ("M 575 818 C 566 806, 560 800, 556 796", "#854d0e", 2.4, ""),  # Jelly Fungus
    ("M 588 810 C 610 800, 624 796, 632 794", "#854d0e", 2.4, ""),  # White Saddle
    ("M 562 828 C 578 842, 588 852, 594 860", "#854d0e", 2.4, ""),  # Bay Bolete
    ("M 576 820 C 602 828, 622 836, 636 844", "#854d0e", 2.4, ""),  # Fly Agaric

    # Plants & Algae (Green main trunk)
    ("M 525 896 C 600 892, 680 890, 742 860", "#15803d", 6.5, ""),
    ("M 660 890 C 725 895, 780 904, 830 906", "#16a34a", 3.0, ""),  # Red Seaweeds -> Eyelash Weed
    ("M 742 860 C 770 835, 774 790, 772 720 C 770 650, 776 580, 790 500", "#15803d", 5.2, ""),
    ("M 742 860 C 722 860, 704 860, 688 858", "#16a34a", 2.4, ""),  # Sea Lettuce
    ("M 758 844 C 786 848, 808 854, 826 858", "#16a34a", 2.4, ""),  # Stonewort
    ("M 768 812 C 742 812, 718 814, 694 816", "#16a34a", 2.4, ""),  # Liverwort
    ("M 770 808 C 780 812, 788 814, 794 816", "#16a34a", 2.4, ""),  # Moss
    ("M 772 772 C 742 770, 716 774, 692 776", "#16a34a", 2.4, ""),  # Bracken Fern
    ("M 772 752 C 796 762, 814 770, 830 776", "#16a34a", 2.4, ""),  # Scots Pine
    ("M 772 730 C 740 732, 710 734, 684 736", "#16a34a", 2.4, ""),  # Ginkgo
    ("M 772 720 C 790 722, 804 724, 814 726", "#16a34a", 2.4, ""),  # Welwitschia
    ("M 772 695 C 746 696, 722 697, 702 698", "#16a34a", 2.4, ""),  # Water Lily
    ("M 773 678 C 794 678, 812 679, 826 680", "#16a34a", 2.4, ""),  # Bay Laurel
    # Monocots sub-branch
    ("M 774 662 C 740 658, 704 658, 668 662", "#16a34a", 3.4, ""),  # Orchid
    ("M 744 656 C 730 638, 718 626, 706 616", "#16a34a", 2.4, ""),  # Lily
    ("M 754 654 C 754 638, 754 626, 754 616", "#16a34a", 2.4, ""),  # Oat
    # Eudicots sub-branch
    ("M 778 624 C 798 624, 814 625, 828 626", "#16a34a", 2.4, ""),  # Magnolia
    ("M 782 574 C 760 570, 742 568, 726 566", "#16a34a", 2.4, ""),  # Turkey Oak
    ("M 784 574 C 800 574, 814 574, 824 574", "#16a34a", 2.4, ""),  # Tomato
    ("M 788 532 C 772 528, 760 526, 750 524", "#16a34a", 2.4, ""),  # Rose
    ("M 790 520 C 806 518, 818 517, 828 516", "#16a34a", 2.4, ""),  # Carrot
    ("M 790 500 C 776 488, 766 482, 756 476", "#16a34a", 2.4, ""),  # Hemp
    ("M 790 500 C 806 478, 818 466, 826 456", "#16a34a", 2.6, ""),  # Sunflower

    # Bilaterians split -> Protostomes (Cyan/Purple) & Deuterostomes (Orange)
    ("M 522 775 C 516 740, 508 710, 496 675", "#ea580c", 7.0, ""),  # Deuterostomes main
    ("M 518 760 C 460 754, 410 748, 356 752", "#0284c7", 6.2, ""),  # Protostomes main

    # Lophotrochozoa / Molluscs / Worms (Purple-Magenta)
    ("M 356 752 C 310 758, 270 762, 232 762", "#9333ea", 5.5, ""),
    ("M 326 756 C 322 780, 320 796, 318 808", "#9333ea", 2.4, ""),  # Moss Animal
    # Annelids / Brachiopods upward
    ("M 268 758 C 230 730, 198 696, 178 650", "#9333ea", 4.0, ""),
    ("M 268 758 C 266 720, 266 690, 266 668", "#9333ea", 2.4, ""),  # Peanut worm
    ("M 218 718 C 202 702, 192 694, 184 686", "#9333ea", 2.4, ""),  # Earthworm
    ("M 186 664 C 182 636, 180 622, 180 610", "#9333ea", 2.4, ""),  # Ragworm
    ("M 178 650 C 148 614, 128 590, 112 574", "#9333ea", 2.6, ""),  # Lampshell
    ("M 152 636 C 122 634, 102 634, 86 634", "#9333ea", 2.4, ""),   # Gigantoproductus
    ("M 184 736 C 136 720, 102 712, 76 706", "#9333ea", 2.4, ""),   # Horseshoe worm
    # Molluscs downward (Gastropods, Bivalves, Cephalopods)
    ("M 232 762 C 194 776, 160 792, 128 804", "#9333ea", 4.2, ""),  # Gastropods
    ("M 184 778 C 160 762, 144 750, 130 742", "#9333ea", 2.4, ""),  # Banded snail
    ("M 128 804 C 108 804, 94 804, 84 804", "#9333ea", 2.4, ""),    # Whelk
    ("M 148 802 C 120 826, 100 840, 86 850", "#9333ea", 2.4, ""),   # Nudibranch
    ("M 232 762 C 238 800, 248 836, 262 904", "#9333ea", 3.6, ""),  # Bivalves -> Cockle
    ("M 242 812 C 258 818, 270 822, 278 824", "#9333ea", 2.4, ""),  # Rudist
    ("M 244 842 C 224 858, 212 866, 202 874", "#9333ea", 2.4, ""),  # Mussel
    ("M 218 776 C 186 822, 162 868, 154 912", "#9333ea", 3.8, ""),  # Cephalopods
    ("M 154 912 C 122 914, 102 915, 86 916", "#9333ea", 2.4, ""),   # Nautilus
    ("M 154 912 C 126 944, 108 962, 96 974", "#9333ea", 2.4, ""),   # Ammonite
    ("M 164 892 C 178 926, 192 946, 204 962", "#9333ea", 2.6, ""),  # Octopus

    # Ecdysozoa & Arthropods (Cyan-Blue)
    ("M 356 752 C 334 710, 326 656, 336 594", "#0284c7", 5.5, ""),  # Main Arthropod trunk
    ("M 340 732 C 314 728, 298 726, 284 724", "#0284c7", 2.4, ""),  # Priapulid
    ("M 332 652 C 300 632, 280 620, 264 612", "#0284c7", 2.4, ""),  # Nematode
    ("M 334 676 C 348 670, 356 666, 364 664", "#0284c7", 2.4, ""),  # Velvetworm
    ("M 336 626 C 350 620, 358 618, 366 616", "#0284c7", 2.4, ""),  # Trilobite
    # Myriapods (right)
    ("M 336 594 C 390 582, 438 578, 484 574", "#0284c7", 3.4, ""),  # Centipede
    ("M 424 580 C 452 556, 466 544, 478 532", "#0284c7", 2.4, ""),  # Flat Millipede
    # Chelicerates (up-right)
    ("M 336 594 C 368 552, 392 520, 394 488", "#0284c7", 3.6, ""),
    ("M 392 518 C 414 514, 426 513, 436 512", "#0284c7", 2.2, ""),  # Red Velvet Mite
    ("M 366 556 C 348 550, 336 548, 326 546", "#0284c7", 2.2, ""),  # Harvestman
    ("M 382 522 C 344 512, 322 506, 306 502", "#0284c7", 2.4, ""),  # Spider
    ("M 394 488 C 366 474, 342 468, 322 462", "#0284c7", 2.4, ""),  # Scorpion
    # Crustaceans & Hexapods/Insects (left)
    ("M 336 594 C 282 586, 228 574, 182 544", "#0284c7", 4.4, ""),
    ("M 284 584 C 274 564, 268 554, 264 546", "#0284c7", 2.4, ""),  # Shrimp
    ("M 244 574 C 226 546, 216 530, 208 518", "#0284c7", 2.4, ""),  # Crab
    ("M 182 544 C 154 504, 152 460, 154 416", "#0284c7", 4.0, ""),  # Insects vertical
    ("M 176 540 C 134 536, 104 534, 82 532", "#0284c7", 2.4, ""),   # Silverfish
    ("M 158 494 C 126 484, 108 480, 92 476", "#0284c7", 2.4, ""),   # Dragonfly
    ("M 154 452 C 118 432, 92 420, 74 412", "#0284c7", 2.4, ""),    # Cricket
    ("M 154 446 C 140 436, 132 430, 124 424", "#0284c7", 2.2, ""),  # Cockroach
    ("M 154 416 C 132 398, 116 388, 102 382", "#0284c7", 2.2, ""),  # Fly
    ("M 154 434 C 186 418, 208 412, 224 406", "#0284c7", 2.4, ""),  # Butterfly
    ("M 156 456 C 198 446, 230 442, 254 438", "#0284c7", 2.4, ""),  # Bee
    ("M 158 476 C 180 476, 194 476, 204 476", "#0284c7", 2.2, ""),  # Ladybird
    ("M 158 478 C 202 478, 228 476, 250 476", "#0284c7", 2.2, ""),  # Ant

    # Echinoderms (Orange, branching left from Deuterostomes)
    ("M 508 730 C 470 726, 442 732, 414 740", "#ea580c", 3.6, ""),  # Starfish
    ("M 476 726 C 464 716, 458 710, 452 706", "#ea580c", 2.2, ""),  # Brittlestar
    ("M 454 724 C 414 714, 388 708, 368 702", "#ea580c", 2.2, ""),  # Crinoid
    ("M 484 710 C 466 688, 454 676, 446 668", "#ea580c", 2.2, ""),  # Sea cucumber
    ("M 492 688 C 468 658, 454 644, 444 634", "#ea580c", 2.2, ""),  # Sea urchin

    # Early Chordates & Vertebrate Trunk (Orange -> Vermilion -> Crimson)
    ("M 508 730 C 534 736, 550 740, 564 744", "#ea580c", 2.2, ""),  # Larvacean
    ("M 512 726 C 556 728, 590 730, 616 730", "#ea580c", 2.2, ""),  # Sea squirt
    ("M 500 694 C 534 692, 556 692, 574 692", "#ea580c", 2.4, ""),  # Lancelet
    ("M 496 675 C 516 626, 540 578, 526 520 C 512 466, 474 432, 452 380 C 434 334, 434 276, 450 220", "#dc2626", 7.2, ""),

    # Fishes off Vertebrate Trunk
    ("M 502 666 C 536 666, 558 666, 576 666", "#e03a1e", 2.4, ""),  # Lamprey
    ("M 508 646 C 532 645, 548 644, 560 644", "#e03a1e", 2.2, ""),  # Cephalaspis
    ("M 516 624 C 488 614, 470 608, 456 604", "#e03a1e", 2.2, ""),  # Pteraspis
    ("M 522 618 C 564 618, 594 620, 616 620", "#e03a1e", 2.6, ""),  # Dunkleosteus
    ("M 528 588 C 566 586, 594 585, 614 584", "#e03a1e", 2.8, ""),  # Whitetip Shark
    ("M 532 574 C 584 564, 620 560, 648 558", "#e03a1e", 2.4, ""),  # Skate
    ("M 534 548 C 580 536, 612 532, 636 530", "#e03a1e", 2.8, ""),  # Sturgeon
    ("M 556 536 C 610 518, 648 508, 678 502", "#e03a1e", 2.4, ""),  # Paddlefish
    ("M 594 516 C 642 492, 674 480, 698 472", "#e03a1e", 2.4, ""),  # Clownfish
    ("M 616 502 C 646 472, 662 454, 674 442", "#e03a1e", 2.4, ""),  # Rainbow Trout
    ("M 524 512 C 546 500, 562 494, 574 490", "#e03a1e", 2.4, ""),  # Coelacanth
    ("M 516 488 C 556 472, 584 466, 604 462", "#e03a1e", 2.4, ""),  # Lungfish
    ("M 510 482 C 474 480, 450 479, 430 478", "#e03a1e", 2.4, ""),  # Eusthenopteron
    ("M 494 456 C 446 448, 414 446, 388 444", "#e03a1e", 2.4, ""),  # Tiktaalik
    ("M 484 444 C 518 442, 540 442, 556 442", "#e03a1e", 2.4, ""),  # Acanthostega

    # Amphibians (Red, branching right)
    ("M 466 410 C 550 412, 638 410, 720 402", "#dc2626", 3.8, ""),
    ("M 564 410 C 584 406, 598 404, 608 402", "#dc2626", 2.2, ""),  # Apodan
    ("M 664 408 C 696 414, 716 418, 732 420", "#dc2626", 2.4, ""),  # Newt
    ("M 720 402 C 764 402, 794 402, 818 402", "#dc2626", 2.4, ""),  # Arrow Poison Frog

    # Reptiles, Dinosaurs & Birds (Red, sweeping upper-right)
    ("M 452 380 C 510 356, 596 346, 686 322 C 742 306, 766 250, 774 176", "#dc2626", 5.2, ""),
    ("M 488 370 C 508 378, 520 384, 530 388", "#dc2626", 2.4, ""),  # Star Tortoise
    ("M 482 356 C 476 344, 474 338, 472 334", "#dc2626", 2.2, ""),  # Tuatara
    ("M 510 348 C 504 318, 500 304, 496 292", "#dc2626", 2.4, ""),  # Iguana
    ("M 526 346 C 548 324, 562 312, 574 304", "#dc2626", 2.4, ""),  # Eastern Coral Snake
    ("M 568 346 C 584 352, 594 356, 602 360", "#dc2626", 2.4, ""),  # Mugger Crocodile
    ("M 636 334 C 640 318, 644 310, 646 302", "#dc2626", 2.6, ""),  # Tyrannosaurus
    ("M 668 328 C 696 350, 714 364, 728 374", "#dc2626", 2.6, ""),  # Camarasaurus
    ("M 702 316 C 742 330, 768 338, 786 344", "#dc2626", 2.4, ""),  # Wuerhosaurus
    ("M 744 294 C 776 298, 796 300, 812 302", "#dc2626", 2.4, ""),  # Sinornis
    ("M 762 254 C 794 248, 816 246, 834 244", "#dc2626", 2.4, ""),  # King Penguin
    ("M 768 232 C 734 230, 710 229, 692 228", "#dc2626", 2.4, ""),  # Toucan
    ("M 770 218 C 780 217, 786 216, 792 216", "#dc2626", 2.2, ""),  # Shoveler Duck
    ("M 772 192 C 744 188, 724 186, 710 184", "#dc2626", 2.4, ""),  # Ostrich
    ("M 774 176 C 766 152, 760 140, 756 130", "#dc2626", 2.6, ""),  # Bearded Vulture
    ("M 774 176 C 798 164, 814 158, 828 152", "#dc2626", 2.6, ""),  # Lesser Flamingo

    # Mammals (Red, upper-left & top-center)
    ("M 444 398 C 420 398, 404 399, 392 400", "#dc2626", 2.4, ""),  # Platypus
    ("M 436 368 C 394 368, 352 384, 310 412", "#dc2626", 3.4, ""),  # Marsupials -> Kangaroo
    ("M 400 364 C 378 356, 366 352, 356 350", "#dc2626", 2.4, ""),  # Koala
    # Afrotheria (Elephant, Aardvark, Dugong)
    ("M 434 328 C 362 326, 290 344, 172 356", "#dc2626", 3.8, ""),  # Elephant
    ("M 358 332 C 320 352, 298 364, 284 374", "#dc2626", 2.4, ""),  # Dugong
    ("M 332 332 C 296 332, 274 333, 256 334", "#dc2626", 2.4, ""),  # Aardvark
    # Laurasiatheria (Bat, Hedgehog, Shrew, Mole, Ungulates, Whales, Carnivores)
    ("M 434 300 C 390 292, 350 264, 316 232 C 276 196, 224 180, 152 162", "#dc2626", 4.6, ""),
    ("M 412 296 C 384 298, 366 300, 352 302", "#dc2626", 2.4, ""),  # Bat
    ("M 426 274 C 402 270, 386 268, 374 266", "#dc2626", 2.2, ""),  # Hedgehog
    ("M 430 256 C 394 250, 370 246, 350 244", "#dc2626", 2.2, ""),  # Shrew
    ("M 436 240 C 414 234, 402 230, 392 228", "#dc2626", 2.2, ""),  # Mole
    # Artiodactyla & Cetaceans
    ("M 358 274 C 284 294, 194 316, 90 344", "#dc2626", 3.4, ""),   # Camel
    ("M 260 298 C 176 296, 124 296, 84 296", "#dc2626", 2.4, ""),   # Gemsbok
    ("M 294 286 C 240 286, 206 286, 180 286", "#dc2626", 2.6, ""),  # Hippopotamus
    ("M 326 276 C 288 266, 262 260, 242 256", "#dc2626", 2.8, ""),  # Sperm Whale
    # Odd-Toed Ungulates
    ("M 310 230 C 234 238, 166 244, 98 250", "#dc2626", 3.4, ""),   # Rhinoceros
    ("M 218 238 C 158 220, 122 204, 92 192", "#dc2626", 2.6, ""),   # Horse
    # Carnivores
    ("M 268 198 C 258 180, 252 170, 246 162", "#dc2626", 2.4, ""),  # Seal
    ("M 232 184 C 204 196, 186 204, 172 210", "#dc2626", 2.4, ""),  # Wolf
    ("M 204 176 C 190 156, 182 144, 175 136", "#dc2626", 2.6, ""),  # Bear
    ("M 152 162 C 126 146, 110 136, 98 128", "#dc2626", 2.8, ""),   # Lion
    # Euarchontoglires (Tree Shrew, Hare, Rat, Primates, Apes, Human)
    ("M 442 266 C 482 252, 540 250, 612 246", "#dc2626", 3.4, ""),  # Varying Hare
    ("M 476 254 C 492 250, 500 248, 506 246", "#dc2626", 2.2, ""),  # Tree Shrew
    ("M 564 250 C 618 258, 650 262, 674 264", "#dc2626", 2.4, ""),  # Rat
    # Primates -> Apes -> Human
    ("M 450 220 C 464 196, 514 188, 584 190", "#dc2626", 4.6, ""),  # to Human
    ("M 450 220 C 402 208, 364 204, 334 202", "#dc2626", 2.6, ""),  # Ring-Tailed Lemur
    ("M 456 206 C 414 182, 378 170, 350 162", "#dc2626", 2.6, ""),  # Golden Lion Tamarin
    ("M 474 194 C 454 176, 440 166, 430 160", "#dc2626", 2.8, ""),  # Chimpanzee

    # Computera dotted teal path (Human -> Vacuum Tubes -> Microchip -> Robot)
    ("M 618 164 L 618 134 Q 618 122 606 122 L 350 122", "#0f766e", 4.0, 'stroke-dasharray="4,36" stroke-linecap="round"'),
]

# Clickable clade ribbon badges along the tree branches
CLADE_BADGES = [
    ("Animals", "Animal", 520, 848, "#d97706", -72),
    ("Bilaterians", "Bilateria", 494, 754, "#0284c7", 8),
    ("Deuterostomes", "Deuterostome", 514, 704, "#ea580c", -68),
    ("Echinoderms", "Echinoderm", 482, 728, "#ea580c", -12),
    ("Vertebrates", "Vertebrate", 506, 650, "#dc2626", -68),
    ("Tetrapods", "Tetrapod", 464, 438, "#dc2626", -54),
    ("Amphibians", "Amphibian", 536, 412, "#dc2626", 6),
    ("Reptiles & Birds", "Sauropsida", 488, 374, "#dc2626", -38),
    ("Mammals", "Mammal", 446, 386, "#dc2626", -76),
    ("Marsupials", "Marsupial", 408, 366, "#dc2626", -18),
    ("Eutherians", "Eutheria", 434, 336, "#dc2626", -82),
    ("Carnivores", "Carnivora", 252, 200, "#dc2626", 34),
    ("Odd-Toed Ungulates", "Odd-toed_ungulate", 204, 236, "#dc2626", -6),
    ("Primates", "Primate", 442, 246, "#dc2626", -76),
    ("Apes", "Ape", 468, 200, "#dc2626", -44),

    ("Lophotrochozoans", "Lophotrochozoa", 300, 756, "#9333ea", 4),
    ("Molluscs", "Mollusca", 224, 764, "#9333ea", -24),
    ("Gastropods", "Gastropoda", 168, 792, "#9333ea", -12),
    ("Cephalopods", "Cephalopod", 174, 842, "#9333ea", -52),
    ("Bivalves", "Bivalvia", 240, 804, "#9333ea", 68),
    ("Bryozoans", "Bryozoa", 316, 782, "#9333ea", 42),
    ("Annelids", "Annelid", 216, 720, "#9333ea", 48),
    ("Brachiopods", "Brachiopod", 166, 650, "#9333ea", 58),

    ("Ecdysozoans", "Ecdysozoa", 344, 718, "#0284c7", 48),
    ("Arthropods", "Arthropod", 332, 646, "#0284c7", -76),
    ("Myriapods", "Myriapoda", 404, 584, "#0284c7", -12),
    ("Chelicerates", "Chelicerata", 374, 548, "#0284c7", -44),
    ("Crustaceans", "Crustacean", 282, 582, "#0284c7", 18),
    ("Hexapods", "Hexapoda", 204, 562, "#0284c7", 28),
    ("Insects", "Insect", 156, 514, "#0284c7", -82),

    ("Fungi", "Fungus", 554, 838, "#854d0e", -46),
    ("Plants", "Plant", 652, 888, "#15803d", -6),
    ("Red Seaweeds", "Red_algae", 734, 898, "#16a34a", 8),
    ("Land Plants", "Embryophyte", 768, 822, "#15803d", -82),
    ("Seed Plants", "Spermatophyte", 772, 744, "#15803d", -86),
    ("Flowering Plants", "Flowering_plant", 774, 686, "#15803d", -78),
    ("Monocots", "Monocotyledon", 734, 656, "#16a34a", 34),
    ("Eudicots", "Eudicots", 784, 596, "#15803d", -80),
]


def resolve_overlaps(orgs):
    """Gently nudge any overlapping organism medallions while staying faithful to poster layout."""
    pts = [dict(o, r=round(o["r"] * 0.87, 1)) for o in orgs]
    for _ in range(60):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                a, b = pts[i], pts[j]
                dx = b["x"] - a["x"]
                dy = b["y"] - a["y"]
                dist = math.hypot(dx, dy) or 0.01
                # Extra vertical clearance for 2-line text labels below each circle
                min_x = a["r"] + b["r"] + 12.0
                min_y = a["r"] + b["r"] + 21.0
                if abs(dx) < min_x and abs(dy) < min_y:
                    # Elliptical overlap test
                    ex = dx / min_x
                    ey = dy / min_y
                    ed = math.hypot(ex, ey) or 0.01
                    if ed < 1.0:
                        push = (1.0 - ed) * 0.42
                        a["x"] -= ex / ed * push * min_x * 0.5
                        a["y"] -= ey / ed * push * min_y * 0.5
                        b["x"] += ex / ed * push * min_x * 0.5
                        b["y"] += ey / ed * push * min_y * 0.5
                        moved = True
        # Keep inside poster bounds
        for p in pts:
            p["x"] = max(48, min(868, p["x"]))
            p["y"] = max(92, min(1010, p["y"]))
        if not moved:
            break
    return pts


def scale_path(d_str: str, s: float) -> str:
    """Scale all numeric coordinates in an SVG path string by factor s."""
    tokens = d_str.replace(",", " ").split()
    out = []
    for tok in tokens:
        try:
            val = float(tok)
            out.append(f"{val * s:.1f}")
        except ValueError:
            out.append(tok)
    return " ".join(out)


def b64_jpeg(path: Path) -> str:
    data = path.read_bytes()
    return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii")


def build_svg():
    orgs = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    orgs = resolve_overlaps(orgs)
    clades_domains = json.loads(CLADES_FILE.read_text(encoding="utf-8"))
    clades_list = [c for c in clades_domains if c["kind"] == "clade"]
    domains_map = {c["id"]: c for c in clades_domains if c["kind"] == "domain"}

    parts = []
    parts.append(f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}"
     width="{W}"
     height="{H}"
     id="tree-of-life-svg"
     role="img"
     aria-label="Interactive Tree of Life with Wikipedia Links">
  <title>Tree of Life — High-Resolution Interactive Phylogenetic Poster</title>
  <desc>Scalable high-resolution SVG Tree of Life. Click any organism photo, clade label, or domain header to open its Wikipedia article.</desc>
  <defs>
    <filter id="medallion-shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#0f172a" flood-opacity="0.18"/>
    </filter>
    <filter id="box-shadow" x="-15%" y="-15%" width="130%" height="140%">
      <feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#0f172a" flood-opacity="0.12"/>
    </filter>''' + '''
    <style><![CDATA[
      .poster-bg { fill: #fdfcfa; }
      .branch { fill: none; stroke-linecap: round; stroke-linejoin: round; }
      .org-node { cursor: pointer; text-decoration: none; }
      .org-node .ring-outer { transition: stroke-width 0.18s ease, filter 0.18s ease; }
      .org-node:hover .ring-outer { stroke-width: 11px; filter: brightness(1.08); }
      .org-node:hover .org-name { fill: #0f172a; }
      .org-name {
        font-family: "Inter", "Liberation Sans", "Helvetica Neue", Arial, sans-serif;
        font-size: 27px;
        font-weight: 700;
        fill: #1e293b;
        text-anchor: middle;
        paint-order: stroke;
        stroke: #fdfcfa;
        stroke-width: 7px;
        stroke-linejoin: round;
      }
      .org-sci {
        font-family: "Georgia", "Liberation Serif", serif;
        font-size: 21px;
        font-style: italic;
        fill: #475569;
        text-anchor: middle;
        paint-order: stroke;
        stroke: #fdfcfa;
        stroke-width: 6px;
        stroke-linejoin: round;
      }
      .clade-badge { cursor: pointer; text-decoration: none; }
      .clade-badge:hover rect { filter: brightness(1.14); }
      .clade-text {
        font-family: "Inter", "Liberation Sans", Arial, sans-serif;
        font-size: 24px;
        font-weight: 700;
        fill: #ffffff;
        text-anchor: middle;
        dominant-baseline: central;
        letter-spacing: 0.4px;
      }
      .domain-box { cursor: pointer; text-decoration: none; }
      .domain-box:hover rect { filter: brightness(0.97); }
      .domain-title {
        font-family: "Georgia", "Liberation Serif", serif;
        font-weight: 700;
        text-anchor: middle;
        dominant-baseline: central;
      }
      .extinct-badge-text {
        font-family: "Inter", "Liberation Sans", Arial, sans-serif;
        font-size: 20px;
        font-weight: 800;
        fill: #ffffff;
        text-anchor: middle;
        dominant-baseline: central;
      }
      .origin-label {
        font-family: "Inter", "Liberation Sans", Arial, sans-serif;
        font-size: 46px;
        font-weight: 700;
        fill: #1e293b;
        text-anchor: middle;
      }
      .legend-text {
        font-family: "Inter", "Liberation Sans", Arial, sans-serif;
        font-size: 26px;
        font-weight: 600;
        fill: #475569;
      }
    ]]></style>
''')

    # ClipPaths for all 142 organism medallions
    for o in orgs:
        cx = o["x"] * SCALE
        cy = o["y"] * SCALE
        r = o["r"] * SCALE
        parts.append(f'    <clipPath id="clip-{o["id"]}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></clipPath>')
    parts.append('  </defs>\n')

    # Background + subtle editorial border
    parts.append(f'  <rect class="poster-bg" x="0" y="0" width="{W}" height="{H}"/>')
    parts.append(f'  <rect x="44" y="44" width="{W-88}" height="{H-88}" rx="28" fill="none" stroke="#e2e8f0" stroke-width="4"/>\n')

    # Layer 1: Phylogenetic Tree Branches
    parts.append('  <g id="branches-layer">')
    for d_orig, color, sw, extra in BRANCHES:
        d_scaled = scale_path(d_orig, SCALE)
        sw_scaled = sw * SCALE
        extra_str = f" {extra}" if extra else ""
        parts.append(f'    <path class="branch" d="{d_scaled}" stroke="{color}" stroke-width="{sw_scaled:.1f}"{extra_str}/>')
    parts.append('  </g>\n')

    # Layer 2: Clickable Clade Ribbon Badges (with unified hover metadata & timelines)
    parts.append('  <g id="clades-layer">')
    for c in clades_list:
        label = c["name"]
        cx, cy = c["x"] * SCALE, c["y"] * SCALE
        bw = max(130, len(label) * 16.5 + 36)
        bh = 44
        url = html.escape(c["wiki_url"])
        name_esc = html.escape(label)
        ext_esc = html.escape(c.get("extract", ""))
        o_lbl = html.escape(c["origin_label"])
        e_lbl = html.escape(c["end_label"])
        parts.append(
            f'    <a class="clade-badge wiki-link" href="{url}" target="_blank" rel="noopener noreferrer" '
            f'id="node-{c["id"]}" data-id="{c["id"]}" data-kind="clade" data-name="{name_esc}" data-sci="Clade" '
            f'data-clade="{name_esc}" data-extinct="false" '
            f'data-origin-mya="{c["origin_mya"]}" data-end-mya="{c["end_mya"]}" '
            f'data-origin-label="{o_lbl}" data-end-label="{e_lbl}" '
            f'data-wiki="{url}" data-extract="{ext_esc}" data-cx="{cx:.1f}" data-cy="{cy:.1f}">\n'
            f'      <title>{name_esc} (Clade) · {o_lbl} → {e_lbl} — Click for Wikipedia</title>\n'
            f'      <g transform="translate({cx:.1f},{cy:.1f}) rotate({c["angle"]})">\n'
            f'        <rect x="{-bw/2:.1f}" y="{-bh/2:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="22" fill="{c["color"]}" stroke="#fdfcfa" stroke-width="4"/>\n'
            f'        <text class="clade-text" x="0" y="1">{name_esc}</text>\n'
            f'      </g>\n'
            f'    </a>'
        )
    parts.append('  </g>\n')

    # Layer 3: Organism Photo Medallions (all 142 linked to Wikipedia)
    parts.append('  <g id="organisms-layer">')
    for o in orgs:
        oid = o["id"]
        cx = o["x"] * SCALE
        cy = o["y"] * SCALE
        r = o["r"] * SCALE
        color = CLADE_COLORS.get(o["clade"], "#334155")
        wiki_url = o["wiki_url"]
        name_esc = html.escape(o["name"])
        sci_esc = html.escape(o["sci"])
        ext_esc = html.escape(o.get("extract", ""))
        o_lbl = html.escape(o["origin_label"])
        e_lbl = html.escape(o["end_label"])
        img_path = ROOT / o["image_file"]
        data_uri = b64_jpeg(img_path)

        extinct_svg = ""
        if o.get("extinct"):
            ex = cx + r * 0.72
            ey = cy + r * 0.72
            extinct_svg = (
                f'\n      <circle cx="{ex:.1f}" cy="{ey:.1f}" r="18" fill="#1e293b" stroke="#fdfcfa" stroke-width="3.5"/>'
                f'\n      <text class="extinct-badge-text" x="{ex:.1f}" y="{ey+1:.1f}">E</text>'
            )

        label_y = cy + r + 28
        sci_y = cy + r + 52

        parts.append(
            f'    <a class="org-node wiki-link" href="{html.escape(wiki_url)}" target="_blank" rel="noopener noreferrer" '
            f'id="node-{oid}" data-id="{oid}" data-kind="organism" data-name="{name_esc}" data-sci="{sci_esc}" '
            f'data-clade="{o["clade"]}" data-extinct="{"true" if o.get("extinct") else "false"}" '
            f'data-origin-mya="{o["origin_mya"]}" data-end-mya="{o["end_mya"]}" '
            f'data-origin-label="{o_lbl}" data-end-label="{e_lbl}" '
            f'data-wiki="{html.escape(wiki_url)}" data-extract="{ext_esc}" data-cx="{cx:.1f}" data-cy="{cy:.1f}">\n'
            f'      <title>{name_esc} ({sci_esc}) · {o_lbl} → {e_lbl} — Click for Wikipedia</title>\n'
            f'      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r+6:.1f}" fill="#ffffff" filter="url(#medallion-shadow)"/>\n'
            f'      <image href="{data_uri}" x="{cx-r:.1f}" y="{cy-r:.1f}" width="{r*2:.1f}" height="{r*2:.1f}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#clip-{oid})"/>\n'
            f'      <circle class="ring-outer" cx="{cx:.1f}" cy="{cy:.1f}" r="{r+2:.1f}" fill="none" stroke="{color}" stroke-width="6"/>'
            f'{extinct_svg}\n'
            f'      <text class="org-name" x="{cx:.1f}" y="{label_y:.1f}">{name_esc}</text>\n'
            f'      <text class="org-sci" x="{cx:.1f}" y="{sci_y:.1f}">{sci_esc}</text>\n'
            f'    </a>'
        )
    parts.append('  </g>\n')

    # Layer 4: Domain & Era Header Boxes (with unified hover metadata & timelines)
    def domain_attrs(did, subtitle):
        d = domains_map[did]
        cx, cy = d["x"] * SCALE, d["y"] * SCALE
        url = html.escape(d["wiki_url"])
        name_esc = html.escape(d["name"])
        ext_esc = html.escape(d.get("extract", ""))
        o_lbl = html.escape(d["origin_label"])
        e_lbl = html.escape(d["end_label"])
        return (
            f'class="domain-box wiki-link" href="{url}" target="_blank" rel="noopener noreferrer" '
            f'id="node-{did}" data-id="{did}" data-kind="domain" data-name="{name_esc}" data-sci="{html.escape(subtitle)}" '
            f'data-clade="domain" data-extinct="false" '
            f'data-origin-mya="{d["origin_mya"]}" data-end-mya="{d["end_mya"]}" '
            f'data-origin-label="{o_lbl}" data-end-label="{e_lbl}" '
            f'data-wiki="{url}" data-extract="{ext_esc}" data-cx="{cx:.1f}" data-cy="{cy:.1f}"',
            f'{name_esc} ({subtitle}) · {o_lbl} → {e_lbl} — Click for Wikipedia'
        )

    parts.append('  <g id="domains-layer">')

    # Computera (top center)
    attrs, title = domain_attrs("domain_computera", "Technological Era")
    parts.append(f'''    <a {attrs}>
      <title>{title}</title>
      <rect x="{352*SCALE:.1f}" y="{20*SCALE:.1f}" width="{212*SCALE:.1f}" height="{42*SCALE:.1f}" rx="12" fill="#ffffff" stroke="#0f766e" stroke-width="9" filter="url(#box-shadow)"/>
      <text class="domain-title" x="{458*SCALE:.1f}" y="{42*SCALE:.1f}" font-size="92" fill="#0f766e">Computera</text>
    </a>''')

    # Eukarya (bottom center)
    attrs, title = domain_attrs("domain_eukarya", "Domain of Life")
    parts.append(f'''    <a {attrs}>
      <title>{title}</title>
      <rect x="{404*SCALE:.1f}" y="{888*SCALE:.1f}" width="{164*SCALE:.1f}" height="{40*SCALE:.1f}" rx="10" fill="#ffffff" stroke="#b91c1c" stroke-width="8" filter="url(#box-shadow)"/>
      <text class="domain-title" x="{486*SCALE:.1f}" y="{909*SCALE:.1f}" font-size="88" fill="#b91c1c">Eukarya</text>
    </a>''')

    # Archaea (bottom left-center)
    attrs, title = domain_attrs("domain_archaea", "Domain of Life")
    parts.append(f'''    <a {attrs}>
      <title>{title}</title>
      <rect x="{250*SCALE:.1f}" y="{932*SCALE:.1f}" width="{144*SCALE:.1f}" height="{36*SCALE:.1f}" rx="10" fill="#ffffff" stroke="#0f172a" stroke-width="8" filter="url(#box-shadow)"/>
      <text class="domain-title" x="{322*SCALE:.1f}" y="{951*SCALE:.1f}" font-size="82" fill="#0f172a">Archaea</text>
    </a>''')

    # Bacteria (bottom right-center)
    attrs, title = domain_attrs("domain_bacteria", "Domain of Life")
    parts.append(f'''    <a {attrs}>
      <title>{title}</title>
      <rect x="{564*SCALE:.1f}" y="{932*SCALE:.1f}" width="{156*SCALE:.1f}" height="{36*SCALE:.1f}" rx="10" fill="#ffffff" stroke="#0f172a" stroke-width="8" filter="url(#box-shadow)"/>
      <text class="domain-title" x="{642*SCALE:.1f}" y="{951*SCALE:.1f}" font-size="82" fill="#0f172a">Bacteria</text>
    </a>''')

    # Origin of Life (root)
    attrs, title = domain_attrs("domain_origin", "Abiogenesis")
    parts.append(f'''    <a {attrs}>
      <title>{title}</title>
      <circle cx="{436*SCALE:.1f}" cy="{1018*SCALE:.1f}" r="30" fill="#1e3a8a"/>
      <text class="origin-label" x="{436*SCALE:.1f}" y="{1042*SCALE:.1f}">Origin of Life</text>
    </a>''')

    # Extinct legend (bottom right)
    parts.append(f'''    <g transform="translate({816*SCALE:.1f}, {1034*SCALE:.1f})">
      <circle cx="0" cy="0" r="24" fill="#1e293b"/>
      <text class="extinct-badge-text" x="0" y="1" font-size="24">E</text>
      <text class="legend-text" x="38" y="9">EXTINCT</text>
    </g>''')

    parts.append('  </g>\n')
    parts.append('</svg>\n')

    OUT_SVG.write_text("\n".join(parts), encoding="utf-8")
    size_mb = OUT_SVG.stat().st_size / (1024 * 1024)
    print(f"Generated {OUT_SVG} ({size_mb:.2f} MB) with {len(orgs)} organisms and {len(CLADE_BADGES)} clade links.")


if __name__ == "__main__":
    build_svg()
