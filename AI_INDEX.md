# AI_INDEX.md — Mapa Rápido de Navegação para IAs

> **Ordem de leitura em nova sessão:**
> 0. [`AGENTS.md`](AGENTS.md) — orquestra multi-modelo (Neon → `pro` / `flash` / `flash_lite`) e regras de delegação
> 1. [`PROJECT_STATE.md`](PROJECT_STATE.md) — estado atual, contagens reais e restrições ativas
> 2. [`CLAUDE.md`](CLAUDE.md) — regras raiz de Luau, R6 e Zero Trust
> 3. [`ARCHITECTURE.md`](ARCHITECTURE.md) — camadas, bootstrap e contratos de rede
> 4. [`DECISIONS.md`](DECISIONS.md) — ADRs permanentes (R6, mapa intocável, UI, packages)
> 5. [`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md) — protocolo de execução e portões de validação

---

## Skills Executáveis do Projeto (`.agents/skills/`)

### Pipeline Blender 5.3 MCP & R6 (Padrão 3D / Animação / VFX)
- [`blender-core`](.agents/skills/blender-core/SKILL.md) — fundação Blender 5.3 (`mcp-for-blender` ao vivo ou headless), regras API 5.x, coleções `COL_*` e roteamento
- [`blender-modeling-roblox`](.agents/skills/blender-modeling-roblox/SKILL.md) — modelagem hard-surface/estilizada R6, pivot/grip, UV/bake PBR e exportação `.fbx`/`.glb`
- [`blender-animation-r6`](.agents/skills/blender-animation-r6/SKILL.md) — animação **100% R6** em Blender 5.3 (slots/channelbags, `QUATERNION`, curvas Bezier, `loop_check`, `bake_action`, `roblox_animations`)
- [`blender-vfx-stylized`](.agents/skills/blender-vfx-stylized/SKILL.md) — VFX Meshes 3D e Flipbooks `1024×1024` `Grid4x4` em 4 camadas brancas (`edge_hits >= 4px` + Regra do Vermelho; SFX fica fora do Blender)
- [`blender-asset-qa`](.agents/skills/blender-asset-qa/SKILL.md) — portão obrigatório pré-entrega (`qa_check --profile roblox` + inspeção visual MCP `look`)

### Orquestra & Gameplay Luau
- `catalog-rng-orchestrator` — orquestra multi-modelo (definições `pro`/`flash`/`flash_lite` e workflows paralelos `run_workflow`)
- `catalog-rng-gear-creation` — padrão modular de Gears, calibração R6 (`GearGripProfiles`/`GearVisualService`), animações FK (`GearAnimRegistry`) e SFX (`GearSFXProfiles`)
- `catalog-rng-anime-vfx-skills` — arquitetura O(1) (`GearVFXDirector` + `GearVFX/*`), `VFXPrimitives`, auras e Impact Frames
- `catalog-rng-vfx-upgrade` — flipbooks `4×4` em 4 camadas brancas + `edge_hits_qa.py` + `pack_flipbook.py`
- `catalog-rng-animation-upgrade` — integração animações R6 + Keyframe Markers e Game Feel
- `catalog-rng-sfx-upgrade` — pipeline `.ogg` fora do Blender + `SoundManager` / `SoundGroup`s
- `catalog-rng-quality-review` — Preview Gate, R6, LOD mobile, Regra do Vermelho e QA

## Documentação de Design & Roadmap (`docs/`)

- `docs/MASTER_DESIGN_DOCUMENT.md` — visão de Game Design alinhada ao R6 (para números implementados, consulte `src/ReplicatedStorage/Config/`)
- `CATALOG_RNG_DEVELOPMENT_AUDIT.md` — auditoria completa de desenvolvimento assistido por IA

### Documentação de Workflow & Auditoria (`docs/workflow/`)
- `docs/workflow/VIDEO_WORKFLOW_ANALYSIS.md` — Engenharia reversa do workflow procedural (PhotoCraft MCP + 4 camadas brancas + flipbook 4×4 + QA) aplicado ao Catalog RNG
- `docs/workflow/ANIMATION_AI_PIPELINE_ANALYSIS.md` — Estudo do workflow `YorusDevs (X8L-mP92zcA)` e pipeline R6 data-driven (`GearAnimClips` + clearance QA + cues determinísticos)
- `docs/workflow/PROJECT_AUDIT.md` — Auditoria técnica e de riscos do projeto (Config, Bootstrap, VFX, R6, Servidor Real, Mobile; mapa apenas registrado como intocável)
- `docs/workflow/CATALOG_RNG_ROADMAP.md` — Roadmap R1–R6 concluído em etapas independentes (sem alterações no mapa)
- `docs/workflow/CATALOG_R6_AUDIT_REPORT.md` — Relatório completo da auditoria dos 136 itens de `CatalogItems.luau` em rig R6 (incluindo os 18 UGC `> 10B`)
- `docs/workflow/references/photocraft-mcp-and-layer-spec.md` — Especificação de camadas brancas, flipbook 4×4 e regra `edge_hits >= 4px` / vermelho
- `docs/workflow/prompts/video-prompts-and-adaptations.md` — Prompts literais do estudo e templates adaptados para o Catalog RNG

## Vault Obsidian (Documentação Viva & Orquestra)

- `C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG vault\Catalog Rng\00 - Dashboard Catalog RNG.md` — Hub central (GDD, Arquitetura, Orquestra de Agentes, Canvas visuais, QA e Templates)

## Não Leia (Pesado / Terceiros)

- `src/ReplicatedStorage/Packages/**`
- `src/ServerScriptService/Libs/ProfileService.luau`
- `../CatalogRNG_Tools/**`
