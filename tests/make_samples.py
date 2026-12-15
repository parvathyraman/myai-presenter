"""Create a small sample deck and a placeholder portrait for testing."""

from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches


def make_deck(path: Path) -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = "Predicting Student Dropout with Data"
    s.placeholders[1].text = "Applied Statistics & Data Science project"
    s.notes_slide.notes_text_frame.text = "Introduce myself and the motivation for the project."

    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = "Method"
    tf = s.placeholders[1].text_frame
    tf.text = "Collected 3 years of anonymised enrolment records"
    for line in ["Engineered attendance and grade-trend features", "Compared logistic regression with gradient boosting"]:
        tf.add_paragraph().text = line

    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "Results"
    rows = [["Model", "AUC", "Recall"], ["Logistic regression", "0.78", "0.64"], ["Gradient boosting", "0.86", "0.75"]]
    tbl = s.shapes.add_table(3, 3, Inches(1.5), Inches(2), Inches(8), Inches(2)).table
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            tbl.cell(r, c).text = v

    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = "Thank you"
    s.placeholders[1].text = "Questions welcome"
    prs.save(path)
    return path


def make_photo(path: Path) -> Path:
    img = Image.new("RGB", (800, 1000), (210, 225, 240))
    d = ImageDraw.Draw(img)
    d.ellipse([200, 650, 600, 1150], fill=(60, 90, 140))          # shoulders
    d.ellipse([270, 220, 530, 560], fill=(224, 182, 150))          # face
    d.ellipse([255, 170, 545, 380], fill=(40, 30, 25))             # hair
    d.ellipse([330, 360, 360, 390], fill="black")
    d.ellipse([440, 360, 470, 390], fill="black")
    d.arc([350, 420, 450, 490], 20, 160, fill=(150, 60, 60), width=6)
    img.save(path)
    return path


if __name__ == "__main__":
    out = Path("samples")
    out.mkdir(exist_ok=True)
    print(make_deck(out / "sample_deck.pptx"), make_photo(out / "sample_photo.jpg"))
