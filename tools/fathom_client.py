#!/usr/bin/env python3
"""Fathom API client (read-only) — lista meeting con transcript + summary.

Richiede `FATHOM_API_KEY` in .env (Fathom → Settings → API Access).
Endpoint: https://api.fathom.ai/external/v1/meetings

Usage (CLI di test):
    python tools/fathom_client.py --since 48h            # elenca meeting recenti
    python tools/fathom_client.py --since 48h --json     # dump JSON completo
    python tools/fathom_client.py --recording-id 184488150

Nota: se la chiave non è configurata, l'agente può usare il connettore MCP
Fathom (list_meetings / get_meeting_transcript) e passare la trascrizione al
tool `post_call_followup.py` via `--transcript`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = Path.home() / ".secrets" / "mailift" / ".env"
load_dotenv(ENV_PATH if ENV_PATH.exists() else PROJECT_ROOT / ".env")

BASE_URL = "https://api.fathom.ai/external/v1"
API_KEY = os.environ.get("FATHOM_API_KEY", "")


class FathomError(RuntimeError):
    pass


def _headers() -> dict:
    if not API_KEY:
        raise FathomError(
            "FATHOM_API_KEY non configurata. Aggiungila al .env "
            "(Fathom → Settings → API Access) oppure usa il connettore MCP."
        )
    return {"X-Api-Key": API_KEY, "Accept": "application/json"}


def parse_since(value: str) -> datetime:
    """'24h' / '3d' / ISO datetime → datetime UTC."""
    m = re.fullmatch(r"(\d+)([hd])", value.strip())
    if m:
        n, unit = int(m.group(1)), m.group(2)
        delta = timedelta(hours=n) if unit == "h" else timedelta(days=n)
        return datetime.now(timezone.utc) - delta
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def list_meetings(
    created_after: datetime | None = None,
    include_transcript: bool = True,
    include_summary: bool = True,
    max_pages: int = 3,
) -> list[dict]:
    """Ritorna i meeting (più recenti prima) con transcript/summary inclusi."""
    params: dict = {
        "include_transcript": str(include_transcript).lower(),
        "include_summary": str(include_summary).lower(),
    }
    if created_after:
        params["created_after"] = created_after.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    items: list[dict] = []
    cursor = None
    for _ in range(max_pages):
        if cursor:
            params["cursor"] = cursor
        r = requests.get(f"{BASE_URL}/meetings", headers=_headers(), params=params, timeout=60)
        if r.status_code == 429:
            raise FathomError("Rate limit Fathom (429): riprova tra qualche minuto.")
        if r.status_code >= 400:
            raise FathomError(f"Fathom API {r.status_code}: {r.text[:300]}")
        data = r.json()
        items.extend(data.get("items", []))
        cursor = data.get("next_cursor")
        if not cursor:
            break
    return items


def get_meeting(recording_id: int, since_days: int = 90) -> dict | None:
    """Trova un singolo meeting per recording_id (l'API non ha un GET diretto)."""
    since = datetime.now(timezone.utc) - timedelta(days=since_days)
    for m in list_meetings(created_after=since, max_pages=10):
        if int(m.get("recording_id", -1)) == int(recording_id):
            return m
    return None


def transcript_to_text(meeting: dict) -> str:
    """Converte il transcript strutturato in testo 'Speaker: frase' per riga."""
    parts = []
    for seg in meeting.get("transcript") or []:
        speaker = (seg.get("speaker") or {}).get("display_name") or "?"
        ts = seg.get("timestamp") or ""
        text = (seg.get("text") or "").strip()
        if text:
            parts.append(f"[{ts}] {speaker}: {text}" if ts else f"{speaker}: {text}")
    return "\n".join(parts)


def summary_text(meeting: dict) -> str:
    s = meeting.get("default_summary") or {}
    return s.get("markdown_formatted") or s.get("markdown_formatted_summary") or ""


def meeting_meta(meeting: dict) -> dict:
    """Metadati normalizzati usati dal tool follow-up."""
    invitees = meeting.get("calendar_invitees") or []
    external = [i for i in invitees if i.get("is_external")]
    return {
        "recording_id": meeting.get("recording_id"),
        "title": meeting.get("title") or "",
        "url": meeting.get("url") or "",
        "created_at": meeting.get("created_at") or "",
        "recorded_by": (meeting.get("recorded_by") or {}).get("email", ""),
        "invitees": [{"name": i.get("name"), "email": i.get("email")} for i in invitees],
        "external": [{"name": i.get("name"), "email": i.get("email")} for i in external],
    }


# ── CLI ──────────────────────────────────────────────────────────────────────

def _cli() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", default="48h", help="24h / 3d / ISO datetime (default 48h)")
    ap.add_argument("--recording-id", type=int)
    ap.add_argument("--json", action="store_true", help="stampa JSON completo")
    args = ap.parse_args()

    if args.recording_id:
        m = get_meeting(args.recording_id)
        if not m:
            print(f"Meeting {args.recording_id} non trovato negli ultimi 90 giorni.")
            sys.exit(1)
        meetings = [m]
    else:
        meetings = list_meetings(created_after=parse_since(args.since))

    if args.json:
        print(json.dumps(meetings, indent=2, ensure_ascii=False))
        return

    for m in meetings:
        meta = meeting_meta(m)
        ext = ", ".join(f"{e['name']} <{e['email']}>" for e in meta["external"]) or "—"
        has_t = "T" if m.get("transcript") else "-"
        has_s = "S" if summary_text(m) else "-"
        print(f"{meta['created_at'][:16]}  id={meta['recording_id']}  [{has_t}{has_s}]  {meta['title']}  | esterni: {ext}")


if __name__ == "__main__":
    try:
        _cli()
    except FathomError as e:
        print(f"❌ {e}")
        sys.exit(1)
