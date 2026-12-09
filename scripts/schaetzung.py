#!/usr/bin/env python3
"""Schätzung: die Positionstabelle in Baustein 21 nachrechnen — Raster, Spannen, Summen, Pauschale.

Vertrag: documents/decisions/0019-schaetzmodus.md (Modus `--estimate` des Skills `create`, baut auf
documents/decisions/0012-bestand-und-eingangsdokumente.md auf). Die Rechenregeln stehen nur
hier; der Skill übernimmt die Summen aus diesem Skript und rechnet nie selbst.

Aufruf:
    python3 scripts/schaetzung.py [--summen] [--vorhaben <vorhaben.yaml>] <baustein-21>

`<baustein-21>` ist der geschriebene Baustein (`documents/bausteine/21-aufwand-kalkulation.md`)
oder sein Vorschlag (`documents/vorschlaege/21-aufwand-kalkulation.md`). Ohne `--vorhaben` gilt
`vorhaben.yaml` im Elternordner des Ordners, in dem die Datei liegt — also `documents/vorhaben.yaml`.

**Die Einheit** steht dort im Block `schaetzung:` (YAML-Teilmenge 0002 mit einem Block, 0019):

    schaetzung:
      zeit: eigen-mit-ki            (oder: konventionell)
      raster: 0,25                  (Personentage; Komma oder Punkt)
      pauschale: 10 %               (Projektbegleitung in Prozent der Zwischensumme; 0 erlaubt)
      kalibrierung: [Beispielprojekt Alpha, Beispielprojekt Beta]   (oder ein Wert, etwa keine)

Fehlt der Block oder eines der vier Felder, ist das ein Aufruffehler: Ohne Einheit gibt es keine
Zahl, die sich prüfen ließe.

**Die Positionstabelle** ist die Tabelle mit den Spalten `Pos.`, `Inhalt`, `Annahme`, `Ansatz PT`
und `Spanne PT`. Eine Zeile mit Eintrag in `Pos.` ist eine Position; eine Zeile ohne ihn ist eine
Summenzeile, wenn `Inhalt` mit `Zwischensumme`, `Projektbegleitung` oder `Summe` beginnt.
`Ansatz PT` ist eine Zahl, `Spanne PT` zwei Zahlen mit `–`, `-` oder `bis` dazwischen. Markierungen
(`[Annahme]`, …) und Hervorhebung in einer Zelle zählen nicht. Die Regeln:

- Jeder Ansatz und jede Spannengrenze ist ein Vielfaches des Rasters.
- Untere Grenze ≤ Ansatz ≤ obere Grenze.
- Zwischensumme = Summe der Positionen, je für Ansatz, untere und obere Grenze.
- Projektbegleitung = Pauschale × Zwischensumme, je Wert auf das Raster gerundet, die Hälfte nach
  oben.
- Summe = Zwischensumme + Projektbegleitung.
- Die Zeile `Summe` gibt es immer; `Zwischensumme` und `Projektbegleitung` gibt es, wenn die
  Pauschale über 0 liegt. Jede steht höchstens einmal da.

**Die Stufentabelle** (optional) hat die Spalten `Stufe`, `Positionen`, `Ansatz PT` und
`Spanne PT`; `Positionen` nennt die Einträge aus `Pos.`, mit Komma getrennt. Jede Position steht in
genau einer Stufe, und je Stufe sind Ansatz und Spanne die Summe ihrer Positionen. Die
Projektbegleitung gehört zu keiner Stufe. Weitere Spalten wie `Frist` sind frei; das Skript prüft
sie nicht.

Je Befund eine Zeile `datei:zeile: schaetzung: <grund>: <zeile>` auf stdout. Exit 0 sauber,
1 mindestens ein Befund, 2 Aufruffehler (Meldung auf stderr).

Mit `--summen` werden nur die Positionen geprüft; sind sie sauber, stehen auf stdout die Werte der
Summenzeilen und Stufen, wie sie in den Baustein gehören (Exit 0), sonst die Befunde (Exit 1).

Nur Standardbibliothek.
"""
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

import gates  # noqa: E402  (liegt neben diesem Skript)
from gates import UsageError  # noqa: E402
from zusammenstellen import numbered, parse_subset  # noqa: E402

REGEL = "schaetzung"
BAUSTEIN = "21-aufwand-kalkulation"
VORHABEN_NAME = "vorhaben.yaml"
BLOCK = "schaetzung"
ZEITEN = ("eigen-mit-ki", "konventionell")
FELDER = ("zeit", "raster", "pauschale", "kalibrierung")

POS, INHALT, ANNAHME, ANSATZ, SPANNE = "Pos.", "Inhalt", "Annahme", "Ansatz PT", "Spanne PT"
POSITIONS_SPALTEN = (POS, INHALT, ANNAHME, ANSATZ, SPANNE)
STUFE, POSITIONEN = "Stufe", "Positionen"
STUFEN_SPALTEN = (STUFE, POSITIONEN, ANSATZ, SPANNE)
ZWISCHENSUMME, PROJEKTBEGLEITUNG, SUMME = "Zwischensumme", "Projektbegleitung", "Summe"
# Reihenfolge der Prüfung: „Zwischensumme“ vor „Summe“, sonst träfe das kürzere Wort zuerst.
SUMMENWOERTER = (ZWISCHENSUMME, PROJEKTBEGLEITUNG, SUMME)

USAGE = ("Aufruf: python3 scripts/schaetzung.py [--summen] [--vorhaben <vorhaben.yaml>] "
         "<baustein-21>")

_ZAHL = r"\d+(?:[.,]\d+)?"
_ZAHL_ZELLE = re.compile(rf"^({_ZAHL})(?:[ \t]*PT)?$")
_SPANNE_ZELLE = re.compile(rf"^({_ZAHL})[ \t]*(?:–|—|-|bis)[ \t]*({_ZAHL})(?:[ \t]*PT)?$")
_PROZENT = re.compile(rf"^({_ZAHL})[ \t]*%?$")
_MARKIERUNG = re.compile(r"(?i)\[[ \t]*(?:gemessen|annahme|offen)(?::[^\]]*)?\]"
                         r"|`(?:gemessen|annahme|offen)`")


# --- Einheit aus vorhaben.yaml -------------------------------------------------------------------

def zahl(text):
    """Decimal aus `1,25` oder `1.25`; None, wenn es keine Zahl ist."""
    try:
        return Decimal(text.replace(",", "."))
    except InvalidOperation:
        return None


def lies_einheit(path):
    """{feld: wert} aus dem Block `schaetzung:`; `raster` und `pauschale` als Decimal."""
    if not os.path.isfile(path):
        raise UsageError(f"{VORHABEN_NAME} fehlt: {path}")
    fields = parse_subset(numbered(gates.read_text(path)), path, bloecke=True)
    if BLOCK not in fields or not isinstance(fields[BLOCK][0], dict):
        raise UsageError(f"{path}: Block `{BLOCK}:` fehlt — die Einheit (zeit, raster, pauschale, "
                         f"kalibrierung) steht fest, bevor geschätzt wird")
    block, block_nr = fields[BLOCK]
    fehlend = [f for f in FELDER if f not in block]
    if fehlend:
        raise UsageError(f"{path}:{block_nr}: im Block `{BLOCK}:` fehlt {', '.join(fehlend)}")
    einheit = {}
    zeit, nr = block["zeit"]
    if zeit not in ZEITEN:
        raise UsageError(f"{path}:{nr}: unbekannte zeit: {zeit} (erlaubt: {', '.join(ZEITEN)})")
    einheit["zeit"] = zeit
    raw, nr = block["raster"]
    m = _ZAHL_ZELLE.match(raw) if isinstance(raw, str) else None
    raster = zahl(m.group(1)) if m else None
    if raster is None or raster <= 0:
        raise UsageError(f"{path}:{nr}: raster ist keine Zahl über 0: {raw}")
    einheit["raster"] = raster
    raw, nr = block["pauschale"]
    m = _PROZENT.match(raw) if isinstance(raw, str) else None
    pauschale = zahl(m.group(1)) if m else None
    if pauschale is None or pauschale > 100:
        raise UsageError(f"{path}:{nr}: pauschale ist kein Prozentwert von 0 bis 100: {raw}")
    einheit["pauschale"] = pauschale
    kalibrierung, nr = block["kalibrierung"]
    if not kalibrierung:
        raise UsageError(f"{path}:{nr}: kalibrierung ist leer (etwa `keine` eintragen)")
    einheit["kalibrierung"] = kalibrierung
    return einheit


# --- Zahlen in Zellen ----------------------------------------------------------------------------

def rein(cell):
    """Zellinhalt ohne Markierungen und umschließende Hervorhebung."""
    return gates.ohne_hervorhebung(_MARKIERUNG.sub("", cell))


def ansatz_aus(cell):
    m = _ZAHL_ZELLE.match(rein(cell))
    return zahl(m.group(1)) if m else None


def spanne_aus(cell):
    m = _SPANNE_ZELLE.match(rein(cell))
    return (zahl(m.group(1)), zahl(m.group(2))) if m else None


def fmt(wert):
    """Deutsche Schreibweise mit mindestens einer Nachkommastelle: 7,5 — 0,75 — 2,0."""
    text = format(wert.normalize(), "f")
    if "." not in text:
        text += ".0"
    return text.replace(".", ",")


def fmt_prozent(wert):
    """Prozent ohne überflüssige Nachkommastelle: 10 — 12,5."""
    return format(wert.normalize(), "f").replace(".", ",")


def fmt_spanne(spanne):
    return f"{fmt(spanne[0])}–{fmt(spanne[1])}"


def runden(wert, raster):
    """Auf ein Vielfaches des Rasters, die Hälfte nach oben."""
    return (wert / raster).quantize(Decimal(1), rounding=ROUND_HALF_UP) * raster


def im_raster(wert, raster):
    return wert % raster == 0


# --- Prüfung -------------------------------------------------------------------------------------

class Werte:
    """Ansatz und Spanne einer Zeile oder einer Summe."""

    def __init__(self, ansatz, unten, oben):
        self.ansatz, self.unten, self.oben = ansatz, unten, oben

    def __add__(self, other):
        return Werte(self.ansatz + other.ansatz, self.unten + other.unten, self.oben + other.oben)

    def __eq__(self, other):
        return (self.ansatz, self.unten, self.oben) == (other.ansatz, other.unten, other.oben)

    def text(self):
        return f"Ansatz {fmt(self.ansatz)}, Spanne {fmt_spanne((self.unten, self.oben))}"


NULL = Werte(Decimal(0), Decimal(0), Decimal(0))


def summenwort(inhalt):
    text = rein(inhalt)
    for wort in SUMMENWOERTER:
        if re.match(rf"(?i){wort}(?![^\W_])", text):
            return wort
    return None


def zeile_lesen(cells, cols, raster, found, nr):
    """Werte einer Zeile; Befunde zu Form, Raster und Spanne kommen nach `found`. None, wenn eine
    Zahl fehlt."""
    ansatz = ansatz_aus(gates.cell_at(cells, cols[ANSATZ]))
    spanne = spanne_aus(gates.cell_at(cells, cols[SPANNE]))
    if ansatz is None:
        found.append((nr, f"Ansatz keine Zahl ({gates.cell_at(cells, cols[ANSATZ]) or 'leer'})"))
    if spanne is None:
        found.append((nr, f"Spanne nicht in der Form von–bis "
                          f"({gates.cell_at(cells, cols[SPANNE]) or 'leer'})"))
    if ansatz is None or spanne is None:
        return None
    unten, oben = spanne
    if not im_raster(ansatz, raster):
        found.append((nr, f"Ansatz {fmt(ansatz)} nicht im Raster {fmt(raster)}"))
    for grenze in (unten, oben):
        if not im_raster(grenze, raster):
            found.append((nr, f"Spannengrenze {fmt(grenze)} nicht im Raster {fmt(raster)}"))
    if unten > oben:
        found.append((nr, f"Spanne {fmt_spanne(spanne)} verkehrt (untere Grenze über der oberen)"))
    elif oben < ansatz:
        found.append((nr, f"Spanne {fmt_spanne(spanne)} unter dem Ansatz {fmt(ansatz)}"))
    elif unten > ansatz:
        found.append((nr, f"Spanne {fmt_spanne(spanne)} über dem Ansatz {fmt(ansatz)}"))
    return Werte(ansatz, unten, oben)


def spalten(header, namen):
    return {name: gates.column(header, name) for name in namen}


def pruefen(text, einheit, nur_positionen=False):
    """Liefert (Befunde [(zeile, grund)], Summen [(name, Werte, zusatz)])."""
    raster, pauschale = einheit["raster"], einheit["pauschale"]
    lines = gates.visible_lines(text, True)
    tabellen = list(gates.tables(lines))
    found = []
    positionstabellen = [t for t in tabellen
                         if gates.column(t[1], POS) is not None
                         and gates.column(t[1], ANSATZ) is not None]
    if not positionstabellen:
        return [(1, f"keine Positionstabelle mit den Spalten {', '.join(POSITIONS_SPALTEN)}")], []
    for header_nr, _, _ in positionstabellen[1:]:
        found.append((header_nr, "zweite Positionstabelle — es gibt genau eine"))
    header_nr, header, rows = positionstabellen[0]
    cols = spalten(header, POSITIONS_SPALTEN)
    fehlend = [name for name, col in cols.items() if col is None]
    if fehlend:
        return found + [(header_nr, f"Spalte {name} fehlt") for name in fehlend], []

    positionen = {}  # Pos. → Werte
    summenzeilen = {}  # Summenwort → (zeile, Werte oder None)
    lesbar = True
    for nr, cells in rows:
        pos = rein(gates.cell_at(cells, cols[POS]))
        if pos:
            werte = zeile_lesen(cells, cols, raster, found, nr)
            if pos in positionen:
                found.append((nr, f"Pos. {pos} doppelt"))
            if werte is None:
                lesbar = False
            else:
                positionen[pos] = werte
            continue
        wort = summenwort(gates.cell_at(cells, cols[INHALT]))
        if wort is None:
            found.append((nr, f"Zeile ohne Pos. und ohne {', '.join(SUMMENWOERTER)} am Anfang "
                              f"von Inhalt"))
            continue
        if nur_positionen:
            continue
        if wort in summenzeilen:
            found.append((nr, f"Summenzeile {wort} doppelt"))
            continue
        summenzeilen[wort] = (nr, zeile_lesen(cells, cols, raster, found, nr))
    if not positionen and lesbar:
        found.append((header_nr, "Positionstabelle ohne Position"))
    if not lesbar or not positionen:
        return sorted(found), []

    zwischen = NULL
    for werte in positionen.values():
        zwischen = zwischen + werte
    anteil = pauschale / 100
    begleitung = Werte(runden(zwischen.ansatz * anteil, raster),
                       runden(zwischen.unten * anteil, raster),
                       runden(zwischen.oben * anteil, raster))
    summe = zwischen + begleitung
    zusatz = (f"{fmt_prozent(pauschale)} % der Zwischensumme, je Wert auf {fmt(raster)} gerundet, "
              f"die Hälfte nach oben")
    summen = [(ZWISCHENSUMME, zwischen, "Summe der Positionen"),
              (PROJEKTBEGLEITUNG, begleitung, zusatz),
              (SUMME, summe, "Zwischensumme und Projektbegleitung")]

    stufen = stufen_pruefen(tabellen, positionen, found, vergleichen=not nur_positionen)
    summen += stufen
    if nur_positionen:
        return sorted(found), summen

    pflicht = (ZWISCHENSUMME, PROJEKTBEGLEITUNG, SUMME) if pauschale > 0 else (SUMME,)
    for name, soll, _ in summen[:3]:
        if name not in summenzeilen:
            if name in pflicht:
                found.append((header_nr, f"Summenzeile {name} fehlt (erwartet {soll.text()})"))
            continue
        nr, ist = summenzeilen[name]
        if ist is None or ist == soll:
            continue
        if name == PROJEKTBEGLEITUNG:
            found.append((nr, f"Pauschale falsch: {fmt_prozent(pauschale)} % von "
                              f"{zwischen.text()} ergibt {soll.text()}, steht {ist.text()}"))
        else:
            found.append((nr, f"Summenzeile {name} falsch: erwartet {soll.text()}, "
                              f"steht {ist.text()}"))
    return sorted(found), summen


def stufen_pruefen(tabellen, positionen, found, vergleichen=True):
    """Die Stufentabelle, wenn es sie gibt: Befunde nach `found`, Rückgabe [(name, Werte, zusatz)]
    der Sollwerte je Stufe. Ohne `vergleichen` (bei `--summen`) bleiben Ansatz und Spanne der
    Stufen ungeprüft — sie kommen ja erst aus dieser Ausgabe."""
    stufentabellen = [t for t in tabellen if gates.column(t[1], STUFE) is not None
                      and gates.column(t[1], POSITIONEN) is not None]
    if not stufentabellen:
        return []
    for header_nr, _, _ in stufentabellen[1:]:
        found.append((header_nr, "zweite Stufentabelle — es gibt höchstens eine"))
    header_nr, header, rows = stufentabellen[0]
    cols = spalten(header, STUFEN_SPALTEN)
    fehlend = [name for name, col in cols.items() if col is None]
    if fehlend:
        found += [(header_nr, f"Spalte {name} fehlt") for name in fehlend]
        return []
    zugeordnet = {}
    soll_je_stufe = []
    for nr, cells in rows:
        name = rein(gates.cell_at(cells, cols[STUFE]))
        liste = [p.strip() for p in rein(gates.cell_at(cells, cols[POSITIONEN])).split(",")
                 if p.strip()]
        soll = NULL
        for pos in liste:
            if pos not in positionen:
                found.append((nr, f"Position {pos} gibt es in der Positionstabelle nicht"))
                continue
            if pos in zugeordnet:
                found.append((nr, f"Position {pos} steht schon in Stufe {zugeordnet[pos]}"))
                continue
            zugeordnet[pos] = name
            soll = soll + positionen[pos]
        soll_je_stufe.append((f"{STUFE} {name}", soll, f"Positionen {', '.join(liste)}"))
        if not vergleichen:
            continue
        ansatz = ansatz_aus(gates.cell_at(cells, cols[ANSATZ]))
        spanne = spanne_aus(gates.cell_at(cells, cols[SPANNE]))
        if ansatz is None or spanne is None:
            found.append((nr, f"Stufe {name}: Ansatz oder Spanne keine Zahl (erwartet "
                              f"{soll.text()})"))
        elif Werte(ansatz, *spanne) != soll:
            found.append((nr, f"Stufensumme {name} falsch: erwartet {soll.text()}, steht "
                              f"{Werte(ansatz, *spanne).text()}"))
    for pos in positionen:
        if pos not in zugeordnet:
            found.append((header_nr, f"Position {pos} steht in keiner Stufe"))
    return soll_je_stufe


# --- Aufruf --------------------------------------------------------------------------------------

def parse_args(argv):
    summen = False
    vorhaben = None
    pfade = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--summen":
            summen = True
        elif arg == "--vorhaben":
            if i + 1 >= len(argv):
                raise UsageError("--vorhaben ohne Datei")
            vorhaben = argv[i + 1]
            i += 1
        elif arg.startswith("--"):
            raise UsageError(f"unbekannte Option: {arg}")
        else:
            pfade.append(arg)
        i += 1
    if len(pfade) != 1:
        raise UsageError("genau ein Baustein 21 erwartet")
    return summen, vorhaben, pfade[0]


def run(argv):
    """Liefert (Befundzeilen, Summenzeilen)."""
    summen_modus, vorhaben, path = parse_args(argv)
    if not os.path.isfile(path):
        raise UsageError(f"Datei fehlt: {path}")
    text = gates.read_text(path)
    kennung = gates.baustein_of(text)
    if kennung is not None and kennung != BAUSTEIN:
        raise UsageError(f"{path}: Baustein {kennung} statt {BAUSTEIN}")
    if vorhaben is None:
        vorhaben = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(path))),
                                VORHABEN_NAME)
    einheit = lies_einheit(vorhaben)
    found, summen = pruefen(text, einheit, nur_positionen=summen_modus)
    original = text.split("\n")
    befunde = [f"{path}:{nr}: {REGEL}: {grund}: {original[nr - 1].rstrip(chr(13)).strip()}"
               for nr, grund in found]
    if not summen_modus or befunde:
        return befunde, []
    return [], [f"{name}: {werte.text()} ({zusatz})" for name, werte, zusatz in summen]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        befunde, summen = run(argv)
    except UsageError as exc:
        print(f"schaetzung.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    for line in befunde + summen:
        print(line)
    return 1 if befunde else 0


if __name__ == "__main__":
    sys.exit(main())
