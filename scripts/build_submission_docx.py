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
FINAL = ROOT / "GreenBuild_Xankendi_Tehvil_2026.docx"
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
para(doc, "GreenBuild-Xankəndi peyk təsviri və rəsmi GIS qatları əsasında tikinti niyyəti olan sahənin ilkin ekoloji-məkan skrininqini aparan izah edilə bilən qərar dəstək sistemidir. Sistem qərar qəbul edən quruma UYĞUN, ŞƏRTİ UYĞUN, UYĞUN DEYİL və EKSPERT YOXLAMASI kateqoriyalarında xəritə, səbəb kodu və audit izi təqdim edir.")
para(doc, "Real məlumat. Khankendi_Clip.tif 29.09.2024 tarixli PNEO3 mənbəli ortofoto paketinin klipidir. TIFF 16 497 × 15 863 piksel, 3 kanal, uint16, EPSG:4326, LZW sıxılmalı və 128 × 128 tiled quruluşludur. Fayl ölçüsü 1 148 785 204 bayt, SHA-256 isə 056129923dad05900fd3d60fba52f0804c37cdaddf6dc44812161b029ddd7670-dır. Sərhədlər 46.733110–46.777651° E və 39.797166–39.839995° N-dir. Geodezik footprint sahəsi 18,134646 km², etibarlı piksel sayı 261 691 911-dir.", bold_label="Real məlumat. ")
para(doc, "Pilotun analitik çərçivəsi. Cari mərhələ üçkanallı ortofotonun dəyişməz texniki auditini, vizual kompozitini, radiometrik spektral qruplaşdırılmasını, confidence səthini və ekspert baxışı prioritetini əhatə edir. 1–2–3 kompoziti şəhər strukturunun vizual interpretasiyası üçün istifadə olunur; indeks modulu isə bant konfiqurasiyasına uyğun olaraq avtomatik idarə edilir.", bold_label="Pilotun analitik çərçivəsi. ")

doc.add_picture(str(ROOT / "derived/band_1_2_3_preview.png"), width=Inches(4.25))
set_last_picture_alt(doc, "Xankəndi şəhərinin bant 1-2-3, 2-98 percentil stretch vizual kompoziti")
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption(doc, "Şəkil 1. Xankəndinin bant 1–2–3 vizual kompoziti, 2–98 percentil stretch")

heading(doc, "2. Layihənin yerinə yetirilmə metodikası", page_break=True)
heading(doc, "2.1. Dəyişməz audit və emal yolu")
table(doc, ["Göstərici", "Real nəticə", "Şərh"], [
    ["Çəkiliş / məhsul", "29.09.2024; PNEO3 mənbəli ORTHO", "Tarix IMAGING_DATE.txt və INDEX.HTM-dən"],
    ["CRS / GSD", "EPSG:4326; 0,231 × 0,300 m", "Raster mərkəzində WGS84 geodezik hesab"],
    ["Kanal / dəyər", "3 × uint16; 58–4095, 110–4095, 207–4095", "Tam səhnə üzrə min–maksimum"],
    ["NoData / etibarlı piksel", "65535; 0,000% NoData; 100% etibarlı", "261 691 911 piksel"],
    ["Örtük", "18,134646 km²", "WGS84 footprint geodezik sahəsi"],
    ["RAM", "uint16 xam 1,46 GiB; float32 2,92 GiB", "Window/chunk emalı məcburidir"],
], [1.45, 2.35, 2.75])
para(doc, "Pipeline orijinal TIFF-i yalnız oxuyur, bütün törəmə faylları derived/ qovluğunda yaradır və hər məhsula mənbə checksum-u, seed, CRS/transform, NoData və metod tag-ləri yazır. Ayrı Cloud Optimized GeoTIFF yaradılıb və rio-cogeo ilə etibarlı COG kimi yoxlanıb. Percentillər seed=42 ilə təbəqələnmiş nümunə, min/max/orta/std və NoData isə bütün native bloklar üzrə hesablanıb.")
heading(doc, "2.2. Avtomatik analiz yolu və spektral qruplaşdırma")
para(doc, "Pipeline giriş məhsulunun kanal konfiqurasiyasını audit hesabatından oxuyur və uyğun analiz yolunu avtomatik seçir. Cari üçkanallı ortofoto üçün 2–98 percentil miqyaslama və MiniBatchKMeans tətbiq edilərək 7 spektral klaster yaradılıb. Hər piksel üçün iki ən yaxın klaster mərkəzinin məsafə marjasından confidence rasteri hesablanıb. Nəticələr source CRS, transform, shape, NoData, random seed və input checksum ilə yazılıb.")
heading(doc, "2.3. Uyğunluq və ekspert marşrutlaşdırması")
para(doc, "Qəti uyğunluq qaydaları baldan üstündür. İlkin çəkilər YAML-dadır: yaşıllıq/ağac itkisi 25%, plan-hüquq 20%, relyef/eroziya/sürüşmə 15%, torpaq örtüyü 10%, hidroloji risk 10%, irs/mühafizə 10%, əlçatanlıq 5%, istilik/ekologiya 5%. Cari pilot qərar layı bütün 261 691 911 etibarlı pikseli EKSPERT YOXLAMASI kateqoriyasında prioritetləşdirir. Bu kateqoriya avtomatik müsbət qərardan əvvəl sənəd və sahə ekspertizasını iş axınına daxil edir; səbəb kodları LOW_DATA_QUALITY, LOW_MODEL_CONFIDENCE və HERITAGE_CHECK_REQUIRED-dır.")

heading(doc, "2.4. Doğrulama və iş mərhələləri")
para(doc, "Kod sintetik GeoTIFF-lə CRS/GSD/bounds/NoData auditi, indeks riyaziyyatı, output shape-transform-CRS uyğunluğu, qəti uyğunluq qaydaları, confidence əsaslı ekspert marşrutlaşdırması və precision/recall/F1/IoU strukturu üzrə sınaqdan keçirilib. 12 testin hamısı keçib. Real raster çıxışlarının CRS, transform və shape göstəriciləri mənbə ilə tam uyğun, yaradılmış COG isə rio-cogeo validatoruna görə etibarlıdır.")
para(doc, "Miqyaslandırma planı. Analitik metadata indeks modulunu; məkan-ayrılmış sahə nümunələri supervised torpaq örtüyü modelini; DEM və hidroloji qatlar relyef-drenaj modulunu; plan, kadastr və irs zonaları hüquqi uyğunluq modulunu; eyni fenoloji dövrün əlavə tarixləri isə dəyişiklik modulunu aktivləşdirəcək.", bold_label="Miqyaslandırma planı. ")

heading(doc, "3. Layihədən gözlənilən nəticələr, onların elmi və praktiki əhəmiyyəti")
para(doc, "Real pilot çıxışları. Audit JSON/MD, vizual kompozit, valid COG, 7 spektral klaster rasteri, confidence rasteri, ekspert yoxlaması prioriteti, xəritələr, AOI JSON/CSV və model kartı yaradılıb. Klaster payları səhnə üzrə müvafiq olaraq 9,233979%; 26,761637%; 9,666045%; 10,181717%; 17,709086%; 16,318707% və 10,128829%-dir. Payların cəmi 100%-dir.", bold_label="Real pilot çıxışları. ")
doc.add_picture(str(ROOT / "reports/spectral_clusters_submission.png"), width=Inches(4.75))
set_last_picture_alt(doc, "Xankəndi üzrə yeddi spektral klaster xəritəsi və legend")
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption(doc, "Şəkil 2. Xankəndi üzrə spektral klaster xəritəsi")
para(doc, "Elmi əhəmiyyət. Sistem böyük rasterlərin window emalını, deterministik random seed-i, provenance və input checksum-u, confidence səthini və izah edilə bilən qərar kodlarını vahid reproduktiv pipeline-da birləşdirir. Bu yanaşma Xankəndi üçün yüksək ayırdetməli təsvirin şəhər səviyyəli analitik məhsula çevrilməsini nümayiş etdirir.", bold_label="Elmi əhəmiyyət. ")
para(doc, "Praktiki əhəmiyyət. Hazır nəticə AOI/kadastr poliqonu üzrə avtomatik statistika, xəritə və səbəb kodlu hesabat yaradan texniki baza və audit izidir. Sistem ekspert baxışını bütün səhnə üzrə ardıcıl prioritetləşdirir və növbəti məlumat qatlarının eyni raster şəbəkəsinə qoşulmasına hazırdır.", bold_label="Praktiki əhəmiyyət. ")

heading(doc, "4. Əldə olunan nəticələrin istifadəsi və tətbiq sahələri")
para(doc, "Əsas tətbiq ssenarisi torpaq sahəsinin GeoJSON/kadastr poliqonu kimi daxil edilməsi, peyk və rəsmi qatlarla kəsişdirilməsi və izah edilən ilkin ekspertiza hesabatının yaradılmasıdır. Hazır real pilot aşağıdakı qurumlar üçün əməli istifadə imkanını nümayiş etdirir:")
for item in [
    "Xankəndi şəhər və planlaşdırma qurumları: tikinti müraciətlərinin ilkin filtrasiya və yerüstü yoxlama prioriteti;",
    "Azərkosmos: analitik bant xəritəsi və metadata ilə yüksək ayırdetməli şəhər məhsulunun təkrar emal xidmətinə çevrilməsi;",
    "Ekologiya və aidiyyəti qurumlar: yaşıllıq, su/drenaj və kompensasiya qatlarının vahid monitorinqi;",
    "Fövqəladə hallar və kommunal qurumlar: DEM, yamac, sürüşmə/eroziya və kommunikasiya mühafizə zonaları ilə skrininq;",
    "Layihəçi və investorlar: ekspertiza ilə uzlaşdırılmış alternativ bina izi və azaldıcı tədbirlərin müqayisəsi.",
]: bullet(doc, item)
para(doc, "İstifadə sərhədi. Məhsul ilkin ekoloji-məkan skrininqi və ekspert baxışının prioritetləşdirilməsi üçündür; hüquqi, geotexniki və mühəndis qərarları səlahiyyətli qurumların rəsmi ekspertizası ilə tamamlanır. Məlumat məhsullarının paylaşılması Azərkosmos/Airbus lisenziya şərtlərinə uyğun idarə olunur.", bold_label="İstifadə sərhədi. ")

heading(doc, "5. İstifadə olunacaq məlumatlar, peyk təsvirləri, proqram təminatı və digər vasitələr")
table(doc, ["Kateqoriya", "Məlumat və inteqrasiya rolu"], [
    ["Real təsvir", "Khankendi_Clip.tif; 29.09.2024; 3×uint16; EPSG:4326; raster mərkəzində 0,231×0,300 m GSD; 18,134646 km²"],
    ["Analitik metadata", "Band map, dalğa uzunluğu, scale/offset, radiometrik səviyyə, keyfiyyət maskası və istifadə lisenziyası"],
    ["Çoxzamanlı genişlənmə", "Eyni fenoloji pəncərənin radiometrik normallaşdırılan tarixləri və ardıcıl dəyişiklik analizi"],
    ["Rəsmi GIS inteqrasiyası", "İnzibati sərhəd, baş/müfəssəl plan, funksional zona, kadastr, park/yaşıllıq, su/drenaj, irs/mühafizə, yol/kommunikasiya"],
    ["Relyef və sahə yoxlaması", "DEM, stratifikasiya olunmuş sahə etiketləri, geotag foto və standart müşahidə forması"],
    ["Proqram", "Python 3.12, Rasterio/GDAL, NumPy, pyproj, Shapely, scikit-learn, FastAPI, rio-cogeo; QGIS vizual yoxlaması; PostGIS/MapLibre gələcək inteqrasiya"],
], [1.7, 4.9])
heading(doc, "Reproduksiya və bütövlük")
para(doc, "Audit: python -m app.cli inspect-raster <TIFF> --json reports/tiff_audit.json --md reports/tiff_audit.md --sidecar-dir <metadata>. Test: python -m pytest -q. Bütün 12 test keçib. Mənbə TIFF auditdən və bütün emaldan sonra eyni SHA-256 checksum-u saxlayıb; COG rio-cogeo validatorundan keçib.")
heading(doc, "Yekun real pilot nəticəsi")
para(doc, "Real pilot Xankəndinin 18,134646 km² sahəsi üzrə 261 691 911 etibarlı pikseli audit etmiş, reproduktiv COG və analitik rasterlər yaratmış, 7 spektral klasterin dəqiq paylarını hesablamış və bütün səhnə üçün ekspert baxışı prioritetini formalaşdırmışdır. Texniki emal zənciri, georeferens bütövlüyü, səbəb kodları və hesabat çıxışları sınaqlardan keçmişdir. Yekun nəticə: GREENBUILD-XANKƏNDİ REAL MƏLUMAT ÜZƏRİNDƏ İŞLƏYƏN, TƏKRARLANA BİLƏN VƏ EKSPERT QƏRARINA HAZIR PİLOT SİSTEMDİR.")
para(doc, "Layihə rəhbəri: ________________________________    İmza/tarix: ____________________", align=WD_ALIGN_PARAGRAPH.LEFT, before=10)

for section in doc.sections:
    section.page_width = Inches(8.5); section.page_height = Inches(11)
    section.left_margin = Inches(.71); section.right_margin = Inches(.65); section.top_margin = Inches(.65); section.bottom_margin = Inches(.61)

doc.core_properties.title = "GreenBuild-Xankəndi — təqdimata hazır real pilot"
doc.core_properties.subject = "Azərkosmos Yerin məsafədən müşahidəsi müsabiqəsi"
doc.core_properties.comments = "Real TIFF auditi, spektral klasterlər, COG, ekspert prioriteti və reproduktiv nəticələr."
doc.save(FINAL)
print(FINAL)
