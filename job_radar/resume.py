"""Download a publicly shared Google Drive resume PDF safely."""
from __future__ import annotations

import re

import requests

MAX_RESUME_BYTES = 12 * 1024 * 1024
TIMEOUT = 45


def _drive_file_id(url: str) -> str:
    match = re.search(r"/file/d/([\w-]+)|[?&]id=([\w-]+)", url)
    if not match:
        raise ValueError("resume URL must be a Google Drive file sharing link")
    return match.group(1) or match.group(2)


def download_resume(url: str) -> bytes:
    """Fetch a shared Drive file and reject permission pages or non-PDFs."""
    file_id = _drive_file_id(url.strip())
    session = requests.Session()
    endpoint = "https://drive.google.com/uc"
    response = session.get(endpoint, params={"export": "download", "id": file_id},
                           stream=True, timeout=TIMEOUT)
    response.raise_for_status()

    # Drive may return a confirmation page for files it considers large or
    # unusual. Follow its confirmation cookie without accepting HTML as a PDF.
    token = next((value for key, value in response.cookies.items()
                  if key.startswith("download_warning")), None)
    if token:
        response.close()
        response = session.get(endpoint, params={"export": "download", "id": file_id,
                                                 "confirm": token},
                               stream=True, timeout=TIMEOUT)
        response.raise_for_status()

    chunks: list[bytes] = []
    total = 0
    try:
        for chunk in response.iter_content(chunk_size=64 * 1024):
            if not chunk:
                continue
            total += len(chunk)
            if total > MAX_RESUME_BYTES:
                raise ValueError("resume PDF exceeds the 12 MiB download limit")
            chunks.append(chunk)
    finally:
        response.close()

    content = b"".join(chunks)
    if not content.startswith(b"%PDF-"):
        raise ValueError(
            "Google Drive did not return a PDF. Check that the file is shared "
            "with anyone who has the link and that the URL points to the PDF."
        )
    return content
