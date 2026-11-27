# PROJECT STATE — CATALOG RNG

> **Última Atualização:** 2026-11-26  
> **Propósito:** Retrato vivo e enxuto do estado real do projeto para abertura rápida de sessões.

---

## 1. Fatos Fixos do Ambiente (Nunca Assumir o Contrário)

- **Rig Oficial:** **100% R6** (`Torso`, `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`). **Não** use R15 (`RightHand`, `UpperTorso`, Layered Clothing).
- **UI:** 100% construída em código Luau em `src/StarterPlayer/StarterPlayerScripts/UI/`. **Não** existe `StarterGui/` no projeto.
- **Mapa Intocável:** `src/ServerScriptService/Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau` estão congelados e **não devem ser modificados**.
- **Ferramentas Externas:** `.venv-sfx/` e `tools/` (`Effekseer`, `MaterialMaker`, `roblox_blender_plugin`) foram movidos para `../CatalogRNG_Tools/` para manter o repositório Git enxuto.

---

## 2. Inventário Atual Real

- **Scripts Customizados:** 80 arquivos Luau (`--!strict` em 100%), sincronizados via `default.project.json` (Rojo 7.7.1).
- **Catálogo (`Config/`):**
  - `Rarities.luau`: 8 raridades (`Common` a `Impossible`).
  - `CatalogItems.luau`: 136 cosméticos em 6 categorias + 12 tons de pele.
  - `WeaponsData.luau`: 29 Gears com `Skill1 [E]` e `Skill2 [R]`.
  - `GearGripProfiles.luau`: 29 perfis de empunhadura R6.
- **Qualidade & Validação:**
  - `git` inicializado (`main`), `stylua.toml`, `selene.toml`, `rokit.toml` ativos.
  - `lune` e `luau-lsp` declarados em `rokit.toml` (pendente instalação local com acesso à rede via `rokit trust` + `rokit install`).

---

## 3. Últimas Entregas Concluídas

- Auditoria crítica completa ([`CATALOG_RNG_DEVELOPMENT_AUDIT.md`](CATALOG_RNG_DEVELOPMENT_AUDIT.md)) e workflow oficial ([`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md)).
- Higienização do workspace (`.venv-sfx` e `assets/tools` movidos para `../CatalogRNG_Tools/`), inicialização do Git e criação de `stylua.toml`, `selene.toml`, `rokit.toml`.
- Consolidação documental (`PROJECT_STATE.md`, `ARCHITECTURE.md`, `DECISIONS.md`, remoção de contradições R15 vs R6).
- **Etapa R1–R2 (VFX Anime 4-Camadas `4×4` + Pool):** 12 folhas brancas `1024×1024` `Grid4x4` geradas com `edge_hits_qa.py` (`edge hits: none`), aprovadas, publicadas e integradas em `VFXTextures.luau`, `VFXPrimitives.luau` (`SpawnFourLayerFlipbook`, `SpawnShockRing`, `SpawnFlameBurst`, `SpawnSmokePuff`, `ObjectCache` + LOD mobile), `VFXHelper.PlayHitSpark`, todos os 5 módulos em `GearVFX/*` (29 Gears) e revelação `Mythic+` em `RollAnimator.luau`; `GearTrail` triangular antigo desativado (`UseTrail = false` em `GearGripProfiles.luau`).
- **Etapa R3 (Hardening R6 & Catálogo `136/136`):** Auditoria de todos os 136 itens (`136/136 OK`, `0` Layered Clothing, `18/18` UGC validados com `CreateHumanoidModelFromDescription(..., R6)` em [`docs/workflow/CATALOG_R6_AUDIT_REPORT.md`](docs/workflow/CATALOG_R6_AUDIT_REPORT.md)) e hardening em `GearVisualService.luau` (`IsFallback`, `inFlightLoads`, cooldown `8s`) + `CustomizerService.luau` (Zero Trust + guarda pós-yield).
- **Etapa R4 (Economia & Concorrência):** Escala geométrica de Luck na Caixa `Special` + teto `MAX_EFFECTIVE_LUCK = 250` em `EconomyConfig.luau`, correção do marco de Pity (`500/5000/50000` sem reset prematuro no Lendário) e trava `inFlightAction[player]` em `RollService.luau`, `isFiniteNumber` em `ProfileDataService.luau` e `RequiresGamePass` fail-safe em `SkillTreeConfig.luau`.
- **Etapa R5 (Paridade Mobile/Touch):** Dash direcional via `Humanoid.MoveDirection` e API pública de Sprint/Lock em `LocomotionController.luau`; cluster touch (`M1`, `M2`, `LOCK`, `RUN`) + escala dinâmica de `CombatDock` e guarda anti-bloqueio preso em `BattleHUD.luau`; escala/safe-area em `MiniHUDBuilder.luau`, `SidebarShell.luau` e `RollAnimator.luau`.
- **Etapa R6 (Higiene R6 & Documentação):** Alinhamento de `MASTER_DESIGN_DOCUMENT.md`, `ROBLOX_AI_RULES.md`, `blender_preview.py`, `preview_server.py`, skills e cabeçalhos de `CatalogItems`/`WeaponsData`/`ViewportPreview`/`SkinsView` para R6 e contagens reais (`136` cosméticos, `29` gears), além da atualização de `AI_INDEX.md`.

---

## 4. Próximos Passos Prioritários

1. Rodar `rokit trust lune-org/lune` + `rokit trust JohnnyMorganz/luau-lsp` + `rokit install` em terminal local com rede e criar testes unitários em `lune`.
2. Reconectar o plugin do Rojo no Roblox Studio e validar visualmente as telas no Device Emulator (Phone / Tablet) para a Etapa R5.
3. Definir `GamePassId`s reais em `SkillTreeConfig.luau` para os ramos `GamePassOnly = true` quando for publicar monetização em produção.
