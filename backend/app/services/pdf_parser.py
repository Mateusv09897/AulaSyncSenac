from __future__ import annotations

import re
from pathlib import Path

import pdfplumber

from app.models import UC

UC_PATTERN = re.compile(r"^(UC\d+):\s*(.+)$", re.IGNORECASE)
CH_PATTERN = re.compile(r"Carga horária mínima:\s*(\d+h).*?Carga horária máxima:\s*(\d+h)", re.IGNORECASE)


def parse_course_pdf(pdf_path: Path) -> list[UC]:
    text_chunks: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_chunks.append(page_text)
    all_lines = "\n".join(text_chunks).splitlines()

    ucs: list[UC] = []
    current: UC | None = None
    mode = None

    for raw in all_lines:
        line = raw.strip()
        if not line:
            continue

        uc_match = UC_PATTERN.match(line)
        if uc_match:
            if current:
                ucs.append(current)
            current = UC(id=uc_match.group(1).upper(), titulo=uc_match.group(2).strip())
            mode = None
            continue

        if not current:
            continue

        ch_match = CH_PATTERN.search(line)
        if ch_match:
            current.carga_horaria_min = ch_match.group(1)
            current.carga_horaria_max = ch_match.group(2)
            continue

        if "Indicadores" in line:
            mode = "indicadores"
            continue
        if "Conhecimentos" in line:
            mode = "conhecimentos"
            continue
        if line.startswith(("Habilidades", "Atitudes/Valores", "Elementos da Competência")):
            mode = None
            continue

        if mode == "indicadores" and re.match(r"^\d+\.", line):
            current.indicadores.append(re.sub(r"^\d+\.\s*", "", line))
        if mode == "conhecimentos" and re.match(r"^\d+\.", line):
            current.conhecimentos.append(re.sub(r"^\d+\.\s*", "", line))

    if current:
        ucs.append(current)

    return ucs
