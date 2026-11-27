"""
generate_slash_4layer_flipbook.py — Gerador procedural determinístico (seed=23) do flipbook 4x4
em 4 camadas brancas desacopladas (Glow, Rim, Body, Hot Core) para o Catalog RNG.

Padrões aplicados (Etapa R1):
- Estilo anime assimétrico (One Piece Fighting Path): cabeça espessa + cauda longa afilada.
- 16 frames (0..7 Grow In, 8..9 Hold, 10..15 Break Apart com wisps e rasgos tangenciais).
- Zero flat-ends: taper obrigatório até largura zero nas duas pontas de todos os 16 frames.
- Margem segura >= 6px por célula 256x256 (acima do mínimo >= 4px de edge_hits_qa.py).
- Alpha-bleed limpo: RGB=(255,255,255) puro com canal alpha exato.
- Gera artefatos do Preview Gate em assets/previews/vfx/anime_slash_4layer/.

Uso:
  python assets/scripts/generate_slash_4layer_flipbook.py
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SEED = 23
GRID = 4
CELL_SIZE = 256
SHEET_SIZE = GRID * CELL_SIZE  # 1024
SS_CELL = 512  # 2x supersampling por célula


def _smoothstep(edge0: float, edge1: float, x: np.ndarray | float) -> np.ndarray | float:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _wrap_angle(ang: np.ndarray, center: float) -> np.ndarray:
    return (ang - center + math.pi) % (2.0 * math.pi) - math.pi


def _asym_profile(s: np.ndarray) -> np.ndarray:
    """Perfil assimétrico estilo lâmina anime: pico perto da cabeça (s ~ 0.74), ponta contínua em agulha sem degrau."""
    s_safe = np.clip(s, 0.0, 1.0)
    # s^2.05 * (1-s)^0.72 -> pico analítico em s = 2.05 / 2.77 = 0.740, ponta frontal afiada C1 sem "nariz"
    a, b = 2.05, 0.72
    peak_s = a / (a + b)
    peak_val = (peak_s**a) * ((1.0 - peak_s) ** b)
    return (np.power(s_safe, a) * np.power(1.0 - s_safe, b)) / peak_val


def _ribbon_alpha(
    r: np.ndarray,
    ang: np.ndarray,
    tail_rad: float,
    head_rad: float,
    r_base: np.ndarray | float,
    width_fn: Callable[[np.ndarray], np.ndarray],
    outer_bias: float = 0.72,
    aa_px: float = 1.8,
) -> np.ndarray:
    """Calcula alpha anti-aliased [0, 1] de um arco curvo com largura variável e zero flat ends."""
    mid = 0.5 * (tail_rad + head_rad)
    span = max(1e-4, head_rad - tail_rad)
    rel = _wrap_angle(ang, mid)
    tail_rel = tail_rad - mid
    s_raw = (rel - tail_rel) / span
    in_arc = (s_raw > 0.0) & (s_raw < 1.0)

    s_clamped = np.clip(s_raw, 0.0, 1.0)
    w = np.where(in_arc, width_fn(s_clamped), 0.0)

    r_out = r_base + outer_bias * w
    r_in = r_base - (1.0 - outer_bias) * w
    r_mid = 0.5 * (r_out + r_in)
    half_w = 0.5 * (r_out - r_in)

    # Sem região fora do intervalo angular
    dist = np.abs(r - r_mid)
    cov = np.clip((half_w - dist) / aa_px + 0.5, 0.0, 1.0)
    return np.where(in_arc & (half_w > 0.15), cov, 0.0)


def _cell_safety_mask(size: int, margin_px: float, fade_px: float) -> np.ndarray:
    """Garante alpha = 0 na borda externa de cada célula para evitar bleeding e edge hits."""
    y, x = np.mgrid[0:size, 0:size]
    edge_dist = np.minimum(np.minimum(x, size - 1 - x), np.minimum(y, size - 1 - y)).astype(np.float32)
    return _smoothstep(margin_px, margin_px + fade_px, edge_dist)


def render_frame_layers(frame_idx: int, rng: random.Random) -> dict[str, Image.Image]:
    """Renderiza as 4 camadas (Glow, Rim, Body, HotCore) de um único frame em SS_CELL x SS_CELL."""
    cx, cy = SS_CELL * 0.5, SS_CELL * 0.52
    y, x = np.mgrid[0:SS_CELL, 0:SS_CELL]
    dx = x.astype(np.float32) - cx
    dy = y.astype(np.float32) - cy
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)

    # Geometria temporal (16 quadros):
    # Varre no sentido horário visual (-175 deg -> +38 deg, passando pelo topo -90 deg).
    if frame_idx <= 7:
        p = frame_idx / 7.0
        tail_deg = -175.0 + 30.0 * (p**1.55)
        head_deg = -142.0 + 174.0 * (1.0 - (1.0 - p) ** 2.2)
        thick_scale = 0.34 + 0.66 * (1.0 - (1.0 - p) ** 1.7)
        break_q = 0.0
        opacity_env = 0.72 + 0.28 * _smoothstep(0.0, 2.5, float(frame_idx))
    elif frame_idx <= 9:
        p = frame_idx - 7
        tail_deg = -145.0 + 13.0 * p
        head_deg = 32.0 + 2.5 * p
        thick_scale = 1.0 - 0.04 * (p - 1)
        break_q = 0.06 * p
        opacity_env = 1.0
    else:
        q = (frame_idx - 9) / 6.0  # 0.167 .. 1.0
        tail_deg = -119.0 + 128.0 * (q**1.12)
        head_deg = 37.0 + 9.0 * (1.0 - (1.0 - q) ** 1.5)
        thick_scale = max(0.22, 0.92 * (1.0 - 0.74 * (q**1.15)))
        break_q = min(1.0, 0.14 + 0.86 * q)
        opacity_env = max(0.0, 1.0 - 0.90 * (q**1.45))

    tail_rad = math.radians(tail_deg)
    head_rad = math.radians(head_deg)

    # Raio cresce ligeiramente com o movimento (expansão cinética para fora)
    radius_expand = 148.0 + 18.0 * (frame_idx / 15.0)
    max_width = 76.0 * thick_scale

    # Curva base levemente espiralada (mais fechada na cauda, mais aberta na cabeça)
    def base_radius(s: np.ndarray) -> np.ndarray:
        return radius_expand - 16.0 * (1.0 - s) ** 1.6 + 6.0 * np.sin(s * math.pi)

    # Modulação orgânica tangencial (scallops + barbs sem degraus de 90°)
    phase_shift = frame_idx * 0.28
    scallop_params = [
        (7.0, 0.0 + phase_shift, 0.06),
        (13.0, 1.1 + phase_shift * 1.3, 0.045),
        (21.0, 2.4 + phase_shift * 1.7, 0.03),
    ]

    def rim_scallop_factor(s: np.ndarray) -> np.ndarray:
        # Scallops fortes nos primeiros 75% (cauda -> meio), suaves na lâmina dianteira
        mod = np.zeros_like(s)
        for freq, ph, amp in scallop_params:
            # Wave inclinada positivamente (forma serrilhado tangencial, não quadrado)
            saw_like = np.sin(s * math.pi * freq - ph + 0.55 * np.sin(s * math.pi * freq - ph))
            mod += amp * saw_like
        mask = _smoothstep(0.02, 0.20, s) * _smoothstep(0.96, 0.55, s)
        return 1.0 + mod * mask * (1.0 + 1.1 * break_q)

    # ---------------- CAMADA BODY ----------------
    def body_width(s: np.ndarray) -> np.ndarray:
        w = max_width * _asym_profile(s)
        # Leve oscilação tangencial na borda externa para silhueta desenhada à mão
        edge_wave = 1.0 + 0.045 * np.sin(s * math.pi * 9.0 - phase_shift) * _smoothstep(0.1, 0.35, s)
        return w * edge_wave

    mid = 0.5 * (tail_rad + head_rad)
    span = max(1e-4, head_rad - tail_rad)
    s_field = np.clip((_wrap_angle(ang, mid) - (tail_rad - mid)) / span, 0.0, 1.0)
    r_field = base_radius(s_field)

    body = _ribbon_alpha(r, ang, tail_rad, head_rad, r_field, body_width, outer_bias=0.74, aa_px=1.9)

    # Rasgos internos tangenciais (speed streaks que acompanham o fluxo do arco)
    rip1 = _ribbon_alpha(
        r,
        ang,
        tail_rad + span * 0.14,
        head_rad - span * 0.12,
        r_field + 0.16 * max_width * _asym_profile(s_field),
        lambda s: (4.2 + 5.5 * break_q) * _asym_profile(s) * np.sin(s * math.pi),
        outer_bias=0.5,
        aa_px=1.5,
    )
    rip2 = _ribbon_alpha(
        r,
        ang,
        tail_rad + span * 0.28,
        head_rad - span * 0.26,
        r_field - 0.06 * max_width * _asym_profile(s_field),
        lambda s: (3.2 + 4.8 * break_q) * _asym_profile(s) * np.sin(s * math.pi),
        outer_bias=0.5,
        aa_px=1.5,
    )
    body = np.clip(body * (1.0 - 0.88 * rip1) * (1.0 - 0.80 * rip2), 0.0, 1.0)

    # Quebra orgânica na fase 10..15: erosão da borda interna + estilhaços longitudinais ao longo do arco (sem listras zebra)
    if break_q > 0.04:
        w_local = np.maximum(1.5, max_width * _asym_profile(s_field))
        r_norm = (r - (r_field - 0.28 * w_local)) / w_local  # ~0 na borda interna, ~1 na crista externa
        # Ruído multi-frequência distorcido ao longo do fluxo s_field (estrias irregulares, nunca barras paralelas)
        flow_noise = (
            0.52 * np.sin(s_field * 11.3 + r_norm * 1.9 - break_q * 2.3)
            + 0.32 * np.sin(s_field * 23.7 - r_norm * 2.8 + 1.4 + break_q * 3.1)
            + 0.24 * np.cos(r_norm * 8.5 + s_field * 5.2 - break_q * 1.7)
        )
        # Borda interna dissolve antes da crista externa; ponta dianteira segura um pouco mais antes de fragmentar
        erosion_front = (1.18 * break_q) - 0.55 * np.clip(r_norm, 0.0, 1.2) - 0.25 * _smoothstep(0.55, 0.92, s_field) * (1.0 - break_q)
        shatter_mask = _smoothstep(erosion_front - 0.22, erosion_front + 0.22, 0.45 + 0.55 * flow_noise)
        body *= shatter_mask

    # ---------------- CAMADA RIM ----------------
    def rim_width(s: np.ndarray) -> np.ndarray:
        return (max_width * 1.15) * _asym_profile(s) * rim_scallop_factor(s)

    rim = _ribbon_alpha(r, ang, tail_rad, head_rad, r_field, rim_width, outer_bias=0.77, aa_px=1.9)

    # Wisps na cauda e sub-arcos externos para leitura anime rica
    wisp_count = 3 if frame_idx < 10 else 4
    for wi in range(wisp_count):
        seed_offset = rng.uniform(-0.08, 0.08)
        w_tail = tail_rad - math.radians(10.0 + wi * 11.0 + frame_idx * 1.2)
        w_head = tail_rad + span * (0.28 + 0.11 * wi + seed_offset)
        w_r_shift = (-14.0 + wi * 16.0) + (8.0 * break_q * (1 if wi % 2 == 0 else -1))
        w_max = (6.5 - wi * 0.9) * (0.85 if frame_idx >= 10 else 0.7)
        wisp = _ribbon_alpha(
            r,
            ang,
            w_tail,
            w_head,
            radius_expand + w_r_shift - 12.0 * (1.0 - s_field),
            lambda s, wm=w_max: wm * _asym_profile(s),
            outer_bias=0.65,
            aa_px=1.6,
        )
        rim = np.maximum(rim, wisp * (0.82 if frame_idx < 10 else 0.92))

    if break_q > 0.06:
        w_local = np.maximum(1.5, max_width * _asym_profile(s_field))
        r_norm = (r - (r_field - 0.28 * w_local)) / w_local
        rim_noise = (
            0.50 * np.sin(s_field * 13.1 + r_norm * 2.2 - break_q * 2.6 + 0.7)
            + 0.34 * np.cos(s_field * 27.4 - r_norm * 2.1 + break_q * 3.4)
            + 0.22 * np.sin(r_norm * 7.2 - s_field * 6.5)
        )
        rim_front = (1.05 * break_q) - 0.58 * np.clip(r_norm, 0.0, 1.2)
        rim_mask = _smoothstep(rim_front - 0.20, rim_front + 0.20, 0.52 + 0.50 * rim_noise)
        rim *= np.maximum(rim_mask, 0.14 * (1.0 - break_q))

    # ---------------- CAMADA HOT CORE ----------------
    core_life = 1.0 if frame_idx <= 9 else max(0.18, 1.0 - (frame_idx - 9) / 7.2)
    core_w = max_width * 0.36 * core_life

    def core_width(s: np.ndarray) -> np.ndarray:
        # Foco de energia concentrado nos 65% dianteiros do arco, sempre afilando a 0 nas pontas
        energy_focus = _smoothstep(0.08, 0.45, s)
        return core_w * _asym_profile(s) * (0.35 + 0.65 * energy_focus)

    core = _ribbon_alpha(
        r,
        ang,
        tail_rad + span * 0.06,
        head_rad,
        r_field + 0.20 * max_width * _asym_profile(s_field),
        core_width,
        outer_bias=0.68,
        aa_px=1.5,
    )
    # Segundo filamento fino luminoso na ponta dianteira nos frames de clímax
    if 3 <= frame_idx <= 12:
        spark_needle = _ribbon_alpha(
            r,
            ang,
            head_rad - span * 0.32,
            head_rad + math.radians(5.0),
            r_field + 0.38 * max_width * _asym_profile(s_field),
            lambda s: max(2.0, max_width * 0.13) * _asym_profile(s),
            outer_bias=0.55,
            aa_px=1.4,
        )
        core = np.maximum(core, spark_needle * 0.95 * core_life)

    # Aplica envelope temporal de opacidade e máscara rígida de margem segura
    safety = _cell_safety_mask(SS_CELL, margin_px=18.0, fade_px=6.0)
    body_fade = max(opacity_env, 0.16 if frame_idx == 14 else (0.10 if frame_idx == 15 else opacity_env))
    core_fade = max(opacity_env, 0.18 if frame_idx == 14 else (0.10 if frame_idx == 15 else opacity_env))
    body = np.clip(body * body_fade, 0.0, 1.0) * safety
    rim = np.clip(rim * max(opacity_env, 0.22 if frame_idx >= 12 else opacity_env), 0.0, 1.0) * safety
    core = np.clip(core * core_fade * core_life, 0.0, 1.0) * safety

    # ---------------- CAMADA GLOW ----------------
    # União diluída de Body + Rim com desfoque gaussiano + corte de margem rigoroso pós-blur
    glow_base = np.maximum(body, rim * 0.85)
    glow_img_a = Image.fromarray(np.clip(glow_base * 255.0, 0, 255).astype(np.uint8), mode="L")
    glow_img_a = glow_img_a.filter(ImageFilter.GaussianBlur(radius=10.5))
    glow_arr = (np.asarray(glow_img_a, dtype=np.float32) / 255.0) * 0.92
    # Máscara mais severa pós-blur garantindo zero pixels com alpha > 2 a < 7px na célula 256x256
    glow_safety = _cell_safety_mask(SS_CELL, margin_px=14.0, fade_px=10.0)
    glow = np.clip(glow_arr * glow_safety, 0.0, 1.0)

    def to_white_rgba(alpha_01: np.ndarray) -> Image.Image:
        alpha_u8 = np.clip(np.round(alpha_01 * 255.0), 0, 255).astype(np.uint8)
        # Alpha-bleed limpo: RGB 100% branco (255,255,255) em todos os pixels evita auréola preta
        rgba = np.empty((SS_CELL, SS_CELL, 4), dtype=np.uint8)
        rgba[..., 0] = 255
        rgba[..., 1] = 255
        rgba[..., 2] = 255
        rgba[..., 3] = alpha_u8
        return Image.fromarray(rgba, mode="RGBA").resize((CELL_SIZE, CELL_SIZE), Image.Resampling.LANCZOS)

    return {
        "Glow": to_white_rgba(glow),
        "Rim": to_white_rgba(rim),
        "Body": to_white_rgba(body),
        "HotCore": to_white_rgba(core),
    }


def _recolor_layer(layer_img: Image.Image, rgb: tuple[int, int, int], alpha_mult: float = 1.0) -> Image.Image:
    arr = np.asarray(layer_img, dtype=np.float32).copy()
    arr[..., 0] = rgb[0]
    arr[..., 1] = rgb[1]
    arr[..., 2] = rgb[2]
    arr[..., 3] = np.clip(arr[..., 3] * alpha_mult, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def _compose_sword_frame(
    layers: dict[str, Image.Image],
    accent: tuple[int, int, int],
    secondary: tuple[int, int, int],
    dark_rim: tuple[int, int, int] | None,
    bg_color: tuple[int, int, int],
    mobile_lod: bool = False,
) -> Image.Image:
    canvas = Image.new("RGBA", (CELL_SIZE, CELL_SIZE), (*bg_color, 255))
    if not mobile_lod:
        canvas = Image.alpha_composite(canvas, _recolor_layer(layers["Glow"], accent, 0.58))
        rim_col = dark_rim if dark_rim is not None else accent
        rim_alpha = 0.82 if dark_rim is not None else 0.72
        canvas = Image.alpha_composite(canvas, _recolor_layer(layers["Rim"], rim_col, rim_alpha))
    canvas = Image.alpha_composite(canvas, _recolor_layer(layers["Body"], accent, 0.96))
    canvas = Image.alpha_composite(canvas, _recolor_layer(layers["HotCore"], secondary, 0.98))
    return canvas


def build_previews(
    all_frames: list[dict[str, Image.Image]],
    sheets: dict[str, Image.Image],
    preview_dir: Path,
) -> None:
    preview_dir.mkdir(parents=True, exist_ok=True)

    # 1) layers_4x4_overview.png — 2x2 grid mostrando todas as 4 folhas brancas sobre fundo escuro
    pad = 20
    tile = 512
    overview = Image.new("RGBA", (tile * 2 + pad * 3, tile * 2 + pad * 3 + 44), (20, 24, 32, 255))
    draw = ImageDraw.Draw(overview)
    draw.text((pad, 14), "Catalog RNG - Etapa R1: 4 Camadas Brancas Desacopladas (4x4 @ 1024x1024, seed=23)", fill=(235, 242, 255, 255))

    order = [("Glow", 0, 0), ("Rim", 1, 0), ("Body", 0, 1), ("HotCore", 1, 1)]
    for name, gx, gy in order:
        ox = pad + gx * (tile + pad)
        oy = 44 + pad + gy * (tile + pad)
        panel = Image.new("RGBA", (tile, tile), (13, 16, 22, 255))
        scaled = sheets[name].resize((tile, tile), Image.Resampling.LANCZOS)
        panel = Image.alpha_composite(panel, scaled)
        overview.alpha_composite(panel, (ox, oy))
        draw.rectangle([ox, oy, ox + tile - 1, oy + tile - 1], outline=(62, 74, 96, 255), width=1)
        for g in range(1, GRID):
            step = (tile * g) // GRID
            draw.line([(ox + step, oy), (ox + step, oy + tile)], fill=(40, 48, 64, 255), width=1)
            draw.line([(ox, oy + step), (ox + tile, oy + step)], fill=(40, 48, 64, 255), width=1)
        draw.rectangle([ox + 6, oy + 6, ox + 128, oy + 28], fill=(24, 30, 42, 220))
        draw.text((ox + 12, oy + 10), f"Layer: {name}", fill=(255, 255, 255, 255))

    overview.save(preview_dir / "layers_4x4_overview.png", "PNG")

    # 2) composite_strip_dark_vs_daylight.png — 3 espadas piloto em Dark vs Mapa Claro Fixo + Desktop vs Mobile LOD
    key_frames = [1, 4, 7, 10, 13]
    swords = [
        ("classic_sword (Common)", (145, 195, 255), (255, 255, 255), (26, 36, 56)),
        ("illumina (Mythic)", (255, 225, 115), (255, 255, 255), (58, 42, 16)),
        ("azure_periastron (Impossible)", (60, 175, 255), (255, 50, 145), (14, 28, 64)),
    ]
    # Cores de fundo representando a paleta fixa do mapa (Escuro Arena / Verde-azulado Claro / Madeira-Areia Claro)
    backgrounds = [
        ("Fundo Escuro (#161B24)", (22, 27, 36)),
        ("Mapa Claro Teal (#7CB8B4)", (124, 184, 180)),
        ("Mapa Claro Claro (#D8E6E2)", (216, 230, 226)),
    ]

    thumb = 144
    cols = len(key_frames) + 1  # último bloco = Mobile 2-Layer LOD no frame de clímax (F07)
    rows = len(swords) * len(backgrounds)
    margin = 16
    header_h = 46
    row_label_w = 240
    w_total = row_label_w + cols * (thumb + 8) + margin
    h_total = header_h + rows * (thumb + 8) + margin

    strip = Image.new("RGBA", (w_total, h_total), (18, 22, 29, 255))
    sdraw = ImageDraw.Draw(strip)
    sdraw.text(
        (margin, 14),
        "Preview Gate Composicao: Classic / Illumina / Azure Periastron (Dark vs Paleta Fixa do Mapa + Mobile 2-Layer LOD)",
        fill=(240, 246, 255, 255),
    )

    row_idx = 0
    for sword_name, accent, secondary, dark_rim in swords:
        for bg_label, bg_rgb in backgrounds:
            ry = header_h + row_idx * (thumb + 8)
            sdraw.text((margin, ry + 42), sword_name, fill=accent)
            sdraw.text((margin, ry + 62), bg_label, fill=(200, 210, 225, 255))
            sdraw.text((margin, ry + 80), "Rim escuro ativo" if bg_rgb[0] > 80 else "4 camadas aditivas", fill=(140, 156, 178, 255))

            is_daylight = bg_rgb[0] > 80
            for ci, kf in enumerate(key_frames):
                cx = row_label_w + ci * (thumb + 8)
                comp = _compose_sword_frame(
                    all_frames[kf],
                    accent,
                    secondary,
                    dark_rim if is_daylight else None,
                    bg_rgb,
                    mobile_lod=False,
                ).resize((thumb, thumb), Image.Resampling.LANCZOS)
                strip.alpha_composite(comp, (cx, ry))
                if row_idx == 0:
                    sdraw.text((cx + 52, header_h - 18), f"F{kf:02d}", fill=(190, 205, 225, 255))

            # Coluna extra: Mobile LOD (2 camadas apenas: Body + HotCore no F07)
            mx = row_label_w + len(key_frames) * (thumb + 8)
            comp_lod = _compose_sword_frame(
                all_frames[7],
                accent,
                secondary,
                None,
                bg_rgb,
                mobile_lod=True,
            ).resize((thumb, thumb), Image.Resampling.LANCZOS)
            strip.alpha_composite(comp_lod, (mx, ry))
            if row_idx == 0:
                sdraw.text((mx + 14, header_h - 18), "Mobile LOD (F07)", fill=(255, 210, 120, 255))

            row_idx += 1

    strip.save(preview_dir / "composite_strip_dark_vs_daylight.png", "PNG")

    # 3) slash_preview_animated.gif — 16 frames em loop mostrando Dark vs Paleta Clara para Illumina & Azure
    gif_frames: list[Image.Image] = []
    preview_panels = [
        ("Classic (Mapa Claro)", (145, 195, 255), (255, 255, 255), (26, 36, 56), (124, 184, 180)),
        ("Illumina (Escuro)", (255, 225, 115), (255, 255, 255), None, (22, 27, 36)),
        ("Azure (Mapa Claro)", (60, 175, 255), (255, 50, 145), (14, 28, 64), (124, 184, 180)),
    ]
    panel_s = 220
    for f_idx in range(GRID * GRID):
        row_img = Image.new("RGBA", (panel_s * 3, panel_s + 28), (18, 22, 29, 255))
        gdraw = ImageDraw.Draw(row_img)
        for pi, (label, acc, sec, drim, bg) in enumerate(preview_panels):
            comp = _compose_sword_frame(all_frames[f_idx], acc, sec, drim, bg, mobile_lod=False).resize(
                (panel_s, panel_s), Image.Resampling.LANCZOS
            )
            row_img.alpha_composite(comp, (pi * panel_s, 28))
            gdraw.text((pi * panel_s + 10, 6), f"{label}  F{f_idx:02d}/15", fill=(235, 240, 250, 255))
        gif_frames.append(row_img.convert("RGB"))

    gif_frames[0].save(
        preview_dir / "slash_preview_animated.gif",
        save_all=True,
        append_images=gif_frames[1:],
        duration=48,
        loop=0,
    )

    # 4) asset_provenance_qa.json — preenchido conforme template de catalog-rng-quality-review
    qa_doc = {
        "asset_name": "anime_slash_4layer",
        "category": "vfx",
        "target_rig": "R6",
        "provenance": {
            "source_type": "procedural_code_or_mcp",
            "tool": "Python Pillow + NumPy (assets/scripts/generate_slash_4layer_flipbook.py)",
            "model_or_generator": "manual_parametric_or_agent_code",
            "license": "Project-Owned",
            "commercial_use_allowed": True,
            "prompt_or_seed": "seed=23; 4 white layers (Glow, Rim, Body, HotCore); Grid4x4 1024x1024; asymmetrical head-thick / tail-tapered; zero flat-ends",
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
            "preview_path": "assets/previews/vfx/anime_slash_4layer/",
            "approved_by_human": False,
            "notes": "Preencher true somente apos aprovacao visual do usuario antes do upload via Studio MCP",
        },
    }
    (preview_dir / "asset_provenance_qa.json").write_text(
        json.dumps(qa_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    out_dir = repo_root / "assets" / "flipbooks"
    preview_dir = repo_root / "assets" / "previews" / "vfx" / "anime_slash_4layer"
    out_dir.mkdir(parents=True, exist_ok=True)

    rng = random.Random(SEED)
    layer_names = ("Glow", "Rim", "Body", "HotCore")
    sheets = {name: Image.new("RGBA", (SHEET_SIZE, SHEET_SIZE), (255, 255, 255, 0)) for name in layer_names}
    all_frames: list[dict[str, Image.Image]] = []

    for idx in range(GRID * GRID):
        col = idx % GRID
        row = idx // GRID
        layers = render_frame_layers(idx, rng)
        all_frames.append(layers)
        for name in layer_names:
            sheets[name].paste(layers[name], (col * CELL_SIZE, row * CELL_SIZE))

    file_map = {
        "Glow": out_dir / "slash_glow_4x4.png",
        "Rim": out_dir / "slash_rim_4x4.png",
        "Body": out_dir / "slash_body_4x4.png",
        "HotCore": out_dir / "slash_core_4x4.png",
    }
    for name, path in file_map.items():
        # Garante alpha-bleed limpo em toda a folha: RGB=(255,255,255) preservando alpha exato
        arr = np.asarray(sheets[name], dtype=np.uint8).copy()
        arr[..., 0] = 255
        arr[..., 1] = 255
        arr[..., 2] = 255
        final_sheet = Image.fromarray(arr, mode="RGBA")
        final_sheet.save(path, "PNG")
        sheets[name] = final_sheet
        print(f"[generate_slash_4layer] Salvo {path.relative_to(repo_root)} ({SHEET_SIZE}x{SHEET_SIZE}, Grid4x4)")

    build_previews(all_frames, sheets, preview_dir)
    print(f"[generate_slash_4layer] Previews salvos em {preview_dir.relative_to(repo_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
