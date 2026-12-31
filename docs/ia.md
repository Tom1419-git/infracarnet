# Brancher votre IA

**[Read this in English](ai.en.md)** · [Retour au README](../README.md)

## Claude Code

Le résumé se charge tout seul au début de chaque session grâce à un hook.

1. Copiez [`integrations/claude-code/settings.json`](../integrations/claude-code/settings.json) dans `.claude/settings.json` du dossier où vous travaillez, ou dans `~/.claude/settings.json` pour tous vos dossiers. Si ce fichier existe déjà, ajoutez-y seulement les parties `hooks` et `permissions`.
2. Copiez [`integrations/claude-code/CLAUDE.md`](../integrations/claude-code/CLAUDE.md) dans le même dossier de travail, sous le nom `CLAUDE.md`, et adaptez-le.
3. Ouvrez une nouvelle session et demandez : « Que sais-tu de mon infra ? »

Essayé dans une vraie session Claude Code, avec un carnet inventé : dès le démarrage, sans lancer de commande, l'IA a cité les machines, les services, les arrêts volontaires, les tâches ouvertes et le dernier travail, en disant que cela venait du hook. La version de Claude Code n'a pas été relevée. Si l'IA ne sait rien à l'étape 3, vérifiez d'abord qu'aucun réglage imposé (`allowManagedHooksOnly`, sur une machine gérée par une organisation) ne bloque les hooks ; sinon, ouvrez un ticket sur GitHub.

Claude Code ne transmet que les 10 000 premiers caractères d'un hook. Au-delà de 9 500, le résumé se raccourcit tout seul et le dit : d'abord sans les descriptions des machines, puis sans le détail des tâches, puis avec des listes écourtées.

Les permissions de l'exemple laissent l'IA lire le carnet et ajouter des notes sans demander. Elles n'autorisent pas d'avance la modification d'une fiche ou d'une tâche : c'est alors votre mode de permission et vos autres réglages qui décident si votre accord est demandé. Certains modes ne le demandent pas.

Avec Docker, remplacez la commande du hook par celle-ci, avec le bon chemin (dans Claude Code, cette variante n'a pas encore été essayée) :

```
docker compose -f /chemin/vers/infracarnet/compose.yaml exec -T infracarnet infracarnet contexte
```

Les permissions de l'exemple et les commandes de `CLAUDE.md` commencent par `infracarnet` : avec Docker, adaptez-les de la même façon.

## Les autres IA, par MCP

Infracarnet est aussi un serveur MCP, le protocole que comprennent beaucoup d'assistants. La plupart acceptent cette forme :

```json
{
  "mcpServers": {
    "infracarnet": { "command": "infracarnet", "args": ["mcp"] }
  }
}
```

Avec Claude Code, depuis le dossier où vous travaillez : `claude mcp add infracarnet -- infracarnet mcp`, puis `claude mcp list` pour vérifier la connexion.

Pour une IA qui doit lire sans rien écrire : `"args": ["mcp", "--lecture-seule"]`.

Avec Docker : `"command": "docker"` et `"args": ["compose", "-f", "/chemin/vers/infracarnet/compose.yaml", "exec", "-T", "infracarnet", "infracarnet", "mcp"]`.

Les descriptions données à l'IA sont dans la langue du carnet. Les noms des outils ne changent pas, pour que vos permissions restent valables.

Si le carnet est sur une autre machine : `"command": "ssh"` et `"args": ["ma-machine", "infracarnet", "mcp"]`. En cas de `command not found`, donnez le chemin complet de `infracarnet` sur cette machine.

## Une IA sans intégration

Page web, **Vue de l'IA**, **Copier**, et collez le texte dans la discussion.

## Les lectures autorisées

Vérifier l'état d'un service ne devrait pas demander un accès complet. Vous écrivez une liste de lectures, l'IA choisit dedans. Sans ce fichier, il n'y en a aucune.

Copiez [`lectures.example.json`](../lectures.example.json) dans `~/.infracarnet/lectures.json` et gardez seulement ce qui vous sert :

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
- Avec Docker, les lectures tournent dans le conteneur et ne voient pas votre machine. Pour cette fonction, préférez l'installation dans le terminal.
