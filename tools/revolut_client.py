"""
Client per Revolut Business API v1.

Scarica le transazioni di un mese e le salva come CSV compatibile con
parse_bank_statement.parse_tabular (colonne: date, description, amount, currency,
account, type, id).

Configurazione richiesta nel .env:
    REVOLUT_API_KEY=<production token>     # Settings > APIs > Add access token

Docs: https://developer.revolut.com/docs/business/get-all-transactions
"""
from __future__ import annotations

import csv
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import certifi
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ.setdefault("REQUESTS_CA_BUNDLE", certifi.where())

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = Path(os.environ.get("MAILIFT_ENV_PATH") or Path.home() / ".secrets" / "mailift" / ".env")
if not ENV_PATH.exists():
    ENV_PATH = ROOT / ".env"
# Online (MAILIFT_ENV_PATH impostato) il file sul volume ha i token aggiornati dal
# refresh e vince sulle variabili dell'host.
_OVERRIDE = bool(os.environ.get("MAILIFT_ENV_PATH"))

REVOLUT_API_BASE = "https://b2b.revolut.com/api/1.0"
MAX_COUNT = 1000

PRIVATE_KEY_PATH = Path(os.environ.get("REVOLUT_PRIVATE_KEY_PATH")
                        or Path.home() / ".secrets" / "mailift" / "revolut_private_key.pem")


def _load_credentials() -> tuple[str, str, str]:
    """Ritorna (client_id, access_token, refresh_token)."""
    load_dotenv(ENV_PATH, override=_OVERRIDE)
    client_id = os.getenv("REVOLUT_CLIENT_ID", "").strip()
    access_token = os.getenv("REVOLUT_ACCESS_TOKEN", "").strip()
    refresh_token = os.getenv("REVOLUT_REFRESH_TOKEN", "").strip()
    if not client_id or not access_token:
        raise RuntimeError(
            "REVOLUT_CLIENT_ID o REVOLUT_ACCESS_TOKEN mancanti nel .env.\n"
            "Esegui prima: python tools/revolut_oauth_setup.py"
        )
    return client_id, access_token, refresh_token


def _update_env(updates: dict[str, str]) -> None:
    lines = ENV_PATH.read_text().splitlines()
    seen: set[str] = set()
    for i, line in enumerate(lines):
        if "=" in line and not line.strip().startswith("#"):
            k = line.split("=", 1)[0].strip()
            if k in updates:
                lines[i] = f"{k}={updates[k]}"
                seen.add(k)
    for k, v in updates.items():
        if k not in seen:
            lines.append(f"{k}={v}")
    ENV_PATH.write_text("\n".join(lines) + "\n")


def _refresh_token(client_id: str, refresh_token: str) -> str:
    """Rinnova l'access_token e aggiorna il .env. Ritorna il nuovo access_token."""
    from tools.revolut_oauth_setup import refresh_access_token
    private_key_pem = PRIVATE_KEY_PATH.read_bytes()
    tokens = refresh_access_token(client_id, refresh_token, private_key_pem)
    new_access = tokens.get("access_token", "")
    new_refresh = tokens.get("refresh_token", refresh_token)
    if not new_access:
        raise RuntimeError(f"Refresh fallito: {tokens}")
    updates = {"REVOLUT_ACCESS_TOKEN": new_access, "REVOLUT_REFRESH_TOKEN": new_refresh}
    _update_env(updates)
    os.environ.update(updates)
    return new_access


def _api_get(path: str, params: dict[str, Any] | None = None) -> Any:
    """GET autenticato su Revolut Business, con un refresh del token su 401."""
    client_id, access_token, refresh_token = _load_credentials()

    def _do(token: str):
        return requests.get(
            f"{REVOLUT_API_BASE}{path}",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            params=params,
            timeout=30,
        )

    resp = _do(access_token)
    if resp.status_code == 401 and refresh_token:
        # Token scaduto: rinnova e riprova una volta
        resp = _do(_refresh_token(client_id, refresh_token))
    if resp.status_code == 401:
        raise RuntimeError(
            "Revolut API: 401 Unauthorized. Riesegui: python tools/revolut_oauth_setup.py"
        )
    if resp.status_code >= 400:
        raise RuntimeError(f"Revolut API: {resp.status_code} {resp.text}")
    return resp.json()


def get_account_names() -> dict[str, str]:
    """account_id -> nome come nell'export CSV di Revolut ("EUR Main")."""
    names: dict[str, str] = {}
    for a in _api_get("/accounts"):
        cur = (a.get("currency") or "").upper()
        names[a["id"]] = f"{cur} {a.get('name') or 'conto'}".strip()
    return names


def _fetch_raw(from_dt: datetime, to_dt: datetime, tx_type: str | None) -> list[dict]:
    """Scarica tutte le transazioni del periodo, pagina per pagina.

    L'API restituisce al massimo MAX_COUNT righe, dalla piu' recente: se la
    pagina e' piena si riparte con `to` = created_at dell'ultima riga.
    """
    seen: set[str] = set()
    out: list[dict] = []
    to_param = to_dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    while True:
        params: dict[str, Any] = {
            "from": from_dt.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
            "to": to_param,
            "count": MAX_COUNT,
        }
        if tx_type:
            params["type"] = tx_type
        page = _api_get("/transactions", params)
        fresh = [t for t in page if t.get("id") not in seen]
        for t in fresh:
            seen.add(t["id"])
        out.extend(fresh)
        if len(page) < MAX_COUNT or not fresh:
            return out
        to_param = page[-1]["created_at"]


def get_transactions(
    from_dt: datetime,
    to_dt: datetime,
    tx_type: str | None = None,
    state: str = "completed",
) -> list[dict[str, Any]]:
    """Scarica le transazioni da Revolut Business API, una riga per ogni leg.

    Gli importi stanno nei `legs` (uno per conto toccato), non al primo
    livello: un giroconto tra conti propri ha due leg, -X sul conto di
    partenza e +X su quello di arrivo, come nell'export CSV di Revolut.
    `account` usa lo stesso nome dell'export ("EUR Main"), cosi'
    autofatture_prep riconosce i giroconti ("To EUR LOD operativo").

    Returns:
        [{"id", "date", "amount", "currency", "description", "account", "type"}]
        ordinate dalla piu' recente, come l'export.
    """
    accounts = get_account_names()
    # L'API filtra per created_at, ma la data del movimento e' completed_at
    # (come nell'export). Si scarica con margine e si filtra dopo: un addebito
    # creato il 30/09 e completato l'01/10 appartiene a ottobre.
    margin = timedelta(days=7)
    raw = [t for t in _fetch_raw(from_dt - margin, to_dt + margin, tx_type)
           if not state or t.get("state") == state]
    lo, hi = from_dt.date().isoformat(), to_dt.date().isoformat()
    by_id = {t["id"]: t for t in raw}

    def _leg_desc(tx: dict, leg: dict) -> str:
        # Per le carte si usa il descrittore completo, come nell'estratto PDF
        # ("Paddle.net* Emergentl1", non "Emergent"): il classificatore e' tarato su quello.
        merchant = tx.get("merchant") or {}
        desc = (merchant.get("full_name") or leg.get("description") or merchant.get("name")
                or tx.get("reference") or "").strip()
        if tx.get("type") == "transfer" and tx.get("reference") and tx["reference"] not in desc:
            # Il riferimento del bonifico ("INV-002718") dice che si paga una fattura
            desc = f"{desc} • {tx['reference']}"
        if tx.get("type") == "charge":
            # Commissioni del piano Revolut: l'API scrive solo "Company Pro plan fee"
            desc = f"Commissione Revolut Business • {desc}"
        return desc

    normalized: list[dict[str, Any]] = []
    for tx in raw:
        # Data: completed_at (come "Date completed" dell'export), altrimenti created_at
        raw_date = tx.get("completed_at") or tx.get("created_at") or ""
        try:
            tx_date = datetime.fromisoformat(raw_date.replace("Z", "+00:00")).date().isoformat()
        except (ValueError, AttributeError):
            continue
        if not lo <= tx_date <= hi:
            continue

        merchant = tx.get("merchant") or {}
        for leg in tx.get("legs") or []:
            if leg.get("amount") is None:
                continue
            description = _leg_desc(tx, leg)
            # Rimborso: riusa la descrizione dell'addebito originale, cosi'
            # autofatture_prep lo abbina anche quando Revolut scrive il nome
            # diversamente ("OpusClip" vs "Refund from Opus Clip").
            orig = by_id.get(tx.get("related_transaction_id") or "")
            if tx.get("type") == "card_refund" and orig and orig.get("legs"):
                description = f"Refund from {_leg_desc(orig, orig['legs'][0])}"
            elif merchant.get("country") and tx.get("type") == "card_payment":
                # Il paese dell'esercente aiuta il classificatore
                description = f"{description} [{merchant['country']}]"
            # Come "Totale" dell'estratto PDF: la commissione di cambio Revolut
            # e' compresa nell'addebito (Skool $99 -> 88,48 + 0,88 = 89,36).
            # Cosi' gli importi coincidono con le autofatture emesse dal PDF.
            amount = float(leg["amount"])
            fee = float(leg.get("fee") or 0)
            if amount < 0:
                amount = round(amount - fee, 2)
            normalized.append({
                "id": tx.get("id", ""),
                "date": tx_date,
                "completed_at": raw_date,
                "amount": amount,
                "currency": (leg.get("currency") or "EUR").upper()[:3],
                "description": description,
                "account": accounts.get(leg.get("account_id"), ""),
                # Importo nella valuta dell'esercente (Skool: 99 USD): serve a
                # riconoscere la fattura giusta in Gmail
                "bill_amount": leg.get("bill_amount") if leg.get("bill_amount") is not None else leg["amount"],
                "bill_currency": (leg.get("bill_currency") or leg.get("currency") or "EUR").upper(),
                "type": tx.get("type", ""),
            })

    normalized.sort(key=lambda t: t["completed_at"], reverse=True)
    return normalized


MESI_IT = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
           "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def month_label(month_key: str) -> str:
    """"2026-10" -> "ottobre 2026"."""
    y, m = month_key.split("-")
    return f"{MESI_IT[int(m) - 1]} {y}"


def previous_month_key(today: date | None = None) -> str:
    today = today or date.today()
    last_of_prev = today.replace(day=1) - timedelta(days=1)
    return last_of_prev.strftime("%Y-%m")


def get_month_range(month_key: str) -> tuple[datetime, datetime]:
    """(from_dt, to_dt) del mese "YYYY-MM", 00:00 - 23:59:59 UTC."""
    y, m = (int(x) for x in month_key.split("-"))
    first = date(y, m, 1)
    last = (first.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    return (
        datetime(first.year, first.month, 1, 0, 0, 0, tzinfo=timezone.utc),
        datetime(last.year, last.month, last.day, 23, 59, 59, tzinfo=timezone.utc),
    )


def get_previous_month_range() -> tuple[datetime, datetime]:
    """Ritorna (from_dt, to_dt) per il mese precedente, 00:00-23:59:59 UTC."""
    return get_month_range(previous_month_key())


def save_to_csv(transactions: list[dict[str, Any]], path: Path) -> Path:
    """Salva le transazioni come CSV nel formato atteso da parse_bank_statement."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["date", "description", "amount", "currency", "account", "type", "id",
                        "bill_amount", "bill_currency"],
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(transactions)
    return path


def download_month(month_key: str, inbox_dir: Path | None = None) -> tuple[Path, str]:
    """Scarica il mese "YYYY-MM" e salva il CSV in inbox/revolut_YYYY-MM.csv.

    Il CSV si carica cosi' com'e' anche nella webapp.
    """
    if inbox_dir is None:
        inbox_dir = ROOT / "inbox"
    from_dt, to_dt = get_month_range(month_key)
    csv_path = inbox_dir / f"revolut_{month_key}.csv"

    print(f"[revolut] Scaricando transazioni {from_dt.date()} -> {to_dt.date()}...")
    txs = get_transactions(from_dt, to_dt)
    outflows = [t for t in txs if t["amount"] < 0]
    print(f"[revolut] {len(txs)} movimenti, {len(outflows)} in uscita.")

    save_to_csv(txs, csv_path)
    print(f"[revolut] Salvato: {csv_path}")
    return csv_path, month_label(month_key)


def download_previous_month(inbox_dir: Path | None = None) -> tuple[Path, str]:
    """Scarica il mese scorso. Ritorna (path_csv, "maggio 2026")."""
    return download_month(previous_month_key(), inbox_dir)


if __name__ == "__main__":
    import sys

    try:
        path, label = download_previous_month()
        print(f"OK — {label} → {path}")
    except RuntimeError as e:
        print(f"ERRORE: {e}", file=sys.stderr)
        sys.exit(1)
