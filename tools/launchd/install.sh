#!/bin/bash
# Installa / disinstalla / controlla i job launchd delle autofatture.
#   tools/launchd/install.sh [install|uninstall|status] [mensile|giornaliero|tutti]
#     mensile     = piano mensile (com.mailift.autofatture-mensile)
#     giornaliero = proposte del mattino + lettura pulsanti Telegram
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"
case "${2:-tutti}" in
  mensile) LABELS="com.mailift.autofatture-mensile" ;;
  giornaliero) LABELS="com.mailift.autofatture-proposte com.mailift.autofatture-pulsanti" ;;
  tutti) LABELS="com.mailift.autofatture-mensile com.mailift.autofatture-proposte com.mailift.autofatture-pulsanti" ;;
  *) echo "gruppo sconosciuto: $2"; exit 2 ;;
esac
for LABEL in $LABELS; do
  SRC="$DIR/$LABEL.plist"; DST="$HOME/Library/LaunchAgents/$LABEL.plist"
  case "${1:-install}" in
    install)
      plutil -lint "$SRC" >/dev/null
      mkdir -p "$HOME/Library/LaunchAgents" "$ROOT/.tmp"
      launchctl unload "$DST" 2>/dev/null || true
      cp "$SRC" "$DST"; launchctl load "$DST"
      echo "Attivo: $LABEL" ;;
    uninstall)
      launchctl unload "$DST" 2>/dev/null || true; rm -f "$DST"
      echo "Rimosso: $LABEL" ;;
    status)
      launchctl list | grep "$LABEL" || echo "Non attivo: $LABEL" ;;
    *) echo "uso: $0 [install|uninstall|status] [mensile|giornaliero|tutti]"; exit 2 ;;
  esac
done
if [ "${1:-install}" = status ]; then
  for LOG in "$ROOT/.tmp/launchd_autofatture.log" "$ROOT/.tmp/launchd_autofatture_daily.log"; do
    [ -f "$LOG" ] && { echo "--- $LOG"; tail -10 "$LOG"; }
  done
fi
