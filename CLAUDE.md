# CLAUDE.md — Regras Raiz do Projeto (Catalog RNG)

> **Leia antes de agir:** [`PROJECT_STATE.md`](PROJECT_STATE.md) → [`ARCHITECTURE.md`](ARCHITECTURE.md) → [`DECISIONS.md`](DECISIONS.md) → [`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md).

---

## 1. Verdades Fixas do Projeto

1. **Rig Oficial = 100% R6:** Todo combate, empunhadura (`GearGripProfiles`), animação (`GearAnimRegistry`) e ragdoll usa **R6** (`Torso`, `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`). Nunca gere código para R15 (`RightHand`, `UpperTorso`, Layered Clothing).
2. **UI = 100% Código:** Toda UI é construída em `src/StarterPlayer/StarterPlayerScripts/UI/`. Não existe `StarterGui/`.
3. **Mapa Intocável:** `src/ServerScriptService/Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau` estão congelados. Nunca edite sem ordem explícita.
4. **Pacotes Ativos:** Use `Trove`, `ObjectCache`, `spr`, `LightningBeams`. Não adicione uso de `Promise`, `RaycastHitbox`, `ShapecastHitbox` ou `Spring.luau`.

---

## 2. Padrões Obrigatórios de Luau Moderno

- `--!strict` na linha 1 de todo script/módulo. Evite `:: any` novo.
- Exclusivamente `task.wait()`, `task.spawn()`, `task.defer()`, `task.delay()`. Proibido `wait()`, `spawn()`, `delay()`.
- Serviços sempre via `game:GetService("...")`. Use `workspace` minúsculo.
- `Instance.new("Classe")` sem o 2º argumento (`parent`); atribua `.Parent` por último.
- Física moderna (`LinearVelocity`, `AlignOrientation`, `VectorForce`); nunca `BodyVelocity`/`BodyGyro`/`BodyPosition`.
- `:Connect()` e `:Destroy()`; nunca `:connect()` ou `:Remove()`.
- Mantenha módulos focados (80–250 linhas; teto de alerta 400 linhas para lógica). Edições sempre cirúrgicas.

---

## 3. Segurança Cliente-Servidor (Zero Trust)

- **RNG (`RollService`):** Cliente apenas pede o giro. Servidor valida lock `inFlight`, cooldown, saldo, sorte (com teto global) e Pity via `ProfileDataService`.
- **Combate (`CombatService`):** Cliente envia apenas intenção (`M1`, `M2`, `Skill1`, `Skill2`, `Block`, `Dash`). Servidor valida zona (`BattleZone`), estamina, stun, cooldown e calcula dano.
- **Cosméticos (`CustomizerService`):** Servidor valida posse, aplica rate-limit e executa `Humanoid:ApplyDescription`.

---

## 4. Portão de Validação & Assets

- **Terminal obrigatório:** `stylua --check src/` + `selene src/` + `rojo build -o CatalogRNG.rbxlx`.
- **Assets 3D/VFX/SFX:** Siga as skills em `.agents/skills/catalog-rng-*` e o **Preview Gate** (`assets/previews/`) antes de importar para o Studio. Ferramentas pesadas (`.venv-sfx`, `tools/`) ficam em `../CatalogRNG_Tools/`.
