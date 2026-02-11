from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class UC(BaseModel):
    id: str
    titulo: str
    carga_horaria_min: str | None = None
    carga_horaria_max: str | None = None
    indicadores: list[str] = Field(default_factory=list)
    conhecimentos: list[str] = Field(default_factory=list)


class GeneratePlanRequest(BaseModel):
    uc_id: str
    tema: str
    duracao: str = "4h"
    publico_alvo: str = "16+"
    nivel: Literal["iniciante", "intermediário", "avançado"] = "iniciante"
    idioma: str = "pt-BR"


class ResourceItem(BaseModel):
    titulo: str
    url: str
    tipo: Literal["youtube", "link"]


class PlanStep(BaseModel):
    nome: Literal["Ação 1", "Reflexão", "Ação 2"]
    objetivo: str
    duracao: str
    dinamicas: list[str]
    entregaveis: list[str]
    criterios_avaliacao: list[str]


class LessonPlan(BaseModel):
    uc_id: str
    tema: str
    objetivos: list[str]
    competencias: list[str]
    etapas: list[PlanStep]
    recursos: list[ResourceItem]


class GenerateSlidesRequest(BaseModel):
    plano: LessonPlan
    estilo: Literal["moderno", "minimalista", "ilustrado"] = "moderno"


class SlideDraft(BaseModel):
    titulo: str
    bullets: list[str]
    notas: str = ""
    imageQuery: str
    iconQuery: str = ""
    tipo: str = "conteudo"


class AssetMetadata(BaseModel):
    query: str
    local_path: str
    source: str
    author: str
    license: str
    url: str


class SlidesResult(BaseModel):
    roteiro: list[SlideDraft]
    assets: list[AssetMetadata]
    pptx_path: str
