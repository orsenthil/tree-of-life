#!/usr/bin/env python3
"""Fetch Wikipedia summaries for all 38 clades and 5 domain/era headers."""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "data" / "clades_and_domains.json"
HEADERS = {"User-Agent": "TreeOfLifeSVGBuilder/1.0 (educational project)"}

# (id, name, wiki_title, kind, x, y, color, angle, origin_mya, end_mya, origin_label, end_label)
ITEMS = [
    # 5 Domain / Era Headers
    ("domain_computera", "Computera", "History_of_computing", "domain", 458, 42, "#0f766e", 0, 0.00008, 0, "1940s (Electronic era)", "Present"),
    ("domain_eukarya", "Eukarya", "Eukaryote", "domain", 486, 909, "#b91c1c", 0, 2100, 0, "~2.1 Ga (Paleoproterozoic)", "Present"),
    ("domain_archaea", "Archaea", "Archaea", "domain", 322, 951, "#0f172a", 0, 3500, 0, "~3.5 Ga (Paleoarchean)", "Present"),
    ("domain_bacteria", "Bacteria", "Bacteria", "domain", 642, 951, "#0f172a", 0, 3500, 0, "~3.5 Ga (Paleoarchean)", "Present"),
    ("domain_origin", "Origin of Life", "Abiogenesis", "domain", 436, 1018, "#1e3a8a", 0, 3800, 0, "~3.8–4.0 Ga (Hadean–Eoarchean)", "Present"),

    # 38 Clade Badges
    ("clade_animals", "Animals", "Animal", "clade", 520, 848, "#d97706", -72, 665, 0, "~665 Ma (Cryogenian)", "Present"),
    ("clade_bilaterians", "Bilaterians", "Bilateria", "clade", 494, 754, "#0284c7", 8, 560, 0, "~560 Ma (Ediacaran)", "Present"),
    ("clade_deuterostomes", "Deuterostomes", "Deuterostome", "clade", 514, 704, "#ea580c", -68, 540, 0, "~540 Ma (Early Cambrian)", "Present"),
    ("clade_echinoderms", "Echinoderms", "Echinoderm", "clade", 482, 728, "#ea580c", -12, 518, 0, "~518 Ma (Cambrian)", "Present"),
    ("clade_vertebrates", "Vertebrates", "Vertebrate", "clade", 506, 650, "#dc2626", -68, 518, 0, "~518 Ma (Early Cambrian)", "Present"),
    ("clade_tetrapods", "Tetrapods", "Tetrapod", "clade", 464, 438, "#dc2626", -54, 395, 0, "~395 Ma (Middle Devonian)", "Present"),
    ("clade_amphibians", "Amphibians", "Amphibian", "clade", 536, 412, "#dc2626", 6, 370, 0, "~370 Ma (Late Devonian)", "Present"),
    ("clade_reptiles_birds", "Reptiles & Birds", "Sauropsida", "clade", 488, 374, "#dc2626", -38, 320, 0, "~320 Ma (Carboniferous)", "Present"),
    ("clade_mammals", "Mammals", "Mammal", "clade", 446, 386, "#dc2626", -76, 225, 0, "~225 Ma (Late Triassic)", "Present"),
    ("clade_marsupials", "Marsupials", "Marsupial", "clade", 408, 366, "#dc2626", -18, 125, 0, "~125 Ma (Early Cretaceous)", "Present"),
    ("clade_eutherians", "Eutherians", "Eutheria", "clade", 434, 336, "#dc2626", -82, 160, 0, "~160 Ma (Late Jurassic)", "Present"),
    ("clade_carnivores", "Carnivores", "Carnivora", "clade", 252, 200, "#dc2626", 34, 42, 0, "~42 Ma (Middle Eocene)", "Present"),
    ("clade_odd_toed", "Odd-Toed Ungulates", "Odd-toed_ungulate", "clade", 204, 236, "#dc2626", -6, 56, 0, "~56 Ma (Early Eocene)", "Present"),
    ("clade_primates", "Primates", "Primate", "clade", 442, 246, "#dc2626", -76, 65, 0, "~65 Ma (Paleocene)", "Present"),
    ("clade_apes", "Apes", "Ape", "clade", 468, 200, "#dc2626", -44, 25, 0, "~25 Ma (Late Oligocene)", "Present"),

    ("clade_lophotrochozoans", "Lophotrochozoans", "Lophotrochozoa", "clade", 300, 756, "#9333ea", 4, 550, 0, "~550 Ma (Ediacaran)", "Present"),
    ("clade_molluscs", "Molluscs", "Mollusca", "clade", 224, 764, "#9333ea", -24, 540, 0, "~540 Ma (Early Cambrian)", "Present"),
    ("clade_gastropods", "Gastropods", "Gastropoda", "clade", 168, 792, "#9333ea", -12, 530, 0, "~530 Ma (Early Cambrian)", "Present"),
    ("clade_cephalopods", "Cephalopods", "Cephalopod", "clade", 174, 842, "#9333ea", -52, 530, 0, "~530 Ma (Early Cambrian)", "Present"),
    ("clade_bivalves", "Bivalves", "Bivalvia", "clade", 240, 804, "#9333ea", 68, 520, 0, "~520 Ma (Early Cambrian)", "Present"),
    ("clade_bryozoans", "Bryozoans", "Bryozoa", "clade", 316, 782, "#9333ea", 42, 480, 0, "~480 Ma (Early Ordovician)", "Present"),
    ("clade_annelids", "Annelids", "Annelid", "clade", 216, 720, "#9333ea", 48, 518, 0, "~518 Ma (Early Cambrian)", "Present"),
    ("clade_brachiopods", "Brachiopods", "Brachiopod", "clade", 166, 650, "#9333ea", 58, 530, 0, "~530 Ma (Early Cambrian)", "Present"),

    ("clade_ecdysozoans", "Ecdysozoans", "Ecdysozoa", "clade", 344, 718, "#0284c7", 48, 550, 0, "~550 Ma (Ediacaran)", "Present"),
    ("clade_arthropods", "Arthropods", "Arthropod", "clade", 332, 646, "#0284c7", -76, 539, 0, "~539 Ma (Early Cambrian)", "Present"),
    ("clade_myriapods", "Myriapods", "Myriapoda", "clade", 404, 584, "#0284c7", -12, 428, 0, "~428 Ma (Silurian)", "Present"),
    ("clade_chelicerates", "Chelicerates", "Chelicerata", "clade", 374, 548, "#0284c7", -44, 508, 0, "~508 Ma (Middle Cambrian)", "Present"),
    ("clade_crustaceans", "Crustaceans", "Crustacean", "clade", 282, 582, "#0284c7", 18, 511, 0, "~511 Ma (Cambrian)", "Present"),
    ("clade_hexapods", "Hexapods", "Hexapoda", "clade", 204, 562, "#0284c7", 28, 410, 0, "~410 Ma (Early Devonian)", "Present"),
    ("clade_insects", "Insects", "Insect", "clade", 156, 514, "#0284c7", -82, 407, 0, "~407 Ma (Early Devonian)", "Present"),

    ("clade_fungi", "Fungi", "Fungus", "clade", 554, 838, "#854d0e", -46, 1000, 0, "~1.0 Ga (Tonian)", "Present"),
    ("clade_plants", "Plants", "Plant", "clade", 652, 888, "#15803d", -6, 1600, 0, "~1.6 Ga (Mesoproterozoic)", "Present"),
    ("clade_red_seaweeds", "Red Seaweeds", "Red_algae", "clade", 734, 898, "#16a34a", 8, 1600, 0, "~1.6 Ga (Mesoproterozoic)", "Present"),
    ("clade_land_plants", "Land Plants", "Embryophyte", "clade", 768, 822, "#15803d", -82, 470, 0, "~470 Ma (Ordovician)", "Present"),
    ("clade_seed_plants", "Seed Plants", "Spermatophyte", "clade", 772, 744, "#15803d", -86, 360, 0, "~360 Ma (Late Devonian)", "Present"),
    ("clade_flowering_plants", "Flowering Plants", "Flowering_plant", "clade", 774, 686, "#15803d", -78, 130, 0, "~130 Ma (Early Cretaceous)", "Present"),
    ("clade_monocots", "Monocots", "Monocotyledon", "clade", 734, 656, "#16a34a", 34, 125, 0, "~125 Ma (Early Cretaceous)", "Present"),
    ("clade_eudicots", "Eudicots", "Eudicots", "clade", 784, 596, "#15803d", -80, 125, 0, "~125 Ma (Early Cretaceous)", "Present"),
]


def fetch_summary(wiki_title: str):
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(wiki_title, safe='')}"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as r:
                d = json.loads(r.read().decode("utf-8"))
                ext = d.get("extract", "")
                if len(ext) > 280:
                    ext = ext[:280].rsplit(" ", 1)[0] + "..."
                return d.get("content_urls", {}).get("desktop", {}).get("page", f"https://en.wikipedia.org/wiki/{wiki_title}"), ext
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return f"https://en.wikipedia.org/wiki/{wiki_title}", ""


def main():
    out = []
    for item in ITEMS:
        cid, name, wiki, kind, x, y, color, angle, o_mya, e_mya, o_lbl, e_lbl = item
        wiki_url, extract = fetch_summary(wiki)
        out.append({
            "id": cid,
            "name": name,
            "wiki": wiki,
            "wiki_url": wiki_url,
            "kind": kind,
            "x": x,
            "y": y,
            "color": color,
            "angle": angle,
            "origin_mya": o_mya,
            "end_mya": e_mya,
            "origin_label": o_lbl,
            "end_label": e_lbl,
            "extract": extract,
        })
        time.sleep(0.06)
    OUT_FILE.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = sum(1 for x in out if x["extract"])
    print(f"Saved {len(out)} clades & domains ({ok}/{len(out)} with Wikipedia summaries).")


if __name__ == "__main__":
    main()
