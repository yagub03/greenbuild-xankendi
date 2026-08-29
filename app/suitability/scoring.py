from pathlib import Path
import json
import numpy as np
import rasterio

DECISION = {0: "NO_DATA", 1: "UYĞUN_DEYİL", 2: "ŞƏRTİ_UYĞUN", 3: "UYĞUN", 4: "YERÜSTÜ_YOXLAMA_TƏLƏB_OLUNUR"}
REASON_CODES = ["LEGAL_EXCLUSION", "DENSE_TREE_COVER", "GREEN_LOSS", "WATER_DRAINAGE_RISK", "STEEP_SLOPE", "LANDSLIDE_SCREENING", "HERITAGE_CHECK_REQUIRED", "EXISTING_BUILT", "LOW_DATA_QUALITY", "LOW_MODEL_CONFIDENCE"]


def decision_array(score, valid, hard_constraint=None, confidence=None, official_layers_complete=False):
    score, valid = np.asarray(score, dtype=np.float32), np.asarray(valid, dtype=bool)
    hard = np.zeros(score.shape, bool) if hard_constraint is None else np.asarray(hard_constraint, bool)
    decision = np.zeros(score.shape, np.uint8)
    decision[valid & (score < 50)] = 1; decision[valid & (score >= 50) & (score < 75)] = 2; decision[valid & (score >= 75)] = 3
    decision[valid & hard] = 1
    if not official_layers_complete:
        decision[valid & ~hard] = 4
    if confidence is not None:
        decision[valid & ~hard & (np.asarray(confidence) < 0.55)] = 4
    return decision


def score_suitability(src, confidence_raster, out_dir, audit_json):
    audit = json.loads(Path(audit_json).read_text(encoding="utf-8")); out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    decision_path, score_path = out_dir / "suitability_decision.tif", out_dir / "suitability_score.tif"
    with rasterio.open(src) as ds, rasterio.open(confidence_raster) as conf:
        dprofile = ds.profile.copy(); dprofile.update(count=1, dtype="uint8", nodata=0, compress="deflate")
        sprofile = ds.profile.copy(); sprofile.update(count=1, dtype="float32", nodata=-9999.0, compress="deflate")
        with rasterio.open(decision_path, "w", **dprofile) as ddst, rasterio.open(score_path, "w", **sprofile) as sdst:
            tags = {"SOURCE_SHA256": audit["file"]["sha256"], "OFFICIAL_LAYERS_COMPLETE": "false", "REASON_CODES": "LOW_DATA_QUALITY,LOW_MODEL_CONFIDENCE,HERITAGE_CHECK_REQUIRED"}
            ddst.update_tags(**tags); sdst.update_tags(**tags)
            for _, window in ds.block_windows(1):
                valid = ds.read_masks(1, window=window) > 0; confidence = conf.read(1, window=window)
                score = np.full(valid.shape, 50.0, dtype=np.float32); score[~valid] = -9999.0
                ddst.write(decision_array(score, valid, confidence=confidence, official_layers_complete=False), 1, window=window); sdst.write(score, 1, window=window)
    manifest = {"decision_raster": str(decision_path), "score_raster": str(score_path), "decision": "YERÜSTÜ_YOXLAMA_TƏLƏB_OLUNUR", "reason_codes": ["LOW_DATA_QUALITY", "LOW_MODEL_CONFIDENCE", "HERITAGE_CHECK_REQUIRED"], "explanation": "Band semantics, local labels, DEM and official planning/protection layers are not supplied. The neutral score is not a permit recommendation; hard constraints could not be evaluated."}
    (out_dir / "suitability_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest
