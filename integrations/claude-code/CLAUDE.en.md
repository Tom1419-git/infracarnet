# My infrastructure

## Infrastructure memory
- The summary (`infracarnet contexte`) is loaded at the start of every session. The tool's messages are in French.
- Before touching a service, read its sheet: `infracarnet fiche <id>`.
- Look for what was already done: `infracarnet chercher <words>`, then `infracarnet lire <id>`.
- Look at the real state without changing anything: `infracarnet voir` lists the possible reads.
- At the end of the work, write what was done and checked in a file, then:
  `infracarnet note "Short title" --fiches id1,id2 --auteur "Claude Code" --retour "how to undo it" --fichier note.md`
- What is left to do: `infracarnet tache "title" --qui ia` (an AI) or `--qui moi` (me), then `infracarnet etat <number> fait` when done.
- A lasting fact changed (address, port, location): correct the sheet with `infracarnet ecrire-fiche <id> --fichier fiche.md`. The given text replaces the whole sheet.

## Rules
- The notebook may be out of date: check an address, a port or a domain live before stating it.
- Say clearly what was checked and what was not.
- Ask before deleting anything, restarting a machine or stopping a service.
- No password, token or key in a sheet, a note or a task.
