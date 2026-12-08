"""
edge_hits_qa.py — Validador de margem segura (>= 4 px) para texturas e flipbooks 4x4/8x8 do Catalog RNG.
Garante que nenhum pixel opaco encoste nas bordas da imagem ou nas fronteiras entre células,
evitando "caixas quadradas" no Roblox ParticleEmitter e sangramento entre frames.

Uso:
  python .agents/skills/catalog-rng-vfx-upgrade/templates/edge_hits_qa.py --input assets/flipbooks/slash_body_4x4.png --grid 4 --margin 4
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from PIL import Image


def check_edge_hits(image_path: Path, grid: int, margin: int, alpha_threshold: int) -> list[str]:
    im = Image.open(image_path).convert("RGBA")
    width, height = im.size
    alpha = im.getchannel("A")
    px = alpha.load()
    if px is None:
        return ["Falha ao acessar canal alpha da imagem."]

    violations: list[str] = []

    def has_ink(x0: int, y0: int, x1: int, y1: int) -> tuple[int, int] | None:
        for y in range(max(0, y0), min(height, y1)):
            for x in range(max(0, x0), min(width, x1)):
                if px[x, y] > alpha_threshold:
                    return (x, y)
        return None

    # 1) Borda externa do sheet completo
    outer_checks = [
        ("outer-top", 0, 0, width, margin),
        ("outer-bottom", 0, height - margin, width, height),
        ("outer-left", 0, 0, margin, height),
        ("outer-right", width - margin, 0, width, height),
    ]
    for label, x0, y0, x1, y1 in outer_checks:
        hit = has_ink(x0, y0, x1, y1)
        if hit is not None:
            violations.append(f"{label} @ pixel {hit}")

    # 2) Bordas internas de cada celula (evita bleeding entre frames vizinhos)
    if grid > 1:
        if width % grid != 0 or height % grid != 0:
            violations.append(f"dimensoes {width}x{height} nao divisiveis exatamente por grid={grid}")
        else:
            cw = width // grid
            ch = height // grid
            for row in range(grid):
                for col in range(grid):
                    cx0 = col * cw
                    cy0 = row * ch
                    cx1 = cx0 + cw
                    cy1 = cy0 + ch
                    cell_checks = [
                        (f"cell({row},{col})-top", cx0, cy0, cx1, cy0 + margin),
                        (f"cell({row},{col})-bottom", cx0, cy1 - margin, cx1, cy1),
                        (f"cell({row},{col})-left", cx0, cy0, cx0 + margin, cy1),
                        (f"cell({row},{col})-right", cx1 - margin, cy0, cx1, cy1),
                    ]
                    for label, x0, y0, x1, y1 in cell_checks:
                        hit = has_ink(x0, y0, x1, y1)
                        if hit is not None:
                            violations.append(f"{label} @ pixel {hit}")

    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida margem livre de pixels para texturas/flipbooks VFX.")
    parser.add_argument("--input", required=True, help="Caminho do PNG (ex: assets/flipbooks/slash_4x4.png)")
    parser.add_argument("--grid", type=int, default=4, help="Divisao de grade (1=sprite unico, 4=4x4, 8=8x8)")
    parser.add_argument("--margin", type=int, default=4, help="Margem minima em pixels livres na borda (padrao: 4)")
    parser.add_argument("--alpha-threshold", type=int, default=2, help="Alpha maximo tolerado na borda (padrao: 2)")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.is_file():
        print(f"ERROR: arquivo nao encontrado: {path}", file=sys.stderr)
        return 2

    violations = check_edge_hits(path, args.grid, args.margin, args.alpha_threshold)
    if not violations:
        print(f'hits = edge_hits("{path.name}", {Image.open(path).width}) -> edge hits: none')
        return 0

    print(f"edge hits: {len(violations)} violacao(oes) em {path.name}:")
    for item in violations[:20]:
        print(f"  - {item}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
