from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import rasterio
from pyproj import CRS, Geod, Transformer


def sha256(path, chunk_size=8 * 1024 * 1024):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _bigtiff(path):
    with Path(path).open("rb") as stream:
        header = stream.read(4)
    if header in (b"II+\x00", b"MM\x00+"):
        return True
    if header in (b"II*\x00", b"MM\x00*"):
        return False
    return None


def _metric_gsd(ds):
    if not ds.crs:
        return {"x": None, "y": None, "method": None}, None
    crs = CRS.from_user_input(ds.crs)
    if crs.is_projected:
        factor = crs.axis_info[0].unit_conversion_factor or 1.0
        x, y = abs(ds.transform.a) * factor, abs(ds.transform.e) * factor
        return {"x": x, "y": y, "method": "projected CRS unit conversion"}, x * y
    cx, cy = ds.xy(ds.height // 2, ds.width // 2)
    geod = Geod(ellps="WGS84")
    _, _, x = geod.inv(cx, cy, cx + abs(ds.transform.a), cy)
    _, _, y = geod.inv(cx, cy, cx, cy + abs(ds.transform.e))
    return {"x": x, "y": y, "method": "WGS84 geodesic at raster centre"}, x * y


def _geodesic_footprint(ds):
    """Return exact WGS84 geodesic area/perimeter for the raster corner polygon."""
    if not ds.crs:
        return {"area_m2": None, "area_km2": None, "perimeter_m": None, "method": None}
    corners = [
        ds.transform @ (0, 0),
        ds.transform @ (ds.width, 0),
        ds.transform @ (ds.width, ds.height),
        ds.transform @ (0, ds.height),
    ]
    transformer = Transformer.from_crs(ds.crs, "EPSG:4326", always_xy=True)
    lon_lat = [transformer.transform(x, y) for x, y in corners]
    lons, lats = zip(*lon_lat)
    area, perimeter = Geod(ellps="WGS84").polygon_area_perimeter(lons, lats)
    area = abs(float(area))
    return {
        "area_m2": area,
        "area_km2": area / 1_000_000,
        "perimeter_m": float(perimeter),
        "method": "WGS84 geodesic polygon from raster corners",
    }


def _spatial_check(ds):
    if not ds.crs:
        return {"status": "unknown", "evidence": "Raster has no CRS."}
    tx = Transformer.from_crs(ds.crs, "EPSG:4326", always_xy=True)
    left, bottom = tx.transform(ds.bounds.left, ds.bounds.bottom)
    right, top = tx.transform(ds.bounds.right, ds.bounds.top)
    centre = (46.7528, 39.8153)
    inside = min(left, right) <= centre[0] <= max(left, right) and min(bottom, top) <= centre[1] <= max(bottom, top)
    return {"status": "consistent" if inside else "not_consistent", "test": "Xankəndi city-centre sanity point within WGS84 raster bounds", "test_point_lon_lat": centre, "wgs84_bounds": [left, bottom, right, top], "inside": inside}


def _sidecar_facts(folder):
    facts = {}
    if not folder:
        return facts
    folder = Path(folder)
    date_file = folder / "IMAGING_DATE.txt"
    if date_file.exists():
        import re
        match = re.search(r"\d{4}-\d{2}-\d{2}", date_file.read_text(encoding="utf-8", errors="replace"))
        if match:
            facts.update(acquisition_date=match.group(0), acquisition_date_source=date_file.name)
    index = folder / "INDEX.HTM"
    if index.exists():
        import re
        text = index.read_text(encoding="utf-8", errors="replace")
        patterns = {
            "map_name": r"Map Name</b></p></td>\s*<td><p[^>]*>([^<]+)",
            "geometric_processing": r"Geometric Processing Level</b></p></td>\s*<td><p[^>]*>([^<]+)",
            "radiometric_processing": r"Radiometric Processing Level</b></p></td>\s*<td><p[^>]*>([^<]+)",
            "producer": r"Dataset Producer Identification</p></td>\s*<td><p[^>]*>([^<]+)",
        }
        for key, pattern in patterns.items():
            match = re.search(pattern, text, re.I)
            if match:
                facts[key] = match.group(1).strip()
        facts["metadata_source"] = index.name
        facts["warning"] = "INDEX.HTM describes a 6-band parent DIMAP scene; the clipped TIFF itself contains 3 bands. Parent band semantics are not transferred to the clip."
    return facts


def audit_raster(path, sidecar_dir=None, sample_per_band=1_000_000):
    path = Path(path)
    report = {"audit_version": "1.0", "created_utc": datetime.now(timezone.utc).isoformat(), "file": {"name": path.name, "size_bytes": path.stat().st_size, "sha256": sha256(path)}, "sidecar_facts": _sidecar_facts(sidecar_dir)}
    with rasterio.open(path) as ds:
        gsd, pixel_area = _metric_gsd(ds)
        footprint = _geodesic_footprint(ds)
        structure = ds.tags(ns="IMAGE_STRUCTURE")
        report["raster"] = {
            "driver": ds.driver, "width": ds.width, "height": ds.height, "pixel_count": ds.width * ds.height,
            "band_count": ds.count, "dtypes": list(ds.dtypes), "crs": str(ds.crs) if ds.crs else None,
            "epsg": ds.crs.to_epsg() if ds.crs else None, "wkt": ds.crs.to_wkt() if ds.crs else None,
            "transform": list(ds.transform), "pixel_size_crs_units": [abs(ds.transform.a), abs(ds.transform.e)],
            "estimated_gsd_m": gsd, "estimated_pixel_area_m2": pixel_area, "bounds": list(ds.bounds),
            "footprint_geodesic": footprint,
            "tiled": bool(ds.profile.get("tiled")), "block_shapes": [list(v) for v in ds.block_shapes],
            "compression": ds.compression.value if ds.compression else structure.get("COMPRESSION"), "interleave": ds.profile.get("interleave"),
            "bigtiff": _bigtiff(path), "nodata": list(ds.nodatavals),
            "mask_flags": [[flag.name for flag in flags] for flags in ds.mask_flag_enums],
            "alpha_band": next((i + 1 for i, ci in enumerate(ds.colorinterp) if ci.name == "alpha"), None),
            "overviews": {str(i): ds.overviews(i) for i in ds.indexes}, "dataset_tags": ds.tags(), "image_structure_tags": structure,
        }
        report["spatial_consistency"] = _spatial_check(ds)
        raw_bytes = ds.width * ds.height * sum(np.dtype(dtype).itemsize for dtype in ds.dtypes)
        report["memory_processing"] = {"raw_all_bands_bytes": raw_bytes, "raw_all_bands_gib": raw_bytes / 1024**3, "float32_all_bands_gib": ds.width * ds.height * ds.count * 4 / 1024**3, "window_processing_required": True, "native_block_shapes": [list(v) for v in ds.block_shapes]}
        rng = np.random.default_rng(42)
        bands = []
        for bidx in ds.indexes:
            total = valid = nodata = zero = 0
            min_v, max_v, sum_v, sum_sq = math.inf, -math.inf, 0.0, 0.0
            samples = []
            per_block = max(1, sample_per_band // max(1, math.ceil(ds.width / ds.block_shapes[0][1]) * math.ceil(ds.height / ds.block_shapes[0][0])))
            for _, window in ds.block_windows(bidx):
                arr = ds.read(bidx, window=window, masked=True)
                data, mask = np.asarray(arr.data), np.ma.getmaskarray(arr)
                total += data.size; nodata += int(mask.sum())
                vals = data[~mask]
                if not vals.size:
                    continue
                valid += vals.size; zero += int(np.count_nonzero(vals == 0))
                min_v, max_v = min(min_v, float(vals.min())), max(max_v, float(vals.max()))
                vals64 = vals.astype(np.float64, copy=False)
                sum_v += float(vals64.sum()); sum_sq += float(np.square(vals64).sum())
                take = min(per_block, vals.size)
                samples.append(rng.choice(vals, size=take, replace=False) if take < vals.size else vals)
            sample = np.concatenate(samples) if samples else np.array([])
            if sample.size > sample_per_band:
                sample = rng.choice(sample, size=sample_per_band, replace=False)
            mean = sum_v / valid if valid else None
            variance = max(0.0, sum_sq / valid - mean * mean) if valid else None
            quantiles = np.percentile(sample, [1, 2, 50, 98, 99]).astype(float) if sample.size else []
            bands.append({"band": bidx, "description": ds.descriptions[bidx - 1], "color_interpretation": ds.colorinterp[bidx - 1].name, "unit": ds.units[bidx - 1], "scale": ds.scales[bidx - 1], "offset": ds.offsets[bidx - 1], "tags": ds.tags(bidx), "statistics": {"valid_pixels": valid, "nodata_pixels": nodata, "nodata_percent": 100 * nodata / total if total else None, "zero_percent_of_valid": 100 * zero / valid if valid else None, "min": min_v if valid else None, "max": max_v if valid else None, "mean": mean, "std": math.sqrt(variance) if variance is not None else None, "percentiles_approximate": dict(zip(("p01", "p02", "p50", "p98", "p99"), quantiles)), "percentile_sample_size": int(sample.size), "percentile_seed": 42}})
        report["bands"] = bands
        semantics = all(b["description"] or b["tags"].get("WAVELENGTH") for b in bands)
        report["evidence_based_product_assessment"] = {
            "classification": "three-band ortho image with unknown band semantics", "band_semantics_known": semantics,
            "evidence": [f"TIFF band count is {ds.count}.", f"Color interpretations are {[ci.name for ci in ds.colorinterp]}.", f"Band descriptions are {list(ds.descriptions)}.", "No wavelength tags were found." if not any(b["tags"].get("WAVELENGTH") for b in bands) else "Wavelength tags are present."],
            "ndvi_permitted": False, "false_colour_permitted": False, "rgb_indices_permitted": False,
            "reason": "The channels are not identified as RGB or NIR in supplied TIFF metadata. Parent-product sidecar facts do not prove the clipped TIFF channel mapping.",
        }
    return report


def _fmt(value, digits=4):
    return f"{value:.{digits}f}" if isinstance(value, float) else str(value)


def audit_markdown(report):
    r, product = report["raster"], report["evidence_based_product_assessment"]
    lines = ["# TIFF texniki audit hesabatı", "", f"- Fayl: `{report['file']['name']}`", f"- Ölçü: {report['file']['size_bytes']:,} bayt", f"- SHA-256: `{report['file']['sha256']}`", f"- Format: {r['driver']}; {'BigTIFF' if r['bigtiff'] else 'klassik TIFF'}; {r['compression']} sıxılma", f"- Ölçülər: {r['width']} × {r['height']} piksel; {r['band_count']} bant; {', '.join(r['dtypes'])}", f"- CRS: {r['crs']} (EPSG:{r['epsg']})", f"- Piksel addımı: {r['pixel_size_crs_units'][0]:.12g} × {r['pixel_size_crs_units'][1]:.12g} CRS vahidi", f"- Təxmini metrik GSD: {_fmt(r['estimated_gsd_m']['x'], 3)} × {_fmt(r['estimated_gsd_m']['y'], 3)} m ({r['estimated_gsd_m']['method']})", f"- Geodezik örtük sahəsi: {_fmt(r['footprint_geodesic']['area_km2'], 6)} km²", f"- Sərhədlər: {r['bounds']}", f"- Bloklar: {r['block_shapes']}; tiled={r['tiled']}; overview={r['overviews']}", f"- NoData: {r['nodata']}; mask={r['mask_flags']}; alpha={r['alpha_band']}", f"- Xankəndi məkan uyğunluğu: {report['spatial_consistency']['status']}", "", "## Bant statistikası", "", "| Bant | Təsvir | ColorInterp | Min | Max | Orta | Std | P01/P02/P50/P98/P99 | NoData % | Sıfır % |", "|---:|---|---|---:|---:|---:|---:|---|---:|---:|"]
    for band in report["bands"]:
        s, p = band["statistics"], band["statistics"]["percentiles_approximate"]
        q = "/".join(_fmt(p.get(k), 1) for k in ("p01", "p02", "p50", "p98", "p99"))
        lines.append(f"| {band['band']} | {band['description'] or 'yoxdur'} | {band['color_interpretation']} | {_fmt(s['min'],1)} | {_fmt(s['max'],1)} | {_fmt(s['mean'],1)} | {_fmt(s['std'],1)} | {q} | {_fmt(s['nodata_percent'],3)} | {_fmt(s['zero_percent_of_valid'],3)} |")
    lines += ["", "Percentillər deterministik məkan nümunəsindən təxmini; min/max/orta/std və NoData/sıfır bütün bloklar üzrə hesablanıb.", "", "## Sübutlu məhsul nəticəsi", "", f"**{product['classification']}**", "", *[f"- {item}" for item in product["evidence"]], "", f"NDVI: **icazə verilmir**. Səbəb: {product['reason']}", "", "## Emal məhdudiyyətləri", "", f"Tam float32 yükləmə təxminən {report['memory_processing']['float32_all_bands_gib']:.2f} GiB tələb edər. Pipeline native blok/window emalı istifadə etməlidir.", "Rəsmi funksional zona, irs/mühafizə, DEM, drenaj, yol və kadastr qatları təqdim edilməyib; onların yoxluğu riskin yoxluğu kimi şərh edilmir."]
    return "\n".join(lines) + "\n"


def write_audit(path, out_json, out_md=None, sidecar_dir=None):
    report = audit_raster(path, sidecar_dir=sidecar_dir)
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if out_md:
        Path(out_md).write_text(audit_markdown(report), encoding="utf-8")
    return report
