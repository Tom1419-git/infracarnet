"""`infracarnet voir` : des lectures d'infra choisies par le propriétaire, dans lectures.json.

Liste fermée : une IA choisit un nom dans la liste, jamais une commande. Pas de shell ici, et
les paramètres n'acceptent que des noms simples ou des nombres, sans espace, sans symbole de
shell et sans tiret au début.
"""
from __future__ import annotations

import json
import os
import re
import subprocess

from .coeur import Erreur
from .masque import masquer

NOM = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.@-]{0,80}")
NOMBRE = re.compile(r"[1-9]\d{0,2}")
_TROU = re.compile(r"\{([a-z]+)\}")


def _verifier(nom, d):
    """Refuse une définition ambiguë plutôt que de deviner."""
    if not isinstance(d, dict) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", nom):
        raise Erreur(f"lectures.json : « {nom} » est mal défini.")
    cmd, par = d.get("commande"), d.get("parametres", {})
    if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) and x for x in cmd):
        raise Erreur(f"lectures.json, « {nom} » : commande doit être une liste de textes, par exemple [\"df\", \"-h\"].")
    if not isinstance(par, dict):
        raise Erreur(f"lectures.json, « {nom} » : parametres est mal défini.")
    for k, v in par.items():
        if v not in ("nom", "nombre") and not (isinstance(v, list) and v and all(isinstance(x, str) and NOM.fullmatch(x) for x in v)):
            raise Erreur(f"lectures.json, « {nom} » : le paramètre {k} vaut \"nom\", \"nombre\" ou une liste de noms simples.")
    if _TROU.search(cmd[0]):
        raise Erreur(f"lectures.json, « {nom} » : le programme lancé ne peut pas être un paramètre.")
    if {t for x in cmd for t in _TROU.findall(x)} != set(par):
        raise Erreur(f"lectures.json, « {nom} » : les {{trous}} de la commande et les parametres ne correspondent pas.")
    return {"titre": str(d.get("titre") or nom), "commande": cmd, "parametres": par}


def charger(carnet):
    p = carnet.exiger().dir / "lectures.json"
    try:
        brut = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except ValueError as e:
        raise Erreur(f"lectures.json n'est pas un JSON valide ({e}).") from e
    if not isinstance(brut, dict):
        raise Erreur("lectures.json n'a pas la forme attendue.")
    return {n: _verifier(n, d) for n, d in brut.items()}


def txt_liste(L):
    if not L:
        return "Aucune lecture autorisée. Pour en ajouter : fichier lectures.json, voir le README."
    return masquer("\n".join(f"- {n}{''.join(f' <{p}>' for p in d['parametres'])} : {d['titre']}" for n, d in L.items()))


def voir(carnet, nom, valeurs=(), delai=30):
    """Lance une lecture de la liste. Rend (texte, code de sortie)."""
    L = charger(carnet)
    if nom not in L:
        raise Erreur("Lecture non prévue. Lectures autorisées :\n" + txt_liste(L))
    d, valeurs = L[nom], [str(v) for v in valeurs]
    if len(valeurs) != len(d["parametres"]):
        raise Erreur(f"Usage : infracarnet voir {nom}" + "".join(f" <{p}>" for p in d["parametres"]))
    v = {}
    for (k, genre), x in zip(d["parametres"].items(), valeurs):
        ok = x in genre if isinstance(genre, list) else (NOMBRE if genre == "nombre" else NOM).fullmatch(x)
        if not ok:
            attendu = ", ".join(genre) if isinstance(genre, list) else "un nombre de 1 à 999" if genre == "nombre" else "un nom simple"
            raise Erreur(f"Valeur refusée pour {k} : attendu {attendu}.")
        v[k] = x
    cmd = [_TROU.sub(lambda m: v[m.group(1)], x) for x in d["commande"]]
    env = {k: v for k, v in os.environ.items() if k != "INFRACARNET_MOT_DE_PASSE"}
    try:
        r = subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=delai)
    except FileNotFoundError as e:
        raise Erreur(f"Programme introuvable : {cmd[0]}") from e
    except PermissionError as e:
        raise Erreur(f"Programme non autorisé : {cmd[0]}") from e
    except subprocess.TimeoutExpired as e:
        raise Erreur(f"Pas de réponse après {delai} secondes.") from e
    return masquer(r.stdout[-60_000:]), r.returncode
