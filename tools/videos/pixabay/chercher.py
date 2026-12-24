"""Recherche d'images Pixabay (JG, 14/12/2026), lancée par `render-videos.yml` (parts=pixabay) sur GitHub Actions.

Entrée : un fichier texte, une recherche par ligne « nom | mots-clés en anglais | type » (type : illustration,
vector, photo ou all ; illustration par défaut). Pour chaque recherche, les meilleurs résultats sont téléchargés
dans `recherches/pixabay/<nom>/` (image en 1280 px au plus) avec leur provenance (page, auteur, licence) dans
`provenance.yaml`, et une planche `planche.jpg` numérote les candidats pour le choix. La clé vient du secret
`PIXABAY_API_KEY` (variable d'environnement), jamais du dépôt.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

API = "https://pixabay.com/api/"
LICENCE = "Pixabay Content License (https://pixabay.com/service/license-summary/)"


def lire(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "jgle-outils/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def chercher(cle: str, mots: str, genre: str, n: int) -> list[dict]:
    params = {"key": cle, "q": mots, "image_type": genre, "safesearch": "true", "per_page": max(3, n),
              "order": "popular", "lang": "en"}
    donnees = json.loads(lire(API + "?" + urllib.parse.urlencode(params)))
    return donnees.get("hits", [])[:n]


def planche(images: list[Path], sortie: Path) -> None:
    vignettes = []
    for p in images:
        im = Image.open(p).convert("RGB")
        im.thumbnail((400, 300))
        fond = Image.new("RGB", (420, 340), "white")
        fond.paste(im, ((420 - im.width) // 2, 30 + (300 - im.height) // 2))
        ImageDraw.Draw(fond).text((10, 6), p.stem, fill="black")
        vignettes.append(fond)
    if not vignettes:
        return
    cols = min(4, len(vignettes))
    lignes = (len(vignettes) + cols - 1) // cols
    tout = Image.new("RGB", (420 * cols, 340 * lignes), "white")
    for i, v in enumerate(vignettes):
        tout.paste(v, ((i % cols) * 420, (i // cols) * 340))
    tout.save(sortie, quality=88)


def main(fichier: str, dossier: str, n: int) -> None:
    cle = os.environ.get("PIXABAY_API_KEY", "")
    if not cle:
        sys.exit("Secret PIXABAY_API_KEY absent : à créer dans les réglages du dépôt (Settings > Secrets > Actions).")
    racine = Path(dossier)
    for ligne in Path(fichier).read_text(encoding="utf-8").splitlines():
        if not ligne.strip() or ligne.lstrip().startswith("#"):
            continue
        champs = [c.strip() for c in ligne.split("|")]
        nom, mots = champs[0], champs[1]
        genre = champs[2] if len(champs) > 2 and champs[2] else "illustration"
        sortie = racine / nom
        sortie.mkdir(parents=True, exist_ok=True)
        resultats = chercher(cle, mots, genre, n)
        provenance, fichiers = [], []
        for i, h in enumerate(resultats, 1):
            url = h.get("largeImageURL") or h.get("webformatURL")
            ext = Path(urllib.parse.urlparse(url).path).suffix or ".jpg"
            f = sortie / f"{nom}-{i:02d}{ext}"
            f.write_bytes(lire(url))
            fichiers.append(f)
            provenance.append({"fichier": f.name, "page": h.get("pageURL"), "auteur": h.get("user"),
                               "id_pixabay": h.get("id"), "type": h.get("type"), "mots_cles": h.get("tags"),
                               "licence": LICENCE, "recherche": mots})
            time.sleep(0.4)
        (sortie / "provenance.yaml").write_text(yaml.safe_dump(provenance, allow_unicode=True, sort_keys=False),
                                                encoding="utf-8")
        planche(fichiers, sortie / "planche.jpg")
        print(f"{nom} : {len(fichiers)} image(s) pour « {mots} » ({genre})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8)
