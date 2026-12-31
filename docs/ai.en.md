# Connect your AI

**[Lire en français](ia.md)** · [Back to the README](../README.en.md)

## Claude Code

A hook loads the summary by itself at the start of every session.

1. Copy [`integrations/claude-code/settings.json`](../integrations/claude-code/settings.json) to `.claude/settings.json` in the folder you work in, or to `~/.claude/settings.json` for all your folders. If that file already exists, only add the `hooks` and `permissions` parts to it.
2. Copy [`integrations/claude-code/CLAUDE.en.md`](../integrations/claude-code/CLAUDE.en.md) to the same working folder, under the name `CLAUDE.md`, and adapt it.
3. Open a new session and ask: "What do you know about my infrastructure?"

Tried in a real Claude Code session, with a made-up notebook: right at the start, without running any command, the AI named the machines, the services, the deliberate stops, the open tasks and the latest work, and said this came from the hook. The Claude Code version was not recorded. If the AI knows nothing at step 3, first check that no enforced setting (`allowManagedHooksOnly`, on a machine managed by an organisation) blocks hooks; otherwise, please open an issue on GitHub.

Claude Code only passes on the first 10,000 characters of a hook. Beyond 9,500, the summary shortens itself and says so: first without the machines' descriptions, then without task details, then with shorter lists.

The permissions in the example let the AI read the notebook and add notes without asking. They do not allow changes to a sheet or a task in advance: your permission mode and your other settings then decide whether you are asked to approve. Some modes do not ask.

With Docker, replace the hook's command with this one, using the right path (this variant has not been tried in Claude Code yet):

```
docker compose -f /path/to/infracarnet/compose.yaml exec -T infracarnet infracarnet context
```

The example's permissions and the commands in `CLAUDE.md` start with `infracarnet`: with Docker, adapt them the same way.

## Other AIs, through MCP

Infracarnet is also an MCP server, the protocol many assistants understand. Most accept this form:

```json
{
  "mcpServers": {
    "infracarnet": { "command": "infracarnet", "args": ["mcp"] }
  }
}
```

With Claude Code, from the folder you work in: `claude mcp add infracarnet -- infracarnet mcp`, then `claude mcp list` to check the connection.

For an AI that must read without writing anything: `"args": ["mcp", "--read-only"]`.

With Docker: `"command": "docker"` and `"args": ["compose", "-f", "/path/to/infracarnet/compose.yaml", "exec", "-T", "infracarnet", "infracarnet", "mcp"]`.

The descriptions given to the AI are in the language of the notebook. The tool names stay in French, so that your permissions keep working.

If the notebook is on another machine: `"command": "ssh"` and `"args": ["my-machine", "infracarnet", "mcp"]`. If you get `command not found`, give the full path of `infracarnet` on that machine.

## An AI without any integration

In the web page, open **AI view**, click **Copy**, and paste the text into the conversation.

## Allowed reads

Checking the state of a service should not require full access. You write a list of reads, the AI picks from it. Without this file, there are none.

The keys of this file stay in French. Copy [`lectures.example.json`](../lectures.example.json) to `~/.infracarnet/lectures.json` and keep only what you need:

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
infracarnet look                  # the list
infracarnet look logs caddy 50    # one read
```

- `"nom"` (a name) accepts letters, digits, dot, dash, `_` and `@`. `"nombre"` (a number) goes from 1 to 999. A list such as `["caddy", "docker"]` only accepts those values.
- The command runs without a shell. To look at another machine, use `ssh`, as in the example file.
- **You are the one who guarantees that each command only reads.** Infracarnet runs what you wrote in the list.
- This list takes nothing away from an AI that already has a terminal. It gives it a safe path, which you can allow without being asked each time. Limit the rest with your AI's own permissions.
- With Docker, reads run inside the container and cannot see your machine. For this feature, prefer the terminal install.
