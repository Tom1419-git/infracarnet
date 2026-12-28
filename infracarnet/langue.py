"""Français et anglais. Le texte français du code sert de clé, l'anglais est dans `anglais.py`.

Une phrase s'écrit T("Tâche {no} créée", no=3). Un test vérifie que chacune a sa traduction.
"""
from __future__ import annotations

import contextlib
import contextvars
import os

from .anglais import EN

LANGUES = ("fr", "en")
_courante = contextvars.ContextVar("langue", default="fr")


def langue():
    return _courante.get()


def choisir(x):
    _courante.set(x)


@contextlib.contextmanager
def parler(x):
    """Change la langue le temps d'un bloc."""
    jeton = _courante.set(x)
    try:
        yield
    finally:
        _courante.reset(jeton)


def T(s, **k):
    s = EN.get(s, s) if langue() == "en" else s
    return s.format(**k) if k else s


def N(s):
    """Marque une phrase à traduire plus tard, au moment de l'afficher."""
    return s


def lire(s):
    """« fr_CH.UTF-8 », « en-GB », « EN » : rend fr ou en, sinon rien."""
    s = str(s or "").strip().lower()[:2]
    return s if s in LANGUES else None


def du_systeme():
    """La langue du terminal. Un système sans langue réglée (Docker, cron) ne dit rien ; une autre langue donne l'anglais."""
    v = next((os.environ[k] for k in ("LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(k)), "")
    return lire(v) or (None if v.split(".")[0] in ("", "C", "POSIX") else "en")
