# Données, réglages, sauvegarde

**[Read this in English](data.en.md)** · [Retour au README](../README.md)

## Vos données

| Fichier | Contenu |
|---|---|
| `regles.md` | vos règles, données à l'IA en premier |
| `fiches/<id>.md` | une machine, un service ou un sujet |
| `journal/<id>.md` | une note par travail fait |
| `taches.json` | les tâches |
| `config.json` | le titre et votre prénom |
| `lectures.json` | les lectures autorisées |

Le dossier est `~/.infracarnet`, ou celui de la variable `INFRACARNET_DIR`. Tout se modifie aussi à la main. Si `git` est installé, chaque changement fait par Infracarnet est gardé dans un historique local : `git -C ~/.infracarnet log`.

## Sauvegarder et restaurer

**Sauvegarder.** Dans le terminal : copiez le dossier `~/.infracarnet`. Avec Docker :

```sh
docker compose exec -T infracarnet tar cz -C /donnees . > carnet.tgz
```

**Restaurer avec Docker**, dans une installation neuve et vide :

```sh
docker compose exec -T infracarnet tar xz -C /donnees < carnet.tgz
```

## Mettre à jour, revenir en arrière

**Mettre à jour.** `git pull`, puis avec Docker `docker compose up -d --build`. Vos données ne sont pas dans le dossier du code.

Le retour arrière garde vos données : elles ne sont pas dans le dossier du code.

```sh
git checkout ORIG_HEAD                 # la version d'avant le dernier git pull
docker compose up -d --build           # avec Docker seulement
```

Pour revenir ensuite à la dernière version : `git checkout main`, puis `git pull`.

## Réglages

Avec Docker, ils sont dans `.env`. Dans le terminal, ce sont des variables d'environnement du même nom.

| Réglage | Effet |
|---|---|
| `INFRACARNET_TITRE`, `INFRACARNET_NOM` | nom de votre infra et votre prénom, au premier démarrage seulement ; ensuite dans `config.json` |
| `INFRACARNET_EXEMPLE=oui` | remplit un carnet neuf avec une infra inventée |
| `INFRACARNET_MOT_DE_PASSE` | fixe le mot de passe de la page ; vide, vous le choisissez dans la page |
| `INFRACARNET_PORT` | port de la page, `8765` par défaut |
| `INFRACARNET_ECOUTE` | `127.0.0.1` par défaut ; `0.0.0.0` pour tout le réseau, à lire avant : [Sécurité](../README.md#sécurité) |
| `INFRACARNET_HTTPS=oui` | à mettre si un proxy sert la page en HTTPS |

`INFRACARNET_ECOUTE` et `INFRACARNET_EXEMPLE` ne servent qu'avec Docker. Dans le terminal : `infracarnet web --adresse` et `infracarnet init --exemple`.

## Icônes

Une fiche choisit son icône avec la ligne `icone:` de son en-tête : `serveur`, `stockage`, `reseau`, `service`, `photo`, `livre`, `musique`, `maison`, `bouclier`, `ecran`, `fiole`, `nuage`, `globe` ou `coffre`.

## Désinstaller

Dans le terminal : supprimez `~/.local/bin/infracarnet` et le dossier cloné, puis `~/.infracarnet` si vous ne voulez plus vos données. Avec Docker : `docker compose down`. Attention, `docker compose down -v` efface aussi vos données.
