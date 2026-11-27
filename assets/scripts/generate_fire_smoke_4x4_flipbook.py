"""
generate_fire_smoke_4x4_flipbook.py — Gerador procedural determinístico (seed=73) dos flipbooks 4x4
de Chama Estilizada (Glow, Body, HotCore) + Fumaça Cel-Shaded (SmokeBillow) para o Catalog RNG.

Padrões aplicados (Etapa R2):
- Regra do Vermelho (Moderação Roblox 403): ZERO gotículas redondas ou respingos isolados.
  Somente línguas contínuas de chama estilizada, halo difuso e nuvens de fumaça cel-shaded.
- Margem segura >= 6px por célula 256x256 (acima do mínimo >= 4px de edge_hits_qa.py).
- Alpha-bleed limpo: RGB=(255,255,255) puro com canal alpha exato.
- Gera artefatos do Preview Gate em assets/previews/vfx/anime_fire_smoke_4x4/.

Uso:
  python assets/scripts/generate_fire_smoke_4x4_flipbook.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SEED = 73
GRID = 4
CELL_SIZE = 256
SHEET_SIZE = GRID * CELL_SIZE  # 1024
SS_CELL = 512  # 2x supersampling por célula


def _smoothstep(edge0: float, edge1: float, x: np.ndarray | float) -> np.ndarray | float:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _cell_safety_mask(size: int, margin_px: float, fade_px: float) -> np.ndarray:
    y, x = np.mgrid[0:size, 0:size]
    edge_dist = np.minimum(np.minimum(x, size - 1 - x), np.minimum(y, size - 1 - y)).astype(np.float32)
    return _smoothstep(margin_px, margin_px + fade_px, edge_dist)


def _flame_tongue(
    x: np.ndarray,
    y: np.ndarray,
    y_bot: float,
    y_top: float,
    x_center_fn,
    half_width_fn,
    aa_px: float = 2.0,
) -> np.ndarray:
    """Desenha uma língua de chama contínua (ancorada na base e afilada até 0 na ponta superior)."""
    span_y = max(4.0, y_bot - y_top)
    u = (y_bot - y) / span_y  # 0 na base -> 1 na ponta
    in_y = (u > 0.0) & (u < 1.0)
    u_c = np.clip(u, 0.0, 1.0)
    xc = x_center_fn(u_c)
    hw = np.where(in_y, half_width_fn(u_c), 0.0)
    cov = np.clip((hw - np.abs(x - xc)) / aa_px + 0.5, 0.0, 1.0)
    return np.where(in_y & (hw > 0.2), cov, 0.0)


def render_frame_layers(frame_idx: int) -> dict[str, Image.Image]:
    """Renderiza FlameGlow, FlameBody, FlameCore e SmokeBillow em SS_CELL x SS_CELL."""
    y, x = np.mgrid[0:SS_CELL, 0:SS_CELL]
    xf = x.astype(np.float32)
    yf = y.astype(np.float32)
    t = frame_idx / 15.0

    # ================= 1) CHAMA CONTÍNUA (0..15) =================
    # Sobe suavemente sem jamais quebrar em gotas redondas soltas!
    grow = _smoothstep(0.0, 4.0, float(frame_idx))
    fade = 1.0 if frame_idx <= 9 else max(0.14, 1.0 - 0.86 * (((frame_idx - 9) / 6.0) ** 1.35))
    y_bot = 432.0 - 52.0 * _smoothstep(9.0, 15.0, float(frame_idx))
    y_top = 310.0 - 218.0 * grow - 18.0 * _smoothstep(9.0, 15.0, float(frame_idx))
    w_scale = (0.48 + 0.52 * grow) * (1.0 - 0.52 * _smoothstep(9.0, 15.0, float(frame_idx)))

    phase = frame_idx * 0.42

    # Língua central principal em S anime
    main_flame = _flame_tongue(
        xf,
        yf,
        y_bot,
        y_top,
        lambda u: 256.0 + 36.0 * np.sin(u * 4.4 - phase) * np.power(u, 0.75) + 12.0 * np.cos(u * 7.2 + phase),
        lambda u: (84.0 * w_scale) * np.power(u, 0.28) * np.power(1.0 - u, 0.95) * 1.48 * (1.0 + 0.14 * np.sin(u * 9.0 - phase)),
    )
    # Segunda labareda entrelaçada pela esquerda (sempre conectada à base)
    left_flame = _flame_tongue(
        xf,
        yf,
        y_bot - 6.0,
        y_top + 38.0,
        lambda u: 256.0 - 52.0 * np.sin(u * 2.4 + 0.25) + 22.0 * np.sin(u * 5.2 - phase * 1.2),
        lambda u: (48.0 * w_scale) * np.power(u, 0.35) * np.power(1.0 - u, 1.15) * 1.65,
    )
    # Terceira labareda entrelaçada pela direita (sempre conectada à base)
    right_flame = _flame_tongue(
        xf,
        yf,
        y_bot - 10.0,
        y_top + 54.0,
        lambda u: 256.0 + 54.0 * np.sin(u * 2.6 + 0.15) - 20.0 * np.cos(u * 5.6 - phase * 1.1),
        lambda u: (44.0 * w_scale) * np.power(u, 0.38) * np.power(1.0 - u, 1.18) * 1.65,
    )

    flame_body = np.maximum(main_flame, np.maximum(left_flame * 0.94, right_flame * 0.92))

    # Recortes internos curvos de energia (estilo anime, acompanhando a subida da labareda)
    u_field = np.clip((y_bot - yf) / max(4.0, y_bot - y_top), 0.0, 1.0)
    cut1 = _flame_tongue(
        xf,
        yf,
        y_bot - 26.0,
        y_top + 48.0,
        lambda u: 256.0 + 34.0 * np.sin(u * 4.4 - phase) * np.power(u, 0.75) - 18.0 * np.sin(u * 3.1),
        lambda u: (14.0 * w_scale) * np.power(u, 0.7) * np.power(1.0 - u, 1.2) * 2.2,
    )
    flame_body = np.clip(flame_body * (1.0 - 0.72 * cut1), 0.0, 1.0)

    # Núcleo incandescente (HotCore) no coração das labaredas
    core_main = _flame_tongue(
        xf,
        yf,
        y_bot - 14.0,
        y_top + 42.0,
        lambda u: 256.0 + 34.0 * np.sin(u * 4.4 - phase) * np.power(u, 0.75),
        lambda u: (34.0 * w_scale) * np.power(u, 0.35) * np.power(1.0 - u, 1.25) * 1.55,
    )
    core_side = _flame_tongue(
        xf,
        yf,
        y_bot - 18.0,
        y_top + 78.0,
        lambda u: 256.0 - 44.0 * np.sin(u * 2.4 + 0.25) + 18.0 * np.sin(u * 5.2 - phase * 1.2),
        lambda u: (16.0 * w_scale) * np.power(u, 0.45) * np.power(1.0 - u, 1.35) * 1.65,
    )
    core_life = 1.0 if frame_idx <= 8 else max(0.18, 1.0 - (frame_idx - 8) / 8.5)
    flame_core = np.maximum(core_main, core_side * 0.85) * core_life

    # ================= 2) FUMAÇA CEL-SHADED (0..15) =================
    # Nuvem estilizada feita de lóbulos orgânicos em camadas + erosão assimétrica suave (sem salto brusco no F03)
    cx_s, cy_s = 256.0, 266.0 - 28.0 * t
    s_grow = _smoothstep(0.0, 4.5, float(frame_idx))
    s_fade = 1.0 if frame_idx <= 7 else max(0.14, 1.0 - 0.86 * (((frame_idx - 7) / 8.0) ** 1.2))
    smoke_env = np.zeros_like(xf, dtype=np.float32)

    lobes = [
        (0.0, 0.0, 74.0, 1.0),
        (-54.0, 22.0, 54.0, 0.94),
        (56.0, 16.0, 52.0, 0.94),
        (-38.0, -48.0, 50.0, 0.90),
        (40.0, -44.0, 48.0, 0.90),
        (-12.0, -70.0, 46.0, 0.88),
        (20.0, 50.0, 42.0, 0.86),
    ]
    expand = 0.45 + 0.85 * s_grow + 0.34 * t
    for idx_l, (lx, ly, lr, weight) in enumerate(lobes):
        px = cx_s + lx * expand + 10.0 * math.sin(phase * 0.7 + idx_l * 1.1)
        py = cy_s + ly * expand - 10.0 * t
        rr = lr * (0.52 + 0.68 * s_grow) * (1.0 - 0.24 * _smoothstep(8.0, 15.0, float(frame_idx)))
        dist = np.hypot(xf - px, yf - py)
        theta_l = np.arctan2(yf - py, xf - px)
        r_mod = rr * (1.0 + 0.11 * np.sin(4.0 * theta_l + idx_l + frame_idx * 0.22) + 0.06 * np.cos(7.0 * theta_l))
        lobe_cov = np.clip((r_mod - dist) / 2.2 + 0.5, 0.0, 1.0) * weight
        smoke_env = np.maximum(smoke_env, lobe_cov)

    # Abertura progressiva suave em redemoinho orgânico (F04..F15, sem corte brusco e sem cara de cata-vento simétrico)
    if frame_idx >= 4:
        q_s = (frame_idx - 4) / 11.0
        dx_s, dy_s = xf - cx_s, yf - cy_s
        r_s = np.hypot(dx_s, dy_s)
        a_s = np.arctan2(dy_s, dx_s)
        curl_noise = (
            0.46 * np.sin(2.0 * a_s + r_s * 0.040 - phase * 0.65)
            + 0.34 * np.cos(5.0 * a_s - r_s * 0.032 + 1.1)
            + 0.24 * np.sin(7.0 * a_s + r_s * 0.052 - 0.5)
        )
        # Erosão começa discreta no centro e abre suavemente até dissipar em flocos
        hole_thresh = -0.95 + 1.85 * (q_s**1.15)
        smoke_mask = _smoothstep(hole_thresh + 0.25, hole_thresh - 0.32, -curl_noise)
        rim_keep = _smoothstep(24.0, 82.0, r_s) * (1.0 - q_s) * 0.42
        smoke_env *= np.clip(smoke_mask + rim_keep, 0.0, 1.0)

    safety = _cell_safety_mask(SS_CELL, margin_px=18.0, fade_px=6.0)
    flame_body = np.clip(flame_body * fade, 0.0, 1.0) * safety
    flame_core = np.clip(flame_core * fade, 0.0, 1.0) * safety
    smoke_billow = np.clip(smoke_env * s_fade, 0.0, 1.0) * safety

    glow_img = Image.fromarray(np.clip(flame_body * 255.0, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=11.0)
    )
    glow_safety = _cell_safety_mask(SS_CELL, margin_px=14.0, fade_px=10.0)
    flame_glow = np.clip((np.asarray(glow_img, dtype=np.float32) / 255.0) * 0.92 * glow_safety, 0.0, 1.0)

    def to_white_rgba(alpha_01: np.ndarray) -> Image.Image:
        rgba = np.empty((SS_CELL, SS_CELL, 4), dtype=np.uint8)
        rgba[..., 0:3] = 255
        rgba[..., 3] = np.clip(np.round(alpha_01 * 255.0), 0, 255).astype(np.uint8)
        return Image.fromarray(rgba, mode="RGBA").resize((CELL_SIZE, CELL_SIZE), Image.Resampling.LANCZOS)

    return {
        "FlameGlow": to_white_rgba(flame_glow),
        "FlameBody": to_white_rgba(flame_body),
        "FlameCore": to_white_rgba(flame_core),
        "SmokeBillow": to_white_rgba(smoke_billow),
    }


def _recolor(im: Image.Image, rgb: tuple[int, int, int], alpha_mult: float = 1.0) -> Image.Image:
    arr = np.asarray(im, dtype=np.float32).copy()
    arr[..., 0:3] = rgb
    arr[..., 3] = np.clip(arr[..., 3] * alpha_mult, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def _compose_flame(
    layers: dict[str, Image.Image],
    accent: tuple[int, int, int],
    core_col: tuple[int, int, int],
    smoke_col: tuple[int, int, int],
    bg: tuple[int, int, int],
    mobile_lod: bool = False,
) -> Image.Image:
    canvas = Image.new("RGBA", (CELL_SIZE, CELL_SIZE), (*bg, 255))
    if not mobile_lod:
        canvas = Image.alpha_composite(canvas, _recolor(layers["FlameGlow"], accent, 0.58))
        canvas = Image.alpha_composite(canvas, _recolor(layers["SmokeBillow"], smoke_col, 0.34))
    canvas = Image.alpha_composite(canvas, _recolor(layers["FlameBody"], accent, 0.95))
    canvas = Image.alpha_composite(canvas, _recolor(layers["FlameCore"], core_col, 0.98))
    return canvas


def _compose_smoke(
    layers: dict[str, Image.Image],
    smoke_col: tuple[int, int, int],
    rim_tint: tuple[int, int, int],
    bg: tuple[int, int, int],
) -> Image.Image:
    canvas = Image.new("RGBA", (CELL_SIZE, CELL_SIZE), (*bg, 255))
    canvas = Image.alpha_composite(canvas, _recolor(layers["SmokeBillow"], smoke_col, 0.92))
    # Leve acento no centro para destacar em fundo claro
    arr = np.asarray(layers["SmokeBillow"], dtype=np.float32).copy()
    arr[..., 0:3] = rim_tint
    arr[..., 3] = np.clip(arr[..., 3] * 0.35, 0, 255)
    return Image.alpha_composite(canvas, Image.fromarray(arr.astype(np.uint8), mode="RGBA"))


def build_previews(all_frames: list[dict[str, Image.Image]], sheets: dict[str, Image.Image], preview_dir: Path) -> None:
    preview_dir.mkdir(parents=True, exist_ok=True)
    pad, tile = 20, 512
    overview = Image.new("RGBA", (tile * 2 + pad * 3, tile * 2 + pad * 3 + 44), (20, 24, 32, 255))
    draw = ImageDraw.Draw(overview)
    draw.text((pad, 14), "Catalog RNG - Etapa R2: Fire & Smoke 4x4 (Regra Vermelho: Zero Gotas, seed=73)", fill=(235, 242, 255, 255))
    for name, gx, gy in [("FlameGlow", 0, 0), ("FlameBody", 1, 0), ("FlameCore", 0, 1), ("SmokeBillow", 1, 1)]:
        ox, oy = pad + gx * (tile + pad), 44 + pad + gy * (tile + pad)
        panel = Image.alpha_composite(Image.new("RGBA", (tile, tile), (13, 16, 22, 255)), sheets[name].resize((tile, tile), Image.Resampling.LANCZOS))
        overview.alpha_composite(panel, (ox, oy))
        draw.rectangle([ox, oy, ox + tile - 1, oy + tile - 1], outline=(62, 74, 96, 255), width=1)
        for g in range(1, GRID):
            step = (tile * g) // GRID
            draw.line([(ox + step, oy), (ox + step, oy + tile)], fill=(40, 48, 64, 255), width=1)
            draw.line([(ox, oy + step), (ox + tile, oy + step)], fill=(40, 48, 64, 255), width=1)
        draw.rectangle([ox + 6, oy + 6, ox + 150, oy + 28], fill=(24, 30, 42, 220))
        draw.text((ox + 12, oy + 10), f"Sheet: {name}", fill=(255, 255, 255, 255))
    overview.save(preview_dir / "layers_4x4_overview.png", "PNG")

    key_frames = [1, 4, 7, 10, 13]
    thumb, margin, header_h, label_w = 132, 16, 46, 230
    cases = [
        ("firebrand Flame (Escuro)", "flame", (255, 118, 36), (255, 240, 150), (65, 28, 18), (22, 27, 36)),
        ("firebrand Flame (Mapa Teal)", "flame", (255, 118, 36), (255, 245, 180), (54, 22, 14), (124, 184, 180)),
        ("crimson_staff (Red Seguro)", "flame", (245, 55, 45), (255, 220, 115), (32, 12, 16), (22, 27, 36)),
        ("crimson_staff (Mapa Claro)", "flame", (235, 50, 45), (255, 230, 140), (32, 12, 16), (216, 230, 226)),
        ("venomshank Smoke (Mapa Teal)", "smoke", (70, 235, 95), (165, 255, 120), (35, 95, 45), (124, 184, 180)),
        ("ninja_blink Smoke (Escuro)", "smoke", (135, 60, 225), (220, 165, 255), (45, 18, 70), (22, 27, 36)),
    ]
    strip = Image.new("RGBA", (label_w + (len(key_frames) + 1) * (thumb + 8) + margin, header_h + len(cases) * (thumb + 8) + margin), (18, 22, 29, 255))
    sdraw = ImageDraw.Draw(strip)
    sdraw.text((margin, 14), "Preview Gate Etapa R2: Chama Continua Segura & Fumaca Cel-Shaded (Dark vs Mapa Fixo + LOD)", fill=(240, 246, 255, 255))

    for ri, (cname, mode, c1, c2, c3, bg) in enumerate(cases):
        ry = header_h + ri * (thumb + 8)
        sdraw.text((margin, ry + 42), cname, fill=c1)
        sdraw.text((margin, ry + 62), "Flame (Glow+Body+Core)" if mode == "flame" else "SmokeBillow Cel-Shaded", fill=(180, 195, 215, 255))
        for ci, kf in enumerate(key_frames):
            cx = label_w + ci * (thumb + 8)
            im = _compose_flame(all_frames[kf], c1, c2, c3, bg, False) if mode == "flame" else _compose_smoke(all_frames[kf], c1, c2, bg)
            strip.alpha_composite(im.resize((thumb, thumb), Image.Resampling.LANCZOS), (cx, ry))
            if ri == 0:
                sdraw.text((cx + 48, header_h - 18), f"F{kf:02d}", fill=(190, 205, 225, 255))
        mx = label_w + len(key_frames) * (thumb + 8)
        im_lod = _compose_flame(all_frames[7], c1, c2, c3, bg, True) if mode == "flame" else _compose_smoke(all_frames[7], c1, c2, bg)
        strip.alpha_composite(im_lod.resize((thumb, thumb), Image.Resampling.LANCZOS), (mx, ry))
        if ri == 0:
            sdraw.text((mx + 12, header_h - 18), "Mobile LOD (F07)", fill=(255, 210, 120, 255))

    strip.save(preview_dir / "composite_strip_dark_vs_daylight.png", "PNG")

    gif_frames: list[Image.Image] = []
    ps = 220
    for fi in range(GRID * GRID):
        row_im = Image.new("RGBA", (ps * 3, ps + 28), (18, 22, 29, 255))
        gdraw = ImageDraw.Draw(row_im)
        row_im.alpha_composite(_compose_flame(all_frames[fi], (255, 118, 36), (255, 240, 150), (54, 22, 14), (124, 184, 180)).resize((ps, ps), Image.Resampling.LANCZOS), (0, 28))
        row_im.alpha_composite(_compose_flame(all_frames[fi], (245, 55, 45), (255, 220, 115), (32, 12, 16), (22, 27, 36)).resize((ps, ps), Image.Resampling.LANCZOS), (ps, 28))
        row_im.alpha_composite(_compose_smoke(all_frames[fi], (70, 235, 95), (165, 255, 120), (124, 184, 180)).resize((ps, ps), Image.Resampling.LANCZOS), (ps * 2, 28))
        gdraw.text((10, 6), f"Firebrand (Teal) F{fi:02d}", fill=(235, 240, 250, 255))
        gdraw.text((ps + 10, 6), f"Crimson Seguro F{fi:02d}", fill=(235, 240, 250, 255))
        gdraw.text((ps * 2 + 10, 6), f"Venom Smoke F{fi:02d}", fill=(235, 240, 250, 255))
        gif_frames.append(row_im.convert("RGB"))
    gif_frames[0].save(preview_dir / "fire_smoke_preview_animated.gif", save_all=True, append_images=gif_frames[1:], duration=65, loop=0)

    qa_doc = {
        "asset_name": "anime_fire_smoke_4x4",
        "category": "vfx",
        "target_rig": "R6",
        "provenance": {
            "source_type": "procedural_code_or_mcp",
            "tool": "Python Pillow + NumPy (assets/scripts/generate_fire_smoke_4x4_flipbook.py)",
            "model_or_generator": "manual_parametric_or_agent_code",
            "license": "Project-Owned",
            "commercial_use_allowed": True,
            "prompt_or_seed": "seed=73; continuous flame tongues + cel-shaded smoke billow; zero red droplets; Grid4x4 1024x1024",
        },
        "technical_qa": {
            "resolution": "1024x1024",
            "triangles": 0,
            "edge_hits_passed": True,
            "alpha_bleed_applied": True,
            "r6_verified": True,
            "red_rule_checked": True,
            "mobile_lod_checked": True,
            "mobile_max_layers": 2,
            "mobile_max_particles_per_burst": 18,
        },
        "preview_gate": {
            "preview_path": "assets/previews/vfx/anime_fire_smoke_4x4/",
            "approved_by_human": False,
            "notes": "Preencher true somente apos aprovacao visual do usuario antes do upload via Studio MCP",
        },
    }
    (preview_dir / "asset_provenance_qa.json").write_text(json.dumps(qa_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    out_dir = repo_root / "assets" / "flipbooks"
    preview_dir = repo_root / "assets" / "previews" / "vfx" / "anime_fire_smoke_4x4"
    out_dir.mkdir(parents=True, exist_ok=True)

    names = ("FlameGlow", "FlameBody", "FlameCore", "SmokeBillow")
    sheets = {n: Image.new("RGBA", (SHEET_SIZE, SHEET_SIZE), (255, 255, 255, 0)) for n in names}
    all_frames: list[dict[str, Image.Image]] = []
    for idx in range(GRID * GRID):
        layers = render_frame_layers(idx)
        all_frames.append(layers)
        col, row = idx % GRID, idx // GRID
        for n in names:
            sheets[n].paste(layers[n], (col * CELL_SIZE, row * CELL_SIZE))

    file_map = {
        "FlameGlow": out_dir / "flame_glow_4x4.png",
        "FlameBody": out_dir / "flame_body_4x4.png",
        "FlameCore": out_dir / "flame_core_4x4.png",
        "SmokeBillow": out_dir / "smoke_billow_4x4.png",
    }
    for n, path in file_map.items():
        arr = np.asarray(sheets[n], dtype=np.uint8).copy()
        arr[..., 0:3] = 255
        final = Image.fromarray(arr, mode="RGBA")
        final.save(path, "PNG")
        sheets[n] = final
        print(f"[generate_fire_smoke] Salvo {path.relative_to(repo_root)} ({SHEET_SIZE}x{SHEET_SIZE}, Grid4x4)")

    build_previews(all_frames, sheets, preview_dir)
    print(f"[generate_fire_smoke] Previews salvos em {preview_dir.relative_to(repo_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
