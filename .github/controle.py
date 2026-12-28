"""Cherche des données personnelles dans tout l'historique. Aucun vrai nom ici : seulement des formes.

Refusé : adresse e-mail réelle, adresse IP publique, dossier personnel, texte caché dans une image PNG,
adresse e-mail d'auteur non masquée, IA en co-auteur.
"""
import ipaddress
import re
import subprocess
import sys

MAIL = re.compile(rb"[\w.+-]+@([\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,})")
MAIL_OK = re.compile(rb"(?:.*\.)?(?:example\.(?:org|com|net)|exemple\.org|users\.noreply\.github\.com|invalid)")
IP = re.compile(rb"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
PERSO = re.compile(rb"(?:/home/|/Users/|C:\\Users\\)(?!<|\$|\{|moi\b|user\b|me\b)[\w.-]+")
DOC = [ipaddress.ip_network(x) for x in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
PNG = {b"IHDR", b"PLTE", b"IDAT", b"IEND", b"tRNS", b"sRGB", b"gAMA", b"pHYs"}


def git(*a, entree=None):
    return subprocess.run(["git", *a], input=entree, stdout=subprocess.PIPE, check=True).stdout


def ip_reelle(x):
    try:
        i = ipaddress.ip_address(x.decode())
    except ValueError:
        return False
    return not (i.is_loopback or i.is_unspecified or any(i in r for r in DOC))


def png(b):
    p, out = 8, []
    while p + 8 <= len(b):
        genre = b[p + 4:p + 8]
        if genre not in PNG:
            out.append("bloc " + genre.decode("latin1"))
        p += 12 + int.from_bytes(b[p:p + 4], "big")
    return out


def examiner(b):
    if b.startswith(b"\x89PNG"):
        return png(b)
    out = ["adresse e-mail"] * any(not MAIL_OK.fullmatch(m.group(1)) for m in MAIL.finditer(b))
    out += ["adresse IP"] * any(ip_reelle(m.group()) for m in IP.finditer(b))
    return out + ["dossier personnel"] * bool(PERSO.search(b))


def principal():
    trouve, vus = set(), 0
    for ligne in git("rev-list", "--objects", "--all").decode().splitlines():
        objet, _, nom = ligne.partition(" ")
        if nom and git("cat-file", "-t", objet).strip() == b"blob":
            vus += 1
            trouve |= {f"{nom} ({objet[:8]}) : {x}" for x in examiner(git("cat-file", "blob", objet))}
    for c in git("log", "--all", "--format=%h%x00%ae%x00%ce%x00%B%x01").decode().split("\x01")[:-1]:
        h, auteur, valideur, message = c.strip("\n").split("\x00")
        if not all("noreply" in x for x in (auteur, valideur)):
            trouve.add(f"{h} : adresse d'auteur visible, utiliser l'adresse noreply de GitHub")
        trouve |= {f"{h} : message, {x}" for x in examiner(re.sub(r"(?im)^co-authored-by:.*noreply.*$", "", message).encode())}
        if re.search(r"(?im)^co-authored-by:.*(?:claude|anthropic|copilot|openai|gpt|gemini)|generated with", message):
            trouve.add(f"{h} : signature d'une IA")
    print("\n".join(sorted(trouve)) or f"Rien de personnel : {vus} fichiers contrôlés dans tout l'historique.")
    return bool(trouve)


if __name__ == "__main__":
    sys.exit(principal())
