# ARCHITECTURE DECISION RECORDS (DECISIONS) — CATALOG RNG

> Registro curto de decisões técnicas permanentes para evitar que futuras sessões desfaçam escolhas intencionais.

---

## ADR-001 — Rig Oficial: 100% R6
- **Data:** 2026-11-25
- **Decisão:** O Catalog RNG usa oficialmente **rig R6** para combate, grips (`GearGripProfiles`), animações (`GearAnimRegistry`, `LocomotionController`) e ragdoll (`CombatRagdoll`).
- **Motivo:** Todo o runtime e os rigs de animação Blender existentes já estão em R6; R6 reduz erros de escala/attachment e complexidade de manutenção.
- **Consequência:** Qualquer referência legada a R15 ou Layered Clothing deve ser removida, e todos os itens de `CatalogItems.luau` devem ser compatíveis com R6.

## ADR-002 — Mapa Procedural Congelado (Intocável)
- **Data:** 2026-11-25
- **Decisão:** `src/ServerScriptService/Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau` são **somente leitura / intocáveis**.
- **Motivo:** O mapa atual está aprovado pelo dono do projeto; alterações estruturais ou artísticas nele estão explicitamente fora de escopo.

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
