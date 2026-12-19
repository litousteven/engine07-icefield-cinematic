"""M10 tower-root platform structure gate (optical part + evidence guard).

This is deliberately not another whole-image "detail improved" score.  It
uses frozen PLAT-A/B/C/D responsibility masks from the low-camera reference,
measures grey structural energy against the reference, and exposes uncovered
high-structure tiles.  Optical improvement can never pass the whole gate
without independent geometry, ID-visibility, silhouette and human evidence.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from detail_metrics import blurred
from review_metrics import FRONT_ORIGINAL, gradient


ROOT = Path(__file__).resolve().parent
WEIGHTS = np.array([0.2126, 0.7152, 0.0722], np.float32)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _cosine(first, second, mask):
    a, b = first[mask], second[mask]
    den = float(np.sqrt(np.sum(a * a) * np.sum(b * b)))
    return float(np.sum(a * b) / den) if den else None


def evaluate(model_path, reference_path, roi_dir, config, baseline_path):
    """Return a serialisable report; never edits the model or reference."""
    rgba = np.asarray(Image.open(model_path).convert("RGBA"), np.float32)
    ref_rgb = np.asarray(Image.open(reference_path).convert("RGB"), np.float32)
    base = np.asarray(Image.open(baseline_path).convert("RGBA"), np.float32)
    if rgba.shape[:2] != ref_rgb.shape[:2] or rgba.shape != base.shape:
        raise ValueError("model, baseline and reference must share native 1833x1146 dimensions")
    H, W = rgba.shape[:2]
    silhouette = np.asarray(Image.open(ROOT / "front_mask.png").convert("L")) > 127
    alpha = rgba[..., 3] / 255.0
    permitted = (alpha > .99) & silhouette
    ref_y = ref_rgb @ WEIGHTS
    model_y = rgba[..., :3] @ WEIGHTS
    baseline_y = base[..., :3] @ WEIGHTS
    edge = {s: (gradient(blurred(ref_y, s)), gradient(blurred(model_y, s))) for s in (1, 2, 4)}
    baseline_edge1 = gradient(blurred(baseline_y, 1))
    del baseline_y
    grey = config["grey_input_guard"]
    rgb_visible = rgba[..., :3][permitted]
    chroma = rgb_visible.max(axis=1) - rgb_visible.min(axis=1)
    luma = rgb_visible @ WEIGHTS
    chroma_stats = {
        "mean_pixel_chroma_8bit": float(chroma.mean()),
        "mean_chroma_over_luma": float((chroma / (luma + 1.0)).mean()),
        "max_mean_pixel_chroma_8bit": grey["max_mean_pixel_chroma_8bit"],
        "max_mean_chroma_over_luma": grey["max_mean_chroma_over_luma"],
    }
    chroma_stats["pass"] = bool(
        chroma_stats["mean_pixel_chroma_8bit"] <= grey["max_mean_pixel_chroma_8bit"]
        and chroma_stats["mean_chroma_over_luma"] <= grey["max_mean_chroma_over_luma"]
    )
    cfg = config["optical_gate"]
    flood_cfg = config["incremental_flood_guard"]
    T = int(cfg["tile_size_px"])
    optical_regions = set(cfg.get("optical_regions", ["PLAT-A", "PLAT-B", "PLAT-C", "PLAT-D"]))
    regions = {}
    all_optical_pass = True
    for key in ("PLAT-A", "PLAT-B", "PLAT-C", "PLAT-D"):
        raw = np.asarray(Image.open(roi_dir / f"{key}-mask.png").convert("L")) > 127
        mask = permitted & raw
        pixel_count = int(mask.sum())
        rows = {
            "visible_pixels": pixel_count,
            "mean_reference_luma": float(ref_y[mask].mean()),
            "mean_model_luma": float(model_y[mask].mean()),
            "gradient_cosine_sigma1": _cosine(edge[1][0], edge[1][1], mask),
        }
        for s in (1, 2, 4):
            er, em = edge[s]
            rmean, mmean = float(er[mask].mean()), float(em[mask].mean())
            rows[f"reference_gradient_energy_sigma{s}"] = rmean
            rows[f"model_gradient_energy_sigma{s}"] = mmean
            rows[f"energy_ratio_sigma{s}"] = mmean / rmean
        tiles = []
        for y in range(0, H, T):
            for x in range(0, W, T):
                mm = mask[y:y + T, x:x + T]
                px = int(mm.sum())
                if px < float(cfg["min_tile_roi_fraction"]) * T * T:
                    continue
                er = float(edge[1][0][y:y + T, x:x + T][mm].mean())
                em = float(edge[1][1][y:y + T, x:x + T][mm].mean())
                bem = float(baseline_edge1[y:y + T, x:x + T][mm].mean())
                high = er >= float(cfg["reference_structure_threshold_sigma1"])
                ratio = em / er if er > 0 else None
                tiles.append({
                    "x": x, "y": y, "visible_pixels": px,
                    "reference_energy_sigma1": er, "model_energy_sigma1": em,
                    "baseline_energy_sigma1": bem,
                    "energy_ratio_sigma1": ratio,
                    "high_structure_reference": bool(high),
                    "covered": bool(high and ratio is not None and ratio >= float(cfg["coverage_tile_ratio_floor"])),
                    "baseline_quiet": bool((not high) and bem < float(flood_cfg["baseline_quiet_energy_below"])),
                    "new_high_energy_in_baseline_quiet_tile": bool(
                        (not high) and bem < float(flood_cfg["baseline_quiet_energy_below"])
                        and em >= float(flood_cfg["candidate_high_energy_at_least"])
                    ),
                })
        high = [v for v in tiles if v["high_structure_reference"]]
        covered = sum(1 for v in high if v["covered"])
        coverage = covered / len(high) if high else 0.0
        quiet = sum(1 for v in tiles if v["baseline_quiet"])
        flood = sum(1 for v in tiles if v["new_high_energy_in_baseline_quiet_tile"])
        flood_fraction = flood / quiet if quiet else 0.0
        rows["tiles"] = tiles
        rows["tile_count"] = len(tiles)
        rows["high_structure_tile_count"] = len(high)
        rows["covered_high_structure_tiles"] = covered
        rows["high_structure_tile_coverage"] = coverage
        rows["baseline_quiet_tile_count"] = quiet
        rows["new_high_energy_quiet_tiles"] = flood
        rows["incremental_flood_fraction"] = flood_fraction
        criteria = {
            "aggregate_energy_ratio_sigma1": rows["energy_ratio_sigma1"] >= float(cfg["aggregate_energy_ratio_sigma1_min"]),
            "aggregate_energy_ratio_sigma2": rows["energy_ratio_sigma2"] >= float(cfg["aggregate_energy_ratio_sigma2_min"]),
            "high_structure_tile_coverage": coverage >= float(cfg["high_structure_tile_coverage_min"]),
            "no_incremental_flood": flood_fraction <= float(flood_cfg["max_fraction"]),
        }
        rows["criteria"] = criteria
        rows["optical_status"] = ("PASS" if all(criteria.values()) and chroma_stats["pass"] else "FAIL") if key in optical_regions else "GEOMETRY_ONLY"
        if key in optical_regions and rows["optical_status"] != "PASS":
            all_optical_pass = False
        regions[key] = rows
    return {
        "schema": "m10-platform-result-v1",
        "inputs": {
            "model_image": str(model_path),
            "model_sha256": _sha(model_path),
            "reference_sha256": _sha(reference_path),
            "baseline_model_image": str(baseline_path),
            "baseline_model_sha256": _sha(baseline_path),
            "roi_metadata_sha256": _sha(roi_dir.parent / "roi.json"),
            "gates_sha256": _sha(config["_config_path"]),
            "native_resolution": [W, H],
        },
        "grey_input_guard": chroma_stats,
        "regions": regions,
        "optical_status": "PASS" if all_optical_pass else "FAIL",
        "thresholds": cfg,
        "baseline_policy": {
            "baseline_is_M09_intermediate_draft": _sha(model_path) == _sha(baseline_path),
            "mandatory_expected_status": "FAIL",
        },
    }


def write_heatmap(report, reference_path, out_path):
    """Annotated reference with one coloured square per measurable tile."""
    T = int(report["thresholds"]["tile_size_px"])
    base = Image.open(reference_path).convert("RGBA")
    over = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    colors = {
        "covered": (45, 205, 90, 150),
        "near": (240, 205, 45, 150),
        "weak": (255, 140, 35, 150),
        "missing": (230, 45, 45, 155),
    }
    centers = {}
    for key, row in report["regions"].items():
        for t in row["tiles"]:
            if not t["high_structure_reference"]:
                continue
            ratio = t["energy_ratio_sigma1"]
            if t["covered"]:
                cls = "covered"
            elif ratio >= .35:
                cls = "near"
            elif ratio >= .25:
                cls = "weak"
            else:
                cls = "missing"
            d.rectangle((t["x"], t["y"], t["x"] + T - 1, t["y"] + T - 1), fill=colors[cls])
        # Label near the median of this region's high tiles.
        hs = [t for t in row["tiles"] if t["high_structure_reference"]]
        if hs:
            centers[key] = (int(np.median([t["x"] for t in hs])) - 45,
                            int(np.median([t["y"] for t in hs])) - 10)
    result = Image.alpha_composite(base, over)
    d2 = ImageDraw.Draw(result, "RGBA")
    for key, (x, y) in centers.items():
        row = report["regions"][key]
        text = f"{key} {row['optical_status']} {row['high_structure_tile_coverage']:.0%}"
        d2.rectangle((x - 4, y - 3, x + 170, y + 17), fill=(0, 0, 0, 195))
        d2.text((x, y), text, fill=(255, 255, 255, 255))
    d2.rectangle((12, 12, 790, 128), fill=(10, 10, 10, 200))
    lines = [
        "M10 platform structure heatmap - grey geometry, red=missing / green=covered",
        "Tile 32px, coloured only where reference sigma1 gradient energy >= 8; covered iff model/ref energy >= .50",
        f"Status: {report.get('label', '')} | OPTICAL {report['optical_status']} | whole gate {report['gate_status']}",
        "Thresholds frozen in verification/platform-gates.json; see report for ratios, coverage, evidence.",
    ]
    for i, line in enumerate(lines):
        d2.text((22, 22 + i * 23), line, fill=(245, 245, 245, 255))
    result.convert("RGB").save(out_path)


def evidence_status(config, evidence_path):
    required = config["required_non_optical_evidence"]
    if evidence_path is None:
        return {"provided": False, "checks": {k: "MISSING" for k in required}}
    obj = json.loads(Path(evidence_path).read_text(encoding="utf-8"))
    checks = {k: ("PASS" if obj.get(k, {}).get("pass") is True else "FAIL") for k in required}
    return {"provided": True, "source": str(evidence_path), "checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-image", type=Path)
    parser.add_argument("--render-dir", type=Path, default=ROOT / "renders-grey")
    parser.add_argument("--reference", type=Path, default=FRONT_ORIGINAL)
    parser.add_argument("--roi-dir", type=Path, default=ROOT / "verification/platform/roi")
    parser.add_argument("--config", type=Path, default=ROOT / "verification/platform-gates.json")
    parser.add_argument("--baseline-image", type=Path, default=ROOT / "verification/platform/baseline-front-grey.png")
    parser.add_argument("--report-dir", type=Path, default=ROOT / "verification/platform")
    parser.add_argument("--evidence", type=Path, help="optional JSON with G1/G4/G5/G6 pass evidence")
    parser.add_argument("--label", default="M10-working")
    parser.add_argument("--expect", choices=("PASS", "FAIL"))
    parser.add_argument("--no-visuals", action="store_true")
    parser.add_argument("--no-write", action="store_true", help="evaluate only; for controls")
    args = parser.parse_args()
    model = args.model_image or (args.render_dir / "front-preview.png")
    if not args.reference.is_file() or not Path(model).is_file():
        raise SystemExit("reference or model image missing")
    config = json.loads(args.config.read_text(encoding="utf-8"))
    config["_config_path"] = str(args.config.resolve())
    report = evaluate(Path(model), args.reference, args.roi_dir, config, args.baseline_image)
    report["label"] = args.label
    report["gate_schema"] = config["schema"]
    report["evidence"] = evidence_status(config, args.evidence)
    evidence_pass = report["evidence"]["provided"] and all(v == "PASS" for v in report["evidence"]["checks"].values())
    report["gate_status"] = "PASS" if report["optical_status"] == "PASS" and evidence_pass else "FAIL"
    report["fail_reasons"] = []
    if not report["grey_input_guard"]["pass"]:
        report["fail_reasons"].append("G3-grey-input-guard")
    for key, row in report["regions"].items():
        if key in set(report["thresholds"].get("optical_regions", ("PLAT-A", "PLAT-B", "PLAT-C", "PLAT-D"))) and row["optical_status"] != "PASS":
            report["fail_reasons"].append(f"{key}:optical")
    if not evidence_pass:
        report["fail_reasons"].append("G4/G5/G6/G1 evidence missing or failed")
    args.report_dir.mkdir(parents=True, exist_ok=True)
    if not args.no_write:
        if not args.no_visuals:
            visual = args.report_dir / "platform-heatmap.png"
            write_heatmap(report, args.reference, visual)
            report["visuals"] = {"tile_heatmap": str(visual.relative_to(ROOT)).replace("\\", "/")}
        (args.report_dir / "platform-results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        archive = args.report_dir / "iterations"
        archive.mkdir(exist_ok=True)
        (archive / f"{args.label}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{report['label']} | optical {report['optical_status']} | whole gate {report['gate_status']} | grey guard {report['grey_input_guard']['pass']}")
    print(f"{'ROI':<7} {'tiles':>5} {'hi':>3} {'cov':>4} {'cov%':>5} {'r_s1':>5} {'r_s2':>5} {'r_s4':>5} {'flood':>5} status")
    for key, r in report["regions"].items():
        print(f"{key:<7} {r['tile_count']:>5} {r['high_structure_tile_count']:>3} {r['covered_high_structure_tiles']:>4} "
              f"{r['high_structure_tile_coverage']*100:>5.1f} {r['energy_ratio_sigma1']:>5.3f} {r['energy_ratio_sigma2']:>5.3f} "
              f"{r['energy_ratio_sigma4']:>5.3f} {r['incremental_flood_fraction']:>5.2f} {r['optical_status']}")
    print("reasons:", ", ".join(report["fail_reasons"]))
    if args.expect is not None:
        return 0 if report["gate_status"] == args.expect else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
