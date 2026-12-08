---
name: catalog-rng-prompt-enhancer
description: >-
  Use this skill whenever the user asks to improve, rewrite, structure, or clarify a prompt or task idea for Catalog RNG, or when the user sends an informal/vague request and wants it converted into a logical, detailed, AI-ready Task Brief aligned with all Catalog RNG project standards (R6, code-only UI + Framewisp FW_*, controlled map evolution, --!strict, Zero Trust, and verification gates).
---

# Catalog RNG — Prompt Enhancer & Task Brief Builder

Esta skill transforma qualquer pedido informal, vago ou curto do usuário em um **Task Brief estruturado, lógico e sem ambiguidades**, pronto para ser executado pela IA com máxima precisão e zero violação dos padrões do **Catalog RNG**.

## Quando ativar
- O usuário pedir para "melhorar esse prompt", "estruturar essa tarefa", "transformar em prompt melhor" ou "deixar mais claro para a IA".
- O usuário enviar uma ideia solta de feature, bugfix, VFX, Gear, UI ou otimização e quiser um plano/briefing claro antes ou durante a execução.

## Padrões Obrigatórios do Projeto (Injetar Sempre que Relevante)
Ao reescrever o prompt, garanta que as restrições abaixo estejam explícitas conforme o escopo da tarefa:
1. **Rig 100% R6:** `Torso`, `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`. Nunca usar R15 (`RightHand`, `UpperTorso`) ou Layered Clothing (`WrapLayer`).
2. **UI em Código Luau + Framewisp (`FW_*`):** toda lógica de UI vive em `src/StarterPlayer/StarterPlayerScripts/UI/`, vinculada aos botões `FW_*` no `StarterGui` via `MiniHUDBuilder.luau`. Sempre considerar responsividade/Mobile Touch (`BattleHUD`, `TouchEnabled`) quando houver UI ou input de combate.
3. **Mapa em Evolução Controlada:** ao criar ou expandir o mapa existente (`Workspace.RollZone` / `BattleZone_Arena`), use `catalog-rng-map-building` (ou `catalog-rng-stud-maps` para estilo Studs), preserve geometria existente sem destruir sem ordem explícita e mantenha tags (`BattleZone`, `BattleZoneSpawn`, `RollZoneSpawn`, `BattlePortalVortex`) e `PromptAction`s intactos. Em tarefas que **não** são de mapa, mantenha `Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau` fora de escopo.
4. **Arquitetura & Segurança:**
   - `--!strict` em todo script Luau novo ou editado.
   - **Zero Trust** no servidor: validar tipos, saldos, cooldowns e posse no servidor (`Services/`), nunca confiar no cliente.
   - Remotes centralizados e tipados em `src/ReplicatedStorage/RemotesRegistry.luau`.
   - Nova Gear exige cadastro nos 4 pontos: `WeaponsData.luau`, `GearGripProfiles.luau`, `GearSFXProfiles.luau` e `GearVFX/*`.
5. **Portão de Qualidade (Critérios de Aceite Padrão):**
   - `stylua --check` nos arquivos alterados (`exit 0`)
   - `selene src` (`0` erros e `0` warnings fora de `World/`)
   - `luau-lsp analyze --definitions=globalTypes.d.luau --sourcemap=sourcemap.json` (`0` `TypeError`s nos arquivos alterados)
   - `lune run tests/run_all.luau` (`Failed: 0`)
   - `rojo build` (`exit 0`)
   - Smoke test / Playtest no Roblox Studio via MCP `Roblox_Studio` (`0` erros no Console Output) quando houver mudança de runtime/UI/R6
   - Commit atômico no Git (sem arquivos pesados ou temporários na raiz)

## Roteamento Automático de Skills do Projeto
Indique no Task Brief qual skill especializada deve ser lida antes da execução, conforme o tema:
- **Nova Gear / Arma / Grip R6 / Combate:** `catalog-rng-gear-creation`
- **VFX em Luau (M1/M2/Skills/Auras/Impact Frames):** `catalog-rng-anime-vfx-skills`
- **Baking de VFX / Flipbooks 4×4 / Shaders / Blender VFX:** `catalog-rng-vfx-upgrade`
- **Animações R6 / Keyframe Markers / Hitstop / Game Feel:** `catalog-rng-animation-upgrade`
- **Áudio / SFX / Normalização `.ogg` / Ducking:** `catalog-rng-sfx-upgrade`
- **Revisão de Qualidade / Preview Gate / Moderação:** `catalog-rng-quality-review`
- **Criação / Continuação de Mapa (Studio + Blender 5.3):** `catalog-rng-map-building`
- **Mapas em Estilo Studs (Grid 1-stud, `MaterialVariant`, `SurfaceAppearance`):** `catalog-rng-stud-maps`
- **Modelagem Avançada Blender → Roblox (UV/Texel, Smart Materials, Bake Cycles, GN):** `blender-pro-craft-roblox`

## Formato de Saída Obrigatório

Sempre responda entregando o prompt melhorado dentro de um bloco estruturado no formato abaixo (pronto para copiar e usar, ou para executar imediatamente):

```markdown
### TASK BRIEF: <Título curto e objetivo>
- **Nível:** <1 (Bugfix/Ajuste) | 2 (Feature/Hardening) | 3 (Arquitetura/Multi-sistema)>
- **Skills recomendadas:** <listar skills aplicáveis ou "Nenhuma específica">
- **Objetivo:**
  1. <Objetivo principal claro e mensurável>
  2. <Sub-objetivos em ordem lógica de dependência>
- **Arquivos/Módulos no Escopo:**
  - `<caminho/do/arquivo.luau>` — <o que deve ser feito nele>
- **Fora de Escopo (PROIBIDO TOCAR):**
  - `src/ServerScriptService/Services/World/*`, `WorldSetup.luau`, `WorldAnimator.luau` *(manter fora de escopo quando a tarefa não for de mapa procedural)*
  - <outros arquivos ou geometrias existentes do mapa que não devem ser alterados>
- **Requisitos Técnicos e Regras:**
  - Rig 100% R6 / UI 100% em código / `--!strict` / Zero Trust (aplicar os pertinentes)
  - <detalhes lógicos, edge cases, contratos de Remote/Dados e comportamento esperado>
- **Critérios de Aceite:**
  1. <Comportamento funcional verificado>
  2. `stylua --check`, `selene src` (0 warnings fora de `World/`), `luau-lsp analyze`, `lune run tests/run_all.luau` e `rojo build` passando com `exit 0`
  3. Playtest no Roblox Studio MCP com `0` erros no Console Output + commit atômico no Git
```

## Regras de Comportamento
1. **Não invente requisitos que contradigam o pedido do usuário** — se faltar um detalhe crítico (ex.: custo em Coins vs Diamonds, raridade, tecla), faça no máximo 2 perguntas objetivas ou marque `[DECISÃO PENDENTE: ...]` no Task Brief.
2. **Quebre pedidos grandes em fases lógicas** (Dados/Config → Servidor → Cliente/UI → Testes/Studio → Commit).
3. **Se o usuário pedir apenas para melhorar o prompt**, entregue o Task Brief e pare (não edite código sem confirmação). **Se o usuário pedir para melhorar e já executar**, mostre o Task Brief e inicie a execução em seguida.
