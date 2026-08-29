# Metodun izahı

## Sadə dildə

GreenBuild-Xankəndi əvvəlcə peyk faylının sağlam və xəritədə düzgün yerdə olub-olmadığını yoxlayır. Sonra görüntüdə oxşar görünən hissələri qruplaşdırır, nəticənin nə qədər aydın olduğunu hesablayır və ekspertin baxmalı olduğu sahələri göstərir. Məqsəd tikinti icazəsini avtomatik vermək deyil, ilkin araşdırmanı sürətləndirmək və qərarı sübutlarla dəstəkləməkdir.

## 1. Mənbənin dəyişməz auditi

- Faylın SHA-256 rəqəmsal izi hesablanır.
- Ölçü, kanal sayı, məlumat tipi, koordinat sistemi və sərhədlər oxunur.
- Pikselin yerdəki ölçüsü rasterin mərkəzində WGS84 geodeziyası ilə hesablanır.
- Raster künclərindən WGS84 geodezik sahə və perimetr hesablanır.
- Hər kanal üçün min, maksimum, orta, standart sapma və percentillər çıxarılır.
- NoData və etibarlı piksel sayı bütün bloklar üzrə hesablanır.

## 2. Böyük faylın təhlükəsiz emalı

Raster tam şəkildə operativ yaddaşa yüklənmir. Kod GeoTIFF-in öz bloklarını ardıcıl oxuyur. Bu üsul 1 GB-dan böyük fayllarda yaddaş daşmasının qarşısını alır və eyni hesablamanı daha zəif kompüterdə də aparmağa imkan verir.

## 3. Bantlara sübut qapısı

NDVI və oxşar indekslər kanal adlarına əsaslanır. Sistem TIFF metadata-sında və ya istifadəçinin verdiyi təsdiqlənmiş `band_map` faylında qırmızı/NIR uyğunluğu olmadan indeks hesablamır. Bu qayda vizual görünüşə əsaslanan yanlış bant təxmininin qarşısını alır.

## 4. Spektral qruplaşdırma

Cari real TIFF üçün 2-98 percentil miqyaslama tətbiq olunur. `MiniBatchKMeans` alqoritmi seed=42 ilə görüntünü 7 spektral qrupa ayırır. Qruplar torpaq örtüyünün rəsmi sinifləri deyil; onlar görüntüdə bir-birinə bənzəyən rəqəmsal nümunələri göstərir.

## 5. Əminlik göstəricisi

Hər pikselin ən yaxın iki qrup mərkəzinə məsafəsi müqayisə edilir. Fərq böyükdürsə qrup seçimi daha aydındır; fərq kiçikdirsə sahə ekspert baxışı üçün daha yüksək prioritet alır.

## 6. Uyğunluq məntiqi

Qiymətləndirmə çəkiləri `configs/xankendi.yaml` faylındadır. Hüquqi istisna, sıx ağac örtüyü və su kimi qəti qaydalar yekun baldan üstün tutulur. Rəsmi şəhər qatları tamamlanana qədər sistem təhlükəsiz şəkildə `EKSPERT YOXLAMASI` qərarı verir.

## 7. Yoxlama və təkrarlanma

Hər çıxış mənbənin SHA-256 izini, koordinat sistemini, transformu, NoData qiymətini, istifadə olunan üsulu və random seed-i saxlayır. Referens raster olduqda `validate` əmri grid uyğunluğunu yoxlayır və precision, recall, F1, IoU ilə confusion matrix hesablayır.
