#!/usr/bin/env bash
# pruefen.sh — der eine lokale Einstieg vor dem Push: erst die allgemeinen Regeln
# (werkzeug/leckpruefung.py), dann das values-Gate für Kunden-, Personen-, Organisations- und
# private Begriffe (client_terms.py check-tree --public). Vertrag:
# documents/decisions/0021-leckpruefung-und-naehe.md.
#
# Aufruf:  werkzeug/pruefen.sh
# VALUES_DIR zeigt auf den lokalen Checkout von values (Standard: ~/Projects/values); die private
# Liste liest values selbst (~/.config/values/client_terms.json oder $VALUES_CLIENT_TERMS).
#
# Exit 0 sauber, 1 Befunde, 2 Aufruffehler, 3 values oder seine Liste fehlt. Fehlt values, endet
# das Skript mit einer Meldung — es geht nie still durch und greift auf keine eigene Liste zurück.
set -u

repo=$(cd "$(dirname "$0")/.." && pwd) || exit 2
values_dir=${VALUES_DIR:-$HOME/Projects/values}
client_terms="$values_dir/scripts/client_terms.py"

python3 "$repo/werkzeug/leckpruefung.py" --repo "$repo"
allgemein=$?

if [ ! -f "$client_terms" ]; then
  echo "pruefen.sh: values fehlt — $client_terms nicht gefunden. VALUES_DIR auf den Checkout von values setzen; ohne values-Gate gilt die Prüfung als nicht bestanden." >&2
  exit 3
fi

python3 "$client_terms" check-tree --public --repo "$repo"
values=$?
if [ "$values" -eq 3 ]; then
  echo "pruefen.sh: die private Liste von values fehlt oder ist nicht lesbar (client_terms.py Exit 3); ohne Liste gilt die Prüfung als nicht bestanden." >&2
  exit 3
fi

if [ "$allgemein" -eq 2 ] || [ "$values" -eq 2 ]; then
  exit 2
fi
if [ "$allgemein" -ne 0 ] || [ "$values" -ne 0 ]; then
  exit 1
fi
exit 0
