import argparse
import json
import sys
from pathlib import Path
from app import __version__
from app.raster.audit import write_audit
from app.raster.preview import make_preview
from app.features.indices import compute_supported_indices
from app.models.clusters import classify_spectral_clusters
from app.suitability.scoring import score_suitability
from app.reporting.outputs import raster_summary, save_map_png
from app.validation.metrics import validate_rasters
from app.webmap.cog import build_cog


def _read_band_map(value):
    if not value:
        return None
    candidate = Path(value)
    payload = candidate.read_text(encoding="utf-8") if candidate.exists() else value
    mapping = json.loads(payload)
    if not isinstance(mapping, dict):
        raise ValueError("Band map must be a JSON object, for example {\"red\": 3, \"nir\": 4}.")
    return {str(key): int(band) for key, band in mapping.items()}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        prog="greenbuild-xankendi",
        description="Xankəndi peyk görüntüsü üçün audit-first analiz və hesabat aləti.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("inspect-raster"); p.add_argument("src"); p.add_argument("--json", default="reports/tiff_audit.json"); p.add_argument("--md", default="reports/tiff_audit.md"); p.add_argument("--sidecar-dir")
    p = sub.add_parser("make-preview"); p.add_argument("src"); p.add_argument("--audit", required=True); p.add_argument("--out", default="derived/band_1_2_3_preview.png")
    p = sub.add_parser("build-cog"); p.add_argument("src"); p.add_argument("--out", default="derived/source.cog.tif")
    p = sub.add_parser("compute-indices"); p.add_argument("src"); p.add_argument("--audit", required=True); p.add_argument("--out-dir", default="derived/indices"); p.add_argument("--band-map", help="Verified JSON mapping, e.g. '{\"red\":3,\"nir\":4}', or a JSON file path")
    for name in ("classify-clusters", "classify-landcover"):
        p = sub.add_parser(name); p.add_argument("src"); p.add_argument("--audit", required=True); p.add_argument("--out-dir", default="derived/classification")
    p = sub.add_parser("score-suitability"); p.add_argument("src"); p.add_argument("--audit", required=True); p.add_argument("--confidence", required=True); p.add_argument("--out-dir", default="derived/suitability")
    p = sub.add_parser("analyze-aoi"); p.add_argument("raster"); p.add_argument("--audit", required=True); p.add_argument("--kind", choices=["clusters", "decisions"], required=True); p.add_argument("--aoi", help="GeoJSON polygon in EPSG:4326; omitted means full raster footprint"); p.add_argument("--json", default="reports/aoi_statistics.json"); p.add_argument("--csv", default="reports/aoi_statistics.csv")
    p = sub.add_parser("detect-change"); p.add_argument("src"); p.add_argument("--comparison")
    p = sub.add_parser("validate"); p.add_argument("--reference", required=True); p.add_argument("--prediction", required=True)
    p = sub.add_parser("generate-report"); p.add_argument("--audit", required=True); p.add_argument("--clusters"); p.add_argument("--decisions")
    args = parser.parse_args(argv)
    if args.command == "inspect-raster": result = write_audit(args.src, args.json, args.md, args.sidecar_dir)
    elif args.command == "make-preview": result = make_preview(args.src, args.out, args.audit)
    elif args.command == "build-cog": result = {"output": build_cog(args.src, args.out)}
    elif args.command == "compute-indices": result = compute_supported_indices(args.src, args.out_dir, args.audit, _read_band_map(args.band_map))
    elif args.command in {"classify-clusters", "classify-landcover"}: result = classify_spectral_clusters(args.src, args.out_dir, args.audit)
    elif args.command == "score-suitability": result = score_suitability(args.src, args.confidence, args.out_dir, args.audit)
    elif args.command == "analyze-aoi":
        audit = json.loads(Path(args.audit).read_text(encoding="utf-8")); area = audit["raster"]["estimated_pixel_area_m2"]
        labels = ({i: f"UNVERIFIED_CLUSTER_{i}" for i in range(1, 8)} if args.kind == "clusters" else {0:"NO_DATA",1:"UYĞUN_DEYİL",2:"ŞƏRTİ_UYĞUN",3:"UYĞUN",4:"YERÜSTÜ_YOXLAMA_TƏLƏB_OLUNUR"})
        result = raster_summary(args.raster, args.json, args.csv, labels, area, args.aoi)
    elif args.command == "detect-change": result = {"status": "skipped", "reason": "A second, seasonally comparable and radiometrically normalized date was not supplied."} if not args.comparison else {"status": "blocked", "reason": "Comparison input requires verified band mapping and normalization metadata."}
    elif args.command == "validate": result = validate_rasters(args.reference, args.prediction)
    else:
        outputs = []
        if args.clusters: outputs.append(save_map_png(args.clusters, "reports/spectral_clusters_map.png", "clusters"))
        if args.decisions: outputs.append(save_map_png(args.decisions, "reports/suitability_map.png", "decisions"))
        result = {"outputs": outputs, "audit": args.audit}
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__": main()
