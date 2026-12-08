# Assets Pipeline — Catalog RNG

Diretório fonte para todos os **assets autorais** produzidos no **Blender 5.3** via MCP ao vivo (`mcp-for-blender`: modelagem, PBR/Toon, animação R6, meshes de VFX, flipbooks), áudio externo (`catalog-rng-sfx-upgrade`, `.ogg`) e **QA / pré-visualizações obrigatórias (`previews/`)** antes da importação no **Roblox Studio**.

> **Regra de Ouro (Asset QA & Preview Gate):** Nenhum asset sai de `blend/` para `fbx/` ou Roblox Studio sem antes passar por [`blender-asset-qa`](../.agents/skills/blender-asset-qa/SKILL.md) (`qa_check.py --profile roblox` + inspeção `look`).

---

## Estrutura de Pastas

```text
assets/
├── blend/                  # Arquivos fonte .blend editáveis (Hero Assets, Rigs, VFX)
│   ├── weapons/            # Armas / Gears autorais com PBR + attachments
│   ├── crates/             # Baús Gacha rigados (Cosmetics, Gears, Special)
│   ├── props/              # Mobília, colunas, portais, lanternas modulares
│   ├── vfx/                # Meshes 3D de VFX (slashes, domos, tornados, cristais)
│   └── rigs/               # R6 base rig e templates de animação
├── fbx/                    # Exportações validadas prontas para o Roblox Asset Manager
│   ├── weapons/
│   ├── crates/
│   ├── props/
│   ├── vfx/
│   └── animations/         # Clips .fbx com ossos R6 + Keyframe Markers
├── textures/
│   ├── pbr/                # Mapas PBR bakeados para SurfaceAppearance (<= 1024x1024)
│   └── vfx/                # Texturas alfa/máscaras individuais para Beams e Trails
├── flipbooks/              # Sprite sheets 1024x1024 (4x4 ou 8x8) para ParticleEmitter
├── sfx/
│   ├── raw/                # Projetos .rpp (REAPER), patches Vital e gravações brutas
│   └── exported_ogg/       # Áudios finais Ogg Vorbis (.ogg, 48kHz/96kHz, -1 dBTP)
├── previews/               # Renderizações de revisão (obrigatório antes de exportar!)
│   ├── models/             # Folha multi-ângulo + boneco R6 + wireframe + normals + qa_report.json
│   ├── vfx/                # Sequência/vídeo/folha de impacto em fundo escuro neutro
│   └── animations/         # Frames/vídeo de ataque/cutscene com foco em curvas e arcos
└── scripts/                # Automação Python (bpy / Pillow) para preview, flipbook e FBX
```

---

## Convenções Obrigatórias

* **Nomes (`snake_case`):** ex. `ban_hammer_pbr.blend`, `ban_hammer_v01.fbx`, `ban_hammer_Color.png`.
* **Sufixos PBR (`SurfaceAppearance`):**
  * `_Color.png` (sRGB Albedo / BaseColor)
  * `_Normal.png` (Linear, OpenGL `+Y` up)
  * `_Roughness.png` (Linear, grayscale)
  * `_Metalness.png` (Linear, grayscale)
* **Escala Blender → Roblox:**
  * Trabalhe em Blender com **1 unidade = 1 stud** (ou modele em metros reais usando o script `blender_export_roblox.py` que exporta com `global_scale = 0.01`, `-Z` Forward, `+Y` Up e transforms aplicados).
  * Valide sempre a escala ao lado do boneco **R6 padrão (~5 studs)** gerado em `blender_preview.py`.
* **Scripts de Automação:**
  * Gerar preview: `blender --background <arquivo.blend> --python assets/scripts/blender_preview.py -- --mode model --name <asset_name>`
  * Empacotar flipbook: `python assets/scripts/pack_flipbook.py --input <pasta_frames> --output assets/flipbooks/<nome>_4x4.png --grid 4`
  * Exportar FBX validado: `blender --background <arquivo.blend> --python assets/scripts/blender_export_roblox.py -- --category weapons --name <asset_name> --approve-preview`
