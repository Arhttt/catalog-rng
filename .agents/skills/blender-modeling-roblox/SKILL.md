---
name: blender-modeling-roblox
description: Especialista em modelagem de Gears, armas, itens, peças modulares de mapa, landmarks e props estilizados/hard-surface no Blender 5.3 para Roblox (100% Rig R6). Fluxo Blockout → Stack não-destrutiva → UV/Textura → Asset QA → Exportação .fbx/.glb.
---

# Modelagem Hard-Surface & Estilizada para Roblox (Rig R6)

> **Pré-requisito:** carregue `blender-core` antes. Toda entrega passa obrigatoriamente por `blender-asset-qa`. Para UV/Texel Density, Baking Cycles e Geometry Nodes avançados use [`blender-pro-craft-roblox`](../blender-pro-craft-roblox/SKILL.md); para mapas/level design use [`catalog-rng-map-building`](../catalog-rng-map-building/SKILL.md) e, para mapas em Studs, [`catalog-rng-stud-maps`](../catalog-rng-stud-maps/SKILL.md).  
> **Base combinada:** `EL4CTEO/blender-skills` (`blender-hardsurface-modeling`, `blender-export-pipelines`) + `arjun988/blender-skills` (`blender-modeler`) + `WildCake/roblox-blender-modelling`.

---

## 1. Regras Específicas do Catalog RNG (Sobrepor ao Guia Genérico)

- **Rig Oficial = 100% R6:** este projeto **NÃO usa R15 nem Layered Clothing**. Ignore qualquer seção R15/Layered Clothing em [`references/roblox.md`](references/roblox.md) e siga apenas as regras de `MeshPart`, `SurfaceAppearance`, eixos e limites de triângulos.
- **Escala & Referência R6:** boneco R6 tem **5 studs** de altura (`1 stud ≈ 0.28 m` ou `0.01` via preset Roblox conforme `export_asset.py`). Sempre modele ao lado de um bloco/manequim R6 de referência em `COL_Reference` e meça `ob.dimensions`.
- **Pivot / Encaixe:**
  - **Gear:** posicione o ponto de empunhadura exatamente onde o `Right Arm` R6 segura (`Origin` limpo no cabo/centro da empunhadura) para calibrar fácil no `GearGripProfiles.luau`.
  - **Mapa / Kit Modular:** posicione a `Origin` na base inferior ou canto de encaixe em múltiplos de `1/2/4/8 studs`, pensando na `CollisionFidelity` do Studio (`Box`, `Hull` ou proxy simples em arcos/interiores).
- **Orçamento de Triângulos (limite rígido Roblox `20.000 tris` por `MeshPart`):**
  - Armas / Gears comuns: **800 – 4.500 tris** (teto suave `10.000 tris`).
  - Itens pequenos/projéteis: **150 – 800 tris**.
  - **Ambiente / Mapa:** kits modulares (paredes, pisos, pilares, cercas, pontes) **200 – 3.000 tris**; rochas, folhagem e props de cenário **150 – 1.200 tris**; landmarks e estruturas heroicas **2.000 – 12.000 tris** (separe em múltiplos `MeshPart`s lógicos se exceder).
- **Proibido estilo 2018:** nunca empilhe blocos brutos sem chanfros, proporção ou silhueta.
- **Consolidação & Protótipos (`WildCake`):** consolide peças estáticas por grupo rígido de movimento (não crie um `MeshPart` por ilha solta), solde emendas contínuas (`Join` + *merge* sem faces internas) e reutilize o mesmo `MeshId` ao instanciar no Studio.

---

## 2. Fluxo Obrigatório (Blockout → Export)

1. **Setup de Coleções (`COL_Reference`, `COL_Blockout`, `COL_Cutters`, `COL_Geo`):** nomeie `SM_<Asset>_<Parte>` desde a criação.
2. **Blockout & Silhueta:** bloqueie proporções reais com primitivas e **aprove a silhueta via MCP `look(mode="angles")`** antes de detalhar.
3. **Transformações limpas:** aplique escala/rotação (`transform_apply(rotation=True, scale=True)`) **antes** de `Bevel`, `Boolean` ou `Solidify`.
4. **UV antes do Bevel (Mid-Poly):** marque seams e abra UVs na malha base antes de empilhar bevels pesados; depois execute `scripts/apply_stack.py` na ordem:
   ```
   1. Mirror (use_clip=True, use_mirror_merge=True)
   2. Array / Solidify
   3. Boolean (EXACT ou MANIFOLD, cutters em COL_Cutters com display WIRE)
   4. Bevel (limit_method="ANGLE" 30° ou "WEIGHT", use_clamp_overlap=True, harden_normals=True, miter_outer="MITER_ARC")
   5. Weighted Normal (mode="FACE_AREA", keep_sharp=True, weight=50)
   ```
   *(Em vez de `auto_smooth` antigo, use `shade_auto_smooth` / `bevel_weight_edge` + `sharp_edge` em `me.attributes`.)*
5. **Materiais & Toon/PBR:**
   - **Importante para Roblox:** nós procedurais do Shader Editor **não exportam**! Para texturas ricas, asse para mapas `Image Texture → Principled BSDF` (PBR para `SurfaceAppearance`: `BaseColor`, `Normal` como Non-Color, `Roughness`, `Metallic`) ou use paletas/`Toon` simplificadas via `scripts/toon_setup.py` + atlas baked.
   - Prefixo de materiais: `M_<Nome>` e texturas `T_<Nome>`.
6. **QA Obrigatório (`blender-asset-qa`):** rode `qa_check.run(..., profile="roblox")` e inspecione `look` em `material` e `wireframe`.

---

## 3. Exportação para o Projeto (`assets/`)

- Salve o arquivo editável em `assets/blend/weapons/<nome>.blend` (Gears) ou `assets/blend/map/<nome>.blend` (kits modulares, props de cenário e landmarks), preservando os modificadores antes de colapsar.
- Exporte uma cópia aplicada via `scripts/export_asset.py` para `assets/fbx/<nome>.fbx` ou `assets/fbx/map/<nome>.fbx` (`--preset roblox`, ou `.glb` com `--preset roblox_gltf`; use `--batch` para exportar cada peça top-level de um kit modular no ponto de origem):
  ```powershell
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/weapons/arma.blend .agents/skills/blender-modeling-roblox/scripts/export_asset.py -- --preset roblox --objects SM_Arma --out assets/fbx/arma.fbx
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit_ruinas.blend .agents/skills/blender-modeling-roblox/scripts/export_asset.py -- --preset roblox --collection COL_Map_Geo --batch --out assets/fbx/map/
  ```
- **Verificação pós-exportação:** confirme arquivo não-vazio e valide dimensões/escala (`1 stud`, sem escala `100×` invertida). Consulte [`references/roblox.md`](references/roblox.md) quando exportar múltiplos `MeshPart`s ou `SurfaceAppearance`.
