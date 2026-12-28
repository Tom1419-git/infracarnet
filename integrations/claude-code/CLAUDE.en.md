# My infrastructure

## Infrastructure memory
- The summary (`infracarnet context`) is loaded at the start of every session.
- Before touching a service, read its sheet: `infracarnet sheet <id>`.
- Look for what was already done: `infracarnet search <words>`, then `infracarnet read <id>`.
- Look at the real state without changing anything: `infracarnet look` lists the possible reads.
- At the end of the work, write what was done and checked in a file, then:
  `infracarnet note "Short title" --sheets id1,id2 --author "Claude Code" --undo "how to undo it" --file note.md`
- What is left to do: `infracarnet task "title" --who ai` (an AI) or `--who me` (me), then `infracarnet state <number> done` when done.
- A lasting fact changed (address, port, location): correct the sheet with `infracarnet write-sheet <id> --file sheet.md`. The given text replaces the whole sheet.

## Rules
- The notebook may be out of date: check an address, a port or a domain live before stating it.
- Say clearly what was checked and what was not.
- Ask before deleting anything, restarting a machine or stopping a service.
- No password, token or key in a sheet, a note or a task.
