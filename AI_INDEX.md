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

- `docs/MASTER_DESIGN_DOCUMENT.md` — visão de Game Design (para números implementados, consulte `src/ReplicatedStorage/Config/`)
- `docs/workflow/PROJECT_AUDIT.md` & `docs/workflow/CATALOG_RNG_ROADMAP.md` — auditoria técnica anterior e roadmap VFX/hardening
- `CATALOG_RNG_DEVELOPMENT_AUDIT.md` — auditoria completa de desenvolvimento assistido por IA

## Não Leia (Pesado / Terceiros)

- `src/ReplicatedStorage/Packages/**`
- `src/ServerScriptService/Libs/ProfileService.luau`
- `../CatalogRNG_Tools/**`
