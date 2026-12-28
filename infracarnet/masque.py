"""Filtre qui masque ce qui ressemble à un secret. Un filet de sécurité, pas une garantie."""
from __future__ import annotations

import re

from .langue import T

_CLE = r"[A-Za-z0-9_.-]*(?:token|secret|passw(?:or)?d|passwd|passphrase|mots?[_-]de[_-]passe|mdp|pwd|api[_-]?key|apikey|webhook|private[_-]?key|auth[_-]?key|credential|jwt)[A-Za-z0-9_-]*"
_AFFECT = re.compile(r"""(?i)(["'`]?\b%s["'`]?\s*[=:]\s*["'`]?)([A-Za-z0-9+/_\-.!@#%%^&*~=]{8,})""" % _CLE)
_MOTIFS = [re.compile(x) for x in (
    r"(?s)-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)",
    r"\b\d{8,10}:[A-Za-z0-9_-]{30,}",
    r"(?<=/api/push/)[A-Za-z0-9]{6,}",
    r"(?<=/api/webhooks/)[^\s\"'`]+",
    r"(?<=hc-ping\.com/)[A-Za-z0-9-]{8,}",
    r"(?<=://)[^/\s:@\"'${}`]+:[^/\s:@\"'${}`]+(?=@)",
    r"\$2[aby]\$\d\d\$[./A-Za-z0-9]{50,}|\$argon2[^\s\"'`]+|\$6\$[^\s\"'`]+",
    r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}(?:\.[A-Za-z0-9_-]+)?",
    r"\b(?:gh[pousr]_|github_pat_|sk-|xox[bap]-|AKIA|AIza|glpat-|GOCSPX-)[A-Za-z0-9_-]{12,}",
    r"(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    r"(?i)(?<!sha256:)(?<![0-9a-f])[0-9a-f]{32,}(?![0-9a-f])",
)]
_SSH = re.compile(r"\b(ssh-(?:ed25519|rsa)) [A-Za-z0-9+/=]{20,}")
_LONG = re.compile(r"(?<![A-Za-z0-9+/_=-])[A-Za-z0-9+_-]{36,}={0,2}(?![A-Za-z0-9+/_=-])")
_PARLE = re.compile(r"(?i)mots? de passe|\bmdp\b|password|passphrase|\bPIN\b|jeton|\btoken|\bsecret|cl[ée]s? (?:api|d.api)|\bapi keys?")
_CITE = re.compile(r"`([^`\n]{4,80})`|«\s*([^»\n]{4,60}?)\s*»|\"([^\"\n]{4,60})\"|\*\*([^*\n]{4,60})\*\*")
_APRES = re.compile(r"(?i)\b(?:mots? de passe|mdp|password|passphrase|code PIN|PIN)\b[^.\n:=]{0,40}[:=][ \t]*[`*«\"]*[ \t]*([^\s`*«»\",;()]{4,})")


def _masque():
    return T("[masqué]")


def _chemin_ou_adresse(v):
    return v.startswith(("/", "~", "$", "http", "-", "[", "{", "<", "#")) or "/" in v


def _cite_suspect(v):
    """Une valeur citée sur une ligne qui parle de mot de passe : un seul bloc, avec chiffre ou symbole, ni chemin, ni adresse, ni nom de fichier."""
    if len(v) < 6 or " " in v or "(" in v or _chemin_ou_adresse(v):
        return False
    if re.fullmatch(r"[\d.:]+", v) or re.search(r"\.[a-z]{2,8}$", v) or re.fullmatch(r"v?\d[\d.]*\w?", v):
        return False
    if re.fullmatch(r"[A-Z][A-Z0-9_]+|[a-z][a-z0-9_]*(?:[-_.:@][a-z0-9_]+)*", v) and not re.search(r"[a-z]\d{3,}", v):
        return False
    return bool(re.search(r"\d", v) and re.search(r"[A-Za-z]", v)) or bool(re.search(r"[!@#%&*?]", v))


def _cites(txt):
    out = set()
    for ligne in txt.split("\n"):
        if _PARLE.search(ligne):
            for m in _CITE.finditer(ligne):
                v = next(g for g in m.groups() if g).strip().strip("`*")
                if _cite_suspect(v):
                    out.add(v)
    return out


def _apres(m):
    """« mot de passe : valeur » : masque toute valeur avec un chiffre ou un symbole. « mot de passe : voir le coffre » reste lisible."""
    v = m.group(1).rstrip(".")
    if _chemin_ou_adresse(v) or not re.search(r"[\d!@#%&?$^+]", v):
        return m.group(0)
    return m.group(0)[:m.start(1) - m.start(0)] + _masque() + m.group(1)[len(v):]


def _affect(m):
    v = m.group(2)
    if v.startswith(("/", "http", "os.")) or re.fullmatch(r"[a-z_.-]+|[A-Z_]+", v):
        return m.group(0)
    return m.group(1) + _masque()


def _long(m):
    v = m.group(0)
    return _masque() if all(sum(f(c) for c in v) >= 4 for f in (str.isdigit, str.isupper, str.islower)) else v


def masquer(txt):
    txt, m = str(txt or ""), _masque()
    for v in sorted(_cites(txt), key=len, reverse=True):
        txt = txt.replace(v, m)
    for motif in _MOTIFS:
        txt = motif.sub(m, txt)
    txt = _SSH.sub(r"\1 " + m, txt)
    txt = _APRES.sub(_apres, txt)
    txt = _AFFECT.sub(_affect, txt)
    return _LONG.sub(_long, txt)
