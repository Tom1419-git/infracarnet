"""La page web : un petit serveur, une seule personne, un mot de passe."""
from __future__ import annotations

import contextlib
import hashlib
import hmac
import json
import os
import secrets
import sys
import threading
import time
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from .coeur import Erreur, trace
from .langue import T, choisir, lire, parler
from .masque import masquer

STATIQUE = Path(__file__).parent / "static"
PAGES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/en.js": ("en.js", "text/javascript"), "/style.css": ("style.css", "text/css"), "/icone.svg": ("icone.svg", "image/svg+xml"),
         "/icone-180.png": ("icone-180.png", "image/png"), "/spirale.svg": ("spirale.svg", "image/svg+xml"), "/spirale-h.svg": ("spirale-h.svg", "image/svg+xml"),
         "/gabarito.woff2": ("gabarito.woff2", "font/woff2"), "/literata.woff2": ("literata.woff2", "font/woff2")}
OUI = ("oui", "yes", "1", "true")
DUREE = 30 * 86400
TAILLE = 500_000
ENTETES = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store",
}


class Acces:
    """Mot de passe et sessions. Le mot de passe n'est jamais gardé en clair par le carnet."""

    def __init__(self, carnet):
        self.c, self.p = carnet, carnet.dir / ".acces.json"
        self.impose = os.environ.get("INFRACARNET_MOT_DE_PASSE", "")
        self.sessions, self.echecs, self._fil = {}, [], threading.Lock()
        self.code = secrets.token_hex(4)  # en mémoire seulement, inutile dès que le mot de passe est choisi

    @staticmethod
    def _hacher(m, sel):
        return hashlib.scrypt(m.encode(), salt=sel, n=2 ** 14, r=8, p=1).hex()

    def choisir(self, m):
        if self.impose:
            raise Erreur(T("Le mot de passe est fixé par INFRACARNET_MOT_DE_PASSE : changez-le à cet endroit."))
        if len(m) < 10:
            raise Erreur(T("Il faut au moins 10 caractères."))
        sel = secrets.token_bytes(16)
        self.c._ecrire(self.p, json.dumps({"sel": sel.hex(), "hache": self._hacher(m, sel)}) + "\n")

    def nouveau(self):
        """Vrai tant que personne n'a choisi le mot de passe."""
        return not self.impose and not self.p.exists()

    def premier(self, code, m):
        """Choix du premier mot de passe dans la page. Le code prouve qu'on a accès à la machine. Rend comme `entrer`."""
        with self._fil:
            if not self.nouveau():
                raise Erreur(T("Le mot de passe est déjà choisi. Rechargez la page pour vous connecter."))
            if self._trop():
                return False
            if not hmac.compare_digest("".join(code.split()).lower().encode(), self.code.encode()):
                self.echecs.append(time.monotonic())
                return None
            self.choisir(m)
        return self.entrer(m)

    def _trop(self):
        mnt = time.monotonic()
        self.echecs = [t for t in self.echecs if mnt - t < 60]
        return len(self.echecs) >= 10

    def _empreinte(self):
        """Change quand le mot de passe change : les anciennes sessions tombent."""
        return self.impose or self.p.read_text(encoding="utf-8")

    def entrer(self, m):
        """Rend un jeton de session, None si le mot de passe est faux, False s'il y a eu trop d'essais."""
        with self._fil:
            if self._trop():
                return False
            if self.nouveau():
                raise Erreur(T("Aucun mot de passe n'est encore choisi. Rechargez la page."))
            mnt = time.monotonic()
            if self.impose:
                bon = hmac.compare_digest(m.encode(), self.impose.encode())
            else:
                d = json.loads(self.p.read_text(encoding="utf-8"))
                bon = hmac.compare_digest(self._hacher(m, bytes.fromhex(d["sel"])), d["hache"])
            if not bon:
                self.echecs.append(mnt)
                return None
            self.sessions = {k: v for k, v in self.sessions.items() if v[0] > mnt}
            jeton = secrets.token_urlsafe(32)
            self.sessions[jeton] = (mnt + DUREE, self._empreinte())
            return jeton

    def valide(self, jeton):
        s = self.sessions.get(jeton or "")
        return bool(s and s[0] > time.monotonic() and not self.nouveau() and s[1] == self._empreinte())

    def sortir(self, jeton):
        self.sessions.pop(jeton, None)


class Page(BaseHTTPRequestHandler):
    server_version, sys_version, protocol_version = "infracarnet", "", "HTTP/1.1"
    timeout = 30
    carnet = acces = None

    def log_message(self, *a):
        pass

    # ------------------------------------------------------------ réponses
    def _rendre(self, code, corps, genre="application/json", plus=()):
        if not isinstance(corps, bytes):
            corps = json.dumps(corps, ensure_ascii=False).encode()
        self.send_response(code)
        for k, v in [("Content-Type", genre if genre in ("image/png", "font/woff2") else genre + "; charset=utf-8"), ("Content-Length", str(len(corps))), *{**ENTETES, **dict(plus)}.items()]:
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corps)

    def _erreur(self, code, texte):
        self.close_connection = True
        self._rendre(code, {"erreur": masquer(texte)}, plus=[("Connection", "close")])

    def _jeton(self):
        try:
            c = SimpleCookie(self.headers.get("Cookie", "")).get("infracarnet")
        except CookieError:
            return ""
        return c.value if c else ""

    def _cookie(self, jeton, duree):
        https = os.environ.get("INFRACARNET_HTTPS", "").lower() in OUI
        return ("Set-Cookie", f"infracarnet={jeton}; Path=/; HttpOnly; SameSite=Strict; Max-Age={duree}" + ("; Secure" if https else ""))

    def _langue(self):
        """La page envoie son choix ici. Sans préférence connue : la langue du carnet."""
        return next((x for x in map(lire, self.headers.get("Accept-Language", "").split(",")) if x), None) or self.carnet.langue()

    def _proteger(self, f):
        try:
            choisir(self._langue())
            f()
        except Erreur as e:
            self._erreur(400, str(e))
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self.close_connection = True
        except Exception as e:
            trace("web", e)
            with contextlib.suppress(OSError):
                self._erreur(500, T("Erreur du serveur. Le détail est dans son journal."))

    def do_GET(self):
        self._proteger(self._get)

    do_HEAD = do_GET

    def do_POST(self):
        self._proteger(self._post)

    # ------------------------------------------------------------- lecture
    def _get(self):
        u = urlsplit(self.path)
        q = dict(parse_qsl(u.query))
        if u.path in PAGES:
            nom, genre = PAGES[u.path]
            return self._rendre(200, (STATIQUE / nom).read_bytes(), genre, [("Cache-Control", "max-age=604800")] if genre == "font/woff2" else ())
        if u.path == "/sante":
            return self._rendre(200, {"ok": True})
        if u.path == "/api/etat":
            return self._rendre(200, {"nouveau": self.acces.nouveau()})
        if not self.acces.valide(self._jeton()):
            return self._erreur(401, T("Connexion nécessaire."))
        c = self.carnet
        if u.path == "/api/resume":
            return self._rendre(200, c.resume())
        if u.path == "/api/journal":
            debut = q.get("debut", "0")
            return self._rendre(200, c.journal(q.get("q", ""), q.get("fiche", ""), int(debut) if debut.isdecimal() and len(debut) < 8 else 0))
        if u.path == "/api/note":
            return self._rendre(200, c.entree(q.get("id", "")))
        if u.path == "/api/fiche":
            return self._rendre(200, c.fiche_source(q.get("id", "")))
        if u.path == "/api/contexte":
            with parler(c.langue()):  # exactement ce que lit l'IA, quelle que soit la langue de la page
                return self._rendre(200, {"texte": c.txt_contexte()})
        self._erreur(404, T("Introuvable."))

    # ------------------------------------------------------------ écriture
    def _post(self):
        # Un autre site ne peut pas envoyer cet en-tête sans l'accord du navigateur : protège des envois à votre insu.
        if self.headers.get("X-Infracarnet") != "1":
            return self._erreur(403, T("Demande refusée."))
        n = self.headers.get("Content-Length", "")
        if not n.isdecimal() or len(n) > 9 or int(n) > TAILLE:
            # Tout lire avant de répondre, dans une limite raisonnable : sinon le navigateur perd le message d'erreur.
            reste = min(int(n), 20 * TAILLE) if n.isdecimal() and len(n) <= 9 else 0
            while reste > 0:
                lu = len(self.rfile.read(min(reste, 65536)))
                reste = reste - lu if lu else 0
            return self._erreur(413, T("Texte trop long."))
        try:
            d = json.loads(self.rfile.read(int(n)) or b"{}")
        except ValueError:
            return self._erreur(400, T("Demande illisible."))
        if not isinstance(d, dict) or not all(isinstance(v, (str, int, type(None))) for v in d.values()):
            return self._erreur(400, T("Demande illisible."))
        c = self.carnet
        if self.path in ("/api/connexion", "/api/premier"):
            m, premier = str(d.get("mot_de_passe") or ""), self.path == "/api/premier"
            if len(m) > 500:
                return self._erreur(400, T("Mot de passe trop long."))
            j = self.acces.premier(str(d.get("code") or ""), m) if premier else self.acces.entrer(m)
            if j is False:
                return self._erreur(429, T("Trop d'essais. Attendez une minute."))
            if j is None:
                return self._erreur(401, T("Code incorrect.") if premier else T("Mot de passe incorrect."))
            return self._rendre(200, {"ok": True}, plus=[self._cookie(j, DUREE)])
        if not self.acces.valide(self._jeton()):
            return self._erreur(401, T("Connexion nécessaire."))
        if self.path == "/api/deconnexion":
            self.acces.sortir(self._jeton())
            return self._rendre(200, {"ok": True}, plus=[self._cookie("", 0)])
        if self.path == "/api/note":
            i, _ = c.noter(d.get("titre"), d.get("corps"), d.get("fiches"), c.config()["proprietaire"], d.get("retour") or "")
            return self._rendre(200, {"id": i})
        if self.path == "/api/tache":
            return self._rendre(200, c.tache(d.get("no"), **{k: d[k] for k in ("titre", "note", "etat", "qui", "fiche", "prio") if k in d}))
        if self.path == "/api/fiche":
            return self._rendre(200, {"id": c.ecrire_fiche(str(d.get("id") or ""), d.get("texte"), str(d.get("version") or ""))})
        self._erreur(404, T("Introuvable."))


class Serveur(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        trace("web", sys.exc_info()[1])


def creer_serveur(carnet, adresse, port):
    """Rend le serveur, et le code du premier démarrage si le mot de passe reste à choisir."""
    acces = Acces(carnet)
    if acces.impose and len(acces.impose) < 10:
        raise Erreur(T("INFRACARNET_MOT_DE_PASSE doit avoir au moins 10 caractères."))
    serveur = Serveur((adresse, port), type("PageCarnet", (Page,), {"carnet": carnet, "acces": acces}))
    return serveur, acces.code if acces.nouveau() else None


def servir(carnet, adresse, port):
    try:
        serveur, code = creer_serveur(carnet, adresse, port)
    except (OSError, OverflowError) as e:
        raise Erreur(T("Impossible d'ouvrir {ou} ({e}). Essayez un autre port avec --port.", ou=f"{adresse}:{port}", e=e)) from e
    if code:
        print("\n  " + T("Premier démarrage : ouvrez la page et choisissez votre mot de passe.") + "\n  " + T("Code à usage unique : {code}", code=code) + "\n", flush=True)
    print(T("Page web : {url}", url=f"http://{'localhost' if adresse in ('127.0.0.1', '0.0.0.0') else adresse}:{serveur.server_port}"), flush=True)
    try:
        serveur.serve_forever()
    finally:
        serveur.server_close()
