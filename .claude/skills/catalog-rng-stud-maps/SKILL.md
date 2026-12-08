---
name: catalog-rng-stud-maps
description: >-
  Especialista em criação de mapas estilo Studs (clássico, moderno e neoclássico)
  no Blender 5.3 e Roblox Studio para o Catalog RNG. Cobre matemática de escala
  (1 stud = 0.28 m vs grid 1:1), projeção UV box 1-stud sem distorção para
  SurfaceAppearance, MaterialVariant PBR (StudsPerTile), baking de Normal/AO HD
  a partir de studs 3D (estilo Roblox-HD-Studs) e studs 3D seletivos em landmarks.
---

# Catalog RNG — Mapas em Estilo Studs (Blender 5.3 + Roblox Studio)

> **Skills complementares:** [`stud-world-art-modeling`](../stud-world-art-modeling/SKILL.md) (direção de arte profissional, 8 pilares e kit procedural `stud_pro_kit.py`) · [`catalog-rng-map-building`](../catalog-rng-map-building/SKILL.md) (contratos do jogo, tags, colisão e `StreamingEnabled`) · [`blender-pro-craft-roblox`](../blender-pro-craft-roblox/SKILL.md) (Baking Cycles, UV/Texel Density, Smart Materials) · [`blender-asset-qa`](../blender-asset-qa/SKILL.md).  
> **Referências externas:** `dudeax/Roblox-HD-Studs` (baking de studs HD `2×2`/`4×4` e Combine Normals), `WildCake/roblox-blender-modelling` (escala física de UV e consolidação) e especificações Creator Hub.

---

## 1. Como os Studs Funcionam (Matemática, Escala & Proporções R6)

- **Conversão oficial Roblox:** **`1 stud = 0.28 m`** (`~3.57 studs/m`).
- **Os 2 modos de trabalho no Blender (escolha 1 por arquivo `.blend` e nunca misture):**

| Modo | Config Blender (`stud_tools.setup_stud_scene`) | Quando usar | Exportação & Importação no Studio |
|---|---|---|---|
| **Grid-Stud (`mode="studs"`) — Recomendado para mapas de Studs** | `Unit System = NONE`, `Scale = 1.0` (`1 unidade = 1 stud`) | Construir blocos modulares, escadas e pisos direto na grade inteira de studs (`1, 2, 4, 8`) | Exporte `--preset roblox` (`FBX_SCALE_UNITS`) e valide dimensões vs manequim R6 (`5 studs`); se importar em `Meter` no 3D Importer, ajuste para `0.28` ou use escala Stud no importer |
| **Métrico Oficial (`mode="metric"`)** | `Unit System = METRIC`, `Scale = 1.0` (`1 stud = 0.28 m`) | Misturar peças de mapa com assets reais em metros | Exporte `--preset roblox` ou `roblox_gltf` e importe em `Meter` no 3D Importer (`0.28 m` vira `1 stud` automaticamente) |

- **Dimensões físicas de referência em Studs (Rig R6):**
  - Avatar **R6:** **`5 studs`** de altura × **`4 studs`** de largura (`2` pernas + `2` torso + `1` cabeça).
  - Portas / arcos atravessáveis: **`>= 6 studs`** de largura × **`>= 7–8 studs`** de altura.
  - Muros e paredes modulares: espessura de **`1` ou `2 studs`**; recuo de janelas/molduras de **`0.5` ou `1 stud`**.
  - Degraus de escada: **`1 stud`** de altura (ou rampa invisível colidível para escadas detalhadas).
  - **Limiar anti-ruído:** evite sub-detalhes menores que **`0.5 stud`** quando usar textura de studs contínua (causa *clipping* visual nos círculos dos studs).
- **Anatomia de um Stud clássico/moderno (referência para bake e landmarks):**
  - Célula da grade: **`1 × 1 stud`**.
  - Diâmetro do pino: **`0.62 – 0.80 stud`** (`0.64` padrão moderno limpo; `0.80` estilo retrô 2003).
  - Altura do pino: **`0.18 – 0.25 stud`** com micro-chanfro de **`0.02 – 0.05 stud`** no topo para capturar brilho especular de plástico ABS.

---

## 2. Os 3 Pipelines de Studs no Blender → Roblox (Quando Usar Cada Um)

| Pipeline | Como funciona | Melhor para | Limites & Atenções |
|---|---|---|---|
| **1. `MaterialVariant` (`MaterialService`)** | `BaseMaterial = Plastic` + `ColorMap`, `NormalMap` (OpenGL `+Y`), `RoughnessMap` + **`StudsPerTile`** (`1`, `2` ou `4`) | **Pisos, paredes, plataformas e terreno modular** do mapa inteiro | Projeção world-space/triplanar-like: não exige UV perfeita em blocos simples, **0 polígonos extras**, preserva sons e física nativos |
| **2. `SurfaceAppearance` + UV 1-Stud Exata** | `SurfaceAppearance` dentro do `MeshPart` seguindo rigorosamente a **UV do Blender** (`stud_tools.apply_stud_uv_box`) | **Peças chanfradas, arcos, trim sheets, pilares e props** com AO ou desgaste | **Não usa `StudsPerTile`!** E **não aceita ORM empacotado**: use mapas separados (`ColorMap`, `NormalMap` OpenGL `+Y` Non-Color, `RoughnessMap`, `MetalnessMap`) |
| **3. Studs 3D Reais (`stud_tools.generate_top_studs_mesh`)** | Geometria cilíndrica real (`12` segs) apenas nos topos horizontais visíveis | **(a)** Fonte High-Poly para assar `NormalMap` + `AO` HD; **(b)** **Landmarks heroicos** vistos de muito perto | **PROIBIDO** usar studs 3D no mapa inteiro (estoura `20k tris/MeshPart` e derruba mobile). Sempre mantenha cada `MeshPart` `<= 12k tris` |

> **Dica estilo `dudeax/Roblox-HD-Studs`:** Ao criar placas base de bake `2×2` ou `4×4` studs (`stud_tools.create_stud_tile_highpoly(grid_n=2)`), assar `normal` + `ao` no plano `LP_StudTile` gera um tile perfeito para usar em `MaterialVariant` (`StudsPerTile = 2` ou `4`) ou em `SurfaceAppearance` com `studs_per_tile = 2.0` / `4.0` na UV!

---

## 3. Direção de Arte "Modern / Neoclassic Stud" (Modelagem de Alto Nível)

1. **Quebre o paredão liso ("Break the Box"):**
   - Recue janelas, portais e painéis em **`0.5` ou `1 stud`**.
   - Adicione faixas horizontais (*trims*) a cada **`8 – 12 studs`** de altura e chanfros finos (`0.03 – 0.05 stud`) + `Weighted Normal` para reflexo nítido de plástico injetado.
   - Use `WedgePart`/rampas modulares limpas para transições de telhados, contrafortes e bordas de arena.
2. **Coerência de Material:**
   - Mantenha a estética de **plástico ABS / pedra estilizada limpa** com variação sutil de `Roughness` (`±15–20%`) e AO nos cantos. **Não misture** texturas hiper-realistas sujas (ex.: concreto fotográfico) ao lado de plástico stud vibrante.
3. **Consolidação & Reúso de `MeshId`:**
   - Agrupe peças estáticas em kits modulares coesos (emendas soldadas sem faces internas), publique cada peça única 1 vez e instancie no Studio.

---

## 4. Utilitário Prático `stud_tools.py` (Blender 5.3 MCP & Headless)

Local: `.agents/skills/catalog-rng-stud-maps/scripts/stud_tools.py`

### Uso via MCP ao vivo (`execute_blender_code`)
```python
import sys, importlib
sys.path.insert(0, r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\catalog-rng-stud-maps\scripts")
import stud_tools; importlib.reload(stud_tools)

# 1. Configura grade 1:1 stud + manequim R6 (5 studs) em COL_Reference
print(stud_tools.setup_stud_scene(mode="studs", add_r6_ref=True))

# 2. Aplica UV box 1:1 stud sem esticamento (para SurfaceAppearance)
print(stud_tools.apply_stud_uv_box(objects=["SM_Pilar_Stud"], studs_per_tile=1.0))

# 3. Cria placa high-poly 2x2 + plano low-poly pronto para bake_maps.py
print(stud_tools.create_stud_tile_highpoly(grid_n=2, stud_diameter=0.64, stud_height=0.18))

# 4. Opcional (apenas para landmarks heroicos): gera studs 3D no topo plano
print(stud_tools.generate_top_studs_mesh("SM_AltarBase", spacing=1.0, segments=12))
```

### Uso Headless + Bake de Normal/AO + Auditoria UV
```powershell
# Gerar placa 2x2 e salvar .blend
python .agents/skills/blender-core/scripts/run_in_blender.py .agents/skills/catalog-rng-stud-maps/scripts/stud_tools.py -- --cmd highpoly_tile --grid 2 --save assets/blend/map/stud_tile_2x2.blend

# Assar Normal (OpenGL +Y) + AO para Roblox (sem ORM e sem DirectX!)
python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/stud_tile_2x2.blend .agents/skills/blender-pro-craft-roblox/scripts/bake_maps.py -- --low LP_StudTile --high HP_StudTile --maps normal ao --res 1024 --samples 64 --margin-px 16 --out assets/textures/studs

# Validar texel density + stretch <= 1.05 na peça final
blender -b -P .agents/skills/catalog-rng-map-building/scripts/uv_metrics.py -- --blend assets/blend/map/kit_stud.blend --objects SM_Pilar_Stud --texture-size 1024 1024 --meters-per-unit 0.28 --target-density 256 --density-tolerance 0.25 --max-stretch 1.05 --out assets/previews/stud_uv_qa.json
```

---

## 5. Contratos do Catalog RNG & QA Obrigatório

- **Zero Quebras no Mapa:** preserve todas as tags (`BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `RollZone`, `FloatingSpawnPillar`), `BattlePortalVortex` e os 8 `PromptAction`s definidos em [`catalog-rng-map-building`](../catalog-rng-map-building/SKILL.md) (além da guarda de `LobbyBuilder.luau:28`).
- **Portão Pré-Entrega (`blender-asset-qa`):** rode `qa_check.run(objects=["SM_MinhaPeca"], profile="roblox")` até `"pass": true` + `look(mode="angles")` em `material` e `wireframe` ao lado da referência R6 antes de importar para o Studio.
