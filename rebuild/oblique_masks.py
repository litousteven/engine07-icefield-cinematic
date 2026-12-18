"""Rasterize the traced 720×416 reference. Requires Pillow."""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


def draw_masks():
    folder = Path(__file__).resolve().parent
    annotation = json.loads((folder / "oblique-annotation.json").read_text())
    source = Image.open(folder / annotation["source"]).convert("RGB")
    if source.size != tuple(annotation["size"]):
        raise ValueError(f"Unexpected size {source.size}")

    def trace(draw, points, fill):
        draw.polygon([tuple(point) for point in points], fill=fill)

    outline = Image.new("L", source.size)
    trace(ImageDraw.Draw(outline), annotation["outer"], 255)
    outline.save(folder / "oblique-outline.png")

    machine = outline.copy()
    machine_draw = ImageDraw.Draw(machine)
    for bay in annotation["bays"]:
        trace(machine_draw, bay, 0)
    machine.save(folder / "oblique-machine.png")

    # Add a one-pixel boundary around the traced regions for visual review.
    from PIL import ImageChops, ImageFilter
    boundary = ImageChops.subtract(machine.filter(ImageFilter.MaxFilter(3)), machine)
    overlay = Image.composite(Image.new("RGB", source.size, "#32d6c1"), source, boundary)
    overlay.save(folder / "oblique-trace.png")


if __name__ == "__main__":
    draw_masks()
