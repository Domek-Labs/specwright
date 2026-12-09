#!/usr/bin/env python3
"""Unabhängigkeitsprüfung: misst, wie nahe der Baum einer lokalen, nicht öffentlichen Referenz
kommt — ohne je Text der Referenz auszugeben.

Vertrag: documents/decisions/0021-leckpruefung-und-naehe.md.

Aufruf:
    python3 werkzeug/naehe.py --referenz <pfad> [--repo <pfad>] [--ohne <datei>]...
                              [--ausnahmen <datei>] [--zeige]

`--referenz` ist ein Ordner oder eine Datei der lokalen Referenzkopie. Gelesen werden `.md` und
`.txt` sowie der Zellentext von `.xlsx` (Inline-Strings und Shared Strings, über `zipfile`). Die
Referenz gehört nie ins Repo; `.gitignore` schließt `referenz/` aus.

Gemessen wird gegen jede Textdatei aus `git ls-files` (außer `--ohne` und der Ausnahmedatei):

1. **Gemeinsame Wortfolgen:** jede Folge von fünf Wörtern (kleingeschrieben, `\\w+`), die in einer
   Datei des Baums und in der Referenz vorkommt. Ausgenommen ist eine Folge, deren Wörter in der
   Datei des Baums alle in einem Vorkommen einer Wendung der Ausnahmedatei liegen oder kurze
   Bindewörter sind (`der`, `und`, `nach` …) — so bleibt „Art. 6 Abs. 3 der Verordnung (EU)
   2024/1689“ frei, ein Satz, der nur eine Wendung enthält, nicht.
2. **Je Leitfrage** (der Katalog aus `documents/konzept.md`, gelesen mit `scripts/leitfragen.py`)
   gegen jede fragenartige Stelle der Referenz — eine Zeile oder Tabellenzelle, die auf `?` endet,
   oder eine Excel-Zelle, die auf `?` endet oder in einer Spalte steht, deren Kopfzelle „frage“
   enthält: das Verhältnis von `difflib.SequenceMatcher` und die Stammüberdeckung (gemeinsame
   Wortstämme aus fünf Buchstaben ohne Füllwörter, geteilt durch die kleinere Menge). Verglichen
   wird nur mit Stellen aus mindestens vier Wörtern; die Stammüberdeckung zählt nur, wenn beide
   Seiten mindestens vier Stämme haben — darunter wäre schon ein einziger gemeinsamer Stamm 1,00.

Ausgabe auf stdout, nur Kennungen, Werte und Fundstellen:
    leitfrage <ID>: ratio <x> stamm <y> naechste <referenzdatei>:<zeile>
    <datei>:<zeile>: folge: <referenzdatei>:<zeile>
dazu eine Summenzeile auf stderr. `naechste` ist die Stelle mit dem höchsten Verhältnis; erreicht
nur die Stammüberdeckung die Schwelle, die Stelle mit der höchsten Überdeckung. Eine Excel-Fundstelle ist `<datei>:<blatt>!<zelle>`. `--zeige`
gibt zusätzlich den Text der Referenz aus — nur lokal: Ist `$CI` gesetzt, bricht das Skript mit
Exit 2 ab, bevor es etwas liest — auch wenn `CI` leer gesetzt ist.

`--ohne <datei>` (mehrfach) nimmt eine Datei des Baums aus; `--ohne documents/konzept.md` lässt
damit auch den Leitfragen-Vergleich weg.

Exit 1, wenn eine Folge nicht ausgenommen ist oder eine Leitfrage ratio ≥ 0,60 oder stamm ≥ 0,60
erreicht; sonst 0. Exit 2 bei fehlender Referenz, `--zeige` in der CI oder einem Aufruffehler.
Läuft nie in der CI. Nur Standardbibliothek.
"""
import argparse
import difflib
import os
import re
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "scripts"))

from leitfragen import katalog  # noqa: E402

AUSNAHMEN = os.path.join(HIER, "naehe-ausnahmen.txt")
FOLGE = 5
SCHWELLE = 0.60
STAMM = 5
# Unter diesen Größen ist ein Vergleich Zufall (ein gemeinsamer Stamm von einem wäre 1,00).
MIN_WOERTER = 4
MIN_STAEMME = 4
WORT = re.compile(r"\w+")
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
ZELLE = re.compile(r"^([A-Z]+)(\d+)$")
# Kurze Wörter, die zwei Ausnahmewendungen verbinden dürfen („Art. 6 Abs. 3 der Verordnung …“).
BINDEWOERTER = {"der", "die", "das", "des", "dem", "den", "und", "oder", "nach", "gemäß", "im", "in",
                "von", "vom", "zu", "zur", "zum", "mit", "für", "sowie", "eines", "einer"}
FUELLWOERTER = {
    "aber", "allem", "allen", "aller", "alles", "andere", "anderen", "damit", "davon", "denen",
    "deren", "diese", "diesem", "diesen", "dieser", "dieses", "durch", "eigentlich", "einem",
    "einen", "einer", "eines", "etwas", "gegen", "haben", "hatte", "immer", "innerhalb", "jedem",
    "jeden", "jeder", "jedes", "keine", "keinen", "keiner", "können", "könnte", "machen", "nicht",
    "nichts", "ohne", "schon", "sein", "seine", "selbst", "sollen", "sollte", "sondern", "unter",
    "werden", "welche", "welchem", "welchen", "welcher", "welches", "wenn", "wurde", "würde",
    "zwischen", "about", "there", "these", "their", "which", "while", "would", "should",
}


class Aufruffehler(Exception):
    """Exit 2."""


def woerter(text):
    return [w.lower() for w in WORT.findall(text)]


def staemme(text):
    return {w[:STAMM] for w in woerter(text) if len(w) >= STAMM and w not in FUELLWOERTER}


def stammueberdeckung(a, b):
    sa, sb = staemme(a), staemme(b)
    if len(sa) < MIN_STAEMME or len(sb) < MIN_STAEMME:
        return 0.0
    return len(sa & sb) / min(len(sa), len(sb))


def verhaeltnis(a, b):
    return difflib.SequenceMatcher(None, " ".join(woerter(a)), " ".join(woerter(b))).ratio()


# --- Referenz lesen -------------------------------------------------------------------------------

def spalte(ref):
    m = ZELLE.match(ref)
    return m.group(1) if m else ""


def xlsx_zellen(pfad):
    """[(ort, text, ist_frage, in_folge)] je nicht leerer Zelle; ort ist `<blatt>!<zelle>`."""
    with zipfile.ZipFile(pfad) as z:
        namen = z.namelist()
        geteilt = []
        if "xl/sharedStrings.xml" in namen:
            wurzel = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in wurzel.findall("x:si", NS):
                geteilt.append("".join(t.text or "" for t in si.iter(f"{{{NS['x']}}}t")))
        blaetter = sorted(n for n in namen if re.match(r"xl/worksheets/sheet\d+\.xml$", n))
        zellen = []
        for blatt in blaetter:
            kurz = os.path.splitext(os.path.basename(blatt))[0]
            wurzel = ET.fromstring(z.read(blatt))
            fragespalten, erste_zeile = set(), None
            for row in wurzel.iter(f"{{{NS['x']}}}row"):
                inhalt = []
                for c in row.findall("x:c", NS):
                    art, ref = c.get("t"), c.get("r", "")
                    if art == "inlineStr":
                        text = "".join(t.text or "" for t in c.iter(f"{{{NS['x']}}}t"))
                    elif art == "s":
                        v = c.find("x:v", NS)
                        i = int(v.text) if v is not None and v.text else -1
                        text = geteilt[i] if 0 <= i < len(geteilt) else ""
                    elif art == "str":
                        v = c.find("x:v", NS)
                        text = v.text if v is not None and v.text else ""
                    else:
                        continue
                    if text.strip():
                        inhalt.append((ref, text.strip()))
                if not inhalt:
                    continue
                if erste_zeile is None:
                    erste_zeile = row.get("r")
                    fragespalten = {spalte(r) for r, t in inhalt if "frage" in t.lower()}
                    zellen.extend((f"{kurz}!{r}", t, t.endswith("?"), True) for r, t in inhalt)
                    continue
                zellen.extend((f"{kurz}!{r}", t, t.endswith("?") or spalte(r) in fragespalten, True)
                              for r, t in inhalt)
        return zellen


def text_zeilen(pfad):
    """[(ort, text, ist_frage, in_folge)]: je Zeile ein Eintrag für die Wortfolgen, dazu je
    fragenartiger Zeile oder Tabellenzelle (endet auf `?`) ein Eintrag für den Leitfragen-Vergleich."""
    with open(pfad, encoding="utf-8", errors="replace") as f:
        zeilen = f.read().splitlines()
    ergebnis = []
    for nummer, zeile in enumerate(zeilen, 1):
        rein = zeile.strip()
        zellen = [z.strip() for z in rein.strip("|").split("|")] if rein.startswith("|") else [rein]
        fragen = [z for z in zellen if z.endswith("?")]
        ergebnis.append((str(nummer), zeile, False, True))
        ergebnis.extend((str(nummer), z, True, False) for z in fragen)
    return ergebnis


def referenz_lesen(wurzel):
    """{relativer pfad: [(ort, text, ist_frage, in_folge)]} für alle lesbaren Dateien unter `wurzel`."""
    if os.path.isfile(wurzel):
        dateien = [(os.path.basename(wurzel), wurzel)]
    else:
        dateien = []
        for ordner, _, namen in os.walk(wurzel):
            for name in sorted(namen):
                voll = os.path.join(ordner, name)
                dateien.append((os.path.relpath(voll, wurzel), voll))
    ergebnis = {}
    for rel, voll in sorted(dateien):
        endung = os.path.splitext(voll)[1].lower()
        try:
            if endung in (".md", ".txt"):
                ergebnis[rel] = text_zeilen(voll)
            elif endung == ".xlsx":
                ergebnis[rel] = xlsx_zellen(voll)
        except (OSError, zipfile.BadZipFile, ET.ParseError) as e:
            print(f"naehe.py: Referenz nicht lesbar: {rel} ({type(e).__name__})", file=sys.stderr)
    return ergebnis


# --- Baum lesen -----------------------------------------------------------------------------------

def git_dateien(repo):
    proc = subprocess.run(["git", "-C", repo, "ls-files", "-z"], capture_output=True)
    if proc.returncode != 0:
        raise Aufruffehler(f"kein Git-Repo: {repo}")
    return [p.decode("utf-8", "replace") for p in proc.stdout.split(b"\0") if p]


def token_mit_ort(eintraege):
    """[(wort, ort)] über eine Folge von (ort, text) — Wortfolgen laufen über Zeilengrenzen."""
    token = []
    for ort, text in eintraege:
        token.extend((w, ort) for w in woerter(text))
    return token


def folgen_mit_ort(eintraege):
    """{folge: ort} der ersten Fundstelle je Fünf-Wort-Folge über eine Folge von (ort, text)."""
    token = token_mit_ort(eintraege)
    folgen = {}
    for i in range(len(token) - FOLGE + 1):
        folge = tuple(w for w, _ in token[i:i + FOLGE])
        folgen.setdefault(folge, token[i][1])
    return folgen


def ausnahmen_lesen(pfad):
    if not os.path.isfile(pfad):
        raise Aufruffehler(f"Ausnahmedatei fehlt: {pfad}")
    with open(pfad, encoding="utf-8") as f:
        zeilen = [z.strip() for z in f]
    return [tuple(woerter(z)) for z in zeilen if z and not z.startswith("#") and woerter(z)]


def abgedeckt(woerter_liste, ausnahmen):
    """Positionen in `woerter_liste`, die in einem Vorkommen einer Ausnahmewendung liegen."""
    positionen = set()
    for phrase in ausnahmen:
        n = len(phrase)
        for i in range(len(woerter_liste) - n + 1):
            if tuple(woerter_liste[i:i + n]) == phrase:
                positionen.update(range(i, i + n))
    return positionen


# --- Lauf -----------------------------------------------------------------------------------------

def run(argv, umgebung=None):
    umgebung = os.environ if umgebung is None else umgebung
    parser = argparse.ArgumentParser(prog="naehe.py", description=__doc__.split("\n")[0])
    parser.add_argument("--referenz", required=True, help="lokale Referenzkopie (Ordner oder Datei)")
    parser.add_argument("--repo", default=".", help="Git-Repo (Standard: aktueller Ordner)")
    parser.add_argument("--ohne", action="append", default=[], metavar="DATEI",
                        help="Datei des Baums auslassen (mehrfach)")
    parser.add_argument("--ausnahmen", default=AUSNAHMEN, help="Ausnahmedatei (Gesetzeswendungen)")
    parser.add_argument("--zeige", action="store_true", help="Text der Referenz zeigen (nur lokal)")
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    try:
        if args.zeige and "CI" in umgebung:
            raise Aufruffehler("--zeige ist in der CI verboten ($CI ist gesetzt)")
        if not os.path.exists(args.referenz):
            raise Aufruffehler(f"Referenz fehlt: {args.referenz}")
        return messen(args)
    except Aufruffehler as e:
        print(f"naehe.py: {e}", file=sys.stderr)
        return 2


def messen(args):
    repo = os.path.abspath(args.repo)
    referenz = referenz_lesen(args.referenz)
    if not referenz:
        raise Aufruffehler(f"Referenz enthält keine lesbare .md-, .txt- oder .xlsx-Datei: {args.referenz}")
    ausnahmen = ausnahmen_lesen(args.ausnahmen)
    ohne = {os.path.normpath(p) for p in args.ohne}
    ausnahmedatei = os.path.realpath(args.ausnahmen)

    ref_folgen = {}
    ref_fragen = []
    texte = {}
    for datei, eintraege in referenz.items():
        for folge, ort in folgen_mit_ort([(o, t) for o, t, _, folge in eintraege if folge]).items():
            ref_folgen.setdefault(folge, f"{datei}:{ort}")
        for ort, text, frage, _ in eintraege:
            texte.setdefault(f"{datei}:{ort}", text)
            if frage and len(woerter(text)) >= MIN_WOERTER:
                ref_fragen.append((f"{datei}:{ort}", text))

    befunde = 0
    gezeigt = []
    zeilen = []
    for pfad in git_dateien(repo):
        if os.path.normpath(pfad) in ohne or os.path.realpath(os.path.join(repo, pfad)) == ausnahmedatei:
            continue
        try:
            with open(os.path.join(repo, pfad), "rb") as f:
                roh = f.read()
        except OSError:
            continue
        if b"\0" in roh:
            continue
        eintraege = [(str(n), z) for n, z in enumerate(roh.decode("utf-8", "replace").splitlines(), 1)]
        token = token_mit_ort(eintraege)
        woerter_liste = [w for w, _ in token]
        frei = abgedeckt(woerter_liste, ausnahmen)
        gemeldet = set()
        for i in range(len(token) - FOLGE + 1):
            folge, ort = tuple(woerter_liste[i:i + FOLGE]), token[i][1]
            if folge not in ref_folgen:
                continue
            if all(j in frei or woerter_liste[j] in BINDEWOERTER for j in range(i, i + FOLGE)):
                continue
            schluessel = (ort, ref_folgen[folge])
            if schluessel in gemeldet:
                continue
            gemeldet.add(schluessel)
            befunde += 1
            zeilen.append(f"{pfad}:{ort}: folge: {ref_folgen[folge]}")
            gezeigt.append(ref_folgen[folge])

    max_ratio = max_stamm = 0.0
    konzept = os.path.join(repo, "documents", "konzept.md")
    fragen = []
    if os.path.normpath("documents/konzept.md") not in ohne and os.path.isfile(konzept):
        with open(konzept, encoding="utf-8") as f:
            try:
                fragen = katalog(f.read())
            except ValueError:
                fragen = []
    if not fragen:
        print("naehe.py: keine Leitfragen gefunden — Vergleich je Leitfrage entfällt", file=sys.stderr)
    for kennung, _block, frage in fragen:
        ratio, stamm, ort_ratio, ort_stamm = 0.0, 0.0, "-", "-"
        for ort, text in ref_fragen:
            r = verhaeltnis(frage, text)
            if r > ratio:
                ratio, ort_ratio = r, ort
            u = stammueberdeckung(frage, text)
            if u > stamm:
                stamm, ort_stamm = u, ort
        # Entscheidet allein die Stammüberdeckung, ist die Stelle mit der höchsten Überdeckung die
        # nächste — sonst die mit dem höchsten Verhältnis.
        naechste = ort_stamm if stamm >= SCHWELLE and ratio < SCHWELLE else ort_ratio
        max_ratio, max_stamm = max(max_ratio, ratio), max(max_stamm, stamm)
        if ratio >= SCHWELLE or stamm >= SCHWELLE:
            befunde += 1
            gezeigt.append(naechste)
        zeilen.append(f"leitfrage {kennung}: ratio {ratio:.2f} stamm {stamm:.2f} naechste {naechste}")

    for zeile in zeilen:
        print(zeile)
    if args.zeige:
        for ort in dict.fromkeys(gezeigt):
            print(f"zeige {ort}: {texte.get(ort, '')}")
    folgen_zahl = sum(1 for z in zeilen if ": folge: " in z)
    print(f"naehe.py: folgen {folgen_zahl}, leitfragen {len(fragen)}, max ratio {max_ratio:.2f}, "
          f"max stamm {max_stamm:.2f}", file=sys.stderr)
    return 1 if befunde else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
