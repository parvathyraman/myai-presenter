"""Extract the text content of every slide in a .pptx file."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER


@dataclass
class SlideContent:
    index: int                      # 1-based slide number
    title: str = ""
    bullets: list[str] = field(default_factory=list)
    tables: list[list[list[str]]] = field(default_factory=list)
    notes: str = ""                 # speaker notes, if the author wrote any
    image_count: int = 0
    chart_count: int = 0

    def to_prompt_text(self) -> str:
        """A compact plain-text view of the slide for the language model."""
        parts = [f"Slide {self.index}: {self.title or '(untitled)'}"]
        if self.bullets:
            parts.append("Text:\n" + "\n".join(f"- {b}" for b in self.bullets))
        for t_i, table in enumerate(self.tables, 1):
            rows = [" | ".join(r) for r in table[:12]]
            parts.append(f"Table {t_i}:\n" + "\n".join(rows))
        if self.image_count:
            parts.append(f"[{self.image_count} image(s) on slide]")
        if self.chart_count:
            parts.append(f"[{self.chart_count} chart(s) on slide]")
        if self.notes:
            parts.append("Speaker notes:\n" + self.notes)
        return "\n".join(parts)

    def to_dict(self) -> dict:
        return asdict(self)


_TITLE_TYPES = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE, PP_PLACEHOLDER.VERTICAL_TITLE}


def _iter_shapes(shapes):
    """Yield shapes, descending into groups."""
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _iter_shapes(shape.shapes)
        else:
            yield shape


def _is_title(shape) -> bool:
    if not shape.is_placeholder:
        return False
    try:
        return shape.placeholder_format.type in _TITLE_TYPES
    except ValueError:
        return False


def read_pptx(path: str | Path) -> list[SlideContent]:
    prs = Presentation(str(path))
    slides: list[SlideContent] = []

    for i, slide in enumerate(prs.slides, 1):
        sc = SlideContent(index=i)

        for shape in _iter_shapes(slide.shapes):
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                sc.image_count += 1
            if getattr(shape, "has_chart", False) and shape.has_chart:
                sc.chart_count += 1
            if getattr(shape, "has_table", False) and shape.has_table:
                sc.tables.append(
                    [[cell.text.strip() for cell in row.cells] for row in shape.table.rows]
                )
                continue
            if not shape.has_text_frame:
                continue

            if _is_title(shape) and not sc.title:
                sc.title = " ".join(shape.text_frame.text.split())
                continue

            for para in shape.text_frame.paragraphs:
                text = " ".join("".join(run.text for run in para.runs).split())
                if text:
                    indent = "  " * (para.level or 0)
                    sc.bullets.append(indent + text)

        # Fall back to the first line of text if no title placeholder exists
        if not sc.title and sc.bullets:
            sc.title = sc.bullets.pop(0).strip()

        if slide.has_notes_slide:
            sc.notes = slide.notes_slide.notes_text_frame.text.strip()

        slides.append(sc)

    return slides
