"""
make_review_sheet.py — Monta o contact sheet 3x2 dark-studio de Staging/Preview.
Executado com o Python do sistema (Pillow instalado) ou como fallback do blender_preview.py.

Uso:
  python assets/scripts/make_review_sheet.py <preview_dir>
"""

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def load_font(size: int):
    candidates = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\consola.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def load_bold_font(size: int):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\consolab.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return load_font(size)


def build_sheet(preview_dir: str) -> str:
    manifest_path = os.path.join(preview_dir, "manifest.json")
    qa_path = os.path.join(preview_dir, "qa_report.json")

    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"manifest.json não encontrado em {preview_dir}")

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    qa = manifest.get("qa") or {}
    if not qa and os.path.exists(qa_path):
        with open(qa_path, "r", encoding="utf-8") as f:
            qa = json.load(f)

    name = manifest.get("name", os.path.basename(preview_dir))
    mode = manifest.get("mode", "model")
    views = manifest.get("views", [])

    cols = 3
    rows = max(1, math.ceil(len(views) / cols))
    pad = 24
    gap = 18
    cell_w = 512
    cell_h = 512
    header_h = 112

    total_w = pad * 2 + cols * cell_w + (cols - 1) * gap
    total_h = pad * 2 + header_h + rows * cell_h + (rows - 1) * gap

    sheet = Image.new("RGBA", (total_w, total_h), (14, 16, 24, 255))
    draw = ImageDraw.Draw(sheet)

    font_title = load_bold_font(28)
    font_sub = load_font(17)
    font_badge = load_bold_font(18)
    font_label = load_bold_font(18)

    # Header card
    draw.rounded_rectangle(
        [pad, pad, total_w - pad, pad + header_h - 14],
        radius=12,
        fill=(22, 26, 38, 255),
        outline=(54, 66, 94, 255),
        width=2,
    )

    total_tris = qa.get("total_triangles", 0)
    budget = qa.get("recommended_budget", 4000)
    budget_ok = bool(qa.get("budget_ok", False))
    non_man = qa.get("non_manifold_edges", 0)
    missing_uv = len(qa.get("missing_uv_meshes", []))
    unapplied = len(qa.get("unapplied_scale_meshes", []))
    bounds = qa.get("bounds_size_blender_units", [0, 0, 0])

    qa_pass = budget_ok and non_man == 0 and missing_uv == 0 and unapplied == 0
    badge_text = "QA PASS" if qa_pass else "QA CHECK"
    badge_bg = (28, 138, 78, 255) if qa_pass else (196, 56, 56, 255)

    draw.text((pad + 20, pad + 14), f"STAGING PREVIEW  |  {name.upper()}  ({mode})", font=font_title, fill=(242, 246, 255, 255))
    metrics_line = (
        f"Tris: {total_tris:,} / {budget:,}   |   "
        f"Non-Manifold: {non_man}   |   "
        f"Missing UV: {missing_uv}   |   "
        f"Unapplied Scale: {unapplied}   |   "
        f"Bounds (studs): {bounds[0]} x {bounds[1]} x {bounds[2]}"
    )
    draw.text((pad + 20, pad + 54), metrics_line, font=font_sub, fill=(176, 192, 224, 255))

    bx1 = total_w - pad - 150
    by1 = pad + 22
    draw.rounded_rectangle([bx1, by1, total_w - pad - 20, by1 + 44], radius=8, fill=badge_bg)
    draw.text((bx1 + 26, by1 + 11), badge_text, font=font_badge, fill=(255, 255, 255, 255))

    grid_top = pad + header_h
    for idx, item in enumerate(views):
        label, img_path = item[0], item[1]
        if not os.path.isabs(img_path):
            img_path = os.path.join(preview_dir, os.path.basename(img_path))

        c = idx % cols
        r = idx // cols
        x0 = pad + c * (cell_w + gap)
        y0 = grid_top + r * (cell_h + gap)
        x1 = x0 + cell_w
        y1 = y0 + cell_h

        draw.rounded_rectangle(
            [x0, y0, x1, y1],
            radius=10,
            fill=(20, 23, 34, 255),
            outline=(52, 62, 88, 255),
            width=2,
        )

        if os.path.exists(img_path):
            im = Image.open(img_path).convert("RGBA")
            im.thumbnail((cell_w - 16, cell_h - 54), Image.Resampling.LANCZOS)
            px = x0 + (cell_w - im.width) // 2
            py = y0 + 8 + (cell_h - 50 - im.height) // 2
            sheet.alpha_composite(im, (px, py))
        else:
            draw.text((x0 + 24, y0 + cell_h // 2 - 10), f"Missing: {os.path.basename(img_path)}", font=font_sub, fill=(220, 90, 90, 255))

        draw.rectangle([x0 + 2, y1 - 40, x1 - 2, y1 - 2], fill=(26, 30, 44, 255))
        draw.text((x0 + 16, y1 - 31), label, font=font_label, fill=(235, 240, 255, 255))

    out_path = os.path.join(preview_dir, f"{name}_{mode}_sheet.png" if mode != "model" else f"{name}_review_sheet.png")
    sheet.save(out_path, "PNG")
    print(f"[make_review_sheet] Saved: {out_path}")
    return out_path


def main():
    if len(sys.argv) < 2:
        print("Uso: python make_review_sheet.py <preview_dir>")
        sys.exit(1)
    build_sheet(sys.argv[1])


if __name__ == "__main__":
    main()
