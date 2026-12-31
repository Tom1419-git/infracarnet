"""Le Carnet lui-même : fiches, journal et tâches, dans un dossier de fichiers texte.

  regles.md            règles données aux IA au début de chaque session
  fiches/<id>.md       une machine, un service ou un sujet
  journal/<id>.md      ce qui a été fait, une note par fichier
  taches.json          les tâches
  config.json          titre du carnet, nom du propriétaire et langue
  lectures.json        lectures autorisées pour `infracarnet voir` (facultatif)
"""
from __future__ import annotations

import contextlib
import datetime
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unicodedata
from pathlib import Path

from .langue import LANGUES, N, T, langue, lire, parler
from .masque import masquer

ID = re.compile(r"[a-z0-9][a-z0-9-]{0,90}")
# Claude Code ne transmet que les 10 000 premiers caractères d'un hook : au-delà, l'IA ne reçoit qu'un aperçu.
LIMITE_CONTEXTE = 9500
EXEMPLES = {"fr": Path(__file__).parent / "exemple", "en": Path(__file__).parent / "exemple_en"}
CHAMPS = (("ip", N("Adresse")), ("acces", N("Accès")), ("ssh", N("SSH")), ("parent", N("Tourne sur")),
          ("sauvegarde", N("Sauvegarde")), ("arret", N("Arrêt volontaire")))
# Une fiche peut aussi être écrite avec des clés anglaises.
CLES = {"name": "nom", "summary": "resume", "icon": "icone", "access": "acces", "links": "liens", "backup": "sauvegarde", "stopped": "arret", "order": "ordre"}
REGLES = N("""## Règles
- Vérifier en direct avant d'affirmer une adresse, un port ou un domaine : cette mémoire peut être en retard.
- Lire avant de modifier, et faire une copie de sauvegarde avant tout changement.
- Ne pas redémarrer ce qui est arrêté volontairement.
- Aucun secret dans une note, une fiche ou une réponse : ils vont dans un gestionnaire de mots de passe.
""")


class Erreur(ValueError):
    """Une erreur à montrer telle quelle à l'utilisateur."""


def trace(ou, e):
    """Une panne imprévue, pour le journal : son genre et l'endroit, jamais son message, qui peut contenir un secret."""
    t = e.__traceback__
    while t and t.tb_next:
        t = t.tb_next
    print(f"infracarnet {ou} : {type(e).__name__}" + (f", {Path(t.tb_frame.f_code.co_filename).name}:{t.tb_lineno}" if t else ""), file=sys.stderr, flush=True)


# ------------------------------------------------------------------ texte
def simple(s):
    return unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()


def slug(s, n=48):
    return re.sub(r"[^a-z0-9]+", "-", simple(s)).strip("-")[:n].strip("-") or "note"


def une_ligne(s, n=400):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:n]


def liste(s):
    return [x.strip() for x in (s if isinstance(s, list) else str(s or "").split(",")) if str(x).strip()]


def borner(lignes, place, suite):
    """Garde les premières lignes qui tiennent dans `place` caractères et dit combien manquent, et où les lire."""
    if sum(len(x) + 1 for x in lignes) <= place:
        return lignes
    garde, pris = [], 0
    for x in lignes:
        pris += len(x) + 1
        if pris > place - 80:
            break
        garde.append(x)
    return garde + [T("- et {n} de plus : `{suite}`", n=len(lignes) - len(garde), suite=suite)]


def decouper(t):
    """Sépare l'en-tête (clé: valeur) et le texte d'une fiche ou d'une note."""
    t = t.replace("\r\n", "\n").lstrip("\ufeff")
    meta, corps = {}, t
    if t.startswith("---\n") and "\n---" in t[3:]:
        tete, _, corps = t[4:].partition("\n---")
        corps = corps.partition("\n")[2]
        for ligne in tete.split("\n"):
            if ":" in ligne:
                k, v = (x.strip() for x in ligne.split(":", 1))
                k = CLES.get(k, k)
                if v or k not in meta:
                    meta[k] = v
    return meta, corps.strip()


def en_md(meta, corps):
    return "---\n" + "".join(f"{k}: {une_ligne(v, 900)}\n" for k, v in meta.items() if v) + "---\n\n" + corps.strip() + "\n"


def dossier_par_defaut():
    return Path(os.environ.get("INFRACARNET_DIR") or Path.home() / ".infracarnet").expanduser()


# ------------------------------------------------------------------ carnet
class Carnet:
    def __init__(self, dossier=None):
        self.dir = Path(dossier) if dossier else dossier_par_defaut()
        self._fil = threading.RLock()
        self._cache = {}

    # -------------------------------------------------------- installation
    def existe(self):
        return (self.dir / "fiches").is_dir() and (self.dir / "journal").is_dir()

    def exiger(self):
        if not self.existe():
            raise Erreur(T("Aucun carnet dans {ou}. Pour en créer un : infracarnet init", ou=self.dir))
        return self

    def creer(self, titre="", nom="", exemple=False):
        """Crée un carnet, dans la langue courante, vide ou rempli avec l'exemple. Ne touche jamais à un carnet existant."""
        if self.existe():
            raise Erreur(T("Il y a déjà un carnet dans {ou}. Rien n'a été changé.", ou=self.dir))
        if exemple and self.dir.is_dir() and any(self.dir.iterdir()):
            raise Erreur(T("{ou} n'est pas vide : l'exemple s'installe seulement dans un dossier vide.", ou=self.dir))
        self.dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        if exemple:
            source = EXEMPLES[langue()]
            for p in sorted(source.rglob("*")):
                if p.is_file():
                    self._ecrire(self.dir / p.relative_to(source), p.read_text(encoding="utf-8"))
        for d in ("fiches", "journal"):
            (self.dir / d).mkdir(exist_ok=True)
        defauts = {
            "regles.md": T(REGLES),
            "taches.json": "[]\n",
            "config.json": self._config_json({"titre": une_ligne(titre, 80) or T("Mon infra"), "proprietaire": une_ligne(nom, 40) or T("Moi"), "langue": langue()}),
            ".gitignore": ".verrou\n.acces.json\n.tmp-*\n",
        }
        for f, texte in defauts.items():
            if not (self.dir / f).exists():
                self._ecrire(self.dir / f, texte)
        if shutil.which("git") and not (self.dir / ".git").exists():
            self._git("init", "-q")
            self._historiser(T("création du carnet"))
        return self

    @staticmethod
    def _config_json(c):
        return json.dumps(c, ensure_ascii=False, indent=2) + "\n"

    def langue(self):
        """La langue du carnet : ce que lisent les IA et le terminal. La page web suit le choix de chaque navigateur."""
        impose = os.environ.get("INFRACARNET_LANGUE", "").strip()
        if impose and not lire(impose):
            raise Erreur(T("INFRACARNET_LANGUE vaut fr ou en."))
        # Sans réglage : un carnet créé avant la version 0.2, donc en français.
        return lire(impose) or lire(self._json("config.json", {}).get("langue")) or "fr"

    def changer_langue(self, x):
        """Rend faux si les règles, écrites par l'utilisateur, restent à traduire par lui."""
        if os.environ.get("INFRACARNET_LANGUE", "").strip():
            raise Erreur(T("La langue est fixée par INFRACARNET_LANGUE : changez-la à cet endroit."))
        defauts = []
        for y in LANGUES:
            with parler(y):
                defauts.append(T(REGLES).strip())
        with self._verrou(), parler(x):
            self._ecrire(self.dir / "config.json", self._config_json({**self._json("config.json", {}), "langue": x}))
            p = self.dir / "regles.md"
            intactes = not p.exists() or p.read_text(encoding="utf-8").strip() in defauts
            if intactes:
                self._ecrire(p, T(REGLES))
            self._historiser(T("langue : {x}", x=x))
        return intactes

    def config(self):
        c = self._json("config.json", {})
        return {"titre": masquer(une_ligne(c.get("titre"), 80)) or T("Mon infra"), "proprietaire": masquer(une_ligne(c.get("proprietaire"), 40)) or T("Moi")}

    def etats(self):
        return {"afaire": T("À faire"), "encours": T("En cours"), "attente": T("En attente de {qui}", qui=self.config()["proprietaire"]), "fait": T("Fait")}

    # ------------------------------------------------------------ fichiers
    def _json(self, nom, defaut):
        try:
            v = json.loads((self.dir / nom).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return defaut
        except ValueError as e:
            raise Erreur(T("{ou} n'est pas un JSON valide ({e}). Corrigez-le avant de continuer.", ou=self.dir / nom, e=e)) from e
        if not isinstance(v, type(defaut)):
            raise Erreur(T("{ou} n'a pas la forme attendue.", ou=self.dir / nom))
        return v

    @staticmethod
    def _ecrire(p, texte):
        """Écriture d'un seul coup : une coupure ne laisse jamais un fichier à moitié écrit."""
        p.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=".tmp-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(texte)
            os.replace(tmp, p)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(tmp)
            raise

    @contextlib.contextmanager
    def _verrou(self):
        """Un seul écrivain à la fois, entre la page web, la commande et le serveur MCP."""
        self.exiger()
        with self._fil, open(self.dir / ".verrou", "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            yield

    def _git(self, *a):
        g = ["git", "-C", str(self.dir), "-c", "user.name=infracarnet", "-c", "user.email=infracarnet@localhost",
             "-c", "safe.directory=" + str(self.dir), "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
        with contextlib.suppress(OSError, subprocess.SubprocessError):
            subprocess.run(g + list(a), capture_output=True, timeout=20)

    def _historiser(self, msg):
        """Garde chaque changement dans un dépôt Git local. Un échec ici ne doit jamais perdre une note."""
        if (self.dir / ".git").is_dir():
            self._git("add", "-A")
            self._git("commit", "-q", "-m", une_ligne(msg, 120))

    def _dossier(self, nom):
        """Relit seulement les fichiers modifiés. Rend (en-tête, texte, texte de recherche).

        Un secret écrit à la main dans un fichier est masqué ici, avant tout affichage et toute recherche."""
        self.exiger()
        out, vus = [], set()
        with self._fil:
            for p in sorted((self.dir / nom).glob("*.md")):
                if not ID.fullmatch(p.stem):
                    continue
                try:
                    st = p.stat()
                    cle = (st.st_mtime_ns, st.st_size, st.st_ino, langue())
                    c = self._cache.get(p)
                    if not c or c[0] != cle:
                        meta, corps = decouper(masquer(p.read_text(encoding="utf-8", errors="replace")))
                        meta["id"] = p.stem
                        c = self._cache[p] = (cle, meta, corps, simple(" ".join(meta.values()) + "\n" + corps))
                except FileNotFoundError:
                    continue
                vus.add(p)
                out.append(c[1:])
            for p in [p for p in self._cache if p.parent.name == nom and p not in vus]:
                del self._cache[p]
        return out

    # -------------------------------------------------------------- fiches
    def fiches(self):
        out = []
        for m, corps, _ in self._dossier("fiches"):
            f = dict(m)
            f["nom"] = m.get("nom") or m["id"]
            f["liens"] = [[y.strip() for y in x.split(">", 1)] for x in liste(m.get("liens")) if ">" in x]
            f["services"] = liste(m.get("services"))
            f["ordre"] = int(m["ordre"]) if re.fullmatch(r"\d{1,6}", m.get("ordre", "")) else 500
            f["corps"] = corps
            out.append(f)
        return sorted(out, key=lambda f: (f["ordre"], f["id"]))

    def fiche(self, i):
        f = next((x for x in self.fiches() if x["id"] == i), None)
        if not f:
            raise Erreur(T("Fiche inconnue. Fiches : {ids}", ids=", ".join(x["id"] for x in self.fiches()) or T("aucune pour l'instant")))
        return f

    def fiche_source(self, i):
        self.fiche(i)
        brut = (self.dir / "fiches" / f"{i}.md").read_bytes()
        return {"id": i, "texte": masquer(brut.decode("utf-8", "replace")), "version": hashlib.sha256(brut).hexdigest()}

    def ecrire_fiche(self, i, texte, version=None):
        """Crée ou remplace une fiche. `version` évite d'écraser le changement de quelqu'un d'autre ("" : la fiche ne doit pas exister)."""
        if not ID.fullmatch(i or ""):
            raise Erreur(T("Identifiant de fiche invalide : lettres minuscules, chiffres et tirets seulement, par exemple mon-serveur."))
        texte = str(texte or "").replace("\r\n", "\n")
        if len(texte) > 100_000:
            raise Erreur(T("Fiche trop longue."))
        if not texte.startswith("---\n") or not decouper(texte)[0].get("nom"):
            raise Erreur(T("Une fiche commence par un en-tête entre deux lignes ---, avec au moins « nom: ». Modèle : infracarnet modele"))
        with self._verrou():
            p = self.dir / "fiches" / f"{i}.md"
            if version is not None:
                actuelle = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""
                if actuelle != version:
                    raise Erreur(T("Cette fiche a changé ou existe déjà. Rechargez-la avant d'enregistrer."))
            self._ecrire(p, masquer(texte).rstrip() + "\n")
            self._historiser(T("fiche : {i}", i=i))
        return i

    # ------------------------------------------------------------- journal
    @staticmethod
    def _extrait(corps, mots):
        s = simple(corps)
        i = next((s.find(m) for m in mots if m in s), -1) if len(s) == len(corps) else -1
        if i < 0:
            brut = next((x for x in corps.split("\n") if x.strip() and not x.startswith(("#", "|", "```"))), "")
        else:
            brut = corps[max(0, i - 70):i + 160]
        return re.sub(r"[`*]+|^[-•\s]+", "", une_ligne(brut, 230))

    def journal(self, q="", fiche="", debut=0, n=30):
        mots = simple(q)[:120].split()
        res = [(m, c) for m, c, plein in reversed(self._dossier("journal"))
               if (not fiche or fiche in liste(m.get("fiches"))) and all(x in plein for x in mots)]
        page = [{**{k: m.get(k, "") for k in ("id", "date", "heure", "titre", "auteur")},
                 "fiches": liste(m.get("fiches")), "extrait": self._extrait(c, mots)} for m, c in res[debut:debut + n]]
        return {"total": len(res), "debut": debut, "entrees": page}

    def entree(self, i):
        for m, corps, _ in self._dossier("journal"):
            if m["id"] == i:
                return {"titre": i, "date": "", "heure": "", "auteur": "", "retour": "", **m, "fiches": liste(m.get("fiches")), "corps": corps}
        raise Erreur(T("Note inconnue."))

    def noter(self, titre, corps="", fiches="", auteur="", retour="", quand=None):
        """Ajoute une note. Rend (id, fiches ignorées parce qu'inconnues)."""
        titre = une_ligne(masquer(titre), 160)
        if not titre:
            raise Erreur(T("Il faut un titre."))
        corps = str(corps or "")
        if len(corps) > 60_000:
            raise Erreur(T("Note trop longue (60 000 caractères au plus)."))
        d = quand or datetime.datetime.now()
        demandees = liste(fiches)
        connues = {m["id"] for m, _, _ in self._dossier("fiches")}
        with self._verrou():
            base = f"{d:%Y-%m-%d-%H%M}-{slug(titre)}"
            i, k = base, 2
            while (self.dir / "journal" / f"{i}.md").exists():
                i, k = f"{base}-{k}", k + 1
            meta = {"date": f"{d:%Y-%m-%d}", "heure": f"{d:%H:%M}", "titre": titre, "auteur": une_ligne(masquer(auteur), 40) or T("IA"),
                    "fiches": ", ".join(x for x in demandees if x in connues), "retour": masquer(une_ligne(retour, 900))}
            self._ecrire(self.dir / "journal" / f"{i}.md", en_md(meta, masquer(corps)))
            self._historiser(T("note : {titre}", titre=titre))
        return i, [x for x in demandees if x not in connues]

    # -------------------------------------------------------------- tâches
    @staticmethod
    def _tache_masquee(t):
        return {k: masquer(v) if k in ("titre", "note") else v for k, v in t.items()}

    def taches(self, ouvertes=False):
        L = [self._tache_masquee(t) for t in self.exiger()._json("taches.json", [])]
        return [t for t in L if t.get("etat") != "fait"] if ouvertes else L

    def tache(self, no=None, **ch):
        """Crée une tâche (sans numéro) ou modifie celle du numéro donné."""
        ch = {k: v for k, v in ch.items() if v is not None}
        if "etat" in ch and ch["etat"] not in self.etats():
            raise Erreur(T("État inconnu. États possibles : {liste}", liste=", ".join(self.etats())))
        if "qui" in ch and ch["qui"] not in ("moi", "ia"):
            raise Erreur(T("« qui » vaut moi ou ia."))
        if "prio" in ch and ch["prio"] not in ("", "haute"):
            raise Erreur(T("« prio » vaut haute, ou rien."))
        if ch.get("fiche"):
            self.fiche(ch["fiche"])
        with self._verrou():
            L, mnt = self._json("taches.json", []), f"{datetime.datetime.now():%Y-%m-%d %H:%M}"
            if no is None:
                t = {"no": max([x["no"] for x in L] or [0]) + 1, "titre": "", "note": "", "etat": "afaire", "qui": "moi", "fiche": "", "prio": "", "cree": mnt}
                L.append(t)
            else:
                t = next((x for x in L if str(x["no"]) == str(no)), None)
                if not t:
                    raise Erreur(T("Tâche introuvable."))
            for k in ("titre", "note", "etat", "qui", "fiche", "prio"):
                if k in ch:
                    t[k] = masquer(une_ligne(ch[k], 160 if k == "titre" else 900))
            if not t["titre"]:
                raise Erreur(T("Il faut un titre."))
            t["maj"] = mnt
            if t["etat"] == "fait":
                t.setdefault("fini", mnt)
            else:
                t.pop("fini", None)
            self._ecrire(self.dir / "taches.json", json.dumps(L, ensure_ascii=False, indent=1) + "\n")
            t = self._tache_masquee(t)
            self._historiser(T("tâche {no} ({etat}) : {titre}", no=t["no"], etat=self.etats().get(t["etat"], t["etat"]), titre=t["titre"]))
        return t

    # ------------------------------------------- textes pour les IA et le terminal
    def resume(self):
        par = {}
        for m, _, _ in self._dossier("journal"):
            for f in liste(m.get("fiches")):
                par[f] = par.get(f, 0) + 1
        return {**self.config(), "etats": self.etats(), "fiches": self.fiches(), "taches": self.taches(), "notes_par_fiche": par}

    def txt_taches(self, L):
        c, e = self.config(), self.etats()
        return "\n".join(
            f"- [{t['no']}] {e.get(t.get('etat'), '?')}{T(' (haute)') if t.get('prio') == 'haute' else ''}, "
            f"{T('IA') if t.get('qui') == 'ia' else c['proprietaire']}{T(' : ')}{t['titre']}"
            + (f" ({t['fiche']})" if t.get("fiche") else "") + (f"\n      {t['note']}" if t.get("note") else "") for t in L) or T("Aucune.")

    @staticmethod
    def txt_entrees(L):
        return "\n".join(f"- {e['date']} {e['heure']} {e['titre']} [{', '.join(e['fiches'])}]\n      id {e['id']}" for e in L) or T("Rien.")

    def txt_fiche(self, i):
        f = self.fiche(i)
        t = [f"# {f['nom']} ({i})"] + ([f["resume"]] if f.get("resume") else [])
        t += ["- " + T(n) + T(" : ") + f[k] for k, n in CHAMPS if f.get(k)]
        if f["services"]:
            t.append(T("- Services : {liste}", liste=", ".join(f["services"])))
        if f["liens"]:
            t.append(T("- Liens : {liste}", liste=", ".join(T("{a} vers {b}", a=a, b=b) for a, b in f["liens"])))
        if f["corps"]:
            t += ["", f["corps"]]
        ouvertes = [x for x in self.taches(True) if x.get("fiche") == i]
        if ouvertes:
            t += ["", T("## Tâches"), self.txt_taches(ouvertes)]
        return masquer("\n".join(t + ["", T("## Derniers travaux"), self.txt_entrees(self.journal(fiche=i, n=8)["entrees"])]))

    def txt_entree(self, i):
        e = self.entree(i)
        return masquer(f"# {e['titre']}\n{e['date']} {e['heure']}, {e['auteur']} [{', '.join(e['fiches'])}]\n\n{e['corps']}"
                       + ("\n\n" + T("Retour arrière : {texte}", texte=e["retour"]) if e["retour"] else ""))

    def txt_chercher(self, q):
        mots = simple(q).split()
        if not mots:
            raise Erreur(T("Il faut au moins un mot à chercher."))
        j = self.journal(q=q, n=15)
        ok = [m["id"] for m, _, plein in self._dossier("fiches") if all(x in plein for x in mots)]
        t = [T("Fiches : {liste}", liste=", ".join(ok) or T("aucune")), T("Journal : {n} note(s)", n=j["total"])]
        t += [f"- {e['date']} {e['titre']}\n      id {e['id']}\n      {e['extrait']}" for e in j["entrees"]]
        return masquer("\n".join(t))

    def txt_contexte(self):
        """Le résumé donné à l'IA. S'il dépasse la limite, il se raccourcit par étapes ; les arrêts volontaires passent en premier."""
        r = self.dir / "regles.md"
        tete = [T("# Contexte : {titre}", titre=self.config()["titre"]), r.read_text(encoding="utf-8").strip() if r.exists() else ""]
        fiches, ouvertes = self.fiches(), self.taches(True)
        fin = ["", T("## Derniers travaux"), self.txt_entrees(self.journal(n=8)["entrees"]),
               "", T("Suite : `infracarnet fiche <id>`, `infracarnet chercher <mots>`, `infracarnet lire <id>`. À la fin du travail : `infracarnet note`.")]

        def machine(f, avec_resume):
            return (f"- {f['id']}{T(' : ')}{f['nom']}{', ' + f['ip'] if f.get('ip') else ''}." + (f" {f.get('resume', '')}" if avec_resume else "")).rstrip() \
                + (T(" ARRÊT VOLONTAIRE, ne pas redémarrer.") if f.get("arret") else "")

        def texte(machines, taches):
            return masquer("\n".join(tete + ["", T("## Machines et services")] + (machines or [T("Aucune fiche.")])
                                     + ["", T("## Tâches ouvertes")] + taches + fin))

        court = T("Résumé raccourci pour tenir en entier. Détail : `infracarnet fiche <id>` et `infracarnet taches`.")
        taches = [self.txt_taches(ouvertes)]
        out = texte([machine(f, True) for f in fiches], taches)
        if len(out) <= LIMITE_CONTEXTE:
            return out
        tete.append(court)
        machines = [machine(f, False) for f in sorted(fiches, key=lambda f: not f.get("arret"))]
        for sans_detail in (False, True):
            if sans_detail:
                taches = [self.txt_taches([{**t, "note": ""} for t in ouvertes])]
            out = texte(machines, taches)
            if len(out) <= LIMITE_CONTEXTE:
                return out
        # Toujours trop long : les tâches prennent au plus la moitié de la place libre, les machines le reste.
        place = max(0, LIMITE_CONTEXTE - len(texte([""], [""])))
        urgentes = sorted(ouvertes, key=lambda t: t.get("prio") != "haute")
        taches = borner(self.txt_taches([{**t, "note": ""} for t in urgentes]).split("\n"), place // 2, "infracarnet taches")
        machines = borner(machines, place - len("\n".join(taches)), "infracarnet fiches")
        out = texte(machines, taches)
        if len(out) <= LIMITE_CONTEXTE:
            return out
        # Ne reste que des règles ou des titres très longs : on coupe, en le disant au début.
        return (court + "\n" + out)[:LIMITE_CONTEXTE]
