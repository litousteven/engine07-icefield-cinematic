"""Encode a rendered PNG frame sequence into an H.264 MP4 (no system ffmpeg needed).

Run with uv:
    uv run --python 3.12 --with av --with pillow python scripts/encode_video.py \
        --frames-dir /tmp/wee_frames_main --output preview_wee_dynamic_map.mp4 --fps 24
"""

import argparse
import os

import av
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames-dir', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--crf', type=int, default=20)
    ap.add_argument('--start', type=int, default=1)
    ap.add_argument('--end', type=int, default=0)
    args = ap.parse_args()

    files = sorted(f for f in os.listdir(args.frames_dir)
                   if f.startswith('wee_') and f.endswith('.png'))
    if args.end:
        files = [f for f in files if args.start < int(f[4:8]) <= args.end]
    elif args.start > 1:
        files = [f for f in files if int(f[4:8]) >= args.start]
    if not files:
        raise SystemExit('no frames found in ' + args.frames_dir)
    first = Image.open(os.path.join(args.frames_dir, files[0]))
    width, height = first.size
    container = av.open(args.output, mode='w')
    stream = container.add_stream('libx264', rate=args.fps)
    stream.width = width
    stream.height = height
    stream.pix_fmt = 'yuv420p'
    stream.options = {'crf': str(args.crf), 'preset': 'medium'}
    count = 0
    for name in files:
        img = Image.open(os.path.join(args.frames_dir, name)).convert('RGB')
        if img.size != (width, height):
            img = img.resize((width, height))
        frame = av.VideoFrame.from_image(img)
        for packet in stream.encode(frame):
            container.mux(packet)
        count += 1
    for packet in stream.encode():
        container.mux(packet)
    container.close()
    print(f'ENCODED {count} frames @ {args.fps}fps {width}x{height} -> {args.output}')


if __name__ == '__main__':
    main()
