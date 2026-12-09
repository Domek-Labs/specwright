#!/usr/bin/env python3
"""Einordnung nach EU AI Act: leitet aus der Tabelle in Baustein `29-einordnung-ai-act` die vorläufige
Klasse ab — nach fester Reihenfolge, gegen den Rechtsstand in `vorlage/recht/ai-act.yaml` im Plugin.
Erste Einschätzung, keine Rechtsberatung.

Vertrag: documents/decisions/0015-einordnung-ai-act.md. Die Ableitung steht nur hier. Das Gate
`einordnung` in scripts/gates.py ruft dieselben Funktionen auf, der Skill `classify` dieses Skript;
keiner von beiden baut sie nach. Im Code steht kein Bereich, kein Fall, keine Frist und kein Datum —
alles das kommt aus dem Rechtsstand.

Aufruf:
    python3 scripts/einordnung.py [--recht <datei>] <baustein-29>
    python3 scripts/einordnung.py [--recht <datei>] --auswahl

Die Tabelle hat die Spalten `Schritt | Antwort | Begründung | Fundstelle` und je Schritt genau eine
Zeile: rolle, verboten, hochrisiko, ausnahme, transparenz, gpai. `Antwort` ist `ja`, `nein` oder
`offen`; bei rolle eine oder mehrere von anbieter, betreiber, einführer, händler (durch Komma
getrennt) oder `offen`; bei hochrisiko `ja: <bereich>[, <bereich>]` mit Bereichen aus `anhang_iii`
oder dem Weg über ein Produkt aus `anhang_i`, bei transparenz `ja: <fall>[, <fall>]` mit Fällen aus
`transparenz_faelle`.

Ableitung, in dieser Reihenfolge:
1. verboten ja → verboten (Art. 5).
2. hochrisiko ja über ein Produkt nach Anhang I → Hochrisiko (Anhang I), gleich was ausnahme sagt;
   die Ausnahme gilt nur für Anhang III. hochrisiko ja über Anhang III: ausnahme nein →
   Hochrisiko (Anhang III, <bereiche>); ausnahme ja und Begründung oder Fundstelle von ausnahme
   nennen Profiling (das Wort, Groß-/Kleinschreibung egal) → Widerspruch; ausnahme ja ohne
   Profiling → fachlich prüfen lassen. Eine Ausnahme ist nie eine Klasse. Hochrisiko kommt mit den
   Pflichtenbereichen, ohne zu bewerten, ob sie erfüllt sind.
3. transparenz ja → Transparenzpflichten (Art. 50), mit den Fällen.
4. sonst → minimales Risiko.
`offen` in einem Schritt, der vor dem entscheidenden geprüft wird, oder in ihm selbst ergibt
fachlich prüfen lassen (Reihenfolge: verboten, hochrisiko, ausnahme nur bei hochrisiko ja,
transparenz). rolle ändert die Klasse nicht. gpai ja oder offen ist ein Hinweis neben der Klasse.

Ausgabe auf stdout, je Zeile `<schlüssel>: <wert>`: `klasse`, `schritt` (der entscheidende),
`pflichten`, je passender Frist aus dem Rechtsstand `frist` (Kennung ist der entscheidende Schritt
oder `<schritt>-<bezug>`; ein Bezug, der mit einem Bereich, einem Fall oder dem Namen einer Liste
beginnt, gilt nur, wenn er gewählt ist), `grund` (nur bei Widerspruch und fachlich prüfen lassen), `transparenz` (die Fälle, `nein`
oder `offen`, gleich welche Klasse), `hinweis: gpai ja|offen` mit den gpai-Fristen, `rechtsstand`
(TT.MM.JJJJ). Mit `--auswahl` statt dessen, was der Skill zur Wahl stellt, je Zeile durch
Tabulator getrennt: `rechtsstand`, `quelle`, je Bereich `bereich <kennung> <name>`, je Fall
`fall <kennung>`. `--recht` ersetzt den Rechtsstand im Plugin, etwa für Tests.

Exit 0 eindeutige Klasse, 1 Widerspruch, 2 Aufruffehler (Meldung auf stderr: Rechtsstand fehlt,
ein Schlüssel fehlt, `stand` ist kein Datum; Tabelle fehlt; ein Schritt ist unbekannt, doppelt oder
fehlt, eine Antwort fehlt oder ist ungültig; ein Bereich oder Fall fehlt oder steht nicht im
Rechtsstand; hochrisiko nein zusammen mit ausnahme ja; ausnahme ja beim Weg über Anhang I),
3 fachlich prüfen lassen.

Für das Gate `einordnung` (scripts/gates.py) stehen hier auch: die Befunde in 29 (`befunde`), in 30
(`befunde_kurz`) und der Abgleich 30 gegen das, was die Tabelle in 29 ableitet (`abgleich_kurz`).
Ausgefüllte 29 und 30 nennen beide `Rechtsstand <Datum>` und „keine Rechtsberatung“ — dieselben
Muster wie das Gate `recht` —, in 30 innerhalb der ersten Inhaltsblöcke, die der Einseiter
zeigt.

Nur Standardbibliothek.
"""
import collections
import datetime
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

import gates  # noqa: E402  (liegt neben diesem Skript)
from zusammenstellen import FELD_BLOECKE, inhaltsbloecke, numbered, parse_subset  # noqa: E402

RECHT = os.path.join(os.path.dirname(SCRIPT_DIR), "vorlage", "recht", "ai-act.yaml")
USAGE = ("Aufruf: python3 scripts/einordnung.py [--recht <datei>] <baustein-29> | "
         "python3 scripts/einordnung.py [--recht <datei>] --auswahl")

SCHRITTE = ("rolle", "verboten", "hochrisiko", "ausnahme", "transparenz", "gpai")
ROLLEN = ("anbieter", "betreiber", "einführer", "händler")
ANTWORTEN = ("ja", "nein", "offen")
OFFEN = "offen"
# Schritte, deren `ja` einen Zusatz trägt (`ja: <a>, <b>`), und die Art des Zusatzes.
ZUSATZ = {"hochrisiko": "Bereich", "transparenz": "Fall"}
# Listen im Rechtsstand, aus denen hochrisiko wählt: Schlüssel und Name in der Klasse. Der Name der
# Liste in einer Frist ist der Schlüssel mit `-` statt `_`.
ANHANG_I, ANHANG_III = "anhang_i", "anhang_iii"

VERBOTEN = "verboten (Art. 5)"
HOCHRISIKO = "Hochrisiko ({})"
TRANSPARENZ = "Transparenzpflichten (Art. 50)"
MINIMAL = "minimales Risiko"
PRUEFEN = "fachlich prüfen lassen"
WIDERSPRUCH = "Widerspruch"

SCHLUESSEL = ("stand", "quelle", "anhang_iii", "anhang_iii_namen", "anhang_i", "anhang_i_namen",
              "transparenz_faelle", "hochrisiko_pflichten", "fristen")
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_FRIST = re.compile(r"^(\S+) ([a-z][a-z-]*)$")
_PROFILING = re.compile(r"(?i)profiling")
# Zeile `Vorläufige Klasse: …`, auch hervorgehoben (`**Vorläufige Klasse:** …`).
_KLASSE = re.compile(r"^[ \t>*_]*Vorläufige Klasse[ \t*_]*:(.*)$")
_LEER = {"", "—", "–", "-", "…"}

# bereiche: Anhang III, produkte: Anhang I, je {kennung: name}.
Recht = collections.namedtuple("Recht", "stand quelle bereiche produkte faelle pflichten fristen")
Zeile = collections.namedtuple("Zeile", "nr antwort zusatz begruendung fundstelle")
Ergebnis = collections.namedtuple("Ergebnis", "klasse schritt pflichten fristen grund exit")


class Aufruffehler(Exception):
    """Exit 2."""


# --- Rechtsstand ---------------------------------------------------------------------------------

def datum(text):
    """Das Datum aus `JJJJ-MM-TT`, sonst None."""
    if not isinstance(text, str) or not _ISO.match(text):
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def lade_recht(pfad=RECHT):
    """Der Rechtsstand als `Recht`. Aufruffehler, wenn die Datei fehlt oder nicht der Teilmenge aus
    0002 folgt, ein Schlüssel fehlt, `stand` kein Datum ist oder eine Liste nicht passt."""
    try:
        felder = parse_subset(numbered(gates.read_text(pfad)), pfad)
    except gates.UsageError as exc:
        raise Aufruffehler(f"Rechtsstand nicht lesbar: {exc}")

    def fehler(text):
        return Aufruffehler(f"Rechtsstand {pfad}: {text}")

    for key in SCHLUESSEL:
        if key not in felder:
            raise fehler(f"Schlüssel `{key}` fehlt")
    werte = {key: felder[key][0] for key in SCHLUESSEL}
    if not isinstance(werte["quelle"], str):
        raise fehler("`quelle` ist kein einzelner Wert")
    stand = datum(werte["stand"])
    if stand is None:
        raise fehler(f"`stand` ist kein Datum JJJJ-MM-TT: {werte['stand']}")
    for key in SCHLUESSEL[2:]:
        if not isinstance(werte[key], list) or not werte[key]:
            raise fehler(f"`{key}` ist keine Liste mit Einträgen")
    for key in (ANHANG_III, ANHANG_I):
        if len(werte[key + "_namen"]) != len(werte[key]):
            raise fehler(f"`{key}_namen` hat nicht so viele Einträge wie `{key}`")
    fristen = []
    for eintrag in werte["fristen"]:
        m = _FRIST.match(eintrag)
        if not m or datum(m.group(1)) is None:
            raise fehler(f"Frist nicht `<JJJJ-MM-TT> <Kennung>`: {eintrag}")
        fristen.append((m.group(1), m.group(2)))
    return Recht(stand, werte["quelle"], dict(zip(werte[ANHANG_III], werte[ANHANG_III + "_namen"])),
                 dict(zip(werte[ANHANG_I], werte[ANHANG_I + "_namen"])), werte["transparenz_faelle"],
                 werte["hochrisiko_pflichten"], fristen)


def listenname(key):
    return key.replace("_", "-")


def fristen_zu(recht, schritt, gewaehlt=()):
    """Die Fristen des Schritts als `<datum> <kennung>`: Kennung `<schritt>` immer; `<schritt>-<bezug>`
    nur, wenn der Bezug mit einem gewählten Bereich oder Fall oder dem Namen seiner Liste beginnt.
    Beginnt er mit keinem Bereich, Fall oder Listennamen, gilt er für den ganzen Schritt."""
    bindbar = set(recht.bereiche) | set(recht.produkte) | set(recht.faelle) \
        | {listenname(ANHANG_III), listenname(ANHANG_I)}
    gewaehlt = set(gewaehlt)
    gewaehlt |= {listenname(ANHANG_III) for x in gewaehlt if x in recht.bereiche}
    gewaehlt |= {listenname(ANHANG_I) for x in gewaehlt if x in recht.produkte}
    result = []
    for tag, kennung in recht.fristen:
        if kennung != schritt and not kennung.startswith(schritt + "-"):
            continue
        bezug = kennung[len(schritt) + 1:]
        gebunden = [b for b in bindbar if bezug == b or bezug.startswith(b + "-")]
        if not gebunden or any(b in gewaehlt for b in gebunden):
            result.append(f"{tag} {kennung}")
    return result


# --- Tabelle -------------------------------------------------------------------------------------

def zelle(cell):
    """Zellinhalt ohne umschließende Hervorhebung, Leerraum zusammengefasst."""
    return " ".join(gates.ohne_hervorhebung(cell).split())


def ist_leer(cell):
    """Leer: nichts, `—`, `–`, `-` oder `…`. Anders als die Leer-Regel aus 0005 ist `offen` hier eine
    Antwort."""
    return zelle(cell) in _LEER


def finde_tabelle(text):
    """(Kopfzeile, {spalte: index oder None}, Zeilen) der ersten Tabelle mit den Spalten Schritt und
    Antwort, außerhalb von Kommentaren und Codeblöcken; sonst None."""
    for kopf_nr, header, rows in gates.tables(gates.visible_lines(text, True)):
        spalten = {name: gates.column(header, name)
                   for name in ("Schritt", "Antwort", "Begründung", "Fundstelle")}
        if spalten["Schritt"] is not None and spalten["Antwort"] is not None:
            return kopf_nr, spalten, rows
    return None


def antwort_lesen(schritt, roh):
    """(Antwort, [Zusatz]) einer Zelle Antwort; ValueError mit dem Grund, wenn sie nicht gilt."""
    text = zelle(roh).casefold()
    if schritt == "rolle":
        if text == OFFEN:
            return OFFEN, []
        teile = [teil.strip() for teil in text.split(",")]
        if any(teil not in ROLLEN for teil in teile) or len(set(teile)) != len(teile):
            raise ValueError(f"ungültige Antwort bei rolle: {zelle(roh)} (erlaubt: "
                             f"{', '.join(ROLLEN)}, auch mehrere durch Komma, oder offen)")
        return ", ".join(teile), []
    antwort, doppelpunkt, rest = text.partition(":")
    antwort = gates.ohne_hervorhebung(antwort)
    if antwort not in ANTWORTEN:
        raise ValueError(f"ungültige Antwort bei {schritt}: {zelle(roh)} (erlaubt: ja, nein, offen)")
    if doppelpunkt and (antwort != "ja" or schritt not in ZUSATZ):
        raise ValueError(f"ungültige Antwort bei {schritt}: {zelle(roh)} (ein Zusatz nach `ja:` "
                         f"nur bei {' und '.join(ZUSATZ)})")
    return antwort, [zelle(teil) for teil in rest.split(",") if zelle(teil)]


def tabelle(text):
    """(Kopfzeile oder None, {schritt: Zeile}, Befunde [(zeile, grund)]). Befunde: ein unbekannter,
    doppelter oder fehlender Schritt, eine fehlende oder ungültige Antwort. Eine Zeile, deren Zellen
    alle leer sind, zählt nicht."""
    gefunden = finde_tabelle(text)
    if gefunden is None:
        return None, {}, []
    kopf_nr, spalten, rows = gefunden
    schritte, befunde = {}, []
    for nr, cells in rows:
        if all(ist_leer(cell) for cell in cells):
            continue

        def wert(spalte):
            index = spalten[spalte]
            return zelle(gates.cell_at(cells, index)) if index is not None else ""

        name = wert("Schritt").casefold()
        if name not in SCHRITTE:
            befunde.append((nr, f"unbekannter Schritt: {name or '(leer)'} (erlaubt: {', '.join(SCHRITTE)})"))
            continue
        if name in schritte:
            befunde.append((nr, f"Schritt doppelt: {name}, auch Zeile {schritte[name].nr}"))
            continue
        antwort, zusatz = None, []
        roh = gates.cell_at(cells, spalten["Antwort"])
        if ist_leer(roh):
            befunde.append((nr, f"Antwort fehlt: {name}"))
        else:
            try:
                antwort, zusatz = antwort_lesen(name, roh)
            except ValueError as exc:
                befunde.append((nr, str(exc)))
        schritte[name] = Zeile(nr, antwort, zusatz, wert("Begründung"), wert("Fundstelle"))
    befunde += [(kopf_nr, f"Schritt fehlt: {name}") for name in SCHRITTE if name not in schritte]
    return kopf_nr, schritte, befunde


def pruefe(schritte, recht):
    """Befunde, die erst der Rechtsstand zeigt: `ja` bei hochrisiko ohne Bereich oder bei transparenz
    ohne Fall, ein Bereich oder Fall, der nicht im Rechtsstand steht, ausnahme ja bei hochrisiko
    nein und ausnahme ja beim Weg über Anhang I. Nur für eine Tabelle ohne Befund aus `tabelle`."""
    befunde = []
    for schritt, art in ZUSATZ.items():
        zeile = schritte[schritt]
        if zeile.antwort != "ja":
            continue
        erlaubt = {**recht.bereiche, **recht.produkte} if schritt == "hochrisiko" else recht.faelle
        if not zeile.zusatz:
            befunde.append((zeile.nr, f"{schritt}: ja ohne {art} (`ja: <{art.lower()}>`, "
                                      f"zur Wahl: einordnung.py --auswahl)"))
        befunde += [(zeile.nr, f"{art} nicht im Rechtsstand: {x}")
                    for x in zeile.zusatz if x not in erlaubt]
    if schritte["hochrisiko"].antwort == "nein" and schritte["ausnahme"].antwort == "ja":
        befunde.append((schritte["ausnahme"].nr, "ausnahme ja bei hochrisiko nein"))
    produkte = [x for x in schritte["hochrisiko"].zusatz if x in recht.produkte]
    if produkte and schritte["ausnahme"].antwort == "ja":
        befunde.append((schritte["ausnahme"].nr, f"ausnahme ja bei {', '.join(produkte)}: die Ausnahme "
                                                 f"gilt nur für Bereiche nach Anhang III"))
    return befunde


# --- Ableitung -----------------------------------------------------------------------------------

def ableiten(schritte, recht):
    """Die vorläufige Klasse als `Ergebnis`, nach der Reihenfolge oben. Nur für eine Tabelle ohne
    Befund aus `tabelle` und `pruefe`."""
    def antwort(schritt):
        return schritte[schritt].antwort

    def pruefen(schritt, grund):
        return Ergebnis(PRUEFEN, schritt, [], [], grund, 3)

    if antwort("verboten") == "ja":
        return Ergebnis(VERBOTEN, "verboten", [], fristen_zu(recht, "verboten"), None, 0)
    if antwort("verboten") == OFFEN:
        return pruefen("verboten", "verboten offen")
    if antwort("hochrisiko") == OFFEN:
        return pruefen("hochrisiko", "hochrisiko offen")
    if antwort("hochrisiko") == "ja":
        zusatz = schritte["hochrisiko"].zusatz
        produkte = [x for x in zusatz if x in recht.produkte]
        bereiche = [x for x in zusatz if x in recht.bereiche]
        teile = (["Anhang I"] if produkte else []) + ([f"Anhang III, {', '.join(bereiche)}"] if bereiche else [])
        hochrisiko = Ergebnis(HOCHRISIKO.format("; ".join(teile)), "hochrisiko", list(recht.pflichten),
                              fristen_zu(recht, "hochrisiko", zusatz), None, 0)
        ausnahme = schritte["ausnahme"]
        if produkte or ausnahme.antwort == "nein":
            return hochrisiko
        if ausnahme.antwort == OFFEN:
            return pruefen("ausnahme", "ausnahme offen")
        if _PROFILING.search(f"{ausnahme.begruendung} {ausnahme.fundstelle}"):
            return Ergebnis(WIDERSPRUCH, "ausnahme", [], [], "Ausnahme von Hochrisiko, aber Profiling "
                            "natürlicher Personen genannt", 1)
        return pruefen("ausnahme", "Ausnahme von Hochrisiko, eine Ausnahme ist keine Klasse")
    if antwort("transparenz") == OFFEN:
        return pruefen("transparenz", "transparenz offen")
    if antwort("transparenz") == "ja":
        faelle = schritte["transparenz"].zusatz
        return Ergebnis(TRANSPARENZ, "transparenz", list(faelle), fristen_zu(recht, "transparenz", faelle),
                        None, 0)
    return Ergebnis(MINIMAL, "transparenz", [], [], None, 0)


def ausgabe(ergebnis, schritte, recht):
    """Die Zeilen auf stdout."""
    zeilen = [f"klasse: {ergebnis.klasse}", f"schritt: {ergebnis.schritt}",
              f"pflichten: {', '.join(ergebnis.pflichten) or '—'}"]
    zeilen += [f"frist: {frist}" for frist in ergebnis.fristen]
    if ergebnis.grund:
        zeilen.append(f"grund: {ergebnis.grund}")
    transparenz = schritte["transparenz"]
    zeilen.append("transparenz: " + (", ".join(transparenz.zusatz) if transparenz.antwort == "ja"
                                     else transparenz.antwort))
    gpai = schritte["gpai"].antwort
    if gpai != "nein":
        zeilen.append(f"hinweis: gpai {gpai}")
        if gpai == "ja":
            zeilen += [f"frist: {frist}" for frist in fristen_zu(recht, "gpai")]
    zeilen.append(f"rechtsstand: {recht.stand:%d.%m.%Y}")
    return zeilen


def auswahl(recht):
    """Die Zeilen für `--auswahl`."""
    zeilen = [f"rechtsstand\t{recht.stand:%d.%m.%Y}", f"quelle\t{recht.quelle}"]
    zeilen += [f"bereich\t{kennung}\t{name}"
               for kennung, name in list(recht.bereiche.items()) + list(recht.produkte.items())]
    return zeilen + [f"fall\t{fall}" for fall in recht.faelle]


# --- Gate einordnung (gerufen von scripts/gates.py) ---------------------------------------------

def klassenzeile(text):
    """(Zeile, Klasse wie geschrieben) der ersten Zeile `Vorläufige Klasse: …` außerhalb von
    Kommentaren und Codeblöcken, sonst None."""
    for nr, line in enumerate(gates.visible_lines(text, True), 1):
        m = _KLASSE.match(line)
        if m:
            return nr, zelle(m.group(1))
    return None


def vergleich(klasse):
    """Vergleichsform einer Klasse: ohne Hervorhebung, Leerraum zusammengefasst, casefold, ohne Punkt
    am Ende."""
    return gates.normalize_wert(klasse).rstrip(".").rstrip()


def ausgefuellt(text):
    """True, wenn in 29 etwas eingetragen ist: eine Zeile Vorläufige Klasse oder eine Tabellenzeile
    mit mehr als dem Schritt. Die leere Vorlage ist nicht ausgefüllt."""
    if klassenzeile(text):
        return True
    gefunden = finde_tabelle(text)
    if gefunden is None:
        return False
    _, spalten, rows = gefunden
    return any(not ist_leer(cell) for _, cells in rows
               for index, cell in enumerate(cells) if index != spalten["Schritt"])


def ableitung(text, recht_pfad=RECHT):
    """(Kopfzeile oder None, {schritt: Zeile}, Befunde, Ergebnis oder None) für 29: das Ergebnis von
    `ableiten`, wenn `tabelle` und `pruefe` keinen Befund haben. Ein Rechtsstand, der fehlt oder
    kaputt ist, ist ein Aufruffehler."""
    kopf_nr, schritte, found = tabelle(text)
    if kopf_nr is None or found:
        return kopf_nr, schritte, found, None
    recht = lade_recht(recht_pfad)
    found = pruefe(schritte, recht)
    return kopf_nr, schritte, found, None if found else ableiten(schritte, recht)


def rechtshinweise(text, nr):
    """Befunde an Zeile `nr`, wenn `Rechtsstand <Datum>` oder „keine Rechtsberatung“ fehlt — dieselben
    Muster wie das Gate `recht`."""
    return [(nr, f"{teil} fehlt") for teil in gates.fehlende_rechtshinweise(text)]


def befunde(text, recht_pfad=RECHT):
    """Befunde (zeile, grund) des Gates in 29, nur wenn ausgefüllt: die Befunde aus `tabelle` und
    `pruefe`, `rolle offen`, eine fehlende Tabelle, ein Widerspruch, eine fehlende Zeile Vorläufige
    Klasse oder eine, die nicht zum Ergebnis von `ableiten` passt, und ein fehlender Rechtsstand oder
    Hinweis „keine Rechtsberatung“."""
    if not ausgefuellt(text):
        return []
    kopf_nr, schritte, found, ergebnis = ableitung(text, recht_pfad)
    klasse = klassenzeile(text)
    found = list(found)
    if kopf_nr is None:
        found.append((klasse[0], "Tabelle Schritt | Antwort | Begründung | Fundstelle fehlt"))
    elif ergebnis is not None and ergebnis.exit == 1:
        found.append((schritte[ergebnis.schritt].nr, f"{WIDERSPRUCH}: {ergebnis.grund}"))
    elif klasse is None:
        found.append((kopf_nr, "Vorläufige Klasse fehlt"
                      + (f" (einordnung.py: {ergebnis.klasse})" if ergebnis else "")))
    elif ergebnis is not None and vergleich(klasse[1]) != vergleich(ergebnis.klasse):
        found.append((klasse[0], f"Vorläufige Klasse passt nicht zur Tabelle (einordnung.py: {ergebnis.klasse})"))
    found += rechtshinweise(text, klasse[0] if klasse else kopf_nr)
    rolle = schritte.get("rolle")
    if rolle is not None and rolle.antwort == OFFEN:
        found.append((rolle.nr, "rolle offen"))
    return sorted(found)


def erste_zeile(text):
    """Die erste Zeile mit Inhalt — außer Kopf, Überschriften, Kommentaren und Codeblöcken — oder None:
    So ist 30 ausgefüllt."""
    for nr, line in enumerate(gates.visible_lines(text, True), 1):
        if line.strip() and not line.lstrip().startswith("#"):
            return nr
    return None


def befunde_kurz(text30):
    """Befunde (zeile, grund) des Gates in einem ausgefüllten 30: `Rechtsstand <Datum>` und „keine
    Rechtsberatung“ stehen darin, und zwar in den ersten FELD_BLOECKE Inhaltsblöcken — nur die zeigt
    der Einseiter (0014)."""
    nr = erste_zeile(text30)
    if nr is None:
        return []
    klasse = klassenzeile(text30)
    nr = klasse[0] if klasse else nr
    found = rechtshinweise(text30, nr)
    if not found:
        bloecke = [block for _, block, _, _, _ in inhaltsbloecke(text30)][:FELD_BLOECKE]
        if gates.fehlende_rechtshinweise("\n".join(bloecke)):
            found.append((nr, f"Rechtsstand und „keine Rechtsberatung“ nicht in den ersten "
                              f"{FELD_BLOECKE} Blöcken (nur die zeigt der Einseiter)"))
    return found


def abgleich_kurz(text29, text30, recht_pfad=RECHT):
    """Befunde (zeile in 30, grund): Ein ausgefülltes 30 nennt die Klasse, die `ableiten` aus der
    Tabelle in 29 im selben Ordner gewinnt, und auch 29 selbst nennt sie. Ein Befund ist auch: 29 fehlt
    (`text29` None), ist nicht ausgefüllt, lässt sich nicht ableiten oder hat einen Widerspruch. 29
    ohne 30 prüft der Aufrufer nicht."""
    nr = erste_zeile(text30)
    if nr is None:
        return []
    kurz = klassenzeile(text30)
    nr = kurz[0] if kurz else nr
    if text29 is None:
        return [(nr, f"{gates.EINORDNUNG_KURZ} ohne {gates.EINORDNUNG} im selben Ordner")]
    if kurz is None:
        return [(nr, "Vorläufige Klasse fehlt")]
    if not ausgefuellt(text29):
        return [(nr, f"{gates.EINORDNUNG} ist nicht ausgefüllt")]
    _, _, _, ergebnis = ableitung(text29, recht_pfad)
    if ergebnis is None:
        return [(nr, f"Tabelle in {gates.EINORDNUNG} lässt sich nicht ableiten")]
    if ergebnis.exit == 1:
        return [(nr, f"{WIDERSPRUCH} in {gates.EINORDNUNG}: {ergebnis.grund}")]
    found = []
    if vergleich(kurz[1]) != vergleich(ergebnis.klasse):
        found.append((nr, f"Vorläufige Klasse passt nicht zur Tabelle in {gates.EINORDNUNG} "
                          f"(einordnung.py: {ergebnis.klasse})"))
    voll = klassenzeile(text29)
    if voll is None or vergleich(voll[1]) != vergleich(ergebnis.klasse):
        found.append((nr, f"Vorläufige Klasse in {gates.EINORDNUNG} passt nicht zur Tabelle "
                          f"(einordnung.py: {ergebnis.klasse})"))
    return found


# --- Aufruf --------------------------------------------------------------------------------------

def parse_args(argv):
    recht, pfad, nur_auswahl = RECHT, None, False
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--recht":
            if i + 1 >= len(argv):
                raise Aufruffehler("--recht ohne Datei")
            recht = argv[i + 1]
            i += 2
            continue
        if arg == "--auswahl":
            nur_auswahl = True
        elif arg.startswith("--"):
            raise Aufruffehler(f"unbekannte Option: {arg}")
        elif pfad is not None:
            raise Aufruffehler("mehr als ein Baustein angegeben")
        else:
            pfad = arg
        i += 1
    if nur_auswahl == (pfad is not None):
        raise Aufruffehler("genau eins von beiden: <baustein-29> oder --auswahl")
    return recht, pfad, nur_auswahl


def run(argv):
    """(Zeilen für stdout, Exit)."""
    recht_pfad, pfad, nur_auswahl = parse_args(argv)
    recht = lade_recht(recht_pfad)
    if nur_auswahl:
        return auswahl(recht), 0
    try:
        text = gates.read_text(pfad)
    except gates.UsageError as exc:
        raise Aufruffehler(str(exc))
    kopf_nr, schritte, found = tabelle(text)
    if kopf_nr is None:
        raise Aufruffehler(f"{pfad}: keine Tabelle mit den Spalten Schritt und Antwort")
    found = found or pruefe(schritte, recht)
    if found:
        raise Aufruffehler("\n".join(f"{pfad}:{nr}: {grund}" for nr, grund in sorted(found)))
    ergebnis = ableiten(schritte, recht)
    return ausgabe(ergebnis, schritte, recht), ergebnis.exit


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        zeilen, code = run(argv)
    except Aufruffehler as exc:
        for line in str(exc).split("\n"):
            print(f"einordnung.py: {line}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    for line in zeilen:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
