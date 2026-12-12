"""Gera os 2 loops calmos de ambiente da cachoeira do lobby (Catalog RNG) por síntese procedural.

Fonte 100% própria (ruído filtrado + eventos sintetizados com numpy), sem amostras de terceiros
nem pesos de IA: livre para uso comercial. Requer apenas numpy + FFmpeg (libvorbis) no PATH.

Loops sem emenda: todo filtro é aplicado no domínio da frequência sobre o buffer inteiro
(convolução circular), toda modulação tem período que divide o loop e cada evento (respingo,
bolha) é somado com wrap-around. Assim a amostra N-1 continua naturalmente na amostra 0.

Saída: assets/sfx/raw/*.wav (float, referência) e assets/sfx/exported_ogg/*.ogg
(48 kHz, mono, Vorbis q6, pico verdadeiro <= -1.0 dBTP conferido no arquivo decodificado).

Uso:  python assets/sfx/gen_waterfall_ambience.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000
TARGET_TP_DB = -1.0
ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "raw"
OUT_DIR = ROOT / "exported_ogg"


# ── utilitários de filtro circular ─────────────────────────────────────────────
def freqs(n: int) -> np.ndarray:
    return np.fft.rfftfreq(n, 1.0 / SR)


def lowpass(f: np.ndarray, fc: float, order: int = 2) -> np.ndarray:
    return 1.0 / np.sqrt(1.0 + (f / fc) ** (2 * order))


def highpass(f: np.ndarray, fc: float, order: int = 2) -> np.ndarray:
    safe = np.maximum(f, 1e-6)
    return 1.0 / np.sqrt(1.0 + (fc / safe) ** (2 * order))


def shaped_noise(rng: np.random.Generator, n: int, shape) -> np.ndarray:
    spec = np.fft.rfft(rng.standard_normal(n))
    spec *= shape(freqs(n))
    spec[0] = 0.0
    y = np.fft.irfft(spec, n)
    return y / (np.std(y) + 1e-12)


def slow_mod(rng: np.random.Generator, n: int, max_hz: float) -> np.ndarray:
    """Modulação aleatória periódica (banda até max_hz), média 0, desvio 1."""
    return shaped_noise(rng, n, lambda f: lowpass(f, max_hz, 4))


def add_event(buf: np.ndarray, start: int, ev: np.ndarray) -> None:
    n = len(buf)
    idx = (start + np.arange(len(ev))) % n
    np.add.at(buf, idx, ev)


def true_peak_db(y: np.ndarray, over: int = 4) -> float:
    n = len(y)
    spec = np.fft.rfft(y)
    up = np.fft.irfft(spec, n * over) * over
    return 20.0 * np.log10(np.max(np.abs(up)) + 1e-12)


# ── camadas (versão calma: água caindo suave, sem grave de "rugido") ───────────
def make_fall(seconds: float = 10.0) -> np.ndarray:
    """Água caindo suave: ruído rosa 180 Hz–3,2 kHz com borbulhar lento, sem sub-grave."""
    rng = np.random.default_rng(4404)
    n = int(SR * seconds)
    pink = lambda f: 1.0 / np.sqrt(np.maximum(f, 20))  # noqa: E731
    body = shaped_noise(rng, n, lambda f: highpass(f, 180, 2) * lowpass(f, 1400, 2) * pink(f))
    shimmer = shaped_noise(rng, n, lambda f: highpass(f, 1400, 2) * lowpass(f, 3200, 3) * pink(f))
    breath = 1.0 + 0.06 * slow_mod(rng, n, 0.35)
    burble = np.clip(1.0 + 0.14 * slow_mod(rng, n, 4.0), 0.5, None)
    sparkle = np.clip(1.0 + 0.20 * slow_mod(rng, n, 7.0), 0.4, None)
    return breath * (burble * body + 0.30 * sparkle * shimmer)


def make_pool(seconds: float = 12.0) -> np.ndarray:
    """Base do poço, calma: marulho macio + gotas e bolhas suaves e espaçadas."""
    rng = np.random.default_rng(5505)
    n = int(SR * seconds)
    lap = shaped_noise(rng, n, lambda f: highpass(f, 150, 2) * lowpass(f, 1100, 2) / np.sqrt(np.maximum(f, 20)))
    lap *= np.clip(1.0 + 0.25 * slow_mod(rng, n, 1.5), 0.3, None)
    y = 0.6 * lap

    # Gotas macias: ruído filtrado abaixo de 2,5 kHz com ataque lento (sem estalo).
    for _ in range(int(seconds * 9)):
        dur = rng.uniform(0.05, 0.16)
        m = int(SR * dur)
        lo = rng.uniform(250, 700)
        hi = min(2500.0, lo * rng.uniform(2.0, 3.5))
        drop = shaped_noise(rng, m, lambda f, lo=lo, hi=hi: highpass(f, lo, 2) * lowpass(f, hi, 2))
        t = np.arange(m) / SR
        drop *= np.minimum(1.0, t / 0.008) * np.exp(-t / (dur * 0.4)) * rng.uniform(0.15, 0.45)
        add_event(y, int(rng.integers(0, n)), drop)

    # Bolhas graves e espaçadas ("blup" suave).
    for _ in range(int(seconds * 3)):
        dur = rng.uniform(0.04, 0.09)
        m = int(SR * dur)
        t = np.arange(m) / SR
        f0 = rng.uniform(260, 520)
        f1 = f0 * rng.uniform(1.3, 1.8)
        freq = f0 * (f1 / f0) ** (t / dur)
        phase = 2 * np.pi * np.cumsum(freq) / SR
        env = np.minimum(1.0, t / 0.006) * np.exp(-t / (dur * 0.35))
        add_event(y, int(rng.integers(0, n)), 0.18 * rng.uniform(0.4, 1.0) * env * np.sin(phase))

    return y


# ── exportação e conferência ───────────────────────────────────────────────────
def encode(name: str, y: np.ndarray) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = RAW_DIR / f"{name}.wav"
    ogg = OUT_DIR / f"{name}.ogg"
    y = y * 10 ** ((TARGET_TP_DB - true_peak_db(y)) / 20)
    # O Vorbis desloca o pico verdadeiro: mede o arquivo decodificado e corrige até ficar em
    # [-1.5, -1.0] dBTP (nunca acima do teto).
    for _ in range(8):
        data = y.astype(np.float32)
        for out, codec in ((raw, ["-c:a", "pcm_f32le"]), (ogg, ["-c:a", "libvorbis", "-q:a", "6"])):
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                 "-i", "pipe:0", *codec, str(out)],
                input=data.tobytes(), check=True,
            )
        tp = ffmpeg_true_peak(ogg)
        if TARGET_TP_DB - 0.5 <= tp <= TARGET_TP_DB:
            break
        y = y * 10 ** ((TARGET_TP_DB - 0.25 - tp) / 20)
    return ogg


def decode(path: Path) -> np.ndarray:
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(out, dtype=np.float32)


def ffmpeg_true_peak(path: Path) -> float:
    err = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    m = re.findall(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS", err)
    return float(m[-1]) if m else float("nan")


def loop_report(name: str, ogg: Path, expected: int) -> bool:
    d = decode(ogg)
    diffs = np.abs(np.diff(d))
    seam = abs(float(d[0]) - float(d[-1]))
    p999 = float(np.quantile(diffs, 0.999))
    win = int(SR * 0.05)
    rms = lambda a: float(np.sqrt(np.mean(a.astype(np.float64) ** 2)))  # noqa: E731
    seam_rms = rms(np.concatenate([d[-win:], d[:win]]))
    body_rms = rms(d)
    tp = ffmpeg_true_peak(ogg)
    ok = len(d) == expected and seam <= p999 and abs(20 * np.log10(seam_rms / body_rms)) < 3.0 and tp <= TARGET_TP_DB
    print(
        f"{name:28s} {len(d) / SR:5.2f}s  amostras {len(d)}/{expected}  salto_emenda {seam:.4f} "
        f"(p99.9 {p999:.4f})  rms_emenda/rms {20 * np.log10(seam_rms / body_rms):+.2f} dB  "
        f"TP {tp:+.2f} dBTP  {'OK' if ok else 'FALHOU'}"
    )
    return ok


def main() -> int:
    layers = {
        "amb_waterfall_fall_calm_loop": make_fall(),
        "amb_waterfall_pool_calm_loop": make_pool(),
    }
    all_ok = True
    for name, y in layers.items():
        ogg = encode(name, y)
        all_ok &= loop_report(name, ogg, len(y))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
