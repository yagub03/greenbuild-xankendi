# GreenBuild-Xankəndi

GreenBuild-Xankəndi peyk görüntüsü və rəsmi şəhər məlumatları əsasında tikinti üçün seçilən sahənin ilkin yoxlanmasına kömək edən açıq və təkrarlana bilən analiz sistemidir. Sistem xəritə, statistika və qərarın səbəblərini hazırlayır; yekun hüquqi və mühəndis qərarı isə səlahiyyətli ekspertlər tərəfindən verilir.

## Hansı fayl əsasdır?

- Təhvil ediləcək əsas sənədlər: `submission/GreenBuild_Xankendi_Tehvil_2026.docx` və onun eyni görünüşlü PDF versiyası.
- İşlək mənbə kodu: `app/`, `greenbuild_xankendi/`, `configs/`, `scripts/` və `tests/` qovluqları.
- Real nəticələrin yığcam çıxışları: `reports/` qovluğu.
- Orijinal peyk TIFF-i və böyük törəmə rasterlər paylaşma paketinə daxil edilmir; istifadəçi onları öz kompüterində saxlayıb pipeline-a fayl yolu verir.

## Layihə nə edir?

1. GeoTIFF faylının ölçüsünü, koordinat sistemini, piksel ölçüsünü, boş sahələrini və rəqəmsal izini yoxlayır.
2. Orijinal TIFF-i dəyişdirmədən böyük görüntünü hissə-hissə emal edir.
3. Bantların mənası rəsmi metadata ilə sübut olunanda uyğun spektral indeksləri hesablayır.
4. Cari üçkanallı görüntüdə oxşar rəng və səth nümunələrini 7 spektral qrupa ayırır.
5. Hər piksel üçün əminlik göstəricisi yaradır və ekspert baxışı tələb edən sahələri göstərir.
6. Seçilən ərazi üzrə JSON/CSV statistika, xəritə və audit hesabatı hazırlayır.

## Real pilotun təsdiqlənmiş nəticələri

| Göstərici | Real nəticə |
|---|---|
| Mənbə | `Khankendi_Clip.tif`, PNEO3 ORTHO, 29.09.2024 |
| Ölçü | 16 497 × 15 863 piksel, 3 kanal, 16-bit |
| Koordinat sistemi | EPSG:4326 |
| Yerdə piksel ölçüsü | təxminən 0,231 × 0,300 m |
| Geodezik sahə | 18,134646 km² |
| Etibarlı piksel | 261 691 911; 100% |
| Fayl SHA-256 | `056129923dad05900fd3d60fba52f0804c37cdaddf6dc44812161b029ddd7670` |
| Analiz | 7 spektral qrup və əminlik rasteri |
| Test | 12/12 avtomatik test uğurlu |

Qrup payları müvafiq olaraq 9,233979%; 26,761637%; 9,666045%; 10,181717%; 17,709086%; 16,318707% və 10,128829%-dir. Cəmi 100%-dir.

## Niyə NDVI nəticəsi göstərilmir?

NDVI üçün qırmızı və yaxın infraqırmızı kanalların hansı bant nömrələrinə uyğun olduğu rəsmi şəkildə bilinməlidir. Cari TIFF üç kanal saxlayır, lakin kanal adlarını və dalğa uzunluqlarını öz daxilində göstərmir. Sistem buna görə rəqəm uydurmur. Təsdiqlənmiş bant xəritəsi əldə ediləndə `--band-map` seçimi ilə NDVI təhlükəsiz şəkildə hesablana bilər.

## Quraşdırma

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\scripts\run_checks.ps1
```

Alternativ olaraq mövcud `requirements.txt` faylından istifadə etmək olar:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Real pipeline-ın başladılması

Hazır nümunə skripti iki yol qəbul edir: TIFF faylı və onun əlavə metadata qovluğu.

```powershell
.\scripts\run_pipeline.example.ps1 `
  -TiffPath "C:\path\Khankendi_Clip.tif" `
  -MetadataDirectory "C:\path\Khankendi"
```

Əsas əmrlər:

```powershell
$tiff = "C:\path\Khankendi_Clip.tif"
$meta = "C:\path\Khankendi"

.\.venv\Scripts\python.exe -m app.cli inspect-raster $tiff --json reports/tiff_audit.json --md reports/tiff_audit.md --sidecar-dir $meta
.\.venv\Scripts\python.exe -m app.cli make-preview $tiff --audit reports/tiff_audit.json --out derived/band_1_2_3_preview.png
.\.venv\Scripts\python.exe -m app.cli build-cog $tiff --out derived/Khankendi_Clip.cog.tif
.\.venv\Scripts\python.exe -m app.cli compute-indices $tiff --audit reports/tiff_audit.json --out-dir derived/indices
.\.venv\Scripts\python.exe -m app.cli classify-clusters $tiff --audit reports/tiff_audit.json --out-dir derived/classification
.\.venv\Scripts\python.exe -m app.cli score-suitability $tiff --audit reports/tiff_audit.json --confidence derived/classification/cluster_confidence.tif --out-dir derived/suitability
.\.venv\Scripts\python.exe -m app.cli analyze-aoi derived/classification/spectral_clusters.tif --audit reports/tiff_audit.json --kind clusters --json reports/aoi_cluster_statistics.json --csv reports/aoi_cluster_statistics.csv
.\.venv\Scripts\python.exe -m app.cli generate-report --audit reports/tiff_audit.json --clusters derived/classification/spectral_clusters.tif --decisions derived/suitability/suitability_decision.tif
```

Təsdiqlənmiş bant xəritəsi olduqda nümunə:

```powershell
.\.venv\Scripts\python.exe -m app.cli compute-indices $tiff --audit reports/tiff_audit.json --band-map '{"red":3,"nir":4}' --out-dir derived/indices
```

Bu nümunədəki bant nömrələri yalnız formatı göstərir; real məlumat üçün rəsmi bant sənədi ilə əvəz edilməlidir.

## Əmrlərin sadə izahı

| Əmr | Nəticə |
|---|---|
| `inspect-raster` | TIFF-in tam texniki auditini və SHA-256 izini yaradır |
| `make-preview` | Oxunaqlı vizual baxış şəkli hazırlayır |
| `build-cog` | Xəritədə sürətli açılan optimallaşdırılmış GeoTIFF yaradır |
| `compute-indices` | Yalnız təsdiqlənmiş bant xəritəsinə uyğun indeksləri hesablayır |
| `classify-clusters` | Görüntünü 7 statistik spektral qrupa ayırır |
| `score-suitability` | Uyğunluq qərarı və səbəb kodları yaradır |
| `analyze-aoi` | Seçilən ərazi üzrə JSON/CSV statistika çıxarır |
| `validate` | Referens və proqnoz rasterlərini müqayisə edib precision, recall, F1 və IoU hesablayır |
| `generate-report` | Xəritələri və insan üçün oxunaqlı hesabat çıxışlarını yaradır |

## Qovluq quruluşu

```text
app/
  raster/       TIFF auditi və vizual baxış
  features/     bant yoxlamalı spektral indekslər
  models/       7 qruplu spektral analiz
  suitability/  uyğunluq qərarı və səbəb kodları
  validation/   referenslə müqayisə metrikləri
  reporting/    xəritə, JSON və CSV çıxışları
  webmap/       COG yaradılması
  api/          FastAPI health endpoint
configs/        çəkilər və qaydalar
docs/           metod, nəticələr və termin izahları
scripts/        yoxlama və pipeline skriptləri
tests/          avtomatik testlər
submission/     yekun 5 səhifəlik DOCX və PDF təqdimat
```

`greenbuild_xankendi/` qovluğu starter paketinin əvvəlki API-si ilə uyğunluq üçün saxlanılır. Yeni CLI və real pipeline `app/` paketindədir.

## API-nin başladılması

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api.main:app --reload
```

Yoxlama ünvanı: `http://127.0.0.1:8000/health`

## Əlavə sənədlər

- [Metodun sadə və texniki izahı](docs/METHOD.md)
- [Real pilot nəticələri](docs/RESULTS.md)
- [Terminlərin sadə izahı](docs/TERMS.md)

## Məlumat təhlükəsizliyi

Orijinal və piksel səviyyəli peyk məhsullarının paylaşılması Azərkosmos/Airbus lisenziyasına tabedir. Paylaşılacaq kod paketinə TIFF, COG, preview və raster xəritələri daxil edilmir. İstifadəçi öz məlumat yolunu nümunə skriptə parametr kimi verir və bütün nəticələr lokal kompüterdə yaradılır.
