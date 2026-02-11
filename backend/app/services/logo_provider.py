from __future__ import annotations

import base64
from pathlib import Path

import httpx

from app.core.settings import settings

# Fallback mínimo (1x1 png) para não quebrar a geração caso a rede falhe.
_FALLBACK_PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO5l9ioAAAAASUVORK5CYII="
)


def ensure_logo_file() -> Path:
    logo_path = settings.assets_dir / settings.logo_filename
    logo_path.parent.mkdir(parents=True, exist_ok=True)

    if logo_path.exists() and logo_path.stat().st_size > 0:
        return logo_path

    if settings.logo_url:
        try:
            with httpx.Client(timeout=20, follow_redirects=True) as client:
                response = client.get(settings.logo_url)
                response.raise_for_status()
            logo_path.write_bytes(response.content)
            if logo_path.stat().st_size > 0:
                return logo_path
        except Exception:
            pass

    logo_path.write_bytes(base64.b64decode(_FALLBACK_PNG_BASE64))
    return logo_path
