#!/usr/bin/env python3
"""Hook vor dem Schreiben: keine Fassung von Hand nach `ausgabe/`.

Vertrag: documents/decisions/0010-hooks-und-intern.md. Eingetragen in hooks/hooks.json als
`PreToolUse` mit dem Matcher `Write|Edit|MultiEdit`.

Liest das Hook-JSON von stdin wie scripts/hook_nach_schreiben.py (dieselben Hilfen). Liegt der
Zielpfad nach `realpath` in `<projekt>/ausgabe/` — `<projekt>` ist `CLAUDE_PROJECT_DIR`, sonst `cwd`;
Groß-/Kleinschreibung und Unicode-Normalform zählen nicht, `Ausgabe/` ist unter macOS derselbe
Ordner —, endet der Hook mit Exit 2 und einem Hinweis auf stderr: Fassungen entstehen nur über
`/specwright:export`, das `scripts/zusammenstellen.py` aufruft und vor dem Schreiben prüft. Claude
Code führt den Schreibvorgang dann nicht aus. Jedes andere Ziel, fehlendes oder kaputtes JSON und
fehlender `file_path`: Exit 0 ohne Ausgabe.

`zusammenstellen.py` schreibt aus Python, nicht über ein Werkzeug von Claude Code; der Hook berührt
es nicht. Ein eigenes Ziel über `--ausgabe` kennt der Hook nicht.

Nur Standardbibliothek.
"""
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from hook_nach_schreiben import fold, parts_in_project, read_event, target_and_project  # noqa: E402

AUSGABE = "ausgabe"
HINWEIS = ("specwright: {pfad} liegt in ausgabe/. Eine Fassung entsteht nur über /specwright:export "
           "(scripts/zusammenstellen.py prüft sie vor dem Schreiben), nicht von Hand. Nichts "
           "geschrieben (Entscheidung 0010).")


def in_ausgabe(target, project):
    """True, wenn das Ziel (nach `realpath`) in `<projekt>/ausgabe/` liegt, Schreibweise und
    Unicode-Normalform egal.

    Zwei Wege: `ausgabe` ist der erste Bestandteil unterhalb des Projekts — oder `ausgabe/` ist selbst
    ein Symlink (etwa auf ein Laufwerk), und das Ziel liegt nach `realpath` dort.
    """
    parts = parts_in_project(target, project)
    if parts is not None and parts[0] == AUSGABE:
        return True
    ausgabe = os.path.realpath(os.path.join(project, AUSGABE))
    return fold(target) == fold(ausgabe) or parts_in_project(target, ausgabe) is not None


def main():
    event = read_event(sys.stdin)
    paths = target_and_project(event) if event is not None else None
    if paths is None:
        return 0
    target, project = paths
    if not in_ausgabe(target, project):
        return 0
    print(HINWEIS.format(pfad=target), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
