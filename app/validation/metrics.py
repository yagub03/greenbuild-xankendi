from collections import defaultdict

import numpy as np
import rasterio
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support, jaccard_score


def classification_metrics(y_true, y_pred, labels):
    precision, recall, f1, support = precision_recall_fscore_support(y_true, y_pred, labels=labels, zero_division=0)
    iou = jaccard_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
    return {"labels": list(labels), "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(), "per_class": [{"label": label, "precision": float(p), "recall": float(r), "f1": float(f), "iou": float(j), "support": int(s)} for label, p, r, f, j, s in zip(labels, precision, recall, f1, iou, support)]}


def validate_rasters(reference, prediction):
    """Validate two categorical rasters without loading either full raster into RAM."""
    with rasterio.open(reference) as ref, rasterio.open(prediction) as pred:
        checks = {
            "shape_match": ref.shape == pred.shape,
            "crs_match": ref.crs == pred.crs,
            "transform_match": ref.transform.almost_equals(pred.transform),
        }
        if not all(checks.values()):
            return {"status": "blocked", "checks": checks, "reason": "Reference and prediction grids do not match."}

        pair_counts = defaultdict(int)
        valid_pixels = 0
        for _, window in ref.block_windows(1):
            truth = ref.read(1, window=window, masked=True)
            guess = pred.read(1, window=window, masked=True)
            mask = np.ma.getmaskarray(truth) | np.ma.getmaskarray(guess)
            t = np.asarray(truth.data)[~mask]
            g = np.asarray(guess.data)[~mask]
            valid_pixels += int(t.size)
            if not t.size:
                continue
            pairs, counts = np.unique(np.column_stack((t, g)), axis=0, return_counts=True)
            for pair, count in zip(pairs, counts):
                pair_counts[(int(pair[0]), int(pair[1]))] += int(count)

    labels = sorted({value for pair in pair_counts for value in pair})
    matrix = np.zeros((len(labels), len(labels)), dtype=np.int64)
    index = {label: pos for pos, label in enumerate(labels)}
    for (truth, guess), count in pair_counts.items():
        matrix[index[truth], index[guess]] += count

    per_class = []
    for pos, label in enumerate(labels):
        tp = int(matrix[pos, pos])
        fp = int(matrix[:, pos].sum() - tp)
        fn = int(matrix[pos, :].sum() - tp)
        support = int(matrix[pos, :].sum())
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        iou = tp / (tp + fp + fn) if tp + fp + fn else 0.0
        per_class.append({"label": label, "precision": precision, "recall": recall, "f1": f1, "iou": iou, "support": support})

    return {
        "status": "ok",
        "checks": checks,
        "valid_pixels": valid_pixels,
        "labels": labels,
        "confusion_matrix": matrix.tolist(),
        "per_class": per_class,
    }
