# AGENTS.md — pynab

Instructions pour les agents de code (Claude Code, Codex, Cursor…) travaillant sur ce dépôt.

## Le projet

Pynab fait revivre les lapins **Nabaztag** (v1) et **Nabaztag:Tag** (v2) sur un Raspberry Pi Zero (W / 2 W) équipé d'une carte TagTagTag. Python 3.7 et 3.9 (Debian Buster / Bullseye, Raspberry Pi OS ou DietPi), Django 3.2, PostgreSQL, asyncio. Le code est en anglais ; la documentation utilisateur (README, PROTOCOL) est en français.

## Architecture

- **`nabd/`** : démon central. Pilote le matériel (oreilles, LEDs, son, bouton, RFID/NFC, micro + ASR Kaldi, NLU Snips) et expose un serveur TCP JSON-lignes sur `127.0.0.1:10543`. Le protocole est décrit dans `PROTOCOL.md` : toute modification de paquet doit y être reportée.
- Chaque module matériel a une interface abstraite et des implémentations `*_dev.py` / `*_hw.py` (réel) et `*_virtual.py` (sans matériel, utilisé en tests et sous Docker).
- **`nabcommon/`** : code partagé. `nabservice.py` définit les classes de base des services (`NabService`, `NabRecurrentService`, `NabRandomService`, `NabInfoService`, `NabInfoCachedService`) ; `typing.py` les types des paquets.
- **Services `nab*d/`** (`nabclockd`, `nabweatherd`, `nabairqualityd`, `nabmastodond`, `nabsurprised`, `nab8balld`, `nabtaichid`, `nabbookd`, `nabiftttd`, `nabradio`, `nabwebhook`) : chacun est **à la fois** un démon systemd client de nabd et une app Django (modèle de configuration + page de réglages).
- **`nabweb/`** : interface web Django (gunicorn derrière nginx), `settings.py`, `urls.py`, locales communes.
- **`nabboot/`**, `asr/` (modèles Kaldi), `Docker/` (environnement de dev sur PC), `install.sh` / `upgrade.sh` (installation sur le Pi, services systemd, nginx, migrations, NLU, locales).

### Anatomie d'un service `nabXd/`

```
nabXd/
  __init__.py          # NABAZTAG_SERVICE_PRIORITY, NABAZTAG_RFID_APPLICATION_ID/NAME
  apps.py, models.py   # app Django ; config = singleton (nabcommon/singleton_model.py)
  nabXd.py             # classe du démon (hérite d'une classe de nabcommon/nabservice.py)
  nabXd.service        # unité systemd
  nabXd.conf -> ../nabd/nabd.conf
  views.py, urls.py, templates/nabXd/settings.html
  migrations/, locale/, nlu/intent_{en,fr}.yaml, sounds/, choreographies/
  tests/
```

Un nouveau service doit aussi être ajouté à `INSTALLED_APPS` dans `nabweb/settings.py`. Un service tiers peut aussi exister hors dépôt en parlant simplement le protocole nabd.

## Commandes

Sur le lapin (dans `/opt/pynab` ou `~/pynab`) :

```sh
sudo ./venv/bin/python manage.py stop_all     # arrêter nabd et les services avant les tests
sudo ./venv/bin/pytest                          # tests (root requis pour les tests matériels)
sudo ./venv/bin/python manage.py start_all
./venv/bin/pre-commit                           # isort + black + flake8
bash upgrade.sh                                 # après changement de dépendances, migrations, locales, pilotes
```

Sur PC : `cd Docker && docker-compose up --build -d` (nabd en mode virtuel, web sur http://localhost:8000).

CI (`.github/workflows/`) : `tests.yml` (pytest + coverage + `mypy nab*`, Python 3.7 et 3.9, PostgreSQL), `python-lint.yml`, `arm-runner.yml` (tests et images en chroot ARM), `test-upgrade.yml`.

Les tests ont besoin de PostgreSQL (utilisateur `pynab` avec `CREATEDB`, variables `PGHOST`/`PGPORT`/`PGPASSWORD`) et, pour l'ASR/NLU, des modèles Kaldi et Snips installés (voir `tests.yml`).

## Conventions

- `CODING_STANDARDS.md` : règles de code tirées de l'historique du projet. À lire avant d'écrire ou de relire du code ; à mettre à jour quand un changement crée ou retire une règle.
- `REVIEW.md` : politique de revue (périmètre, gravité, preuves attendues). À lire avant de relire une PR ; à mettre à jour quand la pratique de revue change.
- Style : black, **79 colonnes**, isort profil black, flake8 (`E203`, `E501` ignorés). Lancer `pre-commit` avant de committer.
- Typage : `mypy nab*` doit passer (plugin django-stubs).
- Dépendances : versions figées dans `requirements.txt`, contraintes par les roues ARM précompilées (Kaldi, Snips). Ne pas monter une version sans vérifier la compatibilité Python 3.7 / armv6l.
- Modèles Django : toute modification de `models.py` s'accompagne d'une migration (`manage.py makemigrations`).
- i18n : les chaînes passent par `gettext` ; mettre à jour les `.po` des locales concernées (`manage.py makemessages`), `manage.py check_i18n_rsrc` signale les ressources manquantes par langue (sons). Les `.mo` ne sont pas versionnés.
- NLU : les intentions vocales sont dans `*/nlu/intent_{en,fr}.yaml` ; les fichiers générés `nabd/nlu/` (datasets, moteurs entraînés) ne doivent pas être commités.
- Commits : message court en anglais, préfixé par le module (`nabweatherd: …`, `setup: …`, `feat: …`).

## Secrets et fichiers sensibles

- Ne jamais commiter `.env`, `local_settings.py`, clés, certificats, dumps de base, ni les jetons des utilisateurs (Mastodon, IFTTT, etc.), qui vivent en base PostgreSQL et jamais dans le code.
- `SECRET_KEY` Django : lue depuis `DJANGO_SECRET_KEY`, sinon depuis `nabweb/secret_key`, généré au premier lancement et ignoré par git. L'ancienne clé en dur reste publique dans l'historique : ne pas la réutiliser.
- Jeton AQICN (qualité de l'air) : propre à chaque utilisateur, saisi dans la page de réglages et stocké en base (`nabairqualityd.Config.aqicn_token`). Les tests qui appellent la vraie API lisent `AQICN_TOKEN` et sont sautés sans lui. L'ancien jeton partagé reste public dans l'historique.
- Ne jamais écrire de secret en dur : le lire depuis l'environnement (comme `PG*` dans `settings.py`) ou depuis la configuration en base.
- Les mots de passe `postgres`/`pynab` de `tests.yml` et `Docker/docker-compose.yml` sont des valeurs de test locales, pas des secrets.

## Base de connaissances (Compound Engineering)

- `docs/solutions/` : solutions documentées de problèmes passés (bugs, bonnes pratiques, pièges d'environnement), rangées par catégorie avec frontmatter YAML (`module`, `tags`, `problem_type`). Utile avant d'implémenter ou de déboguer dans une zone déjà documentée.
- `docs/plans/`, `docs/brainstorms/` : plans et documents d'exigences.
- `.compound-engineering/config.yaml` : réglages partagés (tous commentés par défaut).

## Consignes de travail

- After a solved, verified problem, offer once to invoke the `ce-compound` skill at the completion checkpoint when the work corrected a wrong belief about how something behaves: an approach that failed, a review finding that exposed a real defect, or an assumption, document, or first diagnosis that turned out wrong. A naming, style, or preference change does not count. Work that went as first planned does not need the offer. Do not judge whether the lesson deserves a document: `ce-compound` decides whether it qualifies and what holds it (a test, a lint rule, a coding standard, or a learning), and writes nothing when nothing qualifies. Offer at the checkpoint so what it writes can ship in the PR that produced it, and only where the repository treats captured learnings as tracked, committed knowledge.
- Write every report, summary, or handoff to the user through the `ce-noslop` skill. This applies when you are the top-level agent writing to the user, not when you are a subagent reporting to its caller. Do not apply it to code, config, verbatim quotes, or text the user asked to post as written.
