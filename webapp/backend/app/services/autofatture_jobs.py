"""Job autofatture dentro il server (Railway), al posto di launchd sul Mac.

Attivi solo con AUTOFATTURE_JOBS=1. Due thread:
  - pulsanti: legge Telegram in long polling (tools/daily_autofatture.py poll),
    quindi risponde ai pulsanti, ai comandi e ai PDF in pochi secondi;
  - orologio: alle 08:30 (ora di Roma) le proposte giornaliere, alle 09:00 il
    piano mensile (--auto: agisce dal giorno 3). Ogni job gira una volta al
    giorno: la data dell'ultimo giro sta su file, cosi' un riavvio non lo ripete.

Ogni giro e' un sottoprocesso con gli stessi comandi di launchd: un errore in
un job non tocca la webapp. Nessuno dei due crea su FiC da solo: la creazione
avviene solo dopo Approva su Telegram e solo con live=true; mai invio al SDI.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

log = logging.getLogger("app.autofatture_jobs")

ROOT = Path(__file__).resolve().parents[4]
TOOLS = ROOT / "tools"
TZ = ZoneInfo("Europe/Rome")
STAMP = ROOT / ".tmp" / "autofatture_daily" / "server_jobs.json"
JOBS = [  # (nome, ora, minuto, comando)
    ("proposte", 8, 30, [str(TOOLS / "daily_autofatture.py"), "propose"]),
    ("mensile", 9, 0, [str(TOOLS / "monthly_autofatture.py"), "--auto"]),
]
_started = False


def enabled() -> bool:
    return os.environ.get("AUTOFATTURE_JOBS", "").strip().lower() in ("1", "true", "yes", "si")


def _run(name: str, args: list[str], timeout: int) -> int:
    try:
        p = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        log.error("[%s] oltre %ss, interrotto", name, timeout)
        return -1
    for line in (p.stdout + p.stderr).strip().splitlines()[-40:]:
        log.info("[%s] %s", name, line)
    if p.returncode:
        log.error("[%s] uscito con codice %s", name, p.returncode)
    return p.returncode


def _poll_loop() -> None:
    while True:
        # 25s di long polling; un PDF puo' richiedere un minuto di analisi
        rc = _run("pulsanti", [str(TOOLS / "daily_autofatture.py"), "poll", "--timeout", "25"], timeout=600)
        time.sleep(1 if rc == 0 else 15)


def _stamps() -> dict:
    try:
        return json.loads(STAMP.read_text())
    except (OSError, ValueError):
        return {}


def _clock_loop() -> None:
    while True:
        now = datetime.now(TZ)
        today = now.date().isoformat()
        for name, hh, mm, args in JOBS:
            if (now.hour, now.minute) < (hh, mm) or _stamps().get(name) == today:
                continue
            log.info("[%s] avvio del giro del %s", name, today)
            _run(name, args, timeout=3600)
            st = _stamps()
            st[name] = today
            STAMP.parent.mkdir(parents=True, exist_ok=True)
            STAMP.write_text(json.dumps(st))
        time.sleep(30)


def start() -> None:
    global _started
    if _started or not enabled():
        return
    _started = True
    for target, name in ((_poll_loop, "autofatture-pulsanti"), (_clock_loop, "autofatture-orologio")):
        threading.Thread(target=target, name=name, daemon=True).start()
    log.info("job autofatture avviati (pulsanti Telegram + proposte 08:30 + mensile 09:00, ora di Roma)")


def status() -> dict:
    return {"enabled": enabled(), "started": _started, "last_runs": _stamps(),
            "now_rome": datetime.now(TZ).isoformat(timespec="minutes")}
