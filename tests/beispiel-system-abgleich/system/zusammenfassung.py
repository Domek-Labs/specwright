"""Zusammenfassung einer Mail (Beispielsystem, erfunden): ein Satz zum Inhalt der Mail für den
Menschen, der den gelesenen Zählerstand bestätigt.

Kein echtes System — Bestand für die Selbsttests von specwright. Der Modellaufruf ist ein
Platzhalter; angebunden ist kein Dienst.
"""
from leser import ModellFehler, frage_modell

MODELL = "beispielmodell-d"


def fasse_zusammen(text, konfiguration):
    """Ein Satz zum Inhalt von `text`, oder None, wenn das Modell nicht antwortet."""
    zeitlimit = konfiguration["modell"].getint("zeitlimit_sekunden")
    try:
        return frage_modell(MODELL, text, zeitlimit)
    except ModellFehler:
        return None
