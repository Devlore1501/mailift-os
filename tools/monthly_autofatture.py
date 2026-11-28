"""
Giro mensile autofatture: prepara il PIANO del mese, non crea niente.

Pipeline (la stessa della webapp):
    1. Scarica i movimenti del mese da Revolut Business API
       -> inbox/revolut_YYYY-MM.csv (lo stesso file si carica nella webapp)
    2. Toglie giroconti e addebiti rimborsati (autofatture_prep.prepare)
    3. Classifica con AI gli addebiti restanti
    4. Accorpa: un'autofattura per fornitore per mese (run_autofatture.group_candidates)
    5. Controlla i duplicati sulle autofatture gia' su FiC (sola lettura)
    6. Salva il piano in .tmp/autofatture_piano_YYYY-MM.{json,md}
    7. Manda il riepilogo su Telegram (chiamata HTTP diretta, il bot non serve)

NON crea documenti su Fatture in Cloud e NON invia al SDI. Le autofatture si
creano dalla webapp, caricando il CSV, dopo aver rivisto il piano.

Il mese conta come fatto solo se il piano e' completo: se Revolut non risponde,
se non ci sono movimenti o se la classificazione fallisce, non si salva niente
e il giro successivo riprova.

Esecuzione:
    python tools/monthly_autofatture.py                  # mese scorso
    python tools/monthly_autofatture.py --month 2026-10  # mese preciso
    python tools/monthly_autofatture.py --force          # rifa' anche se il piano esiste
    python tools/monthly_autofatture.py --auto           # modalita' launchd: solo dal
                                                         # giorno 3, solo se manca il piano
    --no-notify                                          # niente Telegram
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import requests  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from tools import revolut_client  # noqa: E402

ENV_PATH = Path(os.environ.get("MAILIFT_ENV_PATH") or Path.home() / ".secrets" / "mailift" / ".env")
load_dotenv(ENV_PATH if ENV_PATH.exists() else ROOT / ".env", override=bool(os.environ.get("MAILIFT_ENV_PATH")))

TMP = ROOT / ".tmp"
INBOX = ROOT / "inbox"
START_DAY = 3  # in --auto il giro parte dal giorno 3 del mese (scadenza TD17: il 15)


def plan_paths(month_key: str) -> tuple[Path, Path]:
    return TMP / f"autofatture_piano_{month_key}.json", TMP / f"autofatture_piano_{month_key}.md"


def _eur(x: float) -> str:
    s = f"{abs(x):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"€{s}"


def notify(text: str) -> bool:
    """Messaggio Telegram a Lorenzo via Bot API. Ritorna False se non configurato o fallito."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID_LORENZO", "").strip()
    if not token or not chat_id:
        print("[monthly] Telegram non configurato: niente notifica.")
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text[:4000], "disable_web_page_preview": True},
            timeout=20,
        )
        if r.status_code != 200:
            print(f"[monthly] Telegram: HTTP {r.status_code}")
        return r.status_code == 200
    except requests.RequestException as e:
        print(f"[monthly] Telegram non raggiungibile: {type(e).__name__}")
        return False


def build_plan(month_key: str) -> dict[str, Any]:
    """Esegue la pipeline e ritorna il piano. Se un passo fallisce l'eccezione risale."""
    from parse_bank_statement import parse_statement
    import autofatture_prep as prep
    import classify_transactions as ct
    from run_autofatture import group_candidates
    from fic_client import FicClient, _EU_COUNTRIES

    # 1. Revolut
    csv_path, label = revolut_client.download_month(month_key, INBOX)
    txns = parse_statement(csv_path)
    outflows_all = [t for t in txns if t["amount"] < 0]
    if not outflows_all:
        raise RuntimeError(
            f"Revolut non ha restituito addebiti per {label} ({len(txns)} movimenti): "
            "controlla token e conti prima di considerare il mese chiuso."
        )

    # Autofatture gia' su FiC: servono per i duplicati e per escludere i movimenti
    # gia' autofatturati dal flusso giornaliero ([rev:...] nell'oggetto interno)
    try:
        existing = FicClient().list_self_supplier_invoices()
    except Exception as e:  # FiC giu': il piano resta valido, ma va detto
        existing = None
        print(f"[monthly] lettura autofatture FiC non riuscita: {e}")

    # 2. Esclusioni deterministiche
    pre = prep.prepare(txns, prep.emitted_rev_keys(existing or []))

    # 3. Classificazione AI (se fallisce l'eccezione risale: niente piano parziale)
    candidates, skipped_it = ct.classify_split(pre["outflows"]) if pre["outflows"] else ([], [])
    levels = {"low": 0, "medium": 1, "high": 2}
    sure = [c for c in candidates if levels.get(c.get("confidence", "low"), 0) >= 1]
    uncertain = [c for c in candidates if levels.get(c.get("confidence", "low"), 0) < 1]

    # 4. Accorpamento per fornitore e mese
    rows: list[dict[str, Any]] = []
    for af in group_candidates(sure):
        country = (af.supplier_country or "").upper()
        if country == "IT":
            skipped_it.append({"supplier_name": af.supplier_name, "amount": -af.total_net,
                               "reason": "fornitore italiano: IVA diretta, niente autofattura"})
            continue
        rows.append({
            "supplier_name": af.supplier_name,
            "supplier_country": af.supplier_country,
            "type_doc": af.type_doc,
            "iva": "22% reverse charge (UE)" if country in _EU_COUNTRIES else "0% non soggetta art.7-ter (extra-UE)",
            "net": round(af.total_net, 2),
            "currency": af.currency,
            "first_date": af.ref_invoice_date.isoformat() if af.ref_invoice_date else "",
            "description": af.lines[0].description if af.lines else "",
            "duplicate": None,
        })

    # 5. Duplicati su FiC (solo lettura)
    dup_check_ok = existing is not None
    if dup_check_ok:
        for r, hit in zip(rows, prep.find_duplicates(rows, existing)):
            r["duplicate"] = hit

    return {
        "status": "complete",
        "month_key": month_key,
        "month": label,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "csv_path": str(csv_path),
        "movements": len(txns),
        "outflows_total": round(sum(t["amount"] for t in outflows_all), 2),
        "outflows_count": len(outflows_all),
        "autofatture": rows,
        "net_total": round(sum(r["net"] for r in rows), 2),
        "duplicate_check_ok": dup_check_ok,
        "excluded": [
            {"date": e["date"], "amount": e["amount"], "description": e["description"], "reason": e["exclude_reason"]}
            for e in pre["excluded"]
        ],
        "orphan_refunds": [
            {"date": r["date"], "amount": r["amount"], "description": r["description"]}
            for r in pre["orphan_refunds"]
        ],
        "skipped_italian": [
            {"supplier_name": s.get("supplier_name", ""),
             "amount": s.get("amount") if s.get("amount") is not None else (s.get("source_transaction") or {}).get("amount"),
             "reason": s.get("reason", "")}
            for s in skipped_it
        ],
        "uncertain": [
            {"supplier_name": c.get("supplier_name", ""), "confidence": c.get("confidence"),
             "amount": (c.get("source_transaction") or {}).get("amount"),
             "reason": c.get("reason", "")}
            for c in uncertain
        ],
    }


def render_markdown(plan: dict[str, Any]) -> str:
    L = [f"# Piano autofatture {plan['month']}", "",
         f"Generato il {plan['generated_at']}. **Niente e' stato creato su Fatture in Cloud.**", "",
         f"- Movimenti Revolut: {plan['movements']} ({plan['outflows_count']} addebiti, {_eur(plan['outflows_total'])})",
         f"- Autofatture proposte: **{len(plan['autofatture'])}**, netto {_eur(plan['net_total'])}",
         f"- Esclusi (giroconti, rimborsi): {len(plan['excluded'])}",
         f"- Fornitori italiani esclusi: {len(plan['skipped_italian'])}",
         f"- Da verificare (confidenza bassa): {len(plan['uncertain'])}",
         f"- Controllo duplicati FiC: {'fatto' if plan['duplicate_check_ok'] else 'NON riuscito'}",
         "", "## Autofatture proposte", "",
         "| Fornitore | Paese | Tipo | IVA | Netto | Primo addebito | Duplicato |",
         "|---|---|---|---|---:|---|---|"]
    for r in plan["autofatture"]:
        d = r.get("duplicate")
        dup = f"{d['level']} ({d['fic_number']})" if d else ""
        cur = "" if r["currency"] == "EUR" else f" {r['currency']}"
        L.append(f"| {r['supplier_name']} | {r['supplier_country']} | {r['type_doc']} | {r['iva']} | "
                 f"{_eur(r['net'])}{cur} | {r['first_date']} | {dup} |")
    for title, key in (("Rimborsi senza addebito nel mese (nota di variazione da valutare)", "orphan_refunds"),
                       ("Esclusi", "excluded")):
        if plan[key]:
            L += ["", f"## {title}", ""]
            for e in plan[key]:
                reason = f" - {e['reason']}" if e.get("reason") else ""
                L.append(f"- {e['date']} {_eur(e['amount'])} {e['description'][:60]}{reason}")
    for title, key in (("Fornitori italiani esclusi", "skipped_italian"), ("Da verificare", "uncertain")):
        if plan[key]:
            L += ["", f"## {title}", ""]
            for s in plan[key]:
                amt = _eur(s["amount"]) if s.get("amount") is not None else ""
                L.append(f"- {s['supplier_name']} {amt} {(s.get('reason') or '')[:100]}")
    L += ["", "## Prossimo passo", "",
          f"Apri la webapp, carica `{plan['csv_path']}`, rivedi e crea. Poi l'invio SDI dalla pagina Invio SDI."]
    return "\n".join(L) + "\n"


def telegram_summary(plan: dict[str, Any]) -> str:
    dups = sum(1 for r in plan["autofatture"] if r.get("duplicate"))
    lines = [f"Autofatture {plan['month']}: piano pronto (niente creato su FiC)",
             f"{len(plan['autofatture'])} autofatture, netto {_eur(plan['net_total'])}"]
    if dups:
        lines.append(f"Possibili duplicati: {dups}")
    if not plan["duplicate_check_ok"]:
        lines.append("Controllo duplicati FiC NON riuscito")
    if plan["orphan_refunds"]:
        lines.append(f"Rimborsi orfani: {len(plan['orphan_refunds'])} (nota di variazione da valutare)")
    if plan["uncertain"]:
        lines.append(f"Da verificare a mano: {len(plan['uncertain'])}")
    lines.append(f"Piano: .tmp/autofatture_piano_{plan['month_key']}.md")
    lines.append(f"Per creare: carica inbox/revolut_{plan['month_key']}.csv nella webapp.")
    return "\n".join(lines)


def run(month: str | None = None, force: bool = False, notify_telegram: bool = True, **_ignored: Any) -> dict:
    """Prepara il piano del mese. Ritorna un riepilogo (usato anche da scheduler.py).

    Gli argomenti in piu' (es. dry_run delle versioni vecchie) sono ignorati:
    il giro mensile non crea mai documenti.
    """
    month_key = month or revolut_client.previous_month_key()
    label = revolut_client.month_label(month_key)
    json_path, md_path = plan_paths(month_key)

    if json_path.exists() and not force:
        plan = json.loads(json_path.read_text())
        if plan.get("status") == "complete":
            print(f"[monthly] Piano di {label} gia' pronto: {md_path}. --force per rifarlo.")
            return {"month": label, "month_key": month_key, "already_done": True,
                    "planned": len(plan.get("autofatture", [])), "net_total": plan.get("net_total"),
                    "plan_path": str(md_path), "errors": []}

    try:
        plan = build_plan(month_key)
    except Exception as e:
        traceback.print_exc()
        if notify_telegram:
            notify(f"Autofatture {label}: piano NON preparato.\nErrore: {str(e)[:300]}\nRiprovo al prossimo giro.")
        return {"month": label, "month_key": month_key, "already_done": False,
                "planned": 0, "errors": [str(e)], "plan_path": None}

    TMP.mkdir(parents=True, exist_ok=True)
    md_path.write_text(render_markdown(plan))
    json_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2))  # per ultimo: e' il segnale "fatto"
    print(f"[monthly] Piano salvato: {md_path}")
    if notify_telegram:
        notify(telegram_summary(plan))
    return {"month": label, "month_key": month_key, "already_done": False,
            "planned": len(plan["autofatture"]), "net_total": plan["net_total"],
            "plan_path": str(md_path), "errors": []}


def main() -> int:
    ap = argparse.ArgumentParser(description="Piano mensile autofatture Revolut (non crea nulla su FiC)")
    ap.add_argument("--month", help="Mese YYYY-MM (default: mese scorso)")
    ap.add_argument("--force", action="store_true", help="Rifa' il piano anche se esiste")
    ap.add_argument("--auto", action="store_true", help=f"Per launchd: agisce solo dal giorno {START_DAY}")
    ap.add_argument("--no-notify", action="store_true", help="Non mandare il messaggio Telegram")
    ap.add_argument("--dry-run", action="store_true", help="Compatibilita': il giro e' sempre solo piano")
    args = ap.parse_args()

    if args.auto and date.today().day < START_DAY:
        print(f"[monthly] {date.today()}: prima del giorno {START_DAY}, niente da fare.")
        return 0

    summary = run(month=args.month, force=args.force, notify_telegram=not args.no_notify)
    print(f"\n{'=' * 50}\nMese: {summary['month']}")
    if summary["errors"]:
        print(f"Errore: {summary['errors'][0]}")
        return 1
    state = "gia' pronto" if summary["already_done"] else "preparato"
    print(f"Piano {state}: {summary['planned']} autofatture. {summary['plan_path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
