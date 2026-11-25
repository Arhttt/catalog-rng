"""
sfx_batch_ogg.py — Pipeline automático de SFX para o Catalog RNG:
  1. Remove silêncio inicial/final (librosa.effects.trim) para resposta imediata no impacto
  2. Gera variações sutis de pitch (sem alterar a duração!)
  3. Aplica cadeia de DSP via Spotify Pedalboard (Highpass, Compressor, Gain, Limiter)
  4. Normaliza para -1.0 dBTP via FFmpeg loudnorm e exporta .ogg (48kHz/96kHz, Mono/Stereo)

Uso:
  .\.venv-sfx\Scripts\python.exe assets/scripts/sfx_batch_ogg.py --input assets/sfx/raw --output assets/sfx/exported_ogg
"""

import argparse
import subprocess
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from pedalboard import Compressor, Gain, HighpassFilter, Limiter, Pedalboard


def parse_args():
    parser = argparse.ArgumentParser(description="Batch trim, DSP, pitch variation, and -1.0 dBTP .ogg export.")
    parser.add_argument("--input", default="assets/sfx/raw", help="Pasta com .wav/.ogg/.flac brutos")
    parser.add_argument("--output", default="assets/sfx/exported_ogg", help="Pasta de saída .ogg")
    parser.add_argument("--sr", type=int, default=48000, choices=[48000, 96000], help="Sample rate (96000 para PlaybackSpeed < 0.7)")
    parser.add_argument("--stereo", action="store_true", help="Exporta Stereo (UI/Cutscenes). Padrão: Mono (SFX 3D)")
    parser.add_argument("--variations", type=int, default=3, choices=[1, 3], help="Quantidade de variações de pitch por arquivo")
    return parser.parse_args()


def main():
    args = parse_args()
    raw_dir = Path(args.input)
    out_dir = Path(args.output)
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    mono = not args.stereo
    sr = args.sr
    shifts = (0.0,) if args.variations == 1 else (0.0, -1.2, 1.2)

    dsp = Pedalboard([
        HighpassFilter(cutoff_frequency_hz=32.0),
        Compressor(threshold_db=-18.0, ratio=3.0, attack_ms=4.0, release_ms=65.0),
        Gain(gain_db=1.5),
        Limiter(threshold_db=-1.0),
    ])

    files = [p for p in sorted(raw_dir.iterdir()) if p.suffix.lower() in {".wav", ".flac", ".ogg", ".aiff"}]
    if not files:
        print(f"[sfx_batch_ogg] Nenhum arquivo de áudio encontrado em {raw_dir}")
        return

    for src in files:
        y, _ = librosa.load(str(src), sr=sr, mono=mono)
        y_trim, _ = librosa.effects.trim(y, top_db=46)
        fade_len = min(y_trim.shape[-1], int(sr * 0.015))
        if fade_len > 0:
            curve = np.linspace(1.0, 0.0, fade_len, dtype=np.float32)
            y_trim[..., -fade_len:] *= curve

        for idx, semi in enumerate(shifts, start=1):
            varied = y_trim if semi == 0.0 else librosa.effects.pitch_shift(y_trim, sr=sr, n_steps=semi)
            if varied.ndim == 1:
                varied = varied[np.newaxis, :]
            processed = dsp(varied.astype(np.float32), sr)

            tmp_wav = out_dir / f"_tmp_{src.stem}_v{idx}.wav"
            suffix = "" if args.variations == 1 else f"_v{idx}"
            out_ogg = out_dir / f"{src.stem}{suffix}.ogg"
            sf.write(str(tmp_wav), processed.T, sr, subtype="PCM_24")

            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_wav),
                "-af", "loudnorm=I=-14:TP=-1.0:LRA=7",
                "-ar", str(sr),
                "-ac", "1" if mono else "2",
                "-c:a", "libvorbis", "-q:a", "6",
                str(out_ogg),
            ], check=True)
            tmp_wav.unlink(missing_ok=True)
            print(f"[sfx_batch_ogg] OK -> {out_ogg}")


if __name__ == "__main__":
    main()
