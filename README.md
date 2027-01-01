<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/banniere-sombre.png">
  <img src="docs/banniere-clair.png" alt="Infracarnet. La mémoire de votre infra, pour vous et pour votre IA." width="100%">
</picture>

**[Read this in English](README.en.md)**

[Page du projet](https://mayoraz-net.ch/autres-projets/infracarnet/) · [Démo en ligne, données inventées](https://mayoraz-net.ch/demos/infracarnet/)

[![Tests](https://github.com/Tom1419-git/infracarnet/actions/workflows/ci.yml/badge.svg)](https://github.com/Tom1419-git/infracarnet/actions/workflows/ci.yml)
[![Licence MIT](https://img.shields.io/badge/Licence-MIT-2456c7)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Compose-2456c7)](#à-la-main-avec-docker)

Une IA qui vous aide sur votre serveur repart de zéro à chaque session : elle redemande tout, ou invente une adresse. **Infracarnet est le carnet qu'elle lit en arrivant et remplit en partant.** Vous lisez la même chose dans une page web, faite pour toute personne qui a un serveur à la maison ou en location.

C'est un outil libre pour **documenter son homelab ou ses serveurs**, avec ou sans IA. Tout reste chez vous, dans de simples fichiers texte. Aucune base de données, aucun compte, aucun envoi vers Internet.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/apercu-sombre.png">
  <img src="docs/apercu-clair.png" alt="L'accueil sur ordinateur et sur téléphone : tâches à faire, services arrêtés exprès et derniers travaux" width="100%">
</picture>

<sub>Toutes les captures montrent l'infra d'exemple, entièrement inventée.</sub>

## Ce qu'il y a dedans

<table>
  <tr>
    <td width="50%" valign="top"><img src="docs/vue-fiche.png" alt="La fiche d'une machine, avec son adresse, ses services et sa sauvegarde" width="100%"><br><b>Des fiches</b><br>Une par machine ou service : à quoi ça sert, comment y accéder, ce qu'il faut savoir.</td>
    <td width="50%" valign="top"><img src="docs/vue-carte.png" alt="La carte : des machines reliées par des câbles" width="100%"><br><b>Une carte</b><br>Des câbles entre ce qui dépend de quoi. On peut n'en garder qu'une machine.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="docs/vue-journal.png" alt="Le journal, avec une note ouverte et sa marche arrière" width="100%"><br><b>Un journal</b><br>Ce qui a été fait, ce qui a été vérifié, et comment revenir en arrière.</td>
    <td width="50%" valign="top"><img src="docs/vue-taches.png" alt="Les tâches, rangées par état" width="100%"><br><b>Des tâches</b><br>Pour vous ou pour une IA, avec leur priorité.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="docs/vue-arret.png" alt="Une fiche avec le bandeau : arrêté exprès, ne pas redémarrer" width="100%"><br><b>Des arrêts voulus</b><br>Ce qui est éteint exprès est marqué, pour que personne ne le rallume.</td>
    <td width="50%" valign="top"><img src="docs/vue-ia.png" alt="Le texte donné à l'IA au début de chaque session" width="100%"><br><b>La vue de l'IA</b><br>Exactement ce que votre IA reçoit, à relire ou à copier.</td>
  </tr>
</table>

Les voyants montrent ce qui est **écrit** dans le carnet. Infracarnet ne surveille pas vos machines.

## Installer

Deux chemins, au choix :

| | Pour qui |
|---|---|
| **[Avec votre IA](#avec-votre-ia)** | Vous avez un assistant qui peut lancer des commandes sur la machine. Il pose les questions, vous décidez. |
| **[À la main](#à-la-main-avec-docker)** | Vous préférez taper cinq commandes vous-même. |

### Avec votre IA

Copiez ce texte dans votre assistant, quel qu'il soit :

```text
Aide-moi à installer Infracarnet sur mon infra :
https://github.com/Tom1419-git/infracarnet

1. Lis d'abord README.md, docs/donnees.md, docs/ia.md, compose.yaml et .env.example
   dans ce dépôt. Appuie-toi sur eux, n'invente ni commande ni réglage.

2. Regarde ce que tu peux voir sans rien modifier, puis pose-moi tes questions une
   par une, en attendant chaque réponse :
   - sur quelle machine et quel système ;
   - Docker et Docker Compose sont-ils là, ou faut-il l'installation dans le
     terminal ;
   - dans quel dossier ;
   - le port 8765 est-il libre ;
   - la page doit-elle s'ouvrir seulement depuis cette machine, ou depuis un autre
     appareil ; dans ce cas, par un tunnel, un réseau privé, ou un domaine avec un
     proxy HTTPS ;
   - ai-je déjà un proxy ou une connexion unique à placer devant ;
   - quels services tournent déjà et ne doivent pas être touchés ;
   - où vont mes sauvegardes.

3. Résume ton plan : commandes, fichiers créés, port ouvert, et comment tout
   annuler. Attends mon accord avant la première modification.

Règles :
- Ne touche pas à mes services existants. Si un fichier existant doit changer,
  montre-moi le changement et copie l'ancien d'abord.
- N'ouvre rien sur Internet et ne change pas mon pare-feu sans me le demander.
- Ne me demande jamais de coller un mot de passe, une clé ou un code ici. Le code du
  premier démarrage, je le lis moi-même avec la commande que tu me donnes, et je
  choisis le mot de passe dans la page.
- Ne lance jamais « docker compose down -v » : cette commande efface les données.

4. À la fin, vérifie : le service répond sur /sante, la page demande bien un mot de
   passe, le carnet est toujours là après un redémarrage, et une sauvegarde peut
   être faite. Dis-moi ce qui n'a pas été vérifié.

5. Propose ensuite de te brancher au carnet (docs/ia.md) et d'écrire ma première
   fiche. Termine par la marche à suivre pour mettre à jour, sauvegarder et tout
   désinstaller.
```

Ce texte n'a pas encore été essayé de bout en bout avec un assistant. Les commandes qu'il utilise, elles, sont testées. S'il se trompe, ouvrez un ticket.

### À la main, avec Docker

Il faut `git` et Docker avec Compose.

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
cp .env.example .env
docker compose up -d --build
docker compose logs
```

1. La dernière commande affiche un **code à usage unique**.
2. Ouvrez <http://localhost:8765>. Vous devez voir un carnet bleu fermé, avec « Bienvenue ».
3. Recopiez le code et choisissez votre mot de passe. Le carnet s'ouvre, vide, et propose d'écrire la première fiche.

Pour découvrir avec une infra inventée déjà remplie, mettez `INFRACARNET_EXEMPLE=oui` dans `.env` **avant** le premier démarrage. Votre titre et votre prénom se règlent au même endroit.

Dans la suite, chaque commande `infracarnet ...` s'écrit alors, depuis ce dossier : `docker compose exec -T infracarnet infracarnet ...`

<details>
<summary><b>Sans Docker, dans le terminal (Linux ou macOS)</b></summary>

<br>

Le plus simple si votre IA travaille dans le terminal de cette machine. Il faut `git` et Python 3.9 ou plus récent. Rien d'autre.

```sh
git clone https://github.com/Tom1419-git/infracarnet.git
cd infracarnet
mkdir -p ~/.local/bin
ln -s "$PWD/bin/infracarnet" ~/.local/bin/infracarnet
infracarnet init --langue fr --titre "Mon infra" --nom "Votre prénom"
infracarnet web
```

Le code à usage unique s'affiche dans le terminal, puis tout se passe comme ci-dessus. `Ctrl+C` arrête la page ; la commande et les IA marchent même quand elle est fermée.

Pour essayer l'exemple, dans un dossier à part que vous pourrez effacer :

```sh
infracarnet --dossier ~/essai-carnet init --langue fr --exemple
infracarnet --dossier ~/essai-carnet web --port 8766
```

</details>

## Brancher votre IA

| Votre assistant | Comment |
|---|---|
| Claude Code | le résumé se charge tout seul au début de chaque session, par un hook |
| Un assistant qui parle MCP | `infracarnet mcp`, avec un mode lecture seule |
| N'importe quel autre | page **Vue de l'IA**, bouton **Copier**, puis collez |

Les réglages à recopier et les **lectures autorisées** (laisser l'IA vérifier l'état d'un service, sans lui donner de commande libre) sont dans **[docs/ia.md](docs/ia.md)**.

## Premiers pas

Dans la page : **Baie**, puis **Nouvelle fiche**. Ou dans le terminal :

```sh
infracarnet modele > fiche.md          # à modifier, puis :
infracarnet ecrire-fiche mon-serveur --fichier fiche.md
echo "Installé et vérifié." | infracarnet note "Carnet installé" --fiches mon-serveur --auteur "Moi"
infracarnet tache "Essayer une restauration" --fiche mon-serveur
infracarnet contexte                   # exactement ce que votre IA recevra
```

Les câbles de la carte viennent de la ligne `liens:` d'une fiche, par exemple `liens: photos > stockage`.

<details>
<summary><b>Les commandes et les champs d'une fiche</b></summary>

#### Commandes

| Commande | Ce qu'elle fait |
|---|---|
| `contexte` | le résumé donné à l'IA |
| `fiches`, `fiche <id>` | la liste des fiches, ou une seule |
| `modele` | affiche une fiche vide à recopier |
| `ecrire-fiche <id> --fichier f.md` | crée ou remplace une fiche |
| `chercher <mots>` | cherche dans les fiches et le journal |
| `lire <id>` | affiche une note du journal en entier |
| `note "titre" --fiches a,b --auteur "..." --retour "..." --fichier f.md` | ajoute une note |
| `taches`, `tache "titre" --qui ia` | la liste des tâches, ou une nouvelle tâche pour une IA (`ia`) ou pour vous (`moi`) |
| `etat <numéro> <état>` | change une tâche : `afaire`, `encours`, `attente`, `fait` |
| `voir` | liste ou lance les lectures autorisées |
| `web`, `mot-de-passe` | ouvre la page web, change son mot de passe |
| `langue fr` | langue utilisée pour l'IA et le terminal |
| `mcp` | serveur MCP, lancé par une IA |

La liste complète avec ses options : `infracarnet --help`.

#### Champs d'une fiche

Seul `nom` est obligatoire.

| Champ | Contenu |
|---|---|
| `nom`, `zone`, `resume` | nom, groupe dans la page, résumé en une phrase |
| `ip`, `acces`, `ssh` | adresse, façon d'y accéder, accès SSH |
| `parent` | identifiant de la fiche qui l'héberge |
| `services`, `liens` | services séparés par des virgules, liens comme `mon-serveur > sauvegardes` |
| `sauvegarde` | où vont ses sauvegardes |
| `arret` | à remplir seulement si c'est éteint exprès |
| `icone`, `ordre` | [icône](docs/donnees.md#icônes), et un nombre pour trier les fiches |

Les noms anglais des commandes et des champs marchent toujours aussi.

</details>

## Sur téléphone, en clair ou en sombre

<img src="docs/telephone.png" alt="Quatre écrans de téléphone : une fiche, le journal, les tâches et la carte, en clair et en sombre" width="100%">

Le thème et la langue suivent votre appareil. Les boutons **Français** et **English** sont en bas de la couverture, ou en bas de l'accueil sur téléphone. Ce choix ne concerne que votre navigateur : l'IA et le terminal suivent [la langue du carnet](docs/donnees.md#langue).

## Au quotidien

| | Avec Docker |
|---|---|
| **Sauvegarder** | `docker compose exec -T infracarnet tar cz -C /donnees . > carnet.tgz` |
| **Mettre à jour** | `git pull`, puis `docker compose up -d --build` |
| **Changer le mot de passe** | `docker compose exec infracarnet infracarnet mot-de-passe` |

Restaurer, revenir à la version d'avant, tous les réglages et l'équivalent sans Docker : **[docs/donnees.md](docs/donnees.md)**.

### En cas de problème

| Ce que vous voyez | Quoi faire |
|---|---|
| `infracarnet: command not found` | Ajoutez `export PATH="$HOME/.local/bin:$PATH"` à la fin de `~/.bashrc` ou `~/.zshrc`, puis ouvrez un nouveau terminal. |
| Le port est déjà pris | Changez `INFRACARNET_PORT` dans `.env`, ou lancez `infracarnet web --port 8766`. |
| Le code du premier démarrage est refusé | Il change à chaque démarrage : prenez le dernier affiché par `docker compose logs`. |
| Mot de passe oublié | Choisissez-en un nouveau avec la commande `mot-de-passe` ci-dessus. |
| La connexion ne tient pas | `INFRACARNET_HTTPS=oui` demande une vraie adresse en `https`. Sans proxy HTTPS, laissez `non`. |

## Et par rapport à d'autres ?

| Si vous avez | Ce que ça change |
|---|---|
| Un fichier `CLAUDE.md` ou équivalent | Pour une ou deux machines, il suffit. Infracarnet ajoute des fiches, un journal avec retour en arrière, des tâches et une page à lire vous-même. |
| Un wiki (BookStack, Wiki.js) | Mieux pour de longs textes à plusieurs. Infracarnet vise des notes courtes qu'une IA peut lire et écrire. |
| [Homelable](https://github.com/Pouzor/homelable) | Il dessine, scanne et surveille le réseau, et a aussi un serveur MCP. Infracarnet ne surveille rien : il garde ce qui a été fait et ce qui reste à faire. |

<sub>D'après leur documentation publique, relue en janvier 2027.</sub>

## Sécurité

- La page web demande un mot de passe et n'écoute que sur votre machine par défaut.
- **Ouvrir depuis un autre appareil.** Le plus sûr est un tunnel : `ssh -L 8765:localhost:8765 ma-machine`, ou un réseau privé comme WireGuard ou Tailscale. Sinon, mettez devant un proxy en HTTPS et réglez `INFRACARNET_HTTPS=oui`. Écouter sur `0.0.0.0` sans HTTPS fait circuler votre mot de passe en clair sur le réseau. N'exposez pas la page telle quelle sur Internet : ce carnet décrit toute votre infra.
- **Pas de secret dans le carnet.** Un filtre masque ce qui ressemble à un mot de passe, un jeton ou une clé dans ce qui passe par Infracarnet. C'est un filet, pas une garantie : il peut en laisser passer, et masquer parfois un texte innocent. Un secret écrit à la main dans un fichier du carnet est masqué à l'affichage, mais il reste dans le fichier et dans l'historique Git du carnet.
- **Le mot de passe de la page** n'est jamais écrit en clair par Infracarnet, ni dans ses journaux. Le code du premier démarrage ne sert plus à rien dès que le mot de passe est choisi.
- Ce que votre IA lit part chez son fournisseur, comme le reste de votre conversation. N'écrivez dans le carnet que ce que vous accepteriez de lui dire.
- Une note peut avoir été écrite par une IA qui s'est trompée. Demandez-lui de vérifier en direct, comme le font les règles par défaut.

## Limites connues

- Une seule personne, un seul mot de passe : pas de comptes multiples, pas de connexion unique intégrée.
- Deux langues : français et anglais. Vos fiches et vos notes ne sont pas traduites, et les noms des fichiers du carnet et des outils MCP restent en français.
- Pas de Windows en direct : utilisez Docker ou WSL.
- **Essayé avec Claude Code 2.1.358 :** la connexion au serveur MCP, dans les deux modes, avec un modèle simulé.
- **Essayé dans une vraie session Claude Code** (version non relevée), avec un carnet inventé : le hook charge le résumé au démarrage, puis l'IA a lu une fiche, ajouté une note et créé une tâche avec la commande `infracarnet`.
- **Pas encore essayé :** le hook avec Docker, et le texte d'installation ci-dessus avec un assistant.

## Développer

```sh
python3 -m unittest discover -s tests
```

Python standard, aucune dépendance. À chaque envoi, GitHub relance les tests sur Linux et macOS, un démarrage Docker complet avec sauvegarde et restauration, et une recherche de secrets dans tout l'historique.

## Licence

[MIT](LICENSE) : utilisez, modifiez et partagez librement, en gardant la mention de licence. Les polices [Gabarito](infracarnet/static/OFL-gabarito.txt) et [Literata](infracarnet/static/OFL-literata.txt) sont livrées avec le projet, sous licence SIL Open Font License 1.1.
