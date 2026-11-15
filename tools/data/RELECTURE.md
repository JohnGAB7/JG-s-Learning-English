# Relecture des leçons complètes (JG's Learning English)

Cette PR sert uniquement à **relire** les leçons. Elle ne sera pas fusionnée : les leçons sont déjà en ligne sur le site.

## Où sont les leçons
- Version française (explications en français) : `tools/data/fr/lessons/<niveau>-<NNN>.json`
- Version anglaise (tout en anglais) : `tools/data/en/lessons/<niveau>-<NNN>.json`
- Exemple : `tools/data/fr/lessons/a1-001.json` ↔ page https://johngab7.github.io/JG-s-Learning-English/docs/lessons/a1-001/
- Le format attendu est décrit dans `tools/data/LESSON_SPEC.md`. Les sources citées sont dans `tools/data/references.json`.

## Leçons à relire (complètes, FR + EN)
A1 1-40 · A2 41-71 et 75-85 · B1 91-121 et 131-134 · B2 151-170 · C1 221-238.

## Ce qu'il faut vérifier
1. **Exactitude** : règles, exemples, prononciation (API), corrigés des exercices.
2. **Naturel** de l'anglais (anglais britannique par défaut, différences américaines signalées).
3. **Niveau** : pas de structure trop avancée sans explication.
4. **Français** correct et clair dans les fichiers `fr/`.
5. **Cohérence FR / EN** : mêmes mots, même nombre d'exercices et d'items.

## Comment commenter
- Mettre un commentaire **sur la ligne concernée** dans l'onglet « Files changed », avec : le problème, la correction proposée et, si possible, une source.
- Un commentaire par problème. Pour une remarque générale sur une leçon, commenter la ligne `"titre"` du fichier.
- Les corrections fondées sont intégrées par Claude ; en cas de désaccord, JG tranche.
