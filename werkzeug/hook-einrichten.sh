#!/usr/bin/env bash
# hook-einrichten.sh — richtet den pre-push-Hook dieses Checkouts ein: vor jedem Push laufen die
# allgemeinen Regeln der Leckprüfung (werkzeug/leckpruefung.py) über den Baum.
# Vertrag: documents/decisions/0021-leckpruefung.md.
#
# Aufruf:  werkzeug/hook-einrichten.sh
#
# Ein Hook, den dieses Skript geschrieben hat, wird ersetzt. Ein fremder Hook bleibt stehen, das
# Skript bricht ab (Exit 2) — dann werkzeug/pruefen.sh aus dem bestehenden Hook aufrufen.
#
# Exit 0 eingerichtet, 2 fremder Hook vorhanden oder Aufruffehler.
set -u

marke="# specwright: pre-push leckpruefung"

repo=$(cd "$(dirname "$0")/.." && pwd) || exit 2
hook=$(git -C "$repo" rev-parse --git-path hooks/pre-push) || exit 2
case "$hook" in
  /*) ;;
  *) hook="$repo/$hook" ;;
esac

if [ -e "$hook" ] && ! grep -qF -e "$marke" "$hook"; then
  echo "hook-einrichten.sh: $hook besteht und stammt nicht von hier — nicht überschrieben; werkzeug/pruefen.sh aus dem bestehenden Hook aufrufen." >&2
  exit 2
fi

mkdir -p "$(dirname "$hook")"
cat > "$hook" <<HOOK
#!/usr/bin/env bash
$marke
repo=\$(git rev-parse --show-toplevel) || exit 2
exec python3 "\$repo/werkzeug/leckpruefung.py" --repo "\$repo"
HOOK
chmod +x "$hook"
echo "hook-einrichten.sh: eingerichtet: $hook"
