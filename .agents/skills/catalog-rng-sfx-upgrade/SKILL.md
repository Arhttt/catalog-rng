---
name: catalog-rng-sfx-upgrade
description: >-
  Use this skill when generating, synthesizing, batch-processing, normalizing,
  or upgrading sound effects (SFX) and runtime Luau audio architecture in
  Catalog RNG: local AI Text-to-SFX / Video-to-Audio (TangoFlux, Stable Audio
  Open, MMAudio), Surge XT / Vital / jsfxr synthesis, 4-layer sound design,
  Python/FFmpeg batch trimming + pitch variations + -1.0 dBTP .ogg (48kHz/96kHz
  Mono/Stereo), REAPER ReaScripts, SoundGroup ducking, ObjectCache 3D sound
  anchors, and AnimationTrack marker audio sync. Do NOT use to alter Roll/Gacha
  audio (RollTick 12221976, RollSuccess, LegendaryChime) unless the user
  explicitly asks to change gacha SFX, and do NOT use for 3D modeling,
  animation rigging, or VFX.
---

# Catalog RNG — AI/Procedural SFX & Batch `.ogg` Pipeline Upgrade

> **Complementaridade & Regra de Ouro:** Leia primeiro
> [`docs/skills/audio/audio-sfx.md`](../../docs/skills/audio/audio-sfx.md) (design em 4 camadas, especificação
> `.ogg` `48kHz`/`96kHz` `-1.0 dBTP` Mono/Stereo e hierarquia `SoundGroup`).
> **Proteção obrigatória:** Nunca altere os sons de Roleta/Gacha (`RollTick`
> `12221976`, `RollSuccess`, `LegendaryChime`) em [`SoundManager.luau`](../../../src/ReplicatedStorage/Utility/SoundManager.luau)
> sem pedido explícito do usuário.

---

## 1. Stack Recomendada (Verificada no GitHub)

| Repositório | Função Exata na Pipeline | Requisitos / Licença |
| --- | --- | --- |
| [`declare-lab/TangoFlux`](https://github.com/declare-lab/TangoFlux) (⭐ 888) | Flow-Matching 44.1 kHz ultrarrápido (~3.7s/clipe) para gerar *whooshes*, golpes e foley por texto | Windows/Python · NVIDIA ≥ 6–8 GB VRAM (checar licença antes de uso comercial final) |
| [`Stability-AI/stable-audio-tools`](https://github.com/Stability-AI/stable-audio-tools) (⭐ 3,920) | Text-to-SFX estéreo (*Stable Audio Open*) para caudas elementais, risers e cutscenes `Mythic+` | NVIDIA ≥ 8–12 GB VRAM · Grátis comercial < US$ 1M/ano |
| [`hkchengrex/MMAudio`](https://github.com/hkchengrex/MMAudio) (⭐ 2,329 · MIT) | Video-to-Audio (CVPR 2025): gera foley sincronizado direto dos vídeos/renders do Blender | Windows/Python · NVIDIA ≥ 8–12 GB VRAM |
| [`surge-synthesizer/surge`](https://github.com/surge-synthesizer/surge) (⭐ 4,159 · GPL-3.0) + [`mtytel/vital`](https://github.com/mtytel/vital) (⭐ 2,218) | Sintetizadores para *sub-bass* 45–90 Hz, lasers `Hyperlaser`, sinos cristalinos e zaps | Windows VST3/Standalone · CPU (100% comercial ok) |
| [`chr15m/jsfxr`](https://github.com/chr15m/jsfxr) (⭐ 468 · Unlicense) | SFX retrô/arcade/UI instantâneos sem GPU (`classic_sword`, `bloxy_cola`, botões) | Windows / Node / Web · CPU |
| [`spotify/pedalboard`](https://github.com/spotify/pedalboard) (⭐ 6,503) + [`librosa/librosa`](https://github.com/librosa/librosa) (⭐ 9,141) | DSP em lote (Compressor, Limiter, VST3 headless) + *trim* exato e variações de pitch | Windows / Python (`uv pip`) |
| [`slhck/ffmpeg-normalize`](https://github.com/slhck/ffmpeg-normalize) (⭐ 1,544) + [`ReaTeam/ReaScripts`](https://github.com/ReaTeam/ReaScripts) (⭐ 473) | Normalização `-1.0 dBTP` em lote para `.ogg` e automação no REAPER | Windows CLI + FFmpeg / REAPER |
| [`Quenty/NevermoreEngine`](https://github.com/Quenty/NevermoreEngine) (⭐ 638) & [`Pyseph/ObjectCache`](https://github.com/Pyseph/ObjectCache) (⭐ 20 · MIT) | Padrão `SoundPlayer` / `LayeredSoundPlayer` + pooling de âncoras 3D via `BulkMoveTo` | Luau / Rojo / Wally |

---

## 2. Instalação e Setup Rápido (Windows / PowerShell)

```powershell
# 1. Pipeline Python de DSP, Trim, Layering e Batch .ogg (CPU — roda em qualquer Windows!)
uv venv .venv-sfx
.\.venv-sfx\Scripts\Activate.ps1
uv pip install pedalboard librosa pydub soundfile ffmpeg-normalize numpy

# 2. IA Geradora Local de SFX (Opcional — exige NVIDIA GPU com CUDA)
# Exemplo TangoFlux:
git clone https://github.com/declare-lab/TangoFlux
uv pip install git+https://github.com/declare-lab/TangoFlux.git

# 3. Sintetizador Open-Source Surge XT (para usar via VST3 no REAPER ou dentro do Pedalboard em Python)
winget install SurgeSynthTeam.SurgeXT
```

---

## 3. Fluxo de Trabalho End-to-End (Catalog RNG)

1. **Geração da Matéria-Prima em `assets/sfx/raw/`:**
   - **Orgânico/Foley/Elemental:** Gere variações no **TangoFlux** / **Stable Audio Open** ou diretamente a partir do vídeo de ataque usando **MMAudio** (cuidado: evite pesos `facebookresearch/audiocraft` CC-BY-NC para assets comerciais finais).
   - **Sub-Bass / Sci-Fi / Magia:** Sintetize no **Vital** / **Surge XT** (ou `jsfxr` para UI/retro).
2. **Montagem das 4 Camadas (DAW ou Python `pydub`):**
   - Camada 1 (**Whoosh**), Camada 2 (**Transiente 0–40ms**), Camada 3 (**Sub-Bass 45–90Hz** só em pesados/finishers), Camada 4 (**Cauda Elemental**).
3. **Batch Processing Automático → `assets/sfx/exported_ogg/`:**
   - Remova silêncio inicial (`trim` a `-48 dBFS` com margem de `2ms`) para resposta imediata no frame do impacto.
   - Normalize para **pico máximo `-1.0 dBTP`**, converta para **Mono** (SFX 3D de combate) ou **Stereo** (UI/Cutscenes `Mythic+`), **`48000 Hz`** (`96000 Hz` se `PlaybackSpeed < 0.7` no Luau), formato **`.ogg` (`libvorbis`)**.
4. **Runtime no Roblox (`SoundManager.luau` + `ObjectCache` + `Trove`):**
   - Agrupe em `SoundService` (`Master` → `Combat`, `UI`, `Cutscene`, `Ambience`).
   - Substitua `Instance.new("Part")` + `Debris` no `PlaySound3D` por **`ObjectCache`** + limite de polifonia (máx. 8 sons 3D ativos/categoria + cooldown `0.04s`) e *ducking* automático em cutscenes `Mythic+`.

---

## 4. Receitas & Templates Prontos

### Receita 1 — Batch Python: Trim + 3 Variações de Pitch + DSP + `-1.0 dBTP` → `.ogg`
Salve em script temporário ou execute no `.venv-sfx`:
```python
import subprocess
from pathlib import Path
import librosa
import numpy as np
import soundfile as sf
from pedalboard import Compressor, Gain, HighpassFilter, Limiter, Pedalboard

RAW_DIR = Path("assets/sfx/raw")
OUT_DIR = Path("assets/sfx/exported_ogg")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Use 96000 se o SFX for tocado com PlaybackSpeed < 0.7 (ex: Ban Hammer Slam / MeteorSlam)
TARGET_SR = 48000
MONO_FOR_3D = True

dsp = Pedalboard([
    HighpassFilter(cutoff_frequency_hz=32.0),
    Compressor(threshold_db=-18.0, ratio=3.0, attack_ms=4.0, release_ms=65.0),
    Gain(gain_db=1.5),
    Limiter(threshold_db=-1.0),
])

for wav_path in RAW_DIR.glob("*.wav"):
    y, sr = librosa.load(str(wav_path), sr=TARGET_SR, mono=MONO_FOR_3D)
    y_trimmed, _ = librosa.effects.trim(y, top_db=46)

    # Fade-out curto (15ms) evita clique no fim
    fade_len = min(len(y_trimmed) if y_trimmed.ndim == 1 else y_trimmed.shape[-1], int(TARGET_SR * 0.015))
    if fade_len > 0:
        curve = np.linspace(1.0, 0.0, fade_len, dtype=np.float32)
        y_trimmed[..., -fade_len:] *= curve

    for idx, semitones in enumerate((0.0, -1.2, 1.2), start=1):
        varied = y_trimmed if semitones == 0.0 else librosa.effects.pitch_shift(y_trimmed, sr=TARGET_SR, n_steps=semitones)
        if varied.ndim == 1:
            varied = varied[np.newaxis, :]
        processed = dsp(varied.astype(np.float32), TARGET_SR)

        tmp_wav = OUT_DIR / f"_tmp_{wav_path.stem}_v{idx}.wav"
        out_ogg = OUT_DIR / f"{wav_path.stem}_v{idx}.ogg"
        sf.write(str(tmp_wav), processed.T, TARGET_SR, subtype="PCM_24")

        # Normaliza exatamente para True Peak -1.0 dBTP e exporta Ogg Vorbis sem padding
        subprocess.run([
            "ffmpeg", "-y", "-i", str(tmp_wav),
            "-af", "loudnorm=I=-14:TP=-1.0:LRA=7",
            "-ar", str(TARGET_SR),
            "-ac", "1" if MONO_FOR_3D else "2",
            "-c:a", "libvorbis", "-q:a", "6",
            str(out_ogg),
        ], check=True)
        tmp_wav.unlink(missing_ok=True)
```

### Receita 2 — PowerShell `ffmpeg-normalize` em Lote (CLI Direto)
```powershell
# Normaliza pasta inteira para -1.0 dBTP em Mono 48kHz .ogg (pronto para PlaySound3D)
ffmpeg-normalize assets\sfx\raw\*.wav `
  -of assets\sfx\exported_ogg -ext ogg `
  -c:a libvorbis -b:a 192k -ar 48000 -ac 1 `
  -nt ebu -t -14 -tp -1.0 -pr
```

### Receita 3 — Upgrade Luau do `SoundManager` (Camadas + `ObjectCache` + Anti-Spam + Ducking)
```luau
--!strict
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local AudioMixer = {}

local lastPlayedAt: { [string]: number } = {}
local activeCategoryCounts: { [string]: number } = {}
local MAX_VOICES_PER_CATEGORY = 8

local function ensureGroup(parent: Instance, name: string): SoundGroup
	local existing = parent:FindFirstChild(name)
	if existing and existing:IsA("SoundGroup") then
		return existing
	end
	local sg = Instance.new("SoundGroup")
	sg.Name = name
	sg.Volume = 1
	sg.Parent = parent
	return sg
end

local masterGroup = ensureGroup(SoundService, "Master")
local groups: { [string]: SoundGroup } = {
	Combat = ensureGroup(masterGroup, "Combat"),
	UI = ensureGroup(masterGroup, "UI"),
	Cutscene = ensureGroup(masterGroup, "Cutscene"),
	Ambience = ensureGroup(masterGroup, "Ambience"),
}

function AudioMixer.CanPlay(tag: string, category: string, minCooldown: number?): boolean
	local now = os.clock()
	local cd = minCooldown or 0.04
	if (now - (lastPlayedAt[tag] or 0)) < cd then
		return false
	end
	if (activeCategoryCounts[category] or 0) >= MAX_VOICES_PER_CATEGORY then
		return false
	end
	lastPlayedAt[tag] = now
	activeCategoryCounts[category] = (activeCategoryCounts[category] or 0) + 1
	return true
end

function AudioMixer.ReleaseVoice(category: string)
	local cur = activeCategoryCounts[category] or 0
	activeCategoryCounts[category] = math.max(0, cur - 1)
end

function AudioMixer.DuckForImpact(holdSeconds: number)
	local amb = groups.Ambience
	local combat = groups.Combat
	TweenService:Create(amb, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 0.25 }):Play()
	TweenService:Create(combat, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 0.45 }):Play()
	task.delay(holdSeconds, function()
		TweenService:Create(amb, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 1.0 }):Play()
		TweenService:Create(combat, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 1.0 }):Play()
	end)
end

return AudioMixer
```

---

## 5. Checklist de Qualidade, Performance & Armadilhas

- [ ] **Formato Obrigatório `.ogg`:** Nunca importe `.mp3` para SFX curtos (o cabeçalho MP3 adiciona 20–50ms de silêncio e dessincroniza o impacto).
- [ ] **Mono vs Stereo:** SFX 3D (`PlaySound3D`) devem ser **Mono** para o motor espacial do Roblox panear corretamente; deixe **Stereo** só para UI, Música e Cutscenes RNG.
- [ ] **Sample Rate para Pitch Baixo:** Exporte a **`96000 Hz`** qualquer golpe pesado cujo `PlaybackSpeed` caia abaixo de `0.7` no Luau (`HeavySwing`, `Ban Hammer`).
- [ ] **Zero Silêncio Inicial & Sem Clipping:** Sempre rode *trim* na onda e confirme `True Peak <= -1.0 dBTP`.
- [ ] **Polifonia Controlada:** Respeite o limite de `<= 8` vozes simultâneas por categoria + cooldown mínimo (`0.035s–0.05s`) para evitar saturação em lutas multi-player.
- [ ] **Licença de Modelos de IA:** Use `Surge XT`, `Vital`, `jsfxr` e `Stable Audio Open` (receita < US$ 1M/ano) ou `MMAudio` (MIT) para assets finais; evite distribuir pesos `CC-BY-NC` (`audiocraft`) em produto comercial.
- [ ] **Integridade do Roll:** Não modifique `RollTick`, `RollSuccess` ou `LegendaryChime` sem solicitação expressa do usuário.
