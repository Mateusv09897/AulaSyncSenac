from __future__ import annotations

from app.models import LessonPlan, SlideDraft


def build_slides_outline(plan: LessonPlan, style: str) -> list[SlideDraft]:
    slides: list[SlideDraft] = [
        SlideDraft(
            titulo=f"{plan.tema} | {plan.uc_id}",
            bullets=["Aula SENAC", "Roteiro prático", f"Estilo: {style}"],
            tipo="capa",
            imageQuery=plan.tema,
            iconQuery="education",
        ),
        SlideDraft(
            titulo="Objetivos da aula",
            bullets=plan.objetivos[:6],
            imageQuery="learning goals",
            iconQuery="target",
        ),
        SlideDraft(
            titulo="Competências e indicadores",
            bullets=plan.competencias[:6],
            imageQuery="skills matrix",
            iconQuery="checklist",
        ),
        SlideDraft(
            titulo="Conceitos-chave",
            bullets=[
                "Definições essenciais do tema",
                "Contexto no mercado de TI",
                "Riscos e boas práticas",
            ],
            imageQuery=plan.tema,
            iconQuery="concept",
        ),
        SlideDraft(
            titulo="Comparação prática",
            bullets=[
                "Caixa preta: foco em comportamento externo",
                "Caixa branca: foco em lógica interna",
                "Quando usar cada abordagem",
            ],
            imageQuery="comparison diagram",
            iconQuery="split",
        ),
        SlideDraft(
            titulo="Ação 1: Experimentação inicial",
            bullets=plan.etapas[0].dinamicas[:6],
            imageQuery="workshop classroom",
            iconQuery="play",
        ),
        SlideDraft(
            titulo="Reflexão guiada",
            bullets=plan.etapas[1].dinamicas[:6],
            imageQuery="team discussion",
            iconQuery="chat",
        ),
        SlideDraft(
            titulo="Ação 2: Entrega aplicada",
            bullets=plan.etapas[2].entregaveis[:6],
            imageQuery="coding lab",
            iconQuery="rocket",
        ),
        SlideDraft(
            titulo="Exemplo prático",
            bullets=[
                "Caso: validação de login e API",
                "Cenário: falha detectada em produção",
                "Roteiro de investigação e correção",
            ],
            imageQuery="software testing",
            iconQuery="bug",
        ),
        SlideDraft(
            titulo="Atividade em equipe",
            bullets=[
                "Formar trios com papéis definidos",
                "Executar checklist de testes",
                "Registrar evidências e melhorias",
            ],
            tipo="atividade",
            imageQuery="team activity",
            iconQuery="group",
        ),
        SlideDraft(
            titulo="Resumo final",
            bullets=[
                "Objetivos atendidos",
                "Principais aprendizados",
                "Aplicação no contexto profissional",
            ],
            tipo="resumo",
            imageQuery="summary notes",
            iconQuery="summary",
        ),
        SlideDraft(
            titulo="Créditos e referências",
            bullets=["Imagens, ícones e links utilizados"],
            tipo="creditos",
            imageQuery="credits",
            iconQuery="link",
        ),
    ]

    for s in slides:
        s.bullets = s.bullets[:7]

    return slides
