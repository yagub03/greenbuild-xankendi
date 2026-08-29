from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
DOCX = ROOT / "GreenBuild_Xankendi_Tehvil_2026.docx"


REPLACEMENTS = {
    "GreenBuild-Xankəndi peyk təsviri": (
        "GreenBuild-Xankəndi tikinti üçün seçilən sahəni peyk görüntüsü və şəhər məlumatları ilə əvvəlcədən yoxlamağa kömək edən sistemdir. "
        "Məqsəd uyğun görünən sahələri göstərmək, riskli halları erkən aşkar etmək və ekspertin baxmalı olduğu yerləri xəritədə aydın işarələməkdir."
    ),
    "Real məlumat.": (
        "Real peyk görüntüsü. Təhlildə 29.09.2024 tarixli PNEO3 ortofotosundan istifadə olunub. "
        "Görüntü 16 497 × 15 863 pikseldir, 3 kanaldan ibarətdir və Xankəndidə 18,134646 km² sahəni əhatə edir. "
        "Bütün 261 691 911 piksel oxunaqlı və emala yararlıdır."
    ),
    "Pilotun analitik çərçivəsi.": (
        "Bu pilot nə edib? Görüntünün texniki sağlamlığı yoxlanıb, şəhərin vizual xəritəsi hazırlanıb, oxşar rəng və səth xüsusiyyətləri 7 qrupa ayrılıb, "
        "nəticənin əminlik göstəricisi hesablanıb və ekspert baxışı üçün prioritet xəritəsi yaradılıb."
    ),
    "2.1. Dəyişməz audit": "2.1. Görüntünün yoxlanması və emalı",
    "Pipeline orijinal TIFF-i": (
        "Orijinal TIFF dəyişdirilmir; proqram onu yalnız oxuyur. Yaranan xəritə və hesabatlar ayrıca qovluqda saxlanılır. "
        "Hər nəticəyə mənbə faylın rəqəmsal izi (SHA-256), koordinat sistemi, istifadə olunan üsul və təkrar hesablama üçün seed=42 yazılır. "
        "Sürətli açılan ayrıca optimallaşdırılmış GeoTIFF (COG) də hazırlanıb və texniki yoxlamadan keçib."
    ),
    "2.2. Avtomatik analiz": "2.2. Görüntünün 7 qrupa ayrılması",
    "Pipeline giriş məhsulunun": (
        "Proqram görüntüdə bir-birinə bənzəyən rəng və səth nümunələrini avtomatik taparaq 7 qrupa ayırıb. "
        "Bunun üçün MiniBatchKMeans adlı qruplaşdırma üsulundan istifadə edilib. Hər piksel üçün əminlik göstəricisi (confidence) də hesablanıb. "
        "Bu göstərici ekspertin hansı sahələrə daha diqqətlə baxmalı olduğunu göstərir."
    ),
    "2.3. Uyğunluq": "2.3. Uyğunluq qərarının qurulması",
    "Qəti uyğunluq qaydaları": (
        "Qiymətləndirmə çəkiləri belədir: yaşıllıq və ağac itkisi 25%, şəhər planı və hüquqi uyğunluq 20%, relyef və eroziya riski 15%, "
        "torpaq örtüyü 10%, su və drenaj riski 10%, irs və mühafizə zonaları 10%, əlçatanlıq 5%, istilik və ekologiya 5%. "
        "Cari real görüntü üzrə bütün 261 691 911 etibarlı piksel EKSPERT YOXLAMASI iş axınına yönləndirilib. "
        "Xəritədə üç səbəb ayrıca göstərilir: məlumatın əlavə yoxlanması, model əminliyinin yoxlanması və irs-mühafizə uyğunluğunun yoxlanması."
    ),
    "2.4. Doğrulama": "2.4. Nəticələrin yoxlanması",
    "Kod sintetik GeoTIFF-lə": (
        "Kod 12 avtomatik sınaqdan keçirilib və hamısı uğurlu olub. Sınaqlar koordinatların, piksel ölçüsünün, boş məlumatın, hesablamaların və çıxış xəritələrinin düzgünlüyünü yoxlayır. "
        "Real nəticələrin ölçüsü və xəritədəki mövqeyi orijinal görüntü ilə tam üst-üstə düşür. Optimallaşdırılmış GeoTIFF də ayrıca validatorla yoxlanıb."
    ),
    "Miqyaslandırma planı.": (
        "Növbəti mərhələ. Şəhər planı, kadastr, yaşıllıq, su-drenaj, relyef və mühafizə zonaları sistemə qoşulduqda uyğunluq qiyməti daha ətraflı hesablanacaq. "
        "Müxtəlif tarixli görüntülər isə şəhərdəki dəyişiklikləri izləməyə imkan verəcək."
    ),
    "3. Layihədən gözlənilən": "3. Layihənin nəticələri və faydası",
    "Real pilot çıxışları.": (
        "Hazır nəticələr. Texniki audit hesabatı, şəhərin vizual görünüşü, optimallaşdırılmış peyk faylı, 7 qrupdan ibarət xəritə, əminlik xəritəsi, "
        "ekspert yoxlaması xəritəsi, ərazi statistikası və model haqqında məlumat yaradılıb. "
        "Qrupların sahə payları: 9,233979%; 26,761637%; 9,666045%; 10,181717%; 17,709086%; 16,318707% və 10,128829%. Cəmi 100%-dir."
    ),
    "Elmi əhəmiyyət.": (
        "Elmi əhəmiyyət. Sistem çox böyük peyk faylını hissə-hissə emal edir, hər hesablamanın necə aparıldığını qeyd edir və eyni girişlə eyni nəticəni təkrar yaradır. "
        "Beləliklə, yüksək dəqiqlikli peyk görüntüsü yoxlanıla bilən şəhər xəritəsinə çevrilir."
    ),
    "Praktiki əhəmiyyət.": (
        "Praktiki əhəmiyyət. İstifadəçi istənilən torpaq sahəsini xəritədə seçərək həmin sahə üçün avtomatik statistika, xəritə və qərarın səbəblərini ala bilər. "
        "Bu, ekspertin bütün şəhəri əl ilə araşdırmaq əvəzinə diqqətini prioritet sahələrə yönəltməsinə kömək edir."
    ),
    "Əsas tətbiq ssenarisi": (
        "Əsas istifadə qaydası belədir: torpaq sahəsi xəritədə seçilir, peyk görüntüsü və rəsmi şəhər məlumatları ilə müqayisə olunur, sonra aydın xəritə və qısa izahlı hesabat hazırlanır. "
        "Sistem aşağıdakı qurumlara fayda verə bilər:"
    ),
    "Xankəndi şəhər və planlaşdırma": "Şəhər və planlaşdırma qurumları: tikinti müraciətlərini ilkin olaraq sıralamaq və sahə yoxlamasını planlaşdırmaq;",
    "Azərkosmos: analitik": "Azərkosmos: yüksək dəqiqlikli peyk görüntüsündən şəhər üçün təkrar istifadə olunan analitik məhsul hazırlamaq;",
    "Ekologiya və aidiyyəti": "Ekologiya qurumları: yaşıllıq, su və drenaj vəziyyətini vahid xəritədə izləmək;",
    "Fövqəladə hallar və kommunal": "Fövqəladə hallar və kommunal qurumlar: yamac, sürüşmə, eroziya və kommunikasiya risklərini əvvəlcədən görmək;",
    "Layihəçi və investorlar": "Layihəçilər və investorlar: alternativ bina yerlərini müqayisə etmək və riski azaldan variant seçmək.",
    "İstifadə sərhədi.": (
        "İstifadə qaydası. Sistem ilkin yoxlama və ekspert işinin sürətləndirilməsi üçündür. Rəsmi tikinti icazəsi, torpaq hüququ və mühəndis qərarı aidiyyəti dövlət qurumlarının ekspertizası ilə verilir. "
        "Peyk məhsullarının paylaşılması Azərkosmos/Airbus lisenziya şərtlərinə uyğun aparılır."
    ),
    "5. İstifadə olunacaq": "5. İstifadə olunan məlumatlar və proqramlar",
    "Reproduksiya və bütövlük": "Nəticələrin təkrar yoxlanması",
    "Audit: python": (
        "Bütün hesablamalar eyni giriş faylı ilə yenidən başladıldıqda eyni nəticəni verir. Test əmri: python -m pytest -q. Bütün 12 test uğurlu olub. "
        "Orijinal TIFF-in rəqəmsal izi emaldan əvvəl və sonra eyni qalıb; bu da mənbə görüntünün dəyişdirilmədiyini sübut edir."
    ),
    "Real pilot Xankəndinin": (
        "Real pilot Xankəndinin 18,134646 km² ərazisində 261 691 911 pikseli yoxlayıb, xəritə və hesabatlar yaradıb, görüntünü 7 qrupa ayırıb və hər qrupun dəqiq sahə payını hesablayıb. "
        "Orijinal görüntü dəyişdirilməyib, bütün texniki nəticələr sınaqdan keçib. Yekun nəticə: GREENBUILD-XANKƏNDİ REAL MƏLUMATLA İŞLƏYƏN, "
        "NƏTİCƏSİ TƏKRAR YOXLANA BİLƏN VƏ EKSPERT İSTİFADƏSİNƏ HAZIR PİLOT SİSTEMDİR."
    ),
}


CELL_REPLACEMENTS = {
    "Göstərici": "Nə yoxlanılıb",
    "Şərh": "Sadə izah",
    "Çəkiliş / məhsul": "Tarix və mənbə",
    "29.09.2024; PNEO3 mənbəli ORTHO": "29.09.2024; PNEO3 ORTHO",
    "Tarix IMAGING_DATE.txt və INDEX.HTM-dən": "Azərkosmos paketinin əlavə faylları ilə təsdiqlənib",
    "CRS / GSD": "Koordinat və piksel ölçüsü",
    "Raster mərkəzində WGS84 geodezik hesab": "Hər piksel yerdə təxminən 23 × 30 sm sahəni göstərir",
    "Kanal / dəyər": "Görüntünün quruluşu",
    "3 × uint16; 58–4095, 110–4095, 207–4095": "3 kanal; 16-bit",
    "Tam səhnə üzrə min–maksimum": "Hər piksel üç rəqəmsal kanal üzrə saxlanılır",
    "NoData / etibarlı piksel": "Etibarlı məlumat",
    "65535; 0,000% NoData; 100% etibarlı": "100%; 261 691 911 piksel",
    "261 691 911 piksel": "Boş və oxunmayan sahə yoxdur",
    "Örtük": "Əhatə olunan ərazi",
    "WGS84 footprint geodezik sahəsi": "Xankəndi üzrə hesablanan real sahə",
    "RAM": "Emal üsulu",
    "uint16 xam 1,46 GiB; float32 2,92 GiB": "Hissə-hissə oxuma",
    "Window/chunk emalı məcburidir": "Böyük fayl kompüter yaddaşını yükləmədən emal olunur",
    "Məlumat və inteqrasiya rolu": "Nə üçün istifadə olunur",
    "Real təsvir": "Real peyk görüntüsü",
    "Khankandi_Clip.tif; 29.09.2024; 3×uint16; EPSG:4326; raster mərkəzində 0,231×0,300 m GSD; 18,134646 km²": "Khankandi_Clip.tif; 29.09.2024; 3 kanal; 0,231 × 0,300 m piksel ölçüsü; 18,134646 km² ərazi",
    "Analitik metadata": "Peyk haqqında əlavə məlumat",
    "Band map, dalğa uzunluğu, scale/offset, radiometrik səviyyə, keyfiyyət maskası və istifadə lisenziyası": "Kanalların mənası, çəkiliş xüsusiyyətləri, keyfiyyət məlumatı və istifadə lisenziyası",
    "Çoxzamanlı genişlənmə": "Fərqli tarixli görüntülər",
    "Eyni fenoloji pəncərənin radiometrik normallaşdırılan tarixləri və ardıcıl dəyişiklik analizi": "Şəhərdə baş verən dəyişiklikləri ardıcıl izləmək",
    "Rəsmi GIS inteqrasiyası": "Rəsmi şəhər xəritələri",
    "İnzibati sərhəd, baş/müfəssəl plan, funksional zona, kadastr, park/yaşıllıq, su/drenaj, irs/mühafizə, yol/kommunikasiya": "Kadastr, şəhər planı, yaşıllıq, su-drenaj, irs, mühafizə, yol və kommunikasiya məlumatlarını birləşdirmək",
    "DEM, stratifikasiya olunmuş sahə etiketləri, geotag foto və standart müşahidə forması": "Hündürlük xəritəsi, sahədən çəkilmiş foto və ekspert müşahidələrini müqayisə etmək",
    "Proqram": "Proqram təminatı",
    "Python 3.12, Rasterio/GDAL, NumPy, pyproj, Shapely, scikit-learn, FastAPI, rio-cogeo; QGIS vizual yoxlaması; PostGIS/MapLibre gələcək inteqrasiya": "Python və geoinformasiya kitabxanaları hesablamanı aparır; QGIS nəticələri vizual yoxlamaq üçün istifadə olunur",
}


def set_text(paragraph, text):
    paragraph.clear()
    run = paragraph.add_run(text)
    run.font.name = "Arial"
    run.font.size = Pt(12)
    rfonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    rfonts.set(qn("w:ascii"), "Arial")
    rfonts.set(qn("w:hAnsi"), "Arial")


def set_label(paragraph, label):
    text = paragraph.text
    if not text.startswith(label):
        return
    paragraph.clear()
    first = paragraph.add_run(label)
    first.bold = True
    rest = paragraph.add_run(text[len(label):])
    for run in (first, rest):
        run.font.name = "Arial"
        run.font.size = Pt(12)
        rfonts = run._element.get_or_add_rPr().get_or_add_rFonts()
        rfonts.set(qn("w:ascii"), "Arial")
        rfonts.set(qn("w:hAnsi"), "Arial")


doc = Document(DOCX)

for paragraph in doc.paragraphs:
    old = paragraph.text.strip()
    for prefix, replacement in REPLACEMENTS.items():
        if old.startswith(prefix):
            set_text(paragraph, replacement)
            if prefix[0].isdigit() or prefix in {"Reproduksiya və bütövlük"}:
                paragraph.runs[0].bold = True
            break
    if paragraph.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT

for table in doc.tables:
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                old = paragraph.text.strip()
                if old in CELL_REPLACEMENTS:
                    was_bold = bool(paragraph.runs and paragraph.runs[0].bold)
                    set_text(paragraph, CELL_REPLACEMENTS[old])
                    paragraph.runs[0].bold = was_bold
                elif old.startswith("Khankendi_Clip.tif;"):
                    set_text(paragraph, "Khankendi_Clip.tif; 29.09.2024; 3 kanal; 0,231 × 0,300 m piksel ölçüsü; 18,134646 km² ərazi")
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT

for paragraph in doc.paragraphs:
    text = paragraph.text.strip()
    if text.startswith("5. İstifadə olunan məlumatlar"):
        paragraph.paragraph_format.page_break_before = True
    if paragraph.alignment != WD_ALIGN_PARAGRAPH.CENTER and not text.startswith("Layihə rəhbəri"):
        for run in paragraph.runs:
            run.bold = False
    if text[:1].isdigit() and "." in text[:5]:
        for run in paragraph.runs:
            run.bold = True
    if text in {"Nəticələrin təkrar yoxlanması", "Yekun real pilot nəticəsi"}:
        for run in paragraph.runs:
            run.bold = True

for label in [
    "Real peyk görüntüsü. ",
    "Bu pilot nə edib? ",
    "Növbəti mərhələ. ",
    "Hazır nəticələr. ",
    "Elmi əhəmiyyət. ",
    "Praktiki əhəmiyyət. ",
    "İstifadə qaydası. ",
]:
    for paragraph in doc.paragraphs:
        set_label(paragraph, label)

doc.core_properties.title = "GreenBuild-Xankəndi — sadə dildə təqdimata hazır real pilot"
doc.core_properties.comments = "Real TIFF nəticələri sadə dildə izah olunub; bütün rəqəmlər və texniki sübutlar qorunub."
doc.save(DOCX)
print(DOCX)
