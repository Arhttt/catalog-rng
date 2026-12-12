# ARCHITECTURE DECISION RECORDS (DECISIONS) — CATALOG RNG

> Registro curto de decisões técnicas permanentes para evitar que futuras sessões desfaçam escolhas intencionais.

---

## ADR-001 — Rig Oficial: 100% R6
- **Data:** 2026-11-25
- **Decisão:** O Catalog RNG usa oficialmente **rig R6** para combate, grips (`GearGripProfiles`), animações (`Animate` nativo desde 2026-12-12; `LocomotionController` cuida do input) e ragdoll (`CombatRagdoll`).
- **Motivo:** Todo o runtime e os rigs de animação Blender existentes já estão em R6; R6 reduz erros de escala/attachment e complexidade de manutenção.
- **Consequência:** Qualquer referência legada a R15 ou Layered Clothing deve ser removida, e todos os itens de `CatalogItems.luau` devem ser compatíveis com R6.

## ADR-002 (Atualizado) — Mapa Liberado para Evolução Controlada (Studio + Blender 5.3 + Studs)
- **Data original:** 2026-11-25 | **Atualizado em:** 2026-12-05
- **Decisão:** O bloqueio anterior de mapa somente-leitura foi revisto a pedido do dono do projeto. A criação e continuação do mapa existente no Studio (`Workspace.RollZone`, `Workspace.BattleZone_Arena` e expansões) passa a ser guiada pelas skills [`catalog-rng-map-building`](.agents/skills/catalog-rng-map-building/SKILL.md), [`catalog-rng-stud-maps`](.agents/skills/catalog-rng-stud-maps/SKILL.md) e [`blender-pro-craft-roblox`](.agents/skills/blender-pro-craft-roblox/SKILL.md).
- **Modo Híbrido:** `LobbyBuilder.luau:28` preserva automaticamente mapas já existentes que possuam a tag `BattleZone` (`if #CollectionService:GetTagged("BattleZone") > 0 then GachaCrateModels.EnsureTemplates(); return end`).
- **Contratos Inegociáveis:** Nunca apagar geometria existente sem pedido explícito e sempre manter intactos `BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `RollZone`, `FloatingSpawnPillar`, `BattlePortalVortex`, `Workspace.RollZone.Hub` e os 8 `PromptAction`s de `UIController.luau`. `Services/World/*` permanece intocado em tarefas que não sejam de mapa.

## ADR-003 — UI 100% Programática (Sem `StarterGui/`)
- **Data:** 2026-11-25
- **Decisão:** Toda interface é gerada por código em `src/StarterPlayer/StarterPlayerScripts/UI/`.
- **Motivo:** Facilita versionamento em Git/Rojo e manutenção assistida por IA sem depender de instâncias XML no `.rbxlx`.

## ADR-004 — `Packages/` Ativos vs. Legados
- **Data:** 2026-11-25
- **Decisão:** Os pacotes efetivamente usados pelo projeto hoje são `Trove`, `ObjectCache`, `spr`, `LightningBeams` e `CameraShaker` (com `VFXHelper.PunchFOV` preferido para impacto de armas). `CombatService` usa detecção espacial server-side (`GetPartBoundsInBox`).
- **Consequência:** Não introduzir dependências de `Promise`, `RaycastHitbox`, `ShapecastHitbox` ou `Spring.luau` sem decisão explícita de migração.

## ADR-005 — Ferramentas Pesadas Externas Fora do Repositório
- **Data:** 2026-11-25
- **Decisão:** `.venv-sfx/` e `tools/` (`Effekseer`, `MaterialMaker`, `roblox_blender_plugin`) ficam em `../CatalogRNG_Tools/`, fora da árvore Git do projeto.
- **Motivo:** Evitar ~900 MB e >13.000 arquivos de terceiros poluindo buscas, indexação da IA e controle de versão.
