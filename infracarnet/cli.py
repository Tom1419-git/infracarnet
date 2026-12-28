"""La commande `infracarnet`."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .coeur import Carnet, Erreur
from .masque import masquer

MODELE = """---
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
"""


def _texte(a):
    """Le texte vient de --fichier, ou de l'entrée standard si quelque chose y est envoyé."""
    if getattr(a, "fichier", None):
        try:
            return Path(a.fichier).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            raise Erreur(f"Impossible de lire {a.fichier} : {e}") from e
    return "" if sys.stdin is None or sys.stdin.isatty() else sys.stdin.read()


def _parseur():
    p = argparse.ArgumentParser(prog="infracarnet", description="Une mémoire d'infra pour les IA : fiches, journal et tâches, en fichiers texte.")
    p.add_argument("--dossier", help="dossier du carnet (sinon INFRACARNET_DIR, sinon ~/.infracarnet)")
    p.add_argument("--version", action="version", version=__version__)
    s = p.add_subparsers(dest="c", metavar="commande", required=True)

    def cmd(nom, aide):
        return s.add_parser(nom, help=aide, description=aide)

    x = cmd("init", "créer un carnet")
    x.add_argument("--titre", default="", help="nom de votre infra")
    x.add_argument("--nom", default="", help="votre prénom, affiché dans les tâches")
    x.add_argument("--exemple", action="store_true", help="remplir avec une infra inventée, pour découvrir")
    x = cmd("contexte", "résumé court à donner à une IA au début d'un travail")
    x.add_argument("fiche", nargs="?")
    cmd("fiches", "liste des fiches")
    cmd("fiche", "une fiche, ses tâches et son historique").add_argument("id")
    cmd("modele", "modèle de fiche à recopier")
    x = cmd("ecrire-fiche", "créer ou remplacer une fiche (texte par --fichier ou entrée standard)")
    x.add_argument("id")
    x.add_argument("--fichier")
    cmd("chercher", "chercher dans les fiches et le journal").add_argument("mots", nargs="+")
    cmd("lire", "une note du journal en entier").add_argument("id")
    x = cmd("note", "ajouter une note au journal (texte par --fichier ou entrée standard)")
    x.add_argument("titre", nargs="+")
    x.add_argument("--fiches", default="", help="fiches concernées, séparées par des virgules")
    x.add_argument("--auteur", default="IA")
    x.add_argument("--retour", default="", help="comment revenir en arrière")
    x.add_argument("--fichier")
    cmd("taches", "tâches ouvertes").add_argument("--toutes", action="store_true")
    x = cmd("tache", "ajouter une tâche")
    x.add_argument("titre", nargs="+")
    x.add_argument("--qui", choices=("moi", "ia"), default="moi")
    x.add_argument("--fiche", default="")
    x.add_argument("--note", default="")
    x.add_argument("--prio", choices=("haute",), default="")
    x = cmd("etat", "changer l'état d'une tâche")
    x.add_argument("no")
    x.add_argument("etat", choices=("afaire", "encours", "attente", "fait"))
    x = cmd("voir", "lancer une lecture autorisée de lectures.json (sans rien : la liste)")
    x.add_argument("nom", nargs="?")
    x.add_argument("valeurs", nargs="*")
    x = cmd("web", "ouvrir la page web")
    x.add_argument("--adresse", default=os.environ.get("INFRACARNET_ADRESSE", "127.0.0.1"))
    x.add_argument("--port", type=int, default=os.environ.get("INFRACARNET_PORT", "8765"))
    x.add_argument("--init", action="store_true", help="créer le carnet s'il n'existe pas encore")
    cmd("mot-de-passe", "choisir un nouveau mot de passe pour la page web")
    x = cmd("mcp", "serveur MCP, lancé par une IA")
    x.add_argument("--lecture-seule", action="store_true", help="ne propose aucun outil d'écriture")
    return p


def executer(a, c):
    if a.c == "init":
        c.creer(a.titre, a.nom, a.exemple)
        print(f"Carnet créé dans {c.dir}\nPage web : infracarnet web")
    elif a.c == "modele":
        print(MODELE, end="")
    elif a.c == "web":
        from . import web
        if a.init and not c.existe():
            c.creer(os.environ.get("INFRACARNET_TITRE", ""), os.environ.get("INFRACARNET_NOM", ""),
                    os.environ.get("INFRACARNET_EXEMPLE", "").lower() in ("oui", "1", "true"))
        web.servir(c.exiger(), a.adresse, a.port)
    elif a.c == "mot-de-passe":
        import getpass
        from . import web
        c.exiger()
        if sys.stdin.isatty():
            m = getpass.getpass("Nouveau mot de passe : ")
            if m != getpass.getpass("Encore une fois : "):
                raise Erreur("Les deux ne sont pas identiques. Rien n'a été changé.")
        else:
            m = sys.stdin.readline().rstrip("\r\n")
        web.Acces(c).choisir(m)
        print("Mot de passe enregistré. Il faudra se reconnecter.")
    elif a.c == "mcp":
        from . import mcp
        mcp.servir(c.exiger(), a.lecture_seule or os.environ.get("INFRACARNET_LECTURE_SEULE", "").lower() in ("oui", "1", "true"))
    elif a.c == "contexte":
        c.exiger()
        print(c.txt_fiche(a.fiche) if a.fiche else c.txt_contexte())
    elif a.c == "fiches":
        print("\n".join(f"- {f['id']} : {f['nom']}" for f in c.fiches()) or "Aucune fiche. Pour commencer : infracarnet modele")
    elif a.c == "fiche":
        print(c.txt_fiche(a.id))
    elif a.c == "ecrire-fiche":
        print("Fiche enregistrée : " + c.ecrire_fiche(a.id, _texte(a)))
    elif a.c == "chercher":
        print(c.txt_chercher(" ".join(a.mots)))
    elif a.c == "lire":
        print(c.txt_entree(a.id))
    elif a.c == "note":
        i, ignorees = c.noter(" ".join(a.titre), _texte(a), a.fiches, a.auteur, a.retour)
        print("Noté : " + i + (f"\nFiches inconnues, ignorées : {', '.join(ignorees)}" if ignorees else ""))
    elif a.c == "taches":
        print(c.txt_taches(c.taches(ouvertes=not a.toutes)))
    elif a.c == "tache":
        t = c.tache(titre=" ".join(a.titre), qui=a.qui, fiche=a.fiche, note=a.note, prio=a.prio)
        print(f"Tâche {t['no']} créée")
    elif a.c == "etat":
        t = c.tache(a.no, etat=a.etat)
        print(f"Tâche {t['no']} : {c.etats()[t['etat']]}")
    elif a.c == "voir":
        from . import lectures
        if not a.nom:
            print(lectures.txt_liste(lectures.charger(c)))
        else:
            texte, code = lectures.voir(c, a.nom, a.valeurs)
            print(texte)
            return code
    return 0


def lancer(argv=None):
    a = _parseur().parse_args(argv)
    try:
        code = executer(a, Carnet(a.dossier))
        sys.stdout.flush()
        sys.exit(code)
    except Erreur as e:
        sys.exit(masquer("Erreur : " + str(e)))
    except PermissionError as e:
        sys.exit(f"Erreur : pas le droit d'accéder à {e.filename}")
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
