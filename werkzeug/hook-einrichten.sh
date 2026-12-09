#!/usr/bin/env bash
# hook-einrichten.sh — richtet den pre-push-Hook dieses Checkouts ein: vor jedem Push laufen die
# allgemeinen Regeln (werkzeug/leckpruefung.py) und das values-Gate auf den zu pushenden Commits
# (client_terms.py pre-push --public). Vertrag: documents/decisions/0021-leckpruefung-und-naehe.md.
#
# Aufruf:  werkzeug/hook-einrichten.sh
# VALUES_DIR zeigt auf den lokalen Checkout von values (Standard: ~/Projects/values); der Pfad wird
# beim Einrichten fest in den Hook geschrieben.
#
# Der Hook ist ein kleiner Umschlag um beide Prüfungen. Der eigene Hook von values
# (`client_terms.py install-pre-push`) reicht hier nicht: Er prüft ohne --public und ohne die
# allgemeinen Regeln. Ein Hook von values wird deshalb ersetzt; ein fremder Hook bleibt stehen, das
# Skript bricht ab (Exit 2) — dann werkzeug/pruefen.sh aus dem bestehenden Hook aufrufen.
#
# Exit 0 eingerichtet, 2 fremder Hook vorhanden, 3 values fehlt.
set -u

marke="# specwright: pre-push leckpruefung und values"
values_marke="# values: client-terms pre-push check"

repo=$(cd "$(dirname "$0")/.." && pwd) || exit 2
values_dir=${VALUES_DIR:-$HOME/Projects/values}
client_terms="$values_dir/scripts/client_terms.py"

if [ ! -f "$client_terms" ]; then
  echo "hook-einrichten.sh: values fehlt — $client_terms nicht gefunden. VALUES_DIR auf den Checkout von values setzen." >&2
  exit 3
fi
client_terms=$(cd "$(dirname "$client_terms")" && pwd)/client_terms.py

hook=$(git -C "$repo" rev-parse --git-path hooks/pre-push) || exit 2
case "$hook" in
  /*) ;;
  *) hook="$repo/$hook" ;;
esac

if [ -e "$hook" ] && ! grep -qF -e "$marke" -e "$values_marke" "$hook"; then
  echo "hook-einrichten.sh: $hook besteht und stammt weder von hier noch von values — nicht überschrieben; werkzeug/pruefen.sh aus dem bestehenden Hook aufrufen." >&2
  exit 2
fi

mkdir -p "$(dirname "$hook")"
quoted=$(printf '%q' "$client_terms")
cat > "$hook" <<HOOK
#!/usr/bin/env bash
$marke
repo=\$(git rev-parse --show-toplevel) || exit 2
python3 "\$repo/werkzeug/leckpruefung.py" --repo "\$repo" || exit \$?
if [ ! -f $quoted ]; then
  echo "pre-push: values fehlt — $quoted nicht gefunden; Push abgebrochen." >&2
  exit 3
fi
exec python3 $quoted pre-push --public --repo "\$repo" "\$@"
HOOK
chmod +x "$hook"
echo "hook-einrichten.sh: eingerichtet: $hook"
