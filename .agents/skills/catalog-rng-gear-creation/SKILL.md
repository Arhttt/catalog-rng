---
name: catalog-rng-gear-creation
description: >-
  Use this skill when creating a new Gear/Weapon, adding it to WeaponsData.luau,
  calibrating R6 grips and real attachments (GearGripProfiles.luau,
  GearVisualService.luau), authoring or fixing R6 FK locomotion/combat/skill
  animations (GearAnimRegistry.luau, LocomotionController.luau), wiring
  server-authoritative combat/skill sync (CombatService.luau), or adding
  layered weapon SFX (GearSFXProfiles.luau) in Catalog RNG. Pair with
  catalog-rng-anime-vfx-skills for M1/M2/Skill VFX and passive auras. Do NOT
  use to modify Roll/Gacha SFX (RollTick, RollSuccess, LegendaryChime) unless
  explicitly requested.
---

# Catalog RNG — Padrão Modular de Criação de Gears, Grips, Animações R6 & SFX

> **Complementaridade (não duplique):**
> - Regras base de Luau `--!strict` e Zero Trust: [`CLAUDE.md`](../../../CLAUDE.md)
> - VFX Anime M1/M2, Skills `[E]`/`[R]` e Aura Passiva: [`catalog-rng-anime-vfx-skills`](../catalog-rng-anime-vfx-skills/SKILL.md)
> - Ferramentas externas (Blender/Mocap/Effekseer/DSP): [`catalog-rng-animation-upgrade`](../catalog-rng-animation-upgrade/SKILL.md), [`catalog-rng-vfx-upgrade`](../catalog-rng-vfx-upgrade/SKILL.md), [`catalog-rng-sfx-upgrade`](../catalog-rng-sfx-upgrade/SKILL.md)
> - Ciclo de vida de personagem/respawn: [`lifecycle-and-animation.md`](../../../docs/skills/characters/lifecycle-and-animation.md)

---

## 1. Checklist Modular Obrigatório (7 Pontos · Zero God Scripts)

Ao adicionar ou refatorar qualquer Gear, **nunca** adicione blocos `if weaponId == ...` inline dentro de [`LocomotionController.luau`](../../../src/StarterPlayer/StarterPlayerScripts/Controllers/LocomotionController.luau) ou [`GearVFXDirector.luau`](../../../src/ReplicatedStorage/Utility/GearVFXDirector.luau). Distribua sempre nos módulos corretos:

| Ordem | Arquivo | Responsabilidade Exata |
| :---: | --- | --- |
| 1 | [`src/ReplicatedStorage/Config/WeaponsData.luau`](../../../src/ReplicatedStorage/Config/WeaponsData.luau) | Metadados (`Id`, `DisplayName`, `Rarity`, `Archetype`, `AttackMode`, `AssetModelId`, `SwingSpeed`, `Range`, `Skill1 [E]`, `Skill2 [R]`) |
| 2 | [`src/ReplicatedStorage/Config/GearGripProfiles.luau`](../../../src/ReplicatedStorage/Config/GearGripProfiles.luau) | `Hand`, `AnimFamily`, `AttachmentKind`, `RightAdjustC0`/`LeftAdjustC0`, `IgnoreParts`, `CustomOffhandMesh`, `UseTrail` |
| 3 | [`src/ServerScriptService/Services/GearVisualService.luau`](../../../src/ServerScriptService/Services/GearVisualService.luau) | Apenas se precisar de nova regra de montagem/hand ou attachment especial fora dos 8 `AttachmentKind` existentes |
| 4 | [`src/ReplicatedStorage/Utility/GearAnimRegistry.luau`](../../../src/ReplicatedStorage/Utility/GearAnimRegistry.luau) | Posturas FK R6 da `AnimFamily` + overrides exclusivos `weaponId + slot` em `EvalSkill` |
| 5 | [`src/ReplicatedStorage/Utility/GearVFX/`](../../../src/ReplicatedStorage/Utility/GearVFX/) + [`VFXPrimitives.luau`](../../../src/ReplicatedStorage/Utility/VFXPrimitives.luau) | Handler `PlayAttack`, `PlaySkill1`, `PlaySkill2`, `PlayHit` + entrada em `AttachPassiveGearAura` (ver `catalog-rng-anime-vfx-skills`) |
| 6 | [`src/ReplicatedStorage/Utility/GearSFXProfiles.luau`](../../../src/ReplicatedStorage/Utility/GearSFXProfiles.luau) | Perfil em `PROFILES[weaponId]` + camadas exclusivas em `PlaySkill(weaponId, skillKind, pos, slot)` |
| 7 | [`src/ServerScriptService/Services/CombatService.luau`](../../../src/ServerScriptService/Services/CombatService.luau) | `CombatSync` com `WeaponId`, `Slot`, `TargetPos`, `Range`, `SwingSpeed` e regras de impulso/hit delay |

---

## 2. Contrato Zero-Bug de Empunhadura & Física (`GearGripProfiles` + `GearVisualService`)

Nunca confie cegamente no `Tool.Grip` cru importado via `InsertService:LoadAsset`. Calibre cada Gear em [`GearGripProfiles.luau`](../../../src/ReplicatedStorage/Config/GearGripProfiles.luau):

- **`Hand` (`HandMode`):** `"Right"` | `"Left"` | `"Dual"` | `"SwordAndShield"`.
  - `"Dual"`: espelhe explicitamente `LeftAdjustC0` no `Left Arm` (nunca reutilize offset direito sem ajustar espelhamento).
  - `"SwordAndShield"`: arma na direita + malha offhand (`CustomOffhandMesh`) no braço esquerdo via `LeftGearGrip` (padrão `korblox_shield`).
  - `AttachmentKind = "Coil"`: alinhe concêntrico ao meio do antebraço (`Right Arm`), nunca na palma como espada.
- **Limpeza de Partes Legadas:** Use `IgnoreParts` (ex.: `IgnoreParts = { "FakeHandle" }` em `dual_darkhearts`) para remover alças fantasmas do catálogo.
- **Attachments Reais Obrigatórios:** [`GearVisualService.luau`](../../../src/ServerScriptService/Services/GearVisualService.luau) gera e valida no `Handle` (e no offhand quando aplicável): `GripPoint`, `BladeBase`, `BladeTip`, `MuzzlePoint`, além de `StaffTip` (quando `AttachmentKind == "Staff"`) e `ShieldFace` (no escudo offhand).
- **Sanitização Física Anti-Fling:**
  1. Destruir `BaseScript`, `ModuleScript`, `RemoteEvent`, `RemoteFunction`, `ClickDetector`, `ProximityPrompt`, `Sound`, `JointInstance`, `Constraint`, `BodyMover`, `GuiBase2d`, `ForceField` herdados do `Tool`.
  2. Toda `BasePart` da Gear DEVE ter `Anchored = false`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `Massless = true`.
  3. Soldar peças secundárias ao `PrimaryPart = Handle` com `WeldConstraint` e chamar `clone:PivotTo(targetHandleCF)` **antes** de `clone.Parent = character` (zero flash na origem `0,0,0`).

---

## 3. Contrato Zero-Bug de Animação R6 & Máquina de Estados

1. **Neutralização do `Animate` Nativo:** No spawn de todo `Player.Character` e dos bonecos da arena (`ArenaDummy_1`, `ArenaDummy_2`, `ArenaCombatBot`), [`CombatService.luau`](../../../src/ServerScriptService/Services/CombatService.luau) e [`LocomotionController.luau`](../../../src/StarterPlayer/StarterPlayerScripts/Controllers/LocomotionController.luau) desativam/destroem o script `Animate` nativo e executam `:Stop(0)` em todas as tracks do `Animator`.
2. **Autoridade Única por Junta (`PlayingTrackCountWhileArmed == 0`):**
   - Enquanto uma Gear está armada, **nenhuma** `AnimationTrack` do `Animator` pode rodar junto com o solver FK de `Motor6D.Transform`.
   - `LocomotionController` prioriza deterministicamente: `Action4` (Dash/Hurt/WallCombo) > `GearAnimRegistry` armado > `BattleCombatR6Anims` desarmado.
3. **Matemática R6 Segura (`GearAnimRegistry.luau`):**
   - Use sempre conjugação exata `toMotorSpace(motor, charRot)` = `c0Rot:Inverse() * charRot * c0Rot`.
   - Mantenha `RootJoint` com clamp seguro em pitch/roll para que os pés não inclinem para dentro do piso.
   - Subdivida giros > 115° com `lerpMultiStepYaw` (nunca dê saltos > 115° entre poses, senão `CFrame:Lerp` gira pelo caminho inverso).
   - Use a curva em 4 fases `swingEnvelope(t, windFrac)` (Antecipação → Impacto explosivo → Follow-through → Recovery) e anime os pulsos virtuais `RightWrist`/`LeftWrist` (`RightGearGrip`/`LeftGearGrip`) em estocadas (`Lunge`), `Overhead` e `DrinkBuff`.
   - **Skills Únicas:** Adicione ramos `if weaponId == "<id>" and slot == 1|2` no topo de `GearAnimRegistry.EvalSkill` sempre que a skill exigir coreografia específica (ex.: *Iaijutsu*, erguer ao céu, baforada na altura da boca).
   - **Clipes Data-Driven (`GearAnimClips`):** Clipes multi-frame de combo (`Sword`, `Katana`, `Greatsword`, `Hammer`, `Daggers`, `Shield`) ficam em [`src/ReplicatedStorage/Utility/GearAnimClips/`](../../../src/ReplicatedStorage/Utility/GearAnimClips/) e são amostrados pelo próprio `GearAnimRegistry` (mantendo `PlayingTrackCountWhileArmed == 0`). Seus `Cues` normalizados disparam apenas `GearVFXDirector`, `GearSFXProfiles` e `Trail` no cliente; nunca autorizam dano (que permanece 100% server-authoritative via `HitTimeFrac` + `GetPartBoundsInBox` em `CombatService.luau`).
4. **Hitstop, Trail & Câmera Seguros:**
   - `GearTrail` é controlado exclusivamente via `TrailToken` (`setGearTrailTokenized`) e desligado imediatamente em `Stun`, `Ragdoll`, troca de Gear ou `Died`.
   - `Hitstop` registra timers em `HitstopTrove` (jamais travar personagem ou dummy em speed `0`).
   - **Regra fixa do projeto:** `CameraShaker` permanece desligado; use apenas `VFXHelper.PunchFOV(...)`.

---

## 4. Contrato de Áudio em Camadas & Sincronização de Servidor

- **Camadas (`GearSFXProfiles.luau`):** Cadastre `PROFILES[weaponId]` (`EquipPitch`, `SwingSound`/`Pitch`, `HeavySound`/`Pitch`, `HitSound`/`Pitch`, `TailSound`/`Pitch`, `HasWindup`) e assinaturas por `weaponId + slot` no topo de `GearSFXProfiles.PlaySkill`.
- **Mixagem (`SoundManager.luau`):** Use `SoundManager.PlayLayered3D` e `SoundManager.DuckForImpact` respeitando `SoundGroup`s (`Master -> Combat, UI, Cutscene, Ambience`), limite de polifonia (`<= 8`), cooldown mínimo (`0.035s`) e `ObjectCache` para âncoras 3D.
- **Proteção Gacha:** **Nunca** altere `RollTick`, `RollSuccess` ou `LegendaryChime` sem solicitação explícita.
- **Servidor (`CombatService.luau`):**
  - Nunca aplique impulso linear melee em `AttackMode == "Ranged"` nem em `healing_potion`.
  - Propague `WeaponId`, `Slot`, `Range`, `SwingSpeed` e `TargetPos` (pré-calculado via raycast no servidor) nos eventos `CombatSync` para que cliente/VFX/SFX acertem o frame exato do dano.

---

## 5. Validação Obrigatória Após Toda Alteração de Gear

1. **Build Rojo:** `rojo build -o CatalogRNG.rbxlx` → deve sair com `exit 0`.
2. **Formatação & Parser:** `stylua --check` nos arquivos `.luau` criados/editados (0 erros de sintaxe).
3. **Auditoria no Roblox Studio (MCP `execute_luau` + `screen_capture` + `start_stop_play`):**
   - Testar todas as Gears alteradas (ou todas as 29+): `FailCount == 0`, `BadPhys == 0`, `LeftoverAfterClear == false`, `FakeHandle == false`, `HasNativeAnimate == false`, `PlayingTrackCountWhileArmed == 0`.
   - Capturar `screen_capture` em pose `Idle` para validar visualmente que mão, cabo, lâmina/cano/escudo/mola estão alinhados sem atravessar o braço ou torso, removendo qualquer palco temporário ao fim.
   - Checar `get_console_output` no Playtest: zero erros ou warnings em runtime.
