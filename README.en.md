<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.png">
  <img src="docs/banner-light.png" alt="Infracarnet. The memory of your homelab, for you and your AI." width="100%">
</picture>

**[Lire en français](README.md)**

[Project page](https://mayoraz-net.ch/en/other-projects/infracarnet/) · [Live demo, made-up data](https://mayoraz-net.ch/demos/infracarnet/?lang=en)

[![Tests](https://github.com/Tom1419-git/infracarnet/actions/workflows/ci.yml/badge.svg)](https://github.com/Tom1419-git/infracarnet/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/License-MIT-2456c7)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Compose-2456c7)](#by-hand-with-docker)

An AI that helps you with your server starts from scratch at every session: it asks everything again, or makes up an address. **Infracarnet is the notebook it reads when it arrives and fills in when it leaves.** You read the same thing in a web page, made for anyone with a server at home or rented.

It is a free **homelab documentation tool**, with or without AI. Everything stays with you, in plain text files. No database, no account, nothing sent to the Internet.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/preview-dark.png">
  <img src="docs/preview-light.png" alt="The home page on a computer and on a phone: open tasks, services stopped on purpose and latest work" width="100%">
</picture>

<sub>Every screenshot shows the example homelab, entirely invented. The page and the commands exist in English and in French.</sub>

## What is inside

<table>
  <tr>
    <td width="50%" valign="top"><img src="docs/view-sheet.png" alt="The sheet of a machine, with its address, services and backup" width="100%"><br><b>Sheets</b><br>One per machine or service: what it is for, how to reach it, what to know.</td>
    <td width="50%" valign="top"><img src="docs/view-map.png" alt="The map: machines linked by cables" width="100%"><br><b>A map</b><br>Cables between what depends on what. You can keep a single machine.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="docs/view-journal.png" alt="The journal, with one note open and how to undo it" width="100%"><br><b>A journal</b><br>What was done, what was checked, and how to undo it.</td>
    <td width="50%" valign="top"><img src="docs/view-tasks.png" alt="The tasks, sorted by state" width="100%"><br><b>Tasks</b><br>For you or for an AI, with their priority.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="docs/view-stopped.png" alt="A sheet with the banner: stopped on purpose, do not restart" width="100%"><br><b>Wanted stops</b><br>What is off on purpose is marked, so that nobody turns it back on.</td>
    <td width="50%" valign="top"><img src="docs/view-ai.png" alt="The text given to the AI at the start of each session" width="100%"><br><b>The AI view</b><br>Exactly what your AI receives, to read again or copy.</td>
  </tr>
</table>

The lights show what is **written** in the notebook. Infracarnet does not monitor your machines.

## Install

Two paths, your choice:

| | For whom |
|---|---|
| **[With your AI](#with-your-ai)** | You have an assistant that can run commands on the machine. It asks, you decide. |
| **[By hand](#by-hand-with-docker)** | You would rather type five commands yourself. |

### With your AI

Copy this text into your assistant, whichever it is:

```text
Help me install Infracarnet on my homelab:
https://github.com/Tom1419-git/infracarnet

1. First read README.en.md, docs/data.en.md, docs/ai.en.md, compose.yaml and
   .env.example in this repository. Rely on them, do not make up commands or
   settings.

2. Look at what you can see without changing anything, then ask me your questions
   one at a time, waiting for each answer:
   - which machine and which system;
   - are Docker and Docker Compose there, or do I need the terminal install;
   - in which folder;
   - is port 8765 free;
   - should the page open only from this machine, or from another device; in that
     case, through a tunnel, a private network, or a domain with an HTTPS proxy;
   - do I already have a proxy or a single sign-on to put in front;
   - which services already run and must not be touched;
   - where my backups go.
   Set the notebook to English (INFRACARNET_LANGUE=en, or init --language en)
   unless I ask for French.

3. Sum up your plan: commands, files created, port opened, and how to undo
   everything. Wait for my approval before the first change.

Rules:
- Do not touch my existing services. If an existing file must change, show me the
  change and copy the old one first.
- Do not open anything to the Internet or change my firewall without asking me.
- Never ask me to paste a password, a key or a code here. I read the first-start
  code myself with the command you give me, and I choose the password in the page.
- Never run "docker compose down -v": this command deletes the data.

4. At the end, check that the service answers on /sante, that the page does ask for
   a password, that the notebook is still there after a restart, and that a backup
   can be made. Tell me what was not checked.

5. Then offer to connect yourself to the notebook (docs/ai.en.md) and to write my
   first sheet. Finish with how to update, back up and uninstall everything.
```

This text has not been tried end to end with an assistant yet. The commands it relies on are tested. If it goes wrong, open an issue.

### By hand, with Docker

You need `git` and Docker with Compose.

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
sed 's/LANGUE=fr/LANGUE=en/' .env.example > .env
docker compose up -d --build
docker compose logs
```

1. The last command shows a **one-time code**.
2. Open <http://localhost:8765>. You should see a closed blue notebook saying "Welcome".
3. Copy the code and choose your password, twice. The notebook opens, empty, and offers to write the first sheet.

To explore with an invented homelab already filled in, set `INFRACARNET_EXEMPLE=yes` in `.env` **before** the first start. Your title and first name are set in the same place.

From here on, write every `infracarnet ...` command like this, from this folder: `docker compose exec -T infracarnet infracarnet ...`

<details>
<summary><b>Without Docker, in the terminal (Linux or macOS)</b></summary>

<br>

The simplest if your AI works in the terminal of this machine. You need `git` and Python 3.9 or newer. Nothing else.

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
mkdir -p ~/.local/bin
ln -s "$PWD/bin/infracarnet" ~/.local/bin/infracarnet
infracarnet init --language en --title "My homelab" --name "Your first name"
infracarnet web
```

The one-time code is shown in the terminal, then everything goes as above. `Ctrl+C` stops the page; the command and the AIs keep working when it is closed.

To try the example, in a separate folder you can delete later:

```sh
infracarnet --folder ~/try-notebook init --language en --example
infracarnet --folder ~/try-notebook web --port 8766
```

</details>

## Connect your AI

| Your assistant | How |
|---|---|
| Claude Code | the summary loads by itself at the start of each session, through a hook |
| An assistant that speaks MCP | `infracarnet mcp`, with a read-only mode |
| Any other | **AI view** page, **Copy** button, then paste |

The settings to copy and the **allowed reads** (let the AI check the state of a service, without giving it a free command) are in **[docs/ai.en.md](docs/ai.en.md)**.

## First steps

In the page: **Rack**, then **New sheet**. Or in the terminal:

```sh
infracarnet template > sheet.md        # edit it, then:
infracarnet write-sheet my-server --file sheet.md
echo "Installed and checked." | infracarnet note "Notebook installed" --sheets my-server --author "Me"
infracarnet task "Try a restore" --sheet my-server
infracarnet context                    # exactly what your AI will receive
```

The cables of the map come from the `links:` line of a sheet, for example `links: photos > storage`.

<details>
<summary><b>The commands and the fields of a sheet</b></summary>

#### Commands

| Command | What it does |
|---|---|
| `context` | the summary given to the AI |
| `sheets`, `sheet <id>` | list the sheets, show one sheet |
| `template` | print a blank sheet to copy |
| `write-sheet <id> --file f.md` | create or replace a sheet |
| `search <words>` | search the sheets and the journal |
| `read <id>` | show a full journal note |
| `note "title" --sheets a,b --author "..." --undo "..." --file f.md` | add a note |
| `tasks`, `task "title" --who ai` | list tasks, add one for an AI (`ai`) or for you (`me`) |
| `state <number> <state>` | change a task: `todo`, `doing`, `waiting`, `done` |
| `look` | list or run the allowed reads |
| `web`, `password` | start the web page, change its password |
| `language en` | language used for the AI and the terminal |
| `mcp` | MCP server, started by an AI |

#### Fields of a sheet

Only `name` is required.

| Field | Meaning |
|---|---|
| `name`, `zone`, `summary` | name, group on the page, one-sentence summary |
| `ip`, `access`, `ssh` | address, how to reach it, SSH access |
| `parent` | id of the sheet that hosts it |
| `services`, `links` | comma-separated services, links such as `my-server > backups` |
| `backup` | where its backups go |
| `stopped` | fill in only if it is switched off on purpose |
| `icon`, `order` | [icon](docs/data.en.md#icons), and a number to sort the sheets |

The French names of the commands and fields always work too.

</details>

## On a phone, light or dark

<img src="docs/phone.png" alt="Four phone screens: a sheet, the journal, the tasks and the map, light and dark" width="100%">

The theme and the language follow your device. **Français** and **English** buttons are at the bottom of the cover, or at the bottom of the home page on a phone. This choice only concerns your browser: the AI and the terminal use [the language of the notebook](docs/data.en.md#language).

## Day to day

| | With Docker |
|---|---|
| **Back up** | `docker compose exec -T infracarnet tar cz -C /donnees . > carnet.tgz` |
| **Update** | `git pull`, then `docker compose up -d --build` |
| **Change the password** | `docker compose exec infracarnet infracarnet password` |

Restore, go back to the previous version, every setting and the same without Docker: **[docs/data.en.md](docs/data.en.md)**.

### If something goes wrong

| What you see | What to do |
|---|---|
| `infracarnet: command not found` | Add `export PATH="$HOME/.local/bin:$PATH"` at the end of `~/.bashrc` or `~/.zshrc`, then open a new terminal. |
| The port is already used | Change `INFRACARNET_PORT` in `.env`, or run `infracarnet web --port 8766`. |
| The first-start code is refused | It changes at every start: take the last one shown by `docker compose logs`. |
| Password forgotten | Choose a new one with the `password` command above. |
| You are signed out right away | `INFRACARNET_HTTPS=yes` needs a real `https` address. Without an HTTPS proxy, leave `no`. |

## How does it compare?

| If you have | What changes |
|---|---|
| A `CLAUDE.md` file or similar | For one or two machines it is enough. Infracarnet adds sheets, a journal with how to undo, tasks and a page you can read yourself. |
| A wiki (BookStack, Wiki.js) | Better for long texts written together. Infracarnet aims at short notes an AI can read and write. |
| [Homelable](https://github.com/Pouzor/homelable) | It draws, scans and monitors your network, and also has an MCP server. Infracarnet monitors nothing: it keeps what was done and what is left to do. |

<sub>Based on their public documentation, checked in January 2027.</sub>

## Security

- The web page asks for a password and only listens on your machine by default.
- **Opening it from another device.** The safest way is a tunnel: `ssh -L 8765:localhost:8765 my-machine`, or a private network such as WireGuard or Tailscale. Otherwise, put an HTTPS proxy in front and set `INFRACARNET_HTTPS=yes`. Listening on `0.0.0.0` without HTTPS sends your password in clear text over the network. Do not expose the page as is on the Internet: this notebook describes your whole infrastructure.
- **No secrets in the notebook.** A filter hides what looks like a password, a token or a key in whatever goes through Infracarnet. It is a safety net, not a guarantee: it can miss some, and sometimes hide harmless text. A secret typed by hand into a notebook file is hidden on display, but it stays in the file and in the notebook's Git history. It knows French and English wording.
- **The page password** is never written in clear text by Infracarnet, not even in its logs. The first-start code becomes useless once the password is chosen.
- What your AI reads goes to its provider, like the rest of your conversation. Only write in the notebook what you would be willing to tell it.
- A note may have been written by an AI that was wrong. Ask it to check live, as the default rules do.

## Known limits

- One person, one password: no multiple accounts, no built-in single sign-on.
- Two languages: English and French. Your sheets and notes are not translated, and the file names of the notebook and the MCP tool names stay in French.
- No native Windows: use Docker or WSL.
- **Tried with Claude Code 2.1.358:** connecting to the MCP server, in both modes, with a simulated model.
- **Tried in a real Claude Code session** (version not recorded), with a made-up notebook: the hook loads the summary at start, then the AI read a sheet, added a note and created a task with the `infracarnet` command.
- **Not tried yet:** the hook with Docker, and the install text above with an assistant.

## Develop

```sh
python3 -m unittest discover -s tests
```

Standard Python, no dependencies. At every push, GitHub runs the tests on Linux and macOS, a full Docker start with backup and restore, and a search for secrets in the whole history.

## License

[MIT](LICENSE): use, change and share freely, keeping the license notice. The fonts [Gabarito](infracarnet/static/OFL-gabarito.txt) and [Literata](infracarnet/static/OFL-literata.txt) ship with the project, under the SIL Open Font License 1.1.
