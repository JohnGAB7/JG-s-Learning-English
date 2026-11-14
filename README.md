# JG's Learning English

A guided English-learning library from A1 to C1, with self-paced lessons and a curated world-news desk.

## Product direction

This repository powers a static website. Learners can open lessons directly without relying on crowded email threads. Email remains a lightweight notification channel; the site is the canonical home for learning content.

## Main areas

- **Learning paths** — CEFR levels A1, A2, B1, B2 and C1.
- **Lessons** — one page per notion, with explanation, examples, vocabulary, audio links, practice, answer key and common mistakes.
- **News** — important world stories plus a country selector for country-focused coverage.
- **About** — method, editorial standards and how to use the platform.

## Initial lesson migration

The first migration set is based on lessons previously distributed by email:
- A1: 1–8
- A2: 41–48
- B1: 91–96
- B2: 151–157

Do not invent or silently rewrite source lessons. Import the original teaching content, then edit with a clear review trail.

## Architecture

- Static HTML/CSS/JavaScript; no framework required for the first release.
- Lesson data stored separately from page templates.
- News stored as structured records with publication date, country tags and source URLs.
- Country selection is a client-side filter, not a geolocation feature.
- GitHub Pages deployment from the `docs/` directory on `main` (after repository visibility and Pages settings are configured).

## Content quality

- Learner-facing explanations primarily in French at beginner levels; increase English immersion progressively.
- Every vocabulary item includes a Cambridge Dictionary UK/US pronunciation link where available.
- Every news item must cite a reliable original source and show its publication date and relevant geography.
- Clearly label editorial context separately from reported facts.
- No fake live news, no fabricated links, and no implication that the news feed updates automatically unless a verified data pipeline exists.

## Plan du site (où va chaque chose)
| Espace | Adresse | Contenu | Source |
|---|---|---|---|
| Accueil | `docs/index.html` | présentation, accès aux espaces | écrit à la main |
| Parcours | `docs/parcours/` | programme complet A1-C1 par compétence | écrit à la main |
| Parler | `docs/parler/` | situations de la vie courante, vidéos à imiter, shadowing | écrit à la main (vidéos à ajouter) |
| Leçons | `docs/lecons/<niveau>-<numéro>/` | une page par notion de grammaire / vocabulaire | `tools/data/notions_*.py` |
| Réviser | `docs/reviser/` | cartes de vocabulaire, liens EF SET, Cambridge, Anki | généré depuis les leçons |
| Actualités | `docs/actualites/` | monde + filtre pays, chaque fait avec sa source | `tools/data/actualites.json` |
| À propos | `docs/apropos/` | méthode, engagements | écrit à la main |

Ajouter une leçon ou une actualité : modifier `tools/data/`, puis `python3 tools/build.py`.

## Repository status

Initial scaffold. Content and deployment are to be completed in stages.

## Brand assets
- docs/assets/brand/mark-dark.svg: circular mark for dark surfaces (footer).
- docs/assets/brand/mark-light.svg: circular mark for light surfaces (header).
- docs/assets/brand/favicon.svg: compact browser-tab icon.
The mark combines an open book, a speech bubble and a rising gold stroke: learning, speaking and steady progress. Palette: deep teal #123B3A, warm ivory #F7F4EA, sage #AFC8B1, muted gold #D8AD62.
