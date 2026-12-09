#!/usr/bin/env python3
"""Zusammenstellen: Bausteine einer Zusammenstellung zu einem Dokument für eine Sicht fügen —
mit Sichtprüfung je Baustein und Leckprüfung des fertigen Texts, beides vor jedem Schreiben.

Vertrag: documents/decisions/0009-zusammenstellen.md (Projektaufbau, Prüfreihenfolge,
Gate-Zuordnung, Listenvereinigung, Entfall der Glossar-Prüfung ohne `<D>/glossar.md`). Dazu: Gate
bias je Baustein documents/decisions/0006-bias-pruefung.md, Gate termin
documents/decisions/0007-termine.md, Gates evr-vollstaendig, gehalten-durch und
rangfolge-vollstaendig documents/decisions/0008-werte-im-system.md; die Sicht `intern` warnt bei
Gate-Befunden statt zu blockieren documents/decisions/0010-hooks-und-intern.md; Format `einseiter`
und Dateiname nach der Zusammenstellung documents/decisions/0014-einseiter.md; Gate einordnung mit
dem Abgleich 30 ↔ 29 und Format `vollstaendig` documents/decisions/0015-einordnung-ai-act.md; Feld
`markierungen` mit Lesehilfe und Ausblenden documents/decisions/0016-markierungen-im-export.md;
HTML neben dem Markdown und PDF, wenn ein Browser da ist,
documents/decisions/0017-html-pdf-und-druckbild.md; Feld `zusammenfassung` mit der Seite
„Management Summary“ documents/decisions/0018-management-summary.md; die verbindlichen
Schreibweisen mit Ziffer aus `<D>/glossar.md` sind für `zahl` ausgenommen
documents/decisions/0004-gates-aufruf-und-ausnahmen.md.
Format der Zusammenstellung und der Bausteinköpfe: documents/decisions/0002-vorlage-kopf-und-zuordnung.md.

Aufruf:
    python3 scripts/zusammenstellen.py <zusammenstellung.yaml> [--ausgabe <verzeichnis>]
                                       [--datum JJJJ-MM-TT]

`<D>` ist das Elternverzeichnis des Ordners, in dem die Zusammenstellung liegt. Bausteine:
`<D>/bausteine/<kennung>.md`, Glossar: `<D>/glossar.md`, Projektliste interner Begriffe:
`<D>/intern-begriffe.txt` (optional). Ausgabe ohne `--ausgabe`: `<Elternverzeichnis von D>/ausgabe/`,
Datei `<name>-<datum>.md`, `<name>` ist der Dateiname der Zusammenstellung ohne `.yaml`; Datum ohne
`--datum`: heute.

Daneben entsteht aus demselben fertigen Text `<name>-<datum>.html`, eine eigenständige,
druckfertige Datei (`scripts/ausgabe_html.py`, 0017). Findet das Skript `chromium`,
`chromium-browser` oder `google-chrome` im `PATH`, druckt es daraus headless `<name>-<datum>.pdf`.
Fehlt der Browser oder misslingt der Druck, bleibt es beim HTML mit einem Hinweis
`zusammenstellen.py: pdf: entfällt — …` auf stderr; das ist nie ein Fehler und ändert den Exit
nicht. HTML und PDF entstehen nur, wenn auch das Markdown entsteht, also nach allen Prüfungen.

Mit `format: einseiter` entsteht statt der ganzen Bausteine eine Seite: je Feld aus `felder` eine
Überschrift und darunter höchstens vier Inhaltsblöcke (Absatz, Listenpunkt, Zitat, Tabellenzeile)
der Bausteine aus `feld_a`, `feld_b`, …, je auf einer Zeile mit unveränderten Wörtern, oder genau
`[offen]`. Kein Block steht zweimal auf der Seite: Was ein früheres Feld schon zeigt, überspringt ein
späteres. Sicht-, Leck- und Gate-Prüfung gelten trotzdem für jeden Baustein
aus `bausteine` ganz, wie in einer Zusammenstellung derselben Bausteine.

Mit `format: vollstaendig` bleibt `bausteine` leer (`[]`); genommen wird jeder Baustein unter
`<D>/bausteine/*.md`, dessen `stand` im Kopf nicht `vorlage` ist, in Nummernfolge. `felder` und
`feld_…` gibt es dort nicht.

Das Feld `markierungen` (optional, `zeigen` oder `ausblenden`, Standard `zeigen`) wirkt zuletzt auf
das fertige, geprüfte Dokument, in jedem Format (`fertiger_text`): Bei `zeigen` steht unter dem Titel
eine Lesehilfe mit einem Satz je Markierung (`[gemessen]`, `[Annahme]`, `[offen]`), die im Dokument
vorkommt. Bei `ausblenden` entfallen `[gemessen]` und `[Annahme]` samt überzähligem Leerraum,
`[offen]` wird zum Wort `offen`, und es gibt keine Lesehilfe. Die Leckprüfung sieht den Text davor.

Das Feld `zusammenfassung` (optional, `ja` oder `nein`, Standard `nein`; nicht mit `format: einseiter`)
setzt bei `ja` nach dem Titel (und nach der Lesehilfe) eine Seite `# Management Summary`: wörtliche
Auszüge nach fester Regel (`compose_zusammenfassung`) aus Bausteinen der Zusammenstellung — 01, 30,
22, 09, 18 —, keine eigene Prosa. Sie steht im Dokument, bevor die Leckprüfung läuft, und wird mit
ihm geprüft; im HTML folgt ihr ein Seitenumbruch. Für die Sicht `auftraggeber` liest das Skript
dafür die optionale Liste `auftraggeber: [..]` aus `<D>/vorhaben.yaml`, wenn es die Datei gibt.

Je Befund eine Zeile `datei:zeile: <regel>: <text>`, `datei:zeile` ist die Stelle in der Quelle
(Bausteindatei oder Zusammenstellung). Ein Befund, der blockiert, steht auf stdout. Exit 0 geschrieben
(je geschriebene Datei ihr Pfad auf einer Zeile von stdout: Markdown, HTML, gegebenenfalls PDF),
1 Sicht- oder Leckverstoß (nichts geschrieben), 2 Aufruffehler (Meldung auf
stderr, nichts geschrieben). Gate-Befunde (die Regeln aus `gates.GATES`) blockieren jede Sicht außer
`intern`; bei `intern` warnen sie nur: Sie stehen auf stderr und halten das Schreiben nicht auf.
Sicht-, Codezaun- und Kommentarbefunde blockieren in jeder Sicht.

Fehlt `<D>/glossar.md` (der Pfad existiert nicht), entfällt die Glossar-Prüfung: ein Hinweis
`zusammenstellen.py: glossar: entfällt — …` auf stderr, kein Aufruffehler, alle übrigen Prüfungen wie
sonst. Gibt es den Pfad, ist er aber nicht lesbar (etwa ein Verzeichnis), bleibt es Exit 2.

Nur Standardbibliothek.
"""
import datetime
import html
import os
import re
import sys
import tempfile
import unicodedata

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

import ausgabe_html  # noqa: E402  (liegt neben diesem Skript)
import gates  # noqa: E402  (liegt neben diesem Skript)
from gates import UsageError  # noqa: E402

SICHTEN = ("intern", "auftraggeber", "endkunde")
# Die Arbeitsfassung: hier warnen Gate-Befunde nur (0010). Jede andere Sicht, auch eine später
# hinzukommende, blockiert bei ihnen — es gibt keinen Schalter dafür.
ARBEITSFASSUNG = "intern"
# Startliste des Plugins; die Projektliste <D>/intern-begriffe.txt wird hinzugenommen.
PLUGIN_BEGRIFFE = os.path.join(os.path.dirname(SCRIPT_DIR), "vorlage", "intern-begriffe.txt")
BEGRIFFE_NAME = "intern-begriffe.txt"
SPERR_ORDNER = "bausteine"

USAGE = ("Aufruf: python3 scripts/zusammenstellen.py <zusammenstellung.yaml> "
         "[--ausgabe <verzeichnis>] [--datum JJJJ-MM-TT]")

# Format `einseiter` (0014): Feldnamen in `felder`, je Feld ein Schlüssel `feld_<buchstabe>` in der
# Reihenfolge des Alphabets, höchstens FELD_BLOECKE Inhaltsblöcke je Feld, sonst genau OFFEN.
EINSEITER = "einseiter"
# Format `vollstaendig` (0015): alles Vorhandene, `bausteine` bleibt leer.
VOLLSTAENDIG = "vollstaendig"
VORLAGE_STAND = "vorlage"
FORMATE = (EINSEITER, VOLLSTAENDIG)
FELD_BUCHSTABEN = "abcdefghijklmnopqrstuvwxyz"
FELD_BLOECKE = 4
OFFEN = "[offen]"

# Feld `zusammenfassung` (0018): die Seite „Management Summary“ nach dem Titel. Die Quellbausteine,
# Abschnitte, Tabellenspalten und Höchstmengen stehen hier, nicht in der Zusammenstellung — die
# Auswahl ist eine Regel, kein Gestaltungsfeld (Begründung in 0018).
JA = "ja"
NEIN = "nein"
ZUSAMMENFASSUNG_WERTE = (JA, NEIN)
ZUSAMMENFASSUNG_TITEL = "Management Summary"
ZWECK = "01-zweck"
ZWECK_ABSCHNITTE = ("Wer das Problem hat", "Woran man merkt, dass es gelöst ist")
ZWECK_BLOECKE = 2
EINORDNUNG_KURZ = "30-einordnung-kurz"
EINORDNUNG_ZEILEN = ("Vorläufige Klasse:", "Transparenzpflichten:")
OFFENE_PUNKTE = "22-offene-punkte"
WER_KLAERT = "Wer klärt"
AUFTRAGGEBER_WORT = "Auftraggeber"
OFFENE_PUNKTE_ZEILEN = 5
ZULIEFERUNGEN = "09-zulieferungen"
DATUM_SPALTE = "Datum"
TERMINE_ZEILEN = 5
RISIKEN = "18-risiken"
RISIKEN_ABSCHNITT = "Was das Vorhaben sicher scheitern ließe"
RISIKEN_BLOECKE = 2
# Überschriften der Punkte auf der Seite, in dieser Reihenfolge.
PUNKT_ZWECK = "Worum es geht"
PUNKT_EINORDNUNG = "Einordnung EU AI Act"
PUNKT_OFFEN = "Was zu tun ist"
PUNKT_TERMINE = "Termine"
PUNKT_RISIKEN = "Größte Risiken"
VORHABEN_NAME = "vorhaben.yaml"

# Feld `markierungen` (0016): was mit den Markierungen aus 0004 im fertigen Dokument geschieht.
ZEIGEN = "zeigen"
AUSBLENDEN = "ausblenden"
MARKIERUNGEN = (ZEIGEN, AUSBLENDEN)
LESEHILFE_TITEL = "Lesehilfe zu den Markierungen:"
# Je Markierung (Wort in Kleinschreibung) ihr Satz, in dieser Reihenfolge in der Lesehilfe.
LESEHILFE = (
    ("gemessen", "[gemessen] — im Code oder in den Projektdokumenten belegt"),
    ("annahme", "[Annahme] — Aussage aus dem Gespräch, nicht durch eine Datei belegt"),
    ("offen", "[offen] — noch zu klären"),
)
# Eine Markierung wie in 0004 (`[gemessen]`, `[Annahme]`, `[offen]`, Groß-/Kleinschreibung egal,
# das Wort füllt die Klammer) oder in Backticks, dazu die Form mit Doppelpunkt (`[offen: Tag]`).
# Eine Klammerform in Backticks (`` `[gemessen]` ``) zählt samt den Backticks als eine Markierung.
_MARKIERUNG = re.compile(
    r"(?i)`\[(?P<a>gemessen|annahme|offen)(?::(?P<ra>[^\]`\n]*))?\]`"
    r"|\[(?P<b>gemessen|annahme|offen)(?::(?P<rb>[^\]\n]*))?\]"
    r"|`(?P<c>gemessen|annahme|offen)`")


# --- YAML-Teilmenge aus Entscheidung 0002 --------------------------------------------------------

_KEY = re.compile(r"^([a-z_]+): (.*)$")
_ATOM = re.compile(r"^[^\[\]\"',#:{}]+$")
_SCALAR = re.compile(r"^[^\[\]\"'#{}]+$")


_BLOCK = re.compile(r"^([a-z_]+):$")
_UNTERSCHLUESSEL = re.compile(r"^  ([a-z_]+): (.*)$")


def _subset_wert(raw, source, nr):
    """Ein Wert der Teilmenge: `[a, b]` als Liste, sonst ein einzelner Wert."""
    if raw.startswith("["):
        if not raw.endswith("]"):
            raise UsageError(f"{source}:{nr}: Liste nicht auf einer Zeile geschlossen")
        inner = raw[1:-1].strip()
        items = [item.strip() for item in inner.split(",")] if inner else []
        for item in items:
            if not _ATOM.match(item):
                raise UsageError(f"{source}:{nr}: unzulässiger Listenwert {item!r}")
        return items
    if not _SCALAR.match(raw):
        raise UsageError(f"{source}:{nr}: unzulässiger Wert {raw!r}")
    return raw


def parse_subset(lines, source, bloecke=False):
    """Liest `schluessel: wert` und `schluessel: [a, b]` (je mit Zeilennummer ab 1).

    Liefert {schluessel: (wert, zeile)}; alles andere ist ein Aufruffehler.
    `lines` ist eine Liste von (zeilennummer, text).

    Mit `bloecke=True` (nur für `vorhaben.yaml`, Entscheidung 0019) ist zusätzlich ein Block erlaubt:
    eine Zeile `schluessel:` ohne Wert, darunter Zeilen `  unterschluessel: wert`, genau zwei
    Leerzeichen eingerückt, eine Ebene tief. Sein Wert ist {unterschluessel: (wert, zeile)}. Köpfe
    und Zusammenstellungen bleiben flach (0002).
    """
    result = {}
    block = None  # das dict des offenen Blocks
    block_key = None
    for nr, line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        if bloecke and block is not None and line.startswith(" "):
            m = _UNTERSCHLUESSEL.match(line)
            if not m:
                raise UsageError(f"{source}:{nr}: kein `  schluessel: wert` im Block "
                                 f"{block_key}: {line!r}")
            key, raw = m.group(1), m.group(2).strip()
            if key in block:
                raise UsageError(f"{source}:{nr}: Schlüssel doppelt: {block_key}.{key}")
            block[key] = (_subset_wert(raw, source, nr), nr)
            continue
        if block is not None and not block:
            raise UsageError(f"{source}:{result[block_key][1]}: Block {block_key} ohne Einträge")
        block = None
        m = _BLOCK.match(line) if bloecke else None
        if m:
            key = m.group(1)
            if key in result:
                raise UsageError(f"{source}:{nr}: Schlüssel doppelt: {key}")
            block, block_key = {}, key
            result[key] = (block, nr)
            continue
        m = _KEY.match(line)
        if not m:
            raise UsageError(f"{source}:{nr}: kein `schluessel: wert`: {line!r}")
        key, raw = m.group(1), m.group(2).strip()
        if key in result:
            raise UsageError(f"{source}:{nr}: Schlüssel doppelt: {key}")
        result[key] = (_subset_wert(raw, source, nr), nr)
    if block is not None and not block:
        raise UsageError(f"{source}:{result[block_key][1]}: Block {block_key} ohne Einträge")
    return result


def numbered(text):
    return [(nr, line.rstrip("\r")) for nr, line in enumerate(text.split("\n"), 1)]


def read_zusammenstellung(path):
    """Liefert (titel, zeile von titel, sicht, bausteine, einseiter, vollstaendig, markierungen,
    zusammenfassung); `einseiter` ist None oder (zeile von felder, [(feldname, [kennung, ...], zeile
    von feld_<buchstabe>), ...]); `vollstaendig` ist True bei `format: vollstaendig` — dann ist
    `bausteine` leer; `markierungen` ist ein Wert aus MARKIERUNGEN, ohne das Feld ZEIGEN (0016);
    `zusammenfassung` ist die Zeile des Felds bei `zusammenfassung: ja`, sonst None (0018)."""
    fields = parse_subset(numbered(gates.read_text(path)), path)
    for key in ("titel", "sicht", "bausteine"):
        if key not in fields:
            raise UsageError(f"{path}: Feld `{key}` fehlt")
    titel, titel_nr = fields["titel"]
    sicht, _ = fields["sicht"]
    bausteine, _ = fields["bausteine"]
    if not isinstance(titel, str):
        raise UsageError(f"{path}: `titel` ist kein einzelner Wert")
    if not isinstance(sicht, str) or sicht not in SICHTEN:
        raise UsageError(f"{path}: unbekannte sicht: {sicht} (erlaubt: {', '.join(SICHTEN)})")
    if not isinstance(bausteine, list):
        raise UsageError(f"{path}: `bausteine` ist keine Liste")
    for kennung in bausteine:
        # Eine Kennung ist ein Dateiname, kein Pfad: `../x` oder `a/b` verlassen <D>/bausteine/.
        if "/" in kennung or "\\" in kennung or kennung in (".", ".."):
            raise UsageError(f"{path}: unzulässige Kennung (Pfad statt Name): {kennung}")
    vollstaendig = fields.get("format", (None, 0))[0] == VOLLSTAENDIG
    if vollstaendig and bausteine:
        raise UsageError(f"{path}: mit `format: {VOLLSTAENDIG}` bleibt `bausteine` leer — genommen "
                         f"wird jeder Baustein, dessen `stand` nicht `{VORLAGE_STAND}` ist")
    markierungen, markierungen_nr = fields.get("markierungen", (ZEIGEN, 0))
    if not isinstance(markierungen, str) or markierungen not in MARKIERUNGEN:
        raise UsageError(f"{path}:{markierungen_nr}: unbekannter Wert für markierungen: {markierungen} "
                         f"(erlaubt: {', '.join(MARKIERUNGEN)})")
    zusammenfassung, zusammenfassung_nr = fields.get("zusammenfassung", (NEIN, 0))
    if not isinstance(zusammenfassung, str) or zusammenfassung not in ZUSAMMENFASSUNG_WERTE:
        raise UsageError(f"{path}:{zusammenfassung_nr}: unbekannter Wert für zusammenfassung: "
                         f"{zusammenfassung} (erlaubt: {', '.join(ZUSAMMENFASSUNG_WERTE)})")
    einseiter = read_einseiter(path, fields, bausteine)
    if einseiter is not None and zusammenfassung == JA:
        raise UsageError(f"{path}:{zusammenfassung_nr}: `zusammenfassung: {JA}` gibt es nicht mit "
                         f"`format: {EINSEITER}` — der Einseiter ist selbst die eine Seite")
    return (titel, titel_nr, sicht, bausteine, einseiter, vollstaendig, markierungen,
            zusammenfassung_nr if zusammenfassung == JA else None)


def read_einseiter(path, fields, bausteine):
    """Die Felder eines Einseiters (0014), oder None ohne `format`. Jeder Fehler ist ein Aufruffehler:
    unbekanntes `format`, `felder` fehlt oder ist leer, mehr Namen als Buchstaben, ein Schlüssel
    `feld_<buchstabe>` fehlt, gehört zu keinem Namen oder nennt einen Baustein, der nicht in
    `bausteine` steht oder doppelt ist."""
    feld_keys = sorted(key for key in fields if key.startswith("feld_"))
    if "format" not in fields or fields["format"][0] == VOLLSTAENDIG:
        if "felder" in fields or feld_keys:
            raise UsageError(f"{path}: `felder` und `feld_…` gibt es nur mit `format: {EINSEITER}`")
        return None
    form, form_nr = fields["format"]
    if not isinstance(form, str) or form not in FORMATE:
        raise UsageError(f"{path}:{form_nr}: unbekanntes format: {form} (erlaubt: {', '.join(FORMATE)})")
    if "felder" not in fields:
        raise UsageError(f"{path}: Feld `felder` fehlt (format: {EINSEITER})")
    namen, namen_nr = fields["felder"]
    if not isinstance(namen, list) or not namen:
        raise UsageError(f"{path}:{namen_nr}: `felder` ist keine Liste mit Namen")
    if len(namen) > len(FELD_BUCHSTABEN):
        raise UsageError(f"{path}:{namen_nr}: `felder` hat zu viele Einträge: {len(namen)}, "
                         f"höchstens {len(FELD_BUCHSTABEN)}")
    schluessel = [f"feld_{buchstabe}" for buchstabe in FELD_BUCHSTABEN[:len(namen)]]
    for key in feld_keys:
        if key not in schluessel:
            raise UsageError(f"{path}:{fields[key][1]}: `{key}` gehört zu keinem Namen in `felder` "
                             f"(erwartet `{schluessel[0]}` bis `{schluessel[-1]}`)")
    felder = []
    for name, key in zip(namen, schluessel):
        if key not in fields:
            raise UsageError(f"{path}: Feld `{key}` fehlt (für {name})")
        kennungen, nr = fields[key]
        if not isinstance(kennungen, list) or not kennungen:
            raise UsageError(f"{path}:{nr}: `{key}` ist keine Liste mit Bausteinen")
        for kennung in kennungen:
            if kennung not in bausteine:
                raise UsageError(f"{path}:{nr}: `{key}` nennt {kennung}, das nicht in `bausteine` steht")
            if kennungen.count(kennung) > 1:
                raise UsageError(f"{path}:{nr}: `{key}` nennt {kennung} doppelt")
        felder.append((name, kennungen, nr))
    return namen_nr, felder


def read_kopf(path, text):
    """Kopf eines Bausteins als {schluessel: (wert, zeile)}; ohne Kopf ein Aufruffehler."""
    lines = numbered(text)
    end = gates.yaml_header_end([line for _, line in lines])
    if end < 0:
        raise UsageError(f"{path}: kein YAML-Kopf")
    return parse_subset(lines[1:end], path)


def bearbeitete_bausteine(project_dir):
    """Für `format: vollstaendig` (0015): die Kennung jedes Bausteins `<D>/bausteine/*.md`, dessen
    `stand` im Kopf nicht `vorlage` ist, in Nummernfolge. Kein Ordner oder ein Kopf, der nicht der
    Teilmenge folgt, ist ein Aufruffehler."""
    directory = os.path.join(project_dir, "bausteine")
    if not os.path.isdir(directory):
        raise UsageError(f"Bausteinordner fehlt: {directory}")
    kennungen = []
    for name in sorted(os.listdir(directory)):
        path = os.path.join(directory, name)
        if name.endswith(".md") and os.path.isfile(path):
            stand = read_kopf(path, gates.read_text(path)).get("stand", (None, 0))[0]
            if stand != VORLAGE_STAND:
                kennungen.append(name[:-len(".md")])
    return kennungen


# --- Zusammenfügen -------------------------------------------------------------------------------

def body_lines(text):
    """Zeilen eines Bausteins ohne YAML-Kopf und ohne HTML-Kommentare, als (zeile, text).

    Eine Zeile, die nur aus Kommentar bestand, entfällt, ebenso eine Leerzeile, die dadurch auf
    eine Leerzeile folgen würde; Leerzeilen am Anfang und Ende entfallen.
    """
    lines = numbered(text)
    end = gates.yaml_header_end([line for _, line in lines])
    out = []
    in_comment = False
    after_drop = False
    for nr, line in lines[end + 1:]:
        stripped, in_comment = gates.scan_comments(line, in_comment, keep_width=False)
        if line.strip() and not stripped.strip():
            after_drop = True
            continue
        if after_drop and not stripped.strip() and out and not out[-1][1].strip():
            continue
        after_drop = False
        out.append((nr, stripped))
    while out and not out[0][1].strip():
        out.pop(0)
    while out and not out[-1][1].strip():
        out.pop()
    return out


def compose(yaml_path, titel, titel_nr, parts):
    """Liefert [(text, quelldatei, quellzeile)] — jede Zeile des fertigen Dokuments mit Herkunft."""
    title, _ = gates.scan_comments(titel, False, keep_width=False)
    doc = [(f"# {title.strip()}", yaml_path, titel_nr)]
    for path, text in parts:
        doc.append(("", yaml_path, titel_nr))
        doc.extend((line, path, nr) for nr, line in body_lines(text))
    return doc


# --- Einseiter (0014) -----------------------------------------------------------------------------

_UEBERSCHRIFT = re.compile(r"^ {0,3}#{1,6}(?:[ \t]|$)")
# Trennlinie (`---`, `***`, `___`) und Unterstreichung einer Überschrift (`===`, `---`).
_LINIE = re.compile(r"^ {0,3}([-*_=])(?:[ \t]*\1){2,}[ \t]*$")
_UNTERSTRICH = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
_PLATZHALTER = re.compile(r"^\[offen(?::.*)?\]$", re.I)
_LISTENPUNKT = re.compile(r"^ {0,3}(?:[-*+]|\d{1,9}[.)])(?:[ \t]|$)")
_ZITAT = re.compile(r"^ {0,3}>")
_ZITATZEICHEN = re.compile(r"^>[ \t]?")


def inhaltsbloecke(text):
    """Die Inhaltsblöcke eines Bausteins in ihrer Reihenfolge, als (zeile, text, von, bis, tabelle).

    Ein Block ist ein Absatz (aufeinanderfolgende nicht leere Zeilen außerhalb von Listen und
    Tabellen), ein Listenpunkt mit seinen Folgezeilen, ein Zitat (Zeilen mit `>`) oder eine
    Tabellenzeile. `text` sind seine Zeilen, je ohne Leerraum am Rand, mit einem Leerzeichen
    verbunden; bei einem Zitat entfällt das `>` am Anfang der Folgezeilen. Die Wörter bleiben, wie sie
    in der vollen Ausgabe stehen (`body_lines`: ohne Kopf und Kommentare). `zeile` ist die erste Zeile
    in der Datei, `von`/`bis` sind erste und letzte Stelle in `body_lines` — ein Block, dessen `von`
    auf das `bis` des vorigen folgt, steht dort direkt darunter. `tabelle` ist für eine Tabellenzeile
    (Kopfzeile, Kopftext, Trenntext), sonst None.

    Kein Inhaltsblock sind: Überschriften (auch ein Absatz mit `===` oder `---` darunter),
    Trennlinien, Codeblöcke samt Zaun (ein Auszug daraus ließe den Zaun offen), Kopf- und Trennzeile
    einer Tabelle, eine Tabellenzeile, deren Zellen alle leer sind (Leer-Regel aus 0005), ein Block,
    der nur `[offen]` oder `[offen: …]` ist, und ein Block außerhalb einer Tabelle, der auf `:`
    endet (eine Einleitung wie „Durchführbare Prüfungen bei der Abnahme:“ — ohne das Folgende sagt
    sie nichts).
    """
    body = body_lines(text)
    by_nr = dict(body)
    visible = gates.visible_lines(text, True)  # Kopf, Kommentare, Codeblöcke als Leerzeilen
    in_table = set()
    table_of = {}
    for head_nr, _, rows in gates.tables(visible):
        in_table.update((head_nr, head_nr + 1))
        tabelle = (head_nr, by_nr.get(head_nr, "").strip(), by_nr.get(head_nr + 1, "").strip())
        for nr, cells in rows:
            in_table.add(nr)
            if not all(gates.is_empty(cell) for cell in cells):
                table_of[nr] = tabelle
    blocks = []  # [art, [(folge, zeile, text)], tabelle]
    current = None
    for folge, (nr, line) in enumerate(body):
        if not line.strip() or not visible[nr - 1].strip():
            # Leerzeile oder Codeblock: Ende des Blocks.
            current = None
            continue
        if nr in in_table:
            current = None
            if nr in table_of:
                blocks.append(["tabelle", [(folge, nr, line)], table_of[nr]])
            continue
        if current is not None and current[0] == "absatz" and _UNTERSTRICH.match(line):
            # Unterstrichener Absatz: eine Überschrift, kein Inhalt.
            blocks.pop()  # `current` ist immer der zuletzt angefügte Block
            current = None
            continue
        if _UEBERSCHRIFT.match(line) or _LINIE.match(line):
            current = None
            continue
        if _LISTENPUNKT.match(line):
            current = ["punkt", [(folge, nr, line)], None]
            blocks.append(current)
            continue
        if _ZITAT.match(line) and (current is None or current[0] != "zitat"):
            current = ["zitat", [(folge, nr, line)], None]
            blocks.append(current)
            continue
        if current is not None:
            # Folgezeile eines Absatzes, Listenpunkts oder Zitats.
            current[1].append((folge, nr, line))
            continue
        current = ["absatz", [(folge, nr, line)], None]
        blocks.append(current)
    result = []
    for art, lines, tabelle in blocks:
        parts = [line.strip() for _, _, line in lines]
        if art == "zitat":
            parts = parts[:1] + [_ZITATZEICHEN.sub("", part) for part in parts[1:]]
        joined = " ".join(part for part in parts if part)
        if _PLATZHALTER.match(joined) or (tabelle is None and joined.endswith(":")):
            continue
        result.append((lines[0][1], joined, lines[0][0], lines[-1][0], tabelle))
    return result


def block_key(text):
    """Vergleichsform eines Blocks für „steht schon auf der Seite“: Leerraum zusammengefasst."""
    return " ".join(text.split())


def auszug(kennungen, inhalte, gezeigt, hoechstens=FELD_BLOECKE):
    """Die ersten `hoechstens` Inhaltsblöcke (Standard FELD_BLOECKE, 0014) der Bausteine
    `kennungen`, in dieser Reihenfolge, als [(pfad, zeile, text, von, bis, tabelle)] — ohne jeden
    Block, der schon in `gezeigt` steht. Jeder genommene Block kommt dazu: Kein Block steht zweimal
    auf der Seite, auch nicht im selben Feld."""
    taken = []
    for kennung in kennungen:
        path, bloecke = inhalte[kennung]
        for nr, block, von, bis, tabelle in bloecke:
            if len(taken) == hoechstens:
                return taken
            if block_key(block) in gezeigt:
                continue
            gezeigt.add(block_key(block))
            taken.append((path, nr, block, von, bis, tabelle))
    return taken


def compose_einseiter(yaml_path, titel, titel_nr, einseiter, inhalte):
    """Liefert [(text, quelldatei, quellzeile)] des Einseiters: Titel, je Feld `## <name>` und
    darunter seine Blöcke, je auf einer Zeile, oder genau OFFEN. Eine Tabellenzeile bekommt Kopf- und
    Trennzeile ihrer Tabelle davor (sie zählen nicht als Block und gelten nicht als doppelt); zwischen
    Blöcken, die in der Quelle nicht direkt untereinander stehen, steht eine Leerzeile. Ein Block,
    den ein früheres Feld schon zeigt, überspringt ein späteres und füllt mit den nächsten auf; bleibt
    nichts Neues, steht OFFEN."""
    felder_nr, felder = einseiter
    gezeigt = set()
    title, _ = gates.scan_comments(titel, False, keep_width=False)
    doc = [(f"# {title.strip()}", yaml_path, titel_nr)]
    for name, kennungen, nr in felder:
        heading, _ = gates.scan_comments(name, False, keep_width=False)
        doc += [("", yaml_path, felder_nr), (f"## {heading.strip()}", yaml_path, felder_nr),
                ("", yaml_path, felder_nr)]
        taken = auszug(kennungen, inhalte, gezeigt)
        if not taken:
            doc.append((OFFEN, yaml_path, nr))
            continue
        doc += bloecke_als_zeilen(taken)
    return doc


def bloecke_als_zeilen(taken):
    """Die Zeilen [(text, quelldatei, quellzeile)] zu Blöcken aus `auszug`, je auf einer Zeile. Eine
    Tabellenzeile bekommt Kopf- und Trennzeile ihrer Tabelle davor, wenn der Block davor nicht aus
    derselben Tabelle kommt; zwischen Blöcken, die in der Quelle nicht direkt untereinander stehen,
    steht eine Leerzeile."""
    doc = []
    prev = None
    for path, src, block, von, bis, tabelle in taken:
        same_table = prev is not None and tabelle is not None and prev[0] == path \
            and prev[5] == tabelle
        below = prev is not None and tabelle is None and prev[5] is None and prev[0] == path \
            and von == prev[4] + 1
        if prev is not None and not (same_table or below):
            doc.append(("", path, src))
        if tabelle is not None and not same_table:
            head_nr, head, separator = tabelle
            doc += [(head, path, head_nr), (separator, path, head_nr + 1)]
        doc.append((block, path, src))
        prev = (path, src, block, von, bis, tabelle)
    return doc


# --- Management Summary (0018) --------------------------------------------------------------------

_ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
_TAG_DATUM = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4})$")


def _vergleichstext(text):
    return " ".join(text.split()).casefold()


def abschnitt(text, bloecke, name):
    """Die Blöcke aus `bloecke` (= `inhaltsbloecke(text)`) im Abschnitt `name`: zwischen der
    Überschrift `name` und der nächsten Überschrift gleicher oder höherer Ebene. Verglichen wird der
    Überschriftstext ohne `#`, äußeren Leerraum und Groß-/Kleinschreibung; eine Überschrift in einem
    Codeblock zählt nicht. None, wenn es die Überschrift nicht gibt."""
    body = body_lines(text)
    visible = gates.visible_lines(text, True)
    ziel = _vergleichstext(name)
    start = ende = ebene = None
    for folge, (nr, line) in enumerate(body):
        m = _ATX.match(line) if visible[nr - 1].strip() else None
        if not m:
            continue
        if start is None:
            if _vergleichstext(m.group(2) or "") == ziel:
                start, ebene = folge, len(m.group(1))
        elif len(m.group(1)) <= ebene:
            ende = folge
            break
    if start is None:
        return None
    ende = len(body) if ende is None else ende
    return [block for block in bloecke if start < block[2] < ende]


def _wort_in(wort, text):
    """True, wenn `wort` (auch eine Wortfolge) in `text` als ganzes Wort steht, ohne Beachtung von
    Groß-/Kleinschreibung und mit beliebigem Leerraum zwischen den Wörtern."""
    teile = wort.split()
    if not teile:
        return False
    muster = r"(?<![^\W_])" + r"\s+".join(re.escape(t.casefold()) for t in teile) + r"(?![^\W_])"
    return re.search(muster, text.casefold()) is not None


def _tabelle_mit(text, spalte):
    """(Kopfzeile, Spaltenindex, {zeile: zellen}) der ersten Tabelle mit der Kopfspalte `spalte`;
    ohne eine solche (Kopfzeile der ersten Tabelle, None, …), ohne Tabelle None."""
    tabellen = list(gates.tables(gates.visible_lines(text, True)))
    for head_nr, header, rows in tabellen:
        index = gates.column(header, spalte)
        if index is not None:
            return head_nr, index, dict(rows)
    if tabellen:
        head_nr, _, rows = tabellen[0]
        return head_nr, None, dict(rows)
    return None


def _zelle(zellen, index):
    return zellen[index] if index is not None and index < len(zellen) else ""


def _offene_punkte(text, bloecke, sicht, auftraggeber):
    """Regel 3: die Zeilen der ersten Tabelle mit der Kopfspalte `Wer klärt`, für die Sicht
    `auftraggeber` (wenn Spalte und Liste da sind) nur die, deren Zelle `Wer klärt` das Wort
    `Auftraggeber` oder einen Namen der Liste enthält."""
    tabelle = _tabelle_mit(text, WER_KLAERT)
    if tabelle is None:
        return []
    head_nr, index, rows = tabelle
    filtern = sicht == "auftraggeber" and index is not None and bool(auftraggeber)
    namen = [AUFTRAGGEBER_WORT] + list(auftraggeber)

    def passt(nr):
        return not filtern or any(_wort_in(name, _zelle(rows[nr], index)) for name in namen)

    return [block for block in bloecke if block[4] is not None and block[4][0] == head_nr
            and block[0] in rows and passt(block[0])]


def _termine(text, bloecke):
    """Regel 4: die Zeilen der ersten Tabelle mit der Kopfspalte `Datum`, deren Datum ein Tag
    TT.MM.JJJJ ist, nach Jahr, Monat, Tag — bei gleichem Tag in Tabellenreihenfolge."""
    tabelle = _tabelle_mit(text, DATUM_SPALTE)
    if tabelle is None or tabelle[1] is None:
        return []
    head_nr, index, rows = tabelle
    schluessel = {}
    for nr, zellen in rows.items():
        m = _TAG_DATUM.match(_zelle(zellen, index).strip())
        if m:
            schluessel[nr] = (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    gewaehlt = [block for block in bloecke if block[4] is not None and block[4][0] == head_nr
                and block[0] in schluessel]
    return sorted(gewaehlt, key=lambda block: schluessel[block[0]])


def compose_zusammenfassung(yaml_path, nr, sicht, quellen, auftraggeber):
    """Die Zeilen [(text, quelldatei, quellzeile)] der Seite „Management Summary“ (0018), beginnend
    mit einer Leerzeile; [] wenn kein Punkt etwas zeigt. `quellen` ist {kennung: (pfad, text)} — nur
    die Bausteine der Zusammenstellung; was dort fehlt, wird nie zitiert. Jeder Punkt nimmt Blöcke
    wörtlich über `inhaltsbloecke`/`auszug` (0014), keiner schreibt eigene Prosa; ein Block steht
    höchstens einmal auf der Seite. Fehlt ein Quellbaustein oder zeigt er nichts, entfällt der
    Punkt.

    1. Worum es geht: aus 01 je höchstens zwei Blöcke der Abschnitte „Wer das Problem hat“ und
       „Woran man merkt, dass es gelöst ist“; fehlt ein Abschnitt, gelten die ersten Blöcke von 01.
    2. Einordnung EU AI Act: die Blöcke aus 30, die mit `Vorläufige Klasse:` oder
       `Transparenzpflichten:` beginnen.
    3. Was zu tun ist: höchstens fünf Zeilen aus 22 (`_offene_punkte`).
    4. Termine: höchstens fünf Zeilen aus 09 (`_termine`).
    5. Größte Risiken: aus 18 höchstens zwei Blöcke des Abschnitts „Was das Vorhaben sicher
       scheitern ließe“; fehlt er, die ersten Blöcke von 18."""
    gezeigt = set()

    def bloecke_von(kennung):
        path, text = quellen[kennung]
        return path, text, inhaltsbloecke(text)

    def nimm(kennung, bloecke, hoechstens):
        return auszug([kennung], {kennung: (quellen[kennung][0], bloecke)}, gezeigt, hoechstens)

    def aus_abschnitt(kennung, name, hoechstens):
        _, text, bloecke = bloecke_von(kennung)
        teil = abschnitt(text, bloecke, name)
        return nimm(kennung, bloecke if teil is None else teil, hoechstens)

    punkte = []
    if ZWECK in quellen:
        punkte.append((PUNKT_ZWECK, [block for name in ZWECK_ABSCHNITTE
                                     for block in aus_abschnitt(ZWECK, name, ZWECK_BLOECKE)]))
    if EINORDNUNG_KURZ in quellen:
        _, _, bloecke = bloecke_von(EINORDNUNG_KURZ)
        zeilen = [block for block in bloecke if block[1].startswith(EINORDNUNG_ZEILEN)]
        punkte.append((PUNKT_EINORDNUNG, nimm(EINORDNUNG_KURZ, zeilen, len(zeilen))))
    if OFFENE_PUNKTE in quellen:
        _, text, bloecke = bloecke_von(OFFENE_PUNKTE)
        punkte.append((PUNKT_OFFEN, nimm(OFFENE_PUNKTE, _offene_punkte(text, bloecke, sicht,
                                                                       auftraggeber),
                                         OFFENE_PUNKTE_ZEILEN)))
    if ZULIEFERUNGEN in quellen:
        _, text, bloecke = bloecke_von(ZULIEFERUNGEN)
        punkte.append((PUNKT_TERMINE, nimm(ZULIEFERUNGEN, _termine(text, bloecke), TERMINE_ZEILEN)))
    if RISIKEN in quellen:
        punkte.append((PUNKT_RISIKEN, aus_abschnitt(RISIKEN, RISIKEN_ABSCHNITT, RISIKEN_BLOECKE)))
    doc = []
    for titel, taken in punkte:
        if taken:
            doc += [("", yaml_path, nr), (f"## {titel}", yaml_path, nr), ("", yaml_path, nr)]
            doc += bloecke_als_zeilen(taken)
    if not doc:
        return []
    return [("", yaml_path, nr), (f"# {ZUSAMMENFASSUNG_TITEL}", yaml_path, nr)] + doc


def read_auftraggeber(project_dir):
    """Die optionale Liste `auftraggeber: [..]` aus `<D>/vorhaben.yaml` (YAML-Teilmenge 0002, dazu
    Blöcke wie `schaetzung:` aus 0019); [] ohne Datei oder ohne Schlüssel. Ein Wert, der keine
    Liste ist, ist ein Aufruffehler."""
    path = os.path.join(project_dir, VORHABEN_NAME)
    if not os.path.isfile(path):
        return []
    wert, nr = parse_subset(numbered(gates.read_text(path)), path,
                            bloecke=True).get("auftraggeber", ([], 0))
    if not isinstance(wert, list):
        raise UsageError(f"{path}:{nr}: `auftraggeber` ist keine Liste (`auftraggeber: [Name, …]`)")
    return wert


# --- Markierungen im fertigen Dokument (0016) -----------------------------------------------------

_WEG = "\0"  # Platzhalter für eine entfernte Markierung, bis der Leerraum um sie bereinigt ist
_WEG_FOLGE = re.compile(r"\0(?:[ \t]*\0)+")
_WEG_REGELN = (
    (re.compile(r"[ \t]*\([ \t]*\0[ \t]*\)"), ""),        # „Wert ([gemessen])“ → „Wert“
    (re.compile(r"[ \t]*\0[ \t]*(?=[.,;:!?)\]]|$)"), ""),  # vor Satzzeichen und am Zeilenende
    (re.compile(r"(?<=\()[ \t]*\0[ \t]*"), ""),             # gleich nach einer Klammer auf
    (re.compile(r"^([ \t]*)\0[ \t]*"), r"\1"),             # am Zeilenanfang, Einrückung bleibt
    (re.compile(r"[ \t]+\0[ \t]*|\0[ \t]+"), " "),          # zwischen Wörtern ein Leerzeichen
    (re.compile(r"\0"), ""),
)


def _wort(m):
    return m.group("a") or m.group("b") or m.group("c")


def ausserhalb_von_code(lines):
    """Je Zeile True, wenn sie nicht in einem eingezäunten Codeblock steht (Zaunzeilen zählen zum
    Block). Die Zaunregel ist die der Gates (`gates.visible_lines`, 0004): Was dort als Code
    ausgeblendet wird, ist auch hier Code — etwa `B[offen]` als Knoten eines Mermaid-Diagramms."""
    visible = gates.visible_lines("\n".join(lines), True)
    return [bool(seen.strip()) or not line.strip() for line, seen in zip(lines, visible)]


def markierungen_im(lines):
    """Die Markierungswörter (klein geschrieben), die in den Zeilen außerhalb von Codeblöcken
    vorkommen."""
    return {_wort(m).lower() for line, prosa in zip(lines, ausserhalb_von_code(lines)) if prosa
            for m in _MARKIERUNG.finditer(line)}


def lesehilfe(lines):
    """Die Zeilen der Lesehilfe für diese Zeilen, oder [] ohne Markierung."""
    vorhanden = markierungen_im(lines)
    saetze = [f"- {satz}" for wort, satz in LESEHILFE if wort in vorhanden]
    return [LESEHILFE_TITEL, ""] + saetze if saetze else []


def _ersatz(m):
    wort = _wort(m)
    rest = (m.group("ra") or m.group("rb") or "").strip()
    if wort.lower() == "offen":
        # `[offen]` ist Inhalt, keine Herkunft: Das Wort bleibt, wie es geschrieben ist.
        return f"{wort}: {rest}" if rest else wort
    # `[Annahme: …]`: Die Herkunft entfällt, der Text dahinter bleibt.
    return f"({rest})" if rest else _WEG


def ohne_markierungen(line):
    """Die Zeile ohne `[gemessen]` und `[Annahme]` (samt überzähligem Leerraum) und mit `offen`
    statt `[offen]`."""
    line = _MARKIERUNG.sub(_ersatz, line)
    if _WEG not in line:
        return line
    line = _WEG_FOLGE.sub(_WEG, line)
    for pattern, ersatz in _WEG_REGELN:
        line = pattern.sub(ersatz, line)
    return line


def fertige_zeilen(doc, markierungen):
    """Die Zeilen, die geschrieben werden, aus dem geprüften Dokument `doc` ([(text, quelle,
    zeile)]): zuletzt, nach der Leckprüfung, die Lesehilfe unter dem Titel (`zeigen`) oder die
    Markierungen ausgeblendet (`ausblenden`), 0016. Eingezäunte Codeblöcke bleiben unverändert und
    zählen für die Lesehilfe nicht. Liefert (zeilen, eingefügt): `eingefügt` ist die Zahl der Zeilen,
    die nach dem Titel dazugekommen sind — um so viel rückt jede Zeile von `doc` ab der zweiten."""
    lines = [line for line, _, _ in doc]
    if markierungen == AUSBLENDEN:
        return [ohne_markierungen(line) if prosa else line
                for line, prosa in zip(lines, ausserhalb_von_code(lines))], 0
    hilfe = lesehilfe(lines[1:])
    if not hilfe:
        return lines, 0
    return lines[:1] + [""] + hilfe + lines[1:], 1 + len(hilfe)


def fertiger_text(doc, markierungen):
    """Der Text, der geschrieben wird (`fertige_zeilen`, 0016)."""
    return "\n".join(fertige_zeilen(doc, markierungen)[0]) + "\n"


# --- Prüfen --------------------------------------------------------------------------------------

def load_begriffe(project_dir):
    """Plugin-Liste vereinigt mit <D>/intern-begriffe.txt (falls vorhanden), ohne Doppelte.

    Die Begriffe bleiben in der Schreibweise der Liste; verglichen wird ohne Groß-/Kleinschreibung.
    """
    terms = []
    seen = set()
    sources = [PLUGIN_BEGRIFFE]
    project = os.path.join(project_dir, BEGRIFFE_NAME)
    if os.path.isfile(project) and not gates.is_same_file(project, PLUGIN_BEGRIFFE):
        sources.append(project)
    for source in sources:
        for term in gates.load_spuren(source, fold=False):
            key = normalize(term)
            if key and key not in seen:
                seen.add(key)
                terms.append(term)
    return terms


# Vergleichskopie für die Begriffsprüfung (Ausgabe und Zeilen bleiben unverändert):
# Markdown-Hervorhebung `*`, `~`, `` ` `` fällt weg (`Stunden**satz**`), `_` wird Leerraum
# (`_Marge_`, `marge_prozent`), unsichtbare Formatzeichen (Unicode-Kategorie Cf: bedingter
# Trennstrich, Nullbreite …) fallen weg. Vorher werden HTML-Entitäten aufgelöst (`&shy;`, `&#x200b;`).
# HTML-Tags werden in drei Läufen behandelt: entfernt (`Stunden<b></b>satz`), als Leerraum
# (`Marge<br>Text`) und unverändert (`<Stundensatz>` im Code, `<https://…/kalkulation>`).
_EMPHASIS = str.maketrans({"*": None, "~": None, "`": None, "_": " "})
_TAG = re.compile(r"</?[A-Za-z][^<>\n]*>")


TAG_MODES = ("drop", "space", "keep")


def comparable(line, tags="drop"):
    line = html.unescape(line)
    if tags != "keep":
        line = _TAG.sub(" " if tags == "space" else "", line)
    line = "".join(char for char in line if unicodedata.category(char) != "Cf")
    return line.translate(_EMPHASIS)


def normalize(text):
    return " ".join(comparable(text).casefold().split())


def begriff_pattern(term):
    """Ganzes Wort bzw. ganze Wortfolge. Grenze ist ein Buchstabe oder eine Ziffer (nicht `_`);
    zwischen den Wörtern einer Folge zählt jeder Leerraum, auch geschütztes Leerzeichen und
    Zeilenumbruch."""
    words = normalize(term).split(" ")
    return re.compile(r"(?<![^\W_])" + r"\s+".join(re.escape(w) for w in words) + r"(?![^\W_])")


def _flat(lines, tags):
    """Vergleichskopie aller Zeilen, casefold, mit der Zeilennummer je Zeichen."""
    chars = []
    line_of = []
    for nr, line in enumerate(lines, 1):
        for char in comparable(line, tags) + "\n":
            folded = char.casefold()
            chars.append(folded)
            line_of.extend([nr] * len(folded))
    return "".join(chars), line_of


def check_begriffe(lines, terms):
    """Befunde (zeile ab 1, begriff) im ganzen Text, Zeile = Zeile des Begriffsanfangs.

    Verglichen wird die Vergleichskopie (`comparable`), casefold.
    """
    found = []
    patterns = [(begriff_pattern(term), term) for term in terms]
    for tags in TAG_MODES:
        flat, line_of = _flat(lines, tags)
        for pattern, term in patterns:
            for m in pattern.finditer(flat):
                hit = (line_of[m.start()], term)
                if hit not in found:
                    found.append(hit)
    return sorted(found, key=lambda hit: hit[0])


def source_line(path, nr, cache):
    if path not in cache:
        cache[path] = gates.read_text(path).split("\n")
    lines = cache[path]
    return lines[nr - 1].rstrip("\r").strip() if 0 < nr <= len(lines) else ""


def leak_findings(doc, parts, sicht, glossar_entries, phrases, terms, glossar_namen=()):
    """Alle Leckbefunde als (regel, Zeile `datei:zeile: regel: text`), ohne doppelte Zeilen.
    `glossar_namen`: die verbindlichen Schreibweisen mit Ziffer, für `zahl` ausgenommen (0004)."""
    cache = {}
    findings = []
    text = "\n".join(line for line, _, _ in doc) + "\n"
    lines = [line for line, _, _ in doc]

    def add(path, nr, rule, message):
        line = f"{path}:{nr}: {rule}: {message}"
        if all(line != seen for _, seen in findings):
            findings.append((rule, line))

    def at(nr, rule, message=None):
        _, path, src = doc[nr - 1]
        shown = source_line(path, src, cache)
        add(path, src, rule, f"{message}: {shown}" if message else shown)

    # Zeilenbasierte Gates auf dem fertigen Text ...
    for nr in gates.check_zahl(text, glossar_namen):
        at(nr, "zahl")
    for nr in gates.check_verlauf(text, phrases):
        at(nr, "verlauf")
    # glossar_entries ist None, wenn kein Glossar da ist: dann entfällt das Gate (0009).
    for nr, message in gates.check_glossar(text, glossar_entries or []):
        _, path, src = doc[nr - 1]
        add(path, src, "glossar", message)
    # ... ein Kommentarrest (etwa aus `<!-<!-- x -->-` entstanden) gehört nicht in die Ausgabe ...
    for nr, line in enumerate(lines, 1):
        if "<!--" in line:
            _, path, src = doc[nr - 1]
            add(path, src, "kommentar", "Rest in der Ausgabe")
    # ... und je Baustein: alle zwölf Gates auf der Quelldatei (recht/messweg/fallback/bias/termin/
    # evr-vollstaendig/gehalten-durch/rangfolge-vollstaendig/einordnung brauchen Kopf bzw.
    # Bausteingrenze; zahl/verlauf/glossar, damit das Zusammenfügen nichts verdeckt) und ein offener
    # Codezaun, der sonst die folgenden Bausteine zu Code machte.
    for path, raw in parts:
        for nr in gates.check_zahl(raw, glossar_namen):
            add(path, nr, "zahl", source_line(path, nr, cache))
        for nr in gates.check_verlauf(raw, phrases):
            add(path, nr, "verlauf", source_line(path, nr, cache))
        for nr, message in gates.check_glossar(raw, glossar_entries or []):
            add(path, nr, "glossar", message)
        for nr in gates.check_recht(raw):
            add(path, nr, "recht", source_line(path, nr, cache))
        for check, rule in ((gates.check_messweg, "messweg"), (gates.check_fallback, "fallback"),
                            (gates.check_bias, "bias"), (gates.check_termin, "termin"),
                            (gates.check_evr, "evr-vollstaendig"),
                            (gates.check_gehalten_durch, "gehalten-durch"),
                            (gates.check_rangfolge, "rangfolge-vollstaendig"),
                            (gates.check_einordnung, "einordnung")):
            for nr, grund in check(raw):
                add(path, nr, rule, f"{grund}: {source_line(path, nr, cache)}")
        body = body_lines(raw)
        fence = gates.open_fence(raw)
        if fence is None:
            body_fence = gates.open_fence("\n".join(line for _, line in body))
            fence = body[body_fence - 1][0] if body_fence else None
        if fence is not None:
            add(path, fence, "codezaun", "nicht geschlossen")
    # Abgleich der Rangfolge (0008): nur, wenn 24 und 26 beide in der Zusammenstellung stehen — ein
    # Baustein, der nicht ausgegeben wird, hält die Ausgabe nicht an.
    je_baustein = {gates.baustein_of(raw): (path, raw) for path, raw in parts}
    if gates.WERTEKETTE in je_baustein and gates.WERTE_IM_SYSTEM in je_baustein:
        path26, raw26 = je_baustein[gates.WERTE_IM_SYSTEM]
        for nr, grund in gates.rangfolge_abgleich(je_baustein[gates.WERTEKETTE][1], raw26):
            add(path26, nr, "rangfolge-vollstaendig", f"{grund}: {source_line(path26, nr, cache)}")
    # Abgleich der Kurzfassung 30 mit 29 (0015): je 30 in der Zusammenstellung gegen 29 im selben
    # Ordner, auch wenn 29 nicht ausgegeben wird — die Kurzfassung geht an den Endkunden, die volle
    # Einordnung nicht. Dasselbe Paar wie im Gate (`gates.partner_im_ordner`).
    for path, raw in parts:
        if gates.baustein_of(raw) == gates.EINORDNUNG_KURZ:
            _, raw29, _, _ = gates.partner_im_ordner(path, raw, gates.EINORDNUNG, gates.EINORDNUNG_KURZ)
            for nr, grund in gates.einordnung_abgleich(raw29, raw):
                add(path, nr, "einordnung", f"{grund}: {source_line(path, nr, cache)}")
    if sicht != "intern":
        for nr, term in check_begriffe(lines, terms):
            at(nr, "intern-begriffe", term)
    return findings


def warns_only(sicht, rule):
    """True, wenn ein Befund der Regel `rule` in dieser Sicht nur warnt statt zu blockieren (0010):
    ein Gate-Befund in der Arbeitsfassung. Sicht, Codezaun und Kommentarrest blockieren immer."""
    return sicht == ARBEITSFASSUNG and rule in gates.GATES


# --- Aufruf --------------------------------------------------------------------------------------

_DATUM = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_args(argv):
    yaml_path = None
    options = {}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("--ausgabe", "--datum"):
            if i + 1 >= len(argv):
                raise UsageError(f"{arg} ohne Wert")
            if arg in options:
                raise UsageError(f"{arg} doppelt")
            options[arg] = argv[i + 1]
            i += 2
            continue
        if arg.startswith("--"):
            raise UsageError(f"unbekannte Option: {arg}")
        if yaml_path is not None:
            raise UsageError("mehr als eine Zusammenstellung angegeben")
        yaml_path = arg
        i += 1
    if yaml_path is None:
        raise UsageError("keine Zusammenstellung angegeben")
    datum = options.get("--datum")
    if datum is None:
        datum = datetime.date.today().isoformat()
    else:
        try:
            if not _DATUM.match(datum):
                raise ValueError
            datetime.date.fromisoformat(datum)
        except ValueError:
            raise UsageError(f"--datum ist kein Datum JJJJ-MM-TT: {datum}")
    return yaml_path, options.get("--ausgabe"), datum


def in_sperr_ordner(directory):
    """True, wenn das Verzeichnis (Symlinks aufgelöst) in oder unter einem Ordner `bausteine` liegt."""
    parts = os.path.realpath(directory).split(os.sep)
    return SPERR_ORDNER in parts


def write_atomic(directory, name, content):
    """Schreibt über eine Temporärdatei im Zielverzeichnis und benennt sie um.

    Bricht das Schreiben ab, wird die Temporärdatei entfernt; die Zieldatei ist danach entweder die
    alte oder die vollständige neue. Ein Symlink am Zielnamen wird ersetzt, nicht durchschrieben.
    """
    try:
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=f".{name}.", suffix=".tmp", dir=directory)
    except OSError as exc:
        raise UsageError(f"Ausgabeverzeichnis nicht beschreibbar: {directory}: {exc}")
    target = os.path.join(directory, name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        umask = os.umask(0)
        os.umask(umask)
        os.chmod(tmp, 0o666 & ~umask)
        os.replace(tmp, target)
    except BaseException as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        if isinstance(exc, OSError):
            raise UsageError(f"Ausgabe nicht schreibbar: {target}: {exc}")
        raise
    return target


def load_glossar_or_none(project_dir, notes):
    """Die Glossareinträge aus `<D>/glossar.md`; None, wenn der Pfad nicht existiert (0009) — dann
    kommt ein Hinweis in `notes`. Anders als `gates.find_glossar` wird nur `<D>` angesehen und
    „fehlt“ heißt „existiert nicht“: Ein Verzeichnis oder eine unlesbare Datei an dieser Stelle
    wirft weiter UsageError (Exit 2), denn ein Glossar, das da ist, soll geprüft werden."""
    path = os.path.join(project_dir, gates.GLOSSAR_NAME)
    if not os.path.lexists(path):
        notes.append(f"glossar: entfällt — kein Glossar gefunden (keine {gates.GLOSSAR_NAME} in "
                     f"{project_dir}; die übrigen Prüfungen laufen)")
        return None
    return gates.load_glossar(path)


def run(argv, notes=None):
    """Liefert (blockierende Befunde, Warnungen, geschriebene Pfade oder None).

    Geschrieben wird nur ohne blockierenden Befund — dann Markdown, HTML und, wenn ein Browser da
    ist, PDF (0017), in dieser Reihenfolge; Warnungen gibt es nur in der Arbeitsfassung. Hinweise
    ohne Einfluss auf Exit und Schreiben (der Entfall der Glossar-Prüfung, 0009, oder des PDFs,
    0017) kommen in `notes`, wenn eine Liste übergeben ist, sonst entfallen sie."""
    notes = [] if notes is None else notes
    yaml_path, ausgabe, datum = parse_args(argv)
    yaml_path = os.path.abspath(yaml_path)
    if not os.path.isfile(yaml_path):
        raise UsageError(f"Zusammenstellung fehlt: {yaml_path}")
    project_dir = os.path.dirname(os.path.dirname(yaml_path))
    ausgabe = os.path.abspath(ausgabe) if ausgabe else \
        os.path.join(os.path.dirname(project_dir), "ausgabe")
    if in_sperr_ordner(ausgabe):
        raise UsageError(f"Ausgabeverzeichnis liegt in einem Ordner `{SPERR_ORDNER}`: {ausgabe}")

    # 1. Lesen: Zusammenstellung, jeder Baustein, Kopf; Listen und Glossar.
    titel, titel_nr, sicht, bausteine, einseiter, vollstaendig, markierungen, zusammenfassung = \
        read_zusammenstellung(yaml_path)
    if vollstaendig:
        bausteine = bearbeitete_bausteine(project_dir)
    parts = []
    findings = []
    for kennung in bausteine:
        path = os.path.join(project_dir, "bausteine", kennung + ".md")
        if not os.path.isfile(path):
            raise UsageError(f"Bausteindatei fehlt: {path}")
        text = gates.read_text(path)
        kopf = read_kopf(path, text)
        name = kopf.get("baustein", (None, 0))[0]
        if name != kennung:
            raise UsageError(f"{path}: `baustein:` im Kopf ist {name!r}, nicht {kennung!r}")
        sichten, sichten_nr = kopf.get("sichten", ([], 1))
        # 2. Sichtprüfung — ein Baustein ohne Liste `sichten` ist für niemanden freigegeben.
        if not isinstance(sichten, list) or sicht not in sichten:
            findings.append(("sicht", f"{path}:{sichten_nr}: sicht: {kennung} nicht für {sicht}"))
        parts.append((path, text))
    glossar_entries = load_glossar_or_none(project_dir, notes)
    # Dasselbe Glossar gibt die Namen, die `zahl` ausnimmt — wie `gates.py alle` (0004).
    glossar_namen = [] if glossar_entries is None else \
        gates.glossar_namen(os.path.join(project_dir, gates.GLOSSAR_NAME))
    phrases = gates.load_spuren(gates.DEFAULT_SPUREN)
    terms = load_begriffe(project_dir) if sicht != "intern" else []

    # 3. Zusammenfügen, 4. Leckprüfung — beides im Speicher. Die Management Summary (0018) steht
    # vorher im Dokument, damit die Leckprüfung sie mit sieht; `umbruch` ist die Zahl der Zeilen bis
    # zu ihrem Ende, danach beginnt im HTML eine neue Seite.
    doc = compose(yaml_path, titel, titel_nr, parts)
    umbruch = None
    if zusammenfassung is not None:
        auftraggeber = read_auftraggeber(project_dir) if sicht == "auftraggeber" else []
        quellen = {kennung: part for kennung, part in zip(bausteine, parts)}
        seite = compose_zusammenfassung(yaml_path, zusammenfassung, sicht, quellen, auftraggeber)
        if seite:
            doc = doc[:1] + seite + doc[1:]
            umbruch = 1 + len(seite)
    findings += leak_findings(doc, parts, sicht, glossar_entries, phrases, terms,
                              glossar_namen)
    if einseiter is not None:
        # Der Einseiter zeigt nur einen Auszug. Geprüft bleibt jeder Baustein ganz (oben, wie in
        # einer Zusammenstellung derselben Bausteine), dazu der Auszug selbst (0014).
        inhalte = {kennung: (path, inhaltsbloecke(text))
                   for kennung, (path, text) in zip(bausteine, parts)}
        doc = compose_einseiter(yaml_path, titel, titel_nr, einseiter, inhalte)
        for item in leak_findings(doc, parts, sicht, glossar_entries, phrases, terms,
                                  glossar_namen):
            if item not in findings:
                findings.append(item)
    blocking = [line for rule, line in findings if not warns_only(sicht, rule)]
    warnings = [line for rule, line in findings if warns_only(sicht, rule)]
    if blocking:
        return blocking, warnings, None

    # 5. Schreiben — der Dateiname folgt der Zusammenstellung, nicht der Sicht (0014). Lesehilfe
    # oder Ausblenden erst hier, auf dem geprüften Text (0016); HTML und PDF aus genau diesem Text
    # (0017), beide erst nach dem Markdown.
    zeilen, eingefuegt = fertige_zeilen(doc, markierungen)
    content = "\n".join(zeilen) + "\n"
    seite = ausgabe_html.dokument(content, datum,
                                  None if umbruch is None else umbruch + eingefuegt)
    name = os.path.splitext(os.path.basename(yaml_path))[0]
    written = [write_atomic(ausgabe, f"{name}-{datum}.md", content),
               write_atomic(ausgabe, f"{name}-{datum}.html", seite)]
    pdf = os.path.join(ausgabe, f"{name}-{datum}.pdf")
    programm = ausgabe_html.browser()
    grund = None if programm is None else ausgabe_html.drucke_pdf(programm, written[1], pdf)
    if programm is not None and grund is None:
        written.append(pdf)
        return [], warnings, written
    notes.append(ausgabe_html.KEIN_BROWSER if programm is None else
                 f"pdf: entfällt — {grund} ({programm}); das HTML ist geschrieben")
    # Ein PDF desselben Namens von einem früheren Lauf passte nicht mehr zu Markdown und HTML.
    if os.path.lexists(pdf):
        try:
            os.unlink(pdf)
            notes.append(f"pdf: das ältere {pdf} ist entfernt, es passte nicht mehr zum Markdown")
        except OSError as exc:
            notes.append(f"pdf: das ältere {pdf} ist nicht entfernbar ({exc}); es ist veraltet")
    return [], warnings, written


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    notes = []
    try:
        findings, warnings, written = run(argv, notes)
    except UsageError as exc:
        print(f"zusammenstellen.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    for note in notes:
        print(f"zusammenstellen.py: {note}", file=sys.stderr)
    for line in warnings:
        print(line, file=sys.stderr)
    for line in findings:
        print(line)
    if findings:
        return 1
    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
