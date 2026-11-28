"""Upload file nella Media Library GHL e ritorna l'URL pubblico.

Uso:
    python tools/ghl_media.py <file> [<file> ...]

Endpoint: POST /medias/upload-file (multipart), scope richiesto: medias.write
"""

from __future__ import annotations

import mimetypes
import sys
from pathlib import Path

import requests

from ghl_client import API_KEY, API_VERSION, BASE_URL, LOCATION_ID, GHLError, _check_credentials

mimetypes.add_type("image/avif", ".avif")


def upload_file(path: str | Path, name: str | None = None) -> dict:
    _check_credentials()
    p = Path(path)
    if not p.exists():
        raise GHLError(f"file non trovato: {p}")
    ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    resp = requests.post(
        f"{BASE_URL}/medias/upload-file",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Version": API_VERSION,
            "Accept": "application/json",
        },
        data={"hosted": "false", "name": name or p.name},
        files={"file": (name or p.name, p.open("rb"), ctype)},
        params={"altType": "location", "altId": LOCATION_ID},
        timeout=120,
    )
    if resp.status_code >= 400:
        raise GHLError(f"HTTP {resp.status_code}: {resp.text[:600]}")
    return resp.json()


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        try:
            out = upload_file(arg)
            print(f"OK  {Path(arg).name}\n    {out}")
        except GHLError as e:
            print(f"ERR {Path(arg).name}: {e}")
