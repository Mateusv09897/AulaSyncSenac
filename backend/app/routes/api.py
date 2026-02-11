from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.core.settings import settings
from app.models import GeneratePlanRequest, GenerateSlidesRequest, SlidesResult, UC
from app.services.pdf_parser import parse_course_pdf
from app.services.plan_generator import generate_lesson_plan
from app.services.slides_generator import build_slides_outline
from app.services.storage import read_json, write_json
from app.services.web_search import fetch_image_assets
from app.services.pptx_builder import build_pptx

router = APIRouter(prefix="/api", tags=["aulas"])


def _kb_file() -> Path:
    return settings.data_dir / "knowledge_base.json"


def _ensure_kb() -> list[dict]:
    kb = read_json(_kb_file(), default=[])
    if kb:
        return kb
    sample = [
        {
            "id": "UC11",
            "titulo": "Executar teste e implantação de aplicativos computacionais",
            "carga_horaria_min": "60h",
            "carga_horaria_max": "60h",
            "indicadores": [
                "Implanta o aplicativo de teste de acordo com requisitos técnicos",
                "Executa roteiro de testes conforme requisitos e funcionalidades",
            ],
            "conhecimentos": [
                "Técnicas de teste caixa preta e caixa branca",
                "Níveis de teste: unitário, integração, aceitação",
                "Ferramentas de teste: JUnit, Selenium",
            ],
        }
    ]
    write_json(_kb_file(), sample)
    return sample


@router.post("/parse-pdf")
def parse_pdf(payload: dict):
    pdf_path = payload.get("pdf_path")
    if not pdf_path:
        raise HTTPException(400, "pdf_path é obrigatório")
    path = Path(pdf_path)
    if not path.exists():
        raise HTTPException(404, "PDF não encontrado")

    ucs = parse_course_pdf(path)
    write_json(_kb_file(), [u.model_dump() for u in ucs])
    return {"ucs": len(ucs), "knowledge_base": str(_kb_file())}


@router.get("/ucs")
def list_ucs() -> list[UC]:
    kb = _ensure_kb()
    return [UC.model_validate(x) for x in kb]


@router.post("/generate-plan")
def generate_plan(req: GeneratePlanRequest):
    kb = _ensure_kb()
    uc_data = next((x for x in kb if x["id"] == req.uc_id), None)
    if not uc_data:
        raise HTTPException(404, "UC não encontrada")
    uc = UC.model_validate(uc_data)
    plano = generate_lesson_plan(req, uc)
    write_json(settings.generated_dir / "last_plan.json", plano.model_dump())
    return plano


@router.post("/search-assets")
def search_assets(payload: dict):
    queries = payload.get("queries", [])
    if not queries:
        raise HTTPException(400, "queries deve conter ao menos um item")
    assets = fetch_image_assets(queries)
    return {"assets": [a.model_dump() for a in assets]}


@router.post("/generate-slides", response_model=SlidesResult)
def generate_slides(req: GenerateSlidesRequest):
    roteiro = build_slides_outline(req.plano, req.estilo)
    queries = [r.imageQuery for r in roteiro[: max(1, int(len(roteiro) * 0.7))]]
    assets = fetch_image_assets(queries)
    pptx_path = build_pptx(req.plano, roteiro, assets)

    result = SlidesResult(
        roteiro=roteiro,
        assets=assets,
        pptx_path=str(pptx_path),
    )
    write_json(settings.generated_dir / "last_slides.json", result.model_dump())
    return result


@router.get("/download-pptx")
def download_pptx(path: str):
    file_path = Path(path)
    if not file_path.exists():
        raise HTTPException(404, "Arquivo PPTX não encontrado")
    return FileResponse(file_path, media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation")
