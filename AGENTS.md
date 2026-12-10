# AGENTS.md — Orquestra Multi-Modelo & Regras do Projeto (`Catalog RNG`)

> **Diretório padrão do projeto:** `C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG`
> **Vault companheiro (Obsidian):** `C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG vault\Catalog Rng`
> **Leitura inicial:** [`PROJECT_STATE.md`](PROJECT_STATE.md) (curto, estado atual) → [`CLAUDE.md`](CLAUDE.md). Sob demanda: [`ARCHITECTURE.md`](ARCHITECTURE.md) e [`DECISIONS.md`](DECISIONS.md) antes de mexer em arquitetura/serviços; [`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md) em tarefas grandes; [`docs/historico/ENTREGAS.md`](docs/historico/ENTREGAS.md) só para detalhe de entregas antigas (grep).

---

## 1. Regras Inegociáveis do Repositório

1. **Rig 100% R6:** Todo combate, grip (`GearGripProfiles.luau`), animação (`GearAnimRegistry.luau`, `LocomotionController.luau`) e ragdoll (`CombatRagdoll.luau`) usa **R6** (`Torso`, `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`). Proibido R15 (`RightHand`, `UpperTorso`, Layered Clothing).
2. **UI Programática + Botões Framewisp (`FW_*`):** Toda a lógica e janelas da UI vivem em `src/StarterPlayer/StarterPlayerScripts/UI/`. Os botões HUD principais do lobby (`FW_Index`, `FW_Boxes`, `FW_Potions`, `FW_Skills`, `FW_Cosmetics`, `FW_Skins`, `FW_Codes`, `FW_Roll`) ficam em `StarterGui` (`DisplayOrder = 1`, `ResetOnSpawn = false`) e são vinculados/escalados automaticamente pelo `MiniHUDBuilder.luau`.
3. **Mapa em Evolução Controlada (ADR-002 revisto):** Liberado pelo dono do projeto para expansão e continuação. Use obrigatoriamente `catalog-rng-map-building` (ou `catalog-rng-stud-maps` + `stud-world-art-modeling` para estilo Studs) + `blender-modeling-roblox` / `blender-pro-craft-roblox` + `Roblox_Studio` MCP; nunca apague geometria já existente sem pedido explícito e preserve 100% dos contratos (`BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `RollZone`, `FloatingSpawnPillar`, `BattlePortalVortex`, `Workspace.RollZone.Hub` e os 8 `PromptAction`s). Em tarefas que **não** são de mapa, mantenha `src/ServerScriptService/Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau` fora de escopo.
4. **Zero Trust 100% Server-Authoritative:** Cliente envia apenas intenções (`RollRequest`, `CombatAction`, `ApplySkin`). Toda validação de saldo, sorte, Pity, dano, zona (`ZoneService`) e posse ocorre no servidor.
5. **Luau Moderno (`--!strict`):**
   - `--!strict` obrigatório na linha 1; zero `:: any` novo sem justificativa em comentário.
   - Use apenas `task.wait()`, `task.spawn()`, `task.defer()`, `task.delay()`. Proibido `wait()`, `spawn()`, `delay()`.
   - Serviços sempre via `game:GetService("...")`; use `workspace` em minúsculo.
   - `Instance.new("Classe")` sem 2º argumento (`Parent`); atribua `.Parent` por último.
   - Física moderna (`LinearVelocity`, `AlignOrientation`, `VectorForce`); proibido `BodyVelocity`/`BodyGyro`/`BodyPosition`.
   - `:Connect()` e `:Destroy()`; nunca `:connect()` ou `:Remove()`.
   - Limpeza obrigatória com `Trove` e pool com `ObjectCache`.
6. **Pacotes Ativos (ADR-004):** Use `Trove`, `ObjectCache`, `spr`, `LightningBeams`, `CameraShaker`. Não adicione dependências de `Promise`, `RaycastHitbox`, `ShapecastHitbox` ou `Spring.luau` (`CombatService` usa `GetPartBoundsInBox`).
7. **Pastas Proibidas para Leitura de Agentes (Economia de Contexto):**
   - **NÃO LER:** `src/ReplicatedStorage/Packages/**`, `src/ServerScriptService/Libs/ProfileService.luau`, `../CatalogRNG_Tools/**`.
8. **Modularidade:** Não infle monólitos (`LocomotionController.luau` 2096L, `VFXPrimitives.luau` 1871L, `CombatService.luau` 1351L, `SkinsView.luau` 1174L). Prefira extrair submódulos focados (80–250 linhas; teto de alerta 400 linhas).

---

## 2. Matriz Oficial da Orquestra Multi-Modelo

O **Gemini 4 Neon (High)** atua como o **Cérebro / Maestro**. Ele nunca desperdiça contexto fazendo varreduras braçais ou edições repetitivas em lote; em vez disso, delega para os tiers especializados abaixo (definidos em `.agents/skills/catalog-rng-orchestrator/SKILL.md`).

| Agente | Tier / Modelo | Papel | Escopo Permitido (Arquivos / Ferramentas) | O que NÃO pode fazer |
| :--- | :--- | :--- | :--- | :--- |
| **Maestro (Principal)** | `inherit` (**Gemini 4 Neon High**) | Cérebro, Arquiteto-Chefe e Revisor Final | Planejamento Nível 1–4, `RemotesRegistry.luau`, `EconomyConfig.luau`, `SkillTreeConfig.luau`, `RollService.luau`, `ProfileDataService.luau`, `ProfileSanitizer.luau`, `CombatService.luau`, `CombatBotService.luau`, `CustomizerService.luau`, `GearVisualService.luau`, `ZoneService.luau`, `AdminService.luau`, fatiamento de monólitos, ADRs e revisão do `git diff`. | Ler dezenas de arquivos manualmente sem scout; preencher tabelas de catálogo em lote. |
| `security-perf-auditor` | `pro` | Auditor Sênior Isolado (sob demanda em Nível 2/3) | Leitura + análise focada em Zero Trust, `inFlightAction`, guarda pós-yield, `isFiniteNumber`, `Trove`, `ObjectCache`, órfãos em `CatalogRNG_ActiveVFX`, `RenderStepped` em UI, R6, preservação de contratos do mapa (`CollectionService`/`PromptAction`) e `CollisionFidelity`/`StreamingEnabled`. | Editar arquivos de gameplay ou tomar decisões de Game Design. |
| `ui-mobile-builder` | `flash` | Executor de UI Programática & Mobile | `src/StarterPlayer/StarterPlayerScripts/UI/**`, `Controllers/UIController.luau`. Paridade Desktop/Mobile (`TouchEnabled`, `CombatDock`, safe-area, cleanup de `RenderStepped`). | Importar `Services/`, criar lógica econômica/RNG no cliente, alterar mapa. |
| `vfx-sfx-gear-builder` | `flash` | Executor Blender 5.3 MCP, VFX, SFX & Empunhaduras R6 | `blender` MCP ao vivo (`.agents/skills/blender-core`, `blender-modeling-roblox`, `blender-animation-r6`, `blender-vfx-stylized`), `Utility/GearVFX/*`, `GearVFXDirector.luau`, `GearSFXProfiles.luau`, `SoundManager.luau`, `Config/GearGripProfiles.luau`, `assets/scripts/*`. | Mudar stats/dano em `CombatService`, pular `blender-asset-qa` ou produzir SFX no Blender. |
| `map-world-builder` | `flash` | Executor de Mapas, Kits Modulares, Studs & Level Design | `blender` MCP + `Roblox_Studio` MCP (`catalog-rng-map-building`, `catalog-rng-stud-maps`, `stud-world-art-modeling`, `blender-pro-craft-roblox`), `assets/blend/map/*`, `assets/fbx/map/*` e `Services/World/*` apenas quando explicitamente solicitado. | Apagar geometria existente sem pedido, quebrar tags/prompts do mapa ou editar combate/economia. |
| `qa-test-runner` | `flash` | Executor de Portões Estáticos & Runtime | `tests/run_all.luau`, `stylua --check src/`, `selene src/`, `luau-lsp`, `rojo build -o CatalogRNG.rbxlx`, `lune run tests/run_all.luau`, `edge_hits_qa.py`, `blender-asset-qa` (`qa_check.py --profile roblox` + `look`), Studio MCP (`start_stop_play`, `get_console_output`, `execute_luau`, `screen_capture`). | Alterar lógica de produção para "forçar" teste a passar. |
| `codebase-scout` | `flash_lite` | Batedor Somente-Leitura (Fan-out) | Varredura paralela em `src/` e `docs/`, devolvendo contratos/linhas/referências em JSON compacto ao Maestro (`Services/World/*` só quando o escopo for mapa). | Editar arquivos; ler `Packages/` ou `ProfileService.luau`. |
| `catalog-data-worker` | `flash_lite` | Operário de Tabelas & Handoff | Inserções padronizadas sob molde do Maestro em `CatalogItems.luau`, `WeaponsData.luau`, `GearGripProfiles.luau`, `GearSFXProfiles.luau`; atualização de `PROJECT_STATE.md`, `AI_INDEX.md` e nota de estado no Vault Obsidian. | Inventar preços, pesos, raridades ou regras de negócio. |
| `hygiene-checker` | `flash_lite` | Inspetor Pré-Lint & Conformidade R6 | Varredura rápida no diff por ausência de `--!strict`, `:: any`, `wait`/`spawn`/`delay`, `Instance.new` com 2 args, termos R15 (`RightHand`, `UpperTorso`, `Layered`), `print()` de debug e edições acidentais em `Services/World/*` fora de tarefas de mapa. | Editar código de lógica ou aprovar sozinho sem os portões do `qa-test-runner`. |

---

## 3. Regras de Roteamento & Medidor de Dificuldade (Quando Usar Cada Modo)

Antes de iniciar qualquer tarefa de código ou documentação, o Maestro **sempre classifica a dificuldade (Nível 1 a 4)** e exibe um aviso curto de 1 linha no início da resposta (ex.: `🎯 Dificuldade: Nível 2 (Subsistema único) — Roteamento: Flash (vfx-sfx-gear-builder) | Modelo recomendado no chat: Gemini 4 Neon Medium` ou `🎯 Dificuldade: Nível 3 (Multi-camada) — Roteamento: Workflow paralelo (Flash Lite + Flash + Pro) | Modelo recomendado no chat: Orchestrator (Gemini 4 Neon High)`).

1. **Execução Direta pelo Maestro (Nível 1 — Micro/Hotfix):**
   - Tarefa isolada em 1 único arquivo conhecido (<= 40 linhas) sem impacto arquitetural. Não gaste overhead de subagentes para um hotfix trivial. *(Modelo sugerido no chat: `Gemini 4 Neon Medium` ou `Gemini 4 Hydrogen Medium`.)*
2. **Delegação Única (`invoke_subagent`) — Tarefa Nível 2 Focada:**
   - Quando apenas um subsistema precisa agir (ex.: só UI mobile → `ui-mobile-builder`, só auditoria isolada → `security-perf-auditor`, só bateria de testes → `qa-test-runner`). *(Modelo sugerido no chat: `Gemini 4 Neon Medium` ou `Orchestrator`.)*
3. **Orquestração Paralela Obrigatória em Prompts Difíceis (`run_workflow` / `invoke_subagent`) — Nível 3 e Nível 4:**
   - **REGRA OBRIGATÓRIA:** Sempre que o prompt for difícil ou complexo (multi-arquivo, arquitetura, combate, economia, modelagem/animação 3D, novos sistemas ou refatorações grandes — Nível 3 e Nível 4), **é obrigatório acionar a Orquestra Multi-Modelo** em vez de tentar fazer tudo num único contexto inchado.
   - **Fluxo padrão:** Fan-out de `codebase-scout` (`flash_lite`) sobre vários módulos em paralelo → retorna resumo compacto para o Maestro decidir → dispara em paralelo `catalog-data-worker` (`flash_lite`) + `vfx-sfx-gear-builder` / `ui-mobile-builder` (`flash`) → segue para `hygiene-checker` (`flash_lite`) + `qa-test-runner` (`flash`) → aciona `security-perf-auditor` (`pro`) se envolver economia, remotes ou memória → Maestro revisa `git diff` e encerra. *(Modelo sugerido no chat: `Orchestrator (Gemini 4 Neon High)`.)*

---

## 4. Economia Inteligente de Tokens (Sem Trabalho Porco)

Economizar tokens significa **eliminar desperdício de contexto**, **nunca** cortar qualidade ou rigor técnico:

1. **Leitura cirúrgica:** Leia apenas os trechos relevantes (`StartLine`/`EndLine`) ou faça grep/busca curta antes de abrir arquivos grandes (`> 300` linhas). Nunca despeje arquivos inteiros ou pastas proibidas (`Packages/`, `ProfileService.luau`, `backups/`) no contexto.
2. **Modelo certo para cada etapa:** Delegue buscas/varreduras/tabelas para `flash_lite`, implementação isolada para `flash`, e reserve o modelo pesado (`pro`/`inherit`) para arquitetura, matemática, segurança e revisão final.
3. **Agrupe ferramentas e validações:** Execute `stylua`, `selene`, `rojo build` e `lune run tests/run_all.luau` em **uma única chamada** de verificação, e dispare leituras/edições independentes em paralelo.
4. **Qualidade inegociável (zero trabalho porco):** Nunca pule `--!strict`, validação server-authoritative, limpeza de memória (`Trove`), `stylua --check`, `selene`, `rojo build` ou testes `lune`. Prefira soluções limpas, completas e bem testadas de primeira para evitar retrabalho (retrabalho gasta 3× mais tokens).
5. **Pipeline Blender 5.3 MCP (Padrão Oficial 3D, R6, Mapas, Studs & VFX):** **Blender 5.3.0** conectado ao vivo via `mcp-for-blender` (`~/.gemini/config/mcp_config.json`, addon `roblox_animations` instalado; fallback headless em `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`). Todo modelo, kit modular/mapa, mapa em Studs, animação R6 e VFX 3D/flipbook deve seguir as skills oficiais em `.agents/skills/` (`blender-core`, `blender-modeling-roblox`, `blender-pro-craft-roblox`, `blender-animation-r6`, `blender-vfx-stylized`, `blender-asset-qa`, `catalog-rng-map-building`, `catalog-rng-stud-maps`, `stud-world-art-modeling`), baseadas em `EL4CTEO/blender-skills`, `WildCake/roblox-blender-modelling`, `arjun988/blender-skills`, `Cautioned/Blender-Animations-Plugin` e `LevyBytes/AI-SKILL-blender`. *(SFX continua fora do Blender via `catalog-rng-sfx-upgrade`.)*

---

## 5. Sincronização com o Vault Obsidian

Ao concluir entregas de Nível 2, 3 ou 4, manter sincronizados os espelhos vivos no Vault (`C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG vault\Catalog Rng`):
- `04 - Producao e QA/00 - Estado Atual e Proximos Passos.md` (equivalente ao `PROJECT_STATE.md`)
- `02 - Arquitetura Tecnica/04 - ADRs (Decisoes Arquiteturais).md` (se houver novo ADR em `DECISIONS.md`)
