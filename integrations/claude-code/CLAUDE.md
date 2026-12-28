# Mon infra

## Mémoire de l'infra
- Le résumé (`infracarnet contexte`) est chargé au début de chaque session.
- Avant de toucher à un service, lire sa fiche : `infracarnet fiche <id>`.
- Chercher ce qui a déjà été fait : `infracarnet chercher <mots>`, puis `infracarnet lire <id>`.
- Regarder l'état réel sans rien modifier : `infracarnet voir` donne la liste des lectures possibles.
- À la fin du travail, écrire ce qui a été fait et vérifié dans un fichier, puis :
  `infracarnet note "Titre court" --fiches id1,id2 --auteur "Claude Code" --retour "comment revenir en arrière" --fichier note.md`
- Ce qui reste à faire : `infracarnet tache "titre" --qui ia` (ou `--qui moi`), puis `infracarnet etat <no> fait`.
- Un fait durable a changé (adresse, port, emplacement) : corriger la fiche avec `infracarnet ecrire-fiche <id> --fichier fiche.md`. Le texte donné remplace toute la fiche.

## Règles
- Le carnet peut être en retard : vérifier une adresse, un port ou un domaine en direct avant de l'affirmer.
- Dire clairement ce qui a été vérifié et ce qui ne l'a pas été.
- Demander avant de supprimer, de redémarrer une machine ou de couper un service.
- Aucun mot de passe, jeton ou clé dans une fiche, une note ou une tâche.
