#!/bin/bash
# Installa / disinstalla / controlla il giro mensile autofatture (launchd).
#   tools/launchd/install.sh            installa e attiva
#   tools/launchd/install.sh uninstall  disattiva e rimuove
#   tools/launchd/install.sh status     stato e ultime righe di log
set -euo pipefail
LABEL=com.mailift.autofatture-mensile
SRC="$(cd "$(dirname "$0")" && pwd)/$LABEL.plist"
DST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$(cd "$(dirname "$0")/../.." && pwd)/.tmp/launchd_autofatture.log"
case "${1:-install}" in
  install)
    plutil -lint "$SRC"
    mkdir -p "$HOME/Library/LaunchAgents" "$(dirname "$LOG")"
    launchctl unload "$DST" 2>/dev/null || true
    cp "$SRC" "$DST"
    launchctl load "$DST"
    echo "Attivo: $LABEL (ogni giorno alle 09:00, agisce dal 3 del mese)"
    ;;
  uninstall)
    launchctl unload "$DST" 2>/dev/null || true
    rm -f "$DST"
    echo "Rimosso: $LABEL"
    ;;
  status)
    launchctl list | grep "$LABEL" || echo "Non attivo"
    [ -f "$LOG" ] && tail -20 "$LOG" || echo "(nessun log)"
    ;;
  *) echo "uso: $0 [install|uninstall|status]"; exit 2;;
esac
