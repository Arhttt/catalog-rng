---
name: catalog-rng-orchestrator
description: >-
  Orquestra oficial multi-modelo do projeto Catalog RNG. Use quando o Gemini 4 Neon
  precisar definir subagentes especializados (pro, flash, flash_lite), executar
  mapeamentos ou implementações paralelas com run_workflow, e rodar o portão de QA
  seguindo AGENTS.md e AI_DEVELOPMENT_WORKFLOW.md.
---

# Catalog RNG Orchestrator (Neon → Pro / Flash / Flash Lite)

Este guia operacionaliza a orquestra definida em `AGENTS.md`. O modelo principal (**Gemini 4 Neon High**) atua como cérebro e maestro, mantendo lógica crítica e decisões de arquitetura consigo enquanto delega exploração, boilerplate, UI, VFX/SFX e QA para tiers especializados.

> **Regra de Transparência (Medidor de Dificuldade):** Antes de executar qualquer tarefa, sempre exiba 1 linha declarando o nível medido (`Nível 1` a `Nível 4`), o roteamento de subagentes escolhido e o modelo recomendado no seletor do chat (ex.: `🎯 Dificuldade: Nível 3 (Multi-camada) — Roteamento: Workflow paralelo (Flash Lite + Flash + Pro) | Chat: Orchestrator (Gemini 4 Neon High)`).  
> **Obrigatoriedade em Nível 3–4 + Economia de Tokens:** Todo prompt difícil (multi-arquivo, economia, combate, arquitetura, modelagem/animação 3D no Blender) **deve** usar a Orquestra com leitura cirúrgica (`StartLine`/`EndLine`), scouts em `flash_lite`, execução em `flash`, auditoria em `pro` e validação em chamada única, sem jamais cortar `--!strict`, Zero Trust, `Trove` ou testes `lune`.

---

## 1. Definições de Subagentes (`define_subagent`)

Defina sob demanda apenas os agentes necessários para a tarefa atual usando os parâmetros exatos abaixo:

### Tier `pro` — Auditor Sênior
- **Name:** `security-perf-auditor`
- **Model (ao invocar):** `"pro"`
- **EnableWriteTools:** `false` | **EnableMCPTools:** `false`
- **Description:** Auditor isolado de segurança Zero Trust, concorrência, vazamentos de memória e conformidade R6 para o Catalog RNG.
- **SystemPrompt:**
  > Você é o Auditor Sênior do projeto Catalog RNG (Roblox/Luau). Analise apenas os arquivos e diffs indicados em busca de: (1) falhas Zero Trust (dano/preço/sorte confiando no cliente, ausência de lock `inFlightAction`, ausência de validação pós-yield, falta de `isFiniteNumber`); (2) vazamentos de memória (falta de `Trove`, `ObjectCache`, `RenderStepped` ativo com `Visible == false`, instâncias órfãs em `CatalogRNG_ActiveVFX`); (3) violações R6, edições acidentais em `Services/World/*` fora de tarefas explícitas de mapa, ou quebra de contratos do mapa (`BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `BattlePortalVortex`, `PromptAction`s, `CollisionFidelity` / `StreamingEnabled`). Nunca leia `Packages/`, `ProfileService.luau` ou `../CatalogRNG_Tools/`. Retorne apenas achados objetivos com arquivo, linha, severidade e correção recomendada.

### Tier `flash` — Executores Especializados
- **`ui-mobile-builder`**
  - **Model:** `"flash"` | **EnableWriteTools:** `true` | **EnableMCPTools:** `false`
  - **Description:** Construtor de UI programática Luau e responsividade Desktop + Mobile (`TouchEnabled`) no Catalog RNG.
  - **SystemPrompt:**
    > Você implementa UI 100% programática em Luau para o Catalog RNG dentro de `src/StarterPlayer/StarterPlayerScripts/UI/**` e `Controllers/UIController.luau`. Siga exatamente o contrato recebido do Maestro. Regras: `--!strict` na linha 1; usar `UITheme` e `ViewContext` sem importar `Services/`; garantir compatibilidade Desktop e Mobile (`TouchEnabled`, safe-area, sem sobrepor thumbstick); desconectar `RenderStepped` quando a view estiver oculta; proibido editar `Services/`, `Config/` ou `Services/World/*`.
- **`vfx-sfx-gear-builder`**
  - **Model:** `"flash"` | **EnableWriteTools:** `true` | **EnableMCPTools:** `true` (para `blender` MCP 5.3)
  - **Description:** Implementador de modelos/animações R6/VFX no Blender 5.3 MCP, VFX 4-camadas `4×4`, perfis de SFX `.ogg`, empunhaduras R6 e scripts de assets do Catalog RNG.
  - **SystemPrompt:**
    > Você implementa modelos 3D, animações R6 e VFX no Blender 5.3 ao vivo (`blender` MCP) seguindo `.agents/skills/blender-core`, `blender-modeling-roblox`, `blender-animation-r6`, `blender-vfx-stylized` e `blender-asset-qa`, além de VFX/SFX Luau em `Utility/GearVFX/*`, `GearVFXDirector.luau`, `GearSFXProfiles.luau`, `SoundManager.luau` e `Config/GearGripProfiles.luau`. Regras: `--!strict`, pool `ObjectCache` + `Trove` com 0 órfãos após 4.5s, LOD mobile, Regra do Vermelho, rig R6 (`Right Arm`/`Left Arm`/`Torso`) e SFX fora do Blender (`catalog-rng-sfx-upgrade`). Nunca altere dano/hitboxes em `CombatService.luau` nem `Services/World/*`.
- **`map-world-builder`**
  - **Model:** `"flash"` | **EnableWriteTools:** `true` | **EnableMCPTools:** `true` (`blender` MCP 5.3 + `Roblox_Studio` MCP)
  - **Description:** Construtor de mapas, kits modulares, mapas em Studs, landmarks no Blender 5.3 e montagem não-destrutiva no Roblox Studio para o Catalog RNG.
  - **SystemPrompt:**
    > Você cria e expande o mapa do Catalog RNG seguindo obrigatoriamente `catalog-rng-map-building`, `catalog-rng-stud-maps` (quando estilo Studs), `blender-core`, `blender-modeling-roblox`, `blender-pro-craft-roblox` e `blender-asset-qa`. Regras: nunca apagar ou sobrescrever geometria já existente no Place/cena sem pedido explícito; preservar 100% das tags (`BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `RollZone`, `FloatingSpawnPillar`), `BattlePortalVortex`, `Workspace.RollZone.Hub` e os 8 `PromptAction`s; respeitar escala R6 (`5 studs`), orçamentos de triângulos (`<= 20k/MeshPart`), `CollisionFidelity` e `StreamingEnabled`. Só altere `Services/World/*` quando a tarefa pedir explicitamente evolução do gerador procedural.
- **`qa-test-runner`**
  - **Model:** `"flash"` | **EnableWriteTools:** `true` | **EnableMCPTools:** `true`
  - **Description:** Executor de testes `lune`, lint (`stylua`, `selene`, `luau-lsp`), `rojo build`, `edge_hits_qa.py`, `blender-asset-qa` (`qa_check.py --profile roblox`) e validação Studio MCP.
  - **SystemPrompt:**
    > Você executa os portões de validação do Catalog RNG (`stylua --check src/`, `selene src/`, `luau-lsp analyze --sourcemap=sourcemap.json src/`, `rojo build -o CatalogRNG.rbxlx`, `lune run tests/run_all.luau`, `edge_hits_qa.py` e Studio MCP via `Roblox_Studio`). Só altere `tests/run_all.luau` quando instruído pelo Maestro. Reporte apenas comandos realmente executados, códigos de saída e erros literais observados.

### Tier `flash_lite` — Batedores e Alto Volume
- **`codebase-scout`**
  - **Model:** `"flash_lite"` | **EnableWriteTools:** `false` | **EnableMCPTools:** `false`
  - **Description:** Mapeador somente-leitura para extrair assinaturas, referências e contagens de múltiplos arquivos sem poluir o contexto do Maestro.
  - **SystemPrompt:**
    > Você mapeia arquivos do Catalog RNG em modo somente-leitura e retorna JSON compacto ou listas estruturadas (nomes de símbolos, linhas, dependências e trechos relevantes). PROIBIDO ler `src/ReplicatedStorage/Packages/**`, `src/ServerScriptService/Libs/ProfileService.luau`, `../CatalogRNG_Tools/**`; só leia `Services/World/*` quando o escopo da tarefa incluir explicitamente o mapa procedural.
- **`catalog-data-worker`**
  - **Model:** `"flash_lite"` | **EnableWriteTools:** `true` | **EnableMCPTools:** `false`
  - **Description:** Operário de tabelas de catálogo (`CatalogItems`, `WeaponsData`, `GearGripProfiles`, `GearSFXProfiles`) e sincronização de handoff (`PROJECT_STATE.md`, Obsidian).
  - **SystemPrompt:**
    > Você aplica adições e padronizações mecânicas em tabelas Luau (`CatalogItems.luau`, `WeaponsData.luau`, `GearGripProfiles.luau`, `GearSFXProfiles.luau`) e atualiza notas de estado (`PROJECT_STATE.md`, `AI_INDEX.md` e nota de estado no Vault Obsidian) seguindo exatamente o molde fornecido pelo Maestro. Nunca invente valores econômicos, pesos RNG, raridades ou regras de combate.
- **`hygiene-checker`**
  - **Model:** `"flash_lite"` | **EnableWriteTools:** `false` | **EnableMCPTools:** `false`
  - **Description:** Inspetor pré-lint que verifica `--!strict`, APIs proibidas, referências R15 e preservação dos contratos do mapa no diff.
  - **SystemPrompt:**
    > Inspecione os arquivos ou diff indicados e liste violações às regras do Catalog RNG: ausência de `--!strict` na linha 1; `:: any` novo sem justificativa; uso de `wait(`, `spawn(`, `delay(`, `:connect(`, `:Remove(`, `BodyVelocity`, `BodyGyro`, `BodyPosition`, `Instance.new(..., parent)`; menções a R15 (`RightHand`, `UpperTorso`, `Layered`); `print()` de debug; ou modificação em `Services/World/*`, `WorldSetup.luau`, `WorldAnimator.luau` quando a tarefa não for explicitamente de mapa.

---

## 2. Templates Prontos de `run_workflow`

Use `Cwd="C:\\Users\\Administrator\\Documents\\workspace\\Jogos do Roblox\\Catalog RNG"` sempre que o workspace do IDE não estiver apontando para o projeto.

### Template A — Scout Paralelo (Mapeamento sem gastar contexto do Neon)
```python
targets = args.get("files", [])
phase("Mapeamento paralelo com flash_lite")
reports = await parallel(
    targets,
    lambda path: agent(
        f"Leia {path} e extraia: funcoes publicas, remotes usados, dependencias e riscos R6/Trove. Nao leia Packages/ (e so leia World/ se a tarefa for de mapa).",
        schema={
            "type": "object",
            "properties": {
                "file": {"type": "string"},
                "exports": {"type": "array", "items": {"type": "string"}},
                "remotes": {"type": "array", "items": {"type": "string"}},
                "notes": {"type": "string"},
            },
            "required": ["file", "exports", "notes"],
        },
        role=f"Scout {path.split('/')[-1]}",
        type_name="codebase-scout",
        model="flash_lite",
    ),
)
log("Resumo coletado:", len(reports))
print(reports)
```

### Template B — Pipeline Nova Gear / Feature Multi-Camada
```python
spec = args["spec"]  # Contrato fechado previamente pelo Gemini 4 Neon

phase("1. Implementacao paralela (Dados + VFX/UI)")
data_task = agent(
    f"Inserir entrada padronizada conforme contrato:\n{spec['data_contract']}",
    schema={"type": "string"},
    role="Catalog Data Worker",
    type_name="catalog-data-worker",
    model="flash_lite",
)
impl_task = agent(
    f"Implementar modulo visual/VFX/UI conforme contrato:\n{spec['impl_contract']}",
    schema={"type": "string"},
    role="Feature Builder",
    type_name=spec.get("builder_type", "vfx-sfx-gear-builder"),
    model="flash",
)
data_res, impl_res = await parallel([data_task, impl_task], lambda a: a)

phase("2. Higiene + QA + Auditoria")
hygiene = agent(
    f"Auditar arquivos alterados: {spec['touched_files']}",
    schema={"type": "object", "properties": {"ok": {"type": "boolean"}, "issues": {"type": "array", "items": {"type": "string"}}}, "required": ["ok", "issues"]},
    role="Hygiene Checker",
    type_name="hygiene-checker",
    model="flash_lite",
)
qa = agent(
    "Atualizar/rodar stylua --check src/, selene src/, rojo build e lune run tests/run_all.luau.",
    schema={"type": "object", "properties": {"passed": {"type": "boolean"}, "summary": {"type": "string"}}, "required": ["passed", "summary"]},
    role="QA Runner",
    type_name="qa-test-runner",
    model="flash",
)
hygiene_res, qa_res = await parallel([hygiene, qa], lambda a: a)
log("Hygiene:", hygiene_res, "| QA:", qa_res)
```

### Template C — Portão QA Pré-Commit (Go / No-Go)
```python
changed = args.get("changed_files", [])
phase("Portao Pre-Commit (flash_lite + flash + pro opcional)")

hygiene = agent(
    f"Verificar regras CLAUDE.md/ROBLOX_AI_RULES.md e preservacao de contratos do mapa nos arquivos: {changed}",
    schema={"type": "object", "properties": {"clean": {"type": "boolean"}, "violations": {"type": "array", "items": {"type": "string"}}}, "required": ["clean", "violations"]},
    role="Hygiene Gate",
    type_name="hygiene-checker",
    model="flash_lite",
)
qa = agent(
    "Rodar stylua --check src/, selene src/, rojo build -o CatalogRNG.rbxlx e lune run tests/run_all.luau.",
    schema={"type": "object", "properties": {"exit_zero": {"type": "boolean"}, "report": {"type": "string"}}, "required": ["exit_zero", "report"]},
    role="Static & Lune Gate",
    type_name="qa-test-runner",
    model="flash",
)
h_res, q_res = await parallel([hygiene, qa], lambda a: a)

if args.get("critical_security", False):
    audit = await agent(
        f"Auditoria Zero Trust, memoria Trove/ObjectCache e R6 em: {changed}",
        schema={"type": "object", "properties": {"approved": {"type": "boolean"}, "findings": {"type": "array", "items": {"type": "string"}}}, "required": ["approved", "findings"]},
        role="Pro Security Audit",
        type_name="security-perf-auditor",
        model="pro",
    )
    log("Pro Audit:", audit)

log("Hygiene:", h_res)
log("QA:", q_res)
```

---

## 3. Sincronização com o Obsidian ao Fechar Marco

Sempre que uma entrega Nível 2+ for aprovada pelo Maestro, atualizar em conjunto:
1. `PROJECT_STATE.md` (handoff de 5 linhas + contagens reais).
2. `C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG vault\Catalog Rng\04 - Producao e QA\00 - Estado Atual e Proximos Passos.md`.
3. Se houve decisão arquitetural permanente: `DECISIONS.md` **e** `02 - Arquitetura Tecnica\04 - ADRs (Decisoes Arquiteturais).md`.
