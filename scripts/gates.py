#!/usr/bin/env python3
"""Gates: unmarkierte Zahlen, Verlaufsspuren, Rechtsaussagen ohne Rechtsstand (Teil 1);
Glossar-Schreibweise, Kennzahl ohne Messweg, KI-Schritt ohne Fallback (Teil 2); Modell ohne
Bias-Prüfung; Termin ohne Quelle und Zulieferung ohne „bis wann“; Anforderung je Wert (EVR) ohne
Bedrohung, Gegenmaßnahme, Kennzahl oder Schaden, Regel mit Schaden nur im Prompt, Wert ohne Rang;
vorläufige Klasse nach EU AI Act, die nicht zur Tabelle passt.

Vertrag:
- Teil 1 (Aufruf, Markierungssyntax, Ausnahmen, Listenformat): documents/decisions/0004-gates-aufruf-und-ausnahmen.md
- Teil 2 (Tabellenerkennung, Leer-Regel, Glossarsuche, Schreibweisenregel):
  documents/decisions/0005-gates-tabellen-und-glossar.md
- Aufruf von außen durch scripts/zusammenstellen.py (`scan_comments`, `open_fence`,
  `load_spuren(fold=False)`): documents/decisions/0009-zusammenstellen.md
- Unterbefehl `alle` (alle Gates nacheinander, Optionen je an ihr Gate):
  documents/decisions/0011-gespraech-und-befehle.md
- Gate `bias` (Spalte Bias-Prüfung, Ausnahme „nicht relevant, weil …“, siebtes Gate in `alle`):
  documents/decisions/0006-bias-pruefung.md
- Gate `termin` (Baustein 09, Datum als Tag oder offen, Quelle aus vier und nicht unklar, bis wann
  mit Datum oder Termin mit Tag, achtes Gate in `alle`):
  documents/decisions/0007-termine.md
- Gates `evr-vollstaendig`, `gehalten-durch` (Baustein 26) und `rangfolge-vollstaendig` (Baustein 24,
  Abgleich mit 26 im selben Ordner), `messweg` auch in 26, Spalte `Rang` ausgenommen von `zahl`,
  neuntes bis elftes Gate in `alle`: documents/decisions/0008-werte-im-system.md
- Geplanter Halter mit Vorgang (`[offen: code (…, #123)]`) als dokumentierte Lücke in
  `gehalten-durch`: documents/decisions/0008-werte-im-system.md
- Gate `einordnung` (Baustein 29 gegen die Ableitung aus scripts/einordnung.py, Abgleich 30 mit dem,
  was 29 im selben Ordner ableitet, Rechtsstand und „keine Rechtsberatung“ in 29 und 30, zwölftes
  Gate in `alle`): documents/decisions/0015-einordnung-ai-act.md
- Entfall des Gates `glossar` in `alle`, wenn kein Glossar auffindbar und keins angegeben ist:
  documents/decisions/0005-gates-tabellen-und-glossar.md
- Verbindliche Schreibweisen aus dem Glossar (`Bitrix24`, `n8n`) als Ausnahme vom Gate `zahl`:
  documents/decisions/0004-gates-aufruf-und-ausnahmen.md
- `fallback` und `bias` auch auf einer Vorschlagsdatei ohne Kopf (`vorschlaege/<baustein>.md`), der
  Baustein dann aus dem Dateinamen: documents/decisions/0019-schaetzmodus.md

Aufruf:
    python3 scripts/gates.py <zahl|verlauf|recht|glossar|messweg|fallback|bias|termin|
                              evr-vollstaendig|gehalten-durch|rangfolge-vollstaendig|einordnung|
                              alle>
                             [--spuren <datei>] [--glossar <datei>] <pfad>...

Ein Pfad ist eine Datei oder ein Verzeichnis (dann alle *.md darunter, rekursiv). Je Befund eine
Zeile `datei:zeile: <gate>: <text>` auf stdout. Exit 0 kein Befund, 1 mindestens ein Befund,
2 Aufruffehler (Meldung auf stderr). `--spuren` gilt nur für `verlauf` und ersetzt die Standardliste
scripts/verlaufsspuren.txt; `--glossar` gilt nur für `glossar` und ersetzt die Suche nach der
nächsten glossar.md. `alle` führt die zwölf Gates in der Reihenfolge von GATES aus, nimmt beide
Optionen an und reicht jede an ihr Gate weiter, `--glossar` auch an `zahl` (0004: die verbindlichen
Schreibweisen mit Ziffer sind dort ausgenommen; `zahl` allein sucht die nächste glossar.md, ohne
Glossar gilt nur das Übrige); Befunde aller Gates, Exit = höchster Exit eines
Gates (ein Aufruffehler eines Gates gibt 2, die Befunde der anderen stehen trotzdem auf stdout).
Findet `alle` ohne `--glossar` zu einer Datei keine glossar.md, entfällt für sie das Gate `glossar`:
ein Hinweis `gates.py: glossar: entfällt — …` auf stderr, kein Aufruffehler, Exit nach den übrigen
Gates. `glossar` allein ohne auffindbares Glossar und ein `--glossar <datei>`, die fehlt, bleiben
Exit 2.

Nur Standardbibliothek.
"""
import html
import os
import re
import sys
import unicodedata

GATES = ("zahl", "verlauf", "recht", "glossar", "messweg", "fallback", "bias", "termin",
         "evr-vollstaendig", "gehalten-durch", "rangfolge-vollstaendig", "einordnung")
# Unterbefehl, der alle GATES nacheinander ausführt (Entscheidung 0011; bias 0006, termin 0007,
# evr-vollstaendig, gehalten-durch und rangfolge-vollstaendig 0008, einordnung 0015).
ALLE = "alle"
# Option → das einzige Gate, für das sie gilt.
OPTIONS = {"--spuren": "verlauf", "--glossar": "glossar"}
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SPUREN = os.path.join(SCRIPT_DIR, "verlaufsspuren.txt")
# Bausteine der Vorlage, relativ zum Repo-Wurzelverzeichnis (Elternordner von scripts/).
BAUSTEINE_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "vorlage", "bausteine")

USAGE = ("Aufruf: python3 scripts/gates.py "
         "<zahl|verlauf|recht|glossar|messweg|fallback|bias|termin|"
         "evr-vollstaendig|gehalten-durch|rangfolge-vollstaendig|einordnung|alle> "
         "[--spuren <datei>] [--glossar <datei>] <pfad>...")


class UsageError(Exception):
    """Aufruffehler: Exit 2."""


# --- Text vorbereiten ----------------------------------------------------------------------------

def yaml_header_end(lines):
    """Index der schließenden `---`-Zeile des YAML-Kopfs, oder -1, wenn es keinen Kopf gibt."""
    if not lines or lines[0].rstrip("\r") != "---":
        return -1
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r") == "---":
            return i
    return -1


_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def visible_lines(text, skip_comments_and_code):
    """Gibt die Zeilen zurück, die ein Gate prüft — gleich viele wie im Original.

    Ausgeblendete Teile (YAML-Kopf; bei Bedarf HTML-Kommentare und eingezäunte Codeblöcke) werden
    durch Leerzeichen ersetzt, damit Zeilennummern sich auf die Originaldatei beziehen.
    """
    return _visible(text, skip_comments_and_code)[0]


def open_fence(text):
    """Zeilennummer (ab 1) eines Codezauns, der bis zum Textende nicht geschlossen wird, sonst None."""
    return _visible(text, True)[1]


def _visible(text, skip_comments_and_code):
    lines = text.split("\n")
    out = []
    head_end = yaml_header_end(lines)
    in_comment = False
    fence = None  # (zeichen, länge) des offenen Codeblocks
    fence_line = None  # Zeilennummer, in der er geöffnet wurde
    for i, line in enumerate(lines):
        line = line.rstrip("\r")
        if i <= head_end:
            out.append("")
            continue
        if not skip_comments_and_code:
            out.append(line)
            continue
        if fence is not None:
            m = _FENCE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] \
                    and not line.strip().strip(fence[0]):
                fence = None
            out.append("")
            continue
        if not in_comment:
            m = _FENCE.match(line)
            if m:
                fence = (m.group(1)[0], len(m.group(1)))
                fence_line = i + 1
                out.append("")
                continue
        masked, in_comment = scan_comments(line, in_comment)
        out.append(masked)
    return out, (fence_line if fence is not None else None)


def scan_comments(line, in_comment, keep_width=True):
    """Liefert (sichtbarer Text, Kommentar am Zeilenende noch offen).

    `keep_width=True` (die Gates) ersetzt Kommentare durch Leerzeichen, damit Spalten erhalten
    bleiben; `keep_width=False` (scripts/zusammenstellen.py) entfernt sie.
    """
    fill = " " if keep_width else ""
    result = []
    pos = 0
    while pos < len(line):
        if in_comment:
            end = line.find("-->", pos)
            if end == -1:
                result.append(fill * (len(line) - pos))
                pos = len(line)
            else:
                result.append(fill * (end + 3 - pos))
                pos = end + 3
                in_comment = False
        else:
            start = line.find("<!--", pos)
            if start == -1:
                result.append(line[pos:])
                pos = len(line)
            else:
                result.append(line[pos:start])
                pos = start
                in_comment = True
                result.append(fill * 4)
                pos += 4
    return "".join(result), in_comment


# --- Gate: zahl ----------------------------------------------------------------------------------

_MARKER = re.compile(r"(?i)\[(?:gemessen|annahme|offen)\]|`(?:gemessen|annahme|offen)`")

# Ausnahmen, in dieser Reihenfolge entfernt (siehe Entscheidung 0004).
# Datum TT.MM.JJJJ oder JJJJ-MM-TT — Ausnahme für zahl, und für termin die Form eines „bis wann“.
_DATUM = (re.compile(r"(?<![\d.])\d{2}\.\d{2}\.\d{4}(?![\d.,]\d)"),
          re.compile(r"(?<![\d-])\d{4}-\d{2}-\d{2}(?![\d-])"))

_EXEMPT = [
    # Nummer am Anfang eines Überschriftentexts: `## 3.1 Ziele`
    re.compile(r"^ {0,3}#{1,6}[ \t]+\d+(?:\.\d+)*\.?(?=\s|$)"),
    # Datum TT.MM.JJJJ oder JJJJ-MM-TT
    *_DATUM,
    # Kapitelverweis nach Kapitel, Abschnitt oder siehe: `siehe 3.1`
    re.compile(r"(?i)\b(?:Kapitel|Abschnitt|siehe)[ \t]+\d+(?:\.\d+)*"),
    # Rechtsverweis nach Art., §, Abs., Nr., lit.: `Art. 50`, `§ 3`
    re.compile(r"(?:\bArt\.|§§?|\bAbs\.|\bNr\.|\blit\.)[ \t]*\d+[a-z]?\b"),
    # Kürzel aus Großbuchstaben mit Ziffern: `A6`, `L12`, `K3`, `B2B` (nicht `10GB`)
    re.compile(r"\b[A-Z]+\d+[A-Z0-9]*\b"),
    # Listennummer am Zeilenanfang, gefolgt von Leerraum: `1. ` / `1) `
    re.compile(r"^[ \t]*\d+[.)](?=[ \t])"),
]

_DIGIT = re.compile(r"\d")


# Bausteinkennung NN-slug: `05-ablauf` — nur ausgenommen, wenn vorlage/bausteine/<kennung>.md
# existiert; `10-fach` oder `24-stündige` zählen.
_BAUSTEIN_ID = re.compile(r"(?<![\w.,-])\d{2}-[a-z][a-z0-9-]*(?![\w-])")


def is_baustein_id(kennung):
    """True, wenn vorlage/bausteine/<kennung>.md im Repo des Skripts existiert."""
    return os.path.isfile(os.path.join(BAUSTEINE_DIR, kennung + ".md"))


def _blank_baustein_ids(text):
    return _BAUSTEIN_ID.sub(
        lambda m: " " * len(m.group(0)) if is_baustein_id(m.group(0)) else m.group(0), text)


def _vorgaenge_im_vermerk_leeren(line):
    """Die Zeile, in der die Vorgänge (`#<zahl>`, Issue-URL) innerhalb eines Vermerks `[offen: …]`
    geleert sind (0008): Eine Vorgangsnummer ist ein Verweis, keine Messung. Außerhalb eines Vermerks
    bleibt `#123` ein Befund."""
    def leeren(treffer):
        vermerk = _VORGANG_URL.sub(lambda m: " " * len(m.group(0)), treffer.group(0))
        return _VORGANG_NUMMER.sub(lambda m: " " * len(m.group(0)), vermerk)
    return _OFFEN_VERMERK.sub(leeren, line)


def namen_muster(namen):
    """Je Name aus dem Glossar ein Muster für das ganze Wort mit exakter Schreibweise, wie die
    Schreibweisenregel aus 0005, Punkt 10; längere Namen zuerst, damit ein kürzerer, der in einem
    längeren steckt, ihn nicht zerschneidet (0004)."""
    return [re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)")
            for name in sorted(set(namen), key=len, reverse=True)]


def zahl_violation(line, namen=()):
    """True, wenn die Zeile eine Ziffernfolge ohne Markierung und ohne Ausnahme enthält. `namen`
    sind Muster aus `namen_muster` — verbindliche Schreibweisen aus dem Glossar, deren Ziffern Teil
    eines Namens sind, keine Menge (0004)."""
    if not _DIGIT.search(line) or _MARKER.search(line):
        return False
    rest = _vorgaenge_im_vermerk_leeren(line)
    for pattern in namen:
        rest = pattern.sub(lambda m: " " * len(m.group(0)), rest)
    for pattern in _EXEMPT:
        rest = pattern.sub(lambda m: " " * len(m.group(0)), rest)
    rest = _blank_baustein_ids(rest)
    return bool(_DIGIT.search(rest))


# Spalten der festen Tabellen aus Entscheidung 0008, für `zahl` ausgenommen wie eine Listennummer —
# nur die genannte Zelle bzw. ihr Anfang, die übrigen Zellen der Zeile prüft das Gate wie sonst:
# - `Rang`: eine Zelle, die nur eine ganze Zahl enthält (eine Reihenfolge, keine Messung), nur in
#   einer Tabelle, die auch eine Spalte `Wert` hat;
# - `EVR`: eine Kennung am Zellanfang (`EVR-01`, `E2`, `W-3`);
# - `Wert`: dieselbe Kennung am Zellanfang (`BW-07 Beispielwert`), aber nur in einer Tabelle, die
#   auch eine Spalte `EVR`, `Rang` oder `Prüffrage` hat (26, 24, 27) — eine Spalte `Wert` gibt es
#   auch anderswo, etwa für Einstellungen.
RANG = "Rang"
_GANZZAHL = re.compile(r"^\d+$")
_HERVORHEBUNG_ZEICHEN = "*_`"
# Kennung: ein bis vier Großbuchstaben, ein Bindestrich oder keiner, ein bis drei Ziffern — danach
# endet das Wort (`Umsatz-2026`, `EVR-1234`, `E2.5`, `EVR-01:` sind keine Kennung).
_KENNUNG = re.compile(r"^[A-ZÄÖÜ]{1,4}-?\d{1,3}(?=\s|$)")
KENNUNG_SPALTE = "EVR"
WERT_SPALTE_NEBEN = ("EVR", RANG, "Prüffrage")


def ohne_hervorhebung(cell):
    """Zellinhalt ohne umschließende Hervorhebung und Leerraum (`**1**` → `1`)."""
    return cell.strip().strip(_HERVORHEBUNG_ZEICHEN).strip()


def _tabellen_ausnahmen(lines):
    """Kopie der Zeilen, in der die Ausnahmen der Spalten Rang, EVR und Wert geleert sind."""
    lines = list(lines)
    ersetzt = {}
    for _, header, rows in tables(lines):
        rang_col = column(header, RANG) if column(header, "Wert") is not None else None
        kennung_cols = [column(header, KENNUNG_SPALTE)]
        if any(column(header, name) is not None for name in WERT_SPALTE_NEBEN):
            kennung_cols.append(column(header, "Wert"))
        kennung_cols = [col for col in kennung_cols if col is not None]
        if rang_col is None and not kennung_cols:
            continue
        for nr, cells in rows:
            neu = list(cells)
            if rang_col is not None and rang_col < len(neu) \
                    and _GANZZAHL.match(ohne_hervorhebung(neu[rang_col])):
                neu[rang_col] = ""
            for col in kennung_cols:
                if col < len(neu):
                    zelle = ohne_hervorhebung(neu[col])
                    m = _KENNUNG.match(zelle)
                    if m:
                        neu[col] = zelle[m.end():]
            if neu != list(cells):
                ersetzt[nr] = "| " + " | ".join(neu) + " |"
    for nr, line in ersetzt.items():
        lines[nr - 1] = line
    return lines


def check_zahl(text, namen=()):
    """Zeilennummern mit unmarkierter Zahl. `namen`: verbindliche Schreibweisen aus dem Glossar
    (`glossar_namen`), als ganzes Wort ausgenommen (0004); ohne sie gelten nur die übrigen
    Ausnahmen."""
    muster = namen_muster(namen)
    lines = _tabellen_ausnahmen(visible_lines(text, True))
    return [nr for nr, line in enumerate(lines, 1) if zahl_violation(line, muster)]


# --- Gate: verlauf -------------------------------------------------------------------------------

def load_spuren(path, fold=True):
    """Liest die Phrasenliste: eine Phrase je Zeile, Leerzeilen und `#`-Zeilen ignoriert.

    `fold=True` (verlauf) liefert die Phrasen casefold, `fold=False` in der Schreibweise der Liste.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise UsageError(f"Phrasenliste nicht lesbar: {path}: {exc}")
    phrases = []
    for line in raw.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        phrases.append(line.casefold() if fold else line)
    if not phrases:
        raise UsageError(f"Phrasenliste enthält keine Phrase: {path}")
    return phrases


def check_verlauf(text, phrases):
    found = []
    for nr, line in enumerate(visible_lines(text, False), 1):
        folded = line.casefold()
        if any(p in folded for p in phrases):
            found.append(nr)
    return found


# --- Gate: recht ---------------------------------------------------------------------------------

_RECHT_TRIGGER = re.compile(r"\bDSGVO\b|\bAI Act\b|Rechtsgrundlage|(?:\bArt\.|§)[ \t]*\d")
_RECHTSSTAND = re.compile(r"Rechtsstand[ \t]+(?:\d{2}\.\d{2}\.\d{4}|\d{4}-\d{2}-\d{2})(?!\d)")
_KEINE_BERATUNG = re.compile(r"(?i)keine\s+Rechtsberatung")


def fehlende_rechtshinweise(text):
    """Was von `Rechtsstand <Datum>` und „keine Rechtsberatung“ im sichtbaren Text fehlt (ohne Kopf,
    Kommentare und Codeblöcke). Dieselben Muster gelten für `recht` und `einordnung` (0015)."""
    joined = "\n".join(visible_lines(text, True))
    return [teil for teil, muster in (("Rechtsstand <Datum>", _RECHTSSTAND),
                                      ("„keine Rechtsberatung“", _KEINE_BERATUNG))
            if not muster.search(joined)]


def check_recht(text):
    if not fehlende_rechtshinweise(text):
        return []
    lines = visible_lines(text, True)
    found = []
    first_trigger = None
    for nr, line in enumerate(lines, 1):
        if not line.strip():
            if first_trigger is not None:
                found.append(first_trigger)
            first_trigger = None
            continue
        if first_trigger is None and _RECHT_TRIGGER.search(line):
            first_trigger = nr
    if first_trigger is not None:
        found.append(first_trigger)
    return found


# --- Tabellen (messweg, fallback, Glossar) — Entscheidung 0005 ----------------------------------

# Tabellenzeile: beginnt (nach höchstens drei Leerzeichen, wie ein Codezaun) mit `|`.
_TABLE_ROW = re.compile(r"^ {0,3}\|")
_SEPARATOR_CELL = re.compile(r"^:?-+:?$")
_CELL_BORDER = re.compile(r"(?<!\\)\|")
# Zellinhalte, die als leer gelten (nach Trimmen); `offen` unabhängig von Groß-/Kleinschreibung,
# auch in der Markierungsform aus 0004 (`[offen]`, `` `offen` ``).
_EMPTY_CELLS = {"", "—", "–", "-", "…"}
_EMPTY_WORDS = {"offen", "[offen]", "`offen`"}


def split_cells(line):
    """Zellen einer Tabellenzeile, getrimmt; `\\|` trennt keine Zellen."""
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [cell.strip() for cell in _CELL_BORDER.split(inner)]


def is_separator(line):
    cells = split_cells(line)
    return all(_SEPARATOR_CELL.match(cell) for cell in cells)


def tables(lines):
    """Liefert je Tabelle (Kopfzeilennummer, Kopfzellen klein, [(zeilennummer, zellen), ...]).

    Eine Tabelle ist ein Block aufeinanderfolgender Tabellenzeilen, dessen zweite Zeile eine
    Trennzeile (`|---|`) ist. Zeilennummern zählen ab 1.
    """
    i = 0
    while i < len(lines):
        if not _TABLE_ROW.match(lines[i]):
            i += 1
            continue
        start = i
        while i < len(lines) and _TABLE_ROW.match(lines[i]):
            i += 1
        if i - start >= 2 and is_separator(lines[start + 1]):
            header = [cell.casefold() for cell in split_cells(lines[start])]
            rows = [(nr + 1, split_cells(lines[nr])) for nr in range(start + 2, i)]
            yield start + 1, header, rows


def column(header, name):
    """Index der ersten Spalte, deren Kopftext `name` ist (Groß-/Kleinschreibung egal), sonst None."""
    name = name.casefold()
    return header.index(name) if name in header else None


def cell_at(cells, index):
    return cells[index] if index < len(cells) else ""


def is_empty(cell):
    cell = cell.strip()
    return cell in _EMPTY_CELLS or cell.casefold() in _EMPTY_WORDS


_BAUSTEIN_FIELD = re.compile(r"^baustein:(.*)$")
# Wert in Anführungszeichen, danach höchstens ein Kommentar.
_QUOTED_VALUE = re.compile(r"""^("|')(.*?)\1[ \t]*(?:#.*)?$""")
# YAML-Kommentar: `#` am Anfang des Werts oder nach Leerraum.
_YAML_COMMENT = re.compile(r"(?:^|[ \t])#.*$")


def yaml_scalar(raw):
    """Liest einen einzeiligen YAML-Wert: Kommentar abgeschnitten, umschließende Anführungszeichen
    entfernt (`24-wertekette # x` → `24-wertekette`, `"a # b"` → `a # b`)."""
    raw = raw.strip()
    m = _QUOTED_VALUE.match(raw)
    if m:
        return m.group(2)
    return _YAML_COMMENT.sub("", raw).strip()


def baustein_of(text):
    """Wert von `baustein:` im YAML-Kopf, oder None (kein Kopf oder kein Feld)."""
    lines = [line.rstrip("\r") for line in text.split("\n")]
    end = yaml_header_end(lines)
    for line in lines[1:end] if end > 0 else []:
        m = _BAUSTEIN_FIELD.match(line)
        if m:
            return yaml_scalar(m.group(1))
    return None


# --- Gates: messweg, fallback --------------------------------------------------------------------

WERTEKETTE = "24-wertekette"
WERTE_IM_SYSTEM = "26-werte-im-system"
MESSWEG_BAUSTEINE = ("06-abnahme", WERTEKETTE, WERTE_IM_SYSTEM)
FALLBACK_BAUSTEINE = ("14-betrieb-uebergabe", "17-komponenten")


VORSCHLAEGE_ORDNER = "vorschlaege"


def vorschlag_kennung(path, text):
    """Die Kennung eines Vorschlags (0012, 0019): Liegt die Datei ohne Kopf direkt in einem Ordner
    `vorschlaege/` und heißt sie wie ein Baustein der Vorlage, ist es ihr Dateiname ohne `.md`;
    sonst None. Nur `fallback` und `bias` nutzen sie — die übrigen Gates mit Kopf bleiben beim
    geschriebenen Baustein."""
    if baustein_of(text) is not None:
        return None
    ordner, name = os.path.split(os.path.abspath(path))
    if os.path.basename(ordner) != VORSCHLAEGE_ORDNER or not name.endswith(".md"):
        return None
    kennung = name[:-len(".md")]
    return kennung if is_baustein_id(kennung) else None


def check_pflichtspalte(text, bausteine, key, required, kennung=None):
    """Befunde (zeile, grund) für Tabellen mit Spalte `key` ohne Spalte oder Wert `required`.

    Nur in Dateien, deren `baustein:` im Kopf in `bausteine` steht — oder, ohne Kopf, deren
    `kennung` aus `vorschlag_kennung` dort steht.
    """
    if (baustein_of(text) or kennung) not in bausteine:
        return []
    found = []
    for header_nr, header, rows in tables(visible_lines(text, True)):
        key_col = column(header, key)
        if key_col is None:
            continue
        req_col = column(header, required)
        if req_col is None:
            found.append((header_nr, f"Spalte {required} fehlt"))
            continue
        for nr, cells in rows:
            if not is_empty(cell_at(cells, key_col)) and is_empty(cell_at(cells, req_col)):
                found.append((nr, f"{required} fehlt"))
    return found


def check_messweg(text):
    return check_pflichtspalte(text, MESSWEG_BAUSTEINE, "Kennzahl", "Messweg")


def check_fallback(text, kennung=None):
    return check_pflichtspalte(text, FALLBACK_BAUSTEINE, "Modell", "Fallback", kennung)


# --- Gate: bias — Entscheidung 0006 --------------------------------------------------------------

BIAS_BAUSTEINE = FALLBACK_BAUSTEINE
BIAS_SPALTE = "Bias-Prüfung"
# Ausnahme: „nicht relevant“ irgendwo in der Zelle (Groß-/Kleinschreibung egal, zwischen den Wörtern
# beliebiger Leerraum einschließlich geschütztem und unsichtbarem Leerzeichen oder Bindestrich,
# Wortgrenzen ohne `_`) — gleich, was davor steht:
# Hervorhebung, Anführungszeichen, Zitatzeichen oder Text. Eine Liste von Vorzeichen wäre nie
# vollständig (Entscheidung 0006) ...
_NICHT_RELEVANT = re.compile(r"(?i)(?<![^\W_])nicht[\s\u200b-]+relevant(?![^\W_])")
# ... und braucht danach „weil“ mit mindestens einem weiteren Wort. Wortgrenzen ohne `_`, damit
# schließende Hervorhebung (`_…weil_`) nicht als Wort zählt.
_WEIL_BEGRUENDUNG = re.compile(r"(?i)(?<![^\W_])weil(?![^\W_])[\W_]*[^\W_]")


def bias_ohne_begruendung(cell):
    """True, wenn in der Zelle ein „nicht relevant“ steht, dem bis zum nächsten Vorkommen (oder bis
    zum Zellende) kein „weil <Begründung>“ folgt — jedes Vorkommen für sich."""
    treffer = list(_NICHT_RELEVANT.finditer(cell))
    for m, folgend in zip(treffer, treffer[1:] + [None]):
        abschnitt = cell[m.end():folgend.start() if folgend else len(cell)]
        if not _WEIL_BEGRUENDUNG.search(abschnitt):
            return True
    return False


def check_bias(text, kennung=None):
    """Befunde (zeile, grund): Spalte oder Wert Bias-Prüfung fehlt (wie fallback), oder die
    Ausnahme „nicht relevant“ ist nicht begründet. `kennung` wie bei `check_pflichtspalte`."""
    found = check_pflichtspalte(text, BIAS_BAUSTEINE, "Modell", BIAS_SPALTE, kennung)
    if (baustein_of(text) or kennung) in BIAS_BAUSTEINE:
        for _, header, rows in tables(visible_lines(text, True)):
            key_col, req_col = column(header, "Modell"), column(header, BIAS_SPALTE)
            if key_col is None or req_col is None:
                continue
            for nr, cells in rows:
                if not is_empty(cell_at(cells, key_col)) and \
                        bias_ohne_begruendung(cell_at(cells, req_col)):
                    found.append((nr, "Begründung fehlt"))
    return sorted(found)


# --- Gate: termin — Entscheidung 0007 ------------------------------------------------------------

TERMIN_BAUSTEINE = ("09-zulieferungen",)
# Die vier Quellen eines Termins. Die Zelle beginnt mit einer davon, als ganzes Wort (Groß-/
# Kleinschreibung egal, danach darf Text folgen: `Vertrag (Abschnitt 4)`, `Ereignis: Messe`;
# `vertraglich` oder `Gesetzt` zählen nicht). Vorangestellte Satz- und Hervorhebungszeichen wie in
# `**Vertrag**` oder `„Wunsch“` zählen nicht mit.
TERMIN_QUELLEN = ("Vertrag", "Gesetz", "Ereignis", "Wunsch")
_QUELLE = re.compile(r"(?i)^[\W_]*(?:" + "|".join(TERMIN_QUELLEN) + r")(?![^\W_])")
# Die Zelle sagt selbst, dass sie unsicher ist: ein Fragezeichen irgendwo oder `offen` als ganzes
# Wort, in jeder Form (`offen`, `[offen]`, `[offen: Tag]`, `` `offen` ``).
_UNKLAR = re.compile(r"(?i)\?|(?<![^\W_])offen(?![^\W_])")
# Nur in der Quelle: die Markierung Annahme (`[Annahme]`, `[Annahme: …]`, `` `Annahme` ``) — eine
# vermutete Quelle ist keine. Das bloße Wort zählt nicht (`Vertrag: Annahme des Angebots`).
_ANNAHME = re.compile(r"(?i)\[[ \t]*annahme(?![^\W_])[^\]]*\]|`annahme`")
_HERVORHEBUNG = "*_`~ "


def quelle_grund(quelle):
    """Befundgrund für eine ausgefüllte Quellzelle, oder None, wenn sie reicht."""
    if not _QUELLE.match(quelle):
        return "Quelle unbekannt"
    if _UNKLAR.search(quelle) or _ANNAHME.search(quelle):
        return "Quelle unklar"
    return None


def datum_grund(datum):
    """Befundgrund für eine ausgefüllte Zelle Datum, oder None: Sie enthält einen Tag wie in 0004,
    ohne Fragezeichen und ohne `offen`. Ausdrücklich offen (leer, `offen`, `—`) prüft der Aufrufer
    vorher über is_empty — ein ehrlich offener Termin ist erlaubt, „im Herbst“ nicht."""
    if _UNKLAR.search(datum):
        return "Datum unklar"
    if not any(p.search(datum) for p in _DATUM):
        return "Datum ohne Tag"
    return None


def bis_wann_grund(bis_wann, termine):
    """Befundgrund für ein ausgefülltes „bis wann“, oder None: Es reicht ein Datum wie in 0004
    oder der Name eines Termins mit Tag aus der Termintabelle derselben Datei (`zwei Wochen vor
    Go-live`, wenn Go-live dort ein Datum hat)."""
    if _UNKLAR.search(bis_wann):
        return "bis wann unklar"
    if any(p.search(bis_wann) for p in _DATUM):
        return None
    for termin in termine:
        if re.search(r"(?<!\w)" + re.escape(termin) + r"(?!\w)", bis_wann, re.IGNORECASE):
            return None
    return "bis wann ohne Datum"


def check_termin(text):
    """Befunde (zeile, grund): Spalte oder Wert Quelle fehlt bei einem Datum, die Quelle ist keine
    der vier oder unklar; Spalte oder Wert bis wann fehlt bei einer Zulieferung, ist unklar oder
    nennt weder ein Datum noch einen Termin mit Tag; ein Datum ist weder ein Tag noch offen."""
    found = check_pflichtspalte(text, TERMIN_BAUSTEINE, "Datum", "Quelle")
    found += check_pflichtspalte(text, TERMIN_BAUSTEINE, "Zulieferung", "bis wann")
    if baustein_of(text) not in TERMIN_BAUSTEINE:
        return sorted(found)
    alle = list(tables(visible_lines(text, True)))
    # Termintabelle: Spalten Termin und Datum. Ein „bis wann“ darf ihre Termine nennen — nur die,
    # deren Datum ein Tag ist; sonst reichte es die Unschärfe weiter (`vor Go-live`, Go-live offen).
    termine = []
    for _, header, rows in alle:
        termin_col, datum_col = column(header, "Termin"), column(header, "Datum")
        if termin_col is None or datum_col is None:
            continue
        for _, cells in rows:
            name = cell_at(cells, termin_col).strip(_HERVORHEBUNG)
            datum = cell_at(cells, datum_col)
            if not is_empty(name) and not is_empty(datum) and datum_grund(datum) is None:
                termine.append(name)
    for _, header, rows in alle:
        datum_col, quelle_col = column(header, "Datum"), column(header, "Quelle")
        zul_col, bis_col = column(header, "Zulieferung"), column(header, "bis wann")
        for nr, cells in rows:
            if datum_col is not None and not is_empty(cell_at(cells, datum_col)):
                grund = datum_grund(cell_at(cells, datum_col))
                if grund:
                    found.append((nr, grund))
            if datum_col is not None and quelle_col is not None:
                quelle = cell_at(cells, quelle_col)
                if not is_empty(cell_at(cells, datum_col)) and not is_empty(quelle):
                    grund = quelle_grund(quelle)
                    if grund:
                        found.append((nr, grund))
            if zul_col is not None and bis_col is not None:
                bis_wann = cell_at(cells, bis_col)
                if not is_empty(cell_at(cells, zul_col)) and not is_empty(bis_wann):
                    grund = bis_wann_grund(bis_wann, termine)
                    if grund:
                        found.append((nr, grund))
    return sorted(found)


# --- Gates: evr-vollstaendig, gehalten-durch, rangfolge-vollstaendig — Entscheidung 0008 ----------

EVR_BAUSTEINE = (WERTE_IM_SYSTEM,)
RANGFOLGE_BAUSTEINE = (WERTEKETTE,)
# Pflichtspalten einer EVR. Den Messweg prüft `messweg`, nicht dieses Gate — eine Zelle, ein Befund.
EVR_PFLICHT = ("Bedrohung", "Gegenmaßnahme", "Kennzahl", "Schaden")
SCHADEN = "Schaden"
SCHADEN_WERTE = ("ja", "nein")
GEHALTEN_DURCH = "gehalten durch"
# Die feste Liste für `gehalten durch`: einer oder mehrere, durch Komma getrennt.
HALTER = ("code", "gate", "prompt", "oberflaeche", "mensch", "betrieb")
# Schreibweisen aus der Praxis, die auf einen Wert der Liste abgebildet werden.
HALTER_ALIAS = {"oberfläche": "oberflaeche", "hook": "gate"}
NUR_PROMPT = "nur prompt bei Schaden (Grundsatz: Regel mit Schaden ist Code)"
HALTER_OFFEN = "gehalten durch offen"
# Erläuterung in Klammern hinter einem Wert (`Code (Filter in app.py)`), innen beliebiger Text.
_KLAMMER = re.compile(r"\([^()]*\)")
# Vermerk eines geplanten Halters: `[offen]`, `[offen: …]`.
_OFFEN_VERMERK = re.compile(r"(?i)\[[ \t]*offen(?![^\W_])[^\]]*\]")
# Trenner zwischen den Werten: `,`, `+`, `/` oder das Wort `und`.
_HALTER_TRENNER = re.compile(r"(?i)[,+/]|(?<![^\W_])und(?![^\W_])")
# Vorgang in einem Vermerk (0008): `#<zahl>` oder eine Issue-URL (`…/issues/<zahl>`).
_VORGANG_NUMMER = re.compile(r"(?<![\w&#])#\d+(?![\w])")
_VORGANG_URL = re.compile(r"(?i)https?://[^\s()\[\]<>]+/issues/\d+(?![\w])")
# Geplante Halter, die `nur prompt bei Schaden` aufheben, wenn ihr Vermerk einen Vorgang trägt (0008).
HALTER_GEPLANT_HEBT_AUF = ("code", "gate")


def halter_eintraege(zelle):
    """([(Eintrag wie geschrieben, Wert der Liste oder None)], offen vermerkt) für eine Zelle
    `gehalten durch`: Klammern und der Vermerk offen fallen weg, getrennt wird an `,`, `+`, `/` und
    `und`; Groß-/Kleinschreibung und Hervorhebung zählen nicht, `oberfläche` und `hook` sind Aliase."""
    text = zelle
    while _KLAMMER.search(text):
        text = _KLAMMER.sub(" ", text)
    offen = bool(_OFFEN_VERMERK.search(text))
    text = _OFFEN_VERMERK.sub(" ", text)
    eintraege = []
    for teil in _HALTER_TRENNER.split(text):
        teil = " ".join(ohne_hervorhebung(teil).split())
        if not teil:
            continue
        wert = HALTER_ALIAS.get(teil.casefold(), teil.casefold())
        eintraege.append((teil, wert if wert in HALTER else None))
    return eintraege, offen


def halter_vermerke(zelle):
    """[(mit Vorgang, {geplante Werte der Liste})] je Vermerk `[offen]`/`[offen: …]` einer Zelle
    `gehalten durch` (0008). Gelesen wird die Zelle, wie sie steht — vor dem Entfernen der Klammern
    in `halter_eintraege`, denn die Vorgangsnummer steht meist in der Klammer des Vermerks
    (`[offen: code (Sperre, #123)]`). Ein Vorgang ist `#<zahl>` oder eine Issue-URL; die geplanten
    Werte stehen im Vermerk vor der Klammer, normiert wie in `halter_eintraege`."""
    vermerke = []
    for treffer in _OFFEN_VERMERK.finditer(zelle):
        vermerk = treffer.group(0)
        mit_vorgang = bool(_VORGANG_NUMMER.search(vermerk) or _VORGANG_URL.search(vermerk))
        innen = re.sub(r"(?i)^\[[ \t]*offen", "", vermerk)[:-1].lstrip(" \t:")
        innen = _VORGANG_URL.sub(" ", innen)
        while _KLAMMER.search(innen):
            innen = _KLAMMER.sub(" ", innen)
        innen = _VORGANG_NUMMER.sub(" ", innen)
        geplant = set()
        for teil in _HALTER_TRENNER.split(innen):
            teil = " ".join(ohne_hervorhebung(teil).split()).casefold()
            wert = HALTER_ALIAS.get(teil, teil)
            if wert in HALTER:
                geplant.add(wert)
        vermerke.append((mit_vorgang, geplant))
    return vermerke


# Leer-Regel nur für evr-vollstaendig (0008, Punkt 6), über die aus 0005 hinaus: Eine Pflichtzelle
# einer Anforderung, die ausdrücklich nichts sagt, fehlt. Die Leer-Regel aus 0005 (`is_empty`) bleibt
# für alle anderen Gates, wie sie ist.
_EVR_LEER_WOERTER = {"keine", "tbd", "n/a"}
_HTML_TAG = re.compile(r"</?[A-Za-z][^<>]*>")


def evr_leer(cell):
    """True, wenn die Zelle nichts sagt: leer nach 0005, `keine`, `tbd`, `n/a` (Groß-/Kleinschreibung
    egal, ein Punkt dahinter auch), nur Fragezeichen oder nur Auszeichnung (`**`, `&nbsp;`, `<br>`)."""
    if is_empty(cell):
        return True
    rest = _HTML_TAG.sub(" ", html.unescape(cell))
    rest = "".join(char for char in rest if unicodedata.category(char) != "Cf")
    rest = " ".join(rest.split()).strip(_HERVORHEBUNG_ZEICHEN + "~ ")
    if not rest.strip("?") or is_empty(rest):
        return True
    return rest.rstrip(".").casefold() in _EVR_LEER_WOERTER


def anforderungszeilen(rows):
    """Die Zeilen einer EVR-Tabelle, die etwas enthalten — mit oder ohne Kennung in `EVR`. Eine ganz
    leere Zeile (jede Zelle leer im Sinn von `evr_leer`) ist keine Anforderung."""
    return [(nr, cells) for nr, cells in rows if not all(evr_leer(cell) for cell in cells)]


def schaden_wert(cell):
    """`ja` oder `nein` (Groß-/Kleinschreibung und Hervorhebung egal), sonst None."""
    value = ohne_hervorhebung(cell).casefold()
    return value if value in SCHADEN_WERTE else None


def check_evr(text):
    """Befunde (zeile, grund) in jeder Tabelle mit Spalte EVR: eine Pflichtspalte fehlt (an der
    Kopfzeile); eine Zeile mit Inhalt hat keine Kennung (`EVR fehlt`) oder keine Bedrohung,
    Gegenmaßnahme, Kennzahl oder Schaden (leer nach `evr_leer`); Schaden ist weder ja noch nein."""
    if baustein_of(text) not in EVR_BAUSTEINE:
        return []
    found = []
    for header_nr, header, rows in tables(visible_lines(text, True)):
        evr_col = column(header, "EVR")
        if evr_col is None:
            continue
        pflicht = [(spalte, column(header, spalte)) for spalte in EVR_PFLICHT]
        found += [(header_nr, f"Spalte {spalte} fehlt") for spalte, col in pflicht if col is None]
        schaden_col = column(header, SCHADEN)
        for nr, cells in anforderungszeilen(rows):
            if evr_leer(cell_at(cells, evr_col)):
                found.append((nr, "EVR fehlt"))
            for spalte, col in pflicht:
                if col is not None and evr_leer(cell_at(cells, col)):
                    found.append((nr, f"{spalte} fehlt"))
            if schaden_col is not None:
                schaden = cell_at(cells, schaden_col)
                if not evr_leer(schaden) and schaden_wert(schaden) is None:
                    found.append((nr, "Schaden weder ja noch nein"))
    return sorted(found)


def check_gehalten_durch(text):
    """Befunde (zeile, grund) für jede Anforderung, mit oder ohne Kennung: Spalte oder Wert gehalten
    durch fehlt, ein Eintrag steht nicht in der festen Liste, ein Halter ist erst geplant und ohne
    Vorgang, oder nur prompt hält eine Anforderung mit Schaden ja."""
    if baustein_of(text) not in EVR_BAUSTEINE:
        return []
    found = []
    for header_nr, header, rows in tables(visible_lines(text, True)):
        if column(header, "EVR") is None:
            continue
        halter_col = column(header, GEHALTEN_DURCH)
        if halter_col is None:
            found.append((header_nr, f"Spalte {GEHALTEN_DURCH} fehlt"))
            continue
        schaden_col = column(header, SCHADEN)
        for nr, cells in anforderungszeilen(rows):
            zelle = cell_at(cells, halter_col)
            if is_empty(zelle):
                found.append((nr, f"{GEHALTEN_DURCH} fehlt"))
                continue
            eintraege, offen = halter_eintraege(zelle)
            vermerke = halter_vermerke(zelle)
            # Jeder Vermerk zählt für sich (0008): einer ohne Vorgang gibt `gehalten durch offen`,
            # auch wenn ein anderer in derselben Zelle einen Vorgang trägt. Findet die rohe Zelle
            # keinen Vermerk, die bereinigte aber doch, bleibt es beim Befund.
            offen_ohne_vorgang = any(not mit_vorgang for mit_vorgang, _ in vermerke) \
                or (offen and not vermerke)
            if offen_ohne_vorgang:
                found.append((nr, HALTER_OFFEN))
            if not eintraege and not vermerke and not offen:
                found.append((nr, f"{GEHALTEN_DURCH} fehlt"))
                continue
            bekannt = set()
            for eintrag, wert in eintraege:
                if wert is None:
                    found.append((nr, f"unbekannter Wert {eintrag} (erlaubt: {', '.join(HALTER)})"))
                else:
                    bekannt.add(wert)
            # Ein geplanter Halter mit Vorgang ist eine dokumentierte Lücke (0008): Ein geplantes
            # `prompt` zählt für die Regel als prompt, ein geplantes `code` oder `gate` hebt sie auf,
            # die übrigen geplanten Werte zählen hier nicht.
            for mit_vorgang, geplant in vermerke:
                if mit_vorgang:
                    bekannt |= geplant & (set(HALTER_GEPLANT_HEBT_AUF) | {"prompt"})
            if bekannt == {"prompt"} and schaden_col is not None \
                    and schaden_wert(cell_at(cells, schaden_col)) == "ja":
                found.append((nr, NUR_PROMPT))
    return sorted(found)


def normalize_wert(cell):
    """Vergleichsform eines Werts: ohne Hervorhebung, Leerraum zusammengefasst, casefold."""
    return " ".join(ohne_hervorhebung(cell).split()).casefold()


def check_rangfolge(text):
    """Befunde (zeile, grund) in 24: Spalte oder Wert Rang fehlt bei einem Wert (wie messweg), der
    Rang ist keine ganze Zahl ab 1, oder er kommt doppelt vor (Befund an der späteren Zeile)."""
    found = check_pflichtspalte(text, RANGFOLGE_BAUSTEINE, "Wert", RANG)
    if baustein_of(text) not in RANGFOLGE_BAUSTEINE:
        return found
    vergeben = {}
    for _, header, rows in tables(visible_lines(text, True)):
        wert_col, rang_col = column(header, "Wert"), column(header, RANG)
        if wert_col is None or rang_col is None:
            continue
        for nr, cells in rows:
            rang = cell_at(cells, rang_col)
            if is_empty(cell_at(cells, wert_col)) or is_empty(rang):
                continue
            rang = ohne_hervorhebung(rang)
            if not _GANZZAHL.match(rang) or int(rang) < 1:
                found.append((nr, "Rang keine ganze Zahl ab 1"))
            elif int(rang) in vergeben:
                found.append((nr, f"Rang {int(rang)} doppelt, auch Zeile {vergeben[int(rang)]}"))
            else:
                vergeben[int(rang)] = nr
    return sorted(found)


def rangfolge_werte(text24):
    """Die Werte der Rangfolge in 24 (Tabellen mit den Spalten Wert und Rang), in Vergleichsform."""
    werte = set()
    for _, header, rows in tables(visible_lines(text24, True)):
        wert_col = column(header, "Wert")
        if wert_col is None or column(header, RANG) is None:
            continue
        werte.update(normalize_wert(cell_at(cells, wert_col)) for _, cells in rows
                     if not is_empty(cell_at(cells, wert_col)))
    return werte


def rangfolge_abgleich(text24, text26):
    """Befunde (zeile in 26, grund): Jede Anforderung in 26, mit oder ohne Kennung, nennt einen Wert,
    der in der Rangfolge von 24 steht. Ohne Spalte Wert kein Abgleich möglich — Befund an der
    Kopfzeile."""
    if baustein_of(text24) not in RANGFOLGE_BAUSTEINE or baustein_of(text26) not in EVR_BAUSTEINE:
        return []
    werte = rangfolge_werte(text24)
    found = []
    for header_nr, header, rows in tables(visible_lines(text26, True)):
        evr_col, wert_col = column(header, "EVR"), column(header, "Wert")
        if evr_col is None:
            continue
        if wert_col is None:
            found.append((header_nr, "Spalte Wert fehlt"))
            continue
        for nr, cells in anforderungszeilen(rows):
            wert = cell_at(cells, wert_col)
            if is_empty(wert):
                found.append((nr, "Wert fehlt"))
            elif normalize_wert(wert) not in werte:
                found.append((nr, "Wert nicht in der Rangfolge"))
    return found


def partner_im_ordner(path, text, erster, zweiter):
    """(pfad, text des Bausteins `erster`, pfad, text des Bausteins `zweiter`), wenn `path` einer der
    beiden ist (Baustein laut Kopf). Der andere ist (None, None), wenn er nicht als `<kennung>.md` mit
    diesem Baustein im Kopf im selben Ordner liegt. Ist `path` keiner der beiden: None."""
    kennung = baustein_of(text)
    if kennung not in (erster, zweiter):
        return None
    partner = zweiter if kennung == erster else erster
    other = os.path.join(os.path.dirname(path), partner + ".md")
    other_text = None
    if os.path.isfile(other) and not is_same_file(other, path):
        other_text = read_text(other)
        if baustein_of(other_text) != partner:
            other_text = None
    other = other if other_text is not None else None
    if kennung == erster:
        return path, text, other, other_text
    return other, other_text, path, text


def rangfolge_partner(path, text):
    """Das Paar (pfad24, text24, pfad26, text26), wenn `path` 24 oder 26 ist und der andere Baustein
    als `<kennung>.md` im selben Ordner liegt (Baustein laut Kopf), sonst None."""
    paar = partner_im_ordner(path, text, WERTEKETTE, WERTE_IM_SYSTEM)
    return paar if paar and None not in paar else None


# --- Gate: einordnung — Entscheidung 0015 --------------------------------------------------------

EINORDNUNG = "29-einordnung-ai-act"
EINORDNUNG_KURZ = "30-einordnung-kurz"


def _einordnung():
    """scripts/einordnung.py, wo die Ableitung steht — erst beim Gebrauch geladen, weil es selbst
    über dieses Modul liest. Ein Aufruffehler dort (Rechtsstand fehlt oder ist kaputt) ist hier einer."""
    import einordnung
    return einordnung


def check_einordnung(text):
    """Befunde (zeile, grund) in 29: Tabelle, Schritte und Antworten, Klasse gegen die Ableitung aus
    scripts/einordnung.py — dieselbe Funktion, nicht nachgebaut —, Rechtsstand und Hinweis; in 30
    Rechtsstand und Hinweis. Die leere Vorlage gibt keinen."""
    kennung = baustein_of(text)
    if kennung not in (EINORDNUNG, EINORDNUNG_KURZ):
        return []
    modul = _einordnung()
    try:
        return modul.befunde(text) if kennung == EINORDNUNG else modul.befunde_kurz(text)
    except modul.Aufruffehler as exc:
        raise UsageError(str(exc))


def einordnung_abgleich(text29, text30):
    """Befunde (zeile in 30, grund): Ein ausgefülltes 30 nennt die Klasse, die scripts/einordnung.py
    aus der Tabelle in 29 ableitet, und 29 selbst ebenso; `text29` None heißt, 29 liegt nicht im
    selben Ordner."""
    modul = _einordnung()
    try:
        return modul.abgleich_kurz(text29, text30)
    except modul.Aufruffehler as exc:
        raise UsageError(str(exc))


# --- Gate: glossar -------------------------------------------------------------------------------

GLOSSAR_NAME = "glossar.md"


def find_glossar(path):
    """Die erste glossar.md im Verzeichnis von `path` oder einem Elternverzeichnis, sonst None."""
    directory = os.path.dirname(os.path.abspath(path))
    while True:
        candidate = os.path.join(directory, GLOSSAR_NAME)
        if os.path.isfile(candidate):
            return candidate
        parent = os.path.dirname(directory)
        if parent == directory:
            return None
        directory = parent


def glossar_zeilen(path):
    """(verbindliche Schreibweise, falsche Schreibweisen) je Zeile der Glossartabellen (0005,
    Punkt 7); UsageError, wenn die Datei nicht lesbar ist oder keine solche Tabelle hat."""
    text = read_text(path)
    zeilen = []
    has_table = False
    for _, header, rows in tables(visible_lines(text, True)):
        right_col = column(header, "verbindliche Schreibweise")
        wrong_col = column(header, "falsche Schreibweisen")
        if right_col is None or wrong_col is None:
            continue
        has_table = True
        for _, cells in rows:
            zeilen.append((cell_at(cells, right_col), cell_at(cells, wrong_col)))
    if not has_table:
        raise UsageError(f"Glossar ohne Tabelle mit den Spalten „verbindliche Schreibweise“ "
                         f"und „falsche Schreibweisen“: {path}")
    return zeilen


def load_glossar(path):
    """Liest (Fehlform-Muster, Fehlform, verbindliche Schreibweise) aus der Glossartabelle."""
    entries = []
    for right, wrongs in glossar_zeilen(path):
        for wrong in wrongs.split(","):
            wrong = wrong.strip()
            if is_empty(wrong):
                continue
            # Ganzes Wort, exakte Schreibweise: kein Wortzeichen davor oder danach.
            pattern = re.compile(r"(?<!\w)" + re.escape(wrong) + r"(?!\w)")
            entries.append((pattern, wrong, right))
    return entries


def glossar_namen(path):
    """Die verbindlichen Schreibweisen mit Ziffer aus der Glossartabelle (`Bitrix24`, `n8n`), ohne
    umschließende Hervorhebung — die Ausnahme vom Gate `zahl` (0004). Fehler wie `load_glossar`."""
    namen = []
    for right, _ in glossar_zeilen(path):
        name = ohne_hervorhebung(right)
        if not is_empty(name) and _DIGIT.search(name) and name not in namen:
            namen.append(name)
    return namen


def zahl_namen(files, explicit):
    """Je geprüfter Datei die Namen aus `glossar_namen` ihres Glossars — `explicit` (`--glossar`
    aus `alle`) oder die nächste glossar.md wie beim Gate `glossar` (0004). Ohne auffindbares
    Glossar keine Namen und kein Hinweis; ein Glossar, das nicht lesbar ist oder keine Tabelle hat,
    gibt ebenfalls keine Namen: Den Aufruffehler meldet das Gate `glossar`, `zahl` prüft dann nur
    strenger."""
    loaded = {}
    namen = {}
    for path, glossar in resolve_glossare(files, explicit, notes=[]).items():
        if glossar not in loaded:
            try:
                loaded[glossar] = glossar_namen(glossar)
            except UsageError:
                loaded[glossar] = []
        namen[path] = loaded[glossar]
    return namen


def check_glossar(text, entries):
    found = []
    for nr, line in enumerate(visible_lines(text, True), 1):
        for pattern, wrong, right in entries:
            if pattern.search(line):
                found.append((nr, f"{wrong} → {right}"))
    return found


# --- Aufruf --------------------------------------------------------------------------------------

def collect_files(paths):
    files = []
    for path in paths:
        if os.path.isdir(path):
            for root, dirs, names in os.walk(path):
                dirs.sort()
                for name in sorted(names):
                    if name.endswith(".md"):
                        files.append(os.path.join(root, name))
        elif os.path.isfile(path):
            files.append(path)
        else:
            raise UsageError(f"Pfad fehlt: {path}")
    return files


def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise UsageError(f"Datei nicht lesbar: {path}: {exc}")


def parse_args(argv):
    if not argv:
        raise UsageError("kein Gate angegeben")
    gate, rest = argv[0], argv[1:]
    if gate not in GATES and gate != ALLE:
        raise UsageError(f"unbekanntes Gate: {gate}")
    options = {}
    paths = []
    i = 0
    while i < len(rest):
        arg = rest[i]
        if arg in OPTIONS:
            if gate not in (OPTIONS[arg], ALLE):
                raise UsageError(f"{arg} gilt nur für das Gate {OPTIONS[arg]}")
            if i + 1 >= len(rest):
                raise UsageError(f"{arg} ohne Datei")
            options[arg] = rest[i + 1]
            i += 2
            continue
        paths.append(arg)
        i += 1
    if not paths:
        raise UsageError("kein Pfad angegeben")
    return gate, options, paths


def resolve_glossare(files, explicit, notes=None):
    """Glossarpfad je geprüfter Datei. Fehlt für eine Datei eins: Exit 2 (UsageError) — außer
    `notes` ist eine Liste (Aufruf aus `alle`, Entscheidung 0005); dann entfällt das Gate für diese
    Dateien und ein Hinweis kommt in `notes`. Ein explizites Glossar wird nie übersprungen."""
    resolved = {}
    missing = []
    for path in files:
        glossar = explicit or find_glossar(path)
        if glossar is None:
            if notes is None:
                raise UsageError(f"kein Glossar gefunden (keine {GLOSSAR_NAME} im Verzeichnis von "
                                 f"{path} oder darüber; --glossar <datei> angeben)")
            missing.append(path)
            continue
        resolved[path] = glossar
    if missing:
        weitere = f" und {len(missing) - 1} weiteren Dateien" if len(missing) > 1 else ""
        notes.append(f"glossar: entfällt — kein Glossar gefunden (keine {GLOSSAR_NAME} im "
                     f"Verzeichnis von {missing[0]}{weitere} oder darüber; --glossar <datei> "
                     f"angeben, um das Gate laufen zu lassen)")
    return resolved


def is_same_file(a, b):
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def run(argv, notes=None):
    """Liefert (Befunde, Aufruffehler je Gate). Ein einzelnes Gate wirft UsageError selbst; bei
    `alle` wird der Fehler eines Gates gesammelt und die übrigen Gates laufen weiter. Hinweise ohne
    Einfluss auf den Exit (bei `alle` der Entfall des Gates `glossar`, 0005) kommen in `notes`,
    wenn eine Liste übergeben ist, sonst entfallen sie."""
    gate, options, paths = parse_args(argv)
    files = collect_files(paths)
    texts = [(path, read_text(path)) for path in files]
    if gate != ALLE:
        return run_gate(gate, options, files, texts), []
    findings = []
    errors = []
    notes = [] if notes is None else notes
    for single in GATES:
        try:
            findings += run_gate(single, options, files, texts, notes)
        except UsageError as exc:
            errors.append(f"{single}: {exc}")
    return findings, errors


def run_gate(gate, options, files, texts, notes=None):
    """Befunde eines Gates. `notes` (nur aus `alle`): Liste für Hinweise; ist sie gegeben, entfällt
    `glossar` für Dateien ohne auffindbares Glossar, statt Exit 2 zu werfen."""
    phrases = load_spuren(options.get("--spuren") or DEFAULT_SPUREN) if gate == "verlauf" else None
    glossare = {}
    namen = zahl_namen(files, options.get("--glossar")) if gate == "zahl" else {}
    if gate == "glossar":
        resolved = resolve_glossare(files, options.get("--glossar"), notes)
        loaded = {}
        for path, glossar in resolved.items():
            if glossar not in loaded:
                loaded[glossar] = load_glossar(glossar)
            glossare[path] = (glossar, loaded[glossar])
    findings = []
    for path, text in texts:
        original = text.split("\n")

        def line_text(nr):
            return original[nr - 1].rstrip("\r").strip()

        if gate == "zahl":
            found = [(nr, line_text(nr)) for nr in check_zahl(text, namen.get(path, ()))]
        elif gate == "verlauf":
            found = [(nr, line_text(nr)) for nr in check_verlauf(text, phrases)]
        elif gate == "recht":
            found = [(nr, line_text(nr)) for nr in check_recht(text)]
        elif gate in ("fallback", "bias"):
            check = check_fallback if gate == "fallback" else check_bias
            found = [(nr, f"{grund}: {line_text(nr)}")
                     for nr, grund in check(text, vorschlag_kennung(path, text))]
        elif gate == "glossar":
            if path not in glossare:  # kein Glossar auffindbar, Gate entfällt (nur in `alle`)
                continue
            glossar, entries = glossare[path]
            # Die Glossardatei selbst wird nicht geprüft.
            found = [] if is_same_file(path, glossar) else check_glossar(text, entries)
        else:
            check = {"messweg": check_messweg, "termin": check_termin,
                     "evr-vollstaendig": check_evr, "gehalten-durch": check_gehalten_durch,
                     "rangfolge-vollstaendig": check_rangfolge,
                     "einordnung": check_einordnung}[gate]
            found = [(nr, f"{grund}: {line_text(nr)}") for nr, grund in check(text)]
        for nr, message in found:
            findings.append(f"{path}:{nr}: {gate}: {message}")
        if gate == "rangfolge-vollstaendig":
            # Abgleich 24 ↔ 26 im selben Ordner, Befund an der Zeile in 26 — gleich, welcher der
            # beiden geprüft wird; liegen beide im Aufruf, steht der Befund nur einmal da.
            paar = rangfolge_partner(path, text)
            if paar:
                _, text24, path26, text26 = paar
                zeilen26 = [zeile.rstrip("\r").strip() for zeile in text26.split("\n")]
                for nr, grund in rangfolge_abgleich(text24, text26):
                    line = f"{path26}:{nr}: {gate}: {grund}: {zeilen26[nr - 1]}"
                    if line not in findings:
                        findings.append(line)
        if gate == "einordnung":
            # Abgleich 30 ↔ 29 im selben Ordner, Befund an der Zeile in 30 — wie oben gleich, welcher
            # der beiden geprüft wird. 29 ohne 30 ist kein Befund, 30 ohne 29 schon.
            paar = partner_im_ordner(path, text, EINORDNUNG, EINORDNUNG_KURZ)
            if paar and paar[2] is not None:
                _, text29, path30, text30 = paar
                zeilen30 = [zeile.rstrip("\r").strip() for zeile in text30.split("\n")]
                for nr, grund in einordnung_abgleich(text29, text30):
                    line = f"{path30}:{nr}: {gate}: {grund}: {zeilen30[nr - 1]}"
                    if line not in findings:
                        findings.append(line)
    return findings


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    notes = []
    try:
        findings, errors = run(argv, notes)
    except UsageError as exc:
        print(f"gates.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    for line in findings:
        print(line)
    for note in notes:
        print(f"gates.py: {note}", file=sys.stderr)
    for error in errors:
        print(f"gates.py: {error}", file=sys.stderr)
    if errors:
        return 2
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
