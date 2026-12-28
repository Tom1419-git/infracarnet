# Data, settings, backup

**[Lire en français](donnees.md)** · [Back to the README](../README.en.md)

## Your data

| File | Content |
|---|---|
| `regles.md` | your rules, given to the AI first |
| `fiches/<id>.md` | a machine, a service or a topic |
| `journal/<id>.md` | one note per piece of work |
| `taches.json` | the tasks |
| `config.json` | the title and your first name |
| `lectures.json` | the allowed reads |

The default rules in `regles.md` are in French: rewrite them in your own language and words.

The folder is `~/.infracarnet`, or the one in the `INFRACARNET_DIR` variable. Everything can also be edited by hand. If `git` is installed, every change made by Infracarnet is kept in a local history: `git -C ~/.infracarnet log`.

## Back up and restore

**Back up.** In the terminal: copy the `~/.infracarnet` folder. With Docker:

```sh
docker compose exec -T infracarnet tar cz -C /donnees . > carnet.tgz
```

**Restore with Docker**, into a new, empty install:

```sh
docker compose exec -T infracarnet tar xz -C /donnees < carnet.tgz
```

## Update, go back

**Update.** `git pull`, then with Docker `docker compose up -d --build`. Your data is not in the code folder.

Going back keeps your data: it is not in the code folder.

```sh
git checkout ORIG_HEAD                 # the version before the last git pull
docker compose up -d --build           # with Docker only
```

To return to the latest version later: `git checkout main`, then `git pull`.

## Settings

With Docker, they live in `.env`. In the terminal, they are environment variables with the same name.

| Setting | Effect |
|---|---|
| `INFRACARNET_TITRE`, `INFRACARNET_NOM` | name of your homelab and your first name, at first start only; later in `config.json` |
| `INFRACARNET_EXEMPLE=oui` | fills a new notebook with an invented homelab |
| `INFRACARNET_MOT_DE_PASSE` | sets the page password; empty, you choose it in the page |
| `INFRACARNET_PORT` | port of the page, `8765` by default |
| `INFRACARNET_ECOUTE` | `127.0.0.1` by default; `0.0.0.0` for the whole network, read [Security](../README.en.md#security) first |
| `INFRACARNET_HTTPS=oui` | set it when a proxy serves the page over HTTPS |

`INFRACARNET_ECOUTE` and `INFRACARNET_EXEMPLE` only apply to Docker. In the terminal: `infracarnet web --adresse` and `infracarnet init --exemple`.

## Icons

A sheet picks its icon with the `icone:` line of its header: `serveur` (server), `stockage` (storage), `reseau` (network), `service`, `photo`, `livre` (book), `musique`, `maison` (home), `bouclier` (shield), `ecran` (screen), `fiole` (lab), `nuage` (cloud), `globe` or `coffre` (safe).

## Uninstall

In the terminal: delete `~/.local/bin/infracarnet` and the cloned folder, then `~/.infracarnet` if you no longer want your data. With Docker: `docker compose down`. Careful, `docker compose down -v` also deletes your data.
