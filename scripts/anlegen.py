#!/usr/bin/env python3
"""Anlegen: die leere Vorlage des Plugins in ein Vorhaben kopieren — ohne je etwas zu überschreiben.

Vertrag: documents/decisions/0011-gespraech-und-befehle.md (Kopierregel).

Aufruf:
    python3 scripts/anlegen.py <projektordner>

Kopiert `vorlage/bausteine/*.md`, `vorlage/glossar.md` und `vorlage/zusammenstellungen/*.yaml`
nach `<projektordner>/documents/` (`bausteine/`, `glossar.md`, `zusammenstellungen/`).

- Liegt unter `<projektordner>/documents/bausteine/` bereits mindestens eine `*.md` (auch in einem
  Unterordner, auch als Symlink), oder ist ein Zielname schon belegt (Datei, Verzeichnis oder
  Symlink, auch ein ins Leere zeigender), oder ist `documents/`, `documents/bausteine/` oder
  `documents/zusammenstellungen/` ein Symlink oder kein Verzeichnis: Exit 1, je Stelle eine Zeile
  `<pfad>: anlegen: <grund>` auf stdout, nichts geändert.
- Sonst wird angelegt, jede Datei mit O_CREAT|O_EXCL (ein Name, der zwischen Prüfung und Schreiben
  entsteht, wird nicht überschrieben). Schlägt ein Schreiben fehl, entfernt das Skript alles, was
  es in diesem Lauf angelegt hat. Exit 0, je angelegter Datei ihr Pfad auf stdout.
- Exit 2 bei Aufruffehler (kein oder mehr als ein Argument, Projektordner fehlt oder ist kein
  Verzeichnis, Vorlage unvollständig, Schreibfehler) mit Meldung auf stderr.

Nur Standardbibliothek.
"""
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from gates import UsageError  # noqa: E402  (liegt neben diesem Skript)

VORLAGE = os.path.join(os.path.dirname(SCRIPT_DIR), "vorlage")
USAGE = "Aufruf: python3 scripts/anlegen.py <projektordner>"


class Conflict(Exception):
    """Ein Zielname ist belegt: Exit 1."""


def vorlage_files():
    """[(quelle, ziel relativ zu documents/)] in fester Reihenfolge."""
    pairs = []
    for sub, suffix in (("bausteine", ".md"), ("zusammenstellungen", ".yaml")):
        directory = os.path.join(VORLAGE, sub)
        names = sorted(os.listdir(directory)) if os.path.isdir(directory) else []
        names = [n for n in names if n.endswith(suffix)
                 and os.path.isfile(os.path.join(directory, n))]
        if not names:
            raise UsageError(f"Vorlage unvollständig: keine *{suffix} in {directory}")
        pairs += [(os.path.join(directory, n), os.path.join(sub, n)) for n in names]
    glossar = os.path.join(VORLAGE, "glossar.md")
    if not os.path.isfile(glossar):
        raise UsageError(f"Vorlage unvollständig: {glossar} fehlt")
    pairs.append((glossar, "glossar.md"))
    return pairs


def existing_bausteine(bausteine_dir):
    """Jede `*.md` unter documents/bausteine/ (rekursiv, Symlinks eingeschlossen)."""
    found = []
    if not os.path.isdir(bausteine_dir) or os.path.islink(bausteine_dir):
        return found
    for root, dirs, names in os.walk(bausteine_dir):
        dirs.sort()
        found += [os.path.join(root, n) for n in sorted(names) if n.endswith(".md")]
    return found


def conflicts(documents, dirs, targets):
    """Zeilen `<pfad>: anlegen: <grund>` für jede belegte Stelle."""
    lines = []
    for path in existing_bausteine(os.path.join(documents, "bausteine")):
        lines.append(f"{path}: anlegen: Baustein vorhanden")
    for path in dirs:
        if os.path.islink(path):
            lines.append(f"{path}: anlegen: Symlink statt Verzeichnis")
        elif os.path.lexists(path) and not os.path.isdir(path):
            lines.append(f"{path}: anlegen: vorhanden, kein Verzeichnis")
    for path in targets:
        if os.path.lexists(path):
            line = f"{path}: anlegen: vorhanden"
            if not any(existing.startswith(f"{path}: ") for existing in lines):
                lines.append(line)
    return lines


def write_new(path, data, made):
    """Legt `path` neu an und trägt ihn in `made` ein, sobald er angelegt ist; ein vorhandener Name
    (auch ein Symlink) ist ein FileExistsError und wird nicht eingetragen."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags, 0o666)
    made.append(path)
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)


def run(argv):
    """Liefert (angelegte Pfade, Konfliktzeilen)."""
    if len(argv) != 1:
        raise UsageError("genau ein Projektordner erwartet")
    project = argv[0]
    if not os.path.isdir(project):
        raise UsageError(f"Projektordner fehlt oder ist kein Verzeichnis: {project}")
    documents = os.path.join(project, "documents")
    dirs = [documents, os.path.join(documents, "bausteine"),
            os.path.join(documents, "zusammenstellungen")]
    pairs = [(src, os.path.join(documents, rel)) for src, rel in vorlage_files()]
    found = conflicts(documents, dirs, [dst for _, dst in pairs])
    if found:
        return [], found

    # Alles lesen, bevor irgendetwas angelegt wird.
    contents = []
    for src, dst in pairs:
        try:
            with open(src, "rb") as fh:
                contents.append((dst, fh.read()))
        except OSError as exc:
            raise UsageError(f"Vorlage nicht lesbar: {src}: {exc}")

    made_dirs = []
    made_files = []
    try:
        for path in dirs:
            if not os.path.isdir(path):
                os.mkdir(path)
                made_dirs.append(path)
        for dst, data in contents:
            write_new(dst, data, made_files)
    except OSError as exc:
        # Entfernt wird nur, was dieser Lauf selbst angelegt hat.
        for path in reversed(made_files):
            try:
                os.unlink(path)
            except OSError:
                pass
        for path in reversed(made_dirs):
            try:
                os.rmdir(path)
            except OSError:
                pass
        if isinstance(exc, FileExistsError):
            return [], [f"{exc.filename}: anlegen: vorhanden"]
        raise UsageError(f"Anlegen fehlgeschlagen, nichts geändert: {exc}")
    return made_files, []


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        made, found = run(argv)
    except UsageError as exc:
        print(f"anlegen.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    for line in found:
        print(line)
    if found:
        return 1
    for path in made:
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
