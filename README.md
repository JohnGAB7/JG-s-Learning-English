# JG's Learning English

Site d'apprentissage de l'anglais de A1 à C1, compagnon de la lettre « Grandir chaque jour » : une page par notion (règle, exemples, 5 mots avec lien audio Cambridge, exercice corrigé, piège), une page Vidéos et une page Actualités avec un onglet par pays.

Aucune donnée d'abonné ne doit figurer dans ce dépôt ni sur le site.

## Structure
- `data/notions_a1_a2.py`, `data/notions_b1_c1.py` : le contenu des notions.
- `data/programme.py` : niveaux, plages de numéros, prochaines notions prévues, pays de l'onglet Actualités.
- `data/actualites.json` : les actualités (`date` AAAA-MM-JJ, `pays` = une clé de `PAYS`, `titre`, `source`, `url`).
- `data/videos.json` : les vidéos (`youtube_id`, `titre`, `notion` facultatif).
- `src/` : styles et script ; `build.py` : génère le site dans `docs/`.

## Ajouter une notion
Copier une entrée existante dans le bon fichier de `data/`, changer `n` (numéro dans la plage du niveau) et le contenu. Champs : `n`, `niveau`, `titre`, `intro`, `regle` (liste), `formule`, `exemples` ([anglais, français]), `mots` ([mot, phrase, sens], 5 mots), `exercice` (liste), `corrige` (même longueur), `piege`.

## Publier
```
python3 build.py      # régénère docs/ et vérifie les données
git add -A && git commit -m "…" && git push
```
GitHub Pages sert le dossier `docs/` de la branche `main`.
