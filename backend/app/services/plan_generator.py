from __future__ import annotations

from app.models import GeneratePlanRequest, LessonPlan, PlanStep, ResourceItem, UC
from app.services.web_search import search_links, search_youtube


def generate_lesson_plan(req: GeneratePlanRequest, uc: UC) -> LessonPlan:
    objetivos = [
        f"Aplicar {req.tema} em contexto prático alinhado à {uc.id}.",
        "Conectar teoria, validação e documentação técnica.",
        "Desenvolver pensamento crítico para tomada de decisão.",
    ]

    etapas = [
        PlanStep(
            nome="Ação 1",
            objetivo="Ativar repertório e mapear conhecimentos prévios.",
            duracao="25%",
            dinamicas=[
                "Quebra-gelo técnico com desafio rápido",
                "Demonstração guiada de cenário real",
            ],
            entregaveis=["Checklist inicial", "Hipóteses de solução"],
            criterios_avaliacao=["Participação", "Aderência às boas práticas"],
        ),
        PlanStep(
            nome="Reflexão",
            objetivo="Analisar resultados, trade-offs e evidências.",
            duracao="35%",
            dinamicas=["Debate em grupo", "Análise comparativa caixa preta vs caixa branca"],
            entregaveis=["Mapa conceitual", "Registro de decisões"],
            criterios_avaliacao=["Argumentação técnica", "Clareza do raciocínio"],
        ),
        PlanStep(
            nome="Ação 2",
            objetivo="Executar aplicação prática com melhoria contínua.",
            duracao="40%",
            dinamicas=["Laboratório hands-on", "Pitch relâmpago de resultados"],
            entregaveis=["Protótipo/testes", "Plano de próximos passos"],
            criterios_avaliacao=["Qualidade da entrega", "Autonomia", "Colaboração"],
        ),
    ]

    youtube = [ResourceItem(titulo=i["title"], url=i["url"], tipo="youtube") for i in search_youtube(req.tema)]
    links = [ResourceItem(titulo=i["title"], url=i["url"], tipo="link") for i in search_links(req.tema)]

    return LessonPlan(
        uc_id=uc.id,
        tema=req.tema,
        objetivos=objetivos,
        competencias=(uc.indicadores[:5] if uc.indicadores else ["Competências da UC selecionada"]),
        etapas=etapas,
        recursos=[*youtube[:5], *links[:5]],
    )
