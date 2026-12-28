**[Lire en français](README.md)**

<img src="docs/logo.svg" alt="" width="96">

# Infracarnet

**An infrastructure memory for AI assistants.** Your machines, your services, what was done and what is left to do, in plain text files. Your AI reads them at the start of every session and writes down its work at the end. You read the same thing in a web page.

The web page, the commands and the messages are in French. This page translates every command you need. ("Carnet" means notebook.)

![The list of sheets, with the example infrastructure](docs/apercu.png)

## Why

An AI that helps you with your server starts from scratch every session. It asks everything again, or makes up an address. With Infracarnet, it starts out knowing:

- what exists and what it is for (the **sheets**, `fiches`);
- what was already done, and how to undo it (the **journal**);
- what is left to do, and for whom (the **tasks**, `tâches`);
- your **rules** (`règles`), for example "never restart this";
- what it may go and look at by itself, without being able to change anything that way (the **allowed reads**, `lectures`).

No database, no account, nothing sent to the Internet. Your data stays in a folder you can open with a text editor.

## Install

There are two ways. Pick **A** if you use an AI in this machine's terminal (Claude Code, Codex...). Pick **B** if you would rather run everything in Docker.

### A. Without Docker (Linux or macOS)

You need `git` and Python 3.9 or newer. Nothing else.

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
mkdir -p ~/.local/bin
ln -s "$PWD/bin/infracarnet" ~/.local/bin/infracarnet
infracarnet init --titre "My infra" --nom "Your first name"
```

If the last line answers `command not found`, the folder `~/.local/bin` is not in your `PATH`. Add this line at the end of `~/.bashrc` or `~/.zshrc`, then open a new terminal:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

Then open the web page:

```sh
infracarnet web
```

A one-time code ("code à usage unique") is shown in the terminal. Open <http://localhost:8765>, copy this code and choose your password ("mot de passe"). `Ctrl+C` stops it; the command and the AIs keep working when the page is closed.

Password forgotten, or to change: `infracarnet mot-de-passe`.

### B. With Docker

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
cp .env.example .env
docker compose up -d --build
docker compose logs
```

The last command shows a one-time code. Open <http://localhost:8765>, copy this code and choose your password. To set in advance your title (`INFRACARNET_TITRE`), your first name (`INFRACARNET_NOM`) or your password (`INFRACARNET_MOT_DE_PASSE`), edit `.env` **before** the first start.

From here on, write every `infracarnet ...` command like this, from this folder:

```sh
docker compose exec -T infracarnet infracarnet ...
```

### Try it with an example

A completely made-up infrastructure, in a separate folder:

```sh
infracarnet --dossier ~/essai-carnet init --exemple
infracarnet --dossier ~/essai-carnet contexte
infracarnet --dossier ~/essai-carnet web --port 8766
```

To remove it, delete `~/essai-carnet`.

## First steps

Create a sheet for your main machine. In the web page: **Nouvelle fiche** (new sheet). Or in the terminal:

```sh
infracarnet modele > fiche.md
```

Edit `fiche.md`, then:

```sh
infracarnet ecrire-fiche my-server --fichier fiche.md
echo "Installed and checked." | infracarnet note "Infracarnet installed" --fiches my-server --auteur "Me"
infracarnet tache "Try a restore" --fiche my-server
infracarnet chercher installed
infracarnet contexte
```

The last command shows exactly what your AI will receive. You can also ask your AI to fill in the first sheets: it does this well if it has access to the machine.

### Commands

| Command | What it does |
|---|---|
| `contexte` | the summary given to the AI |
| `fiches`, `fiche <id>` | list the sheets, show one sheet |
| `modele` | print a blank sheet to copy |
| `ecrire-fiche <id> --fichier f.md` | create or replace a sheet |
| `chercher <words>` | search the sheets and the journal |
| `lire <id>` | show a full journal note |
| `note "title" --fiches a,b --auteur "..." --retour "..." --fichier f.md` | add a note (`--retour`: how to undo it) |
| `taches`, `tache "title" --qui moi` | list tasks, add a task for you (`moi`) or for an AI (`ia`) |
| `etat <number> <state>` | change a task: `afaire` (to do), `encours` (in progress), `attente` (waiting for you), `fait` (done) |
| `voir` | list or run the allowed reads |
| `web`, `mot-de-passe` | start the web page, change its password |
| `mcp` | MCP server, started by an AI |

### Fields of a sheet

Only `nom` is required.

| Field | Meaning |
|---|---|
| `nom`, `zone`, `resume` | name, group on the page, one-sentence summary |
| `ip`, `acces`, `ssh` | address, how to reach it, SSH access |
| `parent` | id of the sheet that hosts it |
| `services`, `liens` | comma-separated services, links such as `my-server > backups` |
| `sauvegarde` | where its backups go |
| `arret` | fill in only if it is switched off on purpose |
| `ordre` | a number, to sort the sheets |

## Connect your AI

### Claude Code

A hook loads the summary by itself at the start of every session.

1. Copy [`integrations/claude-code/settings.json`](integrations/claude-code/settings.json) to `.claude/settings.json` in the folder you work in, or to `~/.claude/settings.json` for all your folders. If that file already exists, only add the `hooks` and `permissions` parts to it.
2. Copy [`integrations/claude-code/CLAUDE.en.md`](integrations/claude-code/CLAUDE.en.md) to the same working folder, under the name `CLAUDE.md`, and adapt it.
3. Open a new session and ask: "What do you know about my infrastructure?"

Not tried yet: the hook's command is tested and gives the right text, but the hook has not been tried in a real Claude Code session. If the AI knows nothing at step 3, please open an issue on GitHub.

The permissions in the example let the AI read the notebook and add notes without asking. Changing a sheet or a task always needs your approval.

With Docker, replace the hook's command with this one, using the right path:

```
docker compose -f /path/to/infracarnet/compose.yaml exec -T infracarnet infracarnet contexte
```

### Other AIs, through MCP

Infracarnet is also an MCP server, the protocol many assistants understand. Most accept this form:

```json
{
  "mcpServers": {
    "infracarnet": { "command": "infracarnet", "args": ["mcp"] }
  }
}
```

For an AI that must read without writing anything: `"args": ["mcp", "--lecture-seule"]`.

With Docker: `"command": "docker"` and `"args": ["compose", "-f", "/path/to/infracarnet/compose.yaml", "exec", "-T", "infracarnet", "infracarnet", "mcp"]`.

If the notebook is on another machine: `"command": "ssh"` and `"args": ["my-machine", "infracarnet", "mcp"]`. If you get `command not found`, give the full path of `infracarnet` on that machine.

### An AI without any integration

In the web page, open **Vue de l'IA** (what the AI sees), click **Copier** (copy), and paste the text into the conversation.

## Allowed reads

Checking the state of a service should not require full access. You write a list of reads, the AI picks from it. Without this file, there are none.

Copy [`lectures.example.json`](lectures.example.json) to `~/.infracarnet/lectures.json` and keep only what you need:

```json
{
  "logs": {
    "titre": "Last lines of a container",
    "commande": ["docker", "logs", "--tail", "{lignes}", "{conteneur}"],
    "parametres": { "conteneur": "nom", "lignes": "nombre" }
  }
}
```

```sh
infracarnet voir                  # the list
infracarnet voir logs caddy 50    # one read
```

- `"nom"` (a name) accepts letters, digits, dot, dash, `_` and `@`. `"nombre"` (a number) goes from 1 to 999. A list such as `["caddy", "docker"]` only accepts those values.
- The command runs without a shell. To look at another machine, use `ssh`, as in the example file.
- **You are the one who guarantees that each command only reads.** Infracarnet runs what you wrote in the list.
- This list takes nothing away from an AI that already has a terminal. It gives it a safe path, which you can allow without being asked each time. Limit the rest with your AI's own permissions.
- With Docker, reads run inside the container and cannot see your machine. For this feature, prefer install A.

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

**Back up.** Install A: copy the `~/.infracarnet` folder. With Docker:

```sh
docker compose exec -T infracarnet tar cz -C /donnees . > carnet.tgz
```

**Restore with Docker**, into a new, empty install:

```sh
docker compose exec -T infracarnet tar xz -C /donnees < carnet.tgz
```

**Update.** `git pull`, then with Docker `docker compose up -d --build`. Your data is not in the code folder.

**Uninstall.** Install A: delete `~/.local/bin/infracarnet` and the cloned folder, then `~/.infracarnet` if you no longer want your data. With Docker: `docker compose down`. Careful, `docker compose down -v` also deletes your data.

## Security

- The web page asks for a password and only listens on your machine by default.
- **Opening it from another device.** The safest way is a tunnel: `ssh -L 8765:localhost:8765 my-machine`, or a private network such as WireGuard or Tailscale. Otherwise, put an HTTPS proxy in front and set `INFRACARNET_HTTPS=oui`. Listening on `0.0.0.0` without HTTPS sends your password in clear text over the network. Do not expose the page as is on the Internet: this notebook describes your whole infrastructure.
- **No secrets in the notebook.** A filter hides what looks like a password, a token or a key in whatever goes through Infracarnet. It is a safety net, not a guarantee: it can miss some, and sometimes hide harmless text. A secret typed by hand into a notebook file is hidden on display, but it stays in the file and in the notebook's Git history. It knows French and English wording.
- **The page password** is never written in clear text by Infracarnet, not even in its logs. The first-start code becomes useless once the password is chosen.
- What your AI reads goes to its provider, like the rest of your conversation. Only write in the notebook what you would be willing to tell it.
- A note may have been written by an AI that was wrong. Ask it to check live, as the default rules do.

## Known limits

- One person, one password: no multiple accounts.
- Interface in French only.
- No native Windows: use Docker or WSL.

## Develop

```sh
python3 -m unittest discover -s tests
```

Standard Python, no dependencies. The tests also run on GitHub at every push, with a full Docker start.

## License

[MIT](LICENSE): use, change and share freely, keeping the license notice.
