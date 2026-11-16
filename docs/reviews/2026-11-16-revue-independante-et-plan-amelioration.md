# Revue indépendante du site — constats et plan d'amélioration

**Date :** 16 novembre 2026  
**Périmètre :** pages générées FR/EN, échantillons de leçons A1/B1, scripts de compte et outils Studios/Speaking, documentation et architecture disponibles dans le dépôt.  
**Nature :** revue documentaire et technique du dépôt. Ce document ne prétend pas constituer un audit visuel complet du site en navigateur, ni un audit de sécurité de l'instance Supabase en production.

## Synthèse

Le produit a franchi un cap important : le dépôt présente une expérience bilingue structurée, 155 leçons publiées sur les 290 prévues, 42 thèmes dans Speak, six Studios, un espace personnel et une authentification facultative avec synchronisation d'une partie de la progression.

La priorité n'est pas d'ajouter immédiatement davantage de fonctionnalités. Il faut d'abord rendre l'état réel du contenu parfaitement lisible, fiabiliser les parcours de compte et de progression, puis réduire le coût technique des pages et installer une validation qualité reproductible.

Les propositions ci-dessous sont volontairement formulées comme des actions concrètes. Elles sont à évaluer et à intégrer progressivement, sans présumer de l'implémentation ni des choix déjà en cours.

---

## P0 — Fiabilité du compte et protection des données

### 1. Vérifier le flux Magic Link et envisager PKCE

**Constat observé :** le client Supabase est initialisé dans `docs/assets/js/account.js` avec `flowType: "implicit"`. L'authentification par lien magique est utilisée.

**Risque / conséquence :** un flux d'authentification mal adapté à l'application navigateur peut rendre le retour depuis le lien moins robuste et compliquer le traitement des sessions et des erreurs.

**Solution concrète proposée :**
1. Évaluer le passage à `flowType: "pkce"` pour l'authentification navigateur.
2. Vérifier que le client échange automatiquement le code de retour à l'arrivée sur l'URL (notamment via `detectSessionInUrl`, selon la version et la configuration retenues).
3. Définir une URL de retour autorisée unique et explicite pour les environnements local, preview et production.
4. Traiter visiblement les cas : lien expiré, lien déjà utilisé, mauvais navigateur/appareil, session absente et erreur réseau.
5. Ajouter un test manuel et automatisé du parcours complet : demande du lien → clic → retour sur le site → session active → déconnexion.

**Critère d'acceptation :** un utilisateur peut ouvrir un lien valide et retrouver une session active ; un lien expiré ou invalide produit un message compréhensible et un moyen de recommencer.

**Référence :** documentation officielle Supabase — [PKCE flow](https://supabase.com/docs/guides/auth/sessions/pkce-flow).

### 2. Mettre à jour et stabiliser la dépendance Supabase JS

**Constat observé :** le script charge `@supabase/supabase-js@2.45.4` depuis un CDN.

**Solution concrète proposée :**
1. Vérifier la version stable actuellement compatible avec le projet.
2. Mettre à jour la version épinglée après vérification des changements incompatibles.
3. Centraliser la version dans un seul endroit plutôt que de la répéter dans plusieurs pages.
4. Prévoir une vérification périodique des mises à jour et une procédure de retour arrière.
5. Si le processus de build le permet, envisager d'intégrer la dépendance au build plutôt que de dépendre d'un chargement CDN à l'exécution ; sinon conserver le CDN avec version explicite et stratégie de cache maîtrisée.

**Critère d'acceptation :** une seule version documentée et utilisée, et les parcours de connexion/synchronisation passent les tests après mise à jour.

### 3. Vérifier les politiques Supabase RLS et les privilèges réels

**Constat observé :** le navigateur utilise une clé publique/publishable. C'est un modèle normal pour Supabase, à condition que les permissions côté base soient correctement restreintes. La configuration réelle du projet Supabase et ses politiques ne sont pas vérifiées par cette revue.

**Solution concrète proposée :**
1. Inventorier les tables, vues et fonctions accessibles via la Data API.
2. Activer et vérifier RLS sur chaque table contenant des données utilisateur.
3. Pour chaque opération `SELECT`, `INSERT`, `UPDATE`, `DELETE`, écrire la règle attendue : un utilisateur ne lit et ne modifie que ses propres lignes.
4. Vérifier que les politiques utilisent l'identité authentifiée (par exemple `auth.uid()`) et que les champs d'identité ne peuvent pas être usurpés par le client.
5. Vérifier les privilèges `GRANT` et l'exposition des schémas via la Data API ; ne pas compter uniquement sur RLS si des privilèges trop larges permettent d'autres accès.
6. Ajouter des tests négatifs avec deux comptes distincts : le compte A ne doit jamais lire, modifier ou supprimer les données du compte B.
7. Vérifier qu'aucune clé `service_role` ou aucun secret serveur n'est présent dans les fichiers publics, l'historique ou les artefacts générés.

**Critère d'acceptation :** tests positifs et négatifs documentés pour chaque table exposée ; aucune lecture ni mutation inter-utilisateur possible avec un compte standard.

**Référence :** [Supabase — PKCE et sessions](https://supabase.com/docs/guides/auth/sessions/pkce-flow) et documentation Supabase relative à la sécurité de la base/RLS à appliquer à la configuration réelle.

---

## P1 — Clarté pédagogique et confiance de l'apprenant

### 4. Distinguer clairement les contenus publiés, pilotes et prévus

**Constats observés dans le dépôt :**
- 155 leçons sont présentes pour un programme annoncé de 290 : A1 (40), A2 (42), B1 (35), B2 (20), C1 (18).
- Speak présente 42 thèmes, mais seuls deux parcours pilotes sont entièrement publiés dans les éléments examinés ; les autres sont indiqués comme prévus ou en cours.
- Les six Studios disposent d'activités pilotes, mais ne constituent pas encore six catalogues complets.

**Risque / conséquence :** un apprenant peut interpréter le nombre de thèmes ou de studios comme une promesse de contenu immédiatement disponible.

**Solution concrète proposée :**
1. Ajouter sur la page d'accueil un indicateur « Disponible maintenant » distinct de « Programme prévu ».
2. Sur chaque niveau, afficher le nombre de leçons publiées et le nombre prévu (par exemple « 40 leçons disponibles » plutôt que de laisser entendre que tout le programme est complet).
3. Dans Speak, distinguer visuellement les thèmes publiés, les pilotes et les thèmes à venir ; rendre les éléments non disponibles non ambigus et non trompeurs.
4. Dans chaque Studio, signaler le statut de chaque activité : « activité pilote », « disponible » ou « à venir ».
5. Définir une source de vérité unique pour ces statuts afin d'éviter des chiffres différents entre la page d'accueil, les catalogues et les pages de détail.

**Critère d'acceptation :** depuis la page d'accueil, un nouvel apprenant peut identifier en moins de quelques secondes ce qu'il peut réellement étudier aujourd'hui et ce qui est encore en préparation.

### 5. Identifier clairement les audios générés par le navigateur

**Constat observé :** certaines activités utilisent la synthèse vocale du navigateur (`speechSynthesis`).

**Risque / conséquence :** la voix, la prononciation, le rythme et la disponibilité varient selon le navigateur, le système et les voix installées.

**Solution concrète proposée :**
1. Afficher une mention discrète « Audio généré par votre navigateur » à proximité du contrôle concerné.
2. Prévoir un état d'indisponibilité si `speechSynthesis` n'est pas pris en charge ou si aucune voix utilisable n'est disponible.
3. Permettre à l'apprenant de relancer l'audio et d'arrêter une lecture en cours.
4. Tester au minimum Chrome, Firefox et Safari sur ordinateur et mobile.
5. Pour les contenus où la prononciation est un objectif pédagogique central, envisager à terme des enregistrements de référence contrôlés, avec une validation linguistique, plutôt que de dépendre exclusivement de la synthèse locale.

**Critère d'acceptation :** l'apprenant sait quelle source audio il écoute et n'est jamais bloqué silencieusement si la synthèse vocale échoue.

### 6. Rendre la politique de confidentialité et les contrôles utilisateur plus opérationnels

**Constat observé :** l'interface distingue déjà progression locale et progression synchronisée, ce qui est une bonne base. Les informations sur la suppression, la conservation et les demandes de confidentialité gagneraient à être plus directement actionnables.

**Solution concrète proposée :**
1. Ajouter une page ou une section « Données et confidentialité » accessible depuis l'espace personnel et le pied de page.
2. Présenter sous forme de tableau les données conservées localement, les données synchronisées et la finalité de chacune.
3. Expliquer ce qui est perdu lorsque l'utilisateur efface les données du navigateur, change d'appareil ou se déconnecte.
4. Décrire la procédure de suppression du compte et des données associées, avec un contact ou une action clairement identifiée.
5. Indiquer les durées de conservation réellement appliquées ; ne pas annoncer de durée tant qu'elle n'est pas définie et vérifiée.
6. Distinguer explicitement la suppression du compte, la déconnexion et l'effacement de la progression locale.

**Critère d'acceptation :** l'utilisateur peut comprendre où se trouvent ses données, ce qui est synchronisé et comment demander leur suppression sans devoir chercher dans le code ou contacter l'équipe à l'aveugle.

### 7. Définir une stratégie cohérente de synchronisation et de fusion de progression

**Constat observé :** la synchronisation examinée couvre certaines catégories de progression terminée (leçons, Studios, Speak). Les brouillons d'écriture locaux, certains scores de révision et les notes de conversation ne semblent pas tous couverts par cette synchronisation.

**Risque / conséquence :** l'utilisateur peut croire que « mon espace » signifie que tout son travail est sauvegardé sur son compte, alors que certaines données restent sur l'appareil.

**Solution concrète proposée :**
1. Créer un inventaire explicite des données : progression, réponses, brouillons, scores, notes, préférences.
2. Pour chaque catégorie, choisir et documenter : local uniquement, synchronisée, ou non conservée.
3. Afficher un statut précis par catégorie (« enregistré sur cet appareil », « synchronisé », « synchronisation en attente »).
4. Définir les règles de fusion lors d'une connexion sur un nouvel appareil : priorité à la date la plus récente, fusion par identifiant stable, ou choix utilisateur lorsque les données divergent.
5. Ajouter un export simple des données d'apprentissage (JSON ou CSV) si cela reste compatible avec la portée du produit.
6. Tester les scénarios de connexion tardive, reconnexion, deux appareils et perte du stockage local.

**Critère d'acceptation :** aucune donnée ne semble sauvegardée dans le cloud si elle ne l'est pas réellement ; les règles de fusion sont testées et documentées.

---

## P2 — Performance, qualité et maintenabilité

### 8. Réduire le poids des pages en sortant l'index de recherche du HTML de chaque page

**Constat observé :** l'index global `SITE_SEARCH_INDEX` est embarqué directement dans les pages générées. Sur les pages échantillonnées, les tailles HTML sont d'environ 159 KB pour Speak, 307 KB pour Review et 106 KB pour My Space.

**Risque / conséquence :** les données de recherche répétées augmentent le poids transféré et peuvent ralentir le chargement, particulièrement sur mobile ou réseau lent.

**Solution concrète proposée :**
1. Générer un fichier dédié, par exemple `assets/data/search-index.fr.json` et son équivalent anglais.
2. Charger cet index uniquement lorsque l'utilisateur ouvre la recherche ou commence à saisir une requête.
3. Mettre en cache le fichier avec un nom versionné ou un mécanisme d'invalidation fiable.
4. Mesurer avant/après le poids HTML, le poids total transféré et le temps d'interaction sur une page représentative.
5. Si le volume continue à croître, envisager un index par langue ou par section, plutôt qu'un index global unique.

**Critère d'acceptation :** les pages qui n'utilisent pas la recherche ne téléchargent pas inutilement l'index complet ; les résultats de recherche restent corrects en FR et EN.

### 9. Construire une matrice de tests de bout en bout

**Constat observé :** les parcours du produit combinent navigation anonyme, compte facultatif, progression locale, synchronisation, contenus bilingues et activités interactives. Ils méritent une validation transversale systématique.

**Solution concrète proposée :** créer une checklist automatisable couvrant au minimum :

| Domaine | Scénarios à tester |
|---|---|
| Visiteur | Accéder à une leçon, la terminer, revenir à la page et retrouver l'état local |
| Compte | Créer une session, ouvrir le Magic Link, se déconnecter, se reconnecter |
| Liens | Lien expiré, déjà utilisé, ouvert dans un autre navigateur |
| Synchronisation | Première connexion, progression existante, second appareil, données divergentes |
| Stockage | Mode privé, stockage local indisponible, données effacées, mode hors ligne |
| Accessibilité | Navigation clavier, focus visible, libellés des contrôles, messages d'erreur |
| Responsive | Téléphone, tablette et ordinateur |
| Langues | Parcours équivalents en français et en anglais |
| Audio | Synthèse vocale disponible, indisponible, interruption et relance |

**Critère d'acceptation :** chaque scénario a un résultat attendu, un statut et une preuve de test ; les parcours critiques sont exécutés automatiquement à chaque changement pertinent.

### 10. Mettre en place une revue éditoriale systématique des 155 leçons publiées

**Constat observé :** le volume de contenu publié est déjà substantiel. Les échantillons de leçons permettent d'examiner la structure, mais ne suffisent pas à certifier l'ensemble du corpus.

**Solution concrète proposée :**
1. Créer une grille de contrôle commune FR/EN : objectif d'apprentissage, progression, exactitude grammaticale, naturel des exemples, cohérence des consignes, qualité des exercices et feedback.
2. Ajouter une vérification de niveau : vocabulaire, longueur, complexité syntaxique et prérequis cohérents avec le niveau CECRL annoncé.
3. Vérifier que chaque exercice possède une réponse attendue et un feedback utile, y compris pour les réponses incorrectes.
4. Contrôler les équivalences pédagogiques entre les versions françaises et anglaises sans imposer une traduction mot à mot.
5. Prioriser une revue par niveau et par type de leçon ; enregistrer les anomalies avec identifiant stable de leçon, gravité, proposition de correction et statut.
6. Automatiser les contrôles mécaniques : liens cassés, champs obligatoires manquants, identifiants dupliqués, réponses absentes et incohérences de métadonnées.

**Critère d'acceptation :** chaque leçon publiée dispose d'un statut éditorial connu et les défauts bloquants sont corrigés avant d'être présentés comme contenu final.

### 11. Vérifier les liens, médias et états d'interface dans les deux langues

**Constat observé :** le site est généré en français et en anglais à partir de ressources nombreuses. Une vérification transversale évitera les liens incomplets ou les divergences entre éditions.

**Solution concrète proposée :**
1. Ajouter un contrôle automatique des liens internes et des ancres dans les pages générées.
2. Vérifier les ressources médias référencées et signaler les fichiers absents.
3. Comparer les menus, pages de compte, libellés d'état et messages d'erreur FR/EN.
4. Vérifier les pages 404, les redirections et le retour vers la bonne langue.
5. Produire un rapport de build qui liste les liens cassés et les références manquantes.

**Critère d'acceptation :** le contrôle s'exécute localement et dans la CI sans publier de contenu ; toute nouvelle régression est visible dans le résultat du build.

---

## Ordre de mise en œuvre recommandé

| Ordre | Lot | Livrable vérifiable |
|---|---|---|
| 1 | Authentification et sécurité Supabase | Décision PKCE documentée, tests de parcours, matrice RLS et tests inter-comptes |
| 2 | Transparence du contenu | Statuts publiés/pilotes/à venir cohérents sur Home, Speak et Studios |
| 3 | Sauvegarde et confidentialité | Inventaire des données, règles de synchronisation/fusion et procédure de suppression |
| 4 | Qualité de l'expérience | États audio explicites, matrice E2E, contrôle clavier et responsive |
| 5 | Performance | Index de recherche chargé à la demande et mesures avant/après |
| 6 | Qualité éditoriale | Grille et suivi de revue des 155 leçons, puis contrôles automatisés FR/EN |

## Points forts à préserver

- La distinction entre **English Foundations & Mastery** et **Speak English in Real Life** donne une structure pédagogique compréhensible.
- Les six Studios peuvent apporter une dimension transversale utile, à condition que leur statut de disponibilité soit explicite.
- Le compte facultatif évite d'imposer une inscription avant l'apprentissage.
- La distinction entre progression locale et progression synchronisée est une bonne décision de transparence à conserver et à approfondir.
- Les identifiants stables des thèmes Speak facilitent la continuité de progression.
- Le ton visuel calme et l'absence de gamification envahissante contribuent à l'identité du produit.

## Limites de cette revue

- Le site publié n'a pas pu être inspecté ici dans un navigateur complet ; l'analyse s'appuie sur le code, les pages générées et les documents présents dans le dépôt.
- La configuration réelle de Supabase (politiques RLS, privilèges, journaux et paramètres d'authentification) n'a pas été auditée.
- Les tailles HTML mentionnées sont des mesures d'échantillons de fichiers générés, pas des mesures de performance réseau en conditions réelles.
- Les constats éditoriaux ne constituent pas une validation ligne par ligne des 155 leçons.
- Les recommandations sont des propositions à discuter : elles ne doivent pas être interprétées comme des changements déjà réalisés ni comme des blocages automatiques à la fusion.

## Références techniques

- [Supabase — PKCE flow](https://supabase.com/docs/guides/auth/sessions/pkce-flow)
- [Supabase — Advanced guide](https://supabase.com/docs/guides/auth/server-side/advanced-guide)
- Dépôt : `docs/assets/js/account.js`, `tools/extra.js`, `tools/speaking.py`, `tools/studios.py`, pages générées FR/EN et documentation pédagogique/architecture.

---

**Intention de cette PR :** conserver cette revue comme document de travail versionné dans le dépôt du produit, afin que Claude puisse répondre point par point, retenir les propositions utiles, proposer des alternatives ou signaler les éléments déjà traités. Cette PR n'implémente pas les changements du produit et ne demande pas de fusion automatique.
