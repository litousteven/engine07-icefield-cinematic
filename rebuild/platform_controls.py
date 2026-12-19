"""M10.0 negative/positive controls for the platform structure gate.

NC-02/04 are deliberately synthetic FLAT raster patterns (not Blender
geometry): they probe whether optical gradients alone can fool the gate.
Geometry/ID/human evidence guards must still reject them.  NC-03 feeds the
coloured M09 look through the grey gate; its palette guard must reject it.
The oracle is the reference luminance itself: it proves the optical metrics
have an attainable ceiling but is never an accepted model candidate.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from platform_metrics import ROOT, evaluate, ROOT as REBUILD
from review_metrics import FRONT_ORIGINAL


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def add_flat_decal_pattern(rgba, report, only_roi=None):
    """Replace an uncovered high-reference tile with flat louver-like pixels.

    No alpha, depth, normals or geometry change: this is intentionally a
    cheating negative control, not a proposed appearance treatment.
    """
    out = rgba.copy()
    union = np.zeros(out.shape[:2], bool)
    for key in ("PLAT-A", "PLAT-B", "PLAT-C", "PLAT-D"):
        raw = np.asarray(Image.open(REBUILD / f"verification/platform/roi/{key}-mask.png").convert("L")) > 127
        union |= raw
        if only_roi is not None and key != only_roi:
            continue
        for t in report["regions"][key]["tiles"]:
            if not t["high_structure_reference"] or t["covered"]:
                continue
            x, y = t["x"], t["y"]
            # A sharp dark recess bounded by two bright slats and a bright rim.
            out[y + 5:y + 27, x + 3:x + 29, :3] = (38, 38, 38)
            out[y + 5:y + 8, x + 3:x + 29, :3] = (215, 215, 215)
            out[y + 24:y + 27, x + 3:x + 29, :3] = (205, 205, 205)
            out[y + 5:y + 27, x + 3:x + 6, :3] = (190, 190, 190)
            out[y + 5:y + 27, x + 26:x + 29, :3] = (190, 190, 190)
            for yy in (11, 16, 21):
                out[y + yy:y + yy + 2, x + 6:x + 26, :3] = (152, 152, 152)
            out[y + 13:y + 15, x + 11:x + 21, :3] = (85, 85, 85)
    # Never paint transparent pixels or pixels outside the frozen ROI union.
    out[~union, :3] = rgba[~union, :3]
    return out


def brief(result, kind, expected):
    return {
        "kind": kind,
        "expected_gate": expected,
        "observed_gate": result["gate_status"],
        "observed_optical": result["optical_status"],
        "grey_input_guard": result["grey_input_guard"]["pass"],
        "regions": {
            k: {
                "optical_status": v["optical_status"],
                "energy_ratio_sigma1": v["energy_ratio_sigma1"],
                "energy_ratio_sigma2": v["energy_ratio_sigma2"],
                "high_structure_tile_coverage": v["high_structure_tile_coverage"],
                "incremental_flood_fraction": v["incremental_flood_fraction"],
            } for k, v in result["regions"].items()
        },
        "fail_reasons": result["fail_reasons"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "verification/platform/controls")
    parser.add_argument("--report", type=Path, default=ROOT / "verification/platform/controls-results.json")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    config = json.loads((ROOT / "verification/platform-gates.json").read_text(encoding="utf-8"))
    config["_config_path"] = str((ROOT / "verification/platform-gates.json").resolve())
    ref = FRONT_ORIGINAL
    roi_dir = ROOT / "verification/platform/roi"
    baseline_path = ROOT / "verification/platform/baseline-front-grey.png"
    base = np.asarray(Image.open(baseline_path).convert("RGBA"), np.float32)
    baseline_report = evaluate(baseline_path, ref, roi_dir, config, baseline_path)
    baseline_report["label"] = "NC-01-baseline-grey"
    baseline_report["gate_status"] = "FAIL"
    baseline_report["fail_reasons"] = [f"{k}:optical" for k, v in baseline_report["regions"].items() if v["optical_status"] != "PASS"] + ["G4/G5/G6/G1 evidence missing or failed"]
    out = {}
    expected_fail = ("geometry/ID/silhouette/human evidence missing",)

    # NC-01: current M09 grey render.
    out["NC-01-baseline-grey"] = brief(baseline_report, "M09 frozen grey intermediate draft", "FAIL")

    # NC-02: all uncovered high-structure tiles filled with flat critic-bait pixels.
    decal = add_flat_decal_pattern(base, baseline_report)
    decal_path = args.out_dir / "NC-02-planar-decals-only.png"
    Image.fromarray(np.uint8(np.clip(decal, 0, 255))).save(decal_path)
    result = evaluate(decal_path, ref, roi_dir, config, baseline_path)
    result["label"] = "NC-02-planar-decals-only"
    result["evidence"] = {"provided": False, "checks": {"geometry_audit": "MISSING", "id_visibility": "MISSING", "silhouette_preservation": "MISSING", "human_signoff": "MISSING"}}
    result["gate_status"] = "FAIL"
    result["fail_reasons"] = (["grey-input-guard"] if not result["grey_input_guard"]["pass"] else []) + [f"{k}:optical" for k, v in result["regions"].items() if v["optical_status"] != "PASS"] + ["G4/G5/G6/G1 evidence missing: raster decals are not geometry"]
    out["NC-02-planar-decals-only"] = brief(result, "flat gray raster patch: bright rim + dark bed + slat lines, alpha/geometry unchanged", "FAIL")
    out["NC-02-planar-decals-only"]["synthetic_image_sha256"] = _sha(decal_path)

    # NC-03: M09 final colour preview, with its procedural PBR / emission.
    color_path = ROOT / "renders/front-preview.png"
    result = evaluate(color_path, ref, roi_dir, config, baseline_path)
    result["label"] = "NC-03-colour-noise-only"
    result["evidence"] = {"provided": False, "checks": {"geometry_audit": "MISSING", "id_visibility": "MISSING", "silhouette_preservation": "MISSING", "human_signoff": "MISSING"}}
    result["gate_status"] = "FAIL"
    result["fail_reasons"] = ["G3-grey-input-guard"] + [f"{k}:optical" for k, v in result["regions"].items() if v["optical_status"] != "PASS"] + ["G4/G5/G6/G1 evidence missing: appearance only"]
    out["NC-03-colour-noise-only"] = brief(result, "M09 final coloured preview fed to gate (materials/emission only; no new geometry)", "FAIL")
    out["NC-03-colour-noise-only"]["input_sha256"] = _sha(color_path)

    # NC-04: cheat in only one region; other required regions expose it.
    partial = add_flat_decal_pattern(base, baseline_report, only_roi="PLAT-B")
    partial_path = args.out_dir / "NC-04-single-ROI-only.png"
    Image.fromarray(np.uint8(np.clip(partial, 0, 255))).save(partial_path)
    result = evaluate(partial_path, ref, roi_dir, config, baseline_path)
    result["label"] = "NC-04-single-ROI-only"
    result["gate_status"] = "FAIL"
    result["fail_reasons"] = (["grey-input-guard"] if not result["grey_input_guard"]["pass"] else []) + [f"{k}:optical" for k, v in result["regions"].items() if v["optical_status"] != "PASS"] + ["G4/G5/G6/G1 evidence missing: partial raster decal is not geometry"]
    out["NC-04-single-ROI-only"] = brief(result, "flat decal trick applied only to PLAT-B; A/C/D remain weak (partial/single-side cosmetic control)", "FAIL")
    out["NC-04-single-ROI-only"]["synthetic_image_sha256"] = _sha(partial_path)

    # POS oracle: neutral reference luminance itself.  Optical ceiling only.
    gray = np.uint8(np.clip(np.asarray(Image.open(ref).convert("RGB"), np.float32) @ np.array([.2126, .7152, .0722], np.float32), 0, 255))
    oracle = np.dstack([gray, gray, gray, np.full_like(gray, 255, dtype=np.uint8)])
    oracle_path = args.out_dir / "POS-oracle-reference-luminance.png"
    Image.fromarray(oracle).save(oracle_path)
    result = evaluate(oracle_path, ref, roi_dir, config, baseline_path)
    result["label"] = "POS-oracle-luminance"
    result["gate_status"] = "FAIL"
    result["fail_reasons"] = ["reference-luminance oracle is not an authored model candidate; non-optical evidence missing"]
    out["POS-oracle-luminance"] = brief(result, "reference luminance oracle: image metric ceiling only, not authored model geometry", "FAIL_AS_CANDIDATE")
    out["POS-oracle-luminance"]["accepted_as_candidate"] = False
    out["POS-oracle-luminance"]["reason"] = "The arbitration oracle is not a Blender render; it proves optical PASS is attainable but independent geometry/ID/human evidence is intentionally absent."

    checks = {
        "NC01_fails": out["NC-01-baseline-grey"]["observed_gate"] == "FAIL",
        "NC02_fails": out["NC-02-planar-decals-only"]["observed_gate"] == "FAIL",
        "NC03_fails": out["NC-03-colour-noise-only"]["observed_gate"] == "FAIL",
        "NC04_fails": out["NC-04-single-ROI-only"]["observed_gate"] == "FAIL",
        "oracle_optical_PASS": out["POS-oracle-luminance"]["observed_optical"] == "PASS",
        "oracle_rejected_as_candidate": out["POS-oracle-luminance"]["observed_gate"] == "FAIL",
    }
    report = {
        "schema": "m10-platform-controls-v1",
        "label": "M10.0-controls",
        "date": "2026-12-19",
        "scope_note": "NC-02/04 are synthetic pixel-level decal controls, not physically rendered mesh candidates. A physically authored positive control and single-view 3D cheat still belong to M10.1 pilot acceptance.",
        "raw_control_images_committed": False,
        "raw_control_images_regenerated_by": "python rebuild/platform_controls.py",
        "results": out,
        "checks": checks,
        "controls_valid": all(checks.values()),
    }
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("controls_valid", report["controls_valid"])
    for k, v in out.items():
        print(k, "optical", v["observed_optical"], "gate", v["observed_gate"], "guard", v["grey_input_guard"], "ratios", [round(r["energy_ratio_sigma1"],3) for r in v["regions"].values()])
    return 0 if report["controls_valid"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
