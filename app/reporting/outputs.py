import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom

PALETTES = {"clusters": [(0,0,0),(50,95,160),(80,160,90),(210,180,80),(165,90,70),(95,75,140),(70,170,175),(210,100,150)], "decisions": [(0,0,0),(190,45,45),(240,170,50),(45,150,80),(80,110,190)]}


def save_map_png(src, dst, palette, max_size=1800):
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(src) as ds:
        scale = min(max_size / ds.width, max_size / ds.height, 1.0)
        arr = ds.read(1, out_shape=(max(1, round(ds.height * scale)), max(1, round(ds.width * scale))), resampling=Resampling.nearest)
    colours = np.asarray(PALETTES[palette], dtype=np.uint8); arr = np.clip(arr, 0, len(colours) - 1)
    map_image = Image.fromarray(colours[arr], "RGB")
    legend_width = 390
    canvas = Image.new("RGB", (map_image.width + legend_width, map_image.height + 90), "white")
    canvas.paste(map_image, (0, 90))
    draw = ImageDraw.Draw(canvas)
    try:
        title_font = ImageFont.truetype("arialbd.ttf", 30)
        body_font = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        title_font = body_font = ImageFont.load_default()
    title = "Spektral klaster xəritəsi" if palette == "clusters" else "Tikinti uyğunluğu - skrininq qərarı"
    draw.text((24, 25), title, fill=(25, 50, 45), font=title_font)
    names = ([f"Spektral klaster {i}" for i in range(1, 8)] if palette == "clusters" else ["NoData", "UYĞUN DEYİL", "ŞƏRTİ UYĞUN", "UYĞUN", "EKSPERT YOXLAMASI"])
    start = 135
    for i, name in enumerate(names, start=1 if palette == "clusters" else 0):
        y = start + (i - (1 if palette == "clusters" else 0)) * 54
        draw.rectangle((map_image.width + 24, y, map_image.width + 58, y + 28), fill=tuple(colours[i]), outline=(60, 60, 60))
        draw.text((map_image.width + 72, y + 2), name, fill=(25, 25, 25), font=body_font)
    note_y = map_image.height + 20
    note = "MiniBatchKMeans, seed=42; 2-98 percentil miqyaslama." if palette == "clusters" else "İlkin ekspertiza prioriteti və səbəb kodları."
    draw.text((24, note_y), note, fill=(80, 80, 80), font=body_font)
    canvas.save(dst)
    return str(dst)


def raster_summary(src, out_json, out_csv, labels, pixel_area_m2, aoi_geojson=None):
    counts = {}
    geometries = None
    if aoi_geojson:
        geojson = json.loads(Path(aoi_geojson).read_text(encoding="utf-8"))
        if geojson.get("type") == "FeatureCollection": geometries = [f["geometry"] for f in geojson["features"]]
        elif geojson.get("type") == "Feature": geometries = [geojson["geometry"]]
        else: geometries = [geojson]
    with rasterio.open(src) as ds:
        if geometries and str(ds.crs) != "EPSG:4326": geometries = [transform_geom("EPSG:4326", ds.crs, g) for g in geometries]
        for _, window in ds.block_windows(1):
            data = ds.read(1, window=window)
            if geometries:
                inside = ~geometry_mask(geometries, out_shape=(window.height, window.width), transform=ds.window_transform(window), invert=False)
                data = data[inside]
            values, number = np.unique(data, return_counts=True)
            for value, count in zip(values, number):
                counts[int(value)] = counts.get(int(value), 0) + int(count)
    total_valid = sum(v for k, v in counts.items() if k != 0)
    rows = [{"value": value, "label": labels.get(value, f"CLASS_{value}"), "pixels": count, "percent_of_valid": (100 * count / total_valid if value and total_valid else 0), "area_m2_estimated": (count * pixel_area_m2 if pixel_area_m2 else None)} for value, count in sorted(counts.items())]
    result = {"source": str(src), "aoi_geojson": str(aoi_geojson) if aoi_geojson else None, "total_valid_pixels": total_valid, "pixel_area_m2_estimated": pixel_area_m2, "rows": rows}
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with Path(out_csv).open("w", newline="", encoding="utf-8-sig") as stream:
        fieldnames = ["value", "label", "pixels", "percent_of_valid", "area_m2_estimated"]
        writer = csv.DictWriter(stream, fieldnames=fieldnames); writer.writeheader(); writer.writerows(rows)
    return result
