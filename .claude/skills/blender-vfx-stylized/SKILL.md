---
name: blender-vfx-stylized
description: Especialista em VFX estilizado/anime no Blender 5.3 para Roblox (Catalog RNG). Cobre modelagem de VFX Meshes (arcos de slash, cúpulas, anéis, feixes) com UVs limpas e renderização de flipbooks 1024×1024 Grid4x4 em 4 camadas brancas com transparência alpha.
---

# Blender VFX Estilizado & Flipbooks — Catalog RNG

> **Pré-requisitos:** carregue `blender-core` + `blender-asset-qa`.  
> **Fronteira obrigatória:** **VFX = Blender / Python | SFX = fora do Blender** (use `catalog-rng-sfx-upgrade` para áudios `.ogg`).  
> **Regras do jogo integradas:** `catalog-rng-anime-vfx-skills`, `catalog-rng-vfx-upgrade` e `edge_hits_qa.py`.

---

## 1. Os Dois Produtos de VFX no Blender para o Roblox

### A) VFX Meshes 3D (`COL_VFX` → `.fbx`/`.glb`)
Para arcos de corte (*slash*), cúpulas de impacto, anéis de choque, espinhos, tornados e cones de feixe:
1. **Topologia limpa e leve:** **150 – 1.500 tris** por mesh VFX. Use curvas/revolve/arrays não-destrutivos e aplique antes de exportar.
2. **UV orientada ao movimento (fundamental no Roblox):** abra o UV perfeitamente retangular/polar (`0..1`) alinhado na direção do ataque para que scripts em `GearVFX/*` e `VFXPrimitives.luau` possam deslizar/fade a textura na barra de ataque sem distorção.
3. **Material neutro:** deixe pronto para cor/transparência controlada no Roblox (Vertex Color/transparência ou textura branca com alpha suave nas bordas).
4. **QA obrigatório:** valide com `qa_check.run(..., profile="roblox")` (`inside_out_islands` = falso ou `DoubleSided = true` planejado no Studio; zero z-fighting).

### B) Flipbooks / Spritesheets Transparentes (`1024×1024`, `Grid4x4`)
Quando gerar explosões, impactos, fumaças ou energia animada para `VFXTextures.luau`:
1. **4 Camadas Brancas Desacopladas:** renderize versões em **branco puro + alpha transparente** para cada papel:
   - `Glow` (brilho externo suave)
   - `Rim` (contorno fino nítido)
   - `Body` (forma principal)
   - `Hot Core` (núcleo intenso central)
   *(A cor final é aplicada em runtime pelo `GearVFX/*` com `AccentColor`/`SecondaryColor`, permitindo reutilizar a mesma folha para dezenas de Gears!)*
2. **Setup no Blender 5.3:**
   - Motor: `BLENDER_EEVEE` (ou `CYCLES`) + `scene.render.film_transparent = True`.
   - Resolução por quadro: `256×256` RGBA PNG (`16` quadros = grade `4×4` final de `1024×1024`), câmera ortográfica centralizada, shader `Emission` branco + mistura alpha ou material toon (`scripts/toon_setup.py`).
3. **Travamentos Programáticos do Catalog RNG:**
   - **`edge_hits_qa.py`:** nenhum quadro pode cortar conteúdo encostado nos `4px` da borda da célula (`edge hits: none`, `exit 0`). Deixe margem de segurança na câmera!
   - **Regra do Vermelho (Moderação Roblox):** nunca desenhe gotas/respingos opacos que pareçam sangue ao gerar impactos/cortes (principalmente para armas vermelhas); gere formas geométricas de energia, fogo, faíscas e fumaça estilizada.

---

## 2. Integração Pós-Blender

- Salve fontes em `assets/blend/vfx/` e sheets finais em `assets/flipbooks/`.
- No Luau (`ReplicatedStorage/Utility/GearVFX/*` e `VFXPrimitives.luau`): recicle tudo via `ObjectCache` + `Trove` (zero órfãos em `CatalogRNG_ActiveVFX`) e respeite LOD Mobile.
