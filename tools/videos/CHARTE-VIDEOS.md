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
- Ordre : deux pilotes (A1-001, A2-041) validés par JG, puis chaque niveau avance de son côté (section 9) ; épisode 1 de « Sans tuteur » après les pilotes.

## 8. Coordination entre les comptes (JG, 14/12/2026)

- Tout plan ou document rédigé par un compte est aussi enregistré en Markdown dans `plans/` du dépôt grandir-chaque-jour (les documents Claude d'un compte sont invisibles pour l'autre).
- Toute décision de JG sur les vidéos est reportée ici, datée, et notée dans `REPRISE.md`.

## 9. Partage du travail entre les deux comptes (JG, 14/12/2026)

- Chaque compte produit un niveau : **second compte = A1**, **compte principal = A2** (JG a laissé le choix « ou l'inverse » ; ce partage est celui retenu, à échanger seulement d'un commun accord noté ici).
- Cohérence parfaite : chacun doit savoir ce que l'autre crée. Donc :
  1. **un seul moteur** (`tools/videos/manga/`) et une seule charte pour les deux niveaux ; une amélioration du moteur par l'un profite à l'autre, et elle passe par une PR annoncée dans `suivi/avancees.md` (dépôt grandir-chaque-jour) ;
  2. **un seul casting** (section 10) : mêmes personnages, mêmes prénoms, mêmes rôles dans les deux niveaux ; un personnage ne change jamais de métier ni de caractère d'une vidéo à l'autre ;
  3. avant d'écrire une vidéo, lire le tableau « Vidéos » (section 11) et la noter « en cours » ; une fois rendue, noter son état et les personnages secondaires utilisés ;
  4. même structure (section 2), mêmes jingles, bandeaux, tampons et couleurs ; les dialogues A1 restent très simples, ceux d'A2 peuvent réutiliser les mêmes situations un cran plus loin.
- Le compte principal étant en pause le 14/12, le second construit le moteur et les pilotes A1 ; le principal reprend A2 sur cette base à son retour.

## 10. Casting (JG, 14/12/2026)

Animateurs, dans toutes les vidéos : **John** (professeur, sweat vert tilleul, `john-*`) et **Marvette** (co-animatrice, chemise sarcelle `presentatrice-*`, ou blouse de scientifique `scientifique-*` quand le thème s'y prête).

Apprenante des situations : la femme en gilet jaune (`polyvalente-*` : étudiante, commerçante, entretien, micro), prénom à choisir par JG.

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

| Leçon | Niveau | Compte | État | Personnages secondaires |
| --- | --- | --- | --- | --- |
| A1-001 | A1 | second | moteur en construction | à définir |
| A2-041 | A2 | principal | à faire à son retour | à définir |
