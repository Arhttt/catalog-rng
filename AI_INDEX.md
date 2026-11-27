# AI_INDEX.md — Mapa Rápido de Navegação para IAs

> **Ordem de leitura em nova sessão:**
> 1. [`PROJECT_STATE.md`](PROJECT_STATE.md) — estado atual, contagens reais e restrições ativas
> 2. [`CLAUDE.md`](CLAUDE.md) — regras raiz de Luau, R6 e Zero Trust
> 3. [`ARCHITECTURE.md`](ARCHITECTURE.md) — camadas, bootstrap e contratos de rede
> 4. [`DECISIONS.md`](DECISIONS.md) — ADRs permanentes (R6, mapa intocável, UI, packages)
> 5. [`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md) — protocolo de execução e portões de validação

---

## Skills Executáveis do Projeto (`.agents/skills/`)

- `catalog-rng-gear-creation` — padrão modular de Gears, calibração R6 (`GearGripProfiles`/`GearVisualService`), animações FK (`GearAnimRegistry`) e SFX (`GearSFXProfiles`)
- `catalog-rng-anime-vfx-skills` — arquitetura O(1) (`GearVFXDirector` + `GearVFX/*`), `VFXPrimitives`, auras e Impact Frames
- `catalog-rng-vfx-upgrade` — flipbooks `4×4` em 4 camadas brancas + `edge_hits_qa.py` + `pack_flipbook.py`
- `catalog-rng-animation-upgrade` — animações Blender → R6 (`retarget_mixamo_to_r6.py`), Keyframe Markers e Game Feel
- `catalog-rng-sfx-upgrade` — pipeline `.ogg` + `SoundManager` / `SoundGroup`s
- `catalog-rng-quality-review` — Preview Gate, R6, LOD mobile, Regra do Vermelho e QA

## Documentação de Design & Roadmap (`docs/`)

- `docs/MASTER_DESIGN_DOCUMENT.md` — visão de Game Design alinhada ao R6 (para números implementados, consulte `src/ReplicatedStorage/Config/`)
- `CATALOG_RNG_DEVELOPMENT_AUDIT.md` — auditoria completa de desenvolvimento assistido por IA

### Documentação de Workflow & Auditoria (`docs/workflow/`)
- `docs/workflow/VIDEO_WORKFLOW_ANALYSIS.md` — Engenharia reversa do workflow procedural (PhotoCraft MCP + 4 camadas brancas + flipbook 4×4 + QA) aplicado ao Catalog RNG
- `docs/workflow/PROJECT_AUDIT.md` — Auditoria técnica e de riscos do projeto (Config, Bootstrap, VFX, R6, Servidor Real, Mobile; mapa apenas registrado como intocável)
- `docs/workflow/CATALOG_RNG_ROADMAP.md` — Roadmap R1–R6 concluído em etapas independentes (sem alterações no mapa)
- `docs/workflow/CATALOG_R6_AUDIT_REPORT.md` — Relatório completo da auditoria dos 136 itens de `CatalogItems.luau` em rig R6 (incluindo os 18 UGC `> 10B`)
- `docs/workflow/references/photocraft-mcp-and-layer-spec.md` — Especificação de camadas brancas, flipbook 4×4 e regra `edge_hits >= 4px` / vermelho
- `docs/workflow/prompts/video-prompts-and-adaptations.md` — Prompts literais do estudo e templates adaptados para o Catalog RNG

## Não Leia (Pesado / Terceiros)

- `src/ReplicatedStorage/Packages/**`
- `src/ServerScriptService/Libs/ProfileService.luau`
- `../CatalogRNG_Tools/**`
