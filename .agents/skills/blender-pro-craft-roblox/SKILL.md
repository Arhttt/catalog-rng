---
name: blender-pro-craft-roblox
description: >-
  Pipeline avançado de modelagem e lookdev no Blender 5.3 para Roblox:
  retopologia, UV e texel density, Trim Sheets, Smart Materials (edge wear,
  grime, dust), Baking Cycles separado para SurfaceAppearance (sem ORM,
  Normal OpenGL +Y), Geometry Nodes paramétricos e otimização de triângulos.
---

# Blender Pro Craft → Roblox (Blender 5.3)

> **Pré-requisito:** [`blender-core`](../blender-core/SKILL.md) + [`blender-modeling-roblox`](../blender-modeling-roblox/SKILL.md). Portão final obrigatório em [`blender-asset-qa`](../blender-asset-qa/SKILL.md).  
> **Scripts incluídos em `.agents/skills/blender-pro-craft-roblox/scripts/`** (adaptados de `EL4CTEO/blender-skills` MIT + `WildCake/roblox-blender-modelling` + `arjun988/blender-skills`).

---

## 1. Retopologia, UV & Texel Density (`texel_density.py`, `uv_pack.py`, `auto_retopo.py`)

- **Regras de Ouro de UV para Roblox:**
  1. **`Hard edges = UV seams`:** nunca coloque aresta marcada como *sharp* dentro de uma ilha UV sem seam quando for assar normal map.
  2. **Escala física & Stretch direcional:** além de igualar a densidade (`texel_density.py`), valide esticamento direcional com `uv_metrics.py` (`catalog-rng-map-building/scripts/`) e siga [`references/uv-quality.md`](references/uv-quality.md).
  3. **Empilhamento intencional & Trim Sheets:** ilhas idênticas (pilares, tábuas, parafusos) podem compartilhar UV quando o padrão e orientação fizerem sentido — ao assar mapas high-to-low, desloque cópias empilhadas em `+1 U` antes do bake.
- **Comandos prontos:**
  ```powershell
  # Retopologia rápida de malha densa (sculpt/scan/IA) dentro do orçamento
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/rocha.blend .agents/skills/blender-pro-craft-roblox/scripts/auto_retopo.py -- --objects Rocha_Sculpt --method quadriflow --tris 1200 --save assets/blend/map/rocha_low.blend

  # Unwrap com seams a partir de quinas > 60° e empacotamento com margem para mipmaps
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/blender-pro-craft-roblox/scripts/uv_pack.py -- --objects SM_Arco --method seams --seams-from-sharp 60 --res 1024 --margin-px 8 --save assets/blend/map/kit.blend

  # Medir e padronizar texel density (px/m) entre peças de um mesmo kit
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/blender-pro-craft-roblox/scripts/texel_density.py -- --objects SM_Arco SM_Pilar --res 1024 --set 256 --margin-px 8 --save assets/blend/map/kit.blend
  ```

---

## 2. Materiais PBR & Narrativa de Superfície (`build_pbr_material.py`, `smart_material.py`, `decal.py`)

- **Empilhamento físico:** **`Base → Edge Wear → Rust/Chip → Cavity Grime → Top Dust → Roughness Breakup (±25%)`**.
  - Curvatura pura fica artificial; `smart_material.py` injeta ruído em *object space* para variar desgaste nas bordas e sujeira nas cavidades.
  - Consulte valores medidos de albedo/metalness/roughness em [`references/pbr-values.md`](references/pbr-values.md).
- **Decals sem z-fighting (`decal.py`):** aplica plano projetado via *Shrinkwrap* a `2 mm` acima da superfície com `Dithered` alpha e sem sombra.
- **Comandos prontos:**
  ```powershell
  # Material PBR medido ou montado de pasta de texturas
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/blender-pro-craft-roblox/scripts/build_pbr_material.py -- --name M_Pedra --preset concrete --objects SM_Arco --save assets/blend/map/kit.blend

  # Camadas procedurais de desgaste, sujeira e poeira (antes do self-bake!)
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/blender-pro-craft-roblox/scripts/smart_material.py -- --objects SM_Arco --wear 0.35 --grime 0.35 --dust 0.25 --save assets/blend/map/kit.blend

  # Decal sem z-fighting
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/blender-pro-craft-roblox/scripts/decal.py -- --target SM_Arco --at 0 -0.1 2.0 --image assets/textures/runa.png --size 0.8 --save assets/blend/map/kit.blend
  ```

---

## 3. Baking Cycles para Roblox `SurfaceAppearance` (`bake_maps.py`) — Regra Crítica

> **ATENÇÃO ROBLOX (NÃO ERRAR):**
> 1. Nós procedurais e `smart_material.py` **NÃO exportam** para o Roblox — sempre asse antes de exportar!
> 2. **NÃO passe `--pack-orm` e NÃO passe `--directx`!** O `SurfaceAppearance` do Roblox exige **mapas separados** (`ColorMap`, `NormalMap` **OpenGL `+Y`** em `Non-Color`, `RoughnessMap` e `MetalnessMap` em escala de cinza).
> 3. Mantenha resolução `<= 1024×1024` para props/kits modulares (e no máximo `2048×2048` apenas para grandes landmarks heroicos).

```powershell
# Self-bake de smart_material / nós procedurais → texturas separadas para SurfaceAppearance
python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/blender-pro-craft-roblox/scripts/bake_maps.py -- --low SM_Arco --maps basecolor normal roughness metallic --res 1024 --samples 64 --margin-px 16 --out assets/textures/map

# Bake High-to-Low (ex.: sculpt/detalhes ou placas de studs HD)
python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/altar.blend .agents/skills/blender-pro-craft-roblox/scripts/bake_maps.py -- --low SM_Altar --high Altar_High --maps basecolor normal roughness metallic ao --res 1024 --samples 64 --margin-px 16 --out assets/textures/map
```
Depois do bake, aplique as texturas assadas no material final com `build_pbr_material.py --textures assets/textures/map` para que `qa_check.py` valide color spaces (`Non-Color` vs `sRGB`) e exporte limpo.

---

## 4. Modelagem Procedural com Geometry Nodes (`gn_builder.py`)

Use Geometry Nodes (API Blender 5.x, receitas em [`references/gn-recipes.md`](references/gn-recipes.md)) para construir cercas, pontes, arcos paramétricos, correntes, escadarias ou molduras ao longo de curvas:
```powershell
python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/ponte.blend .agents/skills/blender-pro-craft-roblox/scripts/gn_builder.py -- --spec assets/scripts/ponte_gn.json --apply PonteCurve --save assets/blend/map/ponte.blend
```
- Preserve o modificador no `.blend` fonte e realize/aplique apenas na cópia de exportação (`export_asset.py`).

---

## 5. Otimização & Contrato de Exportação (`mesh_stats.py`, `references/motion-and-export.md`)

- Valide orçamento de triângulos, número de materiais (*draw calls*) e VRAM de texturas antes do `blender-asset-qa`:
  ```powershell
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/blender-pro-craft-roblox/scripts/mesh_stats.py -- --objects SM_Arco SM_Pilar --budget roblox
  ```
- Consolide partes estáticas por grupo rígido de movimento, solde emendas contínuas (`Join` + *merge* sem faces internas) e reaproveite o mesmo `MeshId` para cópias instanciadas no Studio (veja [`references/motion-and-export.md`](references/motion-and-export.md)).
