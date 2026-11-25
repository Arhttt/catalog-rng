# ARCHITECTURE — CATALOG RNG

> **Mapa técnico real** do código-fonte em `src/`. Para regras de trabalho e estilo, veja [`CLAUDE.md`](CLAUDE.md) e [`AI_DEVELOPMENT_WORKFLOW.md`](AI_DEVELOPMENT_WORKFLOW.md).

---

## 1. Fluxo de Bootstrap

### Servidor (`src/ServerScriptService/ServerInit.server.luau`)
1. Desativa `EnableMouseLockOption` / `DevEnableMouseLock` (trava de câmera controlada via `LocomotionController`).
2. `RemotesRegistry.Get()` — cria `ReplicatedStorage.Remotes` e todos os `RemoteEvent`/`RemoteFunction` tipados.
3. `WorldSetup.Init()` — constrói Lobby & Arena se ausentes *(módulos em `Services/World/*` são intocáveis)*.
4. Inicializa serviços na ordem de dependência:
   `ProfileDataService` → `ZoneService` → `RollService` → `CustomizerService` → `CombatService` → `AdminService`.

### Cliente (`src/StarterPlayer/StarterPlayerScripts/ClientInit.client.luau`)
1. `LoadingScreen.Show()`
2. `VFXHelper.InitCameraShaker(camera)`
3. Inicializa controllers em sequência:
   `ZoneController` → `RollController` → `LocomotionController` → `UIController` → `WorldAnimator` → `AdminController`.

---

## 2. Camadas e Responsabilidades (`src/`)

| Camada | Caminho | Responsabilidade | Regra de Dependência |
|---|---|---|---|
| **Config** | `ReplicatedStorage/Config/` | Tabelas compartilhadas e matemática pura (`Rarities`, `EconomyConfig`, `SkillTreeConfig`, `CatalogItems`, `WeaponsData`, `GearGripProfiles`, `LootPoolBuilder`, `SkinRating`). | Sem dependência de `Services` ou `UI`. |
| **Remotes** | `ReplicatedStorage/RemotesRegistry.luau` | Esquema único de `RemoteEvent` e `RemoteFunction` (`Roll`, `Combat`, `Cosmetic`, `Data`, `Zone`, `Admin`). | Único ponto de criação/descoberta de remotes. |
| **Utility** | `ReplicatedStorage/Utility/` | VFX (`VFXTextures`, `VFXHelper`, `VFXPrimitives`, `GearVFXDirector`, `GearVFX/*`), Animação FK R6 (`GearAnimRegistry`, `MixamoSwordM1Anims`, `SwordPackRightAnims`) e Áudio (`SoundManager`, `GearSFXProfiles`). | Pode ler `Config/` e `Packages/`. Nunca depende de `ServerScriptService`. |
| **Packages** | `ReplicatedStorage/Packages/` | Bibliotecas externas (`Trove`, `ObjectCache`, `spr`, `CameraShaker`, `LightningBeams`, etc.). | **Não ler nem editar** em tarefas normais. |
| **Server Services** | `ServerScriptService/Services/` | Autoridade Zero Trust: persistência (`ProfileDataService` + `ProfileSanitizer`), RNG (`RollService`), Zonas (`ZoneService`), Skins (`CustomizerService`), Gears R6 (`GearVisualService`), Combate (`CombatService`, `CombatBotService`, `CombatRagdoll`), Admin (`AdminService`). | Nunca confia em valores numéricos/dano enviados pelo cliente. |
| **Client Controllers** | `StarterPlayerScripts/Controllers/` | Input, câmera, movimento FK R6 (`LocomotionController`), orquestração de UI (`UIController`), integração de remotes (`RollController`, `ZoneController`, `AdminController`), ambiente (`WorldAnimator`). | Envia apenas **intenções** ao servidor. |
| **Client UI & Views** | `StarterPlayerScripts/UI/` | Construção programática de HUD e telas (`UITheme`, `SidebarShell`, `BattleHUD`, `MiniHUDBuilder`, `RollAnimator`, `BoomboxUI`, `Views/*`). | Idealmente recebe callbacks via `ViewContext` sem importar `Services`. |

---

## 3. Fronteira de Segurança (Zero Trust)

- **RNG (`RollService`):** Cliente chama `RollRequest(machineId)`. Servidor valida lock `inFlight`, cooldown, saldo, aplica sorte (limitada por `MAX_EFFECTIVE_LUCK`), checa Pity, salva no `ProfileService` e retorna resultado.
- **Combate (`CombatService`):** Cliente envia intenção (`M1`, `M2`, `Skill1`, `Skill2`, `Block`, `Dash`). Servidor valida vida, zona (`BattleZone`), estamina, stun, cooldown e calcula hitbox/dano.
- **Cosméticos (`CustomizerService`):** Cliente solicita salvar/aplicar skin ou equipar gear; servidor valida posse, aplica rate-limit e executa `ApplyDescription`.
- **Admin (`AdminService`):** Valida `CreatorId` ou `ADMIN_USER_IDS` no servidor antes de executar qualquer comando.
