# Roadmap de Evolução — Catalog RNG

> **Regra de Escopo Absoluta:** Nenhuma etapa deste roadmap modifica `Services/World/*`, `WorldSetup.luau` ou `WorldAnimator.luau`. O mapa atual é referência visual fixa (**tons claros, verde-azulado, madeira** + cores de `Rarities.luau`) e permanece **100% intocável**.
>
> Este documento combina as técnicas aplicáveis do vídeo estudado ([`VIDEO_WORKFLOW_ANALYSIS.md`](./VIDEO_WORKFLOW_ANALYSIS.md)) com a resolução dos riscos e lacunas levantados em [`PROJECT_AUDIT.md`](./PROJECT_AUDIT.md), em etapas pequenas, independentes e verificáveis.

---

## 1. Mapeamento das Técnicas do Vídeo Aplicáveis ao Catalog RNG

### Técnica A — Desenho Procedural em Código / PhotoCraft MCP (Sem Gerador Flat)
1. **Onde aplicar no jogo:** `assets/scripts/` (geração offline de texturas) e `assets/flipbooks/` → registradas em `src/ReplicatedStorage/Utility/VFXTextures.luau`. *(Nunca no mapa.)*
2. **Problema que resolve:** Hoje `VFXTextures.luau` usa apenas 12 texturas estáticas e `assets/flipbooks/` está vazio; geradores flat produzem imagens estáticas difíceis de animar e recolorir.
3. **Resultado esperado:** Sprite sheets limpos, vetoriais, com silhueta anime nítida (cabeça espessa, cauda afilada, rasgos tangenciais) gerados em série com consistência de traço.
4. **Ferramentas necessárias e por quê:** [`storytold/photocraft`](https://github.com/storytold/photocraft) (MCP open-source) ou script Python + `Pillow` (determinismo via semente + integração direta com `pack_flipbook.py` já presente no repo).
5. **Skill guia:** [`catalog-rng-vfx-upgrade`](../../.agents/skills/catalog-rng-vfx-upgrade/SKILL.md).
6. **Dificuldade e risco:** Baixa / Risco mínimo (assets produzidos offline em `assets/` antes de entrar no runtime).
7. **Como validar:** Preview gerado em `assets/previews/vfx/<nome>/`, arquivo `asset_provenance_qa.json` preenchido e inspeção humana contra a rubrica anti-defeitos.

### Técnica B — 4 Camadas Brancas Desacopladas (`Rim`, `Body`, `Hot Core`, `Glow`) + Flipbook `4×4`
1. **Onde aplicar no jogo:** `src/ReplicatedStorage/Utility/VFXTextures.luau`, `VFXPrimitives.luau` e handlers em `GearVFX/{SwordsVFX, HeavyAndShieldVFX, DaggersAndCoilsVFX, RangedAndStaffsVFX, PotionsVFX}.luau`, alimentando M1/Skills e cutscenes em `UI/RollAnimator.luau`.
2. **Problema que resolve:** Recolorir efeitos por arma/raridade sem subir 29×3 texturas diferentes ao Roblox; substituir arcos estáticos por ataques que nascem, atingem clímax e se fragmentam em 16 frames sem *flat ends*.
3. **Resultado esperado:** 1 único conjunto de 4 folhas `4×4` brancas alimentando múltiplas espadas, habilidades elementais e revelações `Mythic`/`Godly`/`Impossible` usando `WeaponsData.AccentColor`/`SecondaryColor` e `Rarities`.
4. **Ferramentas necessárias e por quê:** Python/`Pillow` + `ImageMagick` (*alpha-bleed*) + `assets/scripts/pack_flipbook.py` (`Grid4x4`, `1024×1024`) + `ObjectCache`/`Trove` em Luau.
5. **Skill guia:** [`catalog-rng-vfx-upgrade`](../../.agents/skills/catalog-rng-vfx-upgrade/SKILL.md) (produção) + [`catalog-rng-anime-vfx-skills`](../../.agents/skills/catalog-rng-anime-vfx-skills/SKILL.md) (runtime + LOD mobile).
6. **Dificuldade e risco:** Média / Risco baixo-médio (requer LOD mobile para evitar overdraw de 4 emissores simultâneos).
7. **Como validar:** `rojo build -o CatalogRNG.rbxlx` (exit 0), `stylua --check`, stress test via MCP (`0` órfãos em `CatalogRNG_ActiveVFX` após 4.5s) e `screen_capture` no Studio validando leitura sobre piso claro/verde-azulado em desktop e viewport mobile.

### Técnica C — Travas Programáticas de QA (`edge_hits >= 4px`, Regra Anti-Sangue no Vermelho, Revisão Anti-N64)
1. **Onde aplicar no jogo:** Todo pipeline de entrada de novos VFX, Gears, ícones e UI em `assets/previews/` antes de atualizar `VFXTextures.luau`, `WeaponsData.luau` ou `HUDIcons.luau`.
2. **Problema que resolve:** Evita caixas quadradas visíveis ao redor de explosões/fogo no jogo, previne sangramento entre células de flipbook, impede moderação `403` do Roblox por partículas vermelhas ("sangue") em armas como `firebrand`/`crimson_staff` e elimina assets amadores ("Nintendo 64" / "banana simétrica").
3. **Resultado esperado:** Aprovação determinística e auditável de todo novo asset antes do upload ao Studio.
4. **Ferramentas necessárias e por quê:** `.agents/skills/catalog-rng-vfx-upgrade/templates/edge_hits_qa.py` + `asset_provenance_qa.json` + `blender_preview.py` (já existente).
5. **Skill guia:** [`catalog-rng-quality-review`](../../.agents/skills/catalog-rng-quality-review/SKILL.md).
6. **Dificuldade e risco:** Baixa / Zero risco para o runtime.
7. **Como validar:** `edge_hits_qa.py` retorna `edge hits: none` (`exit 0`), `asset_provenance_qa.json` com `approved_by_human = true`, e Preview Gate validado visualmente.

---

## 2. Plano de Execução em Etapas Pequenas, Independentes e Verificáveis

> **Priorização:** Primeiro o que traz maior salto de qualidade visual percebida (VFX 4-camadas + flipbooks) seguido de hardening crítico de servidor real (R6 / LoadAsset / Luck) e paridade mobile.

### Etapa R1 ✅ Concluída — Piloto 4-Camadas `4×4` + QA `edge_hits` + LOD Mobile em `SwordsVFX`
- **Objetivo:** Implantar a fundação completa do workflow do vídeo (4 camadas brancas `4×4` + `edge_hits_qa.py` + Preview Gate + runtime com LOD mobile) em um piloto controlado de espadas.
- **Dentro do escopo (arquivos tocados):**
  - Novos assets gerados + validados em `assets/flipbooks/` e `assets/previews/vfx/anime_slash_4layer/`.
  - `src/ReplicatedStorage/Utility/VFXTextures.luau` (novas 4 entradas `SlashGlow4x4`, `SlashRim4x4`, `SlashBody4x4`, `SlashCore4x4`).
  - `src/ReplicatedStorage/Utility/VFXPrimitives.luau` (helper `SpawnFourLayerFlipbook` usando `ObjectCache` + `Trove` + detector LOD mobile).
  - `src/ReplicatedStorage/Utility/GearVFX/SwordsVFX.luau` (piloto em 3 espadas: `classic_sword`, `illumina`, `azure_periastron`).
- **Fora do escopo:** Mapa inteiro (`Services/World/*`, `WorldSetup`, `WorldAnimator`), combate no servidor (`CombatService`), economia/RNG, outras famílias de armas além das 3 espadas piloto.
- **Skill guia:** `catalog-rng-vfx-upgrade` → `catalog-rng-quality-review` → `catalog-rng-anime-vfx-skills`.
- **Dificuldade / Risco:** Média / Baixo risco (aditivo e isolado em função nova).
- **Critérios de validação:** `edge_hits_qa.py` `exit 0` (`edge hits: none`), Preview Gate aprovado pelo usuário, `rojo build` `exit 0`, `stylua --check`, `0` erros no Console Output e `0` órfãos em `CatalogRNG_ActiveVFX`.

### Etapa R2 ✅ Concluída — Expansão de Flipbooks `4×4` (Impacto, Fumaça/Fogo Seguro, Auras & Cutscenes `Mythic+`)
- **Objetivo:** Substituir anéis/faíscas estáticos e unificar `VFXHelper.PlayHitSpark` no pool para eliminar alocação por hit, aplicando a Regra do Vermelho (`Glow`/`Flame`/`Smoke` apenas) nas armas de fogo/carmesim e na revelação `Mythic+`.
- **Dentro do escopo:** `assets/flipbooks/` (Impact Ring anti-N64, Fire/Smoke seguro), `VFXTextures.luau`, `VFXHelper.luau` (migrar `PlayHitSpark` para `EmitPooled` e alinhar uso de `CameraShaker`), `GearVFX/{HeavyAndShieldVFX, RangedAndStaffsVFX, DaggersAndCoilsVFX, PotionsVFX}.luau`, `UI/RollAnimator.luau`.
- **Fora do escopo:** Mapa (`Services/World/*`, `WorldSetup`, `WorldAnimator`), regras de dano/hitboxes, sons Gacha (`RollTick`, `RollSuccess`, `LegendaryChime`).
- **Skill guia:** `catalog-rng-vfx-upgrade` + `catalog-rng-quality-review` + `catalog-rng-anime-vfx-skills`.
- **Dificuldade / Risco:** Média / Risco médio (requer regressão visual em todas as 29 Gears).
- **Critérios de validação:** Preview Gate para cada novo sheet + script de teste automático rodando M1/`[E]`/`[R]` nas 29 Gears com `screen_capture` e `0` leaks em `CatalogRNG_ActiveVFX`.

### Etapa R3 ✅ Concluída — Hardening de Produção em Servidor Real (Catálogo R6 & Cache de `GearVisualService`)
- **Objetivo:** Eliminar os dois maiores riscos silenciosos de servidor real: cache permanente de modelo fallback em `GearVisualService.luau` e validação/log dos 136 itens de `CatalogItems.luau` em R6 (incluindo os 18 UGC `AssetId > 10B`).
- **Dentro do escopo:** `GearVisualService.luau` (não gravar fallback temporário em `templateCache` quando `InsertService:LoadAsset` falhar), `CustomizerService.luau` (logging e tratamento seguro quando `ApplyDescription` falhar) e script de auditoria no Studio para validar todos os 136 AssetIds em rig **R6**.
- **Fora do escopo:** Mapa, preços/pesos de economia, `ProfileService.luau`, UI.
- **Skill guia:** `catalog-rng-gear-creation` + `catalog-rng-quality-review`.
- **Dificuldade / Risco:** Baixa-Média / Risco baixo.
- **Critérios de validação:** Simulação de falha de `LoadAsset` garantindo recuperação na tentativa seguinte + relatório `136/136` itens validados em R6 (ou substituição dos inválidos após aprovação).

### Etapa R4 ✅ Concluída — Correção de Matemática de Luck (`Special` + Teto) & Concorrência de Roll / Skill Tree
- **Objetivo:** Corrigir o bug onde Poções/Luck são neutralizados na Caixa `Special` (`MinimumRarity = "Rare"`), estabelecer teto seguro de Luck, adicionar lock `inFlight[player]` no `RollService` e definir política dos `GamePassId` da `SkillTreeConfig`.
- **Dentro do escopo:** `EconomyConfig.luau`, `ProfileDataService.luau`, `RollService.luau`, `SkillTreeConfig.luau`.
- **Fora do escopo:** Mapa, sistema de combate, VFX, áudio.
- **Dificuldade / Risco:** Média / Risco médio (mexe com probabilidades centrais do jogo — requer simulação estatística).
- **Critérios de validação:** Simulação Monte Carlo confirmando aumento progressivo da chance de `Mythic+` na Caixa `Special` conforme Luck sobe + teste de concorrência em spam de MultiRoll/AutoRoll.

### Etapa R5 ✅ Concluída — Paridade Mobile/Touch em Combate e Navegação de UI
- **Objetivo:** Tornar o jogo 100% jogável em celulares/tablets (`TouchEnabled`) mantendo a experiência desktop intacta.
- **Dentro do escopo:** `BattleHUD.luau` (botões touch para `M1`, `M2`, `Block [F]`, `Dash [Q]`, trava de câmera), `LocomotionController.luau`, `SidebarShell.luau` / `RollAnimator.luau`.
- **Fora do escopo:** Mapa, rebalanceamento de dano/stamina, alteração visual da versão desktop além do necessário para detecção `TouchEnabled`.
- **Skill guia:** `catalog-rng-quality-review` + `docs/skills/ui/responsive-layout.md`.
- **Dificuldade / Risco:** Média / Risco médio (usabilidade de UI em telas pequenas).
- **Critérios de validação:** Teste no Device Emulator do Roblox Studio (Phone / Tablet) validando área útil, zero sobreposição com thumbstick e execução de combo + skill + bloqueio/dash sem teclado.

### Etapa R6 ✅ Concluída — Padronização Documental & Higiene R6 / Modularização
- **Objetivo:** Alinhar `MASTER_DESIGN_DOCUMENT.md`, `ROBLOX_AI_RULES.md`, `assets/README.md`, `blender_preview.py` e comentários de `WeaponsData`/`CatalogItems` com a realidade **R6** e contagens reais (`136` cosméticos, `29` gears), além de fatiar `LocomotionController.luau` se necessário.
- **Dentro do escopo:** Docs citados + `assets/scripts/blender_preview.py` (escala R6).
- **Fora do escopo:** Mapa (`Services/World/*`, `WorldSetup`, `WorldAnimator`), regras de economia/combate.
- **Critérios de validação:** Busca no repositório confirmando remoção de referências conflitantes a R15 em combate/preview e `rojo build` `exit 0`.

---

## 3. Notas Sobre Itens Dependentes de Decisão Sobre o Mapa

- O vídeo mostra a aplicação do mesmo workflow procedural em efeitos fixos de cenário/ambiente. Por decisão explícita de escopo, **o mapa atual (`Services/World/*`, `WorldSetup`, `WorldAnimator`) está aprovado e intocável**: qualquer efeito ambiental novo sobre o lobby, vulcão, vilas, cavernas ou arquitetura da arena fica **descartado/fora deste roadmap** (*depende de decisão futura explícita do dono do projeto sobre o mapa*).

---

## 4. Atualização Aplicada ao `AI_INDEX.md` (Concluída na Etapa R6)

O arquivo [`AI_INDEX.md`](../../AI_INDEX.md) foi atualizado na **Etapa R6** com a documentação em `docs/workflow/`:

```markdown
### Documentação de Workflow & Auditoria (`docs/workflow/`)
- `docs/workflow/VIDEO_WORKFLOW_ANALYSIS.md` — Engenharia reversa do workflow procedural (PhotoCraft MCP + 4 camadas brancas + flipbook 4×4 + QA) aplicado ao Catalog RNG
- `docs/workflow/PROJECT_AUDIT.md` — Auditoria técnica e de riscos do projeto (Config, Bootstrap, VFX, R6, Servidor Real, Mobile; mapa apenas registrado como intocável)
- `docs/workflow/CATALOG_RNG_ROADMAP.md` — Roadmap R1–R6 concluído em etapas independentes (sem alterações no mapa)
- `docs/workflow/CATALOG_R6_AUDIT_REPORT.md` — Relatório completo da auditoria dos 136 itens de `CatalogItems.luau` em rig R6 (incluindo os 18 UGC `> 10B`)
- `docs/workflow/references/photocraft-mcp-and-layer-spec.md` — Especificação de camadas brancas, flipbook 4×4 e regra `edge_hits >= 4px` / vermelho
- `docs/workflow/prompts/video-prompts-and-adaptations.md` — Prompts literais do estudo e templates adaptados para o Catalog RNG
```
