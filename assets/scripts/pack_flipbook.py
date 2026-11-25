"""
pack_flipbook.py — Empacota uma sequência de frames PNG transparentes (renderizados do Blender)
em uma sprite sheet 1024x1024 (Grid 2x2, 4x4 ou 8x8) pronta para ParticleEmitter.FlipbookLayout no Roblox.

Uso:
  python assets/scripts/pack_flipbook.py --input assets/previews/vfx/nova_frames --output assets/flipbooks/nova_4x4.png --grid 4
"""

import argparse
import glob
import os
from PIL import Image


def parse_args():
    parser = argparse.ArgumentParser(description="Empacota sequência PNG em Flipbook 1024x1024 para Roblox ParticleEmitter.")
    parser.add_argument("--input", required=True, help="Pasta com os frames PNG ordenados alfabeticamente")
    parser.add_argument("--output", required=True, help="Caminho de saída do PNG (ex: assets/flipbooks/fire_4x4.png)")
    parser.add_argument("--grid", type=int, choices=[2, 4, 8], default=4, help="Layout da grade (2=2x2, 4=4x4, 8=8x8)")
    parser.add_argument("--size", type=int, default=1024, help="Resolução final quadrada (máximo recomendado Roblox: 1024)")
    return parser.parse_args()


def pack_flipbook(input_dir: str, output_path: str, grid: int, sheet_size: int):
    frames = sorted(glob.glob(os.path.join(input_dir, "*.png")))
    expected = grid * grid
    if not frames:
        raise FileNotFoundError(f"Nenhum PNG encontrado em: {input_dir}")

    # Reamostra uniformemente se houver mais frames que células
    if len(frames) > expected:
        indices = [round(i * (len(frames) - 1) / (expected - 1)) for i in range(expected)]
        frames = [frames[i] for i in indices]

    cell = sheet_size // grid
    sheet = Image.new("RGBA", (sheet_size, sheet_size), (0, 0, 0, 0))

    for idx, fpath in enumerate(frames[:expected]):
        col = idx % grid
        row = idx // grid
        im = Image.open(fpath).convert("RGBA")
        im = im.resize((cell, cell), Image.Resampling.LANCZOS)
        sheet.alpha_composite(im, (col * cell, row * cell))

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    sheet.save(output_path, "PNG")
    print(f"[pack_flipbook] Gerado {output_path} ({sheet_size}x{sheet_size}, Grid{grid}x{grid}, {min(len(frames), expected)} frames)")


def main():
    args = parse_args()
    pack_flipbook(args.input, args.output, args.grid, args.size)


if __name__ == "__main__":
    main()
