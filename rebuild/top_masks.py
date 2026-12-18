"""Rasterize the hand-annotated footprint of the image-1 physical model."""

import argparse
import json
from math import cos, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw


def rasterize(annotation_path: Path, output_dir: Path) -> None:
    data = json.loads(annotation_path.read_text())
    width, height = data["canvas"]
    rim = data["outer_rim"]
    center_x, center_y = rim["center"]
    perimeter = []
    for index, radius in enumerate(rim["radii"]):
        angle = radians(index * rim["step_degrees"])
        perimeter.append((center_x + radius * sin(angle), center_y - radius * cos(angle)))

    full = Image.new("L", (width, height))
    ImageDraw.Draw(full).polygon(perimeter, fill=255)
    machine = full.copy()
    draw = ImageDraw.Draw(machine)
    for snow_bay in data["snow_bays_clockwise"]:
        draw.polygon([tuple(point) for point in snow_bay], fill=0)

    output_dir.mkdir(parents=True, exist_ok=True)
    full.save(output_dir / "top-full-mask.png")
    machine.save(output_dir / "top-machine-mask.png")


if __name__ == "__main__":
    project = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotation", type=Path, default=project / "top-annotation.json")
    parser.add_argument("--output", type=Path, default=project)
    args = parser.parse_args()
    rasterize(args.annotation, args.output)
