# CLAUDE.md — Regras Raiz do Projeto (Catalog RNG)

> **Leitura sob demanda (economia de tokens):** este arquivo basta para tarefas simples (abrir arquivo, commit, ajuste pontual). Abra os outros só quando a tarefa precisar:
> - [`PROJECT_STATE.md`](PROJECT_STATE.md): estado atual, regras de reimportação do mapa e próximos passos. Leia em tarefas de mapa, Studio ou planejamento.
> - [`ARCHITECTURE.md`](ARCHITECTURE.md) / [`DECISIONS.md`](DECISIONS.md): antes de mexer em serviços, remotes, dados ou arquitetura.
> - [`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md): só em tarefas grandes, de várias etapas.
> - [`docs/historico/ENTREGAS.md`](docs/historico/ENTREGAS.md): detalhe de entregas antigas. Leia só o trecho necessário (grep).
>
> Ao concluir uma entrega: 2–3 linhas no `PROJECT_STATE.md` e o detalhe no topo de `docs/historico/ENTREGAS.md`. Em arquivos com mais de 300 linhas, busque (Grep) e leia só o trecho necessário.

---

## 1. Verdades Fixas do Projeto

1. **Rig Oficial = 100% R6:** Todo combate, empunhadura (`GearGripProfiles`), animação (hoje só o `Animate` nativo) e ragdoll usa **R6** (`Torso`, `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`). Nunca gere código para R15 (`RightHand`, `UpperTorso`, Layered Clothing).
2. **UI Programática + Framewisp:** Janelas e lógica vivem em `src/StarterPlayer/StarterPlayerScripts/UI/`; os botões principais do lobby (`FW_*`) ficam no `StarterGui` (`DisplayOrder = 1`) e são gerenciados pelo `MiniHUDBuilder.luau`.
3. **Mapa em Evolução Controlada (ADR-002 revisto):** A continuação e expansão do mapa (`Workspace.RollZone` / `BattleZone_Arena`, kits Blender ou `Services/World/*`) está liberada via `catalog-rng-map-building` e `catalog-rng-stud-maps`. Nunca apague geometria já existente sem pedido explícito e preserve todas as tags (`BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `RollZone`, `FloatingSpawnPillar`), `BattlePortalVortex` e `PromptAction`s. Em tarefas que não são de mapa, mantenha `Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau` sem alterações.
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
- **Assets 3D / Mapas / Studs / Animação R6 / VFX (Blender 5.3 MCP):** Use o servidor MCP ao vivo `blender` (`mcp-for-blender`) e siga obrigatoriamente `.agents/skills/blender-core`, `blender-modeling-roblox`, `blender-pro-craft-roblox`, `catalog-rng-map-building`, `catalog-rng-stud-maps`, `blender-animation-r6`, `blender-vfx-stylized` e o portão `blender-asset-qa` (`qa_check --profile roblox` + `look`) antes de exportar para `assets/fbx/` ou `assets/fbx/map/`. SFX continua externo (`.ogg` via `catalog-rng-sfx-upgrade`). Ferramentas pesadas ficam em `../CatalogRNG_Tools/`.

---

## 5. Orquestra Enxuta (Claude Code)

A sessão principal (**Opus**) é o maestro e faz o trabalho normal **ela mesma**. Delegue a um subagente de `.claude/agents/` **somente** nestes casos (esta regra é o pedido explícito do dono do projeto para usar esses agentes):

| Situação | Agente | Modelo |
| --- | --- | --- |
| Busca ampla: achar onde algo vive ou mapear arquivos de uma tarefa quando exigir abrir muitos arquivos | `scout` | Haiku |
| Depois de editar `src/`: rodar o portão (`stylua`, `selene`, `luau-lsp`, `rojo build`, `lune`) | `gatekeeper` | Haiku |
| Lote repetitivo com padrão fechado (mesma mudança em várias Gears/módulos/configs) | `batch-builder` | Sonnet |

- **Nunca delegue** (fica com o Opus): `RollService`, `CombatService`, `ProfileDataService`, economia/sorte/pity, segurança Zero Trust, migrações, arquitetura, e trabalho visual iterativo de mapa/Blender.
- Tarefa pequena ou média que o Opus resolve em poucos passos: **não delegue** (subagente começa do zero e sai mais caro).
- Ao delegar ao `batch-builder`, escreva um contrato fechado: padrão exato, lista de arquivos, critério de pronto e o que está fora de escopo. Depois **revise o diff** antes de declarar pronto.
- Antes de delegar, mostre 1 linha: `🎯 Delegando → <agente> (<modelo>): <motivo>`.
