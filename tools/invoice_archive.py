#!/usr/bin/env python3
"""Archivio delle fatture fornitori su Google Drive.

Ogni PDF di fattura (inoltrato su Telegram o trovato in Gmail) viene copiato in
    <cartella radice>/AAAA-MM/<fornitore> - <numero>.pdf
dove AAAA-MM e' il mese della fattura. Un file con lo stesso nome nella stessa
cartella non viene ricaricato.

Cartella radice:
  - INVOICE_DRIVE_FOLDER_ID (env) se impostata, ad esempio la cartella del
    commercialista;
  - altrimenti una cartella "Fatture fornitori" nella radice del Drive, creata
    al primo uso.
Account Google: INVOICE_DRIVE_ACCOUNT (default "business"), con lo stesso token
di Gmail (lo scope drive c'e' gia' in gmail_client.SCOPES).
"""

from __future__ import annotations

import os
import re
from pathlib import Path

ROOT_NAME = "Fatture fornitori"
_FOLDER = "application/vnd.google-apps.folder"
_cache: dict[str, str] = {}


def drive_service(account: str | None = None):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from gmail_client import SCOPES, token_path

    account = account or os.environ.get("INVOICE_DRIVE_ACCOUNT", "business")
    tpath = token_path(account)
    creds = Credentials.from_authorized_user_file(str(tpath), SCOPES)
    if not creds.valid and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        tpath.write_text(creds.to_json())
    return build("drive", "v3", credentials=creds, cache_discovery=False)


def _q(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "\\'")


def _folder(svc, name: str, parent: str | None) -> str:
    ck = f"{parent}/{name}"
    if ck in _cache:
        return _cache[ck]
    q = f"name = '{_q(name)}' and mimeType = '{_FOLDER}' and trashed = false"
    q += f" and '{parent}' in parents" if parent else " and 'root' in parents"
    found = svc.files().list(q=q, fields="files(id)", pageSize=1,
                             supportsAllDrives=True, includeItemsFromAllDrives=True).execute()["files"]
    if found:
        fid = found[0]["id"]
    else:
        body = {"name": name, "mimeType": _FOLDER, **({"parents": [parent]} if parent else {})}
        fid = svc.files().create(body=body, fields="id", supportsAllDrives=True).execute()["id"]
    _cache[ck] = fid
    return fid


def file_name(data: dict) -> str:
    supplier = (data.get("supplier_legal_name") or "Fornitore").strip()
    number = (data.get("invoice_number") or "senza-numero").strip()
    name = f"{supplier} - {number}"
    return re.sub(r'[\\/:*?"<>|\n\r\t]+', "-", name)[:150] + ".pdf"


def archive_invoice(pdf: str | Path, data: dict, svc=None) -> dict:
    """Carica il PDF su Drive. Ritorna {id, link, path, already}."""
    from googleapiclient.http import MediaFileUpload

    svc = svc or drive_service()
    month = (data.get("invoice_date") or "")[:7]
    if not re.fullmatch(r"\d{4}-\d{2}", month):
        month = "senza-data"
    root = os.environ.get("INVOICE_DRIVE_FOLDER_ID") or _folder(svc, ROOT_NAME, None)
    month_id = _folder(svc, month, root)
    name = file_name(data)
    found = svc.files().list(
        q=f"name = '{_q(name)}' and '{month_id}' in parents and trashed = false",
        fields="files(id, webViewLink)", pageSize=1,
        supportsAllDrives=True, includeItemsFromAllDrives=True).execute()["files"]
    if found:
        f, already = found[0], True
    else:
        media = MediaFileUpload(str(pdf), mimetype="application/pdf")
        f = svc.files().create(body={"name": name, "parents": [month_id]}, media_body=media,
                               fields="id, webViewLink", supportsAllDrives=True).execute()
        already = False
    return {"id": f["id"], "link": f.get("webViewLink"), "path": f"{month}/{name}", "already": already}


def safe_archive(pdf: str | Path, data: dict) -> dict | None:
    """Come archive_invoice ma non fa mai fallire il flusso: errore -> {'error': ...}."""
    try:
        return archive_invoice(pdf, data)
    except Exception as e:  # noqa: BLE001
        print(f"[archivio] Drive non disponibile: {e}")
        return {"error": str(e)[:200]}
