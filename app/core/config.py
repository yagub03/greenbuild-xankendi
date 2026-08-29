from pathlib import Path
import yaml


def load_config(path):
    with Path(path).open("r", encoding="utf-8") as stream:
        data = yaml.safe_load(stream) or {}
    weights = data.get("weights", {})
    if weights and abs(sum(float(v) for v in weights.values()) - 1.0) > 1e-6:
        raise ValueError("Suitability weights must sum to 1.0")
    return data
