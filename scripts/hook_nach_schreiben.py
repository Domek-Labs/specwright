#!/usr/bin/env python3
"""Hook nach dem Schreiben: prüft einen Baustein mit allen Gates, sobald Claude ihn geschrieben hat.

Vertrag: documents/decisions/0010-hooks-und-intern.md. Eingetragen in hooks/hooks.json als
`PostToolUse` mit dem Matcher `Write|Edit|MultiEdit`.

Liest das Hook-JSON von stdin (`cwd`, `tool_input.file_path`). Betroffen ist nur eine `*.md` unter
`<projekt>/documents/bausteine/`; `<projekt>` ist `CLAUDE_PROJECT_DIR`, sonst `cwd` aus dem JSON.
Ein relativer `file_path` gilt gegen `cwd`; verglichen wird nach `realpath` und ohne Rücksicht auf
Groß-/Kleinschreibung und Unicode-Normalform (auf einem Dateisystem ohne Unterscheidung, etwa unter
macOS, ist `Documents/Bausteine/x.MD` derselbe Baustein, und ein Umlaut im Pfad kann als NFC oder NFD
kommen). Für eine betroffene Datei laufen die Gates wie bei `gates.py alle <datei>` — als Funktion
`gates.run`, nicht nachgebaut.

Exit 2 bei einem Befund oder einem Aufruffehler eines Gates (etwa „Phrasenliste nicht lesbar“; ohne
auffindbares Glossar entfällt das Gate `glossar` wie in `alle`, documents/decisions/0018): die
Befundzeilen `datei:zeile: <gate>: <text>` und die Fehler auf stderr — nur stderr erreicht Claude
bei Exit 2. Exit 0 ohne Ausgabe bei einem sauberen Baustein, einer anderen Datei, fehlendem oder
kaputtem JSON und fehlendem `file_path`. Der Hook nimmt das Schreiben nicht zurück, er meldet nur.

Die Hilfen zum Lesen des Hook-JSON nutzt auch scripts/hook_vor_schreiben.py.

Nur Standardbibliothek.
"""
import json
import os
import sys
import unicodedata

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

import gates  # noqa: E402  (liegt neben diesem Skript)

BAUSTEINE = ("documents", "bausteine")


def read_event(stream):
    """Das Hook-JSON als dict, oder None bei fehlendem oder kaputtem JSON."""
    try:
        event = json.load(stream)
    except (ValueError, UnicodeDecodeError):
        return None
    return event if isinstance(event, dict) else None


def target_and_project(event):
    """(Zielpfad, Projektordner), beide nach `realpath`, oder None ohne `file_path`.

    Ein relativer `file_path` gilt gegen `cwd` aus dem JSON (sonst das Arbeitsverzeichnis des Hooks);
    Projektordner ist `CLAUDE_PROJECT_DIR`, sonst dieses `cwd`. `realpath` löst auch einen Pfad auf,
    den es noch nicht gibt — der vorhandene Teil wird aufgelöst, der Rest angehängt.
    """
    tool_input = event.get("tool_input")
    file_path = tool_input.get("file_path") if isinstance(tool_input, dict) else None
    if not isinstance(file_path, str) or not file_path:
        return None
    cwd = event.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        cwd = os.getcwd()
    project = os.environ.get("CLAUDE_PROJECT_DIR") or cwd
    return (os.path.realpath(os.path.join(cwd, file_path)),
            os.path.realpath(os.path.join(cwd, project)))


def fold(path):
    """Vergleichsschlüssel ohne Rücksicht auf Groß-/Kleinschreibung und Unicode-Normalform
    (kanonisches caseless matching nach Unicode: NFD, casefold, NFD)."""
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", path).casefold())


def parts_in_project(path, project):
    """Die Bestandteile von `path` unterhalb von `project` als Vergleichsschlüssel (`fold`) — oder
    None, wenn `path` nicht unter `project` liegt oder der Projektordner selbst ist. Beide Pfade schon
    nach `realpath`.

    Verglichen wird ohne Rücksicht auf Groß-/Kleinschreibung und Unicode-Normalform: `realpath`
    gleicht beides nicht an. Auf einem Dateisystem ohne Unterscheidung (macOS) ist `Ausgabe/`
    derselbe Ordner wie `ausgabe/`, und ein Ordner aus dem Finder steht meist in NFD, während ein
    Pfad, den Claude schreibt, meist in NFC kommt. Auf einem Dateisystem mit Unterscheidung (Linux)
    trifft das auch einen eigenen Ordner, der sich nur so unterscheidet — eine harmlose Übersperre.
    """
    rel = os.path.relpath(fold(path), fold(project))
    parts = rel.split(os.sep)
    if rel == os.curdir or parts[0] == os.pardir:
        return None
    return parts


def is_baustein(path, project):
    parts = parts_in_project(path, project)
    return (parts is not None and len(parts) > len(BAUSTEINE)
            and tuple(parts[:len(BAUSTEINE)]) == BAUSTEINE and parts[-1].endswith(".md")
            and os.path.isfile(path))


def check(path):
    """(Zeilen für stderr, Exit) — die Befunde und Aufruffehler von `gates.py alle <path>`."""
    try:
        findings, errors = gates.run([gates.ALLE, path])
    except gates.UsageError as exc:
        return [f"gates.py: {exc}"], 2
    lines = findings + [f"gates.py: {error}" for error in errors]
    return lines, (2 if lines else 0)


def main():
    event = read_event(sys.stdin)
    paths = target_and_project(event) if event is not None else None
    if paths is None or not is_baustein(*paths):
        return 0
    lines, code = check(paths[0])
    for line in lines:
        print(line, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
