from pathlib import Path
import json
import numpy as np
import rasterio
from sklearn.cluster import MiniBatchKMeans


def classify_spectral_clusters(src, out_dir, audit_json, clusters=7, seed=42):
    audit = json.loads(Path(audit_json).read_text(encoding="utf-8"))
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    samples = []
    with rasterio.open(src) as ds:
        for _, window in ds.block_windows(1):
            if len(samples) >= 350:
                break
            data = ds.read(window=window, masked=True).astype(np.float32)
            mask = np.any(np.ma.getmaskarray(data), axis=0)
            pixels = np.moveaxis(data.filled(0), 0, -1)[~mask]
            if pixels.size:
                samples.append(pixels[:: max(1, len(pixels) // 256)])
        train = np.concatenate(samples, axis=0)
        lo, hi = np.percentile(train, 2, axis=0), np.percentile(train, 98, axis=0)
        train = np.clip((train - lo) / np.maximum(hi - lo, 1e-6), 0, 1)
        model = MiniBatchKMeans(n_clusters=clusters, random_state=seed, batch_size=4096, n_init=5).fit(train)
        class_path, confidence_path = out_dir / "spectral_clusters.tif", out_dir / "cluster_confidence.tif"
        profile = ds.profile.copy(); profile.update(count=1, dtype="uint8", nodata=0, compress="deflate")
        cprofile = ds.profile.copy(); cprofile.update(count=1, dtype="float32", nodata=-9999.0, compress="deflate")
        with rasterio.open(class_path, "w", **profile) as cls, rasterio.open(confidence_path, "w", **cprofile) as conf:
            cls.update_tags(CLASSIFICATION="UNVERIFIED_SPECTRAL_CLUSTERS", SOURCE_SHA256=audit["file"]["sha256"], RANDOM_SEED=seed)
            conf.update_tags(CONFIDENCE="DISTANCE_MARGIN_HEURISTIC", SOURCE_SHA256=audit["file"]["sha256"])
            for _, window in ds.block_windows(1):
                data = ds.read(window=window, masked=True).astype(np.float32)
                mask = np.any(np.ma.getmaskarray(data), axis=0)
                pixels = np.moveaxis(data.filled(0), 0, -1).reshape(-1, ds.count)
                scaled = np.clip((pixels - lo) / np.maximum(hi - lo, 1e-6), 0, 1)
                distances = model.transform(scaled)
                nearest = np.partition(distances, 1, axis=1)[:, :2]
                labels = np.argmin(distances, axis=1).astype(np.uint8) + 1
                confidence = np.clip((nearest[:, 1] - nearest[:, 0]) / np.maximum(nearest[:, 1], 1e-6), 0, 1).astype(np.float32)
                labels[mask.ravel()] = 0; confidence[mask.ravel()] = -9999.0
                cls.write(labels.reshape(mask.shape), 1, window=window); conf.write(confidence.reshape(mask.shape), 1, window=window)
    manifest = {"class_raster": str(class_path), "confidence_raster": str(confidence_path), "method": "MiniBatchKMeans on 2–98 percentile scaled supplied channels", "seed": seed, "classes": clusters, "scientific_label": "unverified spectral clusters, not land-cover classes", "limitation": "No band semantics or local reference labels were supplied; clusters must not be interpreted as vegetation, water, soil or built-up classes.", "centres_scaled": model.cluster_centers_.tolist()}
    (out_dir / "cluster_model_card.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest
