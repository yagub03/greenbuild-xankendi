from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
DOCX = ROOT / "GreenBuild_Xankendi_Tehvil_2026.docx"


def format_run(run, bold=False):
    run.bold = bold
    run.font.name = "Arial"
    run.font.size = Pt(12)
    fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    fonts.set(qn("w:ascii"), "Arial")
    fonts.set(qn("w:hAnsi"), "Arial")


def insert_before(anchor, text, heading=False, label=None):
    paragraph = anchor.insert_paragraph_before()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(5 if heading else 0)
    paragraph.paragraph_format.space_after = Pt(3 if heading else 2)
    if heading:
        paragraph.paragraph_format.keep_with_next = True
        format_run(paragraph.add_run(text), bold=True)
    elif label and text.startswith(label):
        format_run(paragraph.add_run(label), bold=True)
        format_run(paragraph.add_run(text[len(label):]))
    else:
        format_run(paragraph.add_run(text))
    return paragraph


doc = Document(DOCX)

for paragraph in doc.paragraphs:
    if "11 avtomatik sınaq" in paragraph.text or "Bütün 11 test" in paragraph.text:
        for run in paragraph.runs:
            run.text = run.text.replace("11 avtomatik sınaq", "12 avtomatik sınaq").replace("Bütün 11 test", "Bütün 12 test")

texts = {paragraph.text.strip() for paragraph in doc.paragraphs}

section_five = next(paragraph for paragraph in doc.paragraphs if paragraph.text.startswith("5. İstifadə olunan məlumatlar"))
if "Xəritə necə oxunur?" not in texts:
    insert_before(section_five, "Xəritə necə oxunur?", heading=True)
    insert_before(
        section_five,
        "Xəritədə eyni rəngə düşən sahələr rəqəmsal görünüş baxımından bir-birinə bənzəyir. Legenddəki 1-7 nömrələri bu qrupları göstərir. "
        "Faizlər hər qrupun bütün görüntüdə tutduğu paydır. Bu xəritə ekspertə şəhərdə fərqli görünən sahələri tez tapmağa və yoxlamanı ardıcıl aparmağa kömək edir.",
    )

repeat_heading = next(paragraph for paragraph in doc.paragraphs if paragraph.text.strip() == "Nəticələrin təkrar yoxlanması")
if "Qərar necə istifadə olunur?" not in texts:
    insert_before(repeat_heading, "Qərar necə istifadə olunur?", heading=True)
    insert_before(
        repeat_heading,
        "1) İstifadəçi torpaq sahəsini xəritədə seçir. 2) Sistem həmin sahənin piksel sayını, qrup paylarını və ekspert diqqəti tələb edən səbəbləri hesablayır. "
        "3) Ekspert nəticəni şəhər planı, kadastr, yaşıllıq, relyef və mühafizə məlumatları ilə birlikdə qiymətləndirərək əsaslandırılmış qərar hazırlayır.",
    )

final_heading = next(paragraph for paragraph in doc.paragraphs if paragraph.text.strip() == "Yekun real pilot nəticəsi")
if "Sistemin əsas üstünlükləri" not in texts:
    insert_before(final_heading, "Sistemin əsas üstünlükləri", heading=True)
    insert_before(
        final_heading,
        "Orijinal görüntü qorunur; hər nəticənin mənbə izi saxlanılır; 1 GB-dan böyük raster yaddaşı yükləmədən emal edilir; sübutsuz bant təxmini və yanlış indeks hesabı bloklanır; "
        "eyni məlumatla nəticə təkrar yaradıla bilir; yeni şəhər və sahə məlumatları sonradan eyni sistemə qoşula bilir.",
    )

doc.core_properties.comments = "Dörd səhifəlik sadə və detallı təqdimat; real TIFF nəticələri, iş axını və istifadə qaydası izah olunub."
doc.save(DOCX)
print(DOCX)
