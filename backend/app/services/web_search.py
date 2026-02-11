from __future__ import annotations

import hashlib
from pathlib import Path

import httpx

from app.core.settings import settings
from app.models import AssetMetadata


def search_youtube(topic: str) -> list[dict[str, str]]:
    if settings.youtube_api_key:
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet",
            "q": topic,
            "type": "video",
            "maxResults": 5,
            "key": settings.youtube_api_key,
            "relevanceLanguage": "pt",
        }
        with httpx.Client(timeout=15) as client:
            res = client.get(url, params=params)
            res.raise_for_status()
            data = res.json()
        return [
            {
                "title": item["snippet"]["title"],
                "url": f"https://www.youtube.com/watch?v={item['id']['videoId']}",
            }
            for item in data.get("items", [])
        ]

    q = topic.replace(" ", "+")
    return [
        {"title": f"Vídeo recomendado: {topic} #{i}", "url": f"https://www.youtube.com/results?search_query={q}"}
        for i in range(1, 6)
    ]


def search_links(topic: str) -> list[dict[str, str]]:
    return [
        {"title": f"OWASP - {topic}", "url": "https://owasp.org"},
        {"title": f"MDN Web Docs - {topic}", "url": "https://developer.mozilla.org/pt-BR/"},
        {"title": f"Documentação Microsoft Learn - {topic}", "url": "https://learn.microsoft.com/pt-br/"},
        {"title": f"Alura Artigos - {topic}", "url": "https://www.alura.com.br/artigos"},
        {"title": f"Guia NIST - {topic}", "url": "https://www.nist.gov"},
    ]


def _cache_file_for_url(url: str) -> Path:
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    return settings.cache_dir / f"{digest}.jpg"


def fetch_image_assets(queries: list[str]) -> list[AssetMetadata]:
    settings.cache_dir.mkdir(parents=True, exist_ok=True)
    assets: list[AssetMetadata] = []

    with httpx.Client(timeout=20, follow_redirects=True) as client:
        for query in queries:
            src_url = f"https://source.unsplash.com/1600x900/?{query.replace(' ', ',')}"
            local_file = _cache_file_for_url(src_url)

            if not local_file.exists():
                try:
                    img_res = client.get(src_url)
                    img_res.raise_for_status()
                    local_file.write_bytes(img_res.content)
                except Exception:
                    local_file.write_bytes(b"")

            assets.append(
                AssetMetadata(
                    query=query,
                    local_path=str(local_file),
                    source="Unsplash Source",
                    author="Unknown",
                    license="Uso livre sujeito aos termos da fonte",
                    url=src_url,
                )
            )

    return assets
