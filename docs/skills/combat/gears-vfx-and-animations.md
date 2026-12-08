# Gears VFX & Physical Weapon Animation Standard

> **Padrão Canônico Atual (Runtime Modular Luau + Anime VFX):**
> Para criar ou editar qualquer Gear, empunhadura R6, animação FK, SFX ou Skill Anime (`[E]`/`[R]`) na arquitetura modular atual (`GearGripProfiles`, `GearAnimRegistry`, `VFXPrimitives`, `GearVFXDirector`, `GearVFX/*`, `GearSFXProfiles`), siga obrigatoriamente as duas Agent Skills padrão do projeto:
> - [`.agents/skills/catalog-rng-gear-creation/SKILL.md`](../../../.agents/skills/catalog-rng-gear-creation/SKILL.md)
> - [`.agents/skills/catalog-rng-anime-vfx-skills/SKILL.md`](../../../.agents/skills/catalog-rng-anime-vfx-skills/SKILL.md)
>
> **Nota de Pipeline (Runtime Modular → Blender 5.3 MCP):**
> Este documento descreve o **sistema atual procedural + `Beam`/Partícula em Luau** mantido para as 29 Gears clássicas.
> Para **novos Hero Assets, animações autorais R6, meshes 3D de VFX, Flipbooks e SFX modernos**, siga obrigatoriamente as skills oficiais em `.agents/skills/`:
> - [`blender-core`](../../../.agents/skills/blender-core/SKILL.md) — fundação Blender 5.3 MCP ao vivo (`mcp-for-blender`), API `bpy` 5.x e coleções
> - [`blender-modeling-roblox`](../../../.agents/skills/blender-modeling-roblox/SKILL.md) — modelagem Hard-Surface/Estilizada R6, pivot/grip e export `.fbx`/`.glb`
> - [`blender-animation-r6`](../../../.agents/skills/blender-animation-r6/SKILL.md) — animações R6 (`roblox_animations`), channelbags 5.3, `loop_check` e `bake_action`
> - [`blender-vfx-stylized`](../../../.agents/skills/blender-vfx-stylized/SKILL.md) — VFX Meshes e Flipbooks `1024×1024` `Grid4x4` em 4 camadas brancas
> - [`blender-asset-qa`](../../../.agents/skills/blender-asset-qa/SKILL.md) — **Asset QA & Preview obrigatório** (`qa_check --profile roblox` + `look`)
> - [`catalog-rng-sfx-upgrade`](../../../.agents/skills/catalog-rng-sfx-upgrade/SKILL.md) — SFX `.ogg` em camadas fora do Blender (`SoundGroup` + ducking)

Read this when maintaining or upgrading the existing 29-Gear Luau VFX/procedural layer, or bridging fallback Gears to the new Blender-first pipeline.

## Core Principles

1. **The 3D Gear Must Physically Perform the Attack:**
   - Never rely on generic floating slash ribbons while the character's arms barely twitch.
   - Every swing, slam, thrust, shield bash, drink, throw, staff channel, or gunshot must drive the actual `Motor6D` chain (`RootJoint`/`Waist`, `Right Shoulder`/`Left Shoulder`, `GearGripMotor`/`LeftGripMotor`) so the held 3D model moves convincingly along the impact vector.
2. **Never Reskin Click Effects Across Weapons:**
   - Avoid a single `PlaySlashArc` ribbon that only swaps color. Each weapon family and signature gear needs distinct silhouette geometry, secondary motion, particle density, and spatial/ground reaction.
3. **Zero Frame Snapping:**
   - Every R6 clip starts smoothly from the rig's live `StartPose` and ends at `t = 1.0` on the exact `R6Idle` (or `R6WeaponIdle[weaponId]`) stance.

---

## 1. The 4-Phase Physical Animation Standard

Author every M1 and Skill clip around four clear beat timings (`t ∈ [0, 1]`):

| Phase | Typical `t` | Easing | Physical Purpose |
| --- | --- | --- | --- |
| **1. Anticipation (Windup)** | `0.00 -> 0.22..0.32` | `Out` | Coil torso/shoulders opposite to the strike; hoist heavy weapons overhead or draw blades to the hip. |
| **2. Active Strike** | `-> 0.48..0.58` | `In` | Explosive acceleration into impact. Pitch `GearGripMotor` so the blade edge, hammer head, or muzzle aligns directly into the target. |
| **3. Impact / Hit-Stop Hold** | `-> 0.68..0.82` | `Linear` | Brief follow-through/compression pause so heavy hits (`Ban Hammer`, `Darkheart`, `Slam`) register real weight. |
| **4. Recovery** | `-> 1.00` | `Out` | Settle smoothly back to the weapon's exact combat idle pose (`R6WeaponIdle[id] or R6Idle[arch]`). |

---

## 2. R6-Native Motor6D Rules (and R15 Compatibility)

This experience primarily uses **R6** avatars with custom `Motor6D` weapon grips (`GearGripMotor` on right hand/arm, `LeftGripMotor` on dual-wield offhand). R15 poses with elbows/wrists do **not** translate 1:1 to rigid R6 arms.

- **Clean Character-Space Conjugation:** `CombatAnimator` converts character-space rotations via `c0Rot:Inverse() * charRot * c0Rot`:
  - `Right Shoulder` / `Left Shoulder`: `+rx` lifts the arm forward (`+90°`) and overhead (`+165°`); `-rx` pulls back (`-30°`); `+ry` sweeps across chest toward `-X`; `+rz` flares arm outward.
  - `GearGripMotor` / `LeftGripMotor`: because `RightGripAttachment` is pre-rotated `-90° X`, `-rx` pitches the weapon tip forward/downward (`-68°` plants a hammer head into the floor; `-72°` extends a sword tip straight forward on a lunge), while `+rx` tips the barrel/bottle back (`+24°` muzzle recoil, `+52°` bottle tilt to mouth).
- **Grounded `RootJoint` Clamp & Multi-Step Spins:**
  - Because R6 `RootJoint` rotates the entire body, always clamp `rx ∈ [-0.26, 0.24]` and `rz ∈ [-0.16, 0.16]` so feet never tilt awkwardly into the floor.
  - Allow torso torque `ry ∈ [-0.95, 0.95]`. For full-body spins (`AllowSpin = true`), unclamp `ry` and ensure consecutive keyframes step by **no more than `140°`** (e.g. `-55° -> +75° -> +205° -> +320° -> +360°`), because `CFrame:Lerp` always chooses the shortest spherical arc.
- **No R15 Elbow Leakage:** R6-native clips set `IsR6Native = true` and author exact `RightShoulder`/`LeftShoulder` angles without blending `RightElbow`/`LeftElbow`.

---

## 3. 5-Layer Anime & Stylized VFX Architecture (`VFXTextures.luau` + Curved `Beam`s)

Never use blocky solid `Part` strips for slash ribbons or explosion rings. Use the 12 custom textures in `src/ReplicatedStorage/Utility/VFXTextures.luau`:
- **Ribbons & Beams:** `AnimeSlash`, `WindRibbon`, `EnergySwirl`, `LightningBeam`
- **Impacts & Flares:** `ImpactSpike` (`VelocityParallel`), `SoftGlow`, `StarFlare` (4-point cross-sparkle)
- **Stylized Clouds, Floor & Aura:** `StylizedSmoke`, `ShockRing` (`VelocityPerpendicular`), `RuneCircle`, `RisingPillar` (`FacingCameraWorldUp`), `GalaxyVortex`

Anchor visuals to real attachment origins (`BladeTipPoint`, `MuzzlePoint`, `BladeBasePoint`, `Handle`) inside `EquippedGear_<weaponId>` and `EquippedGearOffhand_<weaponId>` (safely clamped relative to `HumanoidRootPart`):

1. **Anti-Twist Curved `Beam` Slash & Vortex Geometry (`SpawnAnimeSlash` / `SpawnAnimeVortex`):**
   - Place attachments at `(+R, 0, 0)` and `(-R, 0, 0)` with `CurveSize0 = CurveSize1 = R * 1.3333`.
   - Use `CFrame.fromMatrix(pos, Axis, SecondaryAxis)`: `a0` gets `Axis=(0,0,-1), Secondary=(1,0,0)`; `a1` gets `Axis=(0,0,1), Secondary=(-1,0,0)`. Both share `Axis x Secondary = (0,-1,0)`, guaranteeing **zero twist**.
   - **Stack 4 anime layers:** optional dark contrast under-ribbon (`LightEmission = 0`, `DarkUnder = true`) -> wide saturated aura `Beam` (`LightEmission = 1`, `Brightness = 2.8`) -> razor white-hot core `Beam` (`Brightness = 4.4`) -> `FaceCamera = true` `WindRibbon` filaments + `StarFlare` edge sparkles.
2. **Blinding Starburst & Cel-Smoke Explosions (`SpawnAnimeExplosion`):**
   - Layer white-hot `SoftGlow` + `StarFlare` (`Brightness = 4.5`) + floor `PointLight` -> radial `VelocityParallel` `ImpactSpike` rays -> stylized low-emission `StylizedSmoke` clouds (`Drag = 6.5`, `LightEmission = 0.14`) -> painterly `ShockRing`.
3. **Sculpted 3D `WedgePart` Crystal Lotuses & Rising Pillars (`SpawnCrystalLotus` / `SpawnRisingAuraRing`):**
   - Ice skills/finishers pop 2-tier faceted `WedgePart` ice crowns (`Material = Ice`, `Reflectance = 0.28`, `Back` ease) surrounded by icy `StylizedSmoke` base mist and rising `StarFlare` motes.
   - Aura/Slam finishers fire 12 vertical `RisingPillar` emitters around a spinning `RuneCircle` or `GalaxyVortex`.
4. **Subtle Client Bloom (`ensureAnimeBloom`):**
   - Lazily adds `AnimeCombatBloom` (`Threshold = 1.08`, `Intensity = 0.45`, `Size = 22`) to `Lighting` only when no enabled `BloomEffect` is already active.
5. **Hit & Callout Accent:** Weapon-specific impact sparks, brief target `Highlight`, stylized floating callouts, and synchronized hit-window timing (`CombatService` delays heavy hammer/greatsword finisher hit-scan until the slam lands).

---

## 4. Complete 28-Gear Visual & Animation Signature Matrix

| Gear ID | Archetype | Physical M1 Motion | Signature VFX Identity |
| --- | --- | --- | --- |
| `classic_sword` | Sword | Diagonal cuts -> forward lunge -> 360° spin | Retro silver-blue crescent, crisp white wind cone, classic golden sparkles |
| `firebrand` | Sword | Blazing wide cuts -> thrust -> spin | Twin orange-gold fire crescent, rising embers, scorch floor ring |
| `ronin_katana` | Sword | Low hip iaijutsu quickdraw -> cross-cut -> blitz spin | Ultra-thin anime flash-line + drifting sakura petals |
| `venomshank` | Sword | Quick viper stabs -> reverse flick -> rising rip | Acid-green glowing slash + dripping toxic bubbles & mist |
| `illumina` | Sword | Graceful celestial sweeps -> lunge -> radiant spin | White-gold angelic halo crescent, light motes, 4-point celestial cross-flare |
| `azure_periastron` | Sword | High-tempo cosmic slashes -> pierce -> star spin | Sapphire-magenta star-rift arc, stardust & frost crystal shards |
| `ice_dagger` | Daggers | Rapid alternating R/L slashes -> twin X lunge -> 360° spin | Dual frost-cyan X-slashes + shattering 3D ice crystals |
| `dual_darkhearts` | Daggers | Alternating shadow cuts -> twin fang cross -> vortex spin | Violet-crimson dual shadow arcs + dark lifesteal wisps |
| `sledge_hammer` | Hammer | Diagonal wreck chop -> low sweep -> ram -> vertical slam | Industrial amber-steel shockwave, sparks, concrete crater & grey rocks |
| `ban_hammer` | Hammer | Two-hand side smash -> backhand -> golf uppercut -> **Overhead Ban Slam** | Crimson-gold hammer arcs, gavel slam cracks, slate debris, glowing `"BAN!"` / `"BANNED!"` seal |
| `darkheart` | Greatsword | Two-handed heavy cleaves -> impale -> overhead execution split | Massive abyssal purple-black crescent, void cracks, shadow orbs |
| `rainbow_periastron` | Greatsword | Regal heavy cleaves -> pierce -> prismatic overhead split | Full HSV rainbow crescent bands, prism spark shower, spectrum shockwave |
| `ivory_periastron` | Greatsword | Titanic star-cleaves -> impale -> supernova split | Blinding ivory-gold & magenta supernova arc + twin orbiting starlight rings |
| `korblox_shield` | Shield | Sword cuts (#1-#2) -> **Physical Left-Arm Shield Bash (#3)** -> heavy chop | Frost-blue sword arcs + expanding curved holographic shield dome & runes on bash |
| `paintball_gun` | Ranged | Crisp shoulder pistol kickback recoil | Bright blue-cyan glossy paint-splat spray cone & pop ring at `MuzzlePoint` |
| `bamboo_blowgun` | Ranged | Two-handed raised mouth-aim puff recoil | Focused emerald dart wind-cone & toxic puff ring at `MuzzlePoint` |
| `hyperlaser_gun` | Ranged | Snappy sci-fi blaster kickback | Cyan plasma star muzzle flash, concentric holo-rings & zap sparks |
| `red_hyperlaser` | Ranged | High-caliber sniper kickback | Crimson muzzle blast, jagged red lightning recoil arcs & cross-flare |
| `rocket_launcher` | Ranged | Heavy shoulder-mounted cannon recoil | Orange muzzle fireball, thick grey smoke ring & fiery backblast embers |
| `subspace_tripmine` | Ranged | Full arm windup & grenade lob toss | Glitching magenta wireframe subspace cube flash & expanding warp rings |
| `ice_staff` | Staff | Arcane forward thrust -> sweep -> sky channel -> **Staff Plant** | Spinning cyan magic rune circle at staff tip, snowflakes & frost floor seal |
| `crimson_staff` | Staff | Chaos sweep -> skyward raise -> **Chaos Staff Plant** | Rotating dark-red chaos sigil at tip, hellfire embers & crimson crater seal |
| `bloxy_cola` | Potion | Brisk can swings + spray thrust (`DrinkBuff` tilts to mouth) | Fizzing amber soda-foam burst & rising carbonated bubbles |
| `healing_potion` | Potion | Overhand flask tosses (`DrinkBuff` tilts to mouth) | Luminous emerald-green sparkle mist & rising healing light crosses |
| `ninja_blink_potion` | Potion | Swift ninja palm-flicks + spinning finisher | Dark purple smoke-bomb poof + spinning neon shuriken flash |
| `epicsauce` | Potion | Energetic bottle swings (`DrinkBuff` tilts to mouth) | Roaring spicy red-orange flame splash & ember plume |
| `speed_coil` | Coil | Right jab -> left cross -> rising uppercut -> spinning haymaker | Supersonic orange-red shock-cones & crackling lightning bolts around arm |
| `gravity_coil` | Coil | Heavy punch -> cross -> antigrav uppercut -> haymaker | Pulsing cobalt-blue antigravity rings & floating levitating pebbles |

---

## 5. Technical & Luau Safety Checklist

- `--!strict` at line 1 of every script.
- **No numeric literal union types** (`1 | 2` breaks Roblox Luau typechecking — use `number`).
- Single-argument `Instance.new("Class")` with `.Parent` assigned last.
- Always set `Anchored = true`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false` on ephemeral VFX parts.
- Register every ephemeral VFX container with `Debris:AddItem` and explicitly `:Disconnect()` any `RunService.RenderStepped` loops when finished or destroyed.
- Never use deprecated `wait`, `spawn`, `delay`, `BodyVelocity`, `BodyPosition`, or `BodyGyro`.
