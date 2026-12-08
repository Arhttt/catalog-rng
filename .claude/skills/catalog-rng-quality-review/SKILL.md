---
name: catalog-rng-quality-review
description: >-
  Use this skill to perform art-direction, technical QA, R6 compatibility,
  mobile low-end budget, Roblox moderation (red/blood rule), AI provenance
  tracking, and Preview Gate approval before any new 2D texture, flipbook, 3D
  gear mesh, modular map/stud kit, landmark, animation, or UI asset enters
  Roblox Studio in Catalog RNG. For map building workflows, pair with
  catalog-rng-map-building or catalog-rng-stud-maps (preserve existing map
  geometry unless explicitly asked to replace it).
---

# Catalog RNG — Quality Review, Direção de Arte & Preview Gate

> **Complementaridade & Regra de Escopo:**
> - **MAPA EM EVOLUÇÃO CONTROLADA:** Alterações e expansões do mapa são liberadas sob [`catalog-rng-map-building`](../catalog-rng-map-building/SKILL.md) e [`catalog-rng-stud-maps`](../catalog-rng-stud-maps/SKILL.md), **sem apagar ou sobrescrever geometria já existente sem aprovação explícita do dono do projeto** e preservando contratos (`BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `BattlePortalVortex` e `PromptAction`s). Use também a paleta atual (tons claros, verde-azulado, madeira + cores de `Rarities.luau`) ou o estilo Stud definido para a área como referência de leitura.
> - Pipeline de Preview & QA Blender 5.3: [`blender-asset-qa`](../blender-asset-qa/SKILL.md) (`qa_check.py --profile roblox` + `look`) e [`blender-pro-craft-roblox`](../blender-pro-craft-roblox/SKILL.md) (`uv_metrics.py`)
> - Geração/Upgrade VFX: [`catalog-rng-vfx-upgrade`](../catalog-rng-vfx-upgrade/SKILL.md) e [`catalog-rng-anime-vfx-skills`](../catalog-rng-anime-vfx-skills/SKILL.md)
> - Gears & Rig R6: [`catalog-rng-gear-creation`](../catalog-rng-gear-creation/SKILL.md)

---

## 1. Objetivo e Regra Central ("A IA Não Tem Gosto")

Modelos de IA frequentemente declaram `"looks great, it's done"` para formas simétricas sem vida, anéis rígidos ("estilo Nintendo 64"), cortes com bordas quadradas ou sprites que violam a moderação do Roblox. Esta skill institucionaliza **6 Portões de Revisão (Quality Gates)** obrigatórios antes de exportar `.fbx` ou subir `.png`/`.ogg` ao Roblox Studio.

### Quando usar
- Antes de aprovar qualquer preview em `assets/previews/`.
- Após gerar texturas ou flipbooks `4×4` via PhotoCraft MCP, Python, Effekseer ou Material Maker.
- Antes de adicionar novos itens em `WeaponsData.luau`, `CatalogItems.luau` ou `VFXTextures.luau`.
- Ao revisar novos kits modulares de mapa, mapas em Studs, landmarks, iluminação, `CollisionFidelity` e contratos de zona antes de importar/publicar no Studio.

### Quando NÃO usar
- Nunca usar para apagar ou substituir partes já aprovadas do mapa existente sem pedido explícito do usuário.
- Não substitui `rojo build` nem testes de runtime no Studio (complementa-os antes do upload).

---

## 2. Os 6 Portões Obrigatórios (Workflow Passo a Passo)

### Portão 1 — Direção de Arte & Rubrica Visual (`references/art-critique-rubric.md`)
Reprove e exija nova iteração se aparecer qualquer um dos defeitos abaixo:
- **"Banana Simétrica" / Lua Perfeita:** Arco com largura uniforme e simetria espelhada. Exigir cabeça espessa + cauda longa e fina + assimetria orgânica.
- **"Mordida Quadrada":** Recortes artificiais em degraus retos (`90°`) na borda do corte. Rasgos devem seguir a tangente/fluxo do movimento.
- **"Flat Ends" (Pontas Cortadas):** Qualquer frame do flipbook `4×4` onde a ponta do slash termina reta em vez de afinar até zero.
- **"Estilo Nintendo 64":** Anéis, domos ou explosões com silhueta geométrica rígida/Facetada ou gradiente pobre. Exigir variação orgânica de raios, separação em camadas (`Rim`, `Body`, `Hot Core`, `Glow`) e leitura clara.

### Portão 2 — QA Técnico de Textura, Flipbook & Geometria
1. **Resolução máxima:** Texturas e sprite sheets `<= 1024 × 1024 px`.
2. **Margem livre (`edge_hits`):** Rodar obrigatoriamente:
   ```powershell
   python .agents/skills/catalog-rng-vfx-upgrade/templates/edge_hits_qa.py --input <arquivo.png> --grid 4 --margin 4
   ```
   Exigência: **`edge hits: none`** (`>= 4px` livres tanto na borda do sheet quanto nas bordas de cada célula `256×256`).
3. **Alpha-Bleed:** Confirmar dilatação de cor nas bordas transparentes para evitar auréola preta em filtragem bilinear.
4. **Orçamento de Triângulos & UV (Blender):** Mesh VFX `<= 1.500` tris · Gear/Weapon `<= 4.000` tris · Prop/Crate `<= 6.000` tris · Kit modular de mapa `200 – 3.000` tris · Landmark `<= 12.000` tris (teto rígido Roblox `20.000`). Em kits modulares e mapas em Studs, validar esticamento/densidade com `uv_metrics.py` (`catalog-rng-map-building/scripts/`).

### Portão 3 — Compatibilidade Estrita com Rig R6
- Verificar e **bloquear/sinalizar** qualquer asset de combate, animação ou cosmético que dependa exclusivamente de **R15**:
  - Malhas *Layered Clothing* (`WrapLayer`) ou acessórios sem encaixe válido em R6.
  - Rigs/animações com `UpperTorso`/`LowerTorso`/`RightHand` sem conversão para juntas R6 (`Torso`, `Right Arm`, `Left Arm`, `RootJoint`) e sem conjugação exata `c0Rot:Inverse() * R * c0Rot`.
- Garantir compatibilidade dos attachments reais no `Handle` (`GripPoint`, `BladeBase`, `BladeTip`, `MuzzlePoint`, `StaffTip`, `ShieldFace`).

### Portão 4 — Orçamento Mobile Low-End & `StreamingEnabled`
- Validar em `assets/previews/` e no código de integração que o asset respeita o teto de dispositivos móveis de entrada:
  - **VFX Burst:** `<= 36` partículas em desktop e **`<= 16–18`** em modo LOD mobile (redução automática quando `TouchEnabled` ou `SavedQualityLevel <= 3`).
  - **Camadas simultâneas:** Máximo `4` camadas em desktop e **`2`** (`Body + Hot Core`) em LOD mobile.
  - **Luzes dinâmicas (`PointLight`/`SpotLight`):** Máximo **`1–2`** simultâneas em skills `Epic+`, nunca em todo M1, sempre com timeout `<= 0.45s`.
  - **`StreamingEnabled` & Física:** Toda peça VFX deve ter `Anchored = true`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false` e não depender de instâncias fora do stream do jogador.

### Portão 5 — Moderação Roblox (Regra do Vermelho) & Proveniência de IA
1. **Regra Anti-Sangue (Moderação `403`):** Se o efeito/textura usa cor **vermelha** (ex.: `firebrand`, `crimson_staff`, `red_hyperlaser`, `Mythic`), verificar se o vermelho aparece **exclusivamente** como:
   - `✓ Glow` (aura difusa)
   - `✓ Flame` (línguas de fogo contínuas)
   - `✓ Smoke` (fumaça estilizada)
   **PROIBIDO:** gotículas, respingos (*splatter*) ou manchas vermelhas isoladas.
2. **Proveniência Obrigatória (`templates/asset_provenance_qa.json`):**
   - Todo asset gerado com apoio de IA ou ferramenta externa DEVE ter um arquivo `asset_provenance_qa.json` salvo dentro da pasta do preview (`assets/previews/<tipo>/<nome>/`).
   - Campos obrigatórios: `tool`, `model_or_generator`, `prompt_or_seed`, `license` (permitido apenas MIT, Apache-2.0, Unlicense, CC0 ou comercial equivalente; **proibido `CC-BY-NC` ou origem desconhecida**), `edge_hits_passed`, `r6_verified`, `red_rule_checked`, `mobile_lod_checked`, `approved_by_human`.

### Portão 6 — Harmonia Visual do Mapa, Contratos & Preview Gate Final
- Checar contraste contra a iluminação do mapa (**tons claros, verde-azulado, madeira** ou paleta Stud da área + cores de [`Rarities.luau`](../../../src/ReplicatedStorage/Config/Rarities.luau)):
  - Efeitos brancos puros sem contorno somem sob luz diurna clara → exigir `Rim`/contorno escuro sutil quando necessário.
  - UI nova segue [`UITheme.luau`](../../../src/StarterPlayer/StarterPlayerScripts/UI/UITheme.luau) Dark Obsidian com acentos ligados a `Rarities`.
- Em entregas de mapa, confirmar `CollisionFidelity` adequada (`Box`/`Hull`/proxy), `BloomEffect.Threshold >= 1.05`, folga R6 (`5 studs`) e preservação de tags `CollectionService` + `PromptAction`s (`catalog-rng-map-building`).
- Conferir preview visual (`blender_preview.py`, `look` no Blender ou folha PNG em `assets/previews/`) e só então autorizar upload/export `.fbx`.

---

## 3. Exemplos Práticos do Catalog RNG

- **Aprovar Slash de `illumina` / `azure_periastron`:** 4 camadas brancas `4×4` (`Rim`, `Body`, `Hot Core`, `Glow`), `edge_hits_qa.py` retorna `edge hits: none`, `AccentColor`/`SecondaryColor` injetados em runtime, modo mobile usa apenas `Body + Hot Core`.
- **Reprovar VFX de `firebrand` com faíscas redondas vermelhas:** Viola o Portão 5 (Regra do Vermelho). Solução: trocar faíscas por `StarFlare` dourado/âmbar e manter o vermelho apenas no `Glow` e `Flame` contínua.
- **Reprovar Cosmético UGC R15-only antes de entrar em `CatalogItems.luau`:** Viola o Portão 3 (Layered Clothing não veste corretamente em R6 e pode causar falha silenciosa no `ApplyDescription`).

---

## 4. Erros Comuns e Como Evitá-los

| Erro Comum | Como Evitar |
| --- | --- |
| Confiar no `"pronto"` da IA e subir textura com pixel na borda | Rodar `edge_hits_qa.py` obrigatoriamente antes do Preview Gate |
| Subir arquivo gerado sem registrar origem/licença | Bloquear merge/upload se faltar `asset_provenance_qa.json` preenchido |
| Usar R15 como rig de validação de escala ou animação | Validar sempre em rig **R6** (`5 studs`) em `assets/previews/` |
| Testar VFX só em fundo preto e ficar invisível no Lobby claro | Testar leitura tanto em fundo escuro quanto sobre tons claros / verde-azulado |
| Subir kit modular de mapa com textura esticada ou colisão pesada | Validar `uv_metrics.py` + `CollisionFidelity` (`Box`/`Hull`) antes do Studio |
