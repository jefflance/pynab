# REVIEW.md — pynab

@CODING_STANDARDS.md

Ce fichier décrit comment se passe la revue de code dans ce dépôt ; les règles que le code doit suivre sont dans `CODING_STANDARDS.md`.

## Périmètre

- Signaler tout changement sans rapport avec l'objet de la PR. Une PR traite un sujet ; un correctif annexe va dans une autre PR, ou au minimum dans un commit séparé et mentionné dans la description. *(#328, #340, #335, #439)*

## Gravité

- **Bloquant :** un workflow de CI cassé (il gêne toutes les autres PR) et une régression des tests existants. *(#244, d869ca7)*

## Preuves attendues

- La description dit si la PR exige une mise à jour complète (`install.sh --upgrade` ou `upgrade.sh` : dépendances, migrations, traductions, pilotes, fichiers de service) ou si un redémarrage des services suffit, pour que les testeurs l'appliquent. *(#266, #263)*
- La description dit sur quel matériel et quel système la PR a été testée (Pi Zero / Zero 2, Raspberry Pi OS / DietPi, carte 2018 / 2019 / NFC 2022). *(#283, #305)*
