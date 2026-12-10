#!/usr/bin/env bash
# pruefen.sh — der eine lokale Einstieg vor dem Push: die allgemeinen Regeln der Leckprüfung
# (werkzeug/leckpruefung.py) über den ganzen Baum. Vertrag: documents/decisions/0021-leckpruefung.md.
#
# Aufruf:  werkzeug/pruefen.sh
#
# Exit 0 sauber, 1 Befunde, 2 Aufruffehler.
set -u

repo=$(cd "$(dirname "$0")/.." && pwd) || exit 2
exec python3 "$repo/werkzeug/leckpruefung.py" --repo "$repo"
