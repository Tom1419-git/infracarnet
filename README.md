**[Read this in English](README.en.md)**

<img src="docs/logo.svg" alt="" width="96">

# Infracarnet

**Une mémoire d'infra pour les IA.** Vos machines, vos services, ce qui a été fait et ce qui reste à faire, dans de simples fichiers texte. Votre IA les lit au début de chaque session et y note son travail à la fin. Vous lisez la même chose dans une page web.

![La page des fiches, avec l'infra d'exemple](docs/apercu.png)

## Pourquoi

Une IA qui vous aide sur votre serveur repart de zéro à chaque session. Elle redemande tout, ou invente une adresse. Avec Infracarnet, elle commence en sachant :

- ce qui existe et à quoi ça sert (les **fiches**) ;
- ce qui a déjà été fait, et comment revenir en arrière (le **journal**) ;
- ce qui reste à faire, et pour qui (les **tâches**) ;
- vos **règles**, par exemple « ne redémarre jamais ça » ;
- ce qu'elle peut aller regarder elle-même, sans rien pouvoir modifier par ce chemin (les **lectures autorisées**).

Aucune base de données, aucun compte, aucun envoi vers Internet. Vos données restent dans un dossier que vous pouvez ouvrir avec un éditeur de texte.

## Installer

Deux façons. Choisissez **A** si vous utilisez une IA dans le terminal de cette machine (Claude Code, Codex...). Choisissez **B** si vous préférez tout faire tourner dans Docker.

### A. Sans Docker (Linux ou macOS)

Il faut `git` et Python 3.9 ou plus récent. Rien d'autre.

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
mkdir -p ~/.local/bin
ln -s "$PWD/bin/infracarnet" ~/.local/bin/infracarnet
infracarnet init --titre "Mon infra" --nom "Votre prénom"
```

Si la dernière ligne répond `command not found`, le dossier `~/.local/bin` n'est pas dans votre `PATH`. Ajoutez cette ligne à la fin de `~/.bashrc` ou `~/.zshrc`, puis ouvrez un nouveau terminal :

```sh
export PATH="$HOME/.local/bin:$PATH"
```

Ouvrez ensuite la page web :

```sh
infracarnet web
```

Un code à usage unique s'affiche dans le terminal. Ouvrez <http://localhost:8765>, recopiez ce code et choisissez votre mot de passe. `Ctrl+C` l'arrête ; la commande et les IA marchent même quand la page est fermée.

Mot de passe oublié, ou à changer : `infracarnet mot-de-passe`.

### B. Avec Docker

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
cp .env.example .env
docker compose up -d --build
docker compose logs
```

La dernière commande affiche un code à usage unique. Ouvrez <http://localhost:8765>, recopiez ce code et choisissez votre mot de passe. Pour fixer votre titre, votre prénom ou le mot de passe à l'avance, modifiez `.env` **avant** le premier démarrage.

Dans la suite, chaque commande `infracarnet ...` s'écrit alors, depuis ce dossier :

```sh
docker compose exec -T infracarnet infracarnet ...
```

### Découvrir avec un exemple

Une infra entièrement inventée, dans un dossier à part :

```sh
infracarnet --dossier ~/essai-carnet init --exemple
infracarnet --dossier ~/essai-carnet contexte
infracarnet --dossier ~/essai-carnet web --port 8766
```

Pour la supprimer, effacez `~/essai-carnet`.

## Premiers pas

Créez une fiche pour votre machine principale. Dans la page web : **Nouvelle fiche**. Ou dans le terminal :

```sh
infracarnet modele > fiche.md
```

Modifiez `fiche.md`, puis :

```sh
infracarnet ecrire-fiche mon-serveur --fichier fiche.md
echo "Installé et vérifié." | infracarnet note "Carnet installé" --fiches mon-serveur --auteur "Moi"
infracarnet tache "Essayer une restauration" --fiche mon-serveur
infracarnet chercher installé
infracarnet contexte
```

La dernière commande montre exactement ce que votre IA recevra. Vous pouvez aussi demander à votre IA de remplir les premières fiches : elle le fait bien si elle a accès à la machine.

Toutes les commandes : `infracarnet --help`.

## Brancher votre IA

### Claude Code

Le résumé se charge tout seul au début de chaque session grâce à un hook.

1. Copiez [`integrations/claude-code/settings.json`](integrations/claude-code/settings.json) dans `.claude/settings.json` du dossier où vous travaillez, ou dans `~/.claude/settings.json` pour tous vos dossiers. Si ce fichier existe déjà, ajoutez-y seulement les parties `hooks` et `permissions`.
2. Copiez [`integrations/claude-code/CLAUDE.md`](integrations/claude-code/CLAUDE.md) dans le même dossier de travail, sous le nom `CLAUDE.md`, et adaptez-le.
3. Ouvrez une nouvelle session et demandez : « Que sais-tu de mon infra ? »

Pas encore essayé : la commande du hook est testée et donne le bon texte, mais le hook n'a pas été essayé dans une vraie session Claude Code. Si l'IA ne sait rien à l'étape 3, ouvrez un ticket sur GitHub.

Les permissions de l'exemple laissent l'IA lire le carnet et ajouter des notes sans demander. Modifier une fiche ou une tâche demande toujours votre accord.

Avec Docker, remplacez la commande du hook par celle-ci, avec le bon chemin :

```
docker compose -f /chemin/vers/infracarnet/compose.yaml exec -T infracarnet infracarnet contexte
```

### Les autres IA, par MCP

Infracarnet est aussi un serveur MCP, le protocole que comprennent beaucoup d'assistants. La plupart acceptent cette forme :

```json
{
  "mcpServers": {
    "infracarnet": { "command": "infracarnet", "args": ["mcp"] }
  }
}
```

Pour une IA qui doit lire sans rien écrire : `"args": ["mcp", "--lecture-seule"]`.

Avec Docker : `"command": "docker"` et `"args": ["compose", "-f", "/chemin/vers/infracarnet/compose.yaml", "exec", "-T", "infracarnet", "infracarnet", "mcp"]`.

Si le carnet est sur une autre machine : `"command": "ssh"` et `"args": ["ma-machine", "infracarnet", "mcp"]`. En cas de `command not found`, donnez le chemin complet de `infracarnet` sur cette machine.

### Une IA sans intégration

Page web, **Vue de l'IA**, **Copier**, et collez le texte dans la discussion.

## Les lectures autorisées

Vérifier l'état d'un service ne devrait pas demander un accès complet. Vous écrivez une liste de lectures, l'IA choisit dedans. Sans ce fichier, il n'y en a aucune.

Copiez [`lectures.example.json`](lectures.example.json) dans `~/.infracarnet/lectures.json` et gardez seulement ce qui vous sert :

```json
{
  "logs": {
    "titre": "Dernières lignes d'un conteneur",
    "commande": ["docker", "logs", "--tail", "{lignes}", "{conteneur}"],
    "parametres": { "conteneur": "nom", "lignes": "nombre" }
  }
}
```

```sh
infracarnet voir                  # la liste
infracarnet voir logs caddy 50    # une lecture
```

- `"nom"` accepte lettres, chiffres, point, tiret, `_` et `@`. `"nombre"` va de 1 à 999. Une liste comme `["caddy", "docker"]` n'accepte que ces valeurs.
- La commande est lancée sans shell. Pour regarder une autre machine, utilisez `ssh`, comme dans l'exemple.
- **C'est vous qui garantissez que chaque commande ne fait que lire.** Infracarnet lance ce que vous avez écrit dans la liste.
- Cette liste ne retire rien à une IA qui a déjà un terminal. Elle lui donne un chemin sûr, que vous pouvez autoriser sans qu'elle demande à chaque fois. Limitez le reste avec les permissions de votre IA.
- Avec Docker, les lectures tournent dans le conteneur et ne voient pas votre machine. Pour cette fonction, préférez l'installation A.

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

**Sauvegarder.** Installation A : copiez le dossier `~/.infracarnet`. Avec Docker :

```sh
docker compose exec -T infracarnet tar cz -C /donnees . > carnet.tgz
```

**Restaurer avec Docker**, dans une installation neuve et vide :

```sh
docker compose exec -T infracarnet tar xz -C /donnees < carnet.tgz
```

**Mettre à jour.** `git pull`, puis avec Docker `docker compose up -d --build`. Vos données ne sont pas dans le dossier du code.

**Désinstaller.** Installation A : supprimez `~/.local/bin/infracarnet` et le dossier cloné, puis `~/.infracarnet` si vous ne voulez plus vos données. Avec Docker : `docker compose down`. Attention, `docker compose down -v` efface aussi vos données.

## Sécurité

- La page web demande un mot de passe et n'écoute que sur votre machine par défaut.
- **Ouvrir depuis un autre appareil.** Le plus sûr est un tunnel : `ssh -L 8765:localhost:8765 ma-machine`, ou un réseau privé comme WireGuard ou Tailscale. Sinon, mettez devant un proxy en HTTPS et réglez `INFRACARNET_HTTPS=oui`. Écouter sur `0.0.0.0` sans HTTPS fait circuler votre mot de passe en clair sur le réseau. N'exposez pas la page telle quelle sur Internet : ce carnet décrit toute votre infra.
- **Pas de secret dans le carnet.** Un filtre masque ce qui ressemble à un mot de passe, un jeton ou une clé dans ce qui passe par Infracarnet. C'est un filet, pas une garantie : il peut en laisser passer, et masquer parfois un texte innocent. Un secret écrit à la main dans un fichier du carnet est masqué à l'affichage, mais il reste dans le fichier et dans l'historique Git du carnet.
- **Le mot de passe de la page** n'est jamais écrit en clair par Infracarnet, ni dans ses journaux. Le code du premier démarrage ne sert plus à rien dès que le mot de passe est choisi.
- Ce que votre IA lit part chez son fournisseur, comme le reste de votre conversation. N'écrivez dans le carnet que ce que vous accepteriez de lui dire.
- Une note peut avoir été écrite par une IA qui s'est trompée. Demandez-lui de vérifier en direct, comme le font les règles par défaut.

## Limites connues

- Une seule personne, un seul mot de passe : pas de comptes multiples.
- Interface en français seulement.
- Pas de Windows en direct : utilisez Docker ou WSL.

## Développer

```sh
python3 -m unittest discover -s tests
```

Python standard, aucune dépendance. Les tests tournent aussi à chaque envoi sur GitHub, avec un démarrage Docker complet.

## Licence

[MIT](LICENSE) : utilisez, modifiez et partagez librement, en gardant la mention de licence.
