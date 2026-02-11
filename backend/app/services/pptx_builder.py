from __future__ import annotations

from datetime import datetime
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from app.core.settings import settings
from app.models import AssetMetadata, LessonPlan, SlideDraft
from app.services.logo_provider import ensure_logo_file


PRIMARY = RGBColor(0, 63, 136)
SECONDARY = RGBColor(245, 147, 30)


def _safe_image(path: str) -> str | None:
    p = Path(path)
    if p.exists() and p.stat().st_size > 0:
        return str(p)
    return None


def build_pptx(plan: LessonPlan, slides: list[SlideDraft], assets: list[AssetMetadata]) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    logo_path = ensure_logo_file()

    for idx, draft in enumerate(slides):
        slide = prs.slides.add_slide(prs.slide_layouts[6])

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(8.5), Inches(0.8))
        title_tf = title_box.text_frame
        title_tf.clear()
        p = title_tf.paragraphs[0]
        p.text = draft.titulo
        p.font.size = Pt(30 if idx == 0 else 24)
        p.font.bold = True
        p.font.color.rgb = PRIMARY

        bullets_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(6.6), Inches(4.9))
        btf = bullets_box.text_frame
        btf.word_wrap = True
        for i, bullet in enumerate(draft.bullets[:7]):
            para = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
            para.text = bullet
            para.level = 0
            para.font.size = Pt(18)
            para.font.color.rgb = RGBColor(30, 30, 30)

        if idx < len(assets):
            image_path = _safe_image(assets[idx].local_path)
            if image_path:
                slide.shapes.add_picture(image_path, Inches(7.6), Inches(1.2), Inches(5.2), Inches(3.6))

        bar = slide.shapes.add_shape(1, Inches(0), Inches(6.9), Inches(13.33), Inches(0.12))
        bar.fill.solid()
        bar.fill.fore_color.rgb = SECONDARY
        bar.line.fill.background()

        footer = slide.shapes.add_textbox(Inches(0.8), Inches(6.2), Inches(8.5), Inches(0.5))
        fp = footer.text_frame.paragraphs[0]
        fp.text = f"{plan.uc_id} • {plan.tema}"
        fp.font.size = Pt(12)
        fp.font.color.rgb = RGBColor(90, 90, 90)
        fp.alignment = PP_ALIGN.LEFT

        if logo_path.exists():
            slide.shapes.add_picture(str(logo_path), Inches(11.25), Inches(6.15), Inches(1.7), Inches(0.8))

    if slides and slides[-1].tipo == "creditos":
        slide = prs.slides[-1]
        credits = slide.shapes.add_textbox(Inches(0.8), Inches(2.1), Inches(12), Inches(4.8))
        ctf = credits.text_frame
        ctf.word_wrap = True
        items = assets[:8]
        for i, asset in enumerate(items):
            para = ctf.paragraphs[0] if i == 0 else ctf.add_paragraph()
            para.text = f"• {asset.query}: {asset.source} | {asset.url}"
            para.font.size = Pt(12)

    output = settings.generated_dir / f"plano_{plan.uc_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    return output
