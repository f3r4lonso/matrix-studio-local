#!/usr/bin/env python3
"""Convert generated images into real pixel art or a PS1-style low-res look.

pixel: downscale to a small grid, limit the palette, upscale with nearest neighbour.
ps1:   downscale, apply the PlayStation's 4x4 ordered dither and 15-bit colour
       (5 bits per channel), upscale with nearest neighbour.

Transparent PNGs keep a hard 1-bit alpha so sprites stay crisp.
"""
import argparse
from pathlib import Path

from PIL import Image

# Dither matrix used by the PlayStation GPU (values added before truncating to 5 bits).
PS1_DITHER = [[-4, 0, -3, 1], [2, -2, 3, -1], [-3, 1, -4, 0], [3, -1, 2, -2]]


def downscale(img, size):
    w, h = img.size
    k = size / max(w, h)
    return img.resize((max(1, round(w * k)), max(1, round(h * k))), Image.Resampling.BOX)


def hard_alpha(img):
    if img.mode != 'RGBA':
        return img.convert('RGB'), None
    alpha = img.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
    return img.convert('RGB'), alpha


def pixel(img, size, colors, dither):
    small, alpha = hard_alpha(downscale(img, size))
    quant = small.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                           dither=Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE)
    out = quant.convert('RGB')
    if alpha is not None:
        out.putalpha(alpha)
    return out


def ps1(img, size, colors):
    small, alpha = hard_alpha(downscale(img, size))
    if colors:
        small = small.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                               dither=Image.Dither.NONE).convert('RGB')
    px = small.load()
    w, h = small.size
    for y in range(h):
        for x in range(w):
            d = PS1_DITHER[y % 4][x % 4]
            px[x, y] = tuple((min(255, max(0, c + d)) >> 3) << 3 for c in px[x, y])
    if alpha is not None:
        small.putalpha(alpha)
    return small


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inputs', nargs='+', type=Path)
    ap.add_argument('-o', '--output', type=Path, required=True, help='output directory')
    ap.add_argument('--mode', choices=('pixel', 'ps1'), default='pixel')
    ap.add_argument('--size', type=int, default=96, help='longest side of the pixel grid (default 96)')
    ap.add_argument('--colors', type=int, default=24, help='palette size; 0 = no limit in ps1 mode')
    ap.add_argument('--dither', action='store_true', help='Floyd-Steinberg dithering in pixel mode')
    ap.add_argument('--scale', type=int, default=4, help='nearest-neighbour preview scale; 1 = native')
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for path in args.inputs:
        img = Image.open(path)
        img = img.convert('RGBA') if 'A' in img.getbands() else img.convert('RGB')
        out = ps1(img, args.size, args.colors) if args.mode == 'ps1' else pixel(img, args.size, args.colors, args.dither)
        if args.scale > 1:
            out = out.resize((out.width * args.scale, out.height * args.scale), Image.Resampling.NEAREST)
        target = args.output / f'{path.stem}_{args.mode}{args.size}.png'
        out.save(target)
        print(target)


if __name__ == '__main__':
    main()
