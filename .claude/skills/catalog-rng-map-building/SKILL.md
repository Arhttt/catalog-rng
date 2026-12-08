---
name: catalog-rng-map-building
description: >-
  Especialista em criação, expansão e continuação de mapas no Roblox Studio e
  Blender 5.3 MCP para o Catalog RNG. Cobre fluxo não-destrutivo sobre mapas já
  existentes (Workspace.RollZone / BattleZone_Arena), contratos de gameplay
  (CollectionService tags, BattlePortalVortex, PromptAction), métricas R6
  (5 studs), kits modulares e landmarks no Blender, CollisionFidelity,
  iluminação, StreamingEnabled e Playtest QA.
---

# Catalog RNG — Criação & Continuação de Mapas (Studio + Blender 5.3)

> **Pré-requisitos no Blender:** [`blender-core`](../blender-core/SKILL.md) + [`blender-modeling-roblox`](../blender-modeling-roblox/SKILL.md) + [`blender-pro-craft-roblox`](../blender-pro-craft-roblox/SKILL.md) + [`blender-asset-qa`](../blender-asset-qa/SKILL.md).  
> **Mapas em estilo Studs:** carregue também [`catalog-rng-stud-maps`](../catalog-rng-stud-maps/SKILL.md) e [`stud-world-art-modeling`](../stud-world-art-modeling/SKILL.md) (direção de arte + `stud_pro_kit.py`).  
> **Base técnica combinada:** `EL4CTEO/blender-skills` (`blender-environment-kits`), `WildCake/roblox-blender-modelling`, `arjun988/blender-skills` (`environment-artist`, `vegetation-artist`, `stylized-style`) e `Roblox/roblox-blender-plugin`.  
> **Skills nativas do Roblox Studio MCP:** consulte `rbx-import-asset`, `rbx-convert-to-streaming` e `rbx-scene-analysis` quando importar meshes ou expandir regiões grandes.

---

## 1. Fluxo Não-Destrutivo para Continuar um Mapa Existente

1. **Inspecione antes de tocar em qualquer instância:**
   - **Roblox Studio MCP:** execute `list_roblox_studios` → `search_game_tree` (ex.: `Workspace.RollZone`, `Workspace.BattleZone_Arena`) → `inspect_instance` nos pontos de interesse → `screen_capture` antes de alterar.
   - **Blender MCP:** execute `get_scene_info` e `look` para entender o que já está aberto na cena.
2. **Preservação Estrita:** **nunca** apague, resete ou sobrescreva geometria, modelos ou pastas já existentes no mapa do usuário sem pedido explícito.
3. **Guarda Híbrida do Gerador Procedural (`LobbyBuilder.luau:28`):**
   - `LobbyBuilder.Build()` checa:
     ```luau
     if #CollectionService:GetTagged("BattleZone") > 0 then
         GachaCrateModels.EnsureTemplates()
         return
     end
     ```
   - **Modo Studio (mapa já montado no Place — padrão para continuar mapa existente):** trabalhe diretamente em `Workspace` via `Roblox_Studio` MCP e importe kits/landmarks do Blender mantendo as tags `CollectionService` intactas (especialmente `BattleZone`) para que o gerador procedural não reconstrua por cima do seu mapa.
   - **Modo Procedural (`Services/World/*`):** só edite `src/ServerScriptService/Services/World/*`, `WorldSetup.luau` ou `WorldAnimator.luau` quando a tarefa pedir explicitamente evolução do gerador procedural (mantendo `--!strict` e o portão `stylua`/`selene`/`rojo`/`lune`).

---

## 2. Contratos Obrigatórios de Gameplay no Mapa (Zero Quebras)

Qualquer edição ou expansão no mapa **deve preservar** os vínculos lidos pelo servidor e cliente:

### Tags `CollectionService`
| Tag | Tipo / Regra | Consumidores |
|---|---|---|
| `BattleZone` | `BasePart` (suporta caixa ou `Part` cilíndrica rotacionada em XZ) | `ZoneService.luau`, `CombatService.luau`, guarda de `LobbyBuilder.luau` |
| `BattleZoneSpawn` | `BasePart` (spawn na Arena a `CFrame + Vector3.new(0, 4, 0)`) | `ZoneService.luau` |
| `RollZoneSpawn` | `BasePart` / `SpawnLocation` (spawn no Lobby e âncora do raycast de `CatalogRNG_ArenaTeleportArea`) | `ZoneService.luau` |
| `RollZone` | `BasePart` (demarcação do terreno do Lobby) | `TerrainAndMountains.luau` |
| `FloatingSpawnPillar` | `Model` com `PrimaryPart` definido + atributos opcionais `FloatAmp`, `FloatSpeed`, `FloatPhase` | `WorldAnimator.luau` (levitação 60 FPS no cliente) |

### Instâncias Nomeadas Especiais
- **`BattlePortalVortex`** (`BasePart` em qualquer descendente de `workspace`, localizado por `workspace:FindFirstChild("BattlePortalVortex", true)` em `ZoneService.luau`): teleporte direto por toque para a Arena.
- **`Workspace.RollZone.Hub`** (`Folder` consultado por `GachaCrateModels.luau` ao garantir templates das caixas).

### `ProximityPrompt`s Interativos (`UIController.luau:600-623`)
Mantenha ou associe o atributo `PromptAction` (`prompt:SetAttribute("PromptAction", "<acao>")`) nos pontos interativos correspondentes:
- `OpenRoll_Cosmetics` · `OpenRoll_Gears` · `OpenRoll_Special`
- `OpenCustomizer` · `OpenIndex` · `OpenShop`
- `EnterBattleZone` · `ExitBattleZone`

---

## 3. Métricas R6 & Level Design

- **Rig Oficial = 100% R6 (`5 studs` de altura; `1 stud ≈ 0.28 m`):** mantenha um bloco/manequim R6 de referência em `COL_Reference` ao modelar no Blender.
- **Passagens e Degraus:**
  - Portas, arcos e corredores atravessáveis: **`>= 8 studs`** de altura e **`>= 6 studs`** de largura.
  - Degraus de escadas: **`<= 1.5 studs`** de altura (ou cubra degraus detalhados com uma rampa invisível colidível `CanCollide = true`, deixando o visual `CanCollide = false`).
- **Arena PvP (`BattleZone`):** mantenha o centro desobstruído para dashes e skills, respeite o raio de `85 studs` usado por `CombatBotService.luau` e preserve separação física clara entre `RollZone` e `BattleZone`.

---

## 4. Pipeline Blender 5.3 MCP → Roblox Studio para Ambiente

1. **Organização de Arquivos & Coleções:**
   - Salve arquivos editáveis em `assets/blend/map/<area_ou_kit>.blend`.
   - Exporte `.fbx` (`--preset roblox`) ou `.glb` (`--preset roblox_gltf`) para `assets/fbx/map/` (use `--batch` em `export_asset.py` para exportar kits modulares em lote).
   - Coleções recomendadas na cena: `COL_Reference` (manequim R6 `5 studs`), `COL_Map_Blockout`, `COL_Map_Geo` (`SM_<Area>_<Peca>`), `COL_Cutters`.
2. **Grid Modular & Pivot:**
   - Modele peças encaixáveis em múltiplos de **`1`, `2`, `4` ou `8 studs`**.
   - Posicione a `Origin` na base inferior (centro da base ou canto de encaixe) para alinhamento limpo no Studio.
3. **Orçamento de Triângulos por `MeshPart` (teto rígido Roblox `20.000 tris`):**
   - **Kits modulares** (paredes, pisos, pilares, cercas, pontes): **200 – 3.000 tris**.
   - **Rochas, folhagem e props de cenário:** **150 – 1.200 tris**.
   - **Landmarks / Estruturas Heroicas** (altares, portais, pavilhões): **2.000 – 12.000 tris** (se ultrapassar, separe em múltiplos `MeshPart`s lógicos).
4. **Materiais & Exportação:**
   - Nós procedurais do Shader Editor **não exportam**. Asse para PBR (`SurfaceAppearance`: `ColorMap`, `NormalMap` OpenGL `+Y` em `Non-Color`, `RoughnessMap`, `MetalnessMap`, `<= 1024²`) ou use paleta/trim-sheet estilizada (veja [`blender-pro-craft-roblox`](../blender-pro-craft-roblox/SKILL.md)).
   - Importe no Studio via skill `rbx-import-asset` (Open Cloud) ou Asset Manager do Studio.
5. **Regras de Arquitetura Roblox (`WildCake/roblox-blender-modelling`):**
   - **Meaningful Motion Groups:** um objeto Blender ou ilha desconectada **não** é motivo para virar outro `MeshPart` — consolide estáticos por grupo rígido; separe apenas o que se move independentemente.
   - **Emendas Contínuas Soldadas:** em estradas, rampas, muros e arcos unidos, `Join` sozinho não basta — solde os vértices da emenda e apague tampas internas duplicadas.
   - **Reúso de Protótipos (`MeshId`):** publique cada peça modular única uma única vez e instancie no Studio em vez de subir cópias duplicadas.
   - **Composição Grande → Média → Pequena:** árvores/estruturas → arbustos/rochas → detalhes/trim sheets/decals para quebrar repetição visual.
6. **Scripts Prontos de Ambiente (`.agents/skills/catalog-rng-map-building/scripts/`):**
   ```powershell
   # Terreno procedural com erosão e platô plano para lobby/arena
   python .agents/skills/blender-core/scripts/run_in_blender.py .agents/skills/catalog-rng-map-building/scripts/terrain.py -- --size 120 --res 257 --height 24 --type ridged --erosion 30 --flatten 0 0 28 --material --save assets/blend/map/terreno.blend

   # Scatter Poisson por inclinação e altura (árvores, rochas, arbustos)
   python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/terreno.blend .agents/skills/catalog-rng-map-building/scripts/scatter.py -- --target Terrain --collection COL_Trees --density 0.02 --min-distance 5 --max-slope 25 --save assets/blend/map/terreno_populado.blend

   # Validação de grid modular, pivots e emendas de kit
   python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/kit.blend .agents/skills/catalog-rng-map-building/scripts/kit_check.py -- --objects SM_Wall_4s SM_Floor_4s --grid 0.5 --fix --save assets/blend/map/kit.blend

   # Auditoria física de UV (texel density + stretch direcional)
   blender -b -P .agents/skills/catalog-rng-map-building/scripts/uv_metrics.py -- --blend assets/blend/map/kit.blend --objects SM_Wall_4s --texture-size 1024 1024 --meters-per-unit 0.28 --target-density 256 --density-tolerance 0.25 --max-stretch 1.25 --out assets/previews/uv_report.json

   # Auditoria de grupos de movimento antes da exportação
   blender -b -P .agents/skills/catalog-rng-map-building/scripts/check_export.py -- --blend assets/blend/map/kit.blend --plan assets/blend/map/export_plan.json --out assets/previews/export_report.json
   ```

---

## 5. Montagem no Roblox Studio, Colisão, Iluminação & Mobile/`StreamingEnabled`

- **Propriedades base de cenário estático:** `Anchored = true` e `RenderFidelity = Enum.RenderFidelity.Automatic`.
- **Guia de `CollisionFidelity`:**
  - `Box`: pisos retos, paredes, plataformas e blocos de fundação.
  - `Hull`: rochas, troncos, pilares e props fechados.
  - `PreciseConvexDecomposition`: apenas em arcos, cavernas ou interiores realmente atravessáveis — sempre que possível, prefira *collision proxy* invisível simples + mesh visual com `CanCollide = false`.
- **Decoração pura** (folhas altas, arbustos, grama, detalhes suspensos): `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false`.
- **Iluminação & Leitura de VFX:** ao ajustar `Lighting`, `Atmosphere`, `ColorCorrection` ou `BloomEffect`, mantenha `BloomEffect.Threshold >= 1.05` e contraste suficiente para não apagar VFX brancos e cores de `Rarities.luau`.
- **Performance em expansões grandes:** consulte `rbx-scene-analysis` para contagem de instâncias/memória e `rbx-convert-to-streaming` se habilitar ou ajustar `StreamingEnabled`.

---

## 6. Portão de QA & Verificação Antes de Entregar

1. **Blender (`blender-asset-qa`):**
   - Rode `qa_check.run(objects=["SM_MinhaPeca"], profile="roblox")` passando **um ativo lógico por vez** até `"pass": true`.
   - Inspecione visualmente com `look(mode="angles")` em `material` e `wireframe` ao lado da referência R6.
2. **Roblox Studio MCP:**
   - Confirme que todas as tags `CollectionService` e atributos `PromptAction` necessários estão intactos.
   - Rode playtest (`start_stop_play` → `get_console_output` → `screen_capture`) validando spawn no Lobby, travessia R6 sem quedas/enroscos e teleporte Arena ↔ Lobby com `0` erros no Console.
3. **Se algum `.luau` foi modificado:** execute `stylua --check src/`, `selene src/`, `rojo build -o CatalogRNG.rbxlx` e `lune run tests/run_all.luau`.
