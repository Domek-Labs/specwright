#!/usr/bin/env python3
"""Vorschlag: aus der Konstellation (Leitfrage K1) die Standard-Zusammenstellungen ableiten.

Vertrag: documents/decisions/0011-gespraech-und-befehle.md (`vorhaben.yaml`); Zuordnung nach
documents/konzept.md, Abschnitt 5.

Aufruf:
    python3 scripts/vorschlag.py <documents-ordner>

Liest `<documents-ordner>/vorhaben.yaml` in der YAML-Teilmenge aus Entscheidung 0002 — dazu ein
Block wie `schaetzung:` aus Entscheidung 0019, den es nicht auswertet — und gibt je Zeile den Namen
einer Standard-Zusammenstellung auf stdout aus:

    konstellation: direkt          → endkunde, intern
    konstellation: subunternehmer  → auftraggeber, intern  (Hinweis zu endkunde auf stderr)
    konstellation: eigen           → intern

Exit 0 mit Vorschlag, 2 bei Aufruffehler (Datei fehlt, Formatfehler, `konstellation` fehlt oder
hat einen unbekannten Wert) mit Meldung auf stderr und leerem stdout.

Nur Standardbibliothek.
"""
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

import gates  # noqa: E402  (liegt neben diesem Skript)
from gates import UsageError  # noqa: E402
from zusammenstellen import numbered, parse_subset  # noqa: E402

VORHABEN_NAME = "vorhaben.yaml"
VORSCHLAEGE = {
    "direkt": ("endkunde", "intern"),
    "subunternehmer": ("auftraggeber", "intern"),
    "eigen": ("intern",),
}
HINWEISE = {
    "subunternehmer": "endkunde nur, wenn der Generalunternehmer es weitergeben will",
}
USAGE = "Aufruf: python3 scripts/vorschlag.py <documents-ordner>"


def run(argv):
    """Liefert (Zusammenstellungen, Hinweis oder None)."""
    if len(argv) != 1:
        raise UsageError("genau ein documents-Ordner erwartet")
    path = os.path.join(argv[0], VORHABEN_NAME)
    if not os.path.isfile(path):
        raise UsageError(f"{VORHABEN_NAME} fehlt: {path}")
    fields = parse_subset(numbered(gates.read_text(path)), path, bloecke=True)
    if "konstellation" not in fields:
        raise UsageError(f"{path}: Feld `konstellation` fehlt")
    value, nr = fields["konstellation"]
    if not isinstance(value, str) or value not in VORSCHLAEGE:
        raise UsageError(f"{path}:{nr}: unbekannte konstellation: {value} "
                         f"(erlaubt: {', '.join(VORSCHLAEGE)})")
    return VORSCHLAEGE[value], HINWEISE.get(value)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        names, hinweis = run(argv)
    except UsageError as exc:
        print(f"vorschlag.py: {exc}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    for name in names:
        print(name)
    if hinweis:
        print(hinweis, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
