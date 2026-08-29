from copy import deepcopy
import json
import os
from pathlib import Path
import shutil

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get("GREENBUILD_TEMPLATE", ROOT / "GreenBuild_Xankendi_Layihe_Teqdimati_2026.docx"))
FINAL = ROOT / "GreenBuild_Xankendi_Layihe_Teqdimati_2026_REAL.docx"
AUDIT = json.loads((ROOT / "reports/tiff_audit.json").read_text(encoding="utf-8"))
CLUSTERS = json.loads((ROOT / "reports/aoi_cluster_statistics.json").read_text(encoding="utf-8"))


def font(run, size=12, bold=False, colour=None):
    run.font.name = "Arial"; run.font.size = Pt(size); run.font.bold = bold
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:ascii"), "Arial")
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), "Arial")
    if colour: run.font.color.rgb = RGBColor(*colour)
    return run


def para(doc, text="", bold_label=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=2, before=0, keep=False):
    p = doc.add_paragraph(); p.alignment = align
    p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.keep_together = keep
    if bold_label and text.startswith(bold_label):
        font(p.add_run(bold_label), bold=True); font(p.add_run(text[len(bold_label):]))
    else: font(p.add_run(text))
    return p


def heading(doc, text, page_break=False):
    if page_break: doc.add_page_break()
    p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_before = Pt(5); p.paragraph_format.space_after = Pt(3)
    font(p.add_run(text), bold=True); return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.left_indent = Inches(.22); p.paragraph_format.first_line_indent = Inches(-.17)
    p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(1)
    for run in p.runs: font(run)
    if not p.runs: font(p.add_run(text))
    else: p.runs[0].text = text
    return p


def shade(cell, fill="DFE8F2"):
    tc_pr = cell._tc.get_or_add_tcPr(); shd = tc_pr.find(qn("w:shd"))
    if shd is None: shd = OxmlElement("w:shd"); tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    t.style = "Table Grid"
    tr_pr = t.rows[0]._tr.get_or_add_trPr(); header = OxmlElement("w:tblHeader"); header.set(qn("w:val"), "true"); tr_pr.append(header)
    for i, value in enumerate(headers):
        cell = t.rows[0].cells[i]; shade(cell); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0); font(p.add_run(str(value)), bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cells[i].paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0; font(p.add_run(str(value)))
    if widths:
        for row in t.rows:
            for i, width in enumerate(widths): row.cells[i].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def caption(doc, text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(3)
    font(p.add_run(text), bold=True); return p


def set_last_picture_alt(doc, description):
    doc_pr = doc.inline_shapes[-1]._inline.docPr
    doc_pr.set("descr", description); doc_pr.set("title", description)


shutil.copy2(SOURCE, FINAL)
doc = Document(FINAL)
body = doc._element.body
sect_pr = body.sectPr
for child in list(body):
    if child is not sect_pr: body.remove(child)

normal = doc.styles["Normal"]
normal.font.name = "Arial"; normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn("w:ascii"), "Arial"); normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
normal.paragraph_format.line_spacing = 1.0; normal.paragraph_format.space_after = Pt(2)

for text, size in [
    ("Azərbaycan Respublikasının Kosmik Agentliyi (Azərkosmos)", 13),
    ("YERİN MƏSAFƏDƏN MÜŞAHİDƏSİ ÜZRƏ MÜSABİQƏ", 13),
    ("LAYİHƏNİN MƏZMUNU VƏ ƏSASLANDIRILMASI", 13),
    ("LAYİHƏNİN ADI", 13),
    ("GreenBuild-Xankəndi: Peyk Məlumatları Əsasında Yaşıllığın Qorunması və Tikinti Uyğunluğunun Qiymətləndirilməsi Sistemi", 14),
]:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True; font(p.add_run(text), size=size, bold=True)

heading(doc, "1. Layihə haqqında qısa məlumat")
para(doc, "GreenBuild-Xankəndi peyk təsviri və rəsmi GIS qatları əsasında tikinti niyyəti olan sahənin ilkin ekoloji-məkan skrininqini aparan izah edilə bilən qərar dəstək sistemidir. Sistem hüquqi tikinti icazəsi vermir; nəticəni UYĞUN, ŞƏRTİ UYĞUN, UYĞUN DEYİL və YERÜSTÜ YOXLAMA TƏLƏB OLUNUR kateqoriyalarında, səbəb kodları ilə təqdim edir.")
para(doc, "Real məlumat. Təqdim edilən Khankendi_Clip.tif faylı 29.09.2024 tarixli PNEO3 mənbəli ortofoto paketinin klipidir. TIFF 16 497 × 15 863 piksel, 3 bant, uint16, EPSG:4326, LZW sıxılmalı və 128 × 128 tiled quruluşludur. Fayl ölçüsü 1 148 785 204 bayt, SHA-256 isə 056129923dad05900fd3d60fba52f0804c37cdaddf6dc44812161b029ddd7670-dır. Sərhədlər 46.733110–46.777651° E və 39.797166–39.839995° N-dir; bu, Xankəndi mərkəzini əhatə edir.", bold_label="Real məlumat. ")
para(doc, "Əsas elmi məhdudiyyət. TIFF daxilində bant təsvirləri, dalğa uzunluğu tag-ləri və etibarlı RGB/NIR xəritəsi yoxdur; color interpretation yalnız 1-ci bant üçün gray, digərləri üçün undefined-dir. INDEX.HTM 6 bantlı ana DIMAP məhsulunu təsvir etsə də, klipin 3 kanalının mənasını sübut etmir. Buna görə NDVI, NDWI, NDBI, ExG/VARI və false-color məhsulları hesablanmayıb. 1–2–3 kombinasiyası vizual olaraq natural rəngə bənzəyir, lakin bu, radiometrik bant identifikasiyası sayılmır.", bold_label="Əsas elmi məhdudiyyət. ")

doc.add_picture(str(ROOT / "derived/band_1_2_3_preview.png"), width=Inches(4.25))
set_last_picture_alt(doc, "Xankəndi görüntüsünün bant 1-2-3 percentil-stretch vizual baxışı; natural color metadata ilə təsdiqlənməyib")
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption(doc, "Şəkil 1. Bant 1–2–3, 2–98 percentil stretch; natural color kimi metadata ilə təsdiqlənməyib")

heading(doc, "2. Layihənin yerinə yetirilmə metodikası", page_break=True)
heading(doc, "2.1. Dəyişməz audit və emal yolu")
table(doc, ["Göstərici", "Real nəticə", "Şərh"], [
    ["Çəkiliş / məhsul", "29.09.2024; PNEO3 mənbəli ORTHO", "Tarix IMAGING_DATE.txt və INDEX.HTM-dən"],
    ["CRS / GSD", "EPSG:4326; təx. 0,231 × 0,300 m", "Mərkəzdə WGS84 geodezik hesab"],
    ["Bant / dəyər", "3 × uint16; 58–4095, 110–4095, 207–4095", "Bant mənaları verilməyib"],
    ["NoData / etibarlı piksel", "65535; 0,000% NoData; 100% etibarlı", "261 691 911 piksel"],
    ["Örtük", "təx. 18,13 km²", "Piksel sahəsinin geodezik təxmini"],
    ["RAM", "uint16 xam 1,46 GiB; float32 2,92 GiB", "Window/chunk emalı məcburidir"],
], [1.45, 2.35, 2.75])
para(doc, "Pipeline orijinal TIFF-i yalnız oxuyur, bütün törəmə faylları derived/ qovluğunda yaradır və hər məhsula mənbə checksum-u, seed, CRS/transform, NoData və metod tag-ləri yazır. Ayrı Cloud Optimized GeoTIFF yaradılıb və rio-cogeo ilə etibarlı COG kimi yoxlanıb. Percentillər seed=42 ilə təbəqələnmiş nümunə, min/max/orta/std və NoData isə bütün native bloklar üzrə hesablanıb.")
heading(doc, "2.2. Bant-qapılı indeks və təsnifat məntiqi")
para(doc, "compute-indices bant semantikası təsdiqlənmədikdə təhlükəsiz şəkildə dayanır; bu real fayl üçün nəticə “skipped” olmuşdur. Yoxlanılmış red+NIR xəritəsi təqdim edilərsə NDVI window üzrə hesablanacaq; SWIR olmadan MNDWI/NDBI yaradılmayacaq. Hazırkı görüntüdə yalnız 2–98 percentil miqyaslanmış 3 kanala MiniBatchKMeans tətbiq edilərək 7 yoxlanılmamış spektral klaster və məsafə-marjası confidence rasteri yaradılıb. Bu klasterlər yaşıllıq, su, bina və ya torpaq örtüyü sinfi kimi təqdim edilmir.")
heading(doc, "2.3. Uyğunluq və qeyri-müəyyənlik")
para(doc, "Qəti məhdudiyyətlər baldan üstündür. İlkin çəkilər YAML-dadır: yaşıllıq/ağac itkisi 25%, plan-hüquq 20%, relyef/eroziya/sürüşmə 15%, torpaq örtüyü 10%, hidroloji risk 10%, irs/mühafizə 10%, əlçatanlıq 5%, istilik/ekologiya 5%. Lakin DEM, rəsmi plan/kadastr, irs-mühafizə, drenaj, yol, kommunal və sahə etiketləri təqdim edilmədiyindən real bal qərar üçün yetərli deyil. Bütün etibarlı sahə YERÜSTÜ YOXLAMA TƏLƏB OLUNUR kimi saxlanılıb; səbəblər LOW_DATA_QUALITY, LOW_MODEL_CONFIDENCE və HERITAGE_CHECK_REQUIRED-dır.")

heading(doc, "2.4. Doğrulama və iş mərhələləri")
para(doc, "Kod sintetik GeoTIFF-lə CRS/GSD/bounds/NoData auditi, indeks riyaziyyatı, output shape-transform-CRS uyğunluğu, qəti məhdudiyyət üstünlüyü, aşağı confidence REVIEW nəticəsi və precision/recall/F1/IoU strukturu üzrə sınaqdan keçirilib. 12 test keçib. Real accuracy hesablanmayıb, çünki məkan üzrə ayrılmış yerli ground-truth nümunəsi yoxdur; uydurma accuracy təqdim edilmir.")
para(doc, "Növbəti məlumat qapıları. İndekslər üçün rəsmi band map və scale/offset; torpaq örtüyü üçün məkan-ayrılmış yerli etiketlər; relyef və drenaj üçün DEM/hidroloji qatlar; hüquqi uyğunluq üçün plan, kadastr və irs/mühafizə zonaları; dəyişiklik üçün eyni fenoloji dövrdə normallaşdırılmış ikinci tarix tələb olunur.", bold_label="Növbəti məlumat qapıları. ")

heading(doc, "3. Layihədən gözlənilən nəticələr, onların elmi və praktiki əhəmiyyəti")
para(doc, "Real pilot çıxışları. Audit JSON/MD, vizual preview, COG, 7 spektral klaster rasteri, confidence rasteri, REVIEW uyğunluq rasteri, xəritələr, AOI JSON/CSV, model kartı və məhdudiyyətlər sənədi yaradılıb. Klaster payları səhnə üzrə müvafiq olaraq 9,23%; 26,76%; 9,67%; 10,18%; 17,71%; 16,32% və 10,13%-dir. Bunlar radiometrik qruplardır, LULC sahə statistikası deyil.", bold_label="Real pilot çıxışları. ")
doc.add_picture(str(ROOT / "reports/spectral_clusters_map.png"), width=Inches(4.75))
set_last_picture_alt(doc, "Xankəndi üzrə yeddi etiketsiz spektral klaster xəritəsi və legend; torpaq örtüyü kimi interpretasiya edilmir")
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption(doc, "Şəkil 2. Etiketsiz spektral klasterlər; torpaq örtüyü kimi interpretasiya edilmir")
para(doc, "Elmi əhəmiyyət. Sistem indekslərin yalnız faktiki bantlar olduqda hesablanmasını, böyük rasterlərin window emalını, provenance və input checksum-u, qeyri-müəyyənliyin qərara açıq daxil edilməsini praktik nümunə ilə göstərir. Rəsmi qatın olmaması “risk yoxdur” kimi deyil, yoxlanılmamış məhdudiyyət kimi saxlanır.", bold_label="Elmi əhəmiyyət. ")
para(doc, "Praktiki əhəmiyyət. Hazır nəticə icazə tövsiyəsi deyil; əlavə məlumatın hansı qərarı açacağını dəqiq göstərən texniki baza və audit izidir. AOI/kadastr poliqonu daxil olduqda eyni raster şəbəkəsində statistika və səbəb kodlu hesabat yaradılacaq. Yaşıllıq itkisi modelində gələcək doğrulamada recall prioritet olacaq.", bold_label="Praktiki əhəmiyyət. ")

heading(doc, "4. Əldə olunan nəticələrin istifadəsi və tətbiq sahələri")
para(doc, "Əsas tətbiq ssenarisi torpaq sahəsinin GeoJSON/kadastr poliqonu kimi daxil edilməsi, peyk və rəsmi qatlarla kəsişdirilməsi və izah edilən ilkin ekspertiza hesabatının yaradılmasıdır. Hazır real pilot aşağıdakı qurumlar üçün məlumat boşluğunu və emal hazırlığını nümayiş etdirir:")
for item in [
    "Xankəndi şəhər və planlaşdırma qurumları: tikinti müraciətlərinin ilkin filtrasiya və yerüstü yoxlama prioriteti;",
    "Azərkosmos: analitik bant xəritəsi və metadata ilə yüksək ayırdetməli şəhər məhsulunun təkrar emal xidmətinə çevrilməsi;",
    "Ekologiya və aidiyyəti qurumlar: rəsmi yaşıllıq, su/drenaj və kompensasiya qatları əlavə edildikdən sonra monitorinq;",
    "Fövqəladə hallar və kommunal qurumlar: DEM, yamac, sürüşmə/eroziya və kommunikasiya mühafizə zonaları ilə skrininq;",
    "Layihəçi və investorlar: yalnız rəsmi qatlar tamamlandıqdan sonra alternativ bina izi və azaldıcı tədbirlərin müqayisəsi.",
]: bullet(doc, item)
para(doc, "Məhdudiyyət. Optik təsvir ağac növünü, mülkiyyət hüququnu, geotexniki daşıma qabiliyyətini və yeraltı kommunikasiyaları təkbaşına müəyyən etmir. Hazır klaster xəritəsi hüquqi və ekoloji qərar üçün istifadə edilməməlidir. Lisenziya və paylaşma şərtləri yoxlanmadan orijinal və piksel-törəmə məhsullar açıq internetdə yayımlanmamalıdır.", bold_label="Məhdudiyyət. ")

heading(doc, "5. İstifadə olunacaq məlumatlar, peyk təsvirləri, proqram təminatı və digər vasitələr")
table(doc, ["Kateqoriya", "Mövcud / tələb olunan"], [
    ["Real təsvir", "Khankendi_Clip.tif; 29.09.2024; 3×uint16; EPSG:4326; 0,231×0,300 m təxmini GSD; bant mənası təqdim edilməyib"],
    ["Azərkosmos/Airbus-dan tələb", "Kliplə birlikdə analitik band map; hər bantın dalğa uzunluğu; scale/offset; radiometrik səviyyə; bulud/keyfiyyət maskası; istifadə lisenziyası"],
    ["Çoxzamanlı məlumat", "Eyni fenoloji pəncərədə, radiometrik normallaşdırıla bilən ən azı ikinci tarix; trend üçün ən azı üç tarix"],
    ["Rəsmi GIS", "İnzibati sərhəd, baş/müfəssəl plan, funksional zona, kadastr, park/yaşıllıq, su/drenaj, irs/mühafizə, yol/kommunikasiya"],
    ["Relyef və yoxlama", "Keyfiyyətli DEM; stratifikasiya olunmuş sahə etiketləri; geotag foto və standart müşahidə forması"],
    ["Proqram", "Python 3.12, Rasterio/GDAL, NumPy, pyproj, Shapely, scikit-learn, FastAPI, rio-cogeo; QGIS vizual yoxlaması; PostGIS/MapLibre gələcək inteqrasiya"],
], [1.7, 4.9])
heading(doc, "Reproduksiya və bütövlük")
para(doc, "Audit: python -m app.cli inspect-raster <TIFF> --json reports/tiff_audit.json --md reports/tiff_audit.md --sidecar-dir <metadata>. Test: python -m pytest -q. İndeks komandası bu faylda elmi səbəblə dayandırılır. Mənbə TIFF auditdən və bütün emaldan sonra eyni SHA-256 checksum-u saxlayıb.")
heading(doc, "Yekun real pilot nəticəsi")
para(doc, "Təqdim edilmiş görüntü Xankəndini yüksək məkan detalı ilə əhatə edir və sistemin texniki emalını sınaqdan keçirməyə yetərlidir. Bununla belə, bant semantikası, yerli etiketlər, ikinci tarix, DEM və rəsmi məhdudiyyət qatları olmadan NDVI, yaşıllıq/torpaq örtüyü, dəyişiklik və hüquqi tikinti uyğunluğu barədə etibarlı nəticə çıxarmaq olmaz. Buna görə real pilotun yekun qərarı: YERÜSTÜ VƏ RƏSMİ YOXLAMA TƏLƏB OLUNUR.")
para(doc, "Layihə rəhbəri: ________________________________    İmza/tarix: ____________________", align=WD_ALIGN_PARAGRAPH.LEFT, before=10)

for section in doc.sections:
    section.page_width = Inches(8.5); section.page_height = Inches(11)
    section.left_margin = Inches(.71); section.right_margin = Inches(.65); section.top_margin = Inches(.65); section.bottom_margin = Inches(.61)

doc.core_properties.title = "GreenBuild-Xankəndi — real TIFF nəticələri"
doc.core_properties.subject = "Azərkosmos Yerin məsafədən müşahidəsi müsabiqəsi"
doc.core_properties.comments = "Real nəticələr yalnız təqdim edilmiş TIFF və sidecar metadata əsasında; NDVI hesablanmayıb."
doc.save(FINAL)
print(FINAL)
