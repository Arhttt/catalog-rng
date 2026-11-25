# Auditoria Técnica e Artística — Catalog RNG

> **Escopo desta auditoria:** Retrato factual do código-fonte e pipeline de assets existentes (lidos a partir de `src/ReplicatedStorage/Config/` para frente, conforme `AI_INDEX.md`), **sem modificar arquivos do jogo**.
>
> **Mapa Fora de Escopo (Intocável):** Conforme diretriz fixa do projeto, os módulos construtores de mundo listados na Seção 3 são registrados apenas como "intocáveis" (zero avaliação de qualidade, zero defeitos listados, zero propostas de alteração).

---

## 1. Estrutura de Pastas e Scripts

Projeto Roblox + Luau (`--!strict`) sincronizado via **Rojo** (`default.project.json` → `CatalogRNG.rbxlx`):

- `src/ReplicatedStorage/RemotesRegistry.luau`: criação (Servidor) e descoberta tipada (Cliente) dos 6 grupos de remotes (`Roll`, `Combat`, `Cosmetic`, `Data`, `Zone`, `Admin`).
- `src/ReplicatedStorage/Config/` (**8 módulos — Fonte de verdade**):
  - `Rarities.luau` (8 raridades: `Common` a `Impossible`, cores, pesos base, anúncio).
  - `EconomyConfig.luau` (3 máquinas, recompensas de duplicata em Coins/Diamantes, Pity 500/5.000/50.000, 4 Poções, 3 itens na Loja de Diamantes, matemática `ApplyLuckToOutcomes` / `PickWeighted` / `OddsPercent`).
  - `SkillTreeConfig.luau` (3 ramos: `RollSpeed`, `Luck`, `MultiRoll`).
  - `CatalogItems.luau` (**136** cosméticos em 6 categorias + 12 tons de pele).
  - `WeaponsData.luau` (**29** Gears com archetype, dano, velocidade, poise, cores `AccentColor`/`SecondaryColor`, `Skill1 [E]` e `Skill2 [R]`).
  - `GearGripProfiles.luau` (29 perfis de empunhadura R6: `Hand`, `AnimFamily`, `AttachmentKind`, offsets `RightAdjustC0`/`LeftAdjustC0`, `IgnoreParts`, `CustomOffhandMesh`).
  - `LootPoolBuilder.luau` (montagem e ordenação determinística de pools por máquina).
  - `SkinRating.luau` (cálculo de Overall `F-` a `S+` + bônus de conjunto).
- `src/ReplicatedStorage/Utility/` (**9 módulos + 5 submódulos em `GearVFX/`**):
  - Animação R6: `GearAnimRegistry.luau` (911 linhas), `MixamoSwordM1Anims.luau`, `SwordPackRightAnims.luau`.
  - VFX: `VFXTextures.luau`, `VFXHelper.luau`, `VFXPrimitives.luau` (1.329 linhas), `GearVFXDirector.luau` + `GearVFX/{SwordsVFX, HeavyAndShieldVFX, DaggersAndCoilsVFX, RangedAndStaffsVFX, PotionsVFX}.luau`.
  - Áudio: `SoundManager.luau` + `GearSFXProfiles.luau`.
- `src/ServerScriptService/Services/`: `WorldSetup.luau`, `ProfileDataService.luau`, `ProfileSanitizer.luau`, `ZoneService.luau`, `RollService.luau`, `CustomizerService.luau`, `GearVisualService.luau`, `CombatService.luau` (1.643 linhas), `CombatRagdoll.luau`, `AdminService.luau` + pasta `World/`. *(Nota: `Packages/` e `ProfileService.luau` não foram abertos por restrição de leitura.)*
- `src/StarterPlayer/StarterPlayerScripts/`:
  - `Controllers/`: `ZoneController.luau`, `RollController.luau`, `LocomotionController.luau` (2.120 linhas), `UIController.luau`, `WorldAnimator.luau`, `AdminController.luau`.
  - `UI/` & `UI/Views/`: `LoadingScreen.luau`, `UITheme.luau`, `CardFactory.luau`, `HUDIcons.luau`, `MiniHUDBuilder.luau`, `BattleHUD.luau`, `CrateModels3D.luau`, `PotionModels3D.luau`, `ViewportPreview.luau`, `RollStripBuilder.luau`, `RollAnimator.luau`, `SidebarShell.luau`, `AdminPanelUI.luau` e 7 views (`RollView`, `CollectionViews`, `ForgeView`, `InventoryViews`, `SkillTreeView`, `SkinsView`, `ViewHelpers`).
- `assets/`: estrutura completa Blender-First (`blend/`, `fbx/`, `textures/`, `flipbooks/`, `sfx/`, `previews/`, `scripts/`). Hoje contém `ban_hammer.blend` (modelo), 6 arquivos em `blend/animations/` (`ban_hammer_combo`, `linked_sword_fk_r6`, `linked_sword_m1`, `mixamo_sword_combo_r6`, `r15_locomotion`, `r6_locomotion`, `sword_pack_right_r6`) e previews correspondentes; porém `assets/fbx/*`, `assets/flipbooks/`, `assets/textures/*` e `assets/sfx/exported_ogg/` estão vazios (`.gitkeep` apenas).

---

## 2. Ordem de Bootstrap (`ServerInit` e `ClientInit`)

### Servidor (`src/ServerScriptService/ServerInit.server.luau`)
1. Desativa `StarterPlayer.EnableMouseLockOption = false` e `player.DevEnableMouseLock = false` (a trava de câmera vai para `Ctrl` via `LocomotionController`).
2. `RemotesRegistry.Get()` — cria pasta `ReplicatedStorage.Remotes` e todos os RemoteEvents/RemoteFunctions antes de qualquer listener.
3. `WorldSetup.Init()` — constrói Lobby & Arena se ausentes.
4. Serviços na ordem de dependência: `ProfileDataService.Init()` → `ZoneService.Init()` → `RollService.Init()` → `CustomizerService.Init()` → `CombatService.Init()` → `AdminService.Init()`.

### Cliente (`src/StarterPlayer/StarterPlayerScripts/ClientInit.client.luau`)
1. `LoadingScreen.Show()` — exibida imediatamente antes dos `WaitForChild`.
2. `VFXHelper.InitCameraShaker(camera)` — inicializa `CameraShaker` caso `workspace.CurrentCamera` já exista.
3. Controllers em sequência: `ZoneController.Init()` → `RollController.Init()` → `LocomotionController.Init()` → `UIController.Init()` → `WorldAnimator.Init()` → `AdminController.Init()`.

---

## 3. Mapa (Somente Registro — INTOCÁVEL)

O mundo do jogo é gerado proceduralmente em código e está **aprovado e estritamente fora de escopo (somente leitura)**:
- Orquestração: `WorldSetup.luau` (servidor) e `WorldAnimator.luau` (cliente).
- Módulos em `src/ServerScriptService/Services/World/`: `LobbyBuilder`, `ArenaBuilder`, `SpawnSanctuary`, `BiomesBuilder`, `VoxelVolcano`, `TerrainAndMountains`, `HubStructures`, `VillageStructures`, `CavesAndExtras`, `NatureProps`, `DetailHelpers`, `GachaCrateModels`, `WorldPrimitives` e subpasta `Crates/` (`CosmeticsCrate`, `CrateVFX`, `GearsCrate`, `SpecialCrate`).

---

## 4. Qualidade Atual (Gears/Itens, VFX, Animações e UI)

| Área | Situação Atual Verificada | Lacunas Objetivas |
| --- | --- | --- |
| **Gears e Modelos 3D** | Excelente base estrutural: todas as 29 Gears possuem perfil dedicado em `GearGripProfiles.luau` e sanitização anti-fling rigorosa em `GearVisualService.luau` (`Massless`, remoção de scripts/FakeHandles legados, attachments reais `BladeTip`, `BladeBase`, `MuzzlePoint`, `StaffTip`, `ShieldFace`, offhand `korblox_shield` e fallback geométrico). | Modelos ainda carregam em runtime do Catálogo clássico (`InsertService:LoadAsset`), e apenas `ban_hammer.blend` possui asset autoral em `assets/blend/weapons/`. |
| **VFX** | Arquitetura `O(1)` muito limpa (`GearVFXDirector` → 5 submódulos temáticos + `VFXPrimitives` com `ObjectCache` pré-alocado de 96 slots, timeout máximo de `3.5s` e limpeza com `Trove`). | `VFXTextures.luau` conta com apenas **12 texturas estáticas**; `assets/flipbooks/` está vazio (nenhum flipbook `4×4`/`8×8` nem sistema de 4 camadas brancas desacopladas); ausência de LOD automático para mobile low-end; `VFXHelper.PlayHitSpark` ainda instancia `Part` + `Debris` fora do `ObjectCache`. |
| **Animações R6** | Sistema FK R6 maduro (`GearAnimRegistry.luau`) com conjugação matemática exata `c0Rot:Inverse() * R * c0Rot`, subdivisão de giro > 115° e neutralização do `Animate` nativo para evitar conflito com `AnimationTrack`. | `LocomotionController.luau` atingiu **2.120 linhas**, acumulando entrada, câmera, hitstop, trails, sons e reprodução de animações. |
| **UI** | Identidade visual coesa ("Dark Obsidian" em `UITheme.luau` + `BattleHUD.luau` estilo TSB com barra fantasma de HP e cortinas de cooldown sincronizadas por `GetServerTimeNow()`). | Atalhos centrados em teclado (`E`, `R`, `F`, `Q`, `X`, `Esc`); na `BattleHUD`, apenas Skill 1 e Skill 2 possuem callback de clique; `Block` (`F`), `Dash` (`Q`), `M1` e `M2` não têm interação touch dedicada. |

---

## 5. Sistemas Incompletos, Problemas de Arquitetura e Divergências Doc × Código

### Sistemas Incompletos e Problemas Arquiteturais
1. **Skill Tree bloqueada por GamePassId = 0 (`SkillTreeConfig.luau` L54–56, L85–87):** Os ramos `RollSpeed` e `MultiRoll` estão marcados com `GamePassOnly = true` e `GamePassId = 0`. Em `RollService.luau` (L352–365), como `passId > 0` falha, **nenhum jogador comum consegue evoluir Velocidade ou MultiRoll** em servidor real até os IDs serem configurados (ou a trava revista).
2. **Bug matemático na Caixa Especial (`EconomyConfig.ApplyLuckToOutcomes` L186–207):** O multiplicador `luckMultiplier` multiplica todos os itens com `rank >= 3` (`Rare+`). Contudo, a máquina `Special` possui `MinimumRarity = "Rare"` (`rank >= 3` para 100% do pool). Multiplicar **todos** os pesos pela mesma constante se anula completamente na divisão `Weight / totalWeight` de `PickWeighted` e `OddsPercent` — ou seja, **Sorte Permanente e Poções de Sorte hoje não alteram em nada a distribuição entre `Rare` e `Impossible` dentro da Caixa Especial**.
3. **Tendência a God Scripts:** `LocomotionController.luau` (2.120 linhas) e `CombatService.luau` (1.643 linhas) estão muito extensos; qualquer manutenção futura pede fatiamento gradual em módulos menores.
4. **Inconsistência do `CameraShaker`:** `catalog-rng-gear-creation` (L73) e `catalog-rng-anime-vfx-skills` (L75) determinam que `CameraShaker` permanece desligado (usando apenas `VFXHelper.PunchFOV`), mas `ClientInit.client.luau` (L24) ainda chama `VFXHelper.InitCameraShaker(camera)` e `VFXHelper.PlayParryEffect` (L68) ainda chama `VFXHelper.Shake("Bump")`.

### Divergências Documentação vs. Código
- **Rig R15 vs. R6:** O código de combate, grips e locomoção é **100% R6**, porém continuam citando R15:
  - `docs/MASTER_DESIGN_DOCUMENT.md` (L18 e L252: *"Sistema de Combate Tático (R15)"*).
  - `ROBLOX_AI_RULES.md` (L47–48: cita boneco R15 e Layered Clothing R15).
  - `src/ReplicatedStorage/Config/WeaponsData.luau` (comentário L4: *"animações R15"*).
  - `assets/README.md` (L18, L24, L33, L51) e `assets/scripts/blender_preview.py` (L3: cita boneco R15).
- **Contagens defasadas em comentários:** `CatalogItems.luau` (L3 comenta `61` cosméticos, o real hoje são **`136`**); `WeaponsData.luau` (L3 comenta `26` gears) e `catalog-rng-animation-upgrade` (cita `28`), enquanto o real hoje são **`29`** Gears; `ProfileSanitizer.luau` (L69 comenta `5 compartimentos`, mas o código já sanitiza **`6`**).

---

## 6. O Que Deve Ser Preservado Intacto

1. **Mapa completo:** `Services/World/*`, `WorldSetup.luau`, `WorldAnimator.luau`.
2. **RNG e Pity:** `RollService.luau`, `LootPoolBuilder.luau`, thresholds `500/5000/50000`.
3. **Economia, Inventário e Persistência:** `ProfileDataService.luau`, `ProfileSanitizer.luau`, loja de Diamantes e Forja (`CraftImpossible`).
4. **Customizador e Avaliação de Skin:** `CustomizerService.luau`, `SkinRating.luau` (`F-` até `S+`).
5. **Combate, Ragdoll e Gears:** `CombatService.luau`, `CombatRagdoll.luau`, `GearVisualService.luau`, `GearGripProfiles.luau`, `GearAnimRegistry.luau`.
6. **Zonas e Segurança:** `ZoneService.luau` (`RollZone` vs `BattleZone`), `AdminService.luau`, validação Zero Trust.
7. **Áudio Gacha & UI Base:** `RollTick` (`12221976`), `RollSuccess`, `LegendaryChime`, `UITheme.luau` e estrutura das views existentes.

---

## 7. Verificação dos Riscos Conhecidos

| Risco Conhecido | Evidência Encontrada no Código | Severidade | Mitigação Recomendada (Sem Tocar no Mapa) |
| --- | --- | :---: | --- |
| **1. Validade de itens do Catálogo em R6** | `CatalogItems.luau` possui **18 itens** com `AssetId > 10.000.000.000` (UGC moderno com chance de incluir `Layered Clothing`/R15 ou remoção do catálogo). Em `CustomizerService.luau` L202, `pcall(function() humanoid:ApplyDescription(desc) end)` **ignora erro silenciosamente**; na L226, falha em `LoadCharacterWithHumanoidDescription` cai em `LoadCharacter()` nu sem aviso. | **ALTA** | Auditoria automatizada no Studio verificando cada `AssetId` em rig R6; log/tratamento quando `ApplyDescription` falhar e remoção de itens incompatíveis do pool. |
| **2. Carregamento de Gears no servidor real** | Em `GearVisualService.luau` L207–273 e L354, se `InsertService:LoadAsset(weapon.AssetModelId)` falhar temporariamente na primeira equipagem (rate limit/HTTP timeout no servidor real), o método cria `buildFallbackModel` e **grava o fallback em `templateCache[weapon.Id]`** permanentemente até o servidor reiniciar. | **ALTA** | Cachear em `templateCache` **apenas** quando `LoadAsset` tiver sucesso (ou usar retry/TTL curto para fallback), mantendo fallback fora do cache definitivo. |
| **3. Concorrência MultiRoll / Auto-Roll** | `RollController.luau` protege com `isRequesting`, e `UIController.luau` usa `autoRollToken` com loop `while`; no servidor, `RollService.luau` checa apenas `now - lastRollClock < cooldown` (L101), **sem lock de requisição em andamento por jogador (`inFlightRoll[player]`)** e `lastRollClock` é atualizado antes da execução sem proteção contra chamadas paralelas em latência alta. | **MÉDIA** | Adicionar guard `inFlight[player]` com `pcall`/liberação no `finally` do `RollService` para impedir concorrência simultânea na mesma sessão. |
| **4. Teto de Luck (`LuckMultiplier`)** | `ProfileDataService.GetEffectiveLuck` (L323–335) soma `inv.LuckMultiplier + SkillTree` e multiplica por poção ativa (`×25` na `DivineLuck` = até **`225×`** sem admin) e **não impõe teto global** (`AdminService.SetLuck` permite até `100.000×` e persiste no profile se não houver limite). Soma-se o bug de anulação na Caixa `Special`. | **MÉDIA** | Definir `MAX_EFFECTIVE_LUCK` em `EconomyConfig.luau` e corrigir `ApplyLuckToOutcomes` para escalonar pesos proporcionalmente à raridade (ex.: exponencial/log por tier em `Special`). |
| **5. Controles só para teclado (Mobile)** | Grep em todo `src/StarterPlayer/` confirmou **0 referências** a `TouchEnabled` ou `ContextActionService`. Botões de teclado dominam (`LocomotionController`: `A/D/E/F/LeftAlt/LeftControl/LeftShift/Q/R/S/Space`; `SidebarShell`: `Q/E/X/Esc/Backspace`). Na `BattleHUD`, `F` e `Q` não têm clique e não há botões touch para `M1`, `M2` ou trava de câmera. | **ALTA** | Expor botões touch adaptativos (`UserInputService.TouchEnabled`) na `BattleHUD` para `M1`, `M2`, `Block`, `Dash` e `Camera Lock`, além de botões visíveis de navegação mobile nos menus. |
| **6. Performance de VFX** | `VFXPrimitives.luau` já usa `ObjectCache` (96 slots) e `MAX_PARTICLES_PER_BURST = 36`, mas **não tem LOD mobile** (`TouchEnabled`/`SavedQualityLevel`); `VFXHelper.PlayHitSpark` (L105–134) cria `Part` + `ParticleEmitter` + `Debris` sem pool; `SpawnAnimeSlash` cria `Part` nova a cada ataque em vez de reutilizar pool. | **MÉDIA** | Introduzir detector de LOD mobile reduzindo camadas/partículas em ~50%, migrar `PlayHitSpark` para `VFXPrimitives.EmitPooled` e reutilizar pool nos slashes. |
| **7. Mundo gerado por código (Observação de orçamento apenas)** | Por ser construído em runtime no servidor (`WorldSetup.Init()`), as partes fixas do mapa consomem orçamento base de instâncias/draw-calls na memória do cliente mobile. *(Observação apenas informativa — o mapa permanece 100% intocado.)* | **BAIXA / RESTRIÇÃO FIXA** | Não otimizar via edição de mapa; compensar mantendo VFX, UI e Gears novos com orçamento enxuto (`<= 1.500` tris VFX, `<= 4.000` tris Gears, LOD mobile ativo). |
