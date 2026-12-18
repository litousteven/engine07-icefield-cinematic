"""Rasterize the close reference silhouette and review its traced boundary."""

import json
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    directory = Path(__file__).resolve().parent
    annotation = json.loads((directory / "front_outline.json").read_text())
    reference = Image.open(directory / annotation["source"]).convert("RGB")
    if reference.size != tuple(annotation["native_size"]):
        raise ValueError(f"Unexpected reference size: {reference.size}")

    width, height = reference.size
    trace_width, trace_height = annotation["annotation_size"]
    points = [
        (round(x * (width - 1) / (trace_width - 1)),
         round(y * (height - 1) / (trace_height - 1)))
        for x, y in annotation["outline"]
    ]
    mask = Image.new("L", reference.size)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    mask.save(directory / "front_mask.png")

    review = reference.copy()
    ImageDraw.Draw(review).line(points + [points[0]], fill=(45, 239, 153), width=3)
    review.thumbnail((1374, 859))
    review.save(directory / "front_trace.png")


if __name__ == "__main__":
    main()
