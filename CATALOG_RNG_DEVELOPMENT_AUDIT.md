# AUDITORIA CRÍTICA DE DESENVOLVIMENTO COM IA — CATALOG RNG

> **Data da Auditoria:** 25 de Novembro de 2026  
> **Perspectivas Assumidas:** Software Architect, Senior Roblox Developer, AI Workflow Engineer, Technical Lead, Game Development Consultant e Especialista em Desenvolvimento Assistido por IA.  
> **Escopo & Regra de Zero Alterações:** Esta auditoria foi conduzida em modo **somente leitura**. Nenhum arquivo existente foi modificado e nenhuma melhoria foi executada automaticamente.  
> **Restrição Fixa de Escopo (Mapa Intocável):** Conforme diretriz registrada em `docs/workflow/PROJECT_AUDIT.md` e `docs/workflow/CATALOG_RNG_ROADMAP.md`, os módulos construtores de mundo (`Services/World/*`, `WorldSetup.luau` e `WorldAnimator.luau`) são aprovados e **estritamente intocáveis** — aparecem aqui apenas no inventário factual e como restrição operacional.

---

## Legenda Epistemológica (Separação Obrigatória)

Para evitar alucinações ou mistura entre evidência e opinião, cada afirmação relevante deste documento usa uma das três marcações:

- **`[FATO OBSERVADO]`**: Verificado diretamente por leitura de arquivos, busca em código, contagem de linhas, inspeção de diretório ou execução de CLI (`rojo`, `stylua`, `selene`, `git`, MCP) nesta sessão.
- **`[HIPÓTESE]`**: Inferência técnica altamente provável baseada nos fatos observados (ex.: impacto provável na taxa de bugs, na retenção ou no consumo de contexto), sujeita a validação empírica.
- **`[LIMITAÇÃO REAL DE FERRAMENTA]`**: Restrição estrutural concreta do ambiente local, do Roblox Studio, do MCP ou do próprio Antigravity / modelo de linguagem.

---

## Sumário Executivo

O **Catalog RNG** possui uma base técnica surpreendentemente disciplinada em sintaxe moderna de Luau (`100%` dos 78 scripts customizados usam `--!strict`, `0` usos de APIs legadas como `wait()`, `spawn()`, `BodyVelocity` ou `Instance.new(class, parent)`), além de separação clara entre cliente e servidor (`Zero Trust`) no núcleo de RNG, Zonas e Admin. **`[FATO OBSERVADO]`**

Contudo, o projeto entrou numa **armadilha clássica de desenvolvimento rápido assistido por IA**: cresceu para **26.035 linhas de Luau customizado** e quase **900 MB de arquivos no workspace**, mas **sem controle de versão (Git)**, **sem linter/typechecker/testes rodando**, **com documentação contraditória**, **com 6 scripts monólitos acima de 800 linhas** (chegando a **2.120 linhas** em `LocomotionController.luau`) e **com as próprias skills do projeto invisíveis no prompt da IA por estouro de budget de contexto**. **`[FATO OBSERVADO]`**

O resultado é um ambiente onde a IA gasta mais energia navegando contradições e arquivos gigantes do que produzindo código limpo — e onde cada nova funcionalidade aumenta o risco de regressão silenciosa. **`[HIPÓTESE]`**

---

## 1. Diagnóstico do Ambiente de Desenvolvimento

### 1.1 Panorama Quantitativo do Workspace `[FATO OBSERVADO]`

| Diretório / Item | Tamanho | Arquivos | Conteúdo Real & Observação |
|---|---:|---:|---|
| `src/` | 1,32 MB | 114 | 78 scripts Luau customizados (**26.035 linhas totais** / 23.703 não vazias) + 36 arquivos de terceiros (`Packages/` e `Libs/ProfileService.luau`). |
| `.venv-sfx/` | **435,53 MB** | **11.142** | Ambiente virtual Python dentro da raiz do projeto (~250 MB de `.dll`, ~162 MB de `.exe`, 4.512 `.py`, 4.500 `.pyc`). |
| `assets/` | **459,37 MB** | **2.612** | Inclui `assets/tools/` com binários inteiros (Effekseer, Material Maker, plugin Blender com `testez`/`lemur` em `.lua`). Produção real autoral ainda embrionária (detalhes na §1.6). |
| `docs/` | 0,17 MB | 17 | `MASTER_DESIGN_DOCUMENT.md`, `GITHUB_RESOURCES_ANIM_VFX_SFX.md`, 10 arquivos em `docs/skills/`, 5 arquivos em `docs/workflow/`. |
| `.agents/skills/` | 0,07 MB | 11 | 6 Agent Skills executáveis específicas do Catalog RNG + templates e rubricas. |
| Raiz (`.md`, `.json`, `.rbxlx`) | ~1,40 MB | 9 | `.cursorrules`, `CLAUDE.md`, `ROBLOX_AI_RULES.md`, `AI_INDEX.md`, `.gitignore`, `default.project.json`, `sourcemap.json`, `repomix.config.json`, `CatalogRNG.rbxlx` (1,37 MB). |
| `.git/` | **0 B** | **0** | **NÃO EXISTE repositório Git inicializado** (`NO GIT REPO`), embora exista `.gitignore` e `git.exe` instalado. |

### 1.2 Estrutura de Diretórios e Distribuição de Scripts (`src/`) `[FATO OBSERVADO]`

O projeto usa **Rojo 7.7.1** (`default.project.json`) mapeando `src/` para `DataModel` (`ReplicatedStorage`, `ServerScriptService`, `StarterPlayer`). A distribuição dos **78 scripts customizados** (excluindo `Packages/` e `ProfileService.luau`) é:

- **`ReplicatedStorage/Config/` (8 módulos — 2.752 linhas aprox.):** `Rarities.luau` (78), `LootPoolBuilder.luau` (89), `SkillTreeConfig.luau` (144), `SkinRating.luau` (154), `EconomyConfig.luau` (249), `CatalogItems.luau` (226 — 136 cosméticos), `GearGripProfiles.luau` (325 — 29 perfis R6), `WeaponsData.luau` (**1.502 linhas** — 29 gears).
- **`ReplicatedStorage/RemotesRegistry.luau` (1 módulo — 145 linhas):** Criação e descoberta tipada de 6 grupos de remotes (`Roll`, `Combat`, `Cosmetic`, `Data`, `Zone`, `Admin`).
- **`ReplicatedStorage/Utility/` (14 módulos):**
  - VFX: `VFXTextures.luau` (18), `VFXHelper.luau` (119), `GearVFXDirector.luau` (151), `VFXPrimitives.luau` (**1.329 linhas**) + 5 módulos em `GearVFX/` (`PotionsVFX` 146, `DaggersAndCoilsVFX` 224, `HeavyAndShieldVFX` 302, `SwordsVFX` 320, `RangedAndStaffsVFX` 321).
  - Animação R6: `MixamoSwordM1Anims.luau` (148), `SwordPackRightAnims.luau` (179), `GearAnimRegistry.luau` (**911 linhas**).
  - Áudio: `GearSFXProfiles.luau` (203), `SoundManager.luau` (225).
- **`ServerScriptService/` (1 `Script` + 10 `ModuleScripts` raiz + 17 `World/`):**
  - Bootstrap: `ServerInit.server.luau` (47).
  - Serviços core: `ProfileSanitizer.luau` (137), `CombatRagdoll.luau` (152), `ZoneService.luau` (214), `AdminService.luau` (262), `CustomizerService.luau` (282), `ProfileDataService.luau` (323), `GearVisualService.luau` (514), `RollService.luau` (531), `CombatService.luau` (**1.643 linhas**), `WorldSetup.luau` (9).
  - Mundo (intocável): 17 módulos em `Services/World/` e `Services/World/Crates/`.
- **`StarterPlayer/StarterPlayerScripts/` (1 `LocalScript` + 6 `Controllers` + 20 módulos de `UI/`):**
  - Bootstrap: `ClientInit.client.luau` (34).
  - Controllers: `ZoneController.luau` (39), `WorldAnimator.luau` (66), `AdminController.luau` (76), `RollController.luau` (116), `UIController.luau` (530), `LocomotionController.luau` (**2.120 linhas**).
  - UI & Views: 13 módulos em `UI/` (destaque para `RollAnimator.luau` 745, `BattleHUD.luau` 549, `MiniHUDBuilder.luau` 505, `SidebarShell.luau` 490) + 7 em `UI/Views/` (destaque para `SkinsView.luau` **986 linhas**, `SkillTreeView.luau` 575, `InventoryViews.luau` 412).

### 1.3 Organização dos Módulos e Separação entre Sistemas `[FATO OBSERVADO]`

- **O que funciona bem:**
  - `ServerInit.server.luau` e `ClientInit.client.luau` explicitam a ordem de bootstrap.
  - `RemotesRegistry.luau` elimina strings soltas de remotes espalhadas pelo projeto.
  - `GearVFXDirector.luau` + `GearVFX/*` adotam um padrão dispatch limpo por família de arma.
  - `ProfileSanitizer.luau` desacopla migração/sanitização de `ProfileDataService.luau`.
- **Onde a modularidade quebrou:**
  - `CLAUDE.md`, `.cursorrules` e `MASTER_DESIGN_DOCUMENT.md` exigem módulos de **80–150 linhas**. Na prática, **52 de 78 scripts (66,7%) ultrapassam 150 linhas**, **14 ultrapassam 400 linhas** e **6 ultrapassam 800 linhas**.
  - `LocomotionController.luau` (2.120 linhas) virou um **depósito de cliente**: mistura locomoção FK R6, resolução de `KeyframeSequence`, Ctrl-Lock, crosshair GUI, input de combate, processamento de `CombatSync` (~345 linhas), texto flutuante de dano, hitstop, trails e até uma **Boombox GUI** (`ensureBoomboxGui`, L1862+).
  - `CombatService.luau` (1.643 linhas) mistura combate PvP, estamina, hitboxes, M1/M2, Skills `[E]`/`[R]`, dummies e **~435 linhas de Bot de IA + botão físico de spawn no mundo** (L917–1352).
  - `UI/Views/*` (`RollView`, `ForgeView`, `InventoryViews`, `CollectionViews`, `SkillTreeView`) importam `Controllers` (`RollController`, `ZoneController`) diretamente, enquanto `UIController` importa todas as `Views` e `Controllers`, criando acoplamento rígido em vez de injeção de callbacks via `ViewContext`.

### 1.4 Nomenclatura de Arquivos e Objetos `[FATO OBSERVADO]`

- **Consistência alta nos scripts:** `PascalCase` para `ModuleScripts` (`RollService.luau`, `UITheme.luau`), sufixo claro de papel (`*Service`, `*Controller`, `*View`, `*Builder`, `*Registry`, `*Config`) e sufixos Rojo padrão (`.server.luau`, `.client.luau`).
- **Inconsistências pontuais:** mistura de plural/singular em Views (`CollectionViews`, `InventoryViews`, `SkinsView` vs `ForgeView`, `RollView`, `SkillTreeView`), mistura de extensão `.lua` (`Packages/*` e menção a `WeaponsData.lua` no output antigo) vs `.luau`, e nome divergente na documentação (`AI_INDEX.md` cita `BattleHUDBuilder`, mas o arquivo real é `BattleHUD.luau`).

### 1.5 Consistência dos Padrões de Código `[FATO OBSERVADO]`

- **Pontos fortes verificados por varredura nos 78 scripts:**
  - `--!strict` no topo: **78/78 (100%)**.
  - Uso de `wait()`, `spawn()`, `delay()`, `Instance.new(c, p)`, `BodyVelocity`/`BodyGyro`, `game.Players`: **0 ocorrências**.
  - `Workspace` maiúsculo em código executável: **0 ocorrências** (1 ocorrência apenas em comentário de `CrateVFX.luau:67`).
- **Desvios reais verificados:**
  - **Formatação inconsistente:** `stylua --check` falha com `exit -1` — há arquivos usando 4 espaços (`Rarities.luau`) e outros usando tabs (`ServerInit.server.luau`, `RemotesRegistry.luau`), sem `stylua.toml` na raiz.
  - **Validação estática bloqueada:** `selene` falha na linha 5 (`error[parse_error]: unexpected token 'type'`) porque não há `selene.toml` configurado para Luau/Roblox.
  - **Evasão de tipos:** **21 casts `:: any`** distribuídos principalmente em `VFXPrimitives.luau` (7), `CombatService.luau` (6) e `AdminService.luau` (3), além de parâmetros `inv: any` em `UIController` e `SkinsView`.
  - **Pacotes mortos em `ReplicatedStorage/Packages/`:** `RaycastHitbox`, `ShapecastHitbox`, `Spring.luau` e `Promise/` têm **0 referências** em todo o código customizado. Pior: `Promise/init.spec.lua` (1.436 linhas de spec) está sendo empacotado dentro do `ReplicatedStorage` pelo Rojo.

### 1.6 Organização de Assets `[FATO OBSERVADO]`

A estrutura de pastas em `assets/` está bem desenhada no papel (`blend/`, `fbx/`, `textures/`, `flipbooks/`, `sfx/`, `previews/`, `scripts/`), com um viewer HTML dedicado (`assets/previews/viewer/index.html`) e 15 scripts Python úteis.  
**Porém, na prática, o pipeline Blender-First está praticamente vazio de saídas finais:**

- `assets/fbx/`: **0 arquivos reais** (apenas `.gitkeep`).
- `assets/flipbooks/`: **0 arquivos reais**.
- `assets/textures/pbr/` e `assets/textures/vfx/`: **0 arquivos reais**.
- `assets/sfx/raw/` e `assets/sfx/exported_ogg/`: **0 arquivos reais**.
- `assets/blend/crates/`, `props/`, `vfx/`: **0 arquivos reais**.
- Apenas `assets/blend/weapons/ban_hammer.blend` e `assets/blend/animations/` (7 `.blend` + 3 `.blend1` de backup) possuem produção real.
- O peso de **459 MB** em `assets/` vem majoritariamente de `assets/tools/` (`Effekseer1.80.8Win`, `MaterialMaker`, `roblox_blender_plugin`), que ainda contém arquivos `.lua` de `testez`/`lemur` poluindo buscas recursivas no workspace.

### 1.7 Documentação Existente, Dependências e Facilidade de Compreensão `[FATO OBSERVADO]`

- Há **excesso de arquivos de instrução concorrentes** (4 na raiz + 10 em `docs/skills/` + 5 em `docs/workflow/` + 6 em `.agents/skills/` = **25 arquivos normativos/contextuais**), porém **sem um único ponto de verdade atualizado**.
- `MASTER_DESIGN_DOCUMENT.md` diz *"Em caso de conflito entre este documento e qualquer outro arquivo, este prevalece"*, mas está **profundamente desatualizado** em relação ao código real (cita R15, 7 raridades, `CombatController.luau`, `StarterGui/`, custos e recompensas que não batem com `EconomyConfig.luau`).
- **Facilidade de localizar informações:** Média-baixa para quem chega em uma sessão nova. Como `AI_INDEX.md` omite 18 scripts reais e os 6 maiores arquivos concentram dezenas de responsabilidades, uma IA precisa abrir vários arquivos grandes para descobrir onde está um comportamento (ex.: descobrir que a lógica visual de hitstop e a GUI do boombox moram dentro de `LocomotionController.luau`, ou que o AI Bot mora dentro de `CombatService.luau`).

### 1.8 Veredito Honestíssimo: A estrutura atual facilita ou dificulta o trabalho?

**Ela facilita a inicialização rápida de novas mecânicas isoladas** (por causa de `Config/`, `RemotesRegistry.luau` e `GearVFXDirector.luau`), **mas hoje DIFICULTA severamente a manutenção segura, a leitura econômica por IA e a validação de mudanças**, principalmente por:
1. Ausência de Git, linters e testes automatizados;
2. Seis monólitos gigantes (`LocomotionController`, `CombatService`, `WeaponsData`, `VFXPrimitives`, `SkinsView`, `GearAnimRegistry`);
3. Contradições severas entre docs (R15, GDD antigo, skills) e código real (R6, economia atual);
4. Skills locais excluídas do contexto pelo excesso de plugins globais.

---

## 2. O Que Mais Atrapalha Você? (Obstáculos Reais)

Abaixo estão os **12 obstáculos reais** observados neste projeto, ordenados dos mais destrutivos aos de médio impacto.

---

### Problema 1 — Ausência Total de Controle de Versão (Git) e Poluição de `.venv-sfx` / `assets/tools` `[FATO OBSERVADO]`

1. **Qual é o problema?** Não existe repositório Git inicializado (`NO GIT REPO`), e a raiz do projeto hospeda `.venv-sfx/` (435,5 MB / 11.142 arquivos) e `assets/tools/` (centenas de MB com `.py`, `.dll`, `.exe` e `.lua` vendored).
2. **Onde ele acontece?** Na raiz do workspace (`c:\Users\Administrator\Documents\Catalog RNG\`).
3. **Por que dificulta meu trabalho?** Sem Git, não consigo ver `git diff` do que mudou entre sessões, não tenho histórico de decisões via commits, não posso criar checkpoints seguros antes de refatorações arriscadas e tenho risco real de sobrescrever trabalho sem rollback instantâneo. Além disso, buscas recursivas no workspace esbarram em 11.142 arquivos de `.venv-sfx` e nos `.lua` de `assets/tools/roblox_blender_plugin` se não forem explicitamente filtradas.
4. **Qual o impacto na qualidade do jogo?** Alto risco de perda de código funcionando, medo de refatorar monólitos (porque não há `git revert`) e regressões silenciosas difíceis de rastrear.
5. **Qual seria a solução ideal?** Inicializar Git imediatamente com `.gitignore` robusto (cobrindo `.venv-sfx/`, `assets/tools/`, `__pycache__/`, `*.blend1`, `*.rbxlx.lock`, `repomix-output.xml`), ou mover `.venv-sfx/` e `assets/tools/` para fora da árvore do projeto (ex.: `C:\DevTools\CatalogRNG\`).
6. **Prioridade:** **P0**.

---

### Problema 2 — Skills Locais do Projeto Excluídas do Contexto da IA por Budget Overflow `[FATO OBSERVADO]` + `[LIMITAÇÃO REAL DE FERRAMENTA]`

1. **Qual é o problema?** Todas as **6 skills especializadas do Catalog RNG** em `.agents/skills/` (`catalog-rng-gear-creation`, `catalog-rng-anime-vfx-skills`, `catalog-rng-animation-upgrade`, `catalog-rng-vfx-upgrade`, `catalog-rng-sfx-upgrade`, `catalog-rng-quality-review`) apareceram no rodapé de `<skills>` sob: *"The following items were excluded due to context budget limits"*.
2. **Onde ele acontece?** No ambiente global do Antigravity do usuário, onde estão ativos dezenas de plugins externos não usados no projeto (genômica, química, biologia estrutural, BigQuery/Data Agent Kit, Flutter, Firebase, Vercel, Canva, Android CLI).
3. **Por que dificulta meu trabalho?** As skills globais consomem todo o orçamento de listagem de skills do prompt antes de chegar nas skills específicas do Catalog RNG. Se um comando do usuário não citar explicitamente o caminho `.agents/skills/...`, em sessões futuras uma IA pode simplesmente **não saber que essas 6 skills existem** e ignorar o padrão de 7 pontos de Gears, a arquitetura O(1) de `GearVFX` ou o Preview Gate.
4. **Qual o impacto na qualidade do jogo?** Alto retrabalho e criação de código/assets fora do padrão estabelecido para o próprio projeto.
5. **Qual seria a solução ideal?** Desabilitar os plugins globais irrelevantes (ciência, Flutter, Firebase, Vercel, GCP, Canva) no Antigravity para liberar o budget de contexto, garantindo que as 6 skills `.agents/skills/catalog-rng-*` estejam sempre visíveis no início de toda sessão.
6. **Prioridade:** **P0**.

---

### Problema 3 — "Fonte Única de Verdade" Contraditória e Desatualizada (R15 × R6, GDD × Código, 4 Arquivos de Regras) `[FATO OBSERVADO]`

1. **Qual é o problema?** Existem 4 arquivos normativos na raiz (`.cursorrules`, `CLAUDE.md`, `ROBLOX_AI_RULES.md`, `AI_INDEX.md`) + `MASTER_DESIGN_DOCUMENT.md` + 2 diretórios de skills (`docs/skills/` e `.agents/skills/`) com regras e números conflitantes entre si e com o código real.
2. **Onde ele acontece?**
   - **R15 vs R6:** `MASTER_DESIGN_DOCUMENT.md`, `ROBLOX_AI_RULES.md`, `.cursorrules`, `assets/README.md`, `blender_preview.py` e comentário em `WeaponsData.luau` dizem R15 (`RightHand`, `Layered Clothing`), enquanto todo o runtime (`LocomotionController`, `GearGripProfiles`, `GearVisualService`, `GearAnimRegistry`) é **100% R6**.
   - **GDD vs Economia Real:** `MASTER_DESIGN_DOCUMENT.md` afirma que `Cosmetics` custa `1 Coin`, `ArenaKill` dá `+3 Coins`, existem `Missões Diárias`, UI fica em `StarterGui/` e existe `CombatController.luau`. No código real (`EconomyConfig.luau` e `src/`), `Cosmetics` custa `0`, `ArenaKill` é `0`, não há missões diárias, a UI é 100% construída por código em `StarterPlayerScripts/UI/` e o combate no cliente fica em `LocomotionController.luau`.
   - **Regras de VFX/Combate conflitantes:** `CLAUDE.md`, `ROBLOX_AI_RULES.md` e `.cursorrules` falam em `RaycastHitbox` + `CameraShaker`, mas `RaycastHitbox` tem `0` usos no código e `.agents/skills/catalog-rng-gear-creation` diz que `CameraShaker` deve permanecer desligado (enquanto `ClientInit` e `VFXHelper` ainda o inicializam/chamam).
   - **`AI_INDEX.md` defasado:** omite 18 arquivos reais de `src/` e todos os 5 documentos de `docs/workflow/`.
3. **Por que dificulta meu trabalho?** Quando dois arquivos oficiais dizem coisas opostas, a IA é forçada a escolher um ou ler dezenas de scripts para descobrir qual é a verdade atual — desperdiçando tokens e aumentando o risco de implementar na premissa errada (ex.: criar script assumindo rig R15 ou `StarterGui`).
4. **Qual o impacto na qualidade do jogo?** Bugs de rig (R15 em boneco R6), desalinhamento econômico e código incoerente entre sessões.
5. **Qual seria a solução ideal?** Eleger **um único documento normativo** de código/arquitetura atualizado para a realidade R6, reescrever/enxugar o GDD separando *"Implementado Agora"* de *"Visão Futura"*, e aposentar duplicatas.
6. **Prioridade:** **P0**.

---

### Problema 4 — Monólitos ("God Scripts") que Violam a Regra de Token Economy e Dificultam Edições Cirúrgicas `[FATO OBSERVADO]`

1. **Qual é o problema?** Apesar de `CLAUDE.md` limitar módulos a 80–150 linhas, **6 scripts passam de 800 linhas** (`LocomotionController.luau` com 2.120, `CombatService.luau` com 1.643, `WeaponsData.luau` com 1.502, `VFXPrimitives.luau` com 1.329, `SkinsView.luau` com 986, `GearAnimRegistry.luau` com 911) e outros 8 ficam entre 412 e 745 linhas.
2. **Onde ele acontece?** Principalmente em `LocomotionController.luau`, `CombatService.luau`, `VFXPrimitives.luau`, `SkinsView.luau` e `UIController.luau`.
3. **Por que dificulta meu trabalho?** `[LIMITAÇÃO REAL DE FERRAMENTA]` Leitura de arquivo é limitada por bloco (800 linhas / ~46 KB por chamada), e edições cirúrgicas em arquivos de 1.500–2.100 linhas com estado compartilhado por `upvalues` locais exigem carregar múltiplas seções na janela de contexto apenas para garantir que uma alteração em M1/Hitstop não quebre o Ctrl-Lock, a Boombox ou o Bot de combate.
4. **Qual o impacto na qualidade do jogo?** Alto acoplamento interno, dificuldade de testar partes isoladas (ex.: testar o AI Bot sem carregar todo o servidor PvP) e maior probabilidade de introduzir regressões laterais.
5. **Qual seria a solução ideal?** Fatiamento gradual por responsabilidade real (sem quebrar APIs públicas): extrair `CombatBotService.luau` e `CombatDummyService.luau` de `CombatService.luau`; extrair `CombatSyncClient.luau`, `CameraLockController.luau`, `CombatInputController.luau` e `BoomboxUI.luau` de `LocomotionController.luau`; dividir `WeaponsData.luau` por família ou categoria.
6. **Prioridade:** **P1**.

---

### Problema 5 — Zero Pipeline de Validação Automática (Linter, Typecheck CLI e Testes Headless Desligados) `[FATO OBSERVADO]`

1. **Qual é o problema?** `stylua`, `selene` e `rokit` estão instalados no sistema, mas não existem `stylua.toml`, `selene.toml` nem `rokit.toml` no projeto; além disso, `luau-lsp` e `lune` não estão instalados.
2. **Onde ele acontece?** Na raiz do projeto e no workflow de verificação após cada edição.
3. **Por que dificulta meu trabalho?** Ao editar código Luau, não consigo rodar `selene`, `luau-lsp analyze` ou testes unitários em `lune` no terminal para comprovar sintaxe, tipagem `--!strict` e matemática de economia/pity/rating em segundos. Hoje `selene` falha até em `Rarities.luau` por falta de `selene.toml`, e `stylua --check` falha por indentação mista.
4. **Qual o impacto na qualidade do jogo?** Erros de tipo Luau, variáveis mortas, regressões matemáticas (como o bug já existente da Caixa `Special` em `EconomyConfig.ApplyLuckToOutcomes`) só são descobertos manualmente no Roblox Studio — ou chegam a produção.
5. **Qual seria a solução ideal?** Adicionar `stylua.toml`, `selene.toml` (`std = "roblox"`) e `rokit.toml`; instalar `luau-lsp` e `lune`; criar suíte mínima de testes `lune` para `EconomyConfig`, `LootPoolBuilder`, `SkinRating` e `ProfileSanitizer`.
6. **Prioridade:** **P0**.

---

### Problema 6 — Dependência de Roblox Studio Aberto + Ausência de Feedback Visual Automático em UI/3D `[FATO OBSERVADO]` + `[LIMITAÇÃO REAL DE FERRAMENTA]`

1. **Qual é o problema?** O MCP `Roblox_Studio` existe e é poderoso (`start_stop_play`, `execute_luau`, `get_console_output`, `screen_capture`), mas só funciona quando o Roblox Studio está aberto e pareado (`list_roblox_studios` retornou `{"studios":[]}` durante esta auditoria), e não há indicação clara de `rojo serve` rodando continuamente. Além disso, para assets 3D/VFX, `blender.exe` (versão 5.3 instalada) não está no `PATH`.
2. **Onde ele acontece?** Entre as edições em `src/` / `assets/` e a validação dentro do Studio / Blender.
3. **Por que dificulta meu trabalho?** Quando o Studio está fechado ou fora de sincronia com `src/` (porque `CatalogRNG.rbxlx` pode estar defasado em relação ao último `.luau` editado — ex.: `CatalogRNG.rbxlx` é de 24/11 22:47, enquanto `sourcemap.json` é de 25/11 12:44), eu edito "às cegas" sem poder validar runtime, layout responsivo, clipping R6 ou console output.
4. **Qual o impacto na qualidade do jogo?** Bugs visuais de UI, sobreposição de HUD no mobile, erros de `InsertService` ou falhas de animação só aparecem quando você testa manualmente.
5. **Qual seria a solução ideal?** Padronizar sessão de desenvolvimento com `rojo serve` ativo + Studio conectado via MCP sempre que houver tarefa de UI/3D/runtime, e adicionar `Blender 5.3` ao `PATH` para o Preview Gate rodar via CLI sem intervenção manual.
6. **Prioridade:** **P1**.

---

### Problema 7 — Bugs Silenciosos de Produção e Segurança Já Presentes no Código `[FATO OBSERVADO]`

1. **Qual é o problema?** O código atual possui falhas concretas que não geram erro de sintaxe, mas quebram funcionalidades centrais ou criam vulnerabilidades/inconsistências em servidor real.
2. **Onde eles acontecem?**
   - `EconomyConfig.luau` (L186–207): `ApplyLuckToOutcomes` multiplica `rank >= 3` (`Rare+`) pelo mesmo fator; na Caixa `Special` (`MinimumRarity = "Rare"`), 100% do pool tem `rank >= 3`, então o multiplicador cancela na divisão `Weight / totalWeight` — **poções de sorte e bônus de Luck não funcionam na Caixa Especial**.
   - `SkillTreeConfig.luau` (L54–56, L85–87): `RollSpeed` e `MultiRoll` têm `GamePassOnly = true` e `GamePassId = 0`, bloqueando evolução para jogadores comuns em servidor real.
   - `GearVisualService.luau` (L207–273, L354): grava o modelo fallback em `templateCache[weapon.Id]` se `InsertService:LoadAsset` falhar temporariamente na primeira equipagem, mantendo a arma como fallback até o servidor reiniciar.
   - `CustomizerService.luau` (L202, L262–301): `pcall` silencia erros de `ApplyDescription` (risco alto nos 18 itens com `AssetId > 10B` em R6) e **remotes `ApplySkin`, `SaveSkin`, `DeleteSkin`, `ClearSkin`, `SelectGear` não possuem debounce/rate-limit no servidor**.
   - `RollService.luau` (L101, L519): verifica cooldown por timestamp antes de executar sem lock `inFlight[player]`, permitindo concorrência sob latência; `ProfileDataService` não impõe teto global de Luck (e `AdminService.SetLuck` permite `100.000×`).
   - `AdminService.luau` (L19–21): usa `ADMIN_USERNAMES = { BRksthur = true }` (username pode ser alterado ou reutilizado se a conta trocar de nome; ideal é `UserId` numérico imutável).
3. **Por que dificulta meu trabalho?** Quando trabalho em sistemas adjacentes, esses comportamentos silenciosos distorcem testes (ex.: testar poção na Caixa Special e achar que o UI quebrou, ou receber bug report vago de "arma virou cubo").
4. **Qual o impacto na qualidade do jogo?** Crítico: perda de monetização/progressão na Skill Tree, poções inúteis na caixa mais cara, cosméticos invisíveis/falhos em R6 e risco de spam de `ApplyDescription` no servidor.
5. **Qual seria a solução ideal?** Tratar esses 6 itens como backlog prioritário de hardening (Etapas R3 e R4 já esboçadas em `CATALOG_RNG_ROADMAP.md`, somadas ao rate-limit no `CustomizerService` e uso exclusivo de `UserId` no `AdminService`).
6. **Prioridade:** **P0 / P1** (Bug de Luck/Special, Cache Fallback e Rate-Limit/GamePassId=0 antes de qualquer lançamento).

---

### Problema 8 — Pacotes Instalados Não Utilizados e Duplicação de Bibliotecas `[FATO OBSERVADO]`

1. **Qual é o problema?** `src/ReplicatedStorage/Packages/` contém bibliotecas pesadas com **0 referências** (`Promise`, `RaycastHitbox`, `ShapecastHitbox`, `Spring.luau`), além de um spec de testes (`Promise/init.spec.lua`, 1.436 linhas) incluído no build do jogo, e `spr.luau` coexistindo com `Spring.luau` e `CameraShaker`.
2. **Onde ele acontece?** `src/ReplicatedStorage/Packages/` e referências contraditórias em `CLAUDE.md` / `.cursorrules` / `docs/`.
3. **Por que dificulta meu trabalho?** A IA lê a documentação dizendo *"use `RaycastHitbox` e `Spring`"*, mas ao inspecionar `CombatService.luau` descobre que o combate real usa `GetPartBoundsInBox` e `spr.luau` (em `VFXHelper`). Isso gera dúvida sobre qual API adotar ao implementar novas armas ou efeitos.
4. **Qual o impacto na qualidade do jogo?** Inchaço desnecessário no `ReplicatedStorage` replicado aos clientes (especialmente `init.spec.lua`) e código dividido entre padrões de terceiros diferentes.
5. **Qual seria a solução ideal?** Gerenciar pacotes declarativamente via `wally.toml` (ou limpar explicitamente pacotes não adotados), remover `*.spec.lua` do build de runtime (`default.project.json` ou exclusão), e decidir de forma definitiva entre `GetPartBoundsInBox` vs `ShapecastHitbox`/`RaycastHitbox`, e `spr` vs `Spring`.
6. **Prioridade:** **P2**.

---

### Problema 9 — Zero Suporte Mobile/Touch em Combate e Navegação `[FATO OBSERVADO]`

1. **Qual é o problema?** Uma busca por `TouchEnabled` e `ContextActionService` em todo `src/StarterPlayer/` retorna **0 ocorrências**. Todo o fluxo de combate (`LocomotionController`), trava de câmera (`Ctrl`) e atalhos de menu (`SidebarShell`: `Q/E/X/Esc`) pressupõe teclado + mouse.
2. **Onde ele acontece?** `LocomotionController.luau`, `BattleHUD.luau`, `SidebarShell.luau`.
3. **Por que dificulta meu trabalho?** Sem camada de abstração de ações (`ContextActionService` ou Action Router unificado), qualquer novo input adicionado em `LocomotionController` nasce acoplado a `Enum.KeyCode`, acumulando dívida técnica para adaptar ao mobile depois.
4. **Qual o impacto na qualidade do jogo?** No Roblox, a maioria dos jogadores acessa via mobile/tablet. Sem botões touch de M1, M2, Block, Dash e Camera Lock, metade do jogo (Arena PvP) fica injogável para a maior fatia do público.
5. **Qual seria a solução ideal?** Criar uma camada de Input Actions desacoplada de teclado e expor botões adaptativos via `UserInputService.TouchEnabled` na `BattleHUD` e menus.
6. **Prioridade:** **P1**.

---

### Problema 10 — Pipeline de Assets Blender/VFX/SFX Subutilizado em Relação à Complexidade Documentada `[FATO OBSERVADO]`

1. **Qual é o problema?** Foram escritos mais de 1.500 linhas de docs/skills sobre PhotoCraft MCP, Effekseer, Material Maker, TangoFlux, REAPER e 4 camadas de flipbook, mas no disco existem **0 flipbooks**, **0 texturas PBR/VFX**, **0 `.fbx`**, **0 `.ogg`** e apenas **1 modelo `.blend` (`ban_hammer.blend`)**.
2. **Onde ele acontece?** Em `assets/` vs `docs/skills/` e `.agents/skills/`.
3. **Por que dificulta meu trabalho?** `[HIPÓTESE]` O pipeline exigido nos docs está superengenheirado para o momento atual (exige múltiplas ferramentas externas pesadas antes de produzir um único efeito funcional), criando fricção alta e fazendo com que, na prática, o código volte para primitivas/partículas em Luau ou aguarde etapas manuais.
4. **Qual o impacto na qualidade do jogo?** As 29 gears ainda dependem de `InsertService:LoadAsset` (assets legados do catálogo) e os VFX ainda usam apenas 12 texturas estáticas em `VFXTextures.luau`.
5. **Qual seria a solução ideal?** Começar por **1 único fluxo enxuto e repetível de ponta a ponta** (como a Etapa R1 do roadmap: 1 conjunto de 4 flipbooks `4×4` validado por `edge_hits_qa.py` + `pack_flipbook.py`) antes de escalar para Effekseer/Material Maker/TangoFlux.
6. **Prioridade:** **P1**.

---

### Problema 11 — Acoplamento Implícito na Camada de UI (`Views` → `Controllers`) e Múltiplos Loops `RenderStepped` `[FATO OBSERVADO]`

1. **Qual é o problema?** Cinco `Views` (`CollectionViews`, `ForgeView`, `InventoryViews`, `RollView`, `SkillTreeView`) importam `RollController` ou `ZoneController` diretamente em vez de receberem ações pelo `ViewContext` passado pelo `UIController`. Além disso, existem **7 conexões `RenderStepped`** separadas no cliente (`LocomotionController`, `WorldAnimator`, `BattleHUD`, `CrateModels3D`, `PotionModels3D`, `RollAnimator`, `ViewportPreview`, além de `VFXPrimitives`).
2. **Onde ele acontece?** `src/StarterPlayer/StarterPlayerScripts/UI/` e `Controllers/`.
3. **Por que dificulta meu trabalho?** Ao alterar uma assinatura em `RollController`, o impacto não fica contido em `UIController`: se espalha por 5 arquivos de View. Em UIs 3D (`CrateModels3D`, `PotionModels3D`, `ViewportPreview`), loops `RenderStepped` individuais aumentam o risco de vazamento se uma view for re-renderizada sem desconectar corretamente.
4. **Qual o impacto na qualidade do jogo?** `[HIPÓTESE]` Perda de FPS em dispositivos mobile de entrada quando várias previews/UI estão abertas e maior risco de bugs de estado ao navegar rapidamente entre abas.
5. **Qual seria a solução ideal?** Injetar callbacks explícitos no `ViewContext` (`onRequestRoll`, `onSelectGear`, etc.) e centralizar animações de preview/UI inativas com pausa automática quando o frame não estiver visível (`Visible == false`).
6. **Prioridade:** **P2**.

---

### Problema 12 — Continuidade Frágil Entre Sessões e Ausência de Registro de Decisões / Estado Vivo `[FATO OBSERVADO]` + `[LIMITAÇÃO REAL DE FERRAMENTA]`

1. **Qual é o problema?** A IA não tem memória persistente nativa entre conversas. Hoje, o que foi feito recentemente está fragmentado entre o estado implícito dos arquivos, `docs/workflow/PROJECT_AUDIT.md`, `CATALOG_RNG_ROADMAP.md` e comentários de cabeçalho desatualizados (`61` cosméticos vs `136` reais; `26`/`28` gears vs `29` reais).
2. **Onde ele acontece?** Na transição entre sessões de desenvolvimento.
3. **Por que dificulta meu trabalho?** Toda nova conversa precisa re-descobrir o estado real do projeto (o que já foi implementado, o que é fallback legado intencional, o que está bloqueado como o mapa, e quais decisões de design substituíram o GDD original).
4. **Qual o impacto na qualidade do jogo?** Repetição de explicações pelo usuário, risco de a IA "desfazer" uma decisão intencional anterior (ex.: reativar `CameraShaker` achando que foi esquecido, ou alterar `World/` sem saber da trava).
5. **Qual seria a solução ideal?** Manter um arquivo curto e vivo (`PROJECT_STATE.md` + `DECISIONS.md` de ADRs) atualizado ao fim de toda entrega relevante junto com o commit Git.
6. **Prioridade:** **P0 / P1**.

---

## 3. Como Podemos Melhorar Nossa Forma de Trabalhar?

### 3.1 Diagnóstico Crítico da Metodologia Atual `[FATO OBSERVADO]` + `[HIPÓTESE]`

| Etapa | Como Parece Funcionar Hoje | Onde Falha / Gera Retrabalho |
|---|---|---|
| **Prompts** | Mistura pedidos focados com documentos de escopo amplo ou múltiplos arquivos de regras concorrentes. | Quando um prompt não fixa o escopo exato ("quais arquivos pode tocar / o que é intocável"), a IA tende a expandir alterações além do necessário ou consultar o GDD obsoleto. |
| **Divisão de Tarefas** | Criação rápida de sistemas inteiros de uma vez, resultando em scripts de 500–2.100 linhas. | Módulos inchados acumulam responsabilidades (ex.: Boombox dentro de Locomotion, Bot dentro de CombatService). |
| **Planejamento** | Já houve ótima iniciativa com `PROJECT_AUDIT.md` e `CATALOG_RNG_ROADMAP.md` antes de executar o VFX upgrade. | Antes disso, muitas mudanças foram direto para o código sem registrar contratos/decisões (por isso o GDD ficou para trás). |
| **Implementação** | Uso consistente de Luau `--!strict`, mas sem ferramenta automática barrando formatação/tipos/tamanho. | Desvio silencioso de padrões (`:: any`, `stylua` quebrado, duplicação de lógica). |
| **Revisão de Código** | Revisão majoritariamente manual ou ad-hoc. | Bugs sutis (como `ApplyLuckToOutcomes` na Caixa `Special` e `templateCache` gravando fallback) passam despercebidos. |
| **Identificação de Bugs** | Depende de playtest manual no Studio. | Sem testes `lune` de unidade e sem smoke test automatizado no MCP, bugs matemáticos e de borda demoram a aparecer. |
| **Validação** | `rojo build` foi usado, mas Studio fechado impede validação contínua de runtime/UI. | Falta um portão objetivo (lint + typecheck + build + console limpo + screenshot) antes de declarar "pronto". |
| **Documentação de Decisões** | Regras e decisões espalhadas por 25 arquivos `.md`/`.cursorrules`. | Comentários e docs envelhecem no dia seguinte e passam a enganar a IA na sessão futura. |
| **Versionamento** | Inexistente (sem Git). | Impossibilidade de comparar diffs, isolar branches de features ou reverter regressões. |

### 3.2 Workflow Ideal Proposto (Resumo Operacional)

Todo o fluxo detalhado, templates de prompt, checklists e Definition of Done foram formalizados no documento irmão [`AI_DEVELOPMENT_WORKFLOW.md`](file:///c:/Users/Administrator/Documents/Catalog%20RNG/AI_DEVELOPMENT_WORKFLOW.md). Em resumo, toda tarefa deve seguir **6 etapas curtas e disciplinadas**:

1. **Abertura & Checkpoint:** Verificar `git status` limpo, ler `PROJECT_STATE.md`, identificar skill aplicável e classificar o porte da tarefa (`Micro`, `Feature`, `Refactor`, `Asset`).
2. **Contrato & Planejamento:** Definir explicitamente arquivos no escopo, arquivos fora de escopo (ex.: `Services/World/*`), dependências impactadas e critério de aceite verificável.
3. **Implementação Cirúrgica:** Respeitar modularidade (ideal 80–250 linhas; teto rígido 400 linhas para lógica), `--!strict` sem `:: any` novo, ciclo de vida com `Trove` e zero duplicação.
4. **Portão Estático (Terminal):** Rodar `stylua --check`, `selene`, `luau-lsp analyze`, `rojo build` e testes `lune`. Se falhar, não avança.
5. **Portão de Runtime & Visual (Studio MCP / Preview Gate):** Quando houver mudança de runtime, UI ou asset, rodar `start_stop_play`, `get_console_output` (`0` erros), `execute_luau` smoke test e `screen_capture` (Desktop + emulador Mobile).
6. **Revisão, Memória & Commit Atômico:** Inspecionar `git diff`, atualizar apenas `PROJECT_STATE.md` (ou `DECISIONS.md` se houve decisão arquitetural) e fazer commit atômico.

---

## 4. Como Organizar o Projeto para a IA?

Mais documentos **não** significam mais contexto — no desenvolvimento com IA, **documentação duplicada ou obsoleta é pior do que nenhuma documentação**, porque compete por tokens e induz decisões erradas. **`[FATO OBSERVADO]`**

### 4.1 Arquitetura Documental Enxuta e de Alto Sinal

| Documento | Manter / Criar / Aposentar | Função Única e Clara |
|---|---|---|
| **`AI_RULES.md`** *(ou manter `CLAUDE.md` como única regra raiz)* | **Consolidar** | Fundir `.cursorrules`, `CLAUDE.md`, `ROBLOX_AI_RULES.md` e `AI_INDEX.md` em **1 arquivo raiz curto** (~100–120 linhas) + `.cursorrules` apontando para ele. Zero regras repetidas em 4 lugares. |
| **`PROJECT_STATE.md`** *(novo, curto)* | **Criar** | Retrato vivo (máx. 80 linhas): versão atual, último marco concluído, próximos 3 itens da fila, bugs abertos conhecidos, flags/restrições ativas (ex.: "Rig = 100% R6", "Mapa = intocável", "CameraShaker = desligado"). |
| **`ARCHITECTURE.md`** *(novo, enxuto)* | **Criar** | Mapa real de módulos, ordem de bootstrap (`ServerInit`/`ClientInit`), contratos de `RemotesRegistry`, fronteira Zero Trust e grafo de dependências permitidas (ex.: `Views` não importam `Controllers`). |
| **`DECISIONS.md`** *(ADRs curtos)* | **Criar** | Histórico de 5–10 linhas por decisão técnica importante (ex.: "ADR-001: Padronização em R6", "ADR-002: Mapa procedural congelado", "ADR-003: CameraShaker desligado em favor de PunchFOV"). Evita que a IA "desfaça" decisões passadas. |
| **`AI_DEVELOPMENT_WORKFLOW.md`** | **Manter (criado agora)** | Protocolo único de prompts, execução, revisão, testes e fechamento de sessão. |
| **`docs/MASTER_DESIGN_DOCUMENT.md`** | **Atualizar e Desacoplar do Código** | Manter **apenas** Game Design (pilares, loops, economia-alvo, temas). Remover trechos de implementação Luau desatualizados (código vive em `ARCHITECTURE.md` e `Config/`). |
| **`TESTING_CHECKLIST.md`** *(ou seção no Workflow)* | **Consolidar** | Procedimentos práticos de verificação: comandos CLI + cenários de playtest no Studio (Desktop & Mobile). |
| **`.agents/skills/catalog-rng-*`** | **Manter e Corrigir** | Fonte canônica de execução para Gears, VFX, Animação, SFX e QA. Atualizar números defasados (29 gears, R6). |
| **`docs/skills/`** | **Aposentar / Enxugar** | A maioria repete `.agents/skills/` ou contém guias genéricos em inglês (`economy/server-patterns.md`). Mover o que for único para `.agents/skills/*/references/` e remover duplicatas. |
| **Logs manuais de changelog / Índice manual de 100 arquivos** | **NÃO Criar** | Substituídos por `git log` + `sourcemap.json` + leitura direta de `src/` via busca. Documentar cada arquivo manualmente gera drift garantido em 1 semana. |
| **Documentação enciclopédica de assets vazios** | **NÃO Criar** | `assets/previews/catalog.json` já existe para rastrear o que foi realmente produzido. Não documente pipelines futuros antes de ter o primeiro asset validado. |

---

## 5. Como Reduzir Erros e Retrabalho?

Mecanismos práticos ligados diretamente às falhas observadas no repositório:

| Risco a Evitar | Mecanismo Preventivo Real (Sem Teoria Vazia) |
|---|---|
| **1. Quebrar sistemas existentes** | **Git + Escopo Fechado + Smoke Tests:** Branch/commit antes de editar; lista explícita de arquivos autorizados; smoke test automatizado no Studio via MCP (`execute_luau` testando Roll, ApplySkin, Zone teleport e 1 combo M1). |
| **2. Duplicar funcionalidades** | **Busca obrigatória + Índice de Domínio em `ARCHITECTURE.md`:** Antes de criar qualquer helper, buscar funções existentes em `Utility/` e `Config/` (evita casos como `Spring.luau` vs `spr.luau` ou `PlayHitSpark` duplicando pool de `VFXPrimitives`). |
| **3. Criar scripts desnecessários** | **Regra "Edite ou Fatie Antes de Criar":** Novo módulo só nasce se tiver responsabilidade única clara, dono de ciclo de vida e consumidor definido no bootstrap. |
| **4. Implementar soluções incompatíveis (ex.: R15 em R6)** | **Hard-Fact Block no topo do arquivo raiz de regras:** Bloco fixo de 10 linhas com verdades imutáveis (`Rig = R6`, `UI = código em StarterPlayerScripts/UI`, `Mapa = intocável`) + verificação via `selene` e `luau-lsp`. |
| **5. Perder contexto entre sessões** | **`PROJECT_STATE.md` + `DECISIONS.md` + `git log -n 10`:** Leitura obrigatória de abertura (< 200 linhas totais) em toda nova sessão. |
| **6. Repetir tarefas** | **Checklist de Fechamento (`AI_DEVELOPMENT_WORKFLOW.md`):** Toda tarefa terminada atualiza o status no `PROJECT_STATE.md` e gera commit com nome claro. |
| **7. Introduzir bugs ao adicionar features** | **Testes `lune` para lógica pura:** Toda fórmula (`EconomyConfig`, `LootPoolBuilder`, `SkinRating`, `ProfileSanitizer`) testada via CLI em < 1s após qualquer edição. |
| **8. Gerar código fora dos padrões** | **`stylua --check` + `selene` + `luau-lsp` obrigatórios no terminal:** Regras de estilo e tipos deixam de depender da "boa vontade" do prompt e passam a ser validadas por ferramenta determinística. |
| **9. Criar assets visualmente inconsistentes** | **Preview Gate Real + `edge_hits_qa.py` + `asset_provenance_qa.json`:** Nenhum `.fbx`/flipbook entra em `src/` sem render prévio em `assets/previews/` comparado ao rig **R6** e à paleta oficial de `UITheme.luau` / `Rarities.luau`. |

---

## 6. Como Aumentar a Qualidade do Jogo?

### 6.1 Qualidade Técnica

- **Arquitetura:** Migrar comunicação `Views` → `Controllers` para injeção via `ViewContext`; eliminar pacotes mortos (`Promise`, `RaycastHitbox` ou `ShapecastHitbox` — escolher um único ou manter `GetPartBoundsInBox` documentado como padrão oficial); separar estado de negócio de apresentação visual (`CombatService` sem bot embutido; `LocomotionController` sem Boombox/CombatSync). **`[FATO OBSERVADO]`**
- **Performance & Otimização:**
  - Unificar `VFXHelper.PlayHitSpark` e `SpawnAnimeSlash` dentro do `ObjectCache` de `VFXPrimitives` para eliminar criação/destruição de `Part`s por golpe. **`[FATO OBSERVADO]`**
  - Implementar **LOD de VFX por plataforma/qualidade** (reduzindo partículas e camadas em `TouchEnabled` / `SavedQualityLevel <= 3`). **`[FATO OBSERVADO]`**
  - Consolidar loops `RenderStepped` de UI (pausar previews 3D de `CrateModels3D`, `PotionModels3D`, `ViewportPreview` quando seus painéis estiverem ocultos). **`[FATO OBSERVADO]`**
- **Modularidade & Manutenibilidade:** Reduzir os 6 monólitos (> 800 linhas) para módulos coesos de 100–300 linhas com contratos explícitos de `export type`. **`[FATO OBSERVADO]`**
- **Segurança:**
  - Adicionar `inFlight[player]` no `RollService` e rate-limit por segundo no `CustomizerService` (`ApplySkin`, `SaveSkin`, `SelectGear`). **`[FATO OBSERVADO]`**
  - Trocar `ADMIN_USERNAMES` por `ADMIN_USER_IDS` numéricos no `AdminService`. **`[FATO OBSERVADO]`**
  - Impor teto global `MAX_EFFECTIVE_LUCK` no `ProfileDataService` (e evitar persistir valores extremos de admin se não intencional). **`[FATO OBSERVADO]`**
  - Remover `Promise/init.spec.lua` da replicação para `ReplicatedStorage`. **`[FATO OBSERVADO]`**
- **Escalabilidade:** Dividir `WeaponsData.luau` (1.502 linhas para apenas 29 armas — média de 51 linhas por arma) por família (`Weapons/Swords.luau`, `Weapons/Heavy.luau`, etc.) ou schema enxuto antes de chegar a 80–100 armas. **`[HIPÓTESE]`**

### 6.2 Qualidade Visual *(Respeitando o Mapa Intocável)*

- **Direção Artística & Consistência Visual:** O contraste atual entre a UI "Dark Obsidian" (`UITheme.luau`), o mapa em tons claros/madeira/verde-azulado e gears clássicas carregadas via `InsertService` cria três linguagens visuais diferentes. Definir uma **paleta única de materiais/silhuetas** para novas gears e VFX anime que dialogue com o brilho das raridades (`Rarities.luau`) e leia bem sobre o piso claro da arena. **`[FATO OBSERVADO]` + `[HIPÓTESE]`**
- **Modelagem & Materiais:** Substituir progressivamente os modelos genéricos de `InsertService:LoadAsset` das gears principais (começando pelas `Mythic+` e `Impossible`) por modelos Blender com `SurfaceAppearance` PBR otimizado (`<= 4.000` tris) — hoje só `ban_hammer.blend` existe. **`[FATO OBSERVADO]`**
- **Iluminação & VFX:** Executar a Etapa R1/R2 do roadmap: 4 camadas brancas (`Glow`, `Rim`, `Body`, `Hot Core`) em flipbooks `4×4` coloridas dinamicamente por `WeaponsData.AccentColor`, com Impact Frames padronizados e `CameraShaker` decidido (ligado ou desligado de vez). **`[FATO OBSERVADO]`**
- **Animações:** Substituir poses FK puramente matemáticas nos combos de destaque por `AnimationTrack`s autorais do Blender com Keyframe Markers (`HitStart`, `VFX`, `SFX`, `Hitstop`), mantendo o sistema FK atual como base limpa de locomoção/fallback. **`[FATO OBSERVADO]`**
- **Interface:** Unificar `BattleHUD`, `SidebarShell` e `RollAnimator` com suporte real a **Mobile/Touch** (botões ergonômicos no polegar direito, sem sobrepor o thumbstick esquerdo) e feedback claro quando `ApplyDescription` ou `LoadAsset` falhar. **`[FATO OBSERVADO]`**

### 6.3 Qualidade de Gameplay

- **RNG:** Corrigir com urgência o bug matemático em `EconomyConfig.ApplyLuckToOutcomes` na Caixa `Special` (hoje poções e Luck não mudam as probabilidades relativas dentro da Caixa Especial). **`[FATO OBSERVADO]`**
- **Progressão:** Resolver `GamePassId = 0` em `SkillTreeConfig.luau` para desbloquear `RollSpeed` e `MultiRoll` (ou convertê-los em desbloqueio por Coins/Rolls + GamePass opcional de boost). **`[FATO OBSERVADO]`**
- **Inventário:** Garantir que os 136 cosméticos (`18` deles com `AssetId > 10B`) sejam validados em R6 para o jogador não tirar um item "quebrado" que não aparece no avatar ao equipar. **`[FATO OBSERVADO]`**
- **Economia:** Hoje `ArenaKill = 0`, `FirstTimeBonus = 0` e `PerRoll = 0` em `EconomyConfig.luau`. Dar uma recompensa equilibrada por kill/streak na Arena (com proteção anti-farm entre alts) e bônus de primeira descoberta no Index conecta os dois loops do jogo (RNG ↔ PvP). **`[FATO OBSERVADO]` + `[HIPÓTESE]`**
- **Socialização & Exploração:** Busca no código mostrou **0 ocorrências** de `Inspect`, `Trade`, `Leaderboard`/`OrderedDataStore` e `BadgeService`. Em jogos de avatar RNG + showcase, poder clicar em outro jogador na Social Plaza para inspecionar a skin (`Overall` + itens usados) e disputar rankings (Mais Raro / Skin S+ / Kills) é um multiplicador direto de engajamento. **`[FATO OBSERVADO]` + `[HIPÓTESE]`**
- **Retenção de Jogadores:** Busca mostrou **0 ocorrências** de `Daily`/`Quest`/`Mission`. Implementar missões diárias simples ("Gire 25x", "Consiga 3 kills na Arena", "Salve 1 skin B+") e bônus de sequência/login dá motivo claro para o jogador voltar todo dia. **`[FATO OBSERVADO]` + `[HIPÓTESE]`**

---

## 7. Ferramentas e Recursos Que Estamos Deixando de Aproveitar

| Ferramenta / Recurso | Status Real Hoje | Benefício Real para o Projeto | Custo / Limitações | Compatibilidade Windows / Antigravity |
|---|---|---|---|---|
| **Git (CLI)** | Instalado (`git.exe`), **não inicializado**. | Diffs exatos, histórico, branches de refatoração, rollback imediato em segundos. | Custo quase zero; exige ignorar `.venv-sfx/`, `assets/tools/`, `*.blend1`. | 100% compatível. |
| **StyLua + `stylua.toml`** | Instalado (`2.6.0`), falha sem config. | Elimina diffs sujos entre tabs/espaços e padroniza legibilidade para a IA. | Zero custo; 1º run formata todos os `.luau` de uma vez. | 100% compatível. |
| **Selene + `selene.toml`** | Instalado (`0.32.0`), falha sem config. | Pega variáveis não usadas, shadowing, bugs de escopo e APIs Roblox inválidas antes do Studio. | Requer gerar/configurar `roblox.yml` padrão do `selene`. | 100% compatível. |
| **`luau-lsp` (CLI)** | **Não instalado.** | Typecheck `--!strict` completo fora do Studio usando `sourcemap.json`; pega erros de tipo que `selene` não vê. | Exige baixar binário via `rokit` e `globalTypes.d.luau`. | 100% compatível. |
| **`lune` (Runtime Luau)** | **Não instalado.** | Roda testes unitários de `EconomyConfig`, `LootPoolBuilder`, `SkinRating`, `ProfileSanitizer` em < 1s no terminal. | Não simula serviços de engine (`Humanoid`, `Workspace` complexo) sem mocks — ideal para lógica pura e matemática. | 100% compatível via `rokit`. |
| **Rokit + `rokit.toml`** | Instalado (`1.2.0`), sem `rokit.toml`. | Fixa versões exatas de `rojo`, `stylua`, `selene`, `luau-lsp`, `lune`, `wally` num arquivo só. | Quase zero custo. | 100% compatível. |
| **Wally + `wally.toml`** | Instalado (`0.3.2`), sem `wally.toml`. | Atualiza e limpa `Packages/` sem lixo (`init.spec.lua` em produção). | Exige mapear pasta de packages no `default.project.json`. | 100% compatível. |
| **Limpeza de Plugins no Antigravity** | **~100+ skills externas** sufocando as 6 locais. | Libera o context budget para que as 6 skills `catalog-rng-*` estejam sempre carregadas. | Ação manual rápida do usuário nas configurações do Antigravity. | Nativo do Antigravity. |
| **MCP `Roblox_Studio` + `rojo serve`** | MCP conectado, Studio fechado nesta sessão. | Permite à IA rodar Playtest (`start_stop_play`), ler erros (`get_console_output`), validar 136 AssetIds em R6 (`execute_luau`) e tirar prints (`screen_capture`). | Exige Studio aberto com o place e Rojo sincronizando. | Nativo do ambiente atual. |
| **Blender 5.3 no `PATH` + `assets/scripts/`** | Instalado em `Program Files`, fora do `PATH`. | Desbloqueia os comandos CLI do `blender_preview.py` e `blender_export_roblox.py`. | Só adicionar pasta ao `PATH` do Windows; `blender_preview.py` precisa ser atualizado de R15 para R6. | 100% compatível. |
| **Subagentes Especializados (`research`, revisão, QA)** | Subagentes padrão existem, pouco explorados no fluxo. | Delegar varreduras grandes ou code review separado mantém a janela principal da IA limpa. | Consome um turno extra; só vale a pena em tarefas médias/grandes. | Nativo do Antigravity. |

---

## 8. Autoavaliação (Visão de Technical Lead)

1. **O que mais limita minha capacidade de entregar um resultado excelente?**  
   Três fatores concretos: **(a)** a impossibilidade de validar código automaticamente (`selene`/`luau-lsp`/`lune` desligados e Studio MCP desconectado quando fechado), **(b)** não ter `git diff` para isolar mudanças e verificar regressões, e **(c)** ter que ler arquivos de 1.300–2.120 linhas (`LocomotionController`, `CombatService`, `VFXPrimitives`) misturando várias responsabilidades para fazer alterações pequenas com segurança.

2. **O que você gostaria que estivesse organizado antes de começar uma tarefa?**  
   Um repositório Git limpo (sem `.venv-sfx` e `assets/tools` poluindo a árvore), `PROJECT_STATE.md` atualizado dizendo o estado exato dos sistemas, `stylua --check` + `selene` + `luau-lsp` verdes no estado inicial, e as 6 skills `.agents/skills/catalog-rng-*` visíveis no contexto.

3. **Quais informações você precisa consultar constantemente?**  
   - Ordem de inicialização (`ServerInit` / `ClientInit`) e remotes tipados (`RemotesRegistry.luau`).
   - Schemas de dados (`ProfileDataService`, `EconomyConfig`, `WeaponsData`, `GearGripProfiles`).
   - Regras imutáveis do projeto (R6, Zero Trust, `Services/World/*` intocável, políticas de VFX/Áudio).
   - Quais pacotes de `Packages/` são realmente usados (`Trove`, `ObjectCache`, `spr`, `LightningBeams`) vs mortos (`Promise`, `RaycastHitbox`, `ShapecastHitbox`).

4. **O que deveríamos parar de fazer?**  
   - **Parar de editar sem Git** e sem checkpoint de commit.
   - **Parar de duplicar regras** em `.cursorrules`, `CLAUDE.md`, `ROBLOX_AI_RULES.md`, `MASTER_DESIGN_DOCUMENT.md` e `docs/skills/`.
   - **Parar de empilhar features dentro de scripts já gigantes** (`LocomotionController.luau`, `CombatService.luau`).
   - **Parar de adicionar documentação aspiracional** para pipelines externos complexos antes de concluir o primeiro piloto funcional de ponta a ponta.

5. **O que deveríamos começar a fazer?**  
   - Rodar **portão automático obrigatório** (`stylua`, `selene`, `luau-lsp`, `lune`, `rojo build`) antes de encerrar qualquer tarefa de código.
   - Usar **Task Briefs curtos e fechados** (objetivo, arquivos no escopo, fora de escopo, critério de aceite).
   - Usar o **MCP do Roblox Studio** sistematicamente para smoke tests e auditorias em runtime (ex.: testar os 136 `CatalogItems` no R6 e inspecionar UI no emulador mobile).

6. **O que deveríamos manter?**  
   - O padrão rigoroso de **Luau moderno** (`--!strict`, `task.*`, `Instance.new` sem parent, `Zero Trust`).
   - A separação arquitetural `Config/` → `Services/` → `Controllers/` → `UI/Views/` e `RemotesRegistry.luau`.
   - A proteção explícita de escopo sobre o mapa (`Services/World/*`), e a mentalidade recente de auditoria/roadmap (`PROJECT_AUDIT.md`, `CATALOG_RNG_ROADMAP.md`) antes de grandes mudanças.

7. **Quais decisões atuais estão criando dificuldades futuras?**  
   - Deixar `MASTER_DESIGN_DOCUMENT.md` desatualizado como "fonte única de verdade" enquanto o código já evoluiu para R6, Diamantes, Forja, Skill Tree e outro sistema de UI.
   - Manter `SkillTreeConfig` com `GamePassId = 0`, `EconomyConfig.ApplyLuckToOutcomes` anulando Luck na Caixa Special, e `GearVisualService` gravando fallback no cache permanente.
   - Adiar a abstração de input mobile e continuar escrevendo ações presas a `KeyCode` em `LocomotionController`.
   - Deixar 435 MB de `.venv-sfx` e centenas de MB de `assets/tools/` dentro da raiz do workspace.

8. **O que faria você trabalhar com muito mais precisão e autonomia?**  
   **Um ciclo fechado de verificação local + Studio:** `git diff` limpo + `luau-lsp` / `selene` / `lune` validando lógica e tipos em 2 segundos no terminal + `rojo serve` conectado ao Roblox Studio via MCP para testar o jogo em Playtest real e capturar screenshots antes de entregar a resposta final.

---

## 9. Plano de Otimização

### 9.1 Tabela de Prioridades

| Problema | Solução | Impacto | Esforço | Prioridade |
|---|---|---|---|---|
| Sem Git + `.venv-sfx` (435 MB) e `assets/tools` poluindo a raiz | Inicializar Git, configurar `.gitignore` robusto e mover `.venv-sfx`/`assets/tools` para fora da árvore do código | Altíssimo | Baixo | **P0** |
| Skills locais do projeto excluídas por estouro de budget de contexto | Desativar plugins globais irrelevantes no Antigravity (ciência, Flutter, Vercel, Firebase, GCP, Canva) | Altíssimo | Baixo | **P0** |
| Contradições documentais (R15 vs R6, GDD antigo, 4 arquivos de regras) | Consolidar 1 arquivo raiz de regras, criar `PROJECT_STATE.md` + `ARCHITECTURE.md` + `DECISIONS.md` e corrigir `MASTER_DESIGN_DOCUMENT.md` | Alto | Médio | **P0** |
| Zero validação estática e zero testes automatizados | Criar `stylua.toml`, `selene.toml`, `rokit.toml`; instalar `luau-lsp` e `lune`; criar testes unitários de economia/pity/rating | Altíssimo | Médio | **P0** |
| Bugs críticos de produção (`ApplyLuckToOutcomes` na Caixa Special, `GamePassId = 0`, cache permanente de fallback em `GearVisualService`) | Corrigir escalonamento de Luck, destravar/configurar Skill Tree e isolar fallback fora de `templateCache` | Altíssimo | Baixo-Médio | **P0** |
| Falhas de segurança/robustez no servidor (`CustomizerService` sem rate-limit, `RollService` sem lock `inFlight`, `ADMIN_USERNAMES`, `ApplyDescription` silencioso + 18 UGC >10B) | Adicionar lock `inFlight`, rate-limit, `ADMIN_USER_IDS`, auditoria dos 136 AssetIds em R6 via MCP | Alto | Médio | **P1** |
| Monólitos > 800 linhas (`LocomotionController` 2.120, `CombatService` 1.643, `VFXPrimitives` 1.329, `SkinsView` 986) | Fatiamento incremental em módulos de 100–300 linhas preservando APIs públicas | Alto | Médio-Alto | **P1** |
| Zero suporte Mobile/Touch em combate e UI | Criar camada de Action Input + botões adaptativos (`TouchEnabled`) na `BattleHUD` e navegação mobile | Altíssimo | Médio | **P1** |
| Validação Runtime/Blender desconectada | Padronizar sessão com `rojo serve` + Studio MCP e colocar Blender 5.3 no `PATH` + atualizar `blender_preview.py` para R6 | Alto | Baixo | **P1** |
| Pipeline de VFX 4-camadas e assets ainda no zero | Executar piloto Etapa R1 (4 flipbooks `4×4` + `edge_hits_qa.py` + `SwordsVFX` + LOD mobile + pool em `PlayHitSpark`) | Alto | Médio | **P1** |
| Acoplamento `Views` → `Controllers` e 7 loops `RenderStepped` | Injetar callbacks via `ViewContext` e pausar loops de preview quando menus estiverem fechados | Médio | Médio | **P2** |
| Pacotes mortos em `Packages/` (`Promise` + `.spec.lua`, `RaycastHitbox`/`ShapecastHitbox`, `Spring`) | Gerenciar via `wally.toml`, remover `*.spec.lua` do build e padronizar 1 stack oficial de hitbox e spring | Médio | Baixo | **P2** |
| Lacunas de retenção e socialização (`ArenaKill = 0`, 0 missões diárias, 0 inspect, 0 leaderboards) | Conectar economia PvP (anti-farm), missões diárias, inspeção de skins na praça e placares globais | Alto (pós-estabilidade) | Alto | **P2 / P3** |
| `WeaponsData.luau` monolítico (1.502 linhas) e escalabilidade de conteúdo | Dividir tabela de armas por categoria/família e criar gerador/validador de schema via `lune` | Médio | Baixo-Médio | **P3** |

---

### 9.2 Plano de Execução em 5 Fases

#### FASE 1 — Organização e Estrutura (Fundação Segura)
- Inicializar Git na raiz (`git init`) com `.gitignore` adequado e commit inicial de baseline.
- Remover `.venv-sfx/` e `assets/tools/` da árvore principal do código (movendo para diretório de ferramentas externo ou isolando fora do escopo de busca).
- Limpar plugins globais irrelevantes no Antigravity para restaurar visibilidade automática das 6 skills de `.agents/skills/`.
- Consolidar regras em 1 fonte raiz + criar `PROJECT_STATE.md`, `ARCHITECTURE.md` e `DECISIONS.md` (marcando claramente: **R6 oficial**, **mapa `Services/World/*` intocável**, **UI 100% código**).
- Alinhar `MASTER_DESIGN_DOCUMENT.md` ao estado atual sem sobrescrever visão de design.

#### FASE 2 — Workflow e Skills (Produtividade com IA)
- Adotar o protocolo completo de [`AI_DEVELOPMENT_WORKFLOW.md`](file:///c:/Users/Administrator/Documents/Catalog%20RNG/AI_DEVELOPMENT_WORKFLOW.md) (Task Brief + 6 etapas + fechamento de sessão).
- Adicionar `rokit.toml`, `stylua.toml`, `selene.toml` e configurar `luau-lsp` + `lune`.
- Criar suíte inicial de testes `lune` para módulos puros (`EconomyConfig`, `LootPoolBuilder`, `SkinRating`, `ProfileSanitizer`).
- Enxugar `docs/skills/` eliminando duplicações com `.agents/skills/` e atualizar contagens/referências R6 nas skills locais.
- Adicionar Blender 5.3 ao `PATH` e ajustar `blender_preview.py` para rig R6.

#### FASE 3 — Qualidade Técnica (Hardening & Desacoplamento)
- Corrigir os bugs críticos de servidor/economia: `ApplyLuckToOutcomes` na Caixa `Special`, `SkillTreeConfig` (`GamePassId = 0`), cache de fallback em `GearVisualService`, lock `inFlight` em `RollService`, rate-limit em `CustomizerService`, teto global de Luck e `ADMIN_USER_IDS`.
- Auditar os 136 itens de `CatalogItems.luau` em R6 via Roblox Studio MCP (`execute_luau`).
- Limpar `Packages/` via `wally.toml` (removendo `init.spec.lua` do build e pacotes não usados).
- Fatiar os monólitos por etapas independentes:
  1. `CombatService.luau` → extrair `CombatBotService` e `CombatDummyService`.
  2. `LocomotionController.luau` → extrair `BoomboxUI`, `CombatSyncClient`, `CameraLockController`, `CombatInputController`.
  3. `VFXPrimitives.luau` e `SkinsView.luau` → dividir por subdomínios coesos.
  4. Remover acoplamento direto de `UI/Views/*` para `Controllers/*`.

#### FASE 4 — Qualidade Artística e Gameplay (Salto de Produto)
- Implementar **Paridade Mobile/Touch** na `BattleHUD`, trava de câmera e navegação de UI, validando no Device Emulator via MCP.
- Executar Piloto R1 e Expansão R2 de VFX (4 camadas brancas `4×4` + `edge_hits_qa.py` + LOD mobile + unificação de `PlayHitSpark` no pool).
- Iniciar substituição gradual das gears de topo (`Mythic+` / `Impossible`) por modelos autorais Blender + PBR `SurfaceAppearance` e animações com Keyframe Markers, passando pelo Preview Gate.
- Elevar retenção e loop social: recompensas PvP anti-farm, Missões Diárias, Inspeção de Skin na Social Plaza e Leaderboards.

#### FASE 5 — Automação e Escalabilidade (Evolução Contínua)
- Scripts `lune` de validação de integridade de catálogo (checar IDs únicos, cores, raridades, perfis de grip correspondentes para 100% das armas entre `WeaponsData`, `GearGripProfiles`, `GearSFXProfiles` e `GearVFX`).
- Script automatizado via `Roblox_Studio` MCP para smoke test de regressão (login/profile, giro nas 3 caixas, equipar skin, entrar na arena, M1/Skill, sair da arena, `0` erros no console).
- Dividir `WeaponsData.luau` por família de arma quando o catálogo continuar crescendo.

---

## 10. Conformidade da Auditoria

- **Arquivos pré-existentes modificados:** `0`.
- **Melhorias executadas automaticamente:** `0`.
- **Documentos criados nesta entrega:** apenas [`CATALOG_RNG_DEVELOPMENT_AUDIT.md`](file:///c:/Users/Administrator/Documents/Catalog%20RNG/CATALOG_RNG_DEVELOPMENT_AUDIT.md) e [`AI_DEVELOPMENT_WORKFLOW.md`](file:///c:/Users/Administrator/Documents/Catalog%20RNG/AI_DEVELOPMENT_WORKFLOW.md).
