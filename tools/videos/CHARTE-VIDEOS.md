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
2. La règle, d'abord formelle (bandeau RULE, tableau à la craie), terme anglais et traduction à l'écran.
3. L'intuition en vectoriel.
4. Trois exemples résolus en contexte, un par case.
5. Prononciation, avec une pause pour répéter.
6. Erreurs fréquentes : la phrase fausse, le tampon OOPS!, la correction juste en dessous ; jamais l'erreur seule à l'écran.
7. Mini-dialogue de BD à écouter puis imiter (shadowing).
8. À toi ! : deux ou trois questions avec compte à rebours et correction, puis renvoi au site.
9. Résumé (À RETENIR), question au public, invitation à liker, commenter, partager et s'abonner, puis « JG's Learning English. Clear English. For everyone. » et le logo.

## 3. Personnages (JG, 14/12/2026)

- On utilise le nom **John** et, si possible, les personnages en tenue décontractée déjà dessinés pour Actu-Basics (`assets/personnages/manga/sources/planche-john-tenues.png` du dépôt le-monde-en-chiffres), au lieu de créer de nouveaux personnages. Kofi et Echo, proposés dans le plan, sont abandonnés.
- Look propre aux vidéos d'anglais (JG, 14/12/2026) : John en veste et cravate appartient déjà aux vidéos de statistiques d'Actu-Basics ; dans les vidéos d'anglais, John garde son visage mais change de look. Planche reçue de JG le 14/12/2026 et découpée en 12 sprites (`assets/personnages/manga/`, voir son README) : sweat à capuche ouvert vert tilleul sur t-shirt blanc, jean sarcelle foncé, baskets blanches, casque audio autour du cou, petit badge or en forme de bulle de dialogue ; jamais de veste ni de cravate.
- Planches reçues de JG le 14/12/2026 « pour Marvette et autres », découpées dans `assets/personnages/manga/` : une présentatrice de cours d'anglais (chemise sarcelle), la même femme en scientifique (blouse de labo), et une femme polyvalente (gilet jaune : étudiante, commerçante, entretien, micro). Décision de JG (14/12/2026) : **Marvette** est la présentatrice en chemise sarcelle et, quand le thème s'y prête, la même femme en blouse de scientifique ; elle co-anime avec John. Rôle de la femme en gilet jaune : apprenante des situations de la vie courante (proposition, prénom à choisir).
- Aucun nouveau personnage principal sans demande de JG.
- Rôles proposés, en attente de confirmation de JG : John professeur, Lina apprenante.

## 4. Prénoms (JG, 14/12/2026)

- Les personnages secondaires peuvent porter les prénoms des inscrits de la newsletter : **prénom seul**, jamais de nom de famille, de ville, de métier ni aucun détail de leur profil, toujours mêlés à d'autres prénoms. Exception décidée par JG le 14/12/2026 : Marvette peut apparaître en scientifique. La liste des inscrits n'entre jamais dans ce dépôt.
- Rien de personnel sur JG dans les vidéos.

## 5. Images, personnages et mini-vidéos (JG, 14/12/2026)

- Claude ne dessine ni personnages, ni décors, ni objets. Quand il en faut pour rendre une vidéo plus vivante, Claude les demande à JG, exactement comme le projet Actu-Basics : un prompt ChatGPT complet par image, prêt à coller tel quel, un bloc par image, jamais de gabarit à compléter.
- Les mini-vidéos animées (ouvertures, transitions) se demandent aussi à JG, avec un prompt complet et l'image de départ.
- Les images sont demandées avant de construire la vidéo. Le moteur les détoure sans les retoucher. Nombres, phrases, flèches et schémas restent dessinés par le moteur. Jamais de logo dessiné par une IA.

## 6. Voix et langue

- Voix Kokoro, anglais seulement, aucune voix française (une explication en français apparaît en texte à l'écran). Règle actuelle : `af_heart` seule ; le plan propose deux voix (une par personnage), en attente de l'accord de JG.
- Aucune abréviation (someone, something en entier).

## 7. Production et validation

- Rendu sur GitHub Actions avec `.github/workflows/render-videos.yml`, jamais en local. C'est le seul workflow que Claude lance.
- Chaque vidéo reste un brouillon tant que JG ne l'a pas validée. La publication est faite par JG.
- Ordre : deux pilotes (A1-001, A2-041) validés par JG, puis A1 et A2 en alternance ; épisode 1 de « Sans tuteur » après les pilotes.

## 8. Coordination entre les comptes (JG, 14/12/2026)

- Tout plan ou document rédigé par un compte est aussi enregistré en Markdown dans `plans/` du dépôt grandir-chaque-jour (les documents Claude d'un compte sont invisibles pour l'autre).
- Toute décision de JG sur les vidéos est reportée ici, datée, et notée dans `REPRISE.md`.
