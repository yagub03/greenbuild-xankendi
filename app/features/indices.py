from pathlib import Path
import json
import numpy as np
import rasterio

EPS = 1e-6


def normalized_difference(a, b):
    a, b = np.asarray(a, dtype=np.float32), np.asarray(b, dtype=np.float32)
    return np.divide(a - b, a + b, out=np.zeros_like(a), where=np.abs(a + b) > EPS)


def compute_supported_indices(src, out_dir, audit_json, band_map=None):
    audit = json.loads(Path(audit_json).read_text(encoding="utf-8"))
    band_map = band_map or {}
    if not audit["evidence_based_product_assessment"]["band_semantics_known"] and not band_map:
        result = {"status": "skipped", "reason": "Band semantics are absent from the TIFF. NDVI and RGB indices were not computed.", "computed": []}
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        Path(out_dir, "indices_manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        return result
    if not {"red", "nir"}.issubset(band_map):
        raise ValueError("A verified band_map containing red and nir is required for NDVI")
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    with rasterio.open(src) as ds:
        profile = ds.profile.copy(); profile.update(dtype="float32", count=1, nodata=-9999.0, compress="deflate")
        dst_path = out_dir / "ndvi.tif"
        with rasterio.open(dst_path, "w", **profile) as dst:
            dst.update_tags(INDEX="NDVI", SOURCE_SHA256=audit["file"]["sha256"])
            for _, window in ds.block_windows(1):
                red = ds.read(band_map["red"], window=window, masked=True).astype(np.float32)
                nir = ds.read(band_map["nir"], window=window, masked=True).astype(np.float32)
                values = normalized_difference(nir.filled(0), red.filled(0))
                values[np.ma.getmaskarray(red) | np.ma.getmaskarray(nir)] = -9999.0
                dst.write(values, 1, window=window)
    result = {"status": "ok", "computed": [str(dst_path)], "band_map": band_map}
    Path(out_dir, "indices_manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
