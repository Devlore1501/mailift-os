#!/usr/bin/env python3
"""Prepara le variabili per il servizio Railway delle autofatture.

    .venv/bin/python tools/railway_env.py fic-pair   # coppia token FiC solo per il server
    .venv/bin/python tools/railway_env.py build      # scrive ~/.secrets/mailift/railway.env
    pbcopy < ~/.secrets/mailift/railway.env          # poi incolla nel Raw Editor di Railway

fic-pair autorizza un secondo accesso a Fatture in Cloud (device code nel
browser) e salva i token in ~/.secrets/mailift/fic_server.env: il server e il
Mac hanno cosi' token diversi e il refresh dell'uno non invalida l'altro.

build legge ~/.secrets/mailift/.env, i token Gmail, la chiave Revolut e (se
c'e') fic_server.env, e scrive un file in formato .env con permessi 600. Non
stampa nessun valore. Il file contiene segreti: cancellalo dopo l'uso.
"""

from __future__ import annotations

import json
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRETS = Path.home() / ".secrets" / "mailift"
MAIN_ENV = SECRETS / ".env"
FIC_SERVER_ENV = SECRETS / "fic_server.env"
OUT = SECRETS / "railway.env"

COPY_KEYS = ["ANTHROPIC_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID_LORENZO",
             "REVOLUT_CLIENT_ID", "REVOLUT_ACCESS_TOKEN", "REVOLUT_REFRESH_TOKEN"]
FIXED = {"ANTHROPIC_MODEL": "claude-opus-5-5", "AUTOFATTURE_JOBS": "1", "RAILWAY_RUN_UID": "0"}


def _read_env(path: Path) -> dict[str, str]:
    from dotenv import dotenv_values
    return {k: v for k, v in dotenv_values(path).items() if v is not None} if path.exists() else {}


def _q(v: str) -> str:
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def fic_pair() -> int:
    sys.path.insert(0, str(ROOT / "tools"))
    main = _read_env(MAIN_ENV)
    seed = {k: main[k] for k in ("FIC_CLIENT_ID", "FIC_SCOPES") if main.get(k)}
    SECRETS.mkdir(parents=True, exist_ok=True)
    FIC_SERVER_ENV.write_text("".join(f"{k}={v}\n" for k, v in seed.items()))
    os.chmod(FIC_SERVER_ENV, 0o600)
    for k, v in seed.items():
        os.environ[k] = v
    import fic_device_setup
    fic_device_setup.ENV_PATH = FIC_SERVER_ENV
    rc = fic_device_setup.main()
    got = _read_env(FIC_SERVER_ENV)
    print("Token per il server salvati." if got.get("FIC_ACCESS_TOKEN") else "Token NON ottenuti.")
    return rc


def build() -> int:
    main = _read_env(MAIN_ENV)
    out: dict[str, str] = {}
    for k, v in main.items():
        if k.startswith("FIC_") or k in COPY_KEYS:
            out[k] = v
    server_fic = _read_env(FIC_SERVER_ENV)
    if server_fic.get("FIC_ACCESS_TOKEN"):
        out["FIC_ACCESS_TOKEN"] = server_fic["FIC_ACCESS_TOKEN"]
        out["FIC_REFRESH_TOKEN"] = server_fic.get("FIC_REFRESH_TOKEN", "")
        fic_note = "token FiC: coppia separata del server"
    else:
        fic_note = "ATTENZIONE token FiC: gli stessi del Mac (lancia prima fic-pair)"
    out.update(FIXED)
    out["WEBAPP_SECRET"] = secrets.token_urlsafe(32)
    pem = SECRETS / "revolut_private_key.pem"
    if pem.exists():
        out["REVOLUT_PRIVATE_KEY_PEM"] = pem.read_text().strip()
    for account in ("personal", "business"):
        t = ROOT / "tokens" / f"gmail_{account}.json"
        if t.exists():
            out[f"GMAIL_TOKEN_{account.upper()}_JSON"] = json.dumps(json.loads(t.read_text()), separators=(",", ":"))
    OUT.write_text("".join(f"{k}={_q(v)}\n" for k, v in sorted(out.items())))
    os.chmod(OUT, 0o600)
    missing = [k for k in ("WEBAPP_PASSWORD",) if k not in out]
    print(f"Scritto {OUT} con {len(out)} variabili ({fic_note}).")
    print("Nomi:", ", ".join(sorted(out)))
    if missing:
        print("Da aggiungere a mano in Railway:", ", ".join(missing))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fic-pair":
        sys.exit(fic_pair())
    if cmd == "build":
        sys.exit(build())
    print(__doc__)
    sys.exit(2)
