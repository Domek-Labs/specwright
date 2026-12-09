#!/usr/bin/env python3
"""Belege: zeigt zu jedem `<!-- beleg: <pfad>:<zeile> -->` die Zeile, auf die er zeigt — damit der
Mensch vor der Bestätigung vergleicht, ob die Aussage dort steht, statt einer gezählten Nummer zu
glauben.

Vertrag: documents/decisions/0012-bestand-und-eingangsdokumente.md, Punkte 7 und 8.

Aufruf:
    python3 scripts/belege.py <projektordner> <baustein.md | ->...

`-` liest einen Vorschlagstext von stdin (vor der Bestätigung ist noch nichts geschrieben). Eine
Bausteindatei muss eine `*.md` unter `<projektordner>/documents/` sein, kein Symlink.

Je gültigem Beleg eine Zeile `<pfad>:<zeile>: <inhalt der zeile>` auf stdout. Je Befund eine Zeile
`<quelle>:<zeile>: beleg: <grund>: <kommentar>` auf stdout, `<quelle>` ist die Bausteindatei oder
`-`. Gründe:

- `nicht in der Liste von bestand.py` — der Pfad steht nicht in der Ausgabe von
  `scripts/bestand.py <projektordner>` (ausgelassen, fehlt, liegt außerhalb, anders geschrieben);
- `Zeile fehlt (<n> Zeilen)` — die Datei hat weniger Zeilen;
- `Zeile leer` — die Zeile enthält nur Leerraum und kann keine Aussage tragen;
- `Form falsch` — ein Kommentar, der mit `<!-- beleg` beginnt, aber nicht genau
  `<!-- beleg: <pfad>:<zeile> -->` lautet (Zeile ab 1, einzeilig);
- `im Codeblock` — der Beleg steht in einem eingezäunten Codeblock; dort ist er kein Kommentar.

Gelesen werden nur die Bausteine bzw. stdin und Dateien aus der Liste von `bestand.py`; eine Datei
außerhalb der Liste wird nie geöffnet. Exit 0 ohne Befund, 1 mit mindestens einem Befund (die
gültigen Belege stehen trotzdem da), 2 bei Aufruffehler (Meldung auf stderr, stdout leer).

Nur Standardbibliothek.
"""
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

import bestand  # noqa: E402  (liegt neben diesem Skript)
import gates  # noqa: E402
from gates import UsageError  # noqa: E402

USAGE = "Aufruf: python3 scripts/belege.py <projektordner> <baustein.md | ->..."
STDIN = "-"

# Jeder Kommentar, der ein Beleg sein will — auch falsch geschriebene.
_ANY_BELEG = re.compile(r"<!--\s*beleg", re.IGNORECASE)
# Die eine gültige Form, ab dem Anfang des Kommentars.
_BELEG = re.compile(r"<!-- beleg: (?P<pfad>\S(?:.*?\S)?):(?P<zeile>[1-9][0-9]*) -->")


def file_lines(path):
    """Zeilen einer Datei aus der Liste, gezählt wie in einem Editor (`\\n` trennt)."""
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, encoding="utf-8", errors="replace", newline="") as fh:
        text = fh.read()
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line.rstrip("\r") for line in lines]


def fence_flags(lines):
    """Je Zeile True, wenn sie zu einem eingezäunten Codeblock gehört (Zäune eingeschlossen) — mit
    derselben Zaunregel wie die Gates (Entscheidung 0004)."""
    flags = []
    fence = None
    for line in lines:
        if fence is not None:
            m = gates._FENCE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] \
                    and not line.strip().strip(fence[0]):
                fence = None
            flags.append(True)
            continue
        m = gates._FENCE.match(line)
        if m:
            fence = (m.group(1)[0], len(m.group(1)))
            flags.append(True)
            continue
        flags.append(False)
    return flags


def find_belege(text):
    """[(zeile, kommentar, pfad, zeilennummer, im Codeblock)] in Textreihenfolge; pfad und
    zeilennummer sind None, wenn die Form falsch ist."""
    lines = text.split("\n")
    result = []
    for nr, (line, in_code) in enumerate(zip(lines, fence_flags(lines)), 1):
        for m in _ANY_BELEG.finditer(line):
            ok = _BELEG.match(line, m.start())
            if ok:
                result.append((nr, ok.group(0), ok.group("pfad"), int(ok.group("zeile")), in_code))
            else:
                end = line.find("-->", m.start())
                shown = line[m.start():end + 3] if end != -1 else line[m.start():]
                result.append((nr, shown, None, None, in_code))
    return result


def read_source(root, source):
    """Text eines Bausteins oder von stdin; ein Baustein liegt als `*.md` unter documents/."""
    if source == STDIN:
        return sys.stdin.read()
    documents = os.path.realpath(os.path.join(root, "documents"))
    path = os.path.realpath(source)
    if not source.endswith(".md") or os.path.islink(source) \
            or os.path.commonpath([documents, path]) != documents:
        raise UsageError(f"kein Baustein unter {os.path.join(root, 'documents')}: {source}")
    if not os.path.isfile(path):
        raise UsageError(f"Baustein fehlt: {source}")
    return gates.read_text(path)


def run(argv):
    """Liefert (Ausgabezeilen, Zahl der Befunde)."""
    if len(argv) < 2:
        raise UsageError("Projektordner und mindestens ein Baustein oder `-` erwartet")
    root, sources = argv[0], argv[1:]
    if sources.count(STDIN) > 1:
        raise UsageError("`-` höchstens einmal")
    allowed, _ = bestand.run([root])
    allowed = set(allowed)
    texts = [(source, read_source(root, source)) for source in sources]
    out, findings, cache = [], 0, {}
    for source, text in texts:
        for nr, comment, pfad, zeile, in_code in find_belege(text):
            grund = None
            if pfad is None:
                grund = "Form falsch"
            elif in_code:
                grund = "im Codeblock"
            elif pfad not in allowed:
                grund = "nicht in der Liste von bestand.py"
            else:
                if pfad not in cache:
                    cache[pfad] = file_lines(os.path.join(root, pfad))
                lines = cache[pfad]
                if zeile > len(lines):
                    grund = f"Zeile fehlt ({len(lines)} Zeilen)"
                elif not lines[zeile - 1].strip():
                    grund = "Zeile leer"
                else:
                    out.append(f"{pfad}:{zeile}: {lines[zeile - 1]}")
            if grund:
                findings += 1
                out.append(f"{source}:{nr}: beleg: {grund}: {comment}")
    return out, findings


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        out, findings = run(argv)
    except UsageError as exc:
        print(f"belege.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    sys.stdout.buffer.write("".join(f"{line}\n" for line in out).encode("utf-8"))
    sys.stdout.flush()
    if not out:
        print("belege.py: kein Beleg gefunden", file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
