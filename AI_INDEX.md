# Catalog RNG — Mapa de Arquivos de Referência para IAs

## LEIA NESTA ORDEM:
1. `docs/MASTER_DESIGN_DOCUMENT.md`  ← fonte de verdade do jogo
2. `docs/skills/`                     ← skills obrigatórias (`blender/`, `audio/`, `combat/`, `characters/`, `economy/`, `ui/`)
3. `docs/GITHUB_RESOURCES_ANIM_VFX_SFX.md` ← mapa verificado de repos GitHub (Animação, VFX, SFX & Game Feel)
4. `.agents/skills/`                  ← Agent Skills executáveis (`catalog-rng-gear-creation`, `catalog-rng-anime-vfx-skills`, `catalog-rng-animation-upgrade`, `catalog-rng-vfx-upgrade`, `catalog-rng-sfx-upgrade`)
5. `ROBLOX_AI_RULES.md` & `CLAUDE.md` ← regras de Luau moderno, pipeline Blender/SFX e economia de tokens
6. `assets/README.md`                 ← estrutura de `.blend`, `.fbx`, PBR, flipbooks, `.ogg` e `previews/`
7. `src/ReplicatedStorage/Config/`    ← tipos e tabelas de dados (rápido e leve)

## NÃO LEIA (pesado, terceiros):
- `src/ReplicatedStorage/Packages/**`
- `src/ServerScriptService/Libs/ProfileService.luau`

## SKILLS ATUAIS (`docs/skills/` & `.agents/skills/`):
- **Blender & Visual Moderno:** `blender/blender-modeling.md`, `blender/blender-animation.md`, `blender/blender-vfx.md`, `blender/blender-preview.md`
- **Áudio / SFX:** `audio/audio-sfx.md`
- **Combate & Personagem:** `combat/gears-vfx-and-animations.md`, `characters/lifecycle-and-animation.md`
- **Economia & UI:** `economy/formulas.md`, `economy/server-patterns.md`, `ui/responsive-layout.md`
- **Agent Skills Padrão & Upgrade (`.agents/skills/`):**
  - `catalog-rng-gear-creation` — padrão modular (7 pontos), calibração R6 (`GearGripProfiles`/`GearVisualService`), animações FK (`GearAnimRegistry`/`LocomotionController`) e SFX em camadas
  - `catalog-rng-anime-vfx-skills` — arquitetura `O(1)` (`GearVFXDirector` + `GearVFX/*`), primitivas anime (`VFXPrimitives`), escalonamento por raridade, Impact Frames e aura passiva
  - `catalog-rng-animation-upgrade` — mocap/retargeting/Wiggle 2 + Markers/Hitstop/`ShapecastHitbox`/`spr`/cutscenes RNG
  - `catalog-rng-vfx-upgrade` — Effekseer/Material Maker/ImageMagick alpha-bleed + `ObjectCache`/`Lightning-Beams`/Impact Frames
  - `catalog-rng-sfx-upgrade` — TangoFlux/Stable Audio Open/MMAudio/Surge XT + `pedalboard`/`ffmpeg-normalize` `.ogg` + `SoundGroup` ducking/pooling

## ESTRUTURA MODULAR ATUAL (`src/`):
- **Config (`ReplicatedStorage/Config/`)**
  - `Rarities.luau`, `CatalogItems.luau`, `WeaponsData.luau`, `GearGripProfiles.luau`, `EconomyConfig.luau`, `SkillTreeConfig.luau`, `LootPoolBuilder.luau`, `SkinRating.luau`
- **Rede & Util (`ReplicatedStorage/`)**
  - `RemotesRegistry.luau`, `Utility/VFXHelper.luau`, `Utility/VFXTextures.luau`, `Utility/VFXPrimitives.luau`, `Utility/GearVFXDirector.luau`, `Utility/GearVFX/*`, `Utility/GearAnimRegistry.luau`, `Utility/GearSFXProfiles.luau`, `Utility/SoundManager.luau`
- **Servidor (`ServerScriptService/Services/`)**
  - `ProfileSanitizer.luau`, `ProfileDataService.luau`, `ZoneService.luau`, `RollService.luau`, `CustomizerService.luau`, `GearVisualService.luau`, `CombatRagdoll.luau`, `CombatService.luau`, `AdminService.luau`, `WorldSetup.luau`
  - `World/`: `WorldPrimitives.luau`, `DetailHelpers.luau`, `NatureProps.luau`, `VoxelVolcano.luau`, `SpawnSanctuary.luau`, `GachaCrateModels.luau`, `Crates/*`, `TerrainAndMountains.luau`, `HubStructures.luau`, `VillageStructures.luau`, `BiomesBuilder.luau`, `CavesAndExtras.luau`, `ArenaBuilder.luau`, `LobbyBuilder.luau`
- **Cliente (`StarterPlayerScripts/`)**
  - `Controllers/`: `ZoneController`, `RollController`, `LocomotionController`, `UIController`, `WorldAnimator`, `AdminController`
  - `UI/`: `UITheme`, `HUDIcons`, `ViewportPreview`, `CardFactory`, `MiniHUDBuilder`, `SidebarShell`, `BattleHUDBuilder`, `RollStripBuilder`, `RollAnimator`
  - `UI/Views/`: `ViewHelpers`, `RollView`, `InventoryViews`, `SkinsView`, `CollectionViews`, `SkillTreeView`, `ForgeView`
