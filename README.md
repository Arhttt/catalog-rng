# 🎲 Catalog RNG

![Luau Strict](https://img.shields.io/badge/Luau---!strict-00A2FF?style=flat-square&logo=roblox&logoColor=white)
![Rig R6](https://img.shields.io/badge/Rig-100%25%20R6-2EA043?style=flat-square)
![Rojo](https://img.shields.io/badge/Rojo-7.7.1-E13838?style=flat-square)
![Zero Trust](https://img.shields.io/badge/Arquitetura-Zero%20Trust-7C3AED?style=flat-square)
![AI Assisted](https://img.shields.io/badge/Desenvolvimento-Assistido%20por%20IA-F59E0B?style=flat-square)

**Catalog RNG** é um jogo de **Roblox** que combina **Gacha/RNG de cosméticos e Gears**, **customização de avatar R6** e **combate em Arena PvP** com VFX estilo anime, áudio em camadas e arquitetura 100% *server-authoritative*.

> **🤖 Nota de Transparência (AI-Assisted):** Este projeto foi idealizado, dirigido e construído **com o auxílio de Inteligência Artificial**, utilizando fluxos estruturados de engenharia, revisão humana, pipelines 3D via MCP e portões automáticos de qualidade.

---

## 🤖 Desenvolvimento Assistido por IA

O **Catalog RNG** utiliza a IA como copiloto e acelerador de produção sob direção humana, seguindo regras rígidas documentadas no próprio repositório (`AGENTS.md`, `CLAUDE.md` e `AI_DEVELOPMENT_WORKFLOW.md`):

- **Direção Humana + Orquestração Multi-Agente:** Decisões de game design, balanceamento, identidade visual e aprovação final são humanas; a implementação é dividida entre agentes especializados para arquitetura, UI/Mobile, VFX/SFX, modelagem 3D e QA.
- **Skills e Regras do Projeto (`.agents/skills/`):** Padrões dedicados garantem consistência em **100% R6**, **Zero Trust** no servidor, **Luau `--!strict`** e preservação do mapa.
- **Pipeline 3D & Studio via MCP:** Integração direta com **Blender 5.3 (`mcp-for-blender`)** e **Roblox Studio MCP** para modelagem de mapas, cachoeira voxel, animações R6 e flipbooks VFX.
- **Portões Obrigatórios de Qualidade:** Todo código gerado ou alterado passa por formatação (`stylua`), análise estática (`selene`), build (`rojo`) e testes automatizados (`lune`).

---

## ✨ Principais Sistemas

- **🎰 Sistema de RNG & Pity (`RollService`):**
  - **8 raridades** (`Common` até `Impossible`) em `Rarities.luau`.
  - Cálculo de sorte com teto global (`MAX_EFFECTIVE_LUCK = 250`) e marcos de **Pity** (`500` / `5.000` / `50.000`) com proteção contra concorrência (`inFlightAction`).
  - Animação de revelação dedicada em `RollAnimator.luau` (incluindo efeitos especiais para `Mythic+`) e suporte a **Auto Roll** em segundo plano.
- **🧢 Catálogo & Customização 100% R6 (`CustomizerService`):**
  - **136 cosméticos** em 6 categorias + **12 tons de pele** (`CatalogItems.luau`), validados para **R6** (zero R15 / *Layered Clothing*).
  - Sistema de salvar e aplicar skins (`SaveSkin` / `ApplySkin`) com validação server-side e `Humanoid:ApplyDescription`.
- **⚔️ Combate & 29 Gears (`CombatService`):**
  - **29 Gears** (`WeaponsData.luau` + `GearGripProfiles.luau`) com ataques `M1`, `M2`, `Skill1 [E]`, `Skill2 [R]`, `Block` (com *Parry* de `0.15s`), `Dash` direcional e ragdoll (`CombatRagdoll.luau`).
  - **VFX Anime 4-Camadas:** flipbooks `4×4` (`1024×1024`), `ObjectCache` para pooling de partículas/efeitos e LOD automático para mobile (`VFXPrimitives.luau` + `GearVFX/*`).
  - **Áudio em Camadas (`SoundManager` / `GearSFXProfiles`):** efeitos sonoros sincronizados com ataques, habilidades e impactos.
- **🏝️ Lobby `MapV2` & Arena (`WorldSetup` / `MapV2Lobby`):**
  - Lobby jogável no `MapV2` (modelado no Blender 5.3) com Praça de Spawn, Altares de Gacha, Pavilhões de Espelho/Index, Loja de Poções, Portal para a Arena (`BattlePortalVortex`) e **Cachoeira Voxel animada** (`WaterfallController.luau`).
  - Combate isolado na `BattleZone` via `ZoneService` e bots de treino via `CombatBotService`.
- **🎟️ Economia, Skill Tree & Códigos (`EconomyConfig`, `CodesService`):**
  - Poções de sorte, Skill Tree, sistema de resgate de códigos (`CodesConfig.luau`) e persistência segura via `ProfileService` + `ProfileSanitizer`.
- **📱 UI Programática + Paridade Mobile:**
  - Interfaces construídas em Luau (`src/StarterPlayer/StarterPlayerScripts/UI/`) integradas aos botões **Framewisp (`FW_*`)** do `StarterGui`, com HUD adaptativo para Desktop, Tablet e Mobile (`TouchEnabled`).

---

## 🏗️ Arquitetura e Estrutura

Todo o código-fonte segue **Zero Trust** (o cliente envia apenas intenções; o servidor valida saldo, zona, cooldown, posse e dano) e **Luau `--!strict`**:

```text
Catalog RNG/
├── src/
│   ├── ReplicatedStorage/
│   │   ├── Config/            # Tabelas compartilhadas (Rarities, EconomyConfig, CatalogItems, WeaponsData, etc.)
│   │   ├── Utility/           # VFX (GearVFX/*), Animação R6 (R6AnimationLibrary, GearAnimClips), Áudio e Bridges
│   │   ├── Packages/          # Dependências (Trove, ObjectCache, spr, LightningBeams, CameraShaker)
│   │   └── RemotesRegistry.luau
│   ├── ServerScriptService/
│   │   ├── ServerInit.server.luau
│   │   └── Services/          # RollService, CombatService, CustomizerService, ZoneService, ProfileDataService, World/*
│   └── StarterPlayer/
│       └── StarterPlayerScripts/
│           ├── ClientInit.client.luau
│           ├── Controllers/   # LocomotionController, UIController, RollController, ZoneController, WaterfallController
│           └── UI/            # MiniHUDBuilder, SidebarShell, RollAnimator, BattleHUD, CodesModal, Views/*
├── assets/                    # Projetos Blender (.blend), exportações (.fbx), scripts Python, thumbnails e UI
├── docs/                      # Design doc, guias de workflow e relatórios de auditoria
├── tests/                     # Suíte de testes automatizados (run_all.luau)
├── default.project.json       # Mapeamento Rojo -> Roblox Studio
├── stylua.toml                # Configuração de formatação
├── selene.toml                # Configuração de linter Luau
└── rokit.toml                 # Gerenciador de ferramentas (Rojo, StyLua, Selene, Lune, luau-lsp)
```

---

## 🛠️ Stack & Ferramentas

| Ferramenta | Uso |
|---|---|
| **Roblox Studio + Rojo `7.7.1`** | Sincronização de código e build do place (`CatalogRNG.rbxlx`) |
| **Luau (`--!strict`)** | Linguagem principal com tipagem estrita |
| **StyLua & Selene** | Formatação e análise estática (`stylua.toml`, `selene.toml`) |
| **Lune** | Execução da suíte de testes (`tests/run_all.luau`) |
| **Blender `5.3.0` + MCP** | Modelagem de mapas/Gears, animações R6 e flipbooks VFX |

---

## 🚀 Como Rodar e Validar

### 1. Sincronizar com o Roblox Studio (Rojo)
```powershell
rojo serve default.project.json
```
Ou gerar o arquivo `.rbxlx`:
```powershell
rojo build -o CatalogRNG.rbxlx
```

### 2. Portão de Qualidade (Lint, Formatação e Testes)
```powershell
stylua --check src/
selene src/
lune run tests/run_all.luau
```

---

## 📚 Documentação Interna

- [`PROJECT_STATE.md`](PROJECT_STATE.md) — Estado atual do projeto, inventário e entregas recentes
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — Camadas, bootstrap cliente/servidor e fronteira Zero Trust
- [`CLAUDE.md`](CLAUDE.md) — Regras fixas (R6, Luau moderno, segurança)
- [`DECISIONS.md`](DECISIONS.md) — Registro de decisões arquiteturais (ADRs)
- [`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md) — Fluxo de desenvolvimento e portões de QA
- [`AGENTS.md`](AGENTS.md) — Matriz de orquestração multi-agente
