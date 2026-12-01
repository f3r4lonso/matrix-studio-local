#!/usr/bin/env python3
"""Remove backgrounds from sprites with rembg and save RGBA PNGs.

Run with the isolated environment:
    Data/Engines/rembg/venv/bin/python scripts/remove_bg.py IMG... -o OUT_DIR

Models are stored in Data/Models/BackgroundRemoval (downloaded on first use).
isnet-anime suits cartoon and pixel art; isnet-general-use and birefnet-general
suit more realistic images. --hard gives 1-bit alpha for pixel art.
"""
import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault('U2NET_HOME', str(ROOT / 'Data/Models/BackgroundRemoval'))

from PIL import Image  # noqa: E402
from rembg import new_session, remove  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inputs', nargs='+', type=Path)
    ap.add_argument('-o', '--output', type=Path, required=True)
    ap.add_argument('--model', default='isnet-anime')
    ap.add_argument('--hard', action='store_true', help='binary alpha (pixel art)')
    ap.add_argument('--luma', action='store_true',
                    help='no AI: alpha from brightness, for glowing VFX generated on a dark background')
    ap.add_argument('--trim', type=int, default=None, metavar='PAD',
                    help='crop to the subject leaving PAD transparent pixels')
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    session = None if args.luma else new_session(args.model)
    for path in args.inputs:
        if args.luma:
            rgb = Image.open(path).convert('RGB')
            # Brightest channel as alpha; un-premultiply so colours stay saturated over any background.
            alpha = rgb.convert('HSV').getchannel('V').point(lambda v: min(255, max(0, (v - 24) * 255 // 200)))
            out = Image.new('RGB', rgb.size)
            px, ap_, src = out.load(), alpha.load(), rgb.load()
            for y in range(rgb.height):
                for x in range(rgb.width):
                    a = ap_[x, y]
                    px[x, y] = tuple(min(255, c * 255 // a) for c in src[x, y]) if a else (0, 0, 0)
            out.putalpha(alpha)
        else:
            out = remove(Image.open(path).convert('RGB'), session=session)
        if args.hard:
            out.putalpha(out.getchannel('A').point(lambda a: 255 if a >= 128 else 0))
        if args.trim is not None and (box := out.getchannel('A').getbbox()):
            p = args.trim
            out = out.crop((max(0, box[0] - p), max(0, box[1] - p), min(out.width, box[2] + p), min(out.height, box[3] + p)))
        target = args.output / f'{path.stem}_nobg.png'
        out.save(target)
        print(target)


if __name__ == '__main__':
    main()
