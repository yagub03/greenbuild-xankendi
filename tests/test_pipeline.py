import json
import numpy as np
import rasterio
from rasterio.transform import from_origin
from app.features.indices import normalized_difference, compute_supported_indices
from app.raster.audit import audit_raster
from app.suitability.scoring import decision_array
from app.validation.metrics import classification_metrics, validate_rasters


def make_raster(path, count=3):
    profile = {"driver":"GTiff","width":16,"height":12,"count":count,"dtype":"uint16","crs":"EPSG:4326","transform":from_origin(46.75,39.82,.00001,.00001),"nodata":65535,"tiled":True,"blockxsize":16,"blockysize":16}
    with rasterio.open(path, "w", **profile) as dst:
        for band in range(1, count + 1): dst.write(np.full((12,16), band * 100, np.uint16), band)
    return path


def test_ndvi_math(): assert np.isclose(normalized_difference([.6],[.2])[0], .5)


def test_audit_synthetic_raster(tmp_path):
    report = audit_raster(make_raster(tmp_path / "tiny.tif"), sample_per_band=100)
    assert report["raster"]["crs"] == "EPSG:4326" and report["raster"]["band_count"] == 3 and report["file"]["sha256"]
    assert report["raster"]["footprint_geodesic"]["area_m2"] > 0


def test_indices_refuse_unknown_bands(tmp_path):
    path = make_raster(tmp_path / "tiny.tif"); audit = audit_raster(path, sample_per_band=100)
    audit_path = tmp_path / "audit.json"; audit_path.write_text(json.dumps(audit), encoding="utf-8")
    result = compute_supported_indices(path, tmp_path / "indices", audit_path)
    assert result["status"] == "skipped" and not (tmp_path / "indices" / "ndvi.tif").exists()


def test_output_georeferencing_for_verified_ndvi(tmp_path):
    path = make_raster(tmp_path / "tiny.tif", 4); audit = audit_raster(path, sample_per_band=100); audit["evidence_based_product_assessment"]["band_semantics_known"] = True
    audit_path = tmp_path / "audit.json"; audit_path.write_text(json.dumps(audit), encoding="utf-8")
    result = compute_supported_indices(path, tmp_path / "indices", audit_path, {"red":3,"nir":4})
    with rasterio.open(path) as src, rasterio.open(result["computed"][0]) as dst: assert dst.crs == src.crs and dst.transform == src.transform and dst.shape == src.shape


def test_hard_constraint_overrides_score(): assert decision_array([[95]], [[True]], hard_constraint=[[True]], official_layers_complete=True)[0,0] == 1
def test_low_confidence_and_missing_layers_force_review(): assert decision_array([[90]], [[True]], confidence=[[.2]], official_layers_complete=False)[0,0] == 4
def test_validation_metrics_include_iou(): assert "iou" in classification_metrics([1,1,2,2], [1,2,2,2], [1,2])["per_class"][0]


def test_streaming_raster_validation(tmp_path):
    reference = make_raster(tmp_path / "reference.tif", count=1)
    prediction = make_raster(tmp_path / "prediction.tif", count=1)
    result = validate_rasters(reference, prediction)
    assert result["status"] == "ok"
    assert result["valid_pixels"] == 16 * 12
    assert result["per_class"][0]["f1"] == 1.0
