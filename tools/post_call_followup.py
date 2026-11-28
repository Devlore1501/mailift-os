#!/usr/bin/env python3
"""Post-Call Follow-up — trasforma una call Fathom in messaggi di follow-up pronti.

Per ogni call produce:
  - Email di follow-up (oggetto + corpo) in stile Lorenzo
  - Versione breve WhatsApp
  - Elenco promesse fatte in call (cose che Lorenzo deve mandare/fare)
  - Facoltativo: bozza Gmail (MAI invio), notifica Telegram a Lorenzo

Output: .tmp/followups/<data>_<slug>.md  (+ copia in clients/<slug>/followups/ se il
cliente è riconosciuto). Stato in .tmp/followups/state.json per non riprocessare.

Usage:
    # A) automatico via API Fathom (richiede FATHOM_API_KEY)
    python tools/post_call_followup.py --since 24h
    python tools/post_call_followup.py --recording-id 184488150 --gmail-draft

    # B) manuale: trascrizione da file/stdin (es. presa dal connettore MCP Fathom)
    python tools/post_call_followup.py --transcript call.txt --title "dante analisi proposta" \
        --date 2026-09-18 --attendee "Dante Scalvenzi <dante@kalishoes.it>"
    pbpaste | python tools/post_call_followup.py --transcript - --title "..."

Opzioni:
    --gmail-draft     crea bozza nell'account GMAIL business (non invia)
    --telegram        manda a Lorenzo su Telegram il messaggio WhatsApp + link file
    --force           riprocessa anche se già in state.json
    --dry-run         non chiama Claude, stampa solo cosa farebbe
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import anthropic
import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "tools"))

ENV_PATH = Path.home() / ".secrets" / "mailift" / ".env"
load_dotenv(ENV_PATH if ENV_PATH.exists() else PROJECT_ROOT / ".env")

import fathom_client as fc  # noqa: E402

CLIENTS_DIR = PROJECT_ROOT / "clients"
OUT_DIR = PROJECT_ROOT / ".tmp" / "followups"
STATE_FILE = OUT_DIR / "state.json"
ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL = os.environ.get("FOLLOWUP_MODEL") or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")

VALID_CLIENTS = sorted(
    d.name for d in CLIENTS_DIR.iterdir() if d.is_dir() and not d.name.startswith("_")
) if CLIENTS_DIR.exists() else []

# Titoli Fathom da ignorare (call interne / senza esterni)
SKIP_TITLE_RE = re.compile(r"(team|interno|standup|1:1|fabio)", re.IGNORECASE)


# ── Prompt ───────────────────────────────────────────────────────────────────

def _client_context(slug: str | None) -> str:
    if not slug:
        return ""
    readme = CLIENTS_DIR / slug / "README.md"
    if not readme.exists():
        return ""
    return readme.read_text()[:3000]


def _build_prompt(meta: dict, transcript: str, summary: str, client_ctx: str) -> str:
    clienti = "\n".join(f"- {c}" for c in VALID_CLIENTS)
    invitees = ", ".join(
        f"{i.get('name') or '?'} <{i.get('email') or '?'}>" for i in meta.get("external") or meta.get("invitees") or []
    ) or "non disponibili"
    return f"""Sei la segretaria operativa di Lorenzo Baretta, founder di Mailift Srl (agenzia email marketing per eCommerce DTC italiano, Shopify + Klaviyo, posizionamento "Email Profit System").

Lorenzo ha appena finito una call registrata su Fathom. Devi scrivere il messaggio di FOLLOW-UP che Lorenzo manderà all'interlocutore subito dopo la call.

## Metadati call
- Titolo Fathom: {meta.get('title') or '—'}
- Data: {meta.get('created_at') or '—'}
- Partecipanti esterni (da calendario): {invitees}
- Link Fathom: {meta.get('url') or '—'}

## Cartelle clienti esistenti (per riconoscere se è un cliente già attivo)
{clienti}

## Contesto cliente (README, se riconosciuto)
{client_ctx or 'nessuno'}

## Regole di stile (voce di Lorenzo)
- Italiano, prima persona singolare, dai del tu.
- Diretto, concreto, caldo ma professionale. Zero frasi da agenzia ("siamo lieti", "restiamo a disposizione").
- Con un LEAD/prospect: ricapitola in 3-5 punti cosa è emerso (situazione, problema, cosa proponi, numeri detti in call), poi UN solo next step chiaro con una data o una domanda diretta.
- Con un CLIENTE attivo: recap decisioni prese, cosa fai tu e entro quando, cosa serve da loro. Niente vendita.
- Cita SOLO cifre, prezzi e impegni effettivamente detti in call. Se un numero non è chiaro nella trascrizione, non inventarlo: lascia un segnaposto tra parentesi quadre tipo [CONFERMARE: prezzo].
- Le trascrizioni automatiche sbagliano i numeri: se due cifre sullo stesso punto sono in contrasto (es. "2.2" e "600 al mese"), NON fare la media né scegliere: scrivi [CONFERMARE: ...] con entrambe.
- Non promettere tempistiche o deliverable non discussi in call.
- Email: max ~180 parole. WhatsApp: max ~70 parole, tono ancora più informale, niente elenchi lunghi.
- Non aggiungere firme (Gmail le mette già).

## Output
Rispondi SOLO con un JSON valido (niente markdown attorno) con questa struttura:
{{
  "tipo": "cliente" | "prospect" | "partner" | "interno",
  "cliente_slug": "<slug cartella clienti se cliente attivo, altrimenti null>",
  "destinatario_nome": "<nome di battesimo dell'interlocutore principale>",
  "destinatario_email": "<email se nota, altrimenti null>",
  "azienda": "<nome brand/azienda o null>",
  "email_oggetto": "<oggetto>",
  "email_corpo": "<corpo email, righe separate da \\n>",
  "whatsapp": "<messaggio breve>",
  "promesse_lorenzo": ["<cosa Lorenzo ha promesso di mandare/fare in call>", ...],
  "prossimo_step": "<una riga: chi fa cosa entro quando>",
  "note_interne": "<1-3 righe per Lorenzo: segnali, rischi, obiezioni — non vanno al cliente>"
}}
Se la call è interna (solo team Mailift) metti tipo "interno" e lascia i campi messaggio vuoti.

## Summary Fathom (se presente)
{summary[:6000] or '—'}

## Trascrizione
{transcript[:60000]}"""


def _call_claude(prompt: str) -> dict:
    if not ANTHROPIC_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY non configurato nel .env")
    client = anthropic.Anthropic(api_key=ANTHROPIC_KEY)
    msg = client.messages.create(
        model=MODEL,
        max_tokens=2500,
        messages=[{"role": "user", "content": prompt}],
    )
    text = msg.content[0].text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.DOTALL)
    return json.loads(text)


# ── Stato ────────────────────────────────────────────────────────────────────

def _load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"processed": {}}


def _save_state(state: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False))


# ── Output ───────────────────────────────────────────────────────────────────

def _slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:50] or "call"


def _render_md(meta: dict, result: dict) -> str:
    promesse = "\n".join(f"- [ ] {p}" for p in result.get("promesse_lorenzo") or []) or "- nessuna"
    return f"""# Follow-up: {meta.get('title') or result.get('azienda') or 'call'}

**Data call:** {meta.get('created_at', '')[:10] or '—'}
**Tipo:** {result.get('tipo')}  |  **Cliente:** {result.get('cliente_slug') or '—'}  |  **Azienda:** {result.get('azienda') or '—'}
**Destinatario:** {result.get('destinatario_nome') or '—'} <{result.get('destinatario_email') or '?'}>
**Fathom:** {meta.get('url') or '—'}

## 📧 Email
**Oggetto:** {result.get('email_oggetto', '')}

{result.get('email_corpo', '')}

## 💬 WhatsApp
{result.get('whatsapp', '')}

## ✅ Promesse fatte in call (da Lorenzo)
{promesse}

## ➡️ Prossimo step
{result.get('prossimo_step', '')}

## 🔒 Note interne (non inviare)
{result.get('note_interne', '')}
"""


def _write_outputs(meta: dict, result: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    date = (meta.get("created_at") or datetime.now(timezone.utc).isoformat())[:10]
    slug = _slugify(result.get("azienda") or meta.get("title") or "call")
    md = _render_md(meta, result)
    out = OUT_DIR / f"{date}_{slug}.md"
    out.write_text(md)
    (OUT_DIR / f"{date}_{slug}.json").write_text(json.dumps({"meta": meta, "result": result}, indent=2, ensure_ascii=False))

    cslug = result.get("cliente_slug")
    if cslug and (CLIENTS_DIR / cslug).is_dir():
        cdir = CLIENTS_DIR / cslug / "followups"
        cdir.mkdir(exist_ok=True)
        (cdir / out.name).write_text(md)
    return out


def _gmail_draft(result: dict) -> str | None:
    to = result.get("destinatario_email")
    if not to:
        print("  ⚠ Nessuna email destinatario: bozza Gmail saltata (compila a mano).")
        return None
    import gmail_client as gc
    service = gc.load_service("business")
    draft_id = gc.create_draft(service, to=to, subject=result["email_oggetto"], body=result["email_corpo"])
    print(f"  ✓ Bozza Gmail creata (id {draft_id}) → {to}")
    return draft_id


def _telegram(text: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID_LORENZO")
    if not token or not chat_id:
        print("  ⚠ Telegram non configurato (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID_LORENZO).")
        return
    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": text[:4000], "disable_web_page_preview": True},
        timeout=30,
    )
    print("  ✓ Notifica Telegram inviata" if r.ok else f"  ⚠ Telegram {r.status_code}: {r.text[:200]}")


# ── Core ─────────────────────────────────────────────────────────────────────

def process_one(meta: dict, transcript: str, summary: str, *, gmail_draft: bool, telegram: bool, dry_run: bool) -> dict | None:
    print(f"\n▶ {meta.get('created_at','')[:10]}  {meta.get('title') or '(senza titolo)'}")
    if not transcript.strip():
        print("  ⚠ Trascrizione vuota, skip.")
        return None
    if dry_run:
        print(f"  [dry-run] {len(transcript)} caratteri di trascrizione, modello {MODEL}")
        return None

    # pre-rilevamento cliente da email invitati (dominio) → contesto README
    guess = None
    for inv in meta.get("external") or []:
        dom = (inv.get("email") or "").split("@")[-1].split(".")[0]
        for c in VALID_CLIENTS:
            if dom and (dom in c.replace("-", "") or c.replace("-", "") in dom):
                guess = c
    result = _call_claude(_build_prompt(meta, transcript, summary, _client_context(guess)))

    if result.get("tipo") == "interno":
        print("  ↷ Call interna, nessun follow-up.")
        return result

    if not result.get("destinatario_email"):
        ext = meta.get("external") or []
        if len(ext) == 1 and ext[0].get("email"):
            result["destinatario_email"] = ext[0]["email"]

    out = _write_outputs(meta, result)
    print(f"  ✓ Follow-up salvato: {out.relative_to(PROJECT_ROOT)}")
    print(f"    → {result.get('destinatario_nome')} ({result.get('tipo')}) | oggetto: {result.get('email_oggetto')}")

    if gmail_draft:
        _gmail_draft(result)
    if telegram:
        _telegram(
            f"📞 Follow-up pronto: {result.get('azienda') or meta.get('title')}\n"
            f"→ {result.get('destinatario_nome')} ({result.get('tipo')})\n\n"
            f"💬 WhatsApp:\n{result.get('whatsapp')}\n\n"
            f"📄 {out.relative_to(PROJECT_ROOT)}"
        )
    return result


def run_from_api(since: str | None, recording_id: int | None, *, force: bool, **kw) -> int:
    state = _load_state()
    if recording_id:
        m = fc.get_meeting(recording_id)
        meetings = [m] if m else []
    else:
        meetings = fc.list_meetings(created_after=fc.parse_since(since or "24h"))

    done = 0
    for m in meetings:
        meta = fc.meeting_meta(m)
        rid = str(meta["recording_id"])
        if not force and rid in state["processed"]:
            continue
        if not meta["external"] and SKIP_TITLE_RE.search(meta["title"] or ""):
            print(f"↷ skip interna: {meta['title']}")
            continue
        res = process_one(meta, fc.transcript_to_text(m), fc.summary_text(m), **kw)
        if res is not None:
            state["processed"][rid] = {"at": datetime.now(timezone.utc).isoformat(), "title": meta["title"]}
            _save_state(state)
            done += 1
    print(f"\n✅ {done} follow-up generati su {len(meetings)} meeting trovati.")
    return done


def run_from_transcript(path: str, title: str, date: str | None, attendees: list[str], summary_path: str | None, **kw) -> None:
    transcript = sys.stdin.read() if path == "-" else Path(path).read_text()
    summary = Path(summary_path).read_text() if summary_path else ""
    external = []
    for a in attendees:
        m = re.match(r"\s*(.*?)\s*<([^>]+)>\s*$", a)
        external.append({"name": m.group(1) or None, "email": m.group(2)} if m else {"name": a, "email": None})
    meta = {
        "recording_id": None,
        "title": title,
        "url": "",
        "created_at": date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "invitees": external,
        "external": external,
    }
    process_one(meta, transcript, summary, **kw)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_argument_group("sorgente")
    src.add_argument("--since", help="es. 24h, 3d (via API Fathom)")
    src.add_argument("--recording-id", type=int, help="singolo meeting via API Fathom")
    src.add_argument("--transcript", help="file di trascrizione, o '-' per stdin")
    src.add_argument("--summary", help="file con summary Fathom (opzionale, con --transcript)")
    src.add_argument("--title", default="", help="titolo call (con --transcript)")
    src.add_argument("--date", help="YYYY-MM-DD (con --transcript)")
    src.add_argument("--attendee", action="append", default=[], help='"Nome <email>" ripetibile (con --transcript)')
    ap.add_argument("--gmail-draft", action="store_true")
    ap.add_argument("--telegram", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    kw = dict(gmail_draft=args.gmail_draft, telegram=args.telegram, dry_run=args.dry_run)
    if args.transcript:
        run_from_transcript(args.transcript, args.title, args.date, args.attendee, args.summary, **kw)
    elif args.since or args.recording_id:
        run_from_api(args.since, args.recording_id, force=args.force, **kw)
    else:
        ap.print_help()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (fc.FathomError, RuntimeError) as e:
        print(f"❌ {e}")
        sys.exit(1)
