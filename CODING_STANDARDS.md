# Coding standards — pynab

Règles que le code de ce dépôt suit. Chacune vient d'un défaut réellement corrigé (PR, commit de correctif) et n'est couverte par aucun outil (black, isort, flake8, mypy, CodeQL). Le style et le typage relèvent de ces outils, pas de ce fichier.

## Matériel et nabd

- **Le matériel peut manquer.** Lecteur RFID/NFC, carte son, carte TagTagTag ou micro peuvent être absents ou non détectés (carte Maker Faire 2018, bus I2C défaillant, pilote non chargé). Le code qui utilise un module matériel traite le cas où il est absent au lieu de supposer sa présence. *(730da9c, #375, #417)*
- **Les implémentations virtuelles suivent l'interface réelle.** Une classe `*_virtual.py` garde les mêmes méthodes et la même nature synchrone ou `async` que l'interface abstraite et que l'implémentation matérielle ; sinon Docker et les tests divergent du lapin. *(#229)*
- **Le protocole est documenté avec le code.** Tout ajout ou changement de paquet, de champ ou de comportement côté nabd met à jour `PROTOCOL.md` dans le même changement. *(1e1f1f8, #157, #396)*
- **Les valeurs publiées restent stables.** Ne pas renuméroter les constantes d'enum, ni changer un identifiant déjà écrit sur des tags, en base ou échangé avec d'autres processus ; ajouter de nouvelles valeurs à la suite. *(#417)*

## Services et modèles Django

- **Configuration structurée en `JSONField`.** Une donnée structurée de configuration se stocke dans un `JSONField` avec une fonction comme valeur par défaut, pas comme chaîne JSON dans un `TextField`, et chaque changement de modèle arrive avec sa migration. *(4419aed / #355)*
- **Fichier `.conf` partagé.** Le `nabXd.conf` d'un service est un lien symbolique vers `../nabd/nabd.conf`, pas une copie. *(7c544db)*

## i18n

- **Les `.po` suivent les textes.** Ajouter ou modifier une chaîne traduisible (gabarit ou code) met à jour les fichiers `.po` des locales dans le même changement. Ne pas réécrire au passage des traductions existantes sans rapport avec le changement. *(d526770 / #358, #187, #263)*

## Tests

- **Tests indépendants de la machine et de l'état.** Un test ne dépend ni de l'environnement de la machine (nom d'interface réseau, matériel présent, heure courante) ni des valeurs par défaut de la configuration : il fixe chaque champ de configuration dont il dépend et rend le hasard reproductible (`random.seed` ou mock). *(d869ca7, e8e1c3b, 8dfaa58, #204)*
- **Un correctif apporte son test.** Une correction de bug s'accompagne d'un test qui l'aurait détecté, quand c'est faisable ; sinon la PR explique pourquoi. *(#402, #204, #125)*

## Hygiène du code

- **Pas de code commenté** laissé dans le dépôt. *(#204)*
- **Pas d'exception avalée en silence.** Un `except` qui ne fait rien porte un commentaire qui explique pourquoi. *(#444)*
- **La construction la plus simple de la bibliothèque standard.** Préférer un test d'appartenance à une regex quand il suffit, et une fonction Python (`platform`, `os`…) à l'appel d'une commande système. *(#319, #257)*
- **`random` hors sécurité est annoté.** Un usage de `random` sans enjeu de sécurité (animations, fréquences, choix de ressources) porte `# nosec B311`. *(#381)*
- **Le niveau de log reflète la gravité.** Une panne ou un matériel inutilisable se journalise en `ERROR`, le détail de fonctionnement en `DEBUG`. *(#341, #266)*

## Scripts d'installation et CI

- **Toutes les plateformes, et la mise à jour.** Un changement dans `install.sh`, `upgrade.sh` ou `setup` fonctionne sur toutes les cibles prises en charge (Raspberry Pi OS / Raspbian et DietPi, 32 et 64 bits, Pi Zero et Zero 2) et sur le chemin de mise à jour d'une installation existante, pas seulement sur une installation neuve. *(#362, 3f38446, 6a847d6, #374)*
- **Workflows utilisables dans un fork.** Un workflow GitHub ne code pas en dur `nabaztag2018/pynab` ; il utilise `${{ github.repository }}` ou la valeur par défaut. *(#236)*
- **Outils tiers épinglés.** Un outil ou une action tierce est référencé par une version ou un commit précis, jamais par une branche comme `master`. *(#271)*

## Maintenir ce fichier

Une règle n'entre ici que si le défaut qu'elle décrit est apparu dans une remarque de revue corrigée par l'auteur, un commit de correctif, un nettoyage qui l'a retiré de tout le code, ou une fiche de `docs/solutions/`, et qu'aucun outil ne le détecte. Énoncer la règle comme une condition en quelques phrases, sans nombres ni symboles volatils, et la ranger dans sa section. Retirer une règle quand un outil la vérifie désormais ou quand le code qu'elle protégeait a disparu.
