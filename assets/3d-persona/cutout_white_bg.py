#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clean flood-fill white background cutout for 3D persona characters.
Usage:
    python3 cutout_white_bg.py input.jpg output.png [--trim-bottom 14] [--tol 24] [--feather 14]
"""
import argparse
from collections import deque
from PIL import Image


def cutout_white_bg(src_path, dst_path, trim_bottom=14, tol=24, feather=14, pad=12):
    img = Image.open(src_path).convert("RGBA")
    w, h = img.size
    if trim_bottom > 0 and h > trim_bottom + 40:
        img = img.crop((0, 0, w, h - trim_bottom))
        w, h = img.size

    px = img.load()
    visited = bytearray(w * h)
    q = deque()

    def is_bg(r, g, b):
        return (255 - min(r, g, b)) < tol and (max(r, g, b) - min(r, g, b)) < 16

    for x in range(w):
        for y in (0, h - 1):
            if is_bg(*px[x, y][:3]):
                idx = y * w + x
                if not visited[idx]:
                    visited[idx] = 1
                    q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg(*px[x, y][:3]):
                idx = y * w + x
                if not visited[idx]:
                    visited[idx] = 1
                    q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx] and is_bg(*px[nx, ny][:3]):
                    visited[idx] = 1
                    q.append((nx, ny))

    minx, miny, maxx, maxy = w, h, 0, 0
    for y in range(h):
        row = y * w
        for x in range(w):
            r, g, b, a = px[x, y]
            if visited[row + x]:
                dist = 255 - min(r, g, b)
                na = 0 if dist <= tol - feather else int(255 * (dist - (tol - feather)) / float(feather))
                px[x, y] = (r, g, b, min(a, max(0, min(255, na))))
            else:
                if x < minx:
                    minx = x
                if y < miny:
                    miny = y
                if x > maxx:
                    maxx = x
                if y > maxy:
                    maxy = y

    box = (max(0, minx - pad), max(0, miny - pad), min(w, maxx + pad), min(h, maxy + pad))
    out = img.crop(box)
    out.save(dst_path)
    return out.size


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cut out pure white background from 3D persona image.")
    parser.add_argument("src", help="Input image path (.jpg/.png)")
    parser.add_argument("dst", help="Output transparent PNG path")
    parser.add_argument("--trim-bottom", type=int, default=14, help="Pixels to trim from bottom edge before cutout")
    parser.add_argument("--tol", type=int, default=24, help="White background tolerance")
    parser.add_argument("--feather", type=int, default=14, help="Soft edge feather range")
    args = parser.parse_args()
    size = cutout_white_bg(args.src, args.dst, trim_bottom=args.trim_bottom, tol=args.tol, feather=args.feather)
    print(f"Saved transparent cutout {args.dst} ({size[0]}x{size[1]})")
