"""Recomputable silhouette and close-view diagnostics for the reference rebuild.

The three hand-traced masks in this directory are the ground truth for the
shape metric.  They are never rewritten by this script.  The optional
close-view luminance/gradient figures only diagnose the front studio preview
against the supplied local source photo; they are NOT used as shape gates.

Run with a Python that provides NumPy and Pillow, e.g.

    python rebuild/review_metrics.py --label step00-baseline
    python rebuild/review_metrics.py --label step01-... --history
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parent

# (reference mask, rendered alpha mask, is a complete-machine silhouette?)
CASES = {
    "top-machine": ("top-machine-mask.png", "top-machine.png", True),
    "oblique-machine": ("oblique-machine.png", "oblique-machine.png", True),
    "front-machine": ("front_mask.png", "front-machine.png", True),
    "top-outline": ("top-full-mask.png", "top-outline.png", False),
    "oblique-outline": ("oblique-outline.png", "oblique-outline.png", False),
}
REFERENCES = {
    "top-machine": [1],
    "oblique-machine": [2, 4],
    "front-machine": [3],
    "top-outline": [1],
    "oblique-outline": [2, 4],
}

# Frozen Blender 5.3.1 re-render of upstream d8ed5b7 (see baseline-review.json).
BASELINE = {
    "top-machine": 0.907657,
    "oblique-machine": 0.905071,
    "front-machine": 0.948187,
    "top-outline": 0.993325,
    "oblique-outline": 0.977673,
}

# Local copy of reference image-3; the repository intentionally excludes the
# original photographs (README: refs/rebuild).  Absence skips the diagnostic.
FRONT_ORIGINAL = (
    ROOT.parents[3]
    / "ref"
    / "4f58938eecd1a2a15793c47ece002a9a1607d127.jpg"
)


def mask_score(reference, actual):
    intersection = int(np.count_nonzero(reference & actual))
    union = int(np.count_nonzero(reference | actual))
    reference_pixels = int(np.count_nonzero(reference))
    rendered_pixels = int(np.count_nonzero(actual))
    return {
        "reference_pixels": reference_pixels,
        "rendered_pixels": rendered_pixels,
        "intersection": intersection,
        "union": union,
        "iou": intersection / union,
        "dice": 2 * intersection / (reference_pixels + rendered_pixels),
        "precision": intersection / rendered_pixels,
        "recall": intersection / reference_pixels,
        "area_error": (rendered_pixels - reference_pixels) / reference_pixels,
        "passed_iou_90": intersection / union >= 0.90,
    }


def overlay(reference, actual):
    pixels = np.full((*reference.shape, 3), (19, 23, 28), dtype=np.uint8)
    pixels[reference & actual] = (155, 164, 172)
    pixels[reference & ~actual] = (236, 80, 59)
    pixels[actual & ~reference] = (41, 181, 229)
    return Image.fromarray(pixels, "RGB")


def gradient(luminance):
    dx = np.roll(luminance, 1, 1) - np.roll(luminance, -1, 1)
    dy = np.roll(luminance, 1, 0) - np.roll(luminance, -1, 0)
    return np.hypot(dx, dy)


def front_diagnostics(render_dir, original):
    """Auxiliary appearance/structure proxies for the matched close view."""
    if original is None or not Path(original).is_file():
        return {"available": False, "reason": "reference image-3 is outside this checkout"}
    rgba = np.asarray(Image.open(render_dir / "front-preview.png").convert("RGBA"), np.float32)
    rgb = np.asarray(Image.open(original).convert("RGB"), np.float32)
    if rgba.shape[:2] != rgb.shape[:2]:
        return {"available": False, "reason": "different dimensions"}
    reference_mask = np.asarray(Image.open(ROOT / "front_mask.png").convert("L")) > 127
    alpha = rgba[..., 3] / 255.0
    overlap = (alpha > 0.99) & reference_mask
    weights = np.array([0.2126, 0.7152, 0.0722], np.float32)
    reference_y = rgb @ weights
    model_y = rgba[..., :3] @ weights

    def pearson(first, second):
        return float(np.corrcoef(first[overlap], second[overlap])[0, 1])

    def blurred(image, radius):
        source = Image.fromarray(np.uint8(np.clip(image, 0, 255)))
        return np.asarray(source.filter(ImageFilter.GaussianBlur(radius)), np.float32)

    edges_reference = gradient(blurred(reference_y, 1.0))
    edges_model = gradient(blurred(model_y, 1.0))
    cosine = float(
        np.sum(edges_reference[overlap] * edges_model[overlap])
        / np.sqrt(np.sum(edges_reference[overlap] ** 2) * np.sum(edges_model[overlap] ** 2))
    )
    # A baseline-subtracted ratio makes the auxiliary edge measure readable:
    # 1.0 means edge energy agrees as well as can be expected from this check;
    # 0.0 is uncorrelated; negative is anti-correlated.  It is not IoU.
    return {
        "available": True,
        "source_sha256": hashlib.sha256(Path(original).read_bytes()).hexdigest(),
        "overlap_pixels": int(np.count_nonzero(overlap)),
        "luminance_pearson_raw": pearson(reference_y, model_y),
        "luminance_pearson_blur2": pearson(blurred(reference_y, 2), blurred(model_y, 2)),
        "luminance_pearson_blur8": pearson(blurred(reference_y, 8), blurred(model_y, 8)),
        "gradient_cosine_sigma1": cosine,
        "mean_luminance_reference": float(reference_y[overlap].mean()),
        "mean_luminance_model": float(model_y[overlap].mean()),
        "note": "diagnostic only; lighting/material make this non-equivalent to geometry accuracy",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render-dir", type=Path, default=ROOT / "renders")
    parser.add_argument("--report-dir", type=Path, default=ROOT / "verification")
    parser.add_argument("--label", default="working")
    parser.add_argument("--front-original", type=Path, default=FRONT_ORIGINAL)
    parser.add_argument("--history", type=Path)
    parser.add_argument("--accepted", action="store_true")
    args = parser.parse_args()

    report = {"metric": "binary silhouette IoU at alpha > 127", "label": args.label, "views": {}}
    args.report_dir.mkdir(parents=True, exist_ok=True)
    for key, (ref_name, render_name, _machine) in CASES.items():
        reference = np.asarray(Image.open(ROOT / ref_name).convert("L")) > 127
        alpha = Image.open(args.render_dir / render_name).getchannel("A")
        actual = np.asarray(alpha) > 127
        if actual.shape != reference.shape:
            raise ValueError(f"{key}: {actual.shape} != {reference.shape}")
        row = mask_score(reference, actual)
        row["dimensions"] = [int(actual.shape[1]), int(actual.shape[0])]
        row["delta_vs_upstream"] = row["iou"] - BASELINE[key]
        report["views"][key] = row
        overlay(reference, actual).save(args.report_dir / f"{key}.png")
    machines = [k for k, info in CASES.items() if info[2]]
    outlines = [k for k, info in CASES.items() if not info[2]]
    report["aggregate"] = {
        "mean_machine_iou": float(np.mean([report["views"][k]["iou"] for k in machines])),
        "min_machine_iou": float(np.min([report["views"][k]["iou"] for k in machines])),
        "mean_outline_iou": float(np.mean([report["views"][k]["iou"] for k in outlines])),
        "all_machine_at_least_90": all(report["views"][k]["passed_iou_90"] for k in machines),
        "upstream_mean_machine_iou": float(np.mean([BASELINE[k] for k in machines])),
    }
    report["aggregate"]["mean_machine_delta_vs_upstream"] = (
        report["aggregate"]["mean_machine_iou"] - report["aggregate"]["upstream_mean_machine_iou"]
    )
    report["front_reference_diagnostic"] = front_diagnostics(args.render_dir, args.front_original)
    report_path = args.report_dir / "refinement-results.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    # Keep the original results.json entry point in sync with this final report.
    legacy = {
        "metric": report["metric"],
        "alpha_threshold": 127,
        "threshold": 0.9,
        "passed": all(report["views"][key]["passed_iou_90"] for key in CASES),
        "views": {
            key: {
                "references": REFERENCES[key],
                "dimensions": report["views"][key]["dimensions"],
                "reference_pixels": report["views"][key]["reference_pixels"],
                "rendered_pixels": report["views"][key]["rendered_pixels"],
                "intersection": report["views"][key]["intersection"],
                "union": report["views"][key]["union"],
                "iou": report["views"][key]["iou"],
                "passed": report["views"][key]["passed_iou_90"],
            }
            for key in CASES
        },
    }
    (args.report_dir / "results.json").write_text(json.dumps(legacy, indent=2) + "\n")
    archive = args.report_dir / "iterations"
    archive.mkdir(exist_ok=True)
    (archive / f"{args.label}.json").write_text(json.dumps(report, indent=2) + "\n")
    if args.history:
        entry = {
            "label": args.label,
            "accepted": bool(args.accepted),
            "iou": {k: report["views"][k]["iou"] for k in CASES},
            "mean_machine_iou": report["aggregate"]["mean_machine_iou"],
            "min_machine_iou": report["aggregate"]["min_machine_iou"],
            "front_gradient_cosine": report["front_reference_diagnostic"].get("gradient_cosine_sigma1"),
            "front_luminance_pearson_blur2": report["front_reference_diagnostic"].get("luminance_pearson_blur2"),
        }
        with args.history.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry) + "\n")

    for key in machines:
        item = report["views"][key]
        print(
            f"{key:<16} IoU {item['iou']:.4%}  delta {item['delta_vs_upstream']:+.4%}  "
            f"P {item['precision']:.4%}  R {item['recall']:.4%}  "
            f"area {(item['rendered_pixels'] / item['reference_pixels'] - 1):+.2%}"
        )
    aggregate = report["aggregate"]
    print(f"machine mean IoU {aggregate['mean_machine_iou']:.4%}  min {aggregate['min_machine_iou']:.4%}")
    print(f"outline mean IoU {aggregate['mean_outline_iou']:.4%}")
    diag = report["front_reference_diagnostic"]
    if diag.get("available"):
        print(
            "front auxiliary: luminance r (raw/blur2/blur8) "
            f"{diag['luminance_pearson_raw']:.4f}/{diag['luminance_pearson_blur2']:.4f}/"
            f"{diag['luminance_pearson_blur8']:.4f}; gradient cosine {diag['gradient_cosine_sigma1']:.4f}"
        )
    return 0 if aggregate["all_machine_at_least_90"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
