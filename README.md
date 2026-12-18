# Tree of Life — Interactive High-Resolution SVG Explorer

A scalable, high-resolution SVG Tree of Life (`3660 × 4272`) with **142 high-resolution organism photos**, **38 clade badges**, and **5 domain/era headers** — **185 clickable Wikipedia links** in total — paired with an interactive pan-and-zoom web viewer.

## Live Demo
👉 **https://orsenthil.github.io/tree-of-life/**

Direct standalone SVG:
👉 **https://orsenthil.github.io/tree-of-life/tree-of-life.svg**

## Features
- **High-resolution zoomable SVG**: Crisp vector phylogenetic branches, typography, extinct `(E)` markers, and embedded 320×320 Wikipedia/Wikimedia Commons photos for all 142 organisms.
- **Clickable Wikipedia links**: Every organism medallion, clade badge, and domain header (*Computera*, *Eukarya*, *Archaea*, *Bacteria*, *Origin of Life*) links directly to its Wikipedia article.
- **Interactive viewer (`index.html`)**: Smooth mouse-wheel zoom, drag-to-pan, instant species/clade search (`/` shortcut) with fly-to highlighting, and hover summary cards.

## Regenerating the SVG
```bash
python3 scripts/fetch_wikipedia.py
python3 scripts/build_svg.py
```

## Local Preview
```bash
python3 -m http.server 8000
```
Then open `http://localhost:8000`.
