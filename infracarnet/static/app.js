"use strict";
const $ = (s) => document.querySelector(s);
const page = $("#page");
let R = null; // résumé du carnet : fiches, tâches, états

/* ---------- outils ---------- */
// Tout passe par du texte, jamais par du HTML : une note ne peut pas injecter de code.
function el(nom, attrs, ...enfants) {
  const e = document.createElement(nom);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === false || v == null) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "value") e.value = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  e.append(...enfants.flat().filter((x) => x != null && x !== false));
  return e;
}
async function api(chemin, corps) {
  let r;
  try {
    r = await fetch(chemin, corps ? { method: "POST", headers: { "Content-Type": "application/json", "X-Infracarnet": "1" }, body: JSON.stringify(corps) } : {});
  } catch { throw new Error("Le serveur ne répond pas."); }
  const d = await r.json().catch(() => ({}));
  if (r.status === 401 && chemin !== "/api/connexion" && chemin !== "/api/premier") { await connexion(); throw new Error("Session terminée : reconnectez-vous."); }
  if (!r.ok) throw new Error(d.erreur || "Erreur " + r.status);
  return d;
}
let minuteur;
function avis(t) { $("#avis").textContent = t; clearTimeout(minuteur); minuteur = setTimeout(() => ($("#avis").textContent = ""), 4000); }
function montrer(...x) { page.replaceChildren(...x.flat().filter(Boolean)); }
const lienFiche = (i) => { const f = R.fiches.find((x) => x.id === i); return f ? el("a", { href: "#/fiche/" + i }, f.nom) : i; };
const virgules = (L) => L.flatMap((x, i) => (i ? [", ", x] : [x]));
const champ = (nom, controle) => el("label", {}, nom, controle);
const choixFiche = (v) => el("select", { name: "fiche" }, el("option", { value: "" }, "Aucune"), R.fiches.map((f) => el("option", { value: f.id, selected: f.id === v }, f.nom)));

function formulaire(enfants, bouton, envoyer) {
  const err = el("p", { class: "erreur", role: "alert" });
  const b = el("button", {}, bouton);
  return el("form", {
    onsubmit: async (ev) => {
      ev.preventDefault(); err.textContent = ""; b.disabled = true;
      try { await envoyer(Object.fromEntries(new FormData(ev.target))); } catch (e) { err.textContent = e.message; }
      b.disabled = false;
    },
  }, enfants, err, b);
}

/* ---------- petit rendu Markdown ---------- */
function enLigne(t) {
  return t.split(/(`[^`]+`|\*\*[^*]+\*\*|https?:\/\/[^\s<>)"»]+)/).map((x, i) => {
    if (i % 2 === 0) return x;
    if (x[0] === "`") return el("code", {}, x.slice(1, -1));
    if (x[0] === "*") return el("strong", {}, x.slice(2, -2));
    return el("a", { href: x, rel: "noreferrer noopener", target: "_blank" }, x);
  });
}
function markdown(t) {
  const out = el("div", { class: "texte" });
  let liste = null, para = null, bloc = null;
  for (const l of t.split("\n")) {
    if (l.startsWith("```")) { if (bloc) { out.append(el("pre", {}, bloc.join("\n"))); bloc = null; } else bloc = []; liste = para = null; continue; }
    if (bloc) { bloc.push(l); continue; }
    let m;
    if (!l.trim()) { liste = para = null; }
    else if ((m = l.match(/^(#{1,6})\s+(.*)/))) { out.append(el(m[1].length < 3 ? "h2" : "h3", {}, enLigne(m[2]))); liste = para = null; }
    else if ((m = l.match(/^\s*([-*]|\d+[.)])\s+(.*)/))) {
      const genre = /\d/.test(m[1]) ? "ol" : "ul";
      if (!liste || liste.localName !== genre) { liste = el(genre); out.append(liste); }
      liste.append(el("li", {}, enLigne(m[2]))); para = null;
    }
    else if (/^\s*\|/.test(l)) { if (!para || para.localName !== "pre") { para = el("pre"); out.append(para); } para.append(l + "\n"); liste = null; }
    else if (liste && /^\s/.test(l)) liste.lastChild.append(" ", ...enLigne(l.trim()));
    else { if (!para || para.localName !== "p") { para = el("p"); out.append(para); } else para.append(" "); para.append(...enLigne(l.trim())); liste = null; }
  }
  if (bloc) out.append(el("pre", {}, bloc.join("\n")));
  return out;
}

/* ---------- connexion ---------- */
async function connexion() {
  $("header").hidden = true;
  if ((await api("/api/etat")).nouveau) return premier();
  const mdp = el("input", { type: "password", name: "mot_de_passe", autocomplete: "current-password", required: true });
  montrer(el("div", { class: "connexion" }, el("img", { src: "/icone.svg", alt: "" }), el("h1", {}, "Infracarnet"),
    formulaire([champ("Mot de passe", mdp)], "Se connecter", async (d) => { await api("/api/connexion", d); await demarrer(); })));
  mdp.focus();
}
function premier() {
  const secret = (nom) => el("input", { type: "password", name: nom, autocomplete: "new-password", required: true, minlength: 10, maxlength: 500 });
  const code = el("input", { name: "code", autocomplete: "one-time-code", autocapitalize: "none", spellcheck: "false", required: true });
  montrer(el("div", { class: "connexion" }, el("img", { src: "/icone.svg", alt: "" }), el("h1", {}, "Bienvenue"), el("p", {}, "Choisissez le mot de passe de votre carnet."),
    formulaire([champ("Code à usage unique", code), el("p", { class: "doux" }, "Il est affiché là où Infracarnet a démarré : dans le terminal, ou avec docker compose logs."),
      champ("Mot de passe, 10 caractères au moins", secret("mot_de_passe")), champ("Le même, encore une fois", secret("encore"))], "Ouvrir mon carnet", async (d) => {
      if (d.mot_de_passe !== d.encore) throw new Error("Les deux mots de passe ne sont pas identiques.");
      await api("/api/premier", { code: d.code, mot_de_passe: d.mot_de_passe }); await demarrer();
    })));
  code.focus();
}
$("#sortir").addEventListener("click", async () => { try { await api("/api/deconnexion", {}); await connexion(); } catch (e) { avis(e.message); } });

/* ---------- fiches ---------- */
function vueFiches() {
  const zones = new Map();
  for (const f of R.fiches) { const z = f.zone || "Sans zone"; if (!zones.has(z)) zones.set(z, []); zones.get(z).push(f); }
  montrer(el("div", { class: "barre" }, el("h1", {}, "Fiches"), el("a", { class: "bouton", href: "#/modifier/" }, "Nouvelle fiche")),
    !R.fiches.length && el("p", {}, "Aucune fiche. Commencez par votre machine principale : à quoi elle sert, comment on y accède, ce qui tourne dessus."),
    [...zones].map(([z, L]) => el("section", {}, el("h2", {}, z), el("div", { class: "grille" }, L.map((f) =>
      el("a", { class: "carte", href: "#/fiche/" + f.id }, el("strong", {}, f.nom), f.arret && el("span", { class: "marque" }, "Arrêt volontaire"),
        el("p", {}, f.resume || ""), f.ip && el("p", { class: "doux" }, f.ip)))))));
}
async function vueFiche(i) {
  const f = R.fiches.find((x) => x.id === i);
  if (!f) return montrer(el("h1", {}, "Fiche introuvable"), el("a", { href: "#/fiches" }, "Toutes les fiches"));
  const j = await api("/api/journal?fiche=" + encodeURIComponent(i));
  const enfants = R.fiches.filter((x) => x.parent === i), taches = R.taches.filter((t) => t.fiche === i && t.etat !== "fait");
  const ligne = (n, v) => (v && v.length ? [el("dt", {}, n), el("dd", {}, v)] : []);
  montrer(el("div", { class: "barre" }, el("h1", {}, f.nom), el("a", { class: "bouton discret", href: "#/modifier/" + i }, "Modifier")),
    f.arret && el("p", { class: "marque" }, "Arrêt volontaire : " + f.arret), f.resume && el("p", {}, f.resume),
    el("dl", {}, ligne("Identifiant", i), ligne("Adresse", f.ip), ligne("Accès", f.acces), ligne("SSH", f.ssh), ligne("Tourne sur", f.parent && [lienFiche(f.parent)]),
      ligne("Héberge", virgules(enfants.map((x) => lienFiche(x.id)))), ligne("Services", f.services.join(", ")),
      ligne("Liens", virgules(f.liens.map(([a, b]) => el("span", {}, lienFiche(a), " vers ", lienFiche(b))))), ligne("Sauvegarde", f.sauvegarde)),
    f.corps && markdown(f.corps),
    taches.length > 0 && [el("h2", {}, "Tâches ouvertes"), el("ul", { class: "liste" }, taches.map(carteTache))],
    el("h2", {}, "Derniers travaux"), j.entrees.length ? el("ul", { class: "liste" }, j.entrees.slice(0, 8).map(carteNote)) : el("p", { class: "doux" }, "Rien pour l'instant."));
}
const MODELE = "---\nnom: \nzone: \nresume: \nip: \nacces: \nparent: \nservices: \nliens: \nsauvegarde: \narret: \n---\n\n";
async function vueModifier(i) {
  const s = i ? await api("/api/fiche?id=" + encodeURIComponent(i)) : { texte: MODELE, version: "" };
  montrer(el("h1", {}, i ? "Modifier la fiche" : "Nouvelle fiche"),
    el("p", { class: "doux" }, "Seul le nom est obligatoire. Aucun mot de passe ici : ils vont dans un gestionnaire de mots de passe."),
    formulaire([
      !i && champ("Identifiant : lettres minuscules, chiffres et tirets", el("input", { name: "id", required: true, pattern: "[a-z0-9][a-z0-9\\-]*", maxlength: 90, placeholder: "mon-serveur" })),
      champ("Contenu", el("textarea", { class: "source", name: "texte", spellcheck: "false", value: s.texte })),
    ].filter(Boolean), "Enregistrer", async (d) => {
      const r = await api("/api/fiche", { id: i || d.id, texte: d.texte, version: s.version });
      R = await api("/api/resume"); avis("Fiche enregistrée"); location.hash = "#/fiche/" + r.id;
    }));
}

/* ---------- journal ---------- */
function carteNote(e) {
  return el("li", {}, el("a", { class: "carte", href: "#/note/" + e.id }, el("strong", {}, e.titre),
    el("span", { class: "doux" }, [e.date + " " + e.heure, e.auteur, e.fiches.join(", ")].filter((x) => x.trim()).join(" · ")), e.extrait && el("p", {}, e.extrait)));
}
async function vueJournal() {
  const res = el("ul", { class: "liste" }), total = el("p", { class: "doux", role: "status" }), suite = el("button", { class: "discret", hidden: true }, "Notes plus anciennes");
  const q = el("input", { type: "search", "aria-label": "Chercher dans le journal", placeholder: "Chercher dans le journal" });
  let debut = 0, tour = 0;
  async function charger(plus) {
    const t = ++tour;
    if (!plus) debut = 0;
    try {
      const d = await api("/api/journal?" + new URLSearchParams({ q: q.value, debut }));
      if (t !== tour) return;
      if (!plus) res.replaceChildren();
      res.append(...d.entrees.map(carteNote)); debut += d.entrees.length;
      total.textContent = d.total + (d.total > 1 ? " notes" : " note"); suite.hidden = debut >= d.total;
    } catch (e) { avis(e.message); }
  }
  let attente;
  q.addEventListener("input", () => { clearTimeout(attente); attente = setTimeout(() => charger(false), 200); });
  suite.addEventListener("click", () => charger(true));
  montrer(el("h1", {}, "Journal"),
    el("details", {}, el("summary", {}, "Ajouter une note"), formulaire([
      champ("Titre", el("input", { name: "titre", required: true, maxlength: 160 })),
      champ("Ce qui a été fait et vérifié", el("textarea", { name: "corps" })),
      el("div", { class: "deux" }, champ("Fiche concernée", choixFiche()), champ("Comment revenir en arrière", el("input", { name: "retour" }))),
    ], "Ajouter", async (d) => { const r = await api("/api/note", { titre: d.titre, corps: d.corps, retour: d.retour, fiches: d.fiche }); avis("Note ajoutée"); location.hash = "#/note/" + r.id; })),
    q, total, res, suite);
  await charger(false);
}
async function vueNote(i) {
  const e = await api("/api/note?id=" + encodeURIComponent(i));
  montrer(el("p", {}, el("a", { href: "#/journal" }, "Journal")), el("h1", {}, e.titre),
    el("p", { class: "doux" }, `${e.date} ${e.heure}, ${e.auteur}`), e.fiches.length > 0 && el("p", {}, "Concerne : ", virgules(e.fiches.map(lienFiche))),
    markdown(e.corps), e.retour && [el("h2", {}, "Revenir en arrière"), el("p", {}, enLigne(e.retour))]);
}

/* ---------- tâches ---------- */
function carteTache(t) {
  return el("li", { class: "carte tache" },
    el("div", {}, el("strong", {}, t.titre), t.prio === "haute" && el("span", { class: "marque" }, "Priorité haute "),
      el("span", { class: "doux" }, `n° ${t.no}, pour ${t.qui === "ia" ? "une IA" : R.proprietaire}`, t.fiche && ", ", t.fiche && lienFiche(t.fiche)), t.note && el("p", {}, t.note)),
    el("div", {}, el("select", {
      "aria-label": "État de la tâche " + t.titre,
      onchange: async (ev) => { try { await api("/api/tache", { no: t.no, etat: ev.target.value }); await rafraichir(); avis("Tâche mise à jour"); } catch (e) { avis(e.message); ev.target.value = t.etat; } },
    }, Object.entries(R.etats).map(([k, v]) => el("option", { value: k, selected: k === t.etat }, v)))));
}
function vueTaches() {
  const ouvertes = R.taches.filter((t) => t.etat !== "fait"), finies = R.taches.filter((t) => t.etat === "fait").reverse();
  montrer(el("h1", {}, "Tâches"),
    el("details", {}, el("summary", {}, "Ajouter une tâche"), formulaire([
      champ("Titre", el("input", { name: "titre", required: true, maxlength: 160 })), champ("Détail", el("input", { name: "note", maxlength: 900 })),
      el("div", { class: "deux" }, champ("Pour", el("select", { name: "qui" }, el("option", { value: "moi" }, R.proprietaire), el("option", { value: "ia" }, "Une IA"))),
        champ("Fiche", choixFiche()), champ("Priorité", el("select", { name: "prio" }, el("option", { value: "" }, "Normale"), el("option", { value: "haute" }, "Haute")))),
    ], "Ajouter", async (d) => { await api("/api/tache", d); await rafraichir(); avis("Tâche ajoutée"); })),
    ouvertes.length ? el("ul", { class: "liste" }, ouvertes.map(carteTache)) : el("p", {}, "Aucune tâche ouverte."),
    finies.length > 0 && [el("h2", {}, "Terminées"), el("ul", { class: "liste" }, finies.slice(0, 30).map(carteTache))]);
}

/* ---------- vue de l'IA ---------- */
async function vueContexte() {
  const { texte } = await api("/api/contexte");
  montrer(el("div", { class: "barre" }, el("h1", {}, "Vue de l'IA"), el("button", {
    class: "discret",
    onclick: async () => { try { await navigator.clipboard.writeText(texte); avis("Copié"); } catch { avis("Copie impossible ici : sélectionnez le texte à la main."); } },
  }, "Copier")), el("p", { class: "doux" }, "Ce texte est donné à l'IA au début de chaque session. Vous pouvez aussi le coller dans n'importe quelle discussion."), el("pre", {}, texte));
}

/* ---------- navigation ---------- */
const VUES = { fiches: vueFiches, fiche: vueFiche, modifier: vueModifier, journal: vueJournal, note: vueNote, taches: vueTaches, contexte: vueContexte };
const SECTION = { fiche: "fiches", modifier: "fiches", note: "journal" };
async function aller() {
  if (!R) return;
  const [, nom = "fiches", id = ""] = location.hash.split("/");
  const vue = Object.hasOwn(VUES, nom) ? nom : "fiches";
  for (const a of document.querySelectorAll("nav a")) {
    if (a.hash === "#/" + (SECTION[vue] || vue)) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  }
  try { await VUES[vue](decodeURIComponent(id)); } catch (e) { if (!$("header").hidden) montrer(el("h1", {}, "Un problème est survenu"), el("p", {}, e.message)); }
}
async function rafraichir() { R = await api("/api/resume"); await aller(); }
async function demarrer() {
  R = await api("/api/resume");
  $("header").hidden = false; $("#titre").textContent = R.titre; document.title = R.titre;
  await aller();
}
addEventListener("hashchange", async () => { scrollTo(0, 0); if (R && !$("header").hidden) { try { await rafraichir(); } catch (e) { avis(e.message); } } });
demarrer().catch((e) => { if ($("header").hidden && !page.querySelector("form")) montrer(el("p", { class: "erreur" }, e.message)); });
