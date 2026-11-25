# AI DEVELOPMENT WORKFLOW — CATALOG RNG

> **Propósito:** Definir o fluxo operacional oficial para todo desenvolvimento assistido por IA no projeto **Catalog RNG** daqui em diante.  
> **Origem:** Criado a partir dos achados da auditoria [`CATALOG_RNG_DEVELOPMENT_AUDIT.md`](file:///c:/Users/Administrator/Documents/Catalog%20RNG/CATALOG_RNG_DEVELOPMENT_AUDIT.md).  
> **Princípio Central:** Menos improviso, menos contexto desperdiçado, validação automática antes de considerar pronto e zero regressão em sistemas que já funcionam.

---

## 1. Princípios Inegociáveis

1. **Git Antes de Qualquer Edição:** Nenhuma tarefa de código começa sem verificar `git status`. Alterações médias/grandes ocorrem em branch ou após commit de checkpoint limpo.
2. **Fonte Única de Verdade:** Em caso de dúvida sobre comportamento atual, o código em `src/` + `Config/` + `PROJECT_STATE.md` + `DECISIONS.md` prevalece sobre qualquer documento de visão antigo.
3. **Escopo Fechado (Anti-Efeito Dominó):** Toda tarefa declara explicitamente o que está **dentro** e o que está **fora** de escopo. O mapa procedural (`Services/World/*`, `WorldSetup.luau`, `WorldAnimator.luau`) permanece **estritamente intocável**, salvo ordem explícita do dono do projeto.
4. **Regra R6 e Zero Trust:** Todo combate, grip, animação e validação de cosméticos segue **rig R6** (`Torso`, `Right Arm`, `Left Arm`), e toda decisão econômica/RNG/dano é **100% server-authoritative**.
5. **Nada é "Pronto" Sem Evidência de Ferramenta:** A IA não declara uma tarefa concluída apenas "lendo o código que acabou de escrever". Ela deve rodar os portões aplicáveis (lint, typecheck, build, testes `lune` e/ou Studio MCP) e reportar exatamente o que rodou e o resultado observado.
6. **Modularidade Real (Fim dos Monólitos):** Não adicione novas responsabilidades a arquivos já grandes (`LocomotionController.luau`, `CombatService.luau`, `VFXPrimitives.luau`, `SkinsView.luau`). Extraia um módulo focado (alvo: 80–250 linhas; teto de alerta: 400 linhas para lógica).

---

## 2. Classificação de Tarefas (Sem Burocracia Desnecessária)

Escolha o peso do processo conforme o risco da tarefa:

| Tipo de Tarefa | Exemplos | Planejamento Prévio | Portões Obrigatórios |
|---|---|---|---|
| **Nível 1 — Micro / Hotfix** | Corrigir typo, ajustar constante em `Config/`, corrigir bug isolado em 1 função (<= 40 linhas) | Não precisa artefato longo; apenas citar arquivo e plano em 3 linhas | `stylua --check` + `selene` + `luau-lsp` + `rojo build` + `lune` (se houver teste) |
| **Nível 2 — Feature Média / Correção Multi-Arquivo** | Corrigir `ApplyLuckToOutcomes`, adicionar botão touch na `BattleHUD`, criar nova View/Service | **Obrigatório** plano curto aprovado antes de editar (arquivos, contratos, riscos) | Todos do Nível 1 + Studio MCP (`start_stop_play`, `get_console_output`, `screen_capture` se UI) |
| **Nível 3 — Refactor Arquitetural** | Fatiar `CombatService.luau` ou `LocomotionController.luau`, desacoplar `Views` de `Controllers` | **Obrigatório** branch dedicada + contrato de compatibilidade + aprovação | Todos do Nível 2 + Smoke test de regressão completo + atualização de `ARCHITECTURE.md` |
| **Nível 4 — Asset / VFX / Animação / SFX** | Novo flipbook 4-camadas, modelo Blender de Gear, animação R6, pacote SFX `.ogg` | **Obrigatório** seguir a skill específica em `.agents/skills/catalog-rng-*` | `edge_hits_qa.py` + `blender_preview.py` + **Preview Gate humano** + Studio MCP (`0` leaks/erros) |

---

## 3. Como Escrever Prompts de Alta Precisão (Template de Task Brief)

Para evitar prompts ambíguos que geram retrabalho, use este template enxuto ao iniciar qualquer tarefa de Nível 2+:

```markdown
### TASK BRIEF: [Título curto e objetivo]
- **Objetivo:** [O que precisa mudar no comportamento real do jogo]
- **Nível:** [1-Micro | 2-Feature | 3-Refactor | 4-Asset]
- **Skill / Referência obrigatória:** [ex.: .agents/skills/catalog-rng-anime-vfx-skills/SKILL.md ou Config/EconomyConfig.luau]
- **Dentro do escopo (pode editar):** [lista de arquivos ou módulos]
- **Fora de escopo (PROIBIDO tocar):** Services/World/*, WorldSetup.luau, WorldAnimator.luau, [outros]
- **Critérios de aceite:**
  1. [Condição mensurável 1]
  2. [Condição mensurável 2]
  3. [Portões: stylua, selene, rojo build, Studio MCP console limpo]
```

### O Que Evitar vs. O Que Fazer nos Prompts

- **Evitar:** *"Melhora o combate e deixa o jogo mais bonito e com VFX melhor."* (Aberto demais — convida a IA a mexer em 15 arquivos, alterar o mapa ou inventar sistemas.)
- **Fazer:** *"Nível 2: Corrigir `ApplyLuckToOutcomes` em `EconomyConfig.luau` para que bônus de sorte aumentem a chance relativa de `Mythic+` mesmo na Caixa `Special` (`MinimumRarity = "Rare"`). Fora de escopo: UI, `RollService`, mapa. Validar com simulação em `lune` e `rojo build`."*

---

## 4. Ciclo de Vida de Uma Tarefa (6 Etapas)

### Etapa 1 — Abertura & Checkpoint (2 minutos)
1. Ler `PROJECT_STATE.md` e `DECISIONS.md` (quando criados) + últimos commits (`git log -n 5 --oneline`).
2. Conferir `git status` (garantir árvore limpa ou entender mudanças pendentes).
3. Identificar e ler a skill relevante em `.agents/skills/` (se a tarefa envolver Gear, VFX, Animação, SFX ou QA).
4. Ler apenas os arquivos diretamente ligados à tarefa (começando por `Config/` e `RemotesRegistry.luau`, nunca abrindo `Packages/` ou `ProfileService.luau`).

### Etapa 2 — Planejamento & Contrato
Para tarefas Nível 2, 3 ou 4, apresentar antes de escrever código:
- Lista exata de arquivos a criar/editar;
- Novos tipos `export type` ou mudanças em `RemotesRegistry.luau` (se houver);
- Riscos de regressão identificados e como serão testados;
- Confirmação explícita do que fica **intocado**.
> *Aguardar OK do usuário quando houver escolha de design, mudança econômica, quebra de contrato ou alteração visual.*

### Etapa 3 — Implementação Cirúrgica
Regras durante a escrita de código:
- `--!strict` obrigatório na linha 1; zero `:: any` novo sem justificativa documentada em comentário.
- Sem APIs obsoletas (`task.*`, `game:GetService()`, `Instance.new` sem 2º argumento, `LinearVelocity`/`AlignOrientation`).
- Limpeza obrigatória de conexões, instâncias temporárias e tracks com `Trove` (ou pool `ObjectCache` em VFX/Áudio).
- Nunca duplicar lógica já existente em `Utility/` ou `Config/` — pesquise antes de criar helper novo.
- Nunca colocar lógica de negócio no cliente (Zero Trust).
- Se precisar alterar comportamento de script > 400 linhas, avalie extrair a função/submódulo novo em vez de inflar o monólito.

### Etapa 4 — Portão de Validação Estática (Terminal)
Executar em sequência encadeada antes de declarar implementação concluída:
```powershell
stylua --check src/ && selene src/ && luau-lsp analyze --sourcemap=sourcemap.json src/ && rojo build -o CatalogRNG.rbxlx
```
E, sempre que houver alteração em lógica pura / matemática / sanitização:
```powershell
lune run tests/run_all.luau
```
*Regra:* Se qualquer comando falhar, corrigir todos os erros reportados antes de seguir para o Portão de Runtime.

### Etapa 5 — Portão de Runtime, Segurança & Visual
1. **Para mudanças de gameplay, UI, remotes, spawns ou combate (Roblox Studio aberto + Rojo sincronizado):**
   - Rodar `start_stop_play` via MCP `Roblox_Studio`.
   - Verificar `get_console_output` → **0 erros e 0 warnings novos não esperados**.
   - Rodar smoke test direcionado com `execute_luau` (ex.: simular roll, verificar `CatalogRNG_ActiveVFX` sem instâncias órfãs após `4.5s`, testar entrada/saída de zona).
   - Para qualquer mudança de UI ou visual: rodar `screen_capture` em resolução **Desktop** e **Mobile (emulador)**.
2. **Para novos assets 2D/3D/VFX/Animação/SFX:**
   - Flipbooks/texturas VFX: rodar `edge_hits_qa.py` (`exit 0`, margem limpa `>= 4px`) e checar a Regra do Vermelho (moderação Roblox).
   - Modelos/Animações Blender: rodar `blender_preview.py` com rig **R6** e **obter aprovação visual explícita do usuário** antes de exportar `.fbx` para o Studio.

### Etapa 6 — Revisão, Memória Mínima & Commit Atômico
1. Inspecionar `git diff` completo para garantir que não sobraram `print()` de debug, variáveis mortas ou arquivos fora do escopo.
2. Atualizar **somente o necessário**:
   - `PROJECT_STATE.md`: atualizar status atual, contagem real se mudou (ex.: número de gears/cosméticos) e próximo passo.
   - `DECISIONS.md`: adicionar 1 ADR curto **apenas** se uma decisão arquitetural permanente foi tomada.
3. Registrar commit atômico com prefixo convencional:
   - `feat(combat): ...`, `fix(economy): ...`, `refactor(ui): ...`, `vfx(swords): ...`, `docs(state): ...`.

---

## 5. Protocolo de Continuidade Entre Sessões (Anti-Perda de Contexto)

Como a IA começa cada nova conversa sem memória da anterior, a continuidade depende de disciplina nos **30 segundos de encerramento** e nos **30 segundos de abertura**.

### Ao Encerrar Uma Sessão (Handoff em 5 Linhas)
Antes de fechar a sessão, atualizar `PROJECT_STATE.md` com:
1. **Última entrega concluída** (e hash/mensagem do último commit);
2. **O que foi validado de fato** (ex.: "`stylua` + `rojo build` OK; pendente Playtest no Studio");
3. **O que ficou pendente / próximo passo exato**;
4. **Bugs ou bloqueios descobertos durante a sessão**.

### Ao Iniciar Uma Sessão (Onboarding em 30 Segundos)
O usuário ou a própria IA começa executando apenas 3 leituras curtas:
1. Ler `PROJECT_STATE.md` e `DECISIONS.md`;
2. Rodar `git status` e `git log -n 5 --oneline`;
3. Ler o Task Brief da tarefa atual (sem ler 20 arquivos desnecessários).

---

## 6. Checklists de Prevenção de Regressão & Definition of Done (DoD)

### 6.1 Checklists por Subsistema Alterado

- **RNG & Economia (`EconomyConfig`, `RollService`, `ProfileDataService`, `SkillTreeConfig`):**
  - [ ] Simulação confirma que probabilidades e `ApplyLuckToOutcomes` se comportam corretamente em todas as 3 máquinas (`Cosmetics`, `Gears`, `Special`)?
  - [ ] Lock `inFlight[player]` e verificação de saldo/cooldown acontecem no servidor antes de debitar/sortear?
  - [ ] Nenhum valor negativo, `NaN`, `inf` ou multiplicador acima do teto é aceito ou persistido?
- **Combate & Gears (`CombatService`, `GearVisualService`, `GearGripProfiles`, `GearAnimRegistry`):**
  - [ ] Servidor valida estado (`Alive`, `Zone == "BattleZone"`, `Stamina`, `Stun`, `Cooldown`) antes de aplicar dano?
  - [ ] Falha de `InsertService:LoadAsset` **não** contamina `templateCache` permanentemente com modelo fallback?
  - [ ] Rig **R6** validado (`Right Arm` / `Left Arm` / `Torso`) e cleanup garantido em morte/desequipe/troca de zona?
- **Customizador & Cosméticos (`CustomizerService`, `CatalogItems`, `SkinsView`):**
  - [ ] Remotes (`ApplySkin`, `SaveSkin`, `DeleteSkin`, `SelectGear`) têm validação de posse e rate-limit no servidor?
  - [ ] Falhas em `Humanoid:ApplyDescription` são logadas com `AssetId` problemático em vez de silenciadas?
- **UI & Mobile (`UI/*`, `Controllers/UIController`):**
  - [ ] Testado em viewport Desktop **e** Mobile (`TouchEnabled` / Device Emulator) sem sobreposição do thumbstick ou botões cortados?
  - [ ] Conexões `RenderStepped` desconectadas ao fechar/re-renderizar a view (`Visible == false` não consome CPU)?
- **VFX & Áudio (`VFXPrimitives`, `GearVFX/*`, `SoundManager`):**
  - [ ] Usa `ObjectCache` + `Trove` com `0` instâncias órfãs em `CatalogRNG_ActiveVFX` após 4.5s?
  - [ ] LOD mobile aplicado (redução de emissores/partículas)?
  - [ ] `edge_hits_qa.py` passou (`exit 0`) e Regra do Vermelho respeitada?

### 6.2 Definition of Done (DoD) Global

Uma tarefa só está **DONE** quando **todos** os itens aplicáveis forem verdadeiros:
1. Código segue `--!strict`, sem `:: any` não justificado e dentro do escopo combinado.
2. Portão estático (`stylua --check`, `selene`, `luau-lsp`, `rojo build`, `lune`) passou com **exit code 0** após a última edição.
3. Portão de runtime/visual (Studio MCP ou Preview Gate) executado quando aplicável, com **0 erros no console**.
4. `git diff` revisado, `PROJECT_STATE.md` atualizado (se houve marco/mudança de estado) e commit atômico realizado.
5. Resposta final da IA reporta apenas fatos observados nos comandos e arquivos reais (sem extrapolar testes que não rodaram).

---

## 7. Uso Eficiente de Skills, Subagentes e MCP no Antigravity

- **Skills Locais (`.agents/skills/catalog-rng-*`):** Mantenha apenas os plugins relevantes ativos no Antigravity para que as 6 skills do projeto nunca sejam cortadas do budget de contexto. Sempre carregue a skill correspondente antes de mexer em Gears, VFX, Animações, SFX ou QA.
- **MCP `Roblox_Studio`:**
  - Mantenha o Studio aberto com `rojo serve` rodando ao trabalhar em UI, física, VFX ou combate.
  - Use `list_roblox_studios` → `start_stop_play` → `get_console_output` → `execute_luau` → `screen_capture` como ciclo padrão de verificação (substituindo suposições visuais).
- **Subagentes (`research`, revisão, QA):**
  - Use o subagente `research` quando precisar mapear muitas referências espalhadas sem poluir a janela principal de código.
  - Em refatorações ou features críticas (Economia/Segurança/Combate), peça uma passagem de revisão dedicada focada exclusivamente em exploits, vazamentos de memória (`Trove`) e regressão de contrato antes do commit final.
