# PROJECT STATE — CATALOG RNG

> **Última Atualização:** 2026-11-25  
> **Propósito:** Retrato vivo e enxuto do estado real do projeto para abertura rápida de sessões.

---

## 1. Fatos Fixos do Ambiente (Nunca Assumir o Contrário)

- **Rig Oficial:** **100% R6** (`Torso`, `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`). **Não** use R15 (`RightHand`, `UpperTorso`, Layered Clothing).
- **UI:** 100% construída em código Luau em `src/StarterPlayer/StarterPlayerScripts/UI/`. **Não** existe `StarterGui/` no projeto.
- **Mapa Intocável:** `src/ServerScriptService/Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau` estão congelados e **não devem ser modificados**.
- **Ferramentas Externas:** `.venv-sfx/` e `tools/` (`Effekseer`, `MaterialMaker`, `roblox_blender_plugin`) foram movidos para `../CatalogRNG_Tools/` para manter o repositório Git enxuto.

---

## 2. Inventário Atual Real

- **Scripts Customizados:** 78 arquivos Luau (`--!strict` em 100%), sincronizados via `default.project.json` (Rojo 7.7.1).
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
- Hardening de servidor/economia (`ApplyLuckToOutcomes` na Caixa Special, lock `inFlight` em `RollService`, teto de Luck, fallback fora do `templateCache` em `GearVisualService`, rate-limit em `CustomizerService`, `ADMIN_USER_IDS` em `AdminService`, `RollStripBuilder` branch fix) e início do fatiamento de monólitos (`CombatBotService` extraído de `CombatService`; `BoomboxUI` extraído de `LocomotionController`).

---

## 4. Próximos Passos Prioritários

1. Rodar `rokit trust lune-org/lune` + `rokit trust JohnnyMorganz/luau-lsp` + `rokit install` em terminal local com rede e criar testes unitários em `lune`.
2. Desativar plugins globais não relacionados a Roblox no Antigravity Plugins Manager para manter as 6 skills em `.agents/skills/catalog-rng-*` no budget de contexto.
3. Auditar os 136 `AssetId`s de `CatalogItems.luau` em rig R6 no Roblox Studio via MCP (especialmente os 18 UGC com ID > 10B) e definir política comercial das Gamepasses de `SkillTreeConfig.luau`.
4. Implementar Paridade Mobile/Touch (`BattleHUD`, câmera, navegação) e executar Piloto VFX R1 (`SwordsVFX` 4 camadas `4×4`).
