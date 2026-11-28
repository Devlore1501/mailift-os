"""
Flusso giornaliero autofatture: proposta su Telegram per ogni nuovo pagamento,
creazione su Fatture in Cloud solo dopo "Approva".

Due tipi di fornitore (tools/autofatture_daily.json, chiave "mensili"):
  - "subito" (tutti tranne i mensili): per ogni addebito arriva una proposta con
    i dati della fattura trovata in Gmail. Approva = un'autofattura per quel
    pagamento, creata su FiC e lasciata NON inviata al SDI.
  - "mensili" (Meta, Digital Media, Google Ads: molti addebiti al mese): niente
    proposta per addebito. Dal giorno 3 arriva un solo messaggio con le
    autofatture accorpate del mese scorso e il pulsante "Crea".

Comandi:
    python tools/daily_autofatture.py propose    # launchd, ogni mattina
    python tools/daily_autofatture.py poll       # launchd, ogni 2 minuti: legge i pulsanti
    python tools/daily_autofatture.py status     # riepilogo dello stato locale

    propose --from 2026-10-01 --to 2026-10-31 --state /tmp/x.json --no-send --no-gmail
        prova su un periodo passato, senza Telegram e senza Gmail

Regole di sicurezza:
  - con "live": false nel config, Approva SIMULA e non crea niente;
  - non invia MAI al SDI;
  - prima di ogni creazione rilegge FiC: se il pagamento ha gia' un'autofattura
    ([rev:<id>] nell'oggetto interno) o c'e' un duplicato certo, non crea;
  - gestisce solo i pagamenti completati da "start_date" in poi;
  - accetta i pulsanti solo dalla chat di Lorenzo.
Lo stato locale (.tmp/autofatture_daily/state.json) tiene proposte e risposte.
Se si perde, i pagamenti vengono riproposti, mai creati due volte: la verita'
su cosa e' emesso e' FiC.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import sys
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import requests  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

ENV_PATH = Path(os.environ.get("MAILIFT_ENV_PATH") or Path.home() / ".secrets" / "mailift" / ".env")
load_dotenv(ENV_PATH if ENV_PATH.exists() else ROOT / ".env", override=bool(os.environ.get("MAILIFT_ENV_PATH")))

CONFIG_PATH = ROOT / "tools" / "autofatture_daily.json"
STATE_DIR = ROOT / ".tmp" / "autofatture_daily"
STATE_PATH = STATE_DIR / "state.json"
INVOICE_DIR = ROOT / ".tmp" / "invoices" / "daily"
MONTHLY_DAY = 3          # dal giorno 3 si propongono le autofatture mensili del mese scorso
REPROPOSE_AFTER_DAYS = 2  # proposta senza risposta: si ripropone (Telegram tiene i pulsanti 24h)


# ─── Config, stato, Telegram ────────────────────────────────────────────────


def load_config() -> dict[str, Any]:
    return json.loads(CONFIG_PATH.read_text())


def _key(tx_id: str) -> str:
    from fic_client import rev_key
    return rev_key(tx_id)


@contextmanager
def locked_state(path: Path):
    """Stato su file con lock esclusivo: propose e poll non si pestano i piedi."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(path.read_text()) if path.exists() else {}
        state.setdefault("offset", 0)
        state.setdefault("items", {})
        state.setdefault("mensili", {})
        try:
            yield state
        finally:
            save_state(path, state)


def save_state(path: Path, state: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1, default=str))
    tmp.replace(path)


def _tg(method: str, **payload) -> dict:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN mancante")
    r = requests.post(f"https://api.telegram.org/bot{token}/{method}", json=payload, timeout=30)
    data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    if r.status_code == 409:
        raise TelegramConflict(data.get("description", "conflict"))
    if not data.get("ok"):
        raise RuntimeError(f"Telegram {method}: {r.status_code} {data.get('description', '')}")
    return data["result"]


class TelegramConflict(RuntimeError):
    """Un altro processo (telegram_bot.py) legge gia' gli aggiornamenti."""


def chat_id() -> int:
    return int(os.environ["TELEGRAM_CHAT_ID_LORENZO"])


def send(text: str, buttons: list[list[tuple[str, str]]] | None = None) -> int | None:
    payload: dict[str, Any] = {"chat_id": chat_id(), "text": text[:4000], "disable_web_page_preview": True}
    if buttons:
        payload["reply_markup"] = {"inline_keyboard": [
            [{"text": t, "callback_data": d} for t, d in row] for row in buttons]}
    return _tg("sendMessage", **payload).get("message_id")


def _eur(x: float) -> str:
    s = f"{abs(x):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"€{s}"


def _money(amount: float, currency: str) -> str:
    return _eur(amount) if currency == "EUR" else f"{abs(amount):,.2f} {currency}"


def _it_date(iso: str) -> str:
    try:
        return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        return iso


# ─── Fornitori mensili ──────────────────────────────────────────────────────


def mensile_group(cfg: dict, candidate: dict) -> str | None:
    """Nome del gruppo mensile se il fornitore va accorpato a fine mese, altrimenti None."""
    src = candidate.get("source_transaction") or {}
    hay = f"{candidate.get('supplier_name', '')} {src.get('description', '')}".lower()
    for name, words in (cfg.get("mensili") or {}).items():
        if any(w.lower() in hay for w in words):
            return name
    return None


# ─── Fattura in Gmail per un singolo pagamento ─────────────────────────────


def find_invoice(tx: dict, candidate: dict, services: dict | None) -> dict[str, Any]:
    """Cerca in Gmail la fattura di QUESTO pagamento: finestra di date + importo.

    Ritorna {status, ...}: found (importo coincide), amount_mismatch, bill_to (non
    intestata a Mailift), not_found, unavailable (Gmail non disponibile).
    """
    if not services:
        return {"status": "unavailable"}
    import autofatture_prep as prep
    import verify_suppliers_from_email as vsfe
    from gmail_client import download_attachments, search_messages

    d = datetime.strptime(tx["date"], "%Y-%m-%d").date()
    words = sorted(prep._tokens(f"{candidate.get('supplier_name', '')} {tx.get('description', '')}"),
                   key=len, reverse=True)[:3]
    if not words:
        return {"status": "not_found"}
    kw = " OR ".join(words)
    query = (f"after:{(d - timedelta(days=3)):%Y/%m/%d} before:{(d + timedelta(days=10)):%Y/%m/%d} "
             f"has:attachment filename:pdf ({kw})")
    target = abs(float(tx.get("bill_amount") or tx["amount"]))
    target_eur = abs(float(tx["amount"]))
    out_dir = INVOICE_DIR / _key(tx["id"])
    out_dir.mkdir(parents=True, exist_ok=True)

    best: dict[str, Any] = {"status": "not_found", "query": query}
    analyzed = 0
    for account in sorted(services, key=lambda a: 0 if a == "business" else 1):
        try:
            msgs = search_messages(services[account], query, max_results=5)
        except Exception as e:  # noqa: BLE001
            best.setdefault("errors", []).append(f"{account}: {e}")
            continue
        for m in msgs:
            for pdf in download_attachments(services[account], m["id"], out_dir, only_pdf=True):
                ok, reason = vsfe.pdf_is_for_mailift(pdf)
                if not ok:
                    if best["status"] == "not_found":
                        best = {"status": "bill_to", "pdf": str(pdf), "account": account, "reason": reason}
                    continue
                if analyzed >= 3:  # tetto alle analisi a pagamento per pagamento
                    break
                analyzed += 1
                data = vsfe.analyze_pdf(pdf)
                total = abs(float(data.get("total_gross") or 0))
                match = abs(total - target) <= 0.02 or abs(total - target_eur) <= 0.02
                info = {"pdf": str(pdf), "account": account, "data": data}
                if match:
                    from invoice_archive import safe_archive
                    return {"status": "found", **info, "drive": safe_archive(pdf, data)}
                if best["status"] in ("not_found", "bill_to"):
                    best = {"status": "amount_mismatch", **info}
    return best


def gmail_services() -> dict | None:
    try:
        from gmail_client import load_service
        return {a: load_service(a) for a in ("business", "personal")}
    except Exception as e:  # noqa: BLE001
        print(f"[daily] Gmail non disponibile: {e}")
        return None


# ─── Costruzione dell'autofattura ───────────────────────────────────────────


def build_autofattura(candidate: dict, invoice: dict | None, source_ids: list[str] | None = None):
    """AutofatturaInput per un candidato (o None se il fornitore risulta italiano)."""
    from run_autofatture import group_candidates
    c = dict(candidate)
    data = (invoice or {}).get("data") or {}
    if (invoice or {}).get("status") == "found":
        # La fattura vera vince sull'ipotesi del classificatore (paese e P.IVA);
        # il nome resta quello del classificatore per non creare anagrafiche doppie.
        if data.get("supplier_country_iso"):
            c["supplier_country"] = data["supplier_country_iso"].upper()
        if data.get("supplier_vat_number"):
            c["supplier_vat_number"] = data["supplier_vat_number"]
    af = group_candidates([c])[0]
    if (af.supplier_country or "").upper() == "IT":
        return None
    af.source_ids = list(source_ids or [])
    return af


def _iva_label(country: str) -> str:
    from fic_client import _EU_COUNTRIES
    return "22% reverse charge (UE)" if (country or "").upper() in _EU_COUNTRIES else "0% non soggetta art.7-ter (extra-UE)"


def proposal_text(item: dict, live: bool) -> str:
    tx, c, inv = item["tx"], item["candidate"], item.get("invoice") or {}
    data = inv.get("data") or {}
    country = (data.get("supplier_country_iso") if inv.get("status") == "found" else None) or c.get("supplier_country", "")
    amount = _eur(tx["amount"])
    if tx.get("bill_currency") and tx["bill_currency"] != tx.get("currency", "EUR"):
        amount += f" ({_money(float(tx['bill_amount']), tx['bill_currency'])})"
    lines = ["Autofattura da approvare",
             f"Fornitore: {c.get('supplier_name')} ({country})",
             f"Addebito: {_it_date(tx['date'])}, {amount}",
             f"Movimento: {tx.get('description', '')[:60]}",
             f"Tipo: {c.get('type_doc')}, IVA {_iva_label(country)}"]
    st = inv.get("status")
    if st == "found":
        where = "inviata da te su Telegram" if inv.get("account") == "telegram" else f"in Gmail ({inv.get('account')})"
        lines.append(f"Fattura {where}: n. {data.get('invoice_number') or '?'} "
                     f"del {_it_date(data.get('invoice_date') or '')}, importo coincide, intestata a Mailift")
        if (inv.get("drive") or {}).get("path"):
            lines.append(f"Salvata su Drive: {inv['drive']['path']}")
        if data.get("iva_applied"):
            lines.append("ATTENZIONE: sulla fattura c'e' IVA applicata. Forse non serve l'autofattura.")
        if (data.get("supplier_country_iso") or "").upper() not in ("", (c.get("supplier_country") or "").upper()):
            lines.append(f"Paese preso dalla fattura ({data.get('supplier_country_iso')}), "
                         f"il classificatore diceva {c.get('supplier_country')}")
    elif st == "amount_mismatch":
        lines.append(f"Fattura in Gmail trovata ma con importo diverso ({data.get('total_gross')} {data.get('currency', '')}): controlla")
    elif st == "bill_to":
        lines.append("Fattura in Gmail trovata ma NON intestata a Mailift: va corretta sul portale del fornitore")
    elif st == "unavailable":
        lines.append("Gmail non disponibile: fattura non cercata")
    else:
        lines.append("Fattura non trovata in Gmail (ancora). Rimanda = la cerco di nuovo domani")
    dup = item.get("duplicate")
    if dup:
        word = "DUPLICATO CERTO" if dup["level"] == "duplicate" else "Possibile duplicato"
        lines.append(f"{word} di {dup['fic_number']} del {_it_date(dup.get('fic_date') or '')}: controlla prima di approvare")
    if c.get("confidence") == "low":
        lines.append(f"Confidenza bassa del classificatore: {c.get('reason', '')[:120]}")
    lines.append("")
    lines.append("Approva = crea su Fatture in Cloud, NON inviata al SDI." if live
                 else "SIMULAZIONE: Approva non crea niente (live=false).")
    return "\n".join(lines)


def proposal_buttons(key: str) -> list[list[tuple[str, str]]]:
    return [[("✅ Approva", f"a:{key}"), ("❌ Scarta", f"r:{key}"), ("⏳ Rimanda", f"p:{key}")]]


# ─── propose ───────────────────────────────────────────────────────────────


def cmd_propose(args) -> int:
    from tools import revolut_client
    from fic_client import FicClient
    import autofatture_prep as prep
    import classify_transactions as ct

    cfg = load_config()
    today = date.fromisoformat(args.today) if args.today else date.today()
    start = date.fromisoformat(args.date_from or cfg["start_date"])
    lo = max(start, today - timedelta(days=21)) if not args.date_from else start
    hi = date.fromisoformat(args.date_to) if args.date_to else today - timedelta(days=int(cfg.get("min_age_days", 3)))
    state_path = Path(args.state) if args.state else STATE_PATH
    live = bool(cfg.get("live")) and not args.dry_run
    notify = not args.no_send

    with locked_state(state_path) as state:
        items = state["items"]
        new_proposals: list[str] = []
        mensili_new: dict[str, float] = {}
        if hi >= lo:
            frm = datetime(lo.year, lo.month, lo.day, tzinfo=timezone.utc)
            to = datetime(hi.year, hi.month, hi.day, 23, 59, 59, tzinfo=timezone.utc)
            txns = revolut_client.get_transactions(frm, to)
            # FiC e' obbligatorio: senza sapere cosa e' gia' emesso non si propone niente
            existing = FicClient().list_self_supplier_invoices()
            emitted = prep.emitted_rev_keys(existing)
            pre = prep.prepare(txns, emitted)

            for e in pre["excluded"]:
                k = _key(e.get("id", ""))
                it = items.get(k)
                if it and it["status"] in ("proposto", "rimandato", "errore") and k in emitted:
                    it.update(status="creato", fic_number=emitted[k])
                elif not it:
                    items[k] = {"key": k, "tx": e, "status": "escluso", "reason": e["exclude_reason"]}

            todo = []
            for t in pre["outflows"]:
                k = _key(t.get("id", ""))
                it = items.get(k)
                if it is None:
                    todo.append(t)
                elif it["status"] == "simulato" and live:
                    # approvata quando live era false: ora va riproposta per davvero
                    it["status"] = "da_riproporre"
                elif it["status"] == "rimandato" and it.get("retry_on", "") <= today.isoformat():
                    it["status"] = "da_riproporre"
                elif it["status"] == "proposto" and it.get("proposed_on", "") <= (today - timedelta(days=REPROPOSE_AFTER_DAYS)).isoformat():
                    it["status"] = "da_riproporre"

            if todo:
                candidates, skipped_it = ct.classify_split(todo)
                seen = set()
                for c in candidates:
                    src = c.get("source_transaction") or {}
                    k = _key(src.get("id", ""))
                    if not k or k in seen:
                        continue
                    seen.add(k)
                    grp = mensile_group(cfg, c)
                    if grp:
                        items[k] = {"key": k, "tx": src, "status": "mensile", "group": grp, "candidate": c}
                        mensili_new[grp] = mensili_new.get(grp, 0) + abs(src["amount"])
                    else:
                        items[k] = {"key": k, "tx": src, "status": "da_riproporre", "candidate": c}
                for s in skipped_it:
                    src = s.get("source_transaction") or {}
                    k = _key(src.get("id", ""))
                    if k and k not in items:
                        items[k] = {"key": k, "tx": src, "status": "escluso",
                                    "reason": s.get("skip_reason") or "fornitore italiano"}
                for t in todo:
                    k = _key(t.get("id", ""))
                    if k not in items:
                        items[k] = {"key": k, "tx": t, "status": "escluso",
                                    "reason": "non richiede autofattura (classificatore)"}

            services = None if args.no_gmail else gmail_services()
            for k, it in items.items():
                if it["status"] != "da_riproporre":
                    continue
                inv = it.get("invoice") or {}
                if inv.get("status") != "found" and not args.no_gmail:
                    it["invoice"] = find_invoice(it["tx"], it["candidate"], services)
                af_country = ((it.get("invoice") or {}).get("data") or {}).get("supplier_country_iso") \
                    if (it.get("invoice") or {}).get("status") == "found" else None
                if (af_country or "").upper() == "IT":
                    it.update(status="escluso", reason="la fattura e' di un fornitore italiano (IVA diretta)")
                    continue
                af = build_autofattura(it["candidate"], it.get("invoice"))
                if af is not None:
                    planned = [{"supplier_name": af.supplier_name, "net": round(af.total_net, 2),
                                "first_date": af.ref_invoice_date.isoformat() if af.ref_invoice_date else ""}]
                    it["duplicate"] = prep.find_duplicates(planned, existing)[0]
                msg_id = send(proposal_text(it, live), proposal_buttons(k)) if notify else None
                it.update(status="proposto", proposed_on=today.isoformat(), message_id=msg_id)
                new_proposals.append(k)

        # Mensili del mese scorso, dal giorno MONTHLY_DAY
        prev = (today.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
        mensili_msg = None
        if today.day >= MONTHLY_DAY and prev >= start.strftime("%Y-%m") and prev not in state["mensili"]:
            groups = mensili_groups(state, prev)
            if groups:
                mensili_msg = mensili_text(prev, groups, live)
                mid = send(mensili_msg, [[(f"✅ Crea {len(groups)} autofatture mensili", f"m:{prev}")]]) if notify else None
                state["mensili"][prev] = {"status": "proposto", "message_id": mid, "proposed_on": today.isoformat()}

        summary = digest(items, new_proposals, mensili_new, lo, hi)
        print(summary)
        if mensili_msg:
            print("\n" + mensili_msg)
        if notify and (new_proposals or mensili_new):
            send(summary)
    return 0


def digest(items: dict, new_props: list[str], mensili_new: dict[str, float], lo: date, hi: date) -> str:
    lines = [f"Autofatture: pagamenti dal {lo:%d/%m} al {hi:%d/%m}"]
    lines.append(f"Proposte da approvare: {len(new_props)}")
    for grp, tot in sorted(mensili_new.items()):
        lines.append(f"{grp}: {_eur(tot)} di nuovi addebiti, vanno nell'autofattura mensile")
    pending = sum(1 for i in items.values() if i["status"] == "proposto")
    if pending > len(new_props):
        lines.append(f"In attesa di risposta in totale: {pending}")
    return "\n".join(lines)


# ─── Mensili ────────────────────────────────────────────────────────────────


def mensili_groups(state: dict, month: str) -> list[dict]:
    """Autofatture accorpate del mese per i fornitori mensili: [{group, af, n}]"""
    from run_autofatture import group_candidates
    by_group: dict[str, list[dict]] = {}
    for it in state["items"].values():
        if it["status"] == "mensile" and it["tx"]["date"].startswith(month):
            by_group.setdefault(it["group"], []).append(it["candidate"])
    out = []
    for grp, cands in sorted(by_group.items()):
        for af in group_candidates(cands):
            out.append({"group": grp, "af": af, "n": len(cands)})
    return out


def mensili_text(month: str, groups: list[dict], live: bool) -> str:
    from tools.revolut_client import month_label
    lines = [f"Autofatture mensili di {month_label(month)}"]
    for g in groups:
        af = g["af"]
        lines.append(f"- {af.supplier_name} ({af.supplier_country}): {_money(af.total_net, af.currency)}, "
                     f"{g['n']} addebiti, IVA {_iva_label(af.supplier_country)}")
    lines.append("")
    lines.append("Crea = le crea su Fatture in Cloud, NON inviate al SDI." if live
                 else "SIMULAZIONE: Crea non crea niente (live=false).")
    return "\n".join(lines)


# ─── poll: pulsanti Telegram ─────────────────────────────────────────────────


def _edit(cq: dict, text: str) -> None:
    msg = cq.get("message") or {}
    try:
        _tg("editMessageText", chat_id=msg["chat"]["id"], message_id=msg["message_id"], text=text[:4000])
    except Exception as e:  # noqa: BLE001
        print(f"[daily] edit messaggio non riuscito: {e}")


def _answer(cq: dict, text: str) -> None:
    try:
        _tg("answerCallbackQuery", callback_query_id=cq["id"], text=text[:190])
    except Exception:  # "query is too old" dopo qualche minuto: il risultato e' nel messaggio
        pass


def create_checked(af, key: str | None, live: bool) -> tuple[str, str]:
    """Rilegge FiC e crea solo se non esiste gia'. Ritorna (esito, dettaglio)."""
    from fic_client import FicClient
    import autofatture_prep as prep
    client = FicClient()
    existing = client.list_self_supplier_invoices()
    if key:
        emitted = prep.emitted_rev_keys(existing)
        if key in emitted:
            return "gia_creata", emitted[key]
    planned = [{"supplier_name": af.supplier_name, "net": round(af.total_net, 2),
                "first_date": af.ref_invoice_date.isoformat() if af.ref_invoice_date else ""}]
    hit = prep.find_duplicates(planned, existing)[0]
    if hit and hit["level"] == "duplicate":
        return "duplicato", hit["fic_number"]
    if not live:
        return "simulata", f"{af.supplier_name} {af.total_net:.2f} {af.currency}"
    created = client.create_self_supplier_invoice(af)
    return "creata", f"{created.get('number')}/{created.get('numeration', '')}"


def handle_callback(state: dict, cq: dict, live: bool) -> None:
    if (cq.get("from") or {}).get("id") != chat_id():
        print(f"[daily] pulsante da utente non autorizzato: {(cq.get('from') or {}).get('id')}")
        return
    action, _, ref = (cq.get("data") or "").partition(":")
    msg_text = (cq.get("message") or {}).get("text", "")

    if action == "m":
        entry = state["mensili"].get(ref) or {}
        if entry.get("status") == "creato":
            _answer(cq, "Gia' create")
            return
        results = []
        for g in mensili_groups(state, ref):
            try:
                esito, det = create_checked(g["af"], None, live)
            except Exception as e:  # noqa: BLE001
                esito, det = "errore", str(e)[:150]
            results.append(f"- {g['af'].supplier_name}: {esito} {det}")
        if live and all(": errore" not in r and ": simulata" not in r for r in results):
            state["mensili"][ref] = {**entry, "status": "creato", "done_on": date.today().isoformat()}
        _answer(cq, "Fatto")
        _edit(cq, msg_text + "\n\nEsito:\n" + "\n".join(results))
        return

    it = state["items"].get(ref)
    if not it:
        _answer(cq, "Proposta non trovata")
        return
    if it["status"] in ("creato", "scartato"):
        _answer(cq, f"Gia' {it['status']}")
        return
    if action == "r":
        it["status"] = "scartato"
        _answer(cq, "Scartata")
        _edit(cq, msg_text + "\n\nScartata: nessuna autofattura.")
    elif action == "p":
        it.update(status="rimandato", retry_on=(date.today() + timedelta(days=1)).isoformat())
        _answer(cq, "Rimandata a domani")
        _edit(cq, msg_text + "\n\nRimandata: domani cerco di nuovo la fattura e te la ripropongo.")
    elif action == "a":
        af = build_autofattura(it["candidate"], it.get("invoice"), [it["tx"]["id"]])
        if af is None:
            it.update(status="escluso", reason="fornitore italiano")
            _edit(cq, msg_text + "\n\nNon creata: risulta un fornitore italiano.")
            return
        try:
            esito, det = create_checked(af, ref, live)
        except Exception as e:  # noqa: BLE001
            it.update(status="errore", error=str(e)[:300])
            _answer(cq, "Errore")
            _edit(cq, msg_text + f"\n\nErrore nella creazione: {str(e)[:200]}\nRiprova con Approva.")
            return
        if esito in ("creata", "gia_creata", "duplicato"):
            it.update(status="creato", fic_number=det)
        else:
            it.update(status="simulato", simulated=det)
        labels = {"creata": f"Creata su FiC: {det} (non inviata al SDI)",
                  "gia_creata": f"Gia' presente su FiC: {det}",
                  "duplicato": f"Non creata: duplicato certo di {det}",
                  "simulata": f"Simulazione: avrei creato {det}"}
        _answer(cq, labels[esito][:190])
        _edit(cq, msg_text + "\n\n" + labels[esito])


# ─── Messaggi in chat: /stato, /aiuto, PDF di fattura ───────────────────────

HELP_TEXT = (
    "Sono il servizio autofatture. Rispondo entro 2 minuti, se il Mac e' acceso.\n"
    "/stato: proposte aperte e modalita' (simulazione o reale)\n"
    "/aiuto: questo messaggio\n"
    "Inoltrami il PDF di una fattura: la leggo, cerco il pagamento Revolut con lo "
    "stesso importo e ti mando la proposta con i pulsanti.\n"
    "Non rispondo ad altre domande: per quelle c'e' Claude."
)


def status_text(state: dict, live: bool) -> str:
    from collections import Counter
    c = Counter(i["status"] for i in state["items"].values())
    lines = [f"Modalita': {'REALE (Approva crea su FiC)' if live else 'SIMULAZIONE (Approva non crea niente)'}",
             f"In attesa di risposta: {c.get('proposto', 0)}, rimandate: {c.get('rimandato', 0)}, "
             f"create: {c.get('creato', 0)}, scartate: {c.get('scartato', 0)}"]
    open_items = [i for i in state["items"].values() if i["status"] in ("proposto", "rimandato", "errore")]
    for i in sorted(open_items, key=lambda x: x["tx"]["date"])[:15]:
        lines.append(f"- {_it_date(i['tx']['date'])} {_eur(i['tx']['amount'])} "
                     f"{(i.get('candidate') or {}).get('supplier_name', '')} ({i['status']})")
    mens = {m: v.get("status") for m, v in state.get("mensili", {}).items()}
    if mens:
        lines.append(f"Mensili: {mens}")
    return "\n".join(lines)


def _download_tg_file(file_id: str, dest: Path) -> Path:
    token = os.environ["TELEGRAM_BOT_TOKEN"].strip()
    info = _tg("getFile", file_id=file_id)
    r = requests.get(f"https://api.telegram.org/file/bot{token}/{info['file_path']}", timeout=60)
    r.raise_for_status()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(r.content)
    return dest


def match_payment(data: dict, cfg: dict) -> tuple[dict | None, list[dict]]:
    """Cerca su Revolut il pagamento della fattura: stesso importo, date vicine.

    Ritorna (pagamento, altri_candidati). Solo addebiti dal start_date in poi.
    """
    from tools import revolut_client
    total = abs(float(data.get("total_gross") or 0))
    if not total:
        return None, []
    try:
        d = datetime.strptime((data.get("invoice_date") or "")[:10], "%Y-%m-%d").date()
    except ValueError:
        d = date.today()
    start = date.fromisoformat(cfg["start_date"])
    lo, hi = max(start, d - timedelta(days=10)), min(date.today(), d + timedelta(days=20))
    if hi < lo:
        return None, []
    txns = revolut_client.get_transactions(datetime(lo.year, lo.month, lo.day, tzinfo=timezone.utc),
                                           datetime(hi.year, hi.month, hi.day, 23, 59, 59, tzinfo=timezone.utc))
    hits = [t for t in txns if t["amount"] < 0 and (
        abs(abs(float(t.get("bill_amount") or 0)) - total) <= 0.02 or abs(abs(t["amount"]) - total) <= 0.02)]
    hits.sort(key=lambda t: abs((datetime.strptime(t["date"], "%Y-%m-%d").date() - d).days))
    return (hits[0] if hits else None), hits[1:]


def handle_pdf(state: dict, msg: dict, cfg: dict, live: bool) -> str | None:
    """PDF inoltrato in chat -> proposta. Ritorna il testo di risposta (None se gia' inviata)."""
    import verify_suppliers_from_email as vsfe
    import classify_transactions as ct
    doc = msg["document"]
    if (doc.get("file_size") or 0) > 20_000_000:
        return "Il file e' troppo grande (max 20 MB)."
    pdf = _download_tg_file(doc["file_id"], ROOT / ".tmp" / "invoices" / "telegram" / f"{doc['file_unique_id']}.pdf")
    ok, reason = vsfe.pdf_is_for_mailift(pdf)
    data = vsfe.analyze_pdf(pdf)
    head = (f"Fattura letta: {data.get('supplier_legal_name') or '?'} ({data.get('supplier_country_iso') or '?'}), "
            f"n. {data.get('invoice_number') or '?'} del {_it_date(data.get('invoice_date') or '')}, "
            f"totale {data.get('total_gross')} {data.get('currency') or ''}")
    from invoice_archive import safe_archive
    drive = safe_archive(pdf, data)
    if drive and drive.get("path"):
        head += f"\nSalvata su Drive: {drive['path']}" + (" (c'era gia')" if drive.get("already") else "")
    elif drive:
        head += f"\nNon sono riuscito a salvarla su Drive: {drive.get('error')}"
    if not ok:
        head += "\nATTENZIONE: non risulta intestata a Mailift (va corretta sul portale del fornitore)."
    if (data.get("supplier_country_iso") or "").upper() == "IT":
        return head + "\nFornitore italiano: niente autofattura, va tra le fatture ricevute."
    tx, others = match_payment(data, cfg)
    if tx is None:
        return head + (f"\nNessun pagamento Revolut con questo importo dal {_it_date(cfg['start_date'])} in poi. "
                       "Se e' di prima, la gestisce il piano mensile o la webapp.")
    k = _key(tx["id"])
    it = state["items"].get(k)
    if it and it["status"] in ("creato", "scartato", "simulato"):
        return head + f"\nIl pagamento del {_it_date(tx['date'])} e' gia' {it['status']}."
    if not it or not it.get("candidate"):
        cands, skipped = ct.classify_split([tx])
        if not cands:
            why = (skipped[0].get("skip_reason") if skipped else None) or "non richiede autofattura"
            return head + f"\nPagamento del {_it_date(tx['date'])} trovato, ma il classificatore dice: {why}."
        it = {"key": k, "tx": tx, "candidate": cands[0]}
        state["items"][k] = it
    invoice = {"status": "found", "pdf": str(pdf), "account": "telegram", "data": data, "drive": drive}
    grp = mensile_group(cfg, it["candidate"])
    if grp:
        it.update(status="mensile", group=grp, invoice=invoice)
        return head + f"\nPagamento del {_it_date(tx['date'])} trovato: {grp} va nell'autofattura mensile, fattura annotata."
    it["invoice"] = invoice
    if others:
        head += f"\nNota: ci sono altri {len(others)} pagamenti con lo stesso importo, ho scelto quello piu' vicino alla data."
    send(head)
    mid = send(proposal_text(it, live), proposal_buttons(k))
    it.update(status="proposto", proposed_on=date.today().isoformat(), message_id=mid)
    return None


def handle_message(state: dict, msg: dict, cfg: dict, live: bool) -> None:
    if (msg.get("chat") or {}).get("id") != chat_id() or (msg.get("from") or {}).get("id") != chat_id():
        print(f"[daily] messaggio da chat non autorizzata: {(msg.get('chat') or {}).get('id')}")
        return
    text = (msg.get("text") or "").strip()
    doc = msg.get("document") or {}
    try:
        if doc:
            if doc.get("mime_type") != "application/pdf" and not (doc.get("file_name") or "").lower().endswith(".pdf"):
                reply = "Leggo solo fatture in PDF."
            else:
                send("Ricevuto il PDF, lo leggo e cerco il pagamento (un minuto)...")
                reply = handle_pdf(state, msg, cfg, live)
        elif msg.get("photo"):
            reply = "Leggo solo fatture in PDF: inoltrami il file, non la foto."
        elif text.split("@")[0] in ("/stato", "/status"):
            reply = status_text(state, live)
        elif text.split("@")[0] in ("/aiuto", "/help", "/start"):
            reply = HELP_TEXT
        else:
            reply = "Ricevuto, ma qui rispondo solo a /stato, /aiuto e ai PDF di fattura.\n\n" + HELP_TEXT
    except Exception as e:  # noqa: BLE001
        reply = f"Errore: {str(e)[:300]}"
    if reply:
        send(reply)


def cmd_poll(args) -> int:
    cfg = load_config()
    live = bool(cfg.get("live")) and not args.dry_run
    path = Path(args.state) if args.state else STATE_PATH
    # getUpdates FUORI dal lock: con il long polling (--timeout) l'attesa non
    # blocca propose. C'e' un solo lettore, quindi l'offset letto qui e' valido.
    try:
        offset = json.loads(path.read_text()).get("offset", 0) if path.exists() else 0
    except (OSError, ValueError):
        offset = 0
    try:
        updates = _tg("getUpdates", offset=offset, timeout=args.timeout,
                      allowed_updates=["callback_query", "message"])
    except TelegramConflict:
        print("[daily] un altro processo legge Telegram (telegram_bot.py o il server): poll saltato")
        return 0
    if not updates:
        return 0
    with locked_state(path) as state:
        print(f"[daily] {datetime.now():%Y-%m-%d %H:%M:%S} poll: {len(updates)} aggiornamenti (offset {state['offset']})")
        for u in updates:
            if u["update_id"] < state["offset"]:
                continue
            # offset salvato PRIMA di gestire: un messaggio che manda in crash non blocca la coda
            state["offset"] = u["update_id"] + 1
            save_state(path, state)
            cq = u.get("callback_query")
            if cq:
                handle_callback(state, cq, live)
            elif u.get("message"):
                handle_message(state, u["message"], cfg, live)
            save_state(path, state)
    return 0


def cmd_status(args) -> int:
    path = Path(args.state) if args.state else STATE_PATH
    state = json.loads(path.read_text()) if path.exists() else {"items": {}, "mensili": {}}
    from collections import Counter
    c = Counter(i["status"] for i in state["items"].values())
    print(f"Stato: {dict(c)}")
    for i in state["items"].values():
        if i["status"] in ("proposto", "rimandato", "errore", "simulato"):
            cand = i.get("candidate") or {}
            print(f"  {i['status']:10} {i['tx']['date']} {_eur(i['tx']['amount']):>10} {cand.get('supplier_name', '')}")
    print(f"Mensili: {state.get('mensili')}")
    print(f"Config: live={load_config().get('live')}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Autofatture giornaliere con approvazione su Telegram")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("propose")
    pp.add_argument("--from", dest="date_from")
    pp.add_argument("--to", dest="date_to")
    pp.add_argument("--today", help="Data da simulare (YYYY-MM-DD)")
    pp.add_argument("--no-send", action="store_true", help="Non scrive su Telegram")
    pp.add_argument("--no-gmail", action="store_true", help="Non cerca le fatture in Gmail")
    pl = sub.add_parser("poll")
    pl.add_argument("--timeout", type=int, default=0, help="Long polling in secondi (server: 25)")
    for p in (pp, pl, sub.add_parser("status")):
        p.add_argument("--state", help="File di stato (default .tmp/autofatture_daily/state.json)")
        p.add_argument("--dry-run", action="store_true", help="Forza la simulazione anche con live=true")
    args = ap.parse_args()
    return {"propose": cmd_propose, "poll": cmd_poll, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
