#!/usr/bin/env python3
"""Leitfragen: gibt den Fragenkatalog aus Abschnitt 3 von `documents/konzept.md` aus, ganz oder nach
Blöcken. Der Katalog dort ist die einzige Quelle der Leitfragen (Entscheidung 0002); ein Skilltext
schreibt keine Frage ab, sondern ruft dieses Skript auf.

Vertrag: documents/decisions/0013-review-gegen-leitfragen.md; Blocknamen, Buchstaben der IDs und
Schalter: documents/decisions/0003-bloecke-und-ids.md.

Aufruf:
    python3 scripts/leitfragen.py [--konstellation] [--warum] [--gestaltung] [--umsetzung]
    python3 scripts/leitfragen.py - <<'REVIEW_ARGUMENTE'
    <schalter>
    REVIEW_ARGUMENTE

Die zweite Form ist die des Skills `review`: `-` als einziges Argument liest die Schalter von stdin.
So kommen die Argumente eines Aufrufs `/specwright:review …` ins Skript, ohne dass die Shell sie
auswertet — Backticks, `>`, `;`, `|`, `$(…)` und Anführungszeichen bleiben gewöhnliche Zeichen.
stdin wird an Leerraum zerlegt, sonst nichts: kein Quoting, kein Escape. Jedes Wort muss genau einer
der vier Schalter sein; ein leeres stdin heißt „ohne Schalter“.

Je Frage eine Zeile `<ID>\\t<Block>\\t<Frage>` auf stdout, in der Reihenfolge des Katalogs. Block ist
`K`, `Warum`, `Gestaltung` oder `Umsetzung`, abgeleitet aus dem Buchstaben der ID (`K`, `W`, `G`,
`U`). Die Markdown-Hervorhebung (`**…**`, `*…*`) ist aus der Frage entfernt.

Ohne Schalter kommen alle Fragen. Jeder Schalter wählt einen Block: `--konstellation` K, `--warum`
Warum, `--gestaltung` Gestaltung, `--umsetzung` Umsetzung. Mehrere Schalter sind erlaubt; die Fragen
kommen auch dann in Katalogreihenfolge, gleich in welcher Reihenfolge die Schalter stehen. Andere
Schalter gibt es nicht, auch keine früheren Namen.

Gelesen wird `documents/konzept.md` im Plugin — eine Ebene über dem Ordner dieses Skripts —, nie
eine Datei im Projektordner.

Exit 0 mit den Fragen. Exit 2 bei einem unbekannten Argument — auf der Kommandozeile oder auf
stdin —, bei `-` zusammen mit einem anderen Argument, bei stdin, das kein UTF-8 ist, oder wenn der
Katalog nicht lesbar ist (Datei fehlt oder lässt sich nicht lesen, Abschnitt 3 fehlt, keine Frage
darin); dann steht die Meldung auf stderr, jede Zeile beginnt mit `leitfragen.py:` oder `Aufruf:`, und
stdout bleibt leer. Geschrieben wird nichts.

Nur Standardbibliothek.
"""
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KONZEPT = os.path.join(os.path.dirname(SCRIPT_DIR), "documents", "konzept.md")

USAGE = ("Aufruf: python3 scripts/leitfragen.py [--konstellation] [--warum] [--gestaltung] "
         "[--umsetzung] "
         "| python3 scripts/leitfragen.py - (Schalter auf stdin)")
STDIN = "-"

# Block je Buchstabe der ID, in der Reihenfolge des Katalogs.
BLOCKS = {"K": "K", "W": "Warum", "G": "Gestaltung", "U": "Umsetzung"}
SWITCHES = {"--konstellation": "K", "--warum": "Warum", "--gestaltung": "Gestaltung",
            "--umsetzung": "Umsetzung"}

# Eine Zeile der Fragentabellen: `| <ID> | <Frage> | <fließt in> |`.
_ROW = re.compile(r"^\| ([KWGU]\d+) \| ([^|]*?) \|", re.M)
_STRONG = re.compile(r"\*\*(.+?)\*\*")
_EMPHASIS = re.compile(r"\*(.+?)\*")


class UsageError(Exception):
    """Aufruffehler: unbekanntes Argument oder Katalog nicht lesbar."""


def abschnitt(text, nummer):
    """Abschnitt `## <nummer>. …` von `konzept.md` bis zum nächsten `## `; ValueError, wenn er
    fehlt."""
    m = re.search(rf"^## {nummer}\. .*?(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise ValueError(f"Abschnitt {nummer} fehlt")
    return m.group(0)


def bereinigt(frage):
    """Die Frage ohne Markdown-Hervorhebung."""
    return _EMPHASIS.sub(r"\1", _STRONG.sub(r"\1", frage)).strip()


def katalog(konzept):
    """[(ID, Block, Frage)] aus Abschnitt 3 von `konzept` (dem Text von konzept.md), in
    Katalogreihenfolge, die Frage bereinigt. Die eine Lesefunktion für den Katalog — auch
    `tests/test_vorlage.py` liest die IDs hierüber."""
    return [(frage_id, BLOCKS[frage_id[0]], bereinigt(frage))
            for frage_id, frage in _ROW.findall(abschnitt(konzept, 3))]


def schalter_von_stdin(stream):
    """Die Wörter von stdin, an Leerraum zerlegt — ohne Quoting, damit kein Zeichen eine Bedeutung
    bekommt, die der Mensch nicht getippt hat."""
    try:
        return stream.buffer.read().decode("utf-8").split()
    except UnicodeDecodeError:
        raise UsageError("stdin ist kein UTF-8")


def run(argv, konzept_pfad=KONZEPT, stdin=None):
    """Liefert die Ausgabezeilen."""
    if STDIN in argv:
        if argv != [STDIN]:
            raise UsageError("`-` nur allein: die Schalter stehen dann auf stdin")
        argv = schalter_von_stdin(stdin or sys.stdin)
    for arg in argv:
        if arg not in SWITCHES:
            raise UsageError(f"unbekanntes Argument: {arg}")
    gewaehlt = {SWITCHES[arg] for arg in argv}
    try:
        with open(konzept_pfad, encoding="utf-8") as fh:
            text = fh.read()
        fragen = katalog(text)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise UsageError(f"Katalog nicht lesbar: {konzept_pfad}: {exc}")
    if not fragen:
        raise UsageError(f"Katalog nicht lesbar: {konzept_pfad}: keine Leitfrage in Abschnitt 3")
    return [f"{frage_id}\t{block}\t{frage}" for frage_id, block, frage in fragen
            if not gewaehlt or block in gewaehlt]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        out = run(argv)
    except UsageError as exc:
        print(f"leitfragen.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    sys.stdout.buffer.write("".join(f"{line}\n" for line in out).encode("utf-8"))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
