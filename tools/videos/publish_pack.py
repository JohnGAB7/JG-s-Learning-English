#!/usr/bin/env python3
"""Build the publication pack: one folder per playlist, one sub-folder per video with everything needed to upload.

    python3 tools/videos/publish_pack.py [--out /mnt/project-files/publication] [a1-001 ...]

For each rendered video (tools/videos/out/<id>.mp4 + -meta.json) it writes:
    youtube/<LEVEL>-<name>/<ID>-<slug>/ video.mp4 · subtitles-en.srt · thumbnail.png · youtube.md (title,
    description with chapters and the CURRENT site link, tags) · youtube-quiz.md (if a manifest exists)
plus PLAYLIST.md per level and the channel kit (00-channels/). The site link lives only in the description,
never in the video, so it can be updated here without re-rendering.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import render as R  # noqa: E402

SITE = "https://johngab7.github.io/JG-s-Learning-English/"   # current public site (change here only)
CHANNEL = "JG's Learning English"
SLOGAN = "Clear English. For everyone."
CREDITS = "Voice: Kokoro-82M synthetic voice (Apache-2.0). Icons: Noto Emoji (SIL OFL 1.1)."

LEVELS = {
    "a1": ("A1", "Beginner", "Débutant", "Your first steps in English: to be, introducing yourself, numbers, the present tenses and daily life."),
    "a2": ("A2", "Elementary", "Élémentaire", "Talk about the past and the future, compare, and write simple messages."),
    "b1": ("B1", "Intermediate", "Intermédiaire", "Present perfect, conditionals, telling stories, giving opinions and taking part in meetings."),
    "b2": ("B2", "Upper intermediate", "Intermédiaire avancé", "Passive, reported speech, nuance, presentations and interviews."),
    "c1": ("C1", "Advanced", "Avancé", "Idioms, professional and academic English, negotiation and precise, natural expression."),
}
CHAPTERS = {"opening": "Welcome", "goals": "Today's goals", "warmup": "Warm-up", "model": "Listen: the dialogue",
            "understand": "The rule, step by step", "notice": "Pronunciation and nuances", "mistakes": "Common mistakes",
            "practice": "Practice", "transfer": "Your turn: real life", "check": "Quick check", "recap": "Recap",
            "closing": "What's next"}


def mmss(t: float) -> str:
    m, s = divmod(int(round(t)), 60)
    return f"{m}:{s:02d}"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("’", "").replace("'", "")).strip("-")


def lesson(lang, key):
    f = ROOT / "tools/data" / lang / "lessons" / f"{key}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def chapters(meta: dict) -> list[tuple[float, str]]:
    """YouTube chapters from the real stage starts: first at 0:00, each at least 10 s, at least 3."""
    out = []
    for sc in meta["scenes"]:
        st = sc["stage"]
        if not out or out[-1][2] != st:
            out.append([sc["start_s"], CHAPTERS.get(st, st), st])
    out[0][0] = 0.0
    merged = []
    for t, name, st in out:
        if merged and t - merged[-1][0] < 10:      # too short: fold into the previous chapter
            continue
        merged.append([t, name, st])
    if meta["duration_s"] - merged[-1][0] < 10 and len(merged) > 3:
        merged.pop()
    return [(t, n) for t, n, _ in merged]


def thumbnail(en: dict, key: str, path: Path):
    lvl, num = key.split("-")
    im = R.dark_bg(0.0, "open").convert("RGBA")   # t=0: ribbons only, no arc
    logo = Image.open(ROOT / "tools/brand/logo-dark-512.png").convert("RGBA").resize((330, 330))
    im.alpha_composite(logo, (R.W - 140 - 330, 380))
    im.alpha_composite(R.pill(f"{lvl.upper()} · LESSON {int(num)}", R.C["gold"], R.C["forest"], 54, (36, 16)), (150, 300))
    for size in (170, 150, 130, 115):   # long titles: shrink so title + subtitle stay inside the frame
        t = R.text_el(en["titre"], "serif_b", size, R.C["ivory"], 1200, 1.1)
        if t.height <= 440:
            break
    im.alpha_composite(t, (150, 430))
    sub = R.text_el("Learn English · clear and simple", "sans", 54, R.C["sage"], 1300)
    im.alpha_composite(sub, (150, min(430 + t.height + 30, 960)))
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)


def video_pack(key: str, out: Path) -> Path | None:
    en, fr = lesson("en", key), lesson("fr", key)
    lvl, num = key.split("-")
    L = LEVELS[lvl]
    pl = out / "youtube" / f"{L[0]}-{slug(L[1])}"
    vd = pl / f"{key.upper()}-{slug(en['titre'])}"
    mp4, meta_f = HERE / "out" / f"{key}.mp4", HERE / "out" / f"{key}-meta.json"
    if not (mp4.exists() and meta_f.exists()):
        return None
    vd.mkdir(parents=True, exist_ok=True)
    meta = json.loads(meta_f.read_text(encoding="utf-8"))
    shutil.copy2(mp4, vd / "video.mp4")
    shutil.copy2(HERE / "out" / f"{key}.srt", vd / "subtitles-en.srt")
    thumbnail(en, key, vd / "thumbnail.png")
    nxt = f"{lvl}-{int(num) + 1:03d}"
    nen = lesson("en", nxt)
    title = f"{en['titre']} | {L[0]} English lesson {int(num)} | {CHANNEL}"
    if len(title) > 100:
        title = f"{en['titre']} | {L[0]} lesson {int(num)}"
    goals = "\n".join(f"✓ {g}" for g in en["objectifs"])
    chap = "\n".join(f"{mmss(t)} {n}" for t, n in chapters(meta))
    desc = f"""{en['intro']}

In this {L[0]} lesson you will:
{goals}

📘 Full lesson + exercises (free): {SITE}lessons/{key}/
🇬🇧 English-only version: {SITE}en/lessons/{key}/
▶ Next lesson: {nen['titre'] if nen else 'coming soon'} ({L[0]} playlist)

Chapters
{chap}

🇫🇷 {fr['titre']} : explications en français sur le site (lien ci-dessus).

{CHANNEL}. {SLOGAN}
{CREDITS}

#LearnEnglish #EnglishGrammar #{L[0]}English #EnglishLesson #ESL"""
    tags = ["learn English", "English lesson", f"{L[0]} English", "English grammar", en["titre"], "ESL",
            "English for French speakers", "anglais", "apprendre l'anglais", CHANNEL]
    md = f"""# {key.upper()} — fiche de mise en ligne YouTube

**Fichier vidéo :** `video.mp4` ({mmss(meta['duration_s'])}, 1920×1080) · **Miniature :** `thumbnail.png` · **Sous-titres :** `subtitles-en.srt` (anglais)

Les textes à copier dans YouTube sont en anglais (immersion) ; les consignes pour toi sont en français.
**Playlist :** {L[0]} {L[1]} · **Public :** « Non, cette vidéo n'est pas conçue pour les enfants » · **Langue :** anglais · **Catégorie :** Éducation

## Titre ({len(title)}/100 caractères)
{title}

## Description
```
{desc}
```

## Tags (mots-clés)
{", ".join(tags)}

## Après la mise en ligne
- Sous-titres : Sous-titres > Importer un fichier > `subtitles-en.srt` (anglais).
- Écran de fin : éléments « S'abonner » + « Playlist » sur les 15 dernières secondes.
- Quiz : voir `youtube-quiz.md` (YouTube Studio > Éditeur > Quiz ; un quiz enregistré ne se modifie plus).
- Envoie ensuite le lien YouTube à Claude : il sera intégré à la page de la leçon à la fin du projet.
"""
    (vd / "youtube.md").write_text(md, encoding="utf-8")
    q = HERE / "out" / f"{key}-quiz.md"
    if q.exists():
        shutil.copy2(q, vd / "youtube-quiz.md")
    return vd


def playlist_files(out: Path):
    for lvl, (code, name, nom_fr, themes) in LEVELS.items():
        pl = out / "youtube" / f"{code}-{slug(name)}"
        pl.mkdir(parents=True, exist_ok=True)
        vids = sorted(p.name for p in pl.iterdir() if p.is_dir())
        (pl / "PLAYLIST.md").write_text(f"""# Playlist {code} — {name}

**Titre :** {code} English — {name} | {CHANNEL}
**Description :**
```
{code} {name} English lessons, step by step. {themes}
Each video: a real dialogue, the rule in small steps, common mistakes, practice with pauses, and a quick check.
Full lessons and exercises (free): {SITE}

{CHANNEL}. {SLOGAN}
```
**Visibilité :** publique · **Ordre :** par numéro de leçon (manuel).
Playlist {code} {nom_fr}. Les textes à copier dans YouTube sont en anglais.

## Vidéos prêtes à mettre en ligne ({len(vids)})
""" + "".join(f"- {v}\n" for v in vids), encoding="utf-8")


def channel_kit(out: Path):
    k = out / "00-channels"
    k.mkdir(parents=True, exist_ok=True)
    for v in ("light", "dark"):   # light = recommended profile picture (JG, 15/11); dark kept as an alternative
        Image.open(ROOT / f"assets/brand/logo-{v}-original.png").convert("RGBA").resize((800, 800), Image.LANCZOS).save(k / f"avatar-{v}-800.png")
    # YouTube banner 2560x1440; everything important inside the 1546x423 safe area (centre)
    b = R.dark_bg(0.0, "open").resize((2560, 1440), Image.LANCZOS).convert("RGBA")
    logo = Image.open(ROOT / "tools/brand/logo-dark-512.png").convert("RGBA").resize((300, 300))
    b.alpha_composite(logo, (507 + 40, 720 - 150))
    t = R.text_el(CHANNEL, "serif_b", 96, R.C["ivory"], 1100)
    b.alpha_composite(t, (507 + 380, 720 - 130))
    s2 = R.text_el(SLOGAN, "sans", 56, R.C["gold"], 1100)
    b.alpha_composite(s2, (507 + 384, 720 - 130 + t.height + 10))
    b.convert("RGB").save(k / "youtube-banner-2560x1440.png")
    pls = "\n".join(f"- **{c} English — {n}**: {th}" for c, n, _, th in LEVELS.values())
    shutil.copyfile(HERE / "GUIDE-PUBLICATION.md", k / "GUIDE-PUBLICATION.md")
    (k / "CHANNELS.md").write_text(f"""# Créer les chaînes — {CHANNEL}

Même nom, même photo de profil et même identifiant partout. Vérifie la disponibilité dans cet ordre :
`@JGsLearningEnglish` → `@JGLearningEnglish` → `@JGsEnglish`.

Fichiers : `avatar-light-800.png` (photo de profil recommandée, toutes les plateformes ; `avatar-dark-800.png` en alternative) · `youtube-banner-2560x1440.png` (bannière YouTube, le texte est dans la zone visible sur tous les écrans).
Les textes à copier sont en anglais (la chaîne est en immersion anglaise).

## YouTube
- **Nom :** {CHANNEL}
- **Description de la chaîne :**
```
Clear, practical English from A1 to C1, for French speakers and everyone else.
Each lesson: a real dialogue, the rule step by step, common mistakes, practice with pauses and a quick check, in near-total English immersion (French notes on screen only).
Full lessons, exercises and practice studios (free): {SITE}

{CHANNEL}. {SLOGAN}
```
- **Liens (en-tête de la chaîne) :** Website → {SITE}
- **Paramètres d'importation par défaut :** catégorie Éducation · langue anglais · « pas conçue pour les enfants ».
- **Playlists à créer maintenant (une par niveau), dans cet ordre** (titres et descriptions dans `youtube/<niveau>/PLAYLIST.md`) :
{pls}
- Plus tard : « Shorts — key concepts » (vidéos verticales) et « Speak English in Real Life ».

## TikTok
- **Nom :** {CHANNEL} · **Bio (80 caractères max) :** `Clear English. For everyone. A1→C1 lessons, free 👇`
- **Lien dans la bio :** {SITE} (TikTok n'affiche le lien qu'à partir d'un certain nombre d'abonnés ; en attendant, renvoyer vers la chaîne YouTube).
- **Playlists :** A1 · A2 · B1 · B2 · C1 (Shorts uniquement), dès que TikTok les propose sur le profil.

## Instagram
- **Nom :** {CHANNEL} · **Bio (150 caractères max) :** `Clear English. For everyone. 🇬🇧 Short lessons A1→C1 · full videos on YouTube · free lessons on our site 👇`
- **Lien :** {SITE}
- **Stories à la une / collections de Reels :** A1 · A2 · B1 · B2 · C1. (Sur le site : lien seulement, pas d'intégration Instagram.)
""", encoding="utf-8")


def short_pack(key: str, out: Path) -> Path | None:
    """shorts/<LEVEL>/<ID-slug>/: the vertical video + one ready-to-paste text per platform."""
    en, fr = lesson("en", key), lesson("fr", key)
    lvl, num = key.split("-")
    L = LEVELS[lvl]
    mp4, srt = HERE / "out" / f"short-{key}.mp4", HERE / "out" / f"short-{key}.srt"
    if not mp4.exists():
        return None
    d = out / "shorts" / f"{L[0]}-{slug(L[1])}" / f"{key.upper()}-{slug(en['titre'])}"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mp4, d / "short.mp4")
    shutil.copy2(srt, d / "subtitles-en.srt")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                               capture_output=True, text=True).stdout.strip() or 0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "8", "-i", str(mp4), "-frames:v", "1", str(d / "cover.png")], check=False)
    tags = f"#LearnEnglish #English #{L[0]}English #EnglishGrammar #ESL #apprendrelanglais"
    title = f"{en['titre']} in under {2 if dur < 120 else 3} minutes | {L[0]} English #Shorts"
    if len(title) > 100:
        title = f"{en['titre']} | {L[0]} English #Shorts"
    yt = f"""{en['intro']}

📘 Full lesson + exercises (free): {SITE}lessons/{key}/
▶ Full video lesson: on the channel ({L[0]} playlist)

{CHANNEL}. {SLOGAN}
{CREDITS}

{tags}"""
    cap = f"""{en['titre']} ({L[0]}) 🇬🇧 Watch, then try the quick check at the end!
Full lesson + exercises (free): link in bio.
{tags} #englishteacher #englishlesson"""
    md = f"""# {key.upper()} — Short : fiches de mise en ligne

**Fichier :** `short.mp4` ({mmss(dur)}, 1080×1920, sous-titres anglais incrustés) · **Couverture :** `cover.png` · **Sous-titres :** `subtitles-en.srt`
Les textes à copier sont en anglais ; les consignes pour toi sont en français. Aucun lien n'est dans la vidéo : il est seulement ici.

## YouTube Shorts
**Titre ({len(title)}/100) :** {title}
**Playlist :** « Shorts — key concepts » · **Public :** pas conçue pour les enfants · **Langue :** anglais
**Description :**
```
{yt}
```
Après la mise en ligne : dans « Vidéo associée », choisis la vidéo longue {key.upper()} (le Short renvoie alors directement vers elle).

## TikTok
**Légende :**
```
{cap}
```
Lien du site dans la bio : {SITE} · Playlist TikTok {L[0]} dès qu'elle est disponible.

## Instagram Reels
**Légende :**
```
{cap}
```
Lien du site dans la bio : {SITE} (pas de lien cliquable dans les légendes Instagram).

🇫🇷 Leçon en français sur le site : {fr['titre']} — {SITE}lessons/{key}/
"""
    (d / "post.md").write_text(md, encoding="utf-8")
    return d


def shorts_readme(out: Path):
    sh = out / "shorts"
    sh.mkdir(exist_ok=True)
    n = sorted(str(p.parent.relative_to(sh)) for p in sh.glob("*/*/short.mp4"))
    (sh / "README.md").write_text("# Shorts (YouTube Shorts · TikTok · Instagram Reels)\n\n"
        "Vidéos verticales 9:16 (moins de 2 min 55), une par leçon : les notions clés, puis un mini-quiz. Un dossier par niveau, "
        "puis un sous-dossier par Short avec `short.mp4`, `cover.png`, `subtitles-en.srt` et `post.md` (titre, description et "
        "légendes prêts à coller pour chaque plateforme). Les Shorts ne vont pas sur le site ; ils renvoient au site et à la vidéo longue.\n\n"
        f"## Shorts prêts ({len(n)})\n" + "".join(f"- {x}\n" for x in n), encoding="utf-8")


def main(argv):
    out = Path("/mnt/project-files/publication")
    if "--out" in argv:
        out = Path(argv[argv.index("--out") + 1])
        argv = [a for a in argv if a not in ("--out", str(out))]
    keys = argv or sorted(p.name[:-4] for p in (HERE / "out").glob("*.mp4") if "-preview" not in p.name and not p.name.startswith("short-"))
    out.mkdir(parents=True, exist_ok=True)
    channel_kit(out)
    for k in keys:
        vd = video_pack(k, out)
        print(k, vd or "not rendered yet")
        print("short", k, short_pack(k, out) or "not rendered yet")
    shorts_readme(out)
    playlist_files(out)
    (out / "README.md").write_text(f"""# Publication — {CHANNEL}

1. `00-channels/` : **commence par `GUIDE-PUBLICATION.md`** (création des chaînes pas à pas, mise en ligne, calendrier, commentaires épinglés, conseils pour la viralité), puis `CHANNELS.md` (textes, photo de profil, bannière, playlists).
2. `youtube/<niveau>/` : un dossier par playlist (`PLAYLIST.md` = son titre et sa description), puis un sous-dossier par vidéo avec
   `video.mp4`, `thumbnail.png` (miniature), `subtitles-en.srt`, `youtube.md` (titre, description avec chapitres et lien du site, tags) et `youtube-quiz.md`.
3. `shorts/<niveau>/` : un sous-dossier par Short avec `short.mp4`, `cover.png`, `subtitles-en.srt` et `post.md` (textes YouTube Shorts, TikTok, Instagram).

Le lien du site n'est que dans les descriptions, jamais dans les vidéos : si l'adresse change, Claude régénère ce dossier
(`python3 tools/videos/publish_pack.py`) et tu recolles les nouvelles descriptions. Rien ici n'est publié automatiquement.
""", encoding="utf-8")

if __name__ == "__main__":
    main(sys.argv[1:])
