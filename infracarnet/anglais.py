"""La traduction anglaise des textes de la commande, du serveur et du MCP. Ceux de la page sont dans static/en.js."""

EN = {
    # ------------------------------------------------------------ partout
    " : ": ": ",
    "Erreur : {e}": "Error: {e}",
    "IA": "AI",
    "[masqué]": "[hidden]",
    "Page web : {url}": "Web page: {url}",
    "Fiche enregistrée : {i}": "Sheet saved: {i}",
    "Noté : {i}": "Noted: {i}",
    "Fiches inconnues, ignorées : {liste}": "Unknown sheets, ignored: {liste}",
    "Tâche {no} créée": "Task {no} created",
    "Tâche {no} : {etat}": "Task {no}: {etat}",
    "{ou} n'a pas la forme attendue.": "{ou} does not have the expected structure.",

    # ----------------------------------------------------------- commande
    """---
nom: Mon serveur
zone: Maison
resume: Une phrase : à quoi il sert.
icone: serveur
ip: 192.0.2.10
acces: ssh mon-serveur
parent:
services: caddy, jellyfin
liens: mon-serveur > sauvegardes
sauvegarde: chaque nuit, vers le NAS
arret:
ordre: 10
---

Tout ce qu'une IA ou vous-même devrez savoir dans six mois.
Seul `nom` est obligatoire. `parent` est l'identifiant de la fiche qui l'héberge.
`arret` se remplit seulement si c'est éteint exprès : « oui, depuis le 3 mars ».
""": """---
name: My server
zone: Home
summary: One sentence: what it is for.
icon: server
ip: 192.0.2.10
access: ssh my-server
parent:
services: caddy, jellyfin
links: my-server > backups
backup: every night, to the NAS
stopped:
order: 10
---

Everything an AI, or you, will need to know in six months.
Only `name` is required. `parent` is the identifier of the sheet that hosts it.
Fill in `stopped` only if it is off on purpose: "yes, since March 3".
""",
    "Une mémoire d'infra pour les IA : fiches, journal et tâches, en fichiers texte.": "A homelab memory for you and your AI: sheets, journal and tasks, in plain text files.",
    "dossier du carnet (sinon INFRACARNET_DIR, sinon ~/.infracarnet)": "notebook folder (otherwise INFRACARNET_DIR, otherwise ~/.infracarnet)",
    "langue de cette commande : fr ou en": "language of this command: fr or en",
    "langue du carnet : fr ou en": "language of the notebook: fr or en",
    "commande": "command",
    "créer un carnet": "create a notebook",
    "résumé court à donner à une IA au début d'un travail": "short summary to give an AI before it starts working",
    "liste des fiches": "list the sheets",
    "une fiche, ses tâches et son historique": "one sheet, its tasks and its history",
    "modèle de fiche à recopier": "sheet template to copy",
    "créer ou remplacer une fiche (texte par --fichier ou entrée standard)": "create or replace a sheet (text from --file or standard input)",
    "chercher dans les fiches et le journal": "search the sheets and the journal",
    "une note du journal en entier": "one full journal note",
    "ajouter une note au journal (texte par --fichier ou entrée standard)": "add a note to the journal (text from --file or standard input)",
    "tâches ouvertes": "open tasks",
    "avec les tâches faites": "include the tasks already done",
    "ajouter une tâche": "add a task",
    "changer l'état d'une tâche": "change the state of a task",
    "lancer une lecture autorisée de lectures.json (sans rien : la liste)": "run an allowed read from lectures.json (alone: the list)",
    "ouvrir la page web": "serve the web page",
    "créer le carnet s'il n'existe pas encore": "create the notebook if it does not exist yet",
    "langue du carnet, celle des IA et du terminal (sans rien : l'afficher)": "language of the notebook, used for AIs and the terminal (alone: show it)",
    "choisir un nouveau mot de passe pour la page web": "choose a new password for the web page",
    "serveur MCP, lancé par une IA": "MCP server, started by an AI",
    "ne propose aucun outil d'écriture": "offer no tool that writes",
    "nom de votre infra": "name of your homelab",
    "votre prénom, affiché dans les tâches": "your first name, shown in tasks",
    "remplir avec une infra inventée, pour découvrir": "fill it with an invented homelab, to look around",
    "fichier texte à lire": "text file to read",
    "fiches concernées, séparées par des virgules": "sheets concerned, separated by commas",
    "fiche concernée": "sheet concerned",
    "qui a fait le travail": "who did the work",
    "comment revenir en arrière": "how to undo it",
    "pour qui": "who it is for",
    "détail de la tâche": "details of the task",
    "priorité": "priority",
    "au choix : {liste}": "choose from {liste}",
    "afficher la version": "show the version",
    "DOSSIER": "FOLDER",
    "TITRE": "TITLE",
    "NOM": "NAME",
    "FICHIER": "FILE",
    "FICHE": "SHEET",
    "FICHES": "SHEETS",
    "AUTEUR": "AUTHOR",
    "RETOUR": "UNDO",
    "ADRESSE": "ADDRESS",
    "fiche": "sheet",
    "mots": "words",
    "titre": "title",
    "nom": "name",
    "no": "number",
    "valeurs": "values",
    "Carnet créé dans {ou}": "Notebook created in {ou}",
    "Impossible de lire {ou} : {e}": "Cannot read {ou}: {e}",
    "Nouveau mot de passe : ": "New password: ",
    "Encore une fois : ": "Once more: ",
    "Les deux ne sont pas identiques. Rien n'a été changé.": "The two do not match. Nothing was changed.",
    "Mot de passe enregistré. Il faudra se reconnecter.": "Password saved. You will need to sign in again.",
    "Langue du carnet : français.": "Notebook language: English.",
    "Vos règles, dans regles.md, restent telles que vous les avez écrites.": "Your rules, in regles.md, stay as you wrote them.",
    "Aucune fiche. Pour commencer : infracarnet modele": "No sheets. To start: infracarnet template",
    "Erreur : pas le droit d'accéder à {ou}": "Error: not allowed to access {ou}",

    # ------------------------------------------------------------- carnet
    """## Règles
- Vérifier en direct avant d'affirmer une adresse, un port ou un domaine : cette mémoire peut être en retard.
- Lire avant de modifier, et faire une copie de sauvegarde avant tout changement.
- Ne pas redémarrer ce qui est arrêté volontairement.
- Aucun secret dans une note, une fiche ou une réponse : ils vont dans un gestionnaire de mots de passe.
""": """## Rules
- Check live before stating an address, a port or a domain: this memory may be out of date.
- Read before changing anything, and make a backup copy before every change.
- Do not restart what is stopped on purpose.
- No secrets in a note, a sheet or an answer: they belong in a password manager.
""",
    "Adresse": "Address",
    "Accès": "Access",
    "SSH": "SSH",
    "Tourne sur": "Runs on",
    "Sauvegarde": "Backup",
    "Arrêt volontaire": "Stopped on purpose",
    "Aucun carnet dans {ou}. Pour en créer un : infracarnet init": "No notebook in {ou}. To create one: infracarnet init",
    "Il y a déjà un carnet dans {ou}. Rien n'a été changé.": "There is already a notebook in {ou}. Nothing was changed.",
    "{ou} n'est pas vide : l'exemple s'installe seulement dans un dossier vide.": "{ou} is not empty: the example only goes into an empty folder.",
    "Mon infra": "My homelab",
    "Moi": "Me",
    "création du carnet": "notebook created",
    "fiche : {i}": "sheet: {i}",
    "note : {titre}": "note: {titre}",
    "tâche {no} ({etat}) : {titre}": "task {no} ({etat}): {titre}",
    "langue : {x}": "language: {x}",
    "INFRACARNET_LANGUE vaut fr ou en.": "INFRACARNET_LANGUE must be fr or en.",
    "La langue est fixée par INFRACARNET_LANGUE : changez-la à cet endroit.": "The language is set by INFRACARNET_LANGUE: change it there.",
    "À faire": "To do",
    "En cours": "In progress",
    "En attente de {qui}": "Waiting for {qui}",
    "Fait": "Done",
    "{ou} n'est pas un JSON valide ({e}). Corrigez-le avant de continuer.": "{ou} is not valid JSON ({e}). Fix it before going on.",
    "Fiche inconnue. Fiches : {ids}": "Unknown sheet. Sheets: {ids}",
    "aucune pour l'instant": "none yet",
    "Identifiant de fiche invalide : lettres minuscules, chiffres et tirets seulement, par exemple mon-serveur.": "Invalid sheet identifier: lowercase letters, digits and hyphens only, for example my-server.",
    "Fiche trop longue.": "Sheet too long.",
    "Une fiche commence par un en-tête entre deux lignes ---, avec au moins « nom: ». Modèle : infracarnet modele": "A sheet starts with a header between two --- lines, with at least \"name:\". Template: infracarnet template",
    "Cette fiche a changé ou existe déjà. Rechargez-la avant d'enregistrer.": "This sheet has changed or already exists. Reload it before saving.",
    "Note inconnue.": "Unknown note.",
    "Il faut un titre.": "A title is needed.",
    "Note trop longue (60 000 caractères au plus).": "Note too long (60,000 characters at most).",
    "État inconnu. États possibles : {liste}": "Unknown state. Possible states: {liste}",
    "« qui » vaut moi ou ia.": "\"qui\" must be moi or ia.",
    "« prio » vaut haute, ou rien.": "\"prio\" must be haute, or empty.",
    "Tâche introuvable.": "Task not found.",
    " (haute)": " (high)",
    "Aucune.": "None.",
    "Rien.": "Nothing.",
    "- Services : {liste}": "- Services: {liste}",
    "- Liens : {liste}": "- Links: {liste}",
    "{a} vers {b}": "{a} to {b}",
    "## Tâches": "## Tasks",
    "## Derniers travaux": "## Latest work",
    "Retour arrière : {texte}": "How to undo: {texte}",
    "Il faut au moins un mot à chercher.": "Give at least one word to search for.",
    "Fiches : {liste}": "Sheets: {liste}",
    "aucune": "none",
    "Journal : {n} note(s)": "Journal: {n} note(s)",
    "# Contexte : {titre}": "# Context: {titre}",
    "## Machines et services": "## Machines and services",
    " ARRÊT VOLONTAIRE, ne pas redémarrer.": " STOPPED ON PURPOSE, do not restart.",
    "Aucune fiche.": "No sheets.",
    "## Tâches ouvertes": "## Open tasks",
    "- et {n} de plus : `{suite}`": "- and {n} more: `{suite}`",
    "Résumé raccourci pour tenir en entier. Détail : `infracarnet fiche <id>` et `infracarnet taches`.": "Summary shortened to fit in full. Details: `infracarnet sheet <id>` and `infracarnet tasks`.",
    "Suite : `infracarnet fiche <id>`, `infracarnet chercher <mots>`, `infracarnet lire <id>`. À la fin du travail : `infracarnet note`.": "More: `infracarnet sheet <id>`, `infracarnet search <words>`, `infracarnet read <id>`. When the work is done: `infracarnet note`.",

    # ----------------------------------------------------------- lectures
    "lectures.json : « {nom} » est mal défini.": "lectures.json: \"{nom}\" is not defined correctly.",
    "lectures.json, « {nom} » : commande doit être une liste de textes, par exemple [\"df\", \"-h\"].": "lectures.json, \"{nom}\": commande must be a list of texts, for example [\"df\", \"-h\"].",
    "lectures.json, « {nom} » : parametres est mal défini.": "lectures.json, \"{nom}\": parametres is not defined correctly.",
    "lectures.json, « {nom} » : le paramètre {k} vaut \"nom\", \"nombre\" ou une liste de noms simples.": "lectures.json, \"{nom}\": the parameter {k} must be \"nom\", \"nombre\" or a list of simple names.",
    "lectures.json, « {nom} » : le programme lancé ne peut pas être un paramètre.": "lectures.json, \"{nom}\": the program itself cannot be a parameter.",
    "lectures.json, « {nom} » : les {{trous}} de la commande et les parametres ne correspondent pas.": "lectures.json, \"{nom}\": the {{placeholders}} in commande and the parametres do not match.",
    "lectures.json n'est pas un JSON valide ({e}).": "lectures.json is not valid JSON ({e}).",
    "Aucune lecture autorisée. Pour en ajouter : fichier lectures.json, voir le README.": "No reads allowed. To add some: the lectures.json file, see the README.",
    "Lecture non prévue. Lectures autorisées :": "Not an allowed read. Allowed reads:",
    "Usage : infracarnet voir {suite}": "Usage: infracarnet look {suite}",
    "un nombre de 1 à 999": "a number from 1 to 999",
    "un nom simple": "a simple name",
    "Valeur refusée pour {k} : attendu {attendu}.": "Value refused for {k}: expected {attendu}.",
    "Programme introuvable : {nom}": "Program not found: {nom}",
    "Programme non autorisé : {nom}": "Not allowed to run this program: {nom}",
    "Pas de réponse après {n} secondes.": "No answer after {n} seconds.",

    # ---------------------------------------------------------------- MCP
    "Identifiants de fiches, séparés par des virgules.": "Sheet identifiers, separated by commas.",
    "Résumé de l'infra : règles, machines et services, tâches ouvertes, derniers travaux. À lire en premier.": "Summary of the homelab: rules, machines and services, open tasks, latest work. Read this first.",
    "Une fiche complète, avec ses tâches et ses derniers travaux.": "One full sheet, with its tasks and latest work.",
    "Identifiant de la fiche.": "Identifier of the sheet.",
    "Cherche des mots dans les fiches et le journal.": "Search for words in the sheets and the journal.",
    "Une note du journal en entier.": "One full journal note.",
    "Identifiant de la note.": "Identifier of the note.",
    "Les tâches ouvertes.": "The open tasks.",
    "Lance une lecture d'infra autorisée par le propriétaire. Sans nom : la liste des lectures possibles.": "Run a read-only check allowed by the owner. Without nom: the list of allowed reads.",
    "Nom exact de la lecture.": "Exact name of the read.",
    "Valeurs des paramètres, dans l'ordre.": "Values of the parameters, in order.",
    "Ajoute au journal ce qui vient d'être fait et vérifié. Jamais de secret.": "Add to the journal what was just done and checked. Never any secret.",
    "Nom de l'IA.": "Name of the AI.",
    "Comment revenir en arrière.": "How to undo it.",
    "Ajoute une tâche.": "Add a task.",
    "moi : le propriétaire. ia : une IA.": "moi: the owner. ia: an AI.",
    "haute : prioritaire. Vide : normale.": "haute: high priority. Empty: normal.",
    "Change l'état d'une tâche.": "Change the state of a task.",
    "afaire : à faire. encours : en cours. attente : en attente du propriétaire. fait : terminée.": "afaire: to do. encours: in progress. attente: waiting for the owner. fait: done.",
    "Crée ou remplace une fiche. Lire la fiche avant : le texte donné remplace tout.": "Create or replace a sheet. Read the sheet first: the given text replaces everything.",
    "Texte complet : en-tête entre deux lignes ---, avec au moins nom:, puis le contenu.": "Full text: a header between two --- lines, with at least name:, then the content.",
    "Le texte brut d'une fiche, en-tête compris, à lire avant ecrire_fiche.": "The raw text of a sheet, header included, to read before ecrire_fiche.",
    "Paramètres inconnus. Attendus : {liste}": "Unknown parameters. Expected: {liste}",
    "aucun": "none",
    "Il manque : {liste}": "Missing: {liste}",
    "{k} n'a pas le bon type.": "{k} does not have the right type.",
    "(code de sortie {code})": "(exit code {code})",
    "Requête invalide": "Invalid request",
    "Mémoire de l'infra. Appeler contexte au début du travail.": "Memory of the homelab. Call contexte before you start working.",
    "Appeler noter à la fin, avec ce qui a été fait et vérifié.": "Call noter at the end, with what was done and checked.",
    "Outil inconnu": "Unknown tool",
    "Méthode inconnue": "Unknown method",
    "JSON invalide": "Invalid JSON",
    "Erreur interne": "Internal error",

    # ------------------------------------------------------------ serveur
    "Le mot de passe est fixé par INFRACARNET_MOT_DE_PASSE : changez-le à cet endroit.": "The password is set by INFRACARNET_MOT_DE_PASSE: change it there.",
    "INFRACARNET_MOT_DE_PASSE doit avoir au moins 10 caractères.": "INFRACARNET_MOT_DE_PASSE must be at least 10 characters long.",
    "Il faut au moins 10 caractères.": "At least 10 characters are needed.",
    "Le mot de passe est déjà choisi. Rechargez la page pour vous connecter.": "The password has already been chosen. Reload the page to sign in.",
    "Aucun mot de passe n'est encore choisi. Rechargez la page.": "No password has been chosen yet. Reload the page.",
    "Erreur du serveur. Le détail est dans son journal.": "Server error. The details are in its log.",
    "Connexion nécessaire.": "You need to sign in.",
    "Introuvable.": "Not found.",
    "Demande refusée.": "Request refused.",
    "Texte trop long.": "Text too long.",
    "Demande illisible.": "Unreadable request.",
    "Mot de passe trop long.": "Password too long.",
    "Trop d'essais. Attendez une minute.": "Too many attempts. Wait one minute.",
    "Code incorrect.": "Wrong code.",
    "Mot de passe incorrect.": "Wrong password.",
    "Impossible d'ouvrir {ou} ({e}). Essayez un autre port avec --port.": "Cannot open {ou} ({e}). Try another port with --port.",
    "Premier démarrage : ouvrez la page et choisissez votre mot de passe.": "First start: open the page and choose your password.",
    "Code à usage unique : {code}": "One-time code: {code}",
}
