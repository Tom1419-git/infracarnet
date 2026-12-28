"""Serveur MCP sur l'entrée et la sortie standard, pour les IA qui parlent ce protocole.

Un message JSON-RPC par ligne. Aucune dépendance.
"""
from __future__ import annotations

import json
import sys

from . import __version__, lectures
from .coeur import Erreur

VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")


def _outil(nom, description, props=None, requis=(), ecrit=False):
    return {"name": nom, "description": description,
            "inputSchema": {"type": "object", "properties": {k: {"type": "string", **v} for k, v in (props or {}).items()}, "required": list(requis), "additionalProperties": False},
            "annotations": {"readOnlyHint": not ecrit, "destructiveHint": nom == "ecrire_fiche", "openWorldHint": False}}


FICHES = {"description": "Identifiants de fiches, séparés par des virgules."}
OUTILS = [
    _outil("contexte", "Résumé de l'infra : règles, machines et services, tâches ouvertes, derniers travaux. À lire en premier."),
    _outil("fiche", "Une fiche complète, avec ses tâches et ses derniers travaux.", {"id": {"description": "Identifiant de la fiche."}}, ["id"]),
    _outil("chercher", "Cherche des mots dans les fiches et le journal.", {"mots": {}}, ["mots"]),
    _outil("lire_note", "Une note du journal en entier.", {"id": {"description": "Identifiant de la note."}}, ["id"]),
    _outil("taches", "Les tâches ouvertes."),
    _outil("voir", "Lance une lecture d'infra autorisée par le propriétaire. Sans nom : la liste des lectures possibles.",
           {"nom": {"description": "Nom exact de la lecture."}, "valeurs": {"type": "array", "items": {"type": "string"}, "description": "Valeurs des paramètres, dans l'ordre."}}),
    _outil("noter", "Ajoute au journal ce qui vient d'être fait et vérifié. Jamais de secret.",
           {"titre": {}, "texte": {}, "fiches": FICHES, "auteur": {"description": "Nom de l'IA."}, "retour": {"description": "Comment revenir en arrière."}}, ["titre", "texte"], True),
    _outil("ajouter_tache", "Ajoute une tâche.",
           {"titre": {}, "qui": {"enum": ["moi", "ia"], "description": "moi : le propriétaire. ia : une IA."}, "fiche": {}, "note": {}, "prio": {"enum": ["", "haute"]}}, ["titre"], True),
    _outil("etat_tache", "Change l'état d'une tâche.", {"no": {"type": "integer"}, "etat": {"enum": ["afaire", "encours", "attente", "fait"]}}, ["no", "etat"], True),
    _outil("ecrire_fiche", "Crée ou remplace une fiche. Lire la fiche avant : le texte donné remplace tout.",
           {"id": {}, "texte": {"description": "Texte complet : en-tête entre deux lignes ---, avec au moins nom:, puis le contenu."}}, ["id", "texte"], True),
    _outil("source_fiche", "Le texte brut d'une fiche, en-tête compris, à lire avant ecrire_fiche.", {"id": {}}, ["id"]),
]
ECRITURE = {o["name"] for o in OUTILS if not o["annotations"]["readOnlyHint"]}


def _verifier(outil, a):
    props = outil["inputSchema"]["properties"]
    if not isinstance(a, dict) or set(a) - set(props):
        raise Erreur("Paramètres inconnus. Attendus : " + (", ".join(props) or "aucun"))
    manque = [k for k in outil["inputSchema"]["required"] if k not in a]
    if manque:
        raise Erreur("Il manque : " + ", ".join(manque))
    types = {"string": str, "integer": int, "array": list}
    for k, v in a.items():
        if not isinstance(v, types[props[k]["type"]]) or isinstance(v, bool):
            raise Erreur(f"{k} n'a pas le bon type.")


def _appeler(c, nom, a):
    if nom == "contexte":
        return c.txt_contexte()
    if nom == "fiche":
        return c.txt_fiche(a["id"])
    if nom == "source_fiche":
        return c.fiche_source(a["id"])["texte"]
    if nom == "chercher":
        return c.txt_chercher(a["mots"])
    if nom == "lire_note":
        return c.txt_entree(a["id"])
    if nom == "taches":
        return c.txt_taches(c.taches(True))
    if nom == "voir":
        if not a.get("nom"):
            return lectures.txt_liste(lectures.charger(c))
        texte, code = lectures.voir(c, a["nom"], a.get("valeurs", []))
        return texte + (f"\n(code de sortie {code})" if code else "")
    if nom == "noter":
        i, ignorees = c.noter(a["titre"], a["texte"], a.get("fiches", ""), a.get("auteur") or "IA", a.get("retour", ""))
        return "Noté : " + i + (f". Fiches inconnues, ignorées : {', '.join(ignorees)}" if ignorees else "")
    if nom == "ajouter_tache":
        return f"Tâche {c.tache(**{'qui': 'ia', **a})['no']} créée"
    if nom == "etat_tache":
        t = c.tache(a["no"], etat=a["etat"])
        return f"Tâche {t['no']} : {c.etats()[t['etat']]}"
    return "Fiche enregistrée : " + c.ecrire_fiche(a["id"], a["texte"])


def traiter(c, m, lecture_seule=False):
    """Rend la réponse à un message, ou None s'il n'en faut pas."""
    if not isinstance(m, dict) or not isinstance(m.get("method"), str):
        if isinstance(m, dict) and "method" not in m and ("result" in m or "error" in m):
            return None
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Requête invalide"}}
    if "id" not in m:
        return None
    outils = [o for o in OUTILS if not (lecture_seule and o["name"] in ECRITURE)]
    p = m.get("params") if isinstance(m.get("params"), dict) else {}
    erreur = None
    if m["method"] == "initialize":
        r = {"protocolVersion": p.get("protocolVersion") if p.get("protocolVersion") in VERSIONS else VERSIONS[0],
             "capabilities": {"tools": {}}, "serverInfo": {"name": "infracarnet", "version": __version__},
             "instructions": "Mémoire de l'infra. Appeler contexte au début du travail" + ("." if lecture_seule else ", et noter à la fin ce qui a été fait et vérifié.")}
    elif m["method"] == "ping":
        r = {}
    elif m["method"] == "tools/list":
        r = {"tools": outils}
    elif m["method"] == "tools/call":
        o = next((x for x in outils if x["name"] == p.get("name")), None)
        if not o:
            erreur = {"code": -32602, "message": "Outil inconnu"}
        else:
            try:
                a = p.get("arguments") or {}
                _verifier(o, a)
                r = {"content": [{"type": "text", "text": _appeler(c, o["name"], a)}], "isError": False}
            except (Erreur, OSError) as e:
                r = {"content": [{"type": "text", "text": "Erreur : " + str(e)}], "isError": True}
    else:
        erreur = {"code": -32601, "message": "Méthode inconnue"}
    return {"jsonrpc": "2.0", "id": m["id"], **({"error": erreur} if erreur else {"result": r})}


def servir(c, lecture_seule=False):
    for ligne in sys.stdin.buffer:
        if not ligne.strip():
            continue
        try:
            rep = traiter(c, json.loads(ligne), lecture_seule)
        except ValueError:
            rep = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "JSON invalide"}}
        except Exception as e:  # une panne imprévue ne doit pas couper la session de l'IA
            print(f"infracarnet mcp : {type(e).__name__}: {e}", file=sys.stderr)
            rep = {"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": "Erreur interne"}}
        if rep is not None:
            sys.stdout.write(json.dumps(rep, ensure_ascii=True) + "\n")
            sys.stdout.flush()
