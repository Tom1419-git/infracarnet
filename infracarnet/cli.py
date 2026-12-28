"""La commande `infracarnet`."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .coeur import Carnet, Erreur
from .langue import LANGUES, N, T, choisir, du_systeme, langue, lire, parler
from .masque import masquer

MODELE = N("""---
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
""")


def _texte(a):
    """Le texte vient de --fichier, ou de l'entrée standard si quelque chose y est envoyé."""
    if getattr(a, "fichier", None):
        try:
            return Path(a.fichier).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            raise Erreur(T("Impossible de lire {ou} : {e}", ou=a.fichier, e=e)) from e
    return "" if sys.stdin is None or sys.stdin.isatty() else sys.stdin.read()


# Chaque commande a un nom français et un nom anglais. Les deux marchent toujours, quelle que soit la langue.
OUI = ("oui", "yes", "1", "true")
COMMANDES = {"contexte": "context", "fiches": "sheets", "fiche": "sheet", "modele": "template", "ecrire-fiche": "write-sheet", "chercher": "search", "lire": "read",
             "taches": "tasks", "tache": "task", "etat": "state", "voir": "look", "langue": "language", "mot-de-passe": "password"}
VALEURS = {"me": "moi", "ai": "ia", "high": "haute", "todo": "afaire", "doing": "encours", "waiting": "attente", "done": "fait"}
# Les textes d'argparse, qui n'existent qu'en anglais dans Python.
ARGPARSE = {
    "usage: ": "usage : ", "positional arguments": "arguments", "options": "options", "optional arguments": "options",
    "show this help message and exit": "afficher cette aide",
    "%(prog)s: error: %(message)s\n": "Erreur : %(message)s\n", "the following arguments are required: %s": "il manque : %s", "unrecognized arguments: %s": "arguments inconnus : %s",
    "argument %(argument_name)s: %(message)s": "%(argument_name)s : %(message)s", "expected one argument": "une valeur est attendue",
    "invalid choice: %(value)r (choose from %(choices)s)": "%(value)r n'existe pas (au choix : %(choices)s)", "invalid %(type)s value: %(value)r": "valeur incorrecte : %(value)r",
}
argparse._ = lambda s: ARGPARSE.get(s, s) if langue() == "fr" else s


def _noms(francais, anglais):
    return (francais, anglais) if langue() == "fr" else (anglais, francais)


def _valeur(*permises):
    """Une valeur à choisir dans une liste, en français ou en anglais. Le carnet garde toujours la valeur française."""
    noms = permises if langue() == "fr" else [k for k, v in VALEURS.items() if v in permises]

    def lire_valeur(v):
        v = VALEURS.get(v, v)
        if v and v not in permises:
            raise argparse.ArgumentTypeError(T("au choix : {liste}", liste=", ".join(noms)))
        return v
    return {"type": lire_valeur, "metavar": "{" + ",".join(noms) + "}"}


def _parseur():
    p = argparse.ArgumentParser(prog="infracarnet", description=T("Une mémoire d'infra pour les IA : fiches, journal et tâches, en fichiers texte."))
    p.add_argument(*_noms("--dossier", "--folder"), dest="dossier", metavar=T("DOSSIER"), help=T("dossier du carnet (sinon INFRACARNET_DIR, sinon ~/.infracarnet)"))
    p.add_argument(*_noms("--langue", "--language"), dest="langue", choices=LANGUES, help=T("langue de cette commande : fr ou en"))
    p.add_argument("--version", action="version", version=__version__, help=T("afficher la version"))
    s = p.add_subparsers(dest="commande", metavar=T("commande"), required=True)

    def cmd(nom, aide):
        noms = _noms(nom, COMMANDES[nom]) if nom in COMMANDES else (nom,)
        x = s.add_parser(noms[0], aliases=noms[1:], help=aide, description=aide)
        x.set_defaults(c=nom)
        return x

    def fichier(x):
        x.add_argument(*_noms("--fichier", "--file"), dest="fichier", metavar=T("FICHIER"), help=T("fichier texte à lire"))

    x = cmd("init", T("créer un carnet"))
    x.add_argument(*_noms("--titre", "--title"), dest="titre", metavar=T("TITRE"), default="", help=T("nom de votre infra"))
    x.add_argument(*_noms("--nom", "--name"), dest="nom", metavar=T("NOM"), default="", help=T("votre prénom, affiché dans les tâches"))
    x.add_argument(*_noms("--exemple", "--example"), dest="exemple", action="store_true", help=T("remplir avec une infra inventée, pour découvrir"))
    x.add_argument(*_noms("--langue", "--language"), dest="langue", choices=LANGUES, default=argparse.SUPPRESS, help=T("langue du carnet : fr ou en"))
    x = cmd("contexte", T("résumé court à donner à une IA au début d'un travail"))
    x.add_argument("fiche", nargs="?", metavar=T("fiche"))
    cmd("fiches", T("liste des fiches"))
    cmd("fiche", T("une fiche, ses tâches et son historique")).add_argument("id")
    cmd("modele", T("modèle de fiche à recopier"))
    x = cmd("ecrire-fiche", T("créer ou remplacer une fiche (texte par --fichier ou entrée standard)"))
    x.add_argument("id")
    fichier(x)
    cmd("chercher", T("chercher dans les fiches et le journal")).add_argument("mots", nargs="+", metavar=T("mots"))
    cmd("lire", T("une note du journal en entier")).add_argument("id")
    x = cmd("note", T("ajouter une note au journal (texte par --fichier ou entrée standard)"))
    x.add_argument("titre", nargs="+", metavar=T("titre"))
    x.add_argument(*_noms("--fiches", "--sheets"), dest="fiches", metavar=T("FICHES"), default="", help=T("fiches concernées, séparées par des virgules"))
    x.add_argument(*_noms("--auteur", "--author"), dest="auteur", metavar=T("AUTEUR"), default="", help=T("qui a fait le travail"))
    x.add_argument(*_noms("--retour", "--undo"), dest="retour", metavar=T("RETOUR"), default="", help=T("comment revenir en arrière"))
    fichier(x)
    cmd("taches", T("tâches ouvertes")).add_argument(*_noms("--toutes", "--all"), dest="toutes", action="store_true", help=T("avec les tâches faites"))
    x = cmd("tache", T("ajouter une tâche"))
    x.add_argument("titre", nargs="+", metavar=T("titre"))
    x.add_argument(*_noms("--qui", "--who"), dest="qui", default="moi", help=T("pour qui"), **_valeur("moi", "ia"))
    x.add_argument(*_noms("--fiche", "--sheet"), dest="fiche", metavar=T("FICHE"), default="", help=T("fiche concernée"))
    x.add_argument("--note", default="", help=T("détail de la tâche"))
    x.add_argument("--prio", default="", help=T("priorité"), **_valeur("haute"))
    x = cmd("etat", T("changer l'état d'une tâche"))
    x.add_argument("no", metavar=T("no"))
    x.add_argument("etat", **_valeur("afaire", "encours", "attente", "fait"))
    x = cmd("voir", T("lancer une lecture autorisée de lectures.json (sans rien : la liste)"))
    x.add_argument("nom", nargs="?", metavar=T("nom"))
    x.add_argument("valeurs", nargs="*", metavar=T("valeurs"))
    x = cmd("web", T("ouvrir la page web"))
    x.add_argument(*_noms("--adresse", "--address"), dest="adresse", metavar=T("ADRESSE"), default=os.environ.get("INFRACARNET_ADRESSE", "127.0.0.1"))
    x.add_argument("--port", type=int, default=os.environ.get("INFRACARNET_PORT", "8765"))
    x.add_argument("--init", action="store_true", help=T("créer le carnet s'il n'existe pas encore"))
    cmd("langue", T("langue du carnet, celle des IA et du terminal (sans rien : l'afficher)")).add_argument("choix", nargs="?", choices=LANGUES)
    cmd("mot-de-passe", T("choisir un nouveau mot de passe pour la page web"))
    x = cmd("mcp", T("serveur MCP, lancé par une IA"))
    x.add_argument(*_noms("--lecture-seule", "--read-only"), dest="lecture_seule", action="store_true", help=T("ne propose aucun outil d'écriture"))
    return p


def executer(a, c):
    if a.c == "init":
        c.creer(a.titre, a.nom, a.exemple)
        print(T("Carnet créé dans {ou}", ou=c.dir) + "\n" + T("Page web : {url}", url="infracarnet web"))
    elif a.c == "modele":
        print(T(MODELE), end="")
    elif a.c == "web":
        from . import web
        if a.init and not c.existe():
            c.creer(os.environ.get("INFRACARNET_TITRE", ""), os.environ.get("INFRACARNET_NOM", ""),
                    os.environ.get("INFRACARNET_EXEMPLE", "").lower() in OUI)
        web.servir(c.exiger(), a.adresse, a.port)
    elif a.c == "mot-de-passe":
        import getpass
        from . import web
        c.exiger()
        if sys.stdin.isatty():
            m = getpass.getpass(T("Nouveau mot de passe : "))
            if m != getpass.getpass(T("Encore une fois : ")):
                raise Erreur(T("Les deux ne sont pas identiques. Rien n'a été changé."))
        else:
            m = sys.stdin.readline().rstrip("\r\n")
        web.Acces(c).choisir(m)
        print(T("Mot de passe enregistré. Il faudra se reconnecter."))
    elif a.c == "langue":
        if not a.choix:
            print(c.exiger().langue())
        else:
            regles = c.changer_langue(a.choix)
            with parler(a.choix):
                print(T("Langue du carnet : français."))
                if not regles:
                    print(T("Vos règles, dans regles.md, restent telles que vous les avez écrites."))
    elif a.c == "mcp":
        from . import mcp
        mcp.servir(c.exiger(), a.lecture_seule or os.environ.get("INFRACARNET_LECTURE_SEULE", "").lower() in OUI)
    elif a.c == "contexte":
        c.exiger()
        print(c.txt_fiche(a.fiche) if a.fiche else c.txt_contexte())
    elif a.c == "fiches":
        print("\n".join("- " + f["id"] + T(" : ") + f["nom"] for f in c.fiches()) or T("Aucune fiche. Pour commencer : infracarnet modele"))
    elif a.c == "fiche":
        print(c.txt_fiche(a.id))
    elif a.c == "ecrire-fiche":
        print(T("Fiche enregistrée : {i}", i=c.ecrire_fiche(a.id, _texte(a))))
    elif a.c == "chercher":
        print(c.txt_chercher(" ".join(a.mots)))
    elif a.c == "lire":
        print(c.txt_entree(a.id))
    elif a.c == "note":
        i, ignorees = c.noter(" ".join(a.titre), _texte(a), a.fiches, a.auteur, a.retour)
        print(T("Noté : {i}", i=i) + ("\n" + T("Fiches inconnues, ignorées : {liste}", liste=", ".join(ignorees)) if ignorees else ""))
    elif a.c == "taches":
        print(c.txt_taches(c.taches(ouvertes=not a.toutes)))
    elif a.c == "tache":
        t = c.tache(titre=" ".join(a.titre), qui=a.qui, fiche=a.fiche, note=a.note, prio=a.prio)
        print(T("Tâche {no} créée", no=t["no"]))
    elif a.c == "etat":
        t = c.tache(a.no, etat=a.etat)
        print(T("Tâche {no} : {etat}", no=t["no"], etat=c.etats()[t["etat"]]))
    elif a.c == "voir":
        from . import lectures
        if not a.nom:
            print(lectures.txt_liste(lectures.charger(c)))
        else:
            texte, code = lectures.voir(c, a.nom, a.valeurs)
            print(texte)
            return code
    return 0


def _langue(argv):
    """L'option, puis le réglage du carnet, puis la langue du terminal."""
    q = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    q.add_argument("--langue", "--language", dest="langue", nargs="?")
    q.add_argument("--dossier", "--folder", dest="dossier", nargs="?")
    a, _ = q.parse_known_args(argv)
    if a.langue in LANGUES:
        return a.langue
    systeme = du_systeme() or "fr"
    choisir(systeme)
    c = Carnet(a.dossier)
    return c.langue() if c.existe() else lire(os.environ.get("INFRACARNET_LANGUE")) or systeme


def lancer(argv=None):
    try:
        choisir(_langue(argv))
    except (Erreur, OSError):
        pass  # réglage illisible : la commande le dira elle-même, dans la langue du terminal
    a = _parseur().parse_args(argv)
    try:
        code = executer(a, Carnet(a.dossier))
        sys.stdout.flush()
        sys.exit(code)
    except Erreur as e:
        sys.exit(masquer(T("Erreur : {e}", e=e)))
    except PermissionError as e:
        sys.exit(T("Erreur : pas le droit d'accéder à {ou}", ou=e.filename))
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
