"""Verify native-resolution Blender alpha against the frozen reference masks."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np

ROOT = Path(__file__).resolve().parent
FFMPEG = ROOT.parent / "ff"
FFMPEG = str(FFMPEG) if FFMPEG.exists() else "ffmpeg"
CASES = {
    "top-machine": ("top-machine-mask.png", 1085, 1080, [1]),
    "top-outline": ("top-full-mask.png", 1085, 1080, [1]),
    "oblique-machine": ("oblique-machine.png", 720, 416, [2, 4]),
    "oblique-outline": ("oblique-outline.png", 720, 416, [2, 4]),
    "front-machine": ("front_mask.png", 1833, 1146, [3]),
}
THRESHOLD = 0.90


def decode(path, width, height, channel):
    pipeline = ["-vf", "alphaextract"] if channel == "alpha" else []
    data = subprocess.check_output([FFMPEG, "-v", "error", "-i", str(path),
                   *pipeline, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"])
    # The PNG header carries the unscaled dimensions.
    with path.open("rb") as fh:
        header = fh.read(24)
    if tuple(int.from_bytes(header[offset:offset+4], "big") for offset in (16,20)) != (width,height):
        raise ValueError(f"Unexpected native dimensions in {path}")
    return np.frombuffer(data,np.uint8).reshape(height,width) > 127


def save_overlay(path, reference, model):
    height, width = reference.shape
    pixels = np.full((height,width,3), (19,23,28), dtype=np.uint8)
    pixels[reference & model] = (155,164,172)
    pixels[reference & ~model] = (236,80,59)
    pixels[model & ~reference] = (41,181,229)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
                    "-video_size", f"{width}x{height}", "-i", "-", "-frames:v", "1", str(path)],
                    input=pixels.tobytes(), check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("render_dir", type=Path)
    parser.add_argument("--report-dir", type=Path, default=ROOT / "verification")
    args = parser.parse_args()
    args.report_dir.mkdir(parents=True,exist_ok=True)
    checks = {}
    for name, (target,width,height,references) in CASES.items():
        ref = decode(ROOT / target,width,height,"gray")
        actual = decode(args.render_dir / f"{name}.png",width,height,"alpha")
        intersection = int(np.count_nonzero(ref & actual))
        union = int(np.count_nonzero(ref | actual))
        score = intersection / union
        checks[name] = dict(references=references, dimensions=[width,height],
                            reference_pixels=int(ref.sum()), rendered_pixels=int(actual.sum()),
                            intersection=intersection, union=union, iou=score, passed=score>=THRESHOLD)
        save_overlay(args.report_dir / f"{name}.png",ref,actual)
        print(f"{name:<18} {score:.4%} ({intersection:,}/{union:,})",flush=True)
    report = dict(metric="Intersection over union", alpha_threshold=127, threshold=THRESHOLD,
                  passed=all(item["passed"] for item in checks.values()), views=checks)
    (args.report_dir / "results.json").write_text(json.dumps(report,indent=2) + "\n")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
