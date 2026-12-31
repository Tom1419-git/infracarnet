import ast
import contextlib
import http.client
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from infracarnet import cli, coeur, langue, lectures, mcp, web  # noqa: E402
from infracarnet.anglais import EN  # noqa: E402
from infracarnet.masque import masquer  # noqa: E402

FICHE = "---\nnom: Essai\nip: 192.0.2.1\nliens: essai > autre\n---\n\nDu texte accentué.\n"


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name) / "carnet"
        p = mock.patch.dict(os.environ)
        p.start()
        self.addCleanup(p.stop)
        for k in [k for k in os.environ if k.startswith("INFRACARNET_")]:
            del os.environ[k]
        for k in ("LC_ALL", "LC_MESSAGES", "LANG"):
            os.environ.pop(k, None)
        langue.choisir("fr")
        self.addCleanup(langue.choisir, "fr")
        self.c = coeur.Carnet(self.d).creer("Labo", "Alex")

    def cli(self, *a, entree=""):
        out, err = io.StringIO(), ""
        with mock.patch.object(sys, "stdin", io.StringIO(entree)), contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as e:
                cli.lancer(["--dossier", str(self.d), *a])
        if isinstance(e.exception.code, str):
            err = e.exception.code
        return out.getvalue(), err


class Coeur(Base):
    def test_parcours_complet(self):
        self.cli("ecrire-fiche", "essai", entree=FICHE)
        out, _ = self.cli("note", "Mise à jour", "faite", "--fiches", "essai,inconnue", "--retour", "restaurer", entree="Vérifié : ça marche.")
        self.assertIn("Fiches inconnues, ignorées : inconnue", out)
        self.cli("tache", "Changer le câble", "--fiche", "essai", "--prio", "haute")
        ctx, _ = self.cli("contexte")
        for x in ("Contexte : Labo", "essai : Essai, 192.0.2.1", "Mise à jour faite", "Changer le câble", "Alex"):
            self.assertIn(x, ctx)
        out, _ = self.cli("chercher", "verifie")
        self.assertIn("Journal : 1 note", out)
        i = self.c.journal()["entrees"][0]["id"]
        self.assertIn("Retour arrière : restaurer", self.cli("lire", i)[0])
        self.cli("etat", "1", "fait")
        self.assertNotIn("câble", self.cli("contexte")[0])

    def test_ne_remplace_pas_un_carnet(self):
        with self.assertRaises(coeur.Erreur):
            self.c.creer()

    def test_exemple(self):
        comptes = []
        for x in langue.LANGUES:
            with langue.parler(x):
                c = coeur.Carnet(self.d.parent / x).creer(exemple=True)
            self.assertEqual(c.langue(), x)
            connues = {f["id"] for f in c.fiches()}
            for f in c.fiches():
                self.assertTrue(f["nom"] != f["id"] and f["resume"] and f["icone"], f["id"])
                self.assertTrue(not f.get("parent") or f["parent"] in connues)
                self.assertLessEqual({x for p in f["liens"] for x in p}, connues)
            for e in c.journal()["entrees"]:
                self.assertLessEqual(set(e["fiches"]), connues)
            self.assertLessEqual({t["fiche"] for t in c.taches()}, connues)
            comptes.append((len(connues), sum(len(f["liens"]) for f in c.fiches()), c.journal()["total"], [(t["no"], t["etat"], t["qui"], t["prio"]) for t in c.taches()]))
            for p in coeur.EXEMPLES[x].rglob("*"):
                if p.is_file():
                    t = p.read_text(encoding="utf-8")
                    self.assertEqual(masquer(t), t, p.name)
        self.assertEqual(*comptes)

    def test_identifiants_refuses(self):
        for i in ("../x", "/etc/x", "A", "", "a/b", "a\n"):
            with self.assertRaises(coeur.Erreur, msg=i):
                self.c.ecrire_fiche(i, FICHE)
        self.assertIn("Erreur", self.cli("lire", "../config")[1])

    def test_en_tete_non_injectable(self):
        i, _ = self.c.noter("Titre\nauteur: autre", "x", auteur="IA\nfiches: a")
        self.assertEqual(self.c.entree(i)["auteur"], "IA fiches: a")

    def test_conflit(self):
        self.c.ecrire_fiche("essai", FICHE)
        v = self.c.fiche_source("essai")["version"]
        self.c.ecrire_fiche("essai", FICHE + "plus", v)
        for vieille in (v, ""):
            with self.assertRaises(coeur.Erreur):
                self.c.ecrire_fiche("essai", FICHE, vieille)

    def test_fichiers_ecrits_a_la_main(self):
        (self.d / "fiches" / "libre.md").write_text("Sans en-tête", encoding="utf-8")
        (self.d / "fiches" / "win.md").write_bytes(b"---\r\nnom: Windows\r\nordre: abc\r\n---\r\n\r\nok")
        self.assertEqual({"libre", "Windows"}, {f["nom"] for f in self.c.fiches()})
        (self.d / "taches.json").write_text("{", encoding="utf-8")
        self.assertIn("JSON valide", self.cli("taches")[1])

    def test_ecritures_simultanees(self):
        def ecrire(k):
            c = coeur.Carnet(self.d)
            c.noter("Même titre", str(k))
            c.tache(titre=f"t{k}")
        fils = [threading.Thread(target=ecrire, args=(k,)) for k in range(12)]
        [f.start() for f in fils]
        [f.join() for f in fils]
        self.assertEqual(self.c.journal()["total"], 12)
        self.assertEqual(sorted(t["no"] for t in self.c.taches()), list(range(1, 13)))

    def test_secrets_masques_avant_ecriture(self):
        self.c.noter("Essai", "mot de passe : hunter22\npassword=Abcdef123!", retour="token=abcd1234efgh")
        tout = "".join(p.read_text(encoding="utf-8") for p in (self.d / "journal").glob("*.md"))
        for s in ("hunter22", "Abcdef123", "abcd1234efgh"):
            self.assertNotIn(s, tout)


class GrandCarnet(Base):
    """Un hook de Claude Code ne transmet que 10 000 caractères."""

    def remplir(self, n):
        for i in range(n):
            arret = "arret: oui\n" if i == n - 1 else ""
            self.c.ecrire_fiche(f"machine-{i:03d}", f"---\nnom: Machine {i}\nip: 192.0.2.1\nresume: {'mot ' * 25}\n{arret}---\n")
        for i in range(30):
            self.c.tache(titre=f"Tâche {i}", note="détail " * 30)
        self.c.tache(titre="Celle qui presse", prio="haute")
        self.c.noter("Dernier travail", "Fait.")

    def test_un_petit_carnet_reste_entier(self):
        self.remplir(3)
        self.c.ecrire_fiche("machine-000", "---\nnom: Machine 0\nresume: Résumé gardé.\n---\n")
        for i in range(30):
            self.c.tache(i + 1, etat="fait")
        t = self.c.txt_contexte()
        self.assertIn("Résumé gardé.", t)
        self.assertNotIn("raccourci", t)

    def test_un_grand_carnet_tient_dans_la_limite(self):
        for n in (60, 300):
            with self.subTest(n=n):
                self.setUp()
                self.remplir(n)
                t = self.c.txt_contexte()
                self.assertLessEqual(len(t), coeur.LIMITE_CONTEXTE)
                for x in ("raccourci", "## Règles", f"machine-{n - 1:03d}", "ARRÊT VOLONTAIRE", "Celle qui presse", "Dernier travail", "infracarnet note"):
                    self.assertIn(x, t)
        self.assertIn("de plus : `infracarnet fiches`", t)

    def test_des_regles_enormes(self):
        (self.d / "regles.md").write_text("règle " * 5000, encoding="utf-8")
        t = self.c.txt_contexte()
        self.assertEqual(len(t), coeur.LIMITE_CONTEXTE)
        self.assertTrue(t.startswith("Résumé raccourci"))


class Langues(Base):
    def test_tout_est_traduit(self):
        """Chaque texte marqué a sa traduction, avec les mêmes {trous}, et aucune traduction ne traîne."""
        textes = set()
        for p in (RACINE / "infracarnet").glob("*.py"):
            for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                if p.name != "langue.py" and isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("T", "N") and isinstance(n.args[0], ast.Constant):
                    textes.add(n.args[0].value)
        app = (web.STATIQUE / "app.js").read_text(encoding="utf-8")
        page = {json.loads(x) for x in re.findall(r'\bT\(("(?:[^"\\]|\\.)*")', app)}
        self.assertNotIn("T(`", app)
        brut = (web.STATIQUE / "en.js").read_text(encoding="utf-8")
        en_page = json.loads(re.sub(r",\s*}$", "}", brut[brut.index("{"):brut.rindex("}") + 1]))
        for attendus, en in ((textes, EN), (page, en_page)):
            self.assertEqual(attendus, set(en))
            for fr, x in en.items():
                self.assertEqual(sorted(re.findall(r"(?<!{){\w+}", fr)), sorted(re.findall(r"(?<!{){\w+}", x)), fr)

    def test_commande_anglaise(self):
        self.d = self.d.parent / "en"
        out, _ = self.cli("--language", "en", "init", "--name", "Alex")
        self.assertIn("Notebook created", out)
        self.cli("write-sheet", "box", entree=self.cli("template")[0])
        self.cli("task", "Buy", "a disk", "--who", "ai", "--prio", "high", "--sheet", "box")
        self.assertIn("Task 1: In progress", self.cli("state", "1", "doing")[0])
        self.assertIn("Noted", self.cli("note", "Moved", "--sheets", "box", "--undo", "move back", entree="ok")[0])
        ctx, _ = self.cli("context")
        for x in ("# Context: My homelab", "## Rules", "box: My server, 192.0.2.10. One sentence", "In progress (high), AI: Buy a disk"):
            self.assertIn(x, ctx)
        self.assertIn("Unknown sheet", self.cli("sheet", "nope")[1])
        # Les données ne changent pas de forme : la même tâche, relue en français.
        t = json.loads((self.d / "taches.json").read_text(encoding="utf-8"))[0]
        self.assertEqual((t["etat"], t["qui"], t["prio"]), ("encours", "ia", "haute"))
        self.assertIn("En cours (haute), IA : Buy a disk", self.cli("--langue", "fr", "taches")[0])

    def test_choix_de_la_langue(self):
        os.environ["LANG"] = "en_US.UTF-8"
        self.assertIn("# Contexte", self.cli("contexte")[0])  # le carnet passe avant le terminal
        self.assertIn("Notebook language", self.cli("langue", "en")[0])
        self.assertIn("## Rules", self.cli("contexte")[0])
        (self.d / "regles.md").write_text("Mes règles", encoding="utf-8")
        self.assertIn("regles.md", self.cli("langue", "fr")[0])
        self.assertIn("Mes règles", self.cli("contexte")[0])
        os.environ["INFRACARNET_LANGUE"] = "en"
        self.assertIn("# Context:", self.cli("contexte")[0])
        self.assertIn("INFRACARNET_LANGUE", self.cli("langue", "fr")[1])
        (self.d / "config.json").write_text('{"titre": "Vieux"}', encoding="utf-8")
        del os.environ["INFRACARNET_LANGUE"]
        self.assertEqual(self.c.langue(), "fr")  # carnet d'avant la version 0.2
        for v, x in (("fr_CH.UTF-8", "fr"), ("de_DE.UTF-8", "en"), ("C.UTF-8", None), ("", None)):
            os.environ["LANG"] = v
            self.assertEqual(langue.du_systeme(), x, v)

    def test_mcp_anglais(self):
        with langue.parler("en"):
            r = mcp.traiter(self.c, {"id": 1, "method": "tools/list"})["result"]["tools"]
            self.assertFalse(re.search("[éèàçê]", json.dumps(r, ensure_ascii=False)))
            self.assertIn("Unknown sheet", str(mcp.traiter(self.c, {"id": 1, "method": "tools/call", "params": {"name": "fiche", "arguments": {"id": "x"}}})))


class Masque(unittest.TestCase):
    def test_masque(self):
        for t in ("ghp_" + "a1B2" * 9, "https://moi:motsecret@exemple.org", "mdp : `Azerty12!`", "PIN : 4821", "API_KEY=abcd1234efgh", "INFRACARNET_MOT_DE_PASSE=Abcdef1234",
                  "-----BEGIN OPENSSH PRIVATE KEY-----\nabc\n-----END OPENSSH PRIVATE KEY-----", "0123456789abcdef" * 2):
            self.assertIn("[masqué]", masquer(t), t)
        with langue.parler("en"):
            self.assertEqual(masquer(masquer("The API key is `Abcdef123!`")), "The API key is `[hidden]`")

    def test_laisse_lisible(self):
        for t in ("Mot de passe : voir le coffre", "Mot de passe :\nligne99 suivante", "Le mot de passe est dans `/etc/app/secret`", "Adresse 192.0.2.10, port 8080",
                  "Version 1.2.3 du 2026-03-01", "docker compose up -d", "Changer le mot de passe de photos.example.org"):
            self.assertEqual(masquer(t), t)


class Lectures(Base):
    def definir(self, **d):
        (self.d / "lectures.json").write_text(json.dumps(d), encoding="utf-8")

    def test_liste_fermee(self):
        self.assertIn("Aucune lecture", self.cli("voir")[0])
        self.definir(dire={"commande": ["echo", "vu {nom} {n}"], "parametres": {"nom": "nom", "n": "nombre"}}, ou={"commande": ["echo", "{m}"], "parametres": {"m": ["a", "b"]}})
        self.assertEqual(lectures.voir(self.c, "dire", ["caddy.service", 5]), ("vu caddy.service 5\n", 0))
        self.assertEqual(lectures.voir(self.c, "ou", ["b"])[0], "b\n")
        for nom, v in (("ls", []), ("dire", ["-x", "1"]), ("dire", ["a;id", "1"]), ("dire", ["$(id)", "1"]), ("dire", ["a b", "1"]), ("dire", ["a\n", "1"]),
                       ("dire", ["../a", "1"]), ("dire", ["a", "1000"]), ("dire", ["a", "²"]), ("dire", ["a"]), ("ou", ["c"])):
            with self.assertRaises(coeur.Erreur, msg=(nom, v)):
                lectures.voir(self.c, nom, v)

    def test_definitions_refusees(self):
        for d in ({"commande": "ls -l"}, {"commande": []}, {"commande": ["{x}"], "parametres": {"x": "nom"}}, {"commande": ["ls", "{x}"]},
                  {"commande": ["ls", "{x}"], "parametres": {"x": "libre"}}, {"commande": ["ls", "{x}"], "parametres": {"x": ["a;b"]}}):
            self.definir(x=d)
            with self.assertRaises(coeur.Erreur, msg=d):
                lectures.charger(self.c)

    def test_exemple_du_depot(self):
        (self.d / "lectures.json").write_text((RACINE / "lectures.example.json").read_text(encoding="utf-8"), encoding="utf-8")
        self.assertGreater(len(lectures.charger(self.c)), 3)

    def test_sortie_masquee_et_delai(self):
        self.definir(a={"commande": ["echo", "password=Abcdef123!"]}, b={"commande": ["sleep", "5"]})
        self.assertNotIn("Abcdef", lectures.voir(self.c, "a")[0])
        with self.assertRaises(coeur.Erreur):
            lectures.voir(self.c, "b", delai=0.1)


class Mcp(Base):
    def demander(self, *messages, args=()):
        r = subprocess.run([sys.executable, str(RACINE / "bin/infracarnet"), "--dossier", str(self.d), "mcp", *args],
                           input="\n".join(m if isinstance(m, str) else json.dumps(m) for m in messages) + "\n", capture_output=True, text=True, timeout=20)
        return [json.loads(x) for x in r.stdout.splitlines()]

    def appel(self, _outil, **a):
        r = mcp.traiter(self.c, {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": _outil, "arguments": a}})
        return r["result"]["content"][0]["text"], r["result"]["isError"]

    def test_protocole(self):
        r = self.demander({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
                          {"jsonrpc": "2.0", "method": "notifications/initialized"}, "pas du json", {"jsonrpc": "2.0", "id": "b", "method": "tools/list"}, {"jsonrpc": "2.0", "id": 3, "method": "autre"})
        self.assertEqual([x["id"] for x in r], [1, None, "b", 3])
        self.assertEqual(r[0]["result"]["protocolVersion"], "2025-03-26")
        self.assertEqual(r[3]["error"]["code"], -32601)

    def test_outils(self):
        self.assertFalse(self.appel("ecrire_fiche", id="essai", texte=FICHE)[1])
        self.assertFalse(self.appel("noter", titre="Fait", texte="ok", fiches="essai")[1])
        self.assertFalse(self.appel("ajouter_tache", titre="Suite")[1])
        self.assertFalse(self.appel("etat_tache", no=1, etat="encours")[1])
        t, err = self.appel("contexte")
        self.assertFalse(err)
        for x in ("Fait", "Suite", "En cours", "essai"):
            self.assertIn(x, t)
        for nom, a in (("fiche", {"id": "rien"}), ("fiche", {}), ("fiche", {"id": 3}), ("contexte", {"x": "y"}), ("voir", {"nom": "rm"})):
            self.assertTrue(self.appel(nom, **a)[1], nom)

    def test_lecture_seule(self):
        noter = {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "noter", "arguments": {"titre": "x", "texte": "y"}}}
        r = self.demander({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, noter, args=["--lecture-seule"])
        self.assertFalse({o["name"] for o in r[0]["result"]["tools"]} & mcp.ECRITURE)
        self.assertIn("error", r[1])
        self.assertEqual(self.c.journal()["total"], 0)


class Web(Base):
    def setUp(self):
        super().setUp()
        self.serveur, self.code = web.creer_serveur(self.c, "127.0.0.1", 0)
        self.mdp = "un mot de passe 1"
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()
        self.addCleanup(self.serveur.server_close)
        self.addCleanup(self.serveur.shutdown)
        self.cookie, self.langue = "", ""

    def req(self, chemin, corps=None, entete=True):
        h = http.client.HTTPConnection("127.0.0.1", self.serveur.server_port, timeout=10)
        t = {"Cookie": self.cookie, "Accept-Language": self.langue, **({"X-Infracarnet": "1"} if entete else {})}
        h.request("GET" if corps is None else "POST", chemin, None if corps is None else json.dumps(corps), t)
        r = h.getresponse()
        brut = r.read()
        h.close()
        self.reponse = r
        return r.status, json.loads(brut) if "json" in r.getheader("Content-Type") else brut.decode()

    def entrer(self):
        self.assertEqual(self.req("/api/premier", {"code": self.code, "mot_de_passe": self.mdp})[0], 200)
        brut = self.reponse.getheader("Set-Cookie")
        self.assertIn("HttpOnly", brut)
        self.assertIn("SameSite=Strict", brut)
        self.cookie = brut.split(";")[0]

    def test_ferme_sans_connexion(self):
        for u in ("/api/resume", "/api/journal", "/api/note?id=x", "/api/fiche?id=x", "/api/contexte"):
            self.assertEqual(self.req(u)[0], 401, u)
        for u in ("/api/note", "/api/tache", "/api/fiche"):
            self.assertEqual(self.req(u, {"titre": "x"})[0], 401, u)
        for f in web.PAGES.values():
            self.assertTrue((web.STATIQUE / f[0]).is_file(), f)
        self.assertEqual(self.req("/")[0], 200)
        self.assertIn("default-src 'none'", self.reponse.getheader("Content-Security-Policy"))
        self.assertEqual(self.req("/../coeur.py")[0], 401)

    def test_parcours(self):
        self.entrer()
        self.assertEqual(self.req("/api/fiche", {"id": "essai", "texte": FICHE, "version": ""})[0], 200)
        self.assertEqual(self.req("/api/fiche", {"id": "essai", "texte": FICHE, "version": ""})[0], 400)
        s, d = self.req("/api/note", {"titre": "Fait", "corps": "ok", "fiches": "essai"})
        self.assertEqual((s, self.req("/api/note?id=" + d["id"])[1]["auteur"]), (200, "Alex"))
        self.assertEqual(self.req("/api/tache", {"titre": "Suite", "qui": "ia"})[1]["no"], 1)
        self.assertEqual(self.req("/api/tache", {"no": 1, "etat": "fait"})[1]["etat"], "fait")
        self.assertEqual(self.req("/api/journal?q=fait&fiche=essai&debut=x")[1]["total"], 1)
        self.assertIn("essai", self.req("/api/contexte")[1]["texte"])
        self.assertEqual(self.req("/api/tache", {"titre": "x"}, entete=False)[0], 403)
        self.assertEqual(self.req("/api/tache", ["x"])[0], 400)
        self.assertEqual(self.req("/api/note", {"titre": "x", "corps": "y" * 600_000})[0], 413)
        self.assertEqual(self.req("/api/deconnexion", {})[0], 200)
        self.assertEqual(self.req("/api/resume")[0], 401)

    def test_mot_de_passe(self):
        self.assertNotIn(".acces.json", subprocess.run(["git", "-C", str(self.d), "ls-files"], capture_output=True, text=True).stdout)
        self.assertEqual(self.req("/api/etat")[1], {"nouveau": True})
        self.assertEqual(self.req("/api/connexion", {"mot_de_passe": ""})[0], 400)
        self.assertEqual(self.req("/api/premier", {"code": "faux", "mot_de_passe": self.mdp})[0], 401)
        self.assertEqual(self.req("/api/premier", {"code": self.code, "mot_de_passe": "court"})[0], 400)
        self.entrer()
        self.assertEqual(self.req("/api/etat")[1], {"nouveau": False})
        self.assertEqual(self.req("/api/premier", {"code": self.code, "mot_de_passe": "un autre mot 2"})[0], 400)
        self.assertNotIn(self.mdp, (self.d / ".acces.json").read_text())
        self.assertEqual(self.req("/api/connexion", {"mot_de_passe": self.mdp})[0], 200)
        self.cli("mot-de-passe", entree="un nouveau mot\n")
        self.assertEqual(self.req("/api/resume")[0], 401)
        codes = [self.req("/api/connexion", {"mot_de_passe": self.mdp})[0] for _ in range(11)]
        # Le code faux du début compte déjà pour un essai.
        self.assertEqual(codes, [401] * 9 + [429] * 2)

    def test_langue_de_la_page(self):
        self.entrer()
        self.assertEqual(self.req("/api/resume")[1]["etats"]["afaire"], "À faire")
        for self.langue in ("en-GB,en;q=0.9,fr;q=0.8", "de-DE,de;q=0.9,en;q=0.8"):
            self.assertEqual(self.req("/api/resume")[1]["etats"]["afaire"], "To do")
            self.assertEqual(self.req("/api/note?id=x")[1]["erreur"], "Unknown note.")
        # La vue de l'IA garde la langue du carnet : c'est ce que l'IA lit vraiment.
        self.assertIn("# Contexte : Labo", self.req("/api/contexte")[1]["texte"])

    def test_code_limite(self):
        codes = [self.req("/api/premier", {"code": "x", "mot_de_passe": self.mdp})[0] for _ in range(11)]
        self.assertEqual(codes, [401] * 10 + [429])

    def test_mot_de_passe_impose(self):
        os.environ["INFRACARNET_MOT_DE_PASSE"] = "Impose-1234"
        s, code = web.creer_serveur(self.c, "127.0.0.1", 0)
        s.server_close()
        self.assertIsNone(code)
        (self.d / "lectures.json").write_text(json.dumps({"env": {"commande": ["env"]}}), encoding="utf-8")
        self.assertNotIn("INFRACARNET_MOT_DE_PASSE", lectures.voir(self.c, "env")[0])

    def test_secret_ecrit_a_la_main(self):
        """Rien ne sort, ni par la page, ni par la commande, ni par le MCP, ni par une panne."""
        (self.d / "fiches" / "main.md").write_text("---\nnom: Main\nmot de passe: Abcdef123!\n---\n\nmdp=Abcdef123!\n", encoding="utf-8")
        (self.d / "journal" / "2026-01-01-0000-main.md").write_text("---\ntitre: password=Abcdef123!\nfiches: main\n---\n\nPIN : Abcdef123!\n", encoding="utf-8")
        (self.d / "taches.json").write_text(json.dumps([{"no": 1, "titre": "token=Abcdef123!", "note": "mdp : Abcdef123!", "etat": "afaire", "qui": "ia", "fiche": "main"}]), encoding="utf-8")
        (self.d / "regles.md").write_text("API_KEY=Abcdef123!", encoding="utf-8")
        self.entrer()
        n = "2026-01-01-0000-main"
        vus = [self.req(u)[1] for u in ("/api/resume", "/api/journal", "/api/note?id=" + n, "/api/fiche?id=main", "/api/contexte")]
        self.assertEqual(self.req("/api/journal?q=Abcdef123")[1]["total"], 0)
        vus += [self.req("/api/tache", {"no": 1, "etat": "encours"})[1], self.req("/api/tache", {"titre": "x", "etat": "password=Abcdef123!"})[1]]
        for nom, a in (("contexte", {}), ("fiche", {"id": "main"}), ("source_fiche", {"id": "main"}), ("chercher", {"mots": "main"}), ("lire_note", {"id": n}), ("taches", {})):
            vus.append(mcp.traiter(self.c, {"id": 1, "method": "tools/call", "params": {"name": nom, "arguments": a}}))
        vus += [self.cli(*a) for a in (("contexte",), ("fiche", "main"), ("lire", n), ("taches",), ("chercher", "main"))]
        err = io.StringIO()
        with contextlib.redirect_stderr(err), mock.patch.object(self.c, "resume", side_effect=RuntimeError("Abcdef123!")):
            vus.append(self.req("/api/resume")[1])
        self.assertIn("RuntimeError", err.getvalue())
        self.assertNotIn("Abcdef123", str(vus) + err.getvalue())
        s = self.c.fiche_source("main")
        self.c.ecrire_fiche("main", s["texte"], s["version"])


if __name__ == "__main__":
    unittest.main()
