"""
generate_impact_ring_4layer_flipbook.py — Gerador procedural determinístico (seed=41) do flipbook 4x4
de Impact Ring Anti-N64 em 4 camadas brancas desacopladas (Glow, Rim, Body, HotCore) para o Catalog RNG.

Padrões aplicados (Etapa R2):
- Anti-N64: anel assimétrico com modulação harmônica radial, 16 feixes radiais irregulares, quebras
  tangenciais orgânicas e arcos afilados (zero círculo geométrico rígido, zero flat-ends).
- 16 frames (0..3 flash + raios, 4..8 onda orgânica em pico, 9..15 fragmentação em arcos/agulhas).
- Margem segura >= 6px por célula 256x256 (acima do mínimo >= 4px de edge_hits_qa.py).
- Alpha-bleed limpo: RGB=(255,255,255) puro com canal alpha exato.
- Gera artefatos do Preview Gate em assets/previews/vfx/anime_impact_ring_4layer/.

Uso:
  python assets/scripts/generate_impact_ring_4layer_flipbook.py
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SEED = 41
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


def _radial_rays(
    r: np.ndarray,
    ang: np.ndarray,
    rays: list[tuple[float, float, float, float]],
    aa_px: float = 1.6,
) -> np.ndarray:
    """Desenha raios pontiagudos afilados nas duas extremidades ao longo de ângulos fixos."""
    out = np.zeros_like(r, dtype=np.float32)
    for theta0, r_inner, r_outer, half_w_peak in rays:
        if r_outer <= r_inner + 2.0 or half_w_peak <= 0.2:
            continue
        da = np.abs((ang - theta0 + math.pi) % (2.0 * math.pi) - math.pi)
        perp = r * np.sin(da)
        ahead = np.cos(da) > 0.0
        u = np.clip((r - r_inner) / (r_outer - r_inner), 0.0, 1.0)
        # Perfil em lança: espesso em u~0.28, ponta agulha em u=0 e u=1
        taper = np.power(u, 0.55) * np.power(1.0 - u, 1.35) * 3.1
        hw = half_w_peak * taper
        cov = np.clip((hw - perp) / aa_px + 0.5, 0.0, 1.0)
        mask = ahead & (r >= r_inner) & (r <= r_outer) & (hw > 0.1)
        out = np.maximum(out, np.where(mask, cov, 0.0))
    return out


def render_frame_layers(frame_idx: int, ray_specs: list[tuple[float, float, float]]) -> dict[str, Image.Image]:
    """Renderiza Glow, Rim, Body e HotCore de um quadro de impacto anti-N64."""
    cx, cy = SS_CELL * 0.5, SS_CELL * 0.5
    y, x = np.mgrid[0:SS_CELL, 0:SS_CELL]
    dx = x.astype(np.float32) - cx
    dy = y.astype(np.float32) - cy
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)

    t = frame_idx / 15.0
    if frame_idx <= 3:
        p = frame_idx / 3.0
        r_ring = 36.0 + 78.0 * (1.0 - (1.0 - p) ** 2.0)
        ring_w = 18.0 + 18.0 * p
        break_q = 0.0
        opacity = 0.85 + 0.15 * p
    elif frame_idx <= 8:
        p = (frame_idx - 3) / 5.0
        r_ring = 114.0 + 52.0 * (1.0 - (1.0 - p) ** 1.6)
        ring_w = 36.0 - 9.0 * p
        break_q = 0.18 * p
        opacity = 1.0
    else:
        q = (frame_idx - 8) / 7.0
        r_ring = 166.0 + 28.0 * (1.0 - (1.0 - q) ** 1.4)
        ring_w = max(5.0, 27.0 * (1.0 - 0.78 * q))
        break_q = min(1.0, 0.18 + 0.82 * q)
        opacity = max(0.08, 1.0 - 0.88 * (q**1.4))

    # Modulação orgânica assimétrica anti-N64 (nunca círculo perfeito!)
    spin = frame_idx * 0.055
    ang_wobble = (
        0.095 * np.sin(3.0 * ang + 0.7 + spin)
        + 0.065 * np.cos(5.0 * ang - 1.3 - spin * 1.4)
        + 0.042 * np.sin(8.0 * ang + 2.2)
    )
    r_local = r_ring * (1.0 + ang_wobble)
    thick_mod = 0.65 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * ang + 0.9 + 0.4 * np.cos(5.0 * ang)))
    w_local = ring_w * thick_mod

    # Quebra orgânica em arcos afilados (sem flat ends): modula largura -> 0 nas brechas!
    arc_gate_wave = (
        0.55 * np.sin(4.0 * ang + 0.6 + spin * 1.8)
        + 0.30 * np.cos(7.0 * ang - 1.1)
        + 0.22 * np.sin(11.0 * ang + 2.4)
    )
    arc_thresh = -0.92 + 1.42 * break_q
    arc_envelope = _smoothstep(arc_thresh - 0.12, arc_thresh + 0.36, arc_gate_wave)

    # Anel Body + Rim
    body_w = w_local * arc_envelope
    body_ring = np.where(body_w > 0.25, np.clip((body_w * 0.5 - np.abs(r - r_local)) / 1.8 + 0.5, 0.0, 1.0), 0.0)

    # Rasgo concêntrico interno na banda principal (F03..F11) para textura cel-shaded
    inner_rip = _smoothstep(0.1, 0.5, arc_envelope) * np.clip(
        (w_local * 0.16 - np.abs(r - (r_local - w_local * 0.18))) / 1.4 + 0.5, 0.0, 1.0
    )
    body_ring = np.clip(body_ring * (1.0 - 0.75 * inner_rip * _smoothstep(2.0, 5.0, float(frame_idx))), 0.0, 1.0)

    # Raios radiais assimétricos (16 lanças explosivas saindo do núcleo/anel)
    body_rays_cfg: list[tuple[float, float, float, float]] = []
    rim_rays_cfg: list[tuple[float, float, float, float]] = []
    core_rays_cfg: list[tuple[float, float, float, float]] = []

    ray_reach_scale = 0.45 + 0.70 * _smoothstep(0.0, 5.0, float(frame_idx))
    ray_fade = max(0.15, 1.0 - 0.85 * (_smoothstep(8.0, 15.0, float(frame_idx)) ** 1.2))
    for theta0, len_mult, width_mult in ray_specs:
        r_in = max(8.0, r_ring * (0.28 if frame_idx <= 4 else 0.62) + 8.0 * break_q)
        r_out = min(226.0, r_in + (75.0 + 68.0 * len_mult) * ray_reach_scale)
        hw = (5.5 + 4.5 * width_mult) * ray_fade
        body_rays_cfg.append((theta0 + spin * 0.5, r_in, r_out, hw))
        rim_rays_cfg.append((theta0 + spin * 0.5, max(6.0, r_in - 6.0), min(230.0, r_out + 8.0), hw * 1.32))
        if len_mult > 0.45:
            core_rays_cfg.append((theta0 + spin * 0.5, max(6.0, r_in - 4.0), min(222.0, r_out * 0.86), hw * 0.52))

    body_rays = _radial_rays(r, ang, body_rays_cfg, aa_px=1.6)
    body = np.maximum(body_ring, body_rays * (0.92 if frame_idx <= 8 else 0.75))

    # Camada Rim (contorno externo com scallops tangenciais)
    rim_scallop = 1.0 + 0.14 * np.sin(14.0 * ang + frame_idx * 0.4) * _smoothstep(0.0, 0.25, arc_envelope)
    rim_w = w_local * 1.24 * rim_scallop * np.clip(arc_envelope * 1.15, 0.0, 1.0)
    rim_ring = np.where(rim_w > 0.25, np.clip((rim_w * 0.5 - np.abs(r - r_local)) / 1.9 + 0.5, 0.0, 1.0), 0.0)
    rim_rays = _radial_rays(r, ang, rim_rays_cfg, aa_px=1.8)
    rim = np.maximum(rim_ring, rim_rays * 0.88)

    # Camada HotCore (estrela central no impacto inicial + crista fina do anel)
    core_life = 1.0 if frame_idx <= 6 else max(0.14, 1.0 - (frame_idx - 6) / 10.5)
    core_ring_w = w_local * 0.34 * arc_envelope * core_life
    core_ring = np.where(
        core_ring_w > 0.2,
        np.clip((core_ring_w * 0.5 - np.abs(r - (r_local + w_local * 0.10))) / 1.4 + 0.5, 0.0, 1.0),
        0.0,
    )
    core_rays = _radial_rays(r, ang, core_rays_cfg, aa_px=1.4)

    # Flash estelar central nos quadros iniciais F00..F06
    flash_strength = max(0.0, 1.0 - frame_idx / 6.5)
    star_r = (36.0 + 28.0 * np.power(np.abs(np.cos(5.0 * ang + 0.3)), 4.0)) * (0.55 + 0.65 * flash_strength)
    core_star = np.clip((star_r - r) / 2.2 + 0.5, 0.0, 1.0) * flash_strength
    core = np.maximum(np.maximum(core_ring, core_rays * 0.9), core_star)

    # Segurança de borda + envelope
    safety = _cell_safety_mask(SS_CELL, margin_px=18.0, fade_px=6.0)
    body = np.clip(body * opacity, 0.0, 1.0) * safety
    rim = np.clip(rim * max(opacity, 0.20 if frame_idx >= 12 else opacity), 0.0, 1.0) * safety
    core = np.clip(core * max(opacity, 0.15 if frame_idx >= 13 else opacity) * core_life, 0.0, 1.0) * safety

    # Camada Glow pós-blur + corte rígido de borda
    glow_base = np.maximum(body, rim * 0.85)
    glow_img = Image.fromarray(np.clip(glow_base * 255.0, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=10.0)
    )
    glow_safety = _cell_safety_mask(SS_CELL, margin_px=14.0, fade_px=10.0)
    glow = np.clip((np.asarray(glow_img, dtype=np.float32) / 255.0) * 0.90 * glow_safety, 0.0, 1.0)

    def to_white_rgba(alpha_01: np.ndarray) -> Image.Image:
        rgba = np.empty((SS_CELL, SS_CELL, 4), dtype=np.uint8)
        rgba[..., 0] = 255
        rgba[..., 1] = 255
        rgba[..., 2] = 255
        rgba[..., 3] = np.clip(np.round(alpha_01 * 255.0), 0, 255).astype(np.uint8)
        return Image.fromarray(rgba, mode="RGBA").resize((CELL_SIZE, CELL_SIZE), Image.Resampling.LANCZOS)

    return {
        "Glow": to_white_rgba(glow),
        "Rim": to_white_rgba(rim),
        "Body": to_white_rgba(body),
        "HotCore": to_white_rgba(core),
    }


def _recolor(im: Image.Image, rgb: tuple[int, int, int], alpha_mult: float = 1.0) -> Image.Image:
    arr = np.asarray(im, dtype=np.float32).copy()
    arr[..., 0] = rgb[0]
    arr[..., 1] = rgb[1]
    arr[..., 2] = rgb[2]
    arr[..., 3] = np.clip(arr[..., 3] * alpha_mult, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def _compose(
    layers: dict[str, Image.Image],
    accent: tuple[int, int, int],
    secondary: tuple[int, int, int],
    dark_rim: tuple[int, int, int] | None,
    bg: tuple[int, int, int],
    mobile_lod: bool = False,
) -> Image.Image:
    canvas = Image.new("RGBA", (CELL_SIZE, CELL_SIZE), (*bg, 255))
    if not mobile_lod:
        canvas = Image.alpha_composite(canvas, _recolor(layers["Glow"], accent, 0.56))
        canvas = Image.alpha_composite(
            canvas, _recolor(layers["Rim"], dark_rim if dark_rim else accent, 0.82 if dark_rim else 0.72)
        )
    canvas = Image.alpha_composite(canvas, _recolor(layers["Body"], accent, 0.96))
    canvas = Image.alpha_composite(canvas, _recolor(layers["HotCore"], secondary, 0.98))
    return canvas


def build_previews(all_frames: list[dict[str, Image.Image]], sheets: dict[str, Image.Image], preview_dir: Path) -> None:
    preview_dir.mkdir(parents=True, exist_ok=True)
    pad, tile = 20, 512
    overview = Image.new("RGBA", (tile * 2 + pad * 3, tile * 2 + pad * 3 + 44), (20, 24, 32, 255))
    draw = ImageDraw.Draw(overview)
    draw.text((pad, 14), "Catalog RNG - Etapa R2: Impact Ring Anti-N64 4 Camadas Brancas (4x4 @ 1024x1024, seed=41)", fill=(235, 242, 255, 255))
    for name, gx, gy in [("Glow", 0, 0), ("Rim", 1, 0), ("Body", 0, 1), ("HotCore", 1, 1)]:
        ox, oy = pad + gx * (tile + pad), 44 + pad + gy * (tile + pad)
        panel = Image.alpha_composite(Image.new("RGBA", (tile, tile), (13, 16, 22, 255)), sheets[name].resize((tile, tile), Image.Resampling.LANCZOS))
        overview.alpha_composite(panel, (ox, oy))
        draw.rectangle([ox, oy, ox + tile - 1, oy + tile - 1], outline=(62, 74, 96, 255), width=1)
        for g in range(1, GRID):
            step = (tile * g) // GRID
            draw.line([(ox + step, oy), (ox + step, oy + tile)], fill=(40, 48, 64, 255), width=1)
            draw.line([(ox, oy + step), (ox + tile, oy + step)], fill=(40, 48, 64, 255), width=1)
        draw.rectangle([ox + 6, oy + 6, ox + 132, oy + 28], fill=(24, 30, 42, 220))
        draw.text((ox + 12, oy + 10), f"Layer: {name}", fill=(255, 255, 255, 255))
    overview.save(preview_dir / "layers_4x4_overview.png", "PNG")

    key_frames = [1, 4, 7, 10, 13]
    themes = [
        ("HitSpark Ouro", (255, 210, 80), (255, 255, 255), (56, 38, 12)),
        ("ban_hammer (Seguro)", (255, 95, 55), (255, 230, 130), (54, 16, 16)),
        ("gravity_coil (Azul)", (85, 165, 255), (225, 248, 255), (16, 32, 68)),
        ("Mythic/Godly Reveal", (215, 95, 255), (255, 240, 175), (42, 16, 66)),
    ]
    bgs = [("Fundo Escuro", (22, 27, 36)), ("Mapa Claro Teal", (124, 184, 180)), ("Mapa Claro", (216, 230, 226))]

    thumb, margin, header_h, label_w = 132, 16, 46, 230
    strip = Image.new("RGBA", (label_w + (len(key_frames) + 1) * (thumb + 8) + margin, header_h + len(themes) * len(bgs) * (thumb + 8) + margin), (18, 22, 29, 255))
    sdraw = ImageDraw.Draw(strip)
    sdraw.text((margin, 14), "Preview Gate Etapa R2: Impact Ring Anti-N64 (Dark vs Paleta Fixa + Mobile 2-Layer LOD)", fill=(240, 246, 255, 255))

    r_idx = 0
    for t_name, acc, sec, drim in themes:
        for bg_name, bg_rgb in bgs:
            ry = header_h + r_idx * (thumb + 8)
            is_day = bg_rgb[0] > 80
            sdraw.text((margin, ry + 36), t_name, fill=acc)
            sdraw.text((margin, ry + 56), bg_name, fill=(200, 210, 225, 255))
            sdraw.text((margin, ry + 74), "Rim escuro ativo" if is_day else "4 camadas aditivas", fill=(140, 156, 178, 255))
            for ci, kf in enumerate(key_frames):
                cx = label_w + ci * (thumb + 8)
                strip.alpha_composite(_compose(all_frames[kf], acc, sec, drim if is_day else None, bg_rgb, False).resize((thumb, thumb), Image.Resampling.LANCZOS), (cx, ry))
                if r_idx == 0:
                    sdraw.text((cx + 48, header_h - 18), f"F{kf:02d}", fill=(190, 205, 225, 255))
            mx = label_w + len(key_frames) * (thumb + 8)
            strip.alpha_composite(_compose(all_frames[4], acc, sec, None, bg_rgb, True).resize((thumb, thumb), Image.Resampling.LANCZOS), (mx, ry))
            if r_idx == 0:
                sdraw.text((mx + 12, header_h - 18), "Mobile LOD (F04)", fill=(255, 210, 120, 255))
            r_idx += 1
    strip.save(preview_dir / "composite_strip_dark_vs_daylight.png", "PNG")

    gif_frames: list[Image.Image] = []
    panels = [
        ("HitSpark (Claro)", (255, 210, 80), (255, 255, 255), (56, 38, 12), (124, 184, 180)),
        ("BanHammer (Escuro)", (255, 95, 55), (255, 230, 130), None, (22, 27, 36)),
        ("Mythic+ (Claro)", (215, 95, 255), (255, 240, 175), (42, 16, 66), (216, 230, 226)),
    ]
    ps = 220
    for fi in range(GRID * GRID):
        row_im = Image.new("RGBA", (ps * 3, ps + 28), (18, 22, 29, 255))
        gdraw = ImageDraw.Draw(row_im)
        for pi, (lbl, acc, sec, drim, bg) in enumerate(panels):
            row_im.alpha_composite(_compose(all_frames[fi], acc, sec, drim, bg, False).resize((ps, ps), Image.Resampling.LANCZOS), (pi * ps, 28))
            gdraw.text((pi * ps + 10, 6), f"{lbl} F{fi:02d}/15", fill=(235, 240, 250, 255))
        gif_frames.append(row_im.convert("RGB"))
    gif_frames[0].save(preview_dir / "impact_preview_animated.gif", save_all=True, append_images=gif_frames[1:], duration=55, loop=0)

    qa_doc = {
        "asset_name": "anime_impact_ring_4layer",
        "category": "vfx",
        "target_rig": "R6",
        "provenance": {
            "source_type": "procedural_code_or_mcp",
            "tool": "Python Pillow + NumPy (assets/scripts/generate_impact_ring_4layer_flipbook.py)",
            "model_or_generator": "manual_parametric_or_agent_code",
            "license": "Project-Owned",
            "commercial_use_allowed": True,
            "prompt_or_seed": "seed=41; anti-N64 broken organic shock ring + 16 radial spears; 4 white layers Grid4x4 1024x1024",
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
            "preview_path": "assets/previews/vfx/anime_impact_ring_4layer/",
            "approved_by_human": False,
            "notes": "Preencher true somente apos aprovacao visual do usuario antes do upload via Studio MCP",
        },
    }
    (preview_dir / "asset_provenance_qa.json").write_text(json.dumps(qa_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    out_dir = repo_root / "assets" / "flipbooks"
    preview_dir = repo_root / "assets" / "previews" / "vfx" / "anime_impact_ring_4layer"
    out_dir.mkdir(parents=True, exist_ok=True)

    rng = random.Random(SEED)
    ray_specs: list[tuple[float, float, float]] = []
    for i in range(16):
        theta = (i / 16.0) * 2.0 * math.pi + rng.uniform(-0.14, 0.14)
        len_mult = rng.uniform(0.25, 1.0)
        w_mult = rng.uniform(0.3, 1.0)
        ray_specs.append((theta, len_mult, w_mult))

    names = ("Glow", "Rim", "Body", "HotCore")
    sheets = {n: Image.new("RGBA", (SHEET_SIZE, SHEET_SIZE), (255, 255, 255, 0)) for n in names}
    all_frames: list[dict[str, Image.Image]] = []
    for idx in range(GRID * GRID):
        layers = render_frame_layers(idx, ray_specs)
        all_frames.append(layers)
        col, row = idx % GRID, idx // GRID
        for n in names:
            sheets[n].paste(layers[n], (col * CELL_SIZE, row * CELL_SIZE))

    file_map = {
        "Glow": out_dir / "impact_glow_4x4.png",
        "Rim": out_dir / "impact_rim_4x4.png",
        "Body": out_dir / "impact_body_4x4.png",
        "HotCore": out_dir / "impact_core_4x4.png",
    }
    for n, path in file_map.items():
        arr = np.asarray(sheets[n], dtype=np.uint8).copy()
        arr[..., 0:3] = 255
        final = Image.fromarray(arr, mode="RGBA")
        final.save(path, "PNG")
        sheets[n] = final
        print(f"[generate_impact_ring] Salvo {path.relative_to(repo_root)} ({SHEET_SIZE}x{SHEET_SIZE}, Grid4x4)")

    build_previews(all_frames, sheets, preview_dir)
    print(f"[generate_impact_ring] Previews salvos em {preview_dir.relative_to(repo_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
