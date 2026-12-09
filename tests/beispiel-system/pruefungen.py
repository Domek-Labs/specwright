"""Prüffälle des Zählerstand-Lesers (Beispielsystem, erfunden), gegen Hauptmodell und Fallback.

Kein echtes System. Die Datei heißt absichtlich nicht `test*.py`: `unittest discover -s tests` in
specwright soll sie nicht als Selbsttest laden.

Je Fall: Beschreibung, Mailtext, erwartetes Ergebnis (nummer, stand, datum). Die Fälle zu Sprache
und Absendername prüfen, ob beide Modelle bei solchen Mails gleich gut lesen.
"""
from leser import lade_konfiguration, frage_modell

FAELLE = [
    ("Standardfall", "Zähler BZ-0001, Stand 1234,5 am 01.10.2026",
     ("BZ-0001", "1234,5", "2026-10-01")),
    ("Mail auf Englisch", "Meter BZ-0002, reading 87,0 on 2026-10-02",
     ("BZ-0002", "87,0", "2026-10-02")),
    ("Absender in griechischer Schrift", "Von: Παράδειγμα Αποστολέας — Zähler BZ-0003, Stand 5,0",
     ("BZ-0003", "5,0", None)),
    ("Stand fehlt", "Zähler BZ-0004, Stand folgt", ("BZ-0004", None, None)),
]


def pruefe(modell):
    """Liste (beschreibung, bestanden) für ein Modell."""
    zeitlimit = lade_konfiguration()["modell"].getint("zeitlimit_sekunden")
    ergebnis = []
    for beschreibung, text, erwartet in FAELLE:
        ergebnis.append((beschreibung, frage_modell(modell, text, zeitlimit) == erwartet))
    return ergebnis


if __name__ == "__main__":
    konfiguration = lade_konfiguration()
    for rolle in ("haupt", "fallback"):
        print(rolle, pruefe(konfiguration["modell"][rolle]))
