"""Recomputable grey-model detail diagnostics for the matched close view.

These numbers are auxiliary appearance/structure proxies against the single
same-source front reference photo.  They are deliberately separate from the
frozen silhouette IoU gates in review_metrics.py.  Never tune lighting or
material alone and call the resulting change structural progress.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from review_metrics import FRONT_ORIGINAL, gradient


ROOT = Path(__file__).resolve().parent
# Regions in native 1833 x 1146 coordinates: left foreground truss, near
# right arm deck, and crown/shoulder mechanism above them.
ROIS = {
    "all_masked": (0, 0, 1833, 1146),
    "left_arm_truss": (0, 500, 1000, 1146),
    "near_arm_deck": (1050, 400, 1833, 1146),
    "crown_and_shoulder": (700, 0, 1750, 400),
}


def blurred(image, radius):
    source = Image.fromarray(np.uint8(np.clip(image, 0, 255)))
    return np.asarray(source.filter(ImageFilter.GaussianBlur(radius)), np.float32)


def pearson(first, second, mask):
    if int(np.count_nonzero(mask)) < 4:
        return None
    return float(np.corrcoef(first[mask], second[mask])[0, 1])


def cosine(first, second, mask):
    a, b = first[mask], second[mask]
    norm = float(np.sqrt(np.sum(a * a) * np.sum(b * b)))
    return float(np.sum(a * b) / norm) if norm > 0 else None


def measure(render_dir, original):
    rgba = np.asarray(Image.open(render_dir / "front-preview.png").convert("RGBA"), np.float32)
    rgb = np.asarray(Image.open(original).convert("RGB"), np.float32)
    if rgba.shape[:2] != rgb.shape[:2]:
        raise ValueError(f"different dimensions: {rgba.shape[:2]} vs {rgb.shape[:2]}")
    silhouette = np.asarray(Image.open(ROOT / "front_mask.png").convert("L")) > 127
    alpha = rgba[..., 3] / 255.0
    permitted = (alpha > 0.99) & silhouette
    weights = np.array([0.2126, 0.7152, 0.0722], np.float32)
    reference_y = rgb @ weights
    model_y = rgba[..., :3] @ weights
    reference_blur2 = blurred(reference_y, 2)
    model_blur2 = blurred(model_y, 2)
    reference_blur8 = blurred(reference_y, 8)
    model_blur8 = blurred(model_y, 8)
    reference_edge = gradient(blurred(reference_y, 1))
    model_edge = gradient(blurred(model_y, 1))
    rows = {}
    for name, (x0, y0, x1, y1) in ROIS.items():
        mask = np.zeros(permitted.shape, bool)
        mask[y0:y1, x0:x1] = permitted[y0:y1, x0:x1]
        ref_edge_mean = float(reference_edge[mask].mean())
        mod_edge_mean = float(model_edge[mask].mean())
        rows[name] = {
            "box_native_xyxy": [x0, y0, x1, y1],
            "overlap_pixels": int(np.count_nonzero(mask)),
            "luminance_pearson_raw": pearson(reference_y, model_y, mask),
            "luminance_pearson_blur2": pearson(reference_blur2, model_blur2, mask),
            "luminance_pearson_blur8": pearson(reference_blur8, model_blur8, mask),
            "gradient_cosine_sigma1": cosine(reference_edge, model_edge, mask),
            "reference_gradient_mean_sigma1": ref_edge_mean,
            "model_gradient_mean_sigma1": mod_edge_mean,
            "gradient_energy_ratio_sigma1": mod_edge_mean / ref_edge_mean,
            "reference_luminance_mean": float(reference_y[mask].mean()),
            "model_luminance_mean": float(model_y[mask].mean()),
        }
    return {
        "available": True,
        "reference_sha256": hashlib.sha256(Path(original).read_bytes()).hexdigest(),
        "note": "auxiliary grey-model diagnostic; lighting/material confluence, not geometry truth",
        "regions": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render-dir", type=Path, default=ROOT / "renders")
    parser.add_argument("--report-dir", type=Path, default=ROOT / "verification")
    parser.add_argument("--label", default="working")
    parser.add_argument("--front-original", type=Path, default=FRONT_ORIGINAL)
    parser.add_argument("--history", type=Path)
    parser.add_argument("--accepted", action="store_true")
    parser.add_argument("--require", type=Path, help="previous detail-results.json to report deltas")
    args = parser.parse_args()
    if not args.front_original.is_file():
        raise SystemExit(f"same-source original not found: {args.front_original}")
    report = {"label": args.label, "front_reference_diagnostic": measure(args.render_dir, args.front_original)}
    previous = json.loads(args.require.read_text()) if args.require else None
    args.report_dir.mkdir(parents=True, exist_ok=True)
    report_path = args.report_dir / "detail-results.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    archive = args.report_dir / "iterations"
    archive.mkdir(exist_ok=True)
    (archive / f"{args.label}.json").write_text(json.dumps(report, indent=2) + "\n")
    if args.history:
        entry = {"label": args.label, "accepted": bool(args.accepted),
                 "regions": report["front_reference_diagnostic"]["regions"]}
        with args.history.open("a", encoding="utf-8") as fp:
            fp.write(json.dumps(entry) + "\n")
    print(f"{'ROI':<20} {'px':>8} {'r raw':>8} {'r bl2':>8} {'gradcos':>8} {'edgeMod':>8} {'edgeRef':>8} {'ratio':>7}")
    old = previous["front_reference_diagnostic"]["regions"] if previous else {}
    for name, row in report["front_reference_diagnostic"]["regions"].items():
        delta = ""
        if name in old:
            delta = f"  d_r {row['luminance_pearson_raw']-old[name]['luminance_pearson_raw']:+.4f}"
        print(f"{name:<20} {row['overlap_pixels']:>8} {row['luminance_pearson_raw']:>8.4f} "
              f"{row['luminance_pearson_blur2']:>8.4f} {row['gradient_cosine_sigma1']:>8.4f} "
              f"{row['model_gradient_mean_sigma1']:>8.3f} {row['reference_gradient_mean_sigma1']:>8.3f} "
              f"{row['gradient_energy_ratio_sigma1']:>7.3f}{delta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
