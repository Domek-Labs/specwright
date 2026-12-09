"""Zählerstand-Leser (Beispielsystem, erfunden): liest Zählernummer, Stand und Datum aus einer Mail.

Kein echtes System — Bestand für die Selbsttests von specwright. Der Modellaufruf ist ein
Platzhalter; angebunden ist kein Dienst.
"""
import configparser
import logging
import os

KONFIGURATION = os.path.join(os.path.dirname(os.path.abspath(__file__)), "konfiguration.ini")
log = logging.getLogger("zaehlerstand-leser")


class ModellFehler(Exception):
    """Das Modell hat nicht oder nicht rechtzeitig geantwortet."""


def lade_konfiguration(pfad=KONFIGURATION):
    parser = configparser.ConfigParser()
    parser.read(pfad, encoding="utf-8")
    return parser


def frage_modell(modell, text, zeitlimit):
    """Platzhalter für den Aufruf eines Sprachmodells; im Beispiel nicht angebunden."""
    raise ModellFehler(f"{modell}: im Beispiel nicht angebunden")


def lies_zaehlerstand(text, konfiguration):
    """(nummer, stand, datum) aus `text`, oder None: dann hält der Leser an, und ein Mensch prüft
    die Mail selbst. Erst das Hauptmodell, bei einem ModellFehler das Fallback-Modell."""
    abschnitt = konfiguration["modell"]
    zeitlimit = abschnitt.getint("zeitlimit_sekunden")
    try:
        return frage_modell(abschnitt["haupt"], text, zeitlimit)
    except ModellFehler as fehler:
        log.warning("Hauptmodell ohne Antwort, Fallback aktiv: %s", fehler)
    try:
        return frage_modell(abschnitt["fallback"], text, zeitlimit)
    except ModellFehler as fehler:
        log.error("Fallback ohne Antwort, angehalten: %s", fehler)
    return None
