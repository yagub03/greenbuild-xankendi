from pathlib import Path
import json
import numpy as np
from PIL import Image
import rasterio
from rasterio.enums import Resampling


def make_preview(src, dst, audit_json, max_size=1800):
    audit = json.loads(Path(audit_json).read_text(encoding="utf-8"))
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(src) as ds:
        scale = min(max_size / ds.width, max_size / ds.height, 1.0)
        width, height = max(1, round(ds.width * scale)), max(1, round(ds.height * scale))
        indexes = list(range(1, min(3, ds.count) + 1))
        data = ds.read(indexes, out_shape=(len(indexes), height, width), masked=True, resampling=Resampling.bilinear)
        channels = []
        for pos, band in enumerate(indexes):
            stats = audit["bands"][band - 1]["statistics"]["percentiles_approximate"]
            lo, hi = stats["p02"], stats["p98"]
            channel = np.clip((data[pos].filled(lo).astype(np.float32) - lo) / max(hi - lo, 1e-6), 0, 1)
            channels.append((channel * 255).astype(np.uint8))
        while len(channels) < 3:
            channels.append(channels[-1])
        Image.fromarray(np.stack(channels[:3], axis=-1), mode="RGB").save(dst, quality=92)
    return {"output": str(dst), "channel_order": indexes, "label": "Bant 1/2/3 percentil-stretch vizual baxış (natural color kimi təsdiqlənməyib)", "natural_color_claim": False}
