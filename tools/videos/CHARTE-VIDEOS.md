# Charte de création des vidéos d'anglais (format manga)

Source unique des règles vidéo de JG's Learning English, pour les deux comptes Claude. Toute nouvelle décision de JG sur les vidéos est ajoutée ici, datée, le jour même (décision de JG, 14/12/2026 : aucune asymétrie d'information entre les comptes). Plan détaillé : `plans/videos-manga-anglais.md` dans le dépôt privé JohnGAB7/grandir-chaque-jour.

## 1. Format (JG, 14/12/2026)

- Toutes les vidéos repartent de zéro en style manga / bande dessinée, animées en vectoriel. On reprend le savoir-faire du moteur manga d'Actu-Basics (cases, bulles, bandeaux, tampons, tableau à la craie, décors tracés trait par trait), adapté à l'anglais. Actu-Basics n'est qu'une source d'inspiration : son dépôt n'est jamais modifié depuis ce projet.
- Identité de JG's Learning English seulement : palette du site (`tools/palette.css` : sarcelle profond, blanc cassé, vert tilleul, or pour les résultats), logo officiel en fin de vidéo seulement. Jamais la marque Actu-Basics.
- Shorts (TikTok, YouTube Shorts, Instagram) : pas de logo.
- Vectoriel là où il aide : phrases construites mot par mot, -s ou auxiliaire allumé en or, flèches affirmative → négative → question, frises du temps, formes de la bouche.
- Pas de devoir dans la vidéo : le petit devoir reste sur la page de la leçon, la vidéo y renvoie.
- Durée : 8 à 12 minutes en A1 et A2. Short : moins de 2 min 55 (accroche, règle animée, une erreur, mini-dialogue).
- Les vidéos de l'ancien style déjà sur YouTube y restent jusqu'à leur remplacement.

## 2. Déroulé d'une vidéo de leçon

1. Accroche (30 s) dans une vraie situation, avec la question du jour. Ouverture : « Hello! Let's make English clearer, more natural, and easier to use in everyday life. » (jamais le nom de la chaîne au début).
2. La règle, d'abord formelle (bandeau RULE, tableau à la craie), en anglais.
3. L'intuition en vectoriel.
4. Des exemples résolus en contexte, un par case : jusqu'à six (JG, 14/12/2026, 12 h 43 : « allonger avec des exemples »). Puis tous les mots de la leçon (jusqu'à dix) et jusqu'à cinq erreurs fréquentes.
5. Prononciation, avec une pause pour répéter.
6. Erreurs fréquentes : la phrase fausse, le tampon OOPS!, la correction juste en dessous ; jamais l'erreur seule à l'écran.
7. Mini-dialogue de BD à écouter puis imiter (shadowing).
8. À toi ! : deux exercices de la leçon, trois questions chacun, avec compte à rebours et correction. Pas de devoir dans la vidéo.
9. Résumé (À RETENIR), puis la fin, **sans aucun lien à l'écran** (JG, 14/12/2026, 12 h 43) : une phrase à écrire en commentaire, où trouver plus de ressources (la leçon complète avec l'audio, d'autres exercices et les cartes de révision sur le site, lien dans la description), l'invitation à liker, partager et s'abonner, puis « JG's Learning English. Clear English. For everyone. » **Aucun logo dans les vidéos, longues comme Shorts** (JG, 14/12/2026, 12 h 51 : le titre de la leçon suffit ; YouTube ajoute son filigrane en bas à droite).

Mise en scène (JG, 14/12/2026, 12 h 43 et 12 h 46 : « il faut être très méticuleux ») :
- **Aucun visage caché, aucune tête coupée.** Les bulles sont petites : elles n'ont que la taille de leur texte, et une longue réplique s'affiche en courts morceaux successifs, au rythme de la voix. Dans le panneau de droite, la bulle est au-dessus de la tête du personnage, jamais dessus.
- **Dialogue** : à deux, la bulle se place dans l'espace entre les personnages, à hauteur des visages, sa queue vers la bouche de celui qui parle ; à trois ou quatre, les personnages sont plus petits et la bulle passe au-dessus des têtes.
- **Orientation** : les personnages se tournent vers ce qu'ils montrent. Dans les pages de leçon, le personnage est à gauche de l'écran et le tableau à sa gauche à lui, donc à droite de l'écran : les dessins tendent la main de ce côté, sans être retournés (JG, 14/12/2026, 12 h 46 et 12 h 51). Dans un dialogue, chacun est tourné vers le milieu de la scène.
- **Bouches (JG, 15/12/2026, 19 h 06)** : dans les pilotes, les bouches bougeaient bizarrement (rythme fixe, sans lien avec la voix). Pour les vidéos suivantes, la bouche suit le volume de la voix image par image : fermée dans les silences, entrouverte (`--parle`) sur les sons faibles, ouverte (`--a`) sur les sons forts. Les pilotes A1-001 et A2-041 restent tels quels (validés).
- **Vidéos extrêmement vivantes** (JG, 14/12/2026, 12 h 51) : la caméra vit (chaque page arrive par un léger zoom, puis la caméra avance lentement), les personnages respirent, un nouveau personnage entre en sautant depuis le bas, des lignes de vitesse manga accompagnent la surprise et l'erreur, le texte et les tableaux se construisent au rythme de la voix. Ce n'est pas qu'un dialogue du début à la fin : de **courtes mini-vidéos animées** (page `clip` du storyboard : `fichier`, voix facultative en bulle par-dessus, ou `duree` sans voix) s'insèrent entre les pages pour relancer l'attention. Elles se demandent à JG (prompt complet et image de départ, section 5) ou viennent de Pixabay (vidéos libres de droits).
- **Bouches et yeux** : comme Actu-Basics, chaque dessin peut avoir trois variantes sur la même toile, `<nom>--parle` (bouche entrouverte), `<nom>--a` (bouche ouverte sur « a ») et `<nom>--cligne` (yeux fermés). Le moteur fait alors bouger la bouche pendant que le personnage parle (environ 9 changements par seconde) et cligner les yeux toutes les 3,7 s. Les variantes viennent de planches ChatGPT de JG (4 états côte à côte), découpées par `decoupe.py`.

## 3. Personnages (JG, 14/12/2026)

- On utilise le nom **John** et, si possible, les personnages en tenue décontractée déjà dessinés pour Actu-Basics (`assets/personnages/manga/sources/planche-john-tenues.png` du dépôt le-monde-en-chiffres), au lieu de créer de nouveaux personnages. Kofi et Echo, proposés dans le plan, sont abandonnés.
- Look propre aux vidéos d'anglais (JG, 14/12/2026) : John en veste et cravate appartient déjà aux vidéos de statistiques d'Actu-Basics ; dans les vidéos d'anglais, John garde son visage mais change de look. Planche reçue de JG le 14/12/2026 et découpée en 12 sprites (`assets/personnages/manga/`, voir son README) : sweat à capuche ouvert vert tilleul sur t-shirt blanc, jean sarcelle foncé, baskets blanches, casque audio autour du cou, petit badge or en forme de bulle de dialogue ; jamais de veste ni de cravate.
- Planches reçues de JG le 14/12/2026 « pour Marvette et autres », découpées dans `assets/personnages/manga/` : une présentatrice de cours d'anglais (chemise sarcelle), la même femme en scientifique (blouse de labo), et une femme polyvalente (gilet jaune : étudiante, commerçante, entretien, micro). Décision de JG (14/12/2026) : **Marvette** est la présentatrice en chemise sarcelle et, quand le thème s'y prête, la même femme en blouse de scientifique ; elle co-anime avec John. Rôle de la femme en gilet jaune : apprenante des situations de la vie courante (proposition, prénom à choisir).
- Aucun nouveau personnage principal sans demande de JG.
- Rôles : John professeur, Marvette co-animatrice. Apprenante (femme en gilet jaune) : **Kemi**, prénom choisi par Claude à la demande de JG (« donne le prénom que tu veux », 14/12/2026).

Tenues de John (JG, 14/12/2026, 13 h 03) : sweat vert anis (planche d'origine, sprites `john-*`) ou sweat bleu avec casque cuivré (sprites `john-bleu-*`, mêmes 12 poses). Une vidéo garde une seule tenue du début à la fin : clé `"tenues": {"john": "bleu"}` du storyboard ; sans cette clé, la tenue verte.

## 4. Prénoms (JG, 14/12/2026)

- Les personnages secondaires peuvent porter les prénoms des inscrits de la newsletter : **prénom seul**, jamais de nom de famille, de ville, de métier ni aucun détail de leur profil, toujours mêlés à d'autres prénoms. Exception décidée par JG le 14/12/2026 : Marvette peut apparaître en scientifique. La liste des inscrits n'entre jamais dans ce dépôt.
- Mise en œuvre (JG, 14/12/2026 : « mettre les prénoms de toutes les personnes de Grandir chaque jour ») : dans les vidéos seulement, quelques prénoms des dialogues des leçons sont remplacés par les prénoms des inscrits (`prenoms_video` dans `tools/videos/manga/casting.json`), chacun dans trois à cinq vidéos, au milieu d'une centaine d'autres prénoms. Rien ne signale qui est inscrit. Les leçons du site gardent leurs prénoms. Les surnoms ne sont pas utilisés.
- Rien de personnel sur JG dans les vidéos.

## 5. Images, personnages et mini-vidéos (JG, 14/12/2026)

- Claude ne dessine ni personnages, ni décors, ni objets. Quand il en faut pour rendre une vidéo plus vivante, Claude les demande à JG, exactement comme le projet Actu-Basics : un prompt ChatGPT complet par image, prêt à coller tel quel, un bloc par image, jamais de gabarit à compléter.
- **Mini-vidéos (JG, 14/12/2026, 12 h 51 et 12 h 56)** : pour que la vidéo ne soit pas qu'une suite de pages, de courts plans animés (environ 5 s) s'insèrent entre les pages, en ouverture d'une leçon et avant un dialogue notamment. Ils sont toujours **sans voix, sans texte et sans logo** : Claude les assemble (page `clip` du storyboard : plan en plein écran, recadré au centre, ralenti si la voix dure plus longtemps, voix des personnages en bulle par-dessus). Ordre des sources : 1) les plans déjà faits par JG, dans `assets/videos/manga/` (dont six plans repris d'Actu-Basics, sans sa marque) ; 2) Pixabay ; 3) sinon Claude demande le plan à JG, avec l'image de départ et un prompt complet prêt à coller (image vers vidéo), et JG le crée et l'envoie.
- Images : d'abord Pixabay ; si rien n'est satisfaisant, JG les génère avec ChatGPT à partir d'un prompt complet de Claude.
- Les images sont demandées avant de construire la vidéo. Le moteur les détoure sans les retoucher. Nombres, phrases, flèches et schémas restent dessinés par le moteur. Jamais de logo dessiné par une IA.
- Images Pixabay (JG, 14/12/2026) : Pixabay est une source d'images autorisée, comme dans Actu-Basics. On cherche d'abord sur Pixabay (illustrations et images vectorielles de préférence, accordées au style manga), et on ne demande une image ChatGPT à JG que si rien ne convient. Recherche : `render-videos.yml` avec `parts=pixabay` (le seul workflow que Claude lance), candidats poussés sur la branche `ref`, image retenue copiée dans `assets/` avec sa provenance (page, auteur, licence). La clé est le secret GitHub `PIXABAY_API_KEY` de ce dépôt, jamais écrite dans un fichier ni dans un message ; JG l'ajoute dans les réglages du dépôt (même clé que celle d'Actu-Basics, un secret ne se partage pas entre dépôts). Jamais de logo ni de marque reconnaissable.

## 6. Voix et langue

- La voix est toujours en anglais, et l'écran aussi (décision de JG, 14/12/2026 : « on apprend l'anglais, pas le français »). Précision de JG le même jour : de courtes explications en français restent possibles à l'écran, ponctuellement (par exemple le sens de la règle ou le pourquoi d'une erreur), jamais lues par la voix. Voix gratuites, **plusieurs voix pour habituer l'oreille à divers accents, américains et britanniques**, avec une voix principale (décisions de JG, 14/12/2026, 12 h 17, 12 h 30 et 12 h 43 : « Américain et britannique », qui remplace « uniquement des voix européennes » de 12 h 23). Une voix fixe par personnage (`casting.json`) : John et Marvette portent la leçon (Chatterbox depuis le 14/12 à 15 h 41, voir ci-dessous ; avant : Kokoro `am_michael` et `bf_emma`), Kemi `af_heart` ; secondaires (`voix_secondaires`) : af_bella, bf_isabella, af_nicole, af_sarah, bf_emma, af_kore, bm_george, am_fenrir, am_puck, bm_fable. D'autres voix gratuites (Qwen3-TTS, Apache 2.0) pourront s'ajouter après un test d'écoute validé par JG.
- **Voix de John et Marvette : Chatterbox (JG, 14/12/2026, 15 h 29 et 15 h 41, après écoute d'extraits Kokoro, Piper et Chatterbox)** : John = Chatterbox avec le timbre `am_fenrir` ; Marvette = exactement la voix anglaise d'Actu-Basics (Chatterbox Multilingual V3, timbre `af_heart`, même texte de référence de 10 s, expressivité 0,6, cfg 0,5, graine 7, comme `production/tts.yaml` d'Actu-Basics). Dans `casting.json` : `chatterbox:am_fenrir` et `chatterbox:af_heart`. Kemi et tous les personnages secondaires gardent leur voix Kokoro (am_fenrir reste aux voisin aux clés et chauffeur de taxi). Débit 0,9 inchangé. Une réplique qui contient des symboles phonétiques (⟦…⟧) reste lue par Kokoro avec la voix de référence (Chatterbox ne lit pas la phonétique). Le rendu installe Chatterbox dans son propre environnement (render-videos.yml) ; il est plus lent que Kokoro (environ une heure par vidéo). Extraits d'écoute : `/mnt/project-files/videos-manga/voix/` (projet).
- **Débit (JG, 14/12/2026, 12 h 43 et 12 h 51 : « exactement comme dans Actu-Basics », 0,9)** : comme Actu-Basics (DEC-058), Kokoro parle à son rythme naturel puis la voix est ralentie de 10 % sans changer sa hauteur (ffmpeg atempo, `DEBIT` dans render_manga.py). Respiration de 0,6 s entre deux répliques et de 1,1 s entre deux pages.
- Aucune abréviation (someone, something en entier).

## 7. Production et validation

- Shorts manga (JG, 14/12/2026, 12 h 14) : chaque vidéo a son Short vertical 9:16 de moins de 2 min 55, fait des pages marquées « Short » du storyboard (accroche, règle, une erreur, dialogue), sans aucun logo et sans mention de YouTube ; le nom « JG's Learning English » seulement en petit ; carte de fin « Full lesson, exercises and more: link in bio ». Rendu par `render_manga.py <id> --short`, lancé avec la vidéo longue (`parts=manga`). JG voit chaque vidéo longue et ses Shorts avant tout rangement.

- Animations vectorielles (JG, 14/12/2026 : « mettre de la vectorisation comme les grandes chaînes YouTube si nécessaire ») : quand cela aide à comprendre, les éléments se tracent trait par trait avec une pointe de crayon (cadre de la règle au tableau, filet des tableaux, soulignement des exemples, cercle autour de la correction). Formules, tableaux et figures restent dessinés par le moteur, nets, dans un style propre à JG's Learning English, sans copier l'apparence d'une autre chaîne ; jamais par simple décoration.

- Rendu sur GitHub Actions avec `.github/workflows/render-videos.yml`, jamais en local. C'est le seul workflow que Claude lance.
- Chaque vidéo reste un brouillon tant que JG ne l'a pas validée. La publication est faite par JG.
- Ordre : storyboards écrits par lots (section 9), relus par le compte principal, puis rendus ; les pilotes A1-001 et A2-041 sont validés par JG avant les autres rendus ; épisode 1 de « Sans tuteur » après les pilotes.

- **Publication (JG, 15/12/2026, 19 h 11 et 19 h 13)** : plan et fiche de publication pour YouTube, TikTok, Instagram et Facebook dans `/mnt/project-files/videos-manga/PLAN-PUBLICATION.md` (copie : `plans/publication-videos-manga.md` du dépôt grandir-chaque-jour), mis à jour par Claude à chaque vidéo validée (calendrier, titres, descriptions, légendes, commentaire épinglé). On repart de zéro : rien de l'ancien format n'est considéré comme publié, A1-001 est la première vidéo de la chaîne. Rythme proposé : longue A2 le lundi et longue A1 le jeudi à 18 h (YouTube, Facebook), Short le lendemain à 18 h (YouTube Shorts, TikTok, Instagram, Facebook). La publication reste faite par JG.

- **Deux leçons par jour et stock (JG, 20/12/2026, 8 h 16 ; DEC-115 d'Actu-Basics, valable pour toutes les vidéos et toutes les IA)** : les vidéos d'anglais passent à **deux par jour, une le matin et une le soir**, toute la semaine (le rythme d'une par jour venait d'un stock insuffisant). Règle générale : quand le stock suffit, la production de nouvelles vidéos s'arrête ; elle ne reprend que lorsque le stock de vidéos prêtes (rendues, non publiées) de la chaîne descend à **10**. Le 20/12, le stock d'anglais prêt (A1-006 à A1-010) est sous 10 : la production d'anglais continue. Avant de produire, compter le stock.

## 8. Coordination entre les comptes (JG, 14/12/2026)

- Tout plan ou document rédigé par un compte est aussi enregistré en Markdown dans `plans/` du dépôt grandir-chaque-jour (les documents Claude d'un compte sont invisibles pour l'autre).
- Toute décision de JG sur les vidéos est reportée ici, datée, et notée dans `REPRISE.md`.
- Production en continu (JG, 24/12/2026, 1 h 36) : « fais tout ça… tu peux compléter tous les cours du site et même lancer la production de plusieurs vidéos et les faire en continu ». Les vidéos d'anglais sont produites par lots de plusieurs vidéos à la fois, sans attendre la publication des précédentes (plus de limite de stock pour l'anglais). Le second compte produit l'A2 à partir de A2-046 ; la publication reste au fil « Diffusion ».
- Publication par le robot (JG, 19/12/2026) : les vidéos produites (longues, Shorts, sous-titres, textes de publication) sont transmises par dépôt au robot de publication d'Actu-Basics : branche de la session dans JohnGAB7/Actu-Basics, dossier `lot/` (`en-<id>.mp4.partNNN` en parts de 90 Mo, `en-<id>-short.mp4`, `.srt`). La coordination se fait sur l'issue #102 de ce dépôt et sur l'issue #88 d'Actu-Basics ; la file du robot (A1 d'abord, une vidéo par jour à 18 h) fait foi pour les dates.

## 9. Partage du travail entre les deux comptes (JG, 14/12/2026, 11 h 04 ; remplace le partage par niveau de 11 h)

- **Le second compte écrit tout** : les cours manquants et les storyboards de toutes les vidéos A1 et A2, en grand nombre, sur plusieurs branches (`claude2/storyboards-a1-…`, `claude2/storyboards-a2-…`, `claude2/lecons-a2-…`), chacune avec sa PR.
- **Le compte principal relit et valide** chaque PR de storyboards ou de cours (relecture de la PR sur GitHub, avec ses corrections). Le second ne lance le rendu d'une vidéo qu'après cette validation, puis JG valide la vidéo rendue avant toute publication.
- Si le principal est en pause, les PR attendent sa relecture ; le second continue d'écrire les lots suivants.
- **Relais complet (JG, 14/12/2026, 14 h 42)** : le compte principal n'a plus de crédits ; le second fait tout le chantier (relecture comprise, rendus sur GitHub Actions, téléchargement, vérification image par image, envoi à JG). Les vidéos vérifiées sont rangées dans `/mnt/project-files/videos-manga/<niveau>/<id>/` du projet (longue, Short, sous-titres), puis zippées une fois vues par JG.
- Cohérence : un seul moteur (`tools/videos/manga/`), une seule charte, un seul casting (section 10) ; chaque storyboard note les personnages secondaires utilisés dans le tableau « Vidéos » (section 11).

## 10. Casting (JG, 14/12/2026)

Animateurs, dans toutes les vidéos : **John** (professeur, sweat vert tilleul, `john-*`) et **Marvette** (co-animatrice, chemise sarcelle `presentatrice-*`, ou blouse de scientifique `scientifique-*` quand le thème s'y prête).

Apprenante des situations : la femme en gilet jaune (`polyvalente-*` : étudiante, commerçante, entretien, micro), **Kemi** (14/12/2026).

Personnages secondaires (planches de JG du 14/12/2026 ; poses en pied découpées, bustes et expressions disponibles sur les planches dans `assets/personnages/manga/sources/`, à découper au besoin) :

| Sprite | Qui | Planche |
| --- | --- | --- |
| `voisin-lunettes-pied` | voisin à lunettes, chemise bleue, sacoche | planche-voisins |
| `voisine-tresses-pied` | voisine aux tresses, chemise corail, carnet et téléphone | planche-voisins |
| `voisine-ainee-pied` | voisine âgée, pagne, panier du marché | planche-voisins |
| `voisin-chemise-jaune-pied` | voisin sportif, chemise jaune, ballon | planche-voisins |
| `infirmiere-pied` | infirmière | planche-metiers |
| `serveur-cafe-pied` | serveur de café | planche-metiers |
| `responsable-pied` | responsable de bureau, tablette | planche-metiers |
| `etudiant-pied` | étudiant, sweat vert, sac à dos | planche-metiers |
| `chauffeur-taxi-pied` | chauffeur de taxi | planche-services |
| `serveuse-pied` | serveuse de restaurant | planche-services |
| `voisin-cles-pied` | nouveau voisin, carton et clés | planche-services |
| `cliente-pied` | cliente, sac en toile | planche-services |

Prénoms des secondaires : prénoms seuls (section 4), fixés à la première apparition et notés dans ce tableau, puis gardés.

## 11. Vidéos

| Leçon | Niveau | Écrit par | État (storyboard → relu → rendu → validé JG) | Personnages secondaires |
| --- | --- | --- | --- | --- |
| A1-001 | A1 | second | **validée par JG le 15/12/2026** (rendu Chatterbox, 8 min 15 + Short 1 min 03) | Anna, Karim |
| A2-041 | A2 | second | **validée par JG le 15/12/2026** (rendu Chatterbox, 10 min 27 + Short 1 min 26) | Sophie, Daniel |
| A1-002 à A1-040, A2-042 à A2-090 | A1, A2 | second | storyboards écrits (PR #65 à #72, #82) ; rendu après validation des pilotes par JG | casting.json |

## 12. Séries « English in Real Life » et « Say it your way » (JG, 24/12/2026)

- **English in Real Life** (JG, 22 h 10 et 22 h 17) : une vidéo longue par bloc de notions (le présent, le passé, le futur…), environ 30 min, qui applique toutes les règles et particularités de la notion à une douzaine de domaines de la vie (matin, famille, travail, courses, voyage, santé…). Chaque chapitre : scène, « Why this tense? », règle, erreur OOPS!, « Your turn ». Rythme validé par JG sur le chapitre test (23 h 46 : « Très bien »). Contenu : `tools/videos/manga/vie/<bloc>.py`, storyboards par `storyboard_vie.py` (un storyboard par chapitre, rendus en parallèle puis assemblés), branche `claude/vie-quotidienne-present`. Plan : `/mnt/project-files/videos-vie-quotidienne/PLAN-SERIE.md`.
- **Say it your way** (JG, 23 h 46) : à côté, des vidéos sans aucune explication de grammaire, seulement des scènes de la vie courante et des tournures prêtes à réadapter à sa propre situation (« I usually ___ at ___ »), écoute, répétition et pause pour dire sa version. Contenu : `tools/videos/manga/vie/phrases_<bloc>.py`.

## 13. Carrousels avec voix : rythme entre les images (JG, 01/01/2027)

- JG (01/01/2027, 8 h 01 Bruxelles) trouve l'attente entre les images des carrousels trop longue : l'image suivante apparaît **1 à 2 s après la fin de la voix** (environ la moitié de l'attente d'avant), pour **chaque image**, pas seulement la première. Retenu : 1,5 s.
- La pause de réflexion de l'image d'exercice (« À toi » / « Your turn ») reste telle quelle (15 s dans Actu-Basics).
- Vaut pour tous les carrousels rendus à partir du 01/01/2027, sur toutes les chaînes. Même règle dans Actu-Basics : `outils/carrousels/video.py` (PR JohnGAB7/Actu-Basics#524, DEC-138).

## 14. Précision avant tout (JG, 02/01/2027)

- JG : « Je voudrais qu'on soit très précis, nous ne sommes pas là pour tromper les gens. » Vaut pour les vidéos, Shorts, carrousels, titres, légendes et miniatures.
- On ne met ❌, « Nope », « OOPS! » ou une phrase barrée que sur une phrase vraiment fausse dans le sens donné, vérifiée dans un dictionnaire ou une grammaire de référence. Une forme seulement moins courante, régionale, ou qui a un autre sens se présente comme telle : « usual: … / also possible when … ».
- Cas d'origine : A1-017 présentait « I'm in the bus » comme une faute. À dire : « I'm on the bus » est la forme habituelle pour un passager ; « in the bus » insiste sur l'intérieur du véhicule (« It was raining, so we waited in the bus »). À appliquer aussi au futur storyboard A2-085 (question « There was a lot of noise ___ the bus » et erreur « I got out of the train » à remplacer, comme sur le site).
- Remplacement d'A1-017 (JG, 02/01/2027, carte « Remplacer carrousel et Short ») : nouveau carrousel et nouveau Short, anciens retirés des réseaux ; la vidéo longue reste, avec une précision en description et en commentaire. Le storyboard A1-017 est relu à la main (`relu-auteur`) : ne pas le régénérer. Pour refaire un Short sans la vidéo longue : `render-videos.yml`, `parts=manga-short`.
