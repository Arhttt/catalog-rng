---
name: catalog-rng-anime-vfx-skills
description: >-
  Use this skill when creating, upgrading, or auditing anime-style weapon VFX,
  M1/M2 attack slashes/projectiles, 4-white-layer stacked flipbooks (Rim, Body,
  Hot Core, Glow), mobile low-end VFX LOD, unique [E]/[R] skill choreography,
  passive weapon auras, Impact Frames, or adding reusable primitives to
  VFXPrimitives.luau and GearVFX/*.luau in Catalog RNG. Do NOT use for external
  Blender/Effekseer/PhotoCraft baking (use catalog-rng-vfx-upgrade), R6
  grip/rigging/locomotion (use catalog-rng-gear-creation), SFX/audio pipelines
  (use catalog-rng-sfx-upgrade). For map/world building, use
  catalog-rng-map-building or catalog-rng-stud-maps.
---

# Catalog RNG — Padrão Anime Battlegrounds de VFX & Skills

> **Complementaridade (não duplique):**
> - Cadastro de Gears, Grips R6, Animação e SFX: [`catalog-rng-gear-creation`](../catalog-rng-gear-creation/SKILL.md)
> - Baking externo (Effekseer / Material Maker / ImageMagick): [`catalog-rng-vfx-upgrade`](../catalog-rng-vfx-upgrade/SKILL.md)
> - Orçamento de triângulos & Meshes/Flipbooks Blender 5.3: [`blender-vfx-stylized`](../blender-vfx-stylized/SKILL.md)
> - Catálogo de texturas: [`VFXTextures.luau`](../../../src/ReplicatedStorage/Utility/VFXTextures.luau)

---

## 1. Arquitetura Modular `O(1)` (Zero Monolitos, Zero Recolor Genérico)

- **Roteador Puro:** [`GearVFXDirector.luau`](../../../src/ReplicatedStorage/Utility/GearVFXDirector.luau) mantém apenas o mapa `HANDLERS[weaponId]` em `O(1)` por `WeaponId` + `Slot` (`1` = `[E]`, `2` = `[R]`). **Nunca** adicione lógica específica de arma dentro dele nem reative fallbacks genéricos por `SkillKind`.
- **Submódulos Temáticos:** Toda arma registra um handler em [`src/ReplicatedStorage/Utility/GearVFX/`](../../../src/ReplicatedStorage/Utility/GearVFX/):
  - `SwordsVFX.luau` · `HeavyAndShieldVFX.luau` · `DaggersAndCoilsVFX.luau` · `RangedAndStaffsVFX.luau` · `PotionsVFX.luau`
  - *(Se um grupo futuro ultrapassar ~6–8 armas, crie um novo submódulo temático e importe em `GearVFXDirector.luau`.)*
- **Contrato Obrigatório (`GearVFXHandler`):**
```luau
export type GearVFXHandler = {
	PlayAttack: (char: Model, root: BasePart, kind: string, step: number, variant: string?, rangeVal: number, accent: Color3, secondary: Color3) -> (),
	PlaySkill1: (char: Model, root: BasePart, rangeVal: number, startPos: Vector3, targetPos: Vector3?, accent: Color3, secondary: Color3) -> (),
	PlaySkill2: (char: Model, root: BasePart, rangeVal: number, startPos: Vector3, targetPos: Vector3?, accent: Color3, secondary: Color3) -> (),
	PlayHit: ((target: Model?, pos: Vector3, isFinisher: boolean, variant: string?, attacker: Model?, accent: Color3, secondary: Color3) -> ())?,
}
```
- **Aura Passiva Temática:** Adicione a assinatura leve da arma em `VFXPrimitives.AttachPassiveGearAura(char, weaponId)` (limpa automaticamente por `ClearPassiveGearAura` ao desequipar/trocar/morrer).

---

## 2. Escalonamento Visual Obrigatório por Raridade

| Raridade | Padrão de Qualidade & Camadas |
| --- | --- |
| **`Common` / `Uncommon`** | 2–3 camadas rápidas e limpas: arcos anime nítidos, faíscas na cor da Gear, *shock rings* e *afterimages* leves sem poluir a tela. |
| **`Rare` / `Epic`** | 4 camadas + geometria 3D secundária: sigilos rúnicos no solo, cristais 3D, crateras com detritos, projéteis estilizados e *afterimages* múltiplos. |
| **`Legendary` / `Mythic`** | Coreografia multi-fase sincronizada ao dano (**Telegraph/Carga → Clímax → Dissipação**): summons 3D (meteoro, canhão orbital, espadas celestiais, cubos glitch) + `TriggerAnimeImpactFrame` sutil. |
| **`Godly` / `Impossible`** | Nível **Ultimate Anime**: anéis armilares/prismáticos giratórios, domínio temporário no piso (`GalaxyVortex`/`RuneCircle`), flash breve e Impact Frame duplo com speedlines (`TriggerAnimeImpactFrame(accent, true, true)`). |

---

## 3. Catálogo Oficial de Primitivas ([`VFXPrimitives.luau`](../../../src/ReplicatedStorage/Utility/VFXPrimitives.luau))

**Regra de Origem & Forma:** Sempre dispare efeitos a partir dos attachments reais via `GetWeaponOrigin(char, "BladeTip" | "MuzzlePoint" | "StaffTip" | "ShieldFace" | "GripPoint")` (nunca da barriga/torax). **Proibido** usar cilindros/blocos Neon secos como placeholder de cortes, ondas de choque ou lasers.

| Categoria | Funções Exportadas | Uso Principal |
| --- | --- | --- |
| **Cortes & Movimento** | `SpawnAnimeSlash(opts: SlashOpts)`, `SpawnAfterimage` | `Beam` curvo anti-torção em 4 camadas (contorno `DarkUnder`, aura, core branco e filamentos); clones translúcidos para *BlinkStrike* / *Iaijutsu* |
| **Solo & Impacto** | `SpawnGroundSigil`, `SpawnShockRing`, `SpawnCraterDebris`, `SpawnCrystalLotus`, `SpawnBanSeal` | Sigilos alinhados à normal via `RaycastGround`; pedras que saltam/afundam; lótus 3D de gelo; selo `"BANNED!"` |
| **Energia & Summons 3D** | `SpawnEnergyPillar`, `SpawnOrbitalBeam`, `SpawnFloatingBlades`, `SpawnFallingMeteor`, `SpawnArmillaryRings`, `SpawnLightningWeb` | Pilares verticais, feixe orbital do céu com aviso no piso, espadas flutuantes, meteoro 3D com portal rúnico, anéis armilares e teias `LightningBeams` |
| **Projéteis & Partículas** | `SpawnProjectile3D` (`ProjectileStyle`: `"Paintball" \| "Dart" \| "PlasmaOrb" \| "Rocket" \| "GlitchCube" \| "IceLance" \| "ChaosOrb" \| "Bottle" \| "Can" \| "Shuriken"`), `SpawnTextureBurst`, `EmitPooled` | Projéteis 3D compostos guiados ao `TargetPos` real do servidor + bursts pooled de `VFXTextures` |
| **Impact Frame & Aura** | `TriggerAnimeImpactFrame(rarityTint, doubleInvert, showSpeedlines)`, `AttachPassiveGearAura`, `ClearPassiveGearAura` | P&B + tint + speedlines 2D no cliente local apenas para Ultimates `[R]` `Epic+`; auras leves presas ao `Handle`/attachments |
| **Infra Segura** | `MakePart`, `MakeWedge`, `ScheduleDestroy`, `GetWeaponOrigin`, `RaycastGround` | Criação já sanitizada em `CatalogRNG_ActiveVFX` e limpeza garantida |

---

## 4. Orçamento 60 FPS, LOD Mobile Low-End & Contratos Anti-Leak / Zero-Bug

1. **Física & Colisão Bloqueadas:** 100% das instâncias de VFX (`Part`, `WedgePart`, `MeshPart`, `Afterimage`, detritos, projéteis visuais) DEVEM ser criadas via `MakePart`/`MakeWedge` ou ter `Anchored = true`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false` (evita bloquear câmera, raycasts de tiros e `ShapecastHitbox`).
2. **Empilhamento 4-Camadas Brancas & Flipbooks `4×4`:**
   - Ao usar texturas brancas em 4 camadas (`Rim`, `Body`, `Hot Core`, `Glow` — template em [`templates/four_layer_flipbook_vfx.luau`](./templates/four_layer_flipbook_vfx.luau)), colorize cada camada dinamicamente a partir de `WeaponsData.AccentColor` / `SecondaryColor` ou `Rarities`.
   - Mantenha contraste sobre o mapa (base de tons claros, verde-azulado e madeira; mapa gerenciado via `catalog-rng-map-building` / `catalog-rng-stud-maps`) preservando `Rim` nítido ou `DarkUnder` em golpes principais.
   - **Regra anti-moderação Roblox (Vermelho):** em armas vermelhas (`firebrand`, `crimson_staff`, `red_hyperlaser`, `Mythic`), use vermelho exclusivamente em glow, chama contínua ou fumaça; **proibido** emitir gotículas ou respingos vermelhos.
3. **Orçamento Mobile Low-End & `StreamingEnabled` (LOD de VFX Obrigatório):**
   - Detecte qualidade reduzida no cliente (`UserInputService.TouchEnabled` ou `UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value <= 3`) ou distância > `85 studs` da câmera:

| Métrica | Desktop / Alta Qualidade | Mobile Low-End / LOD Reduzido |
| --- | --- | --- |
| Camadas de flipbook por golpe | Até 4 (`Glow + Rim + Body + Hot Core`) | **2 camadas** (`Body + Hot Core`, sem `Glow` extra) |
| `MAX_PARTICLES_PER_BURST` | `<= 36` partículas | **`<= 16–18` partículas** (redução de ~50%) |
| `PointLight` efêmeras simultâneas | `<= 3` (timeout `<= 0.45s`) | **`<= 1–2`** (ou desabilitadas em M1) |
| Meshes 3D VFX | `<= 1.500` triângulos | `<= 1.500` tris + pular detritos secundários não críticos |
| Alcance / `StreamingEnabled` | Sem depender de props estáticos fora de stream | Sempre ancorar no `Handle`/`RootPart`/resultado de `RaycastGround` |

4. **Pooling & Limites Rígidos:**
   - Respeite `MAX_PARTICLES_PER_BURST = 36` (desktop) e `MAX_EFFECT_LIFETIME = 3.5`s em `VFXPrimitives.luau`.
   - Use `EmitPooled` (`CatalogRNG_VFXPool` via `ObjectCache`) para nós de `ParticleEmitter` e parenteie geometria efêmera em `CatalogRNG_ActiveVFX`.
5. **Loops & Threads Protegidos:** Todo `RenderStepped`/`Heartbeat` contínuo em VFX precisa de `Trove`, timeout máximo garantido (`<= 3.5s`) e checagem `if not part.Parent then ... end`.
6. **Impact Frame & Câmera Seguros:** Use exclusivamente `TriggerAnimeImpactFrame` (`activeImpactTrove`, failsafe `<= 0.18s`) para nunca prender `ColorCorrectionEffect` em `Lighting` nem `CatalogRNG_Speedlines` em `PlayerGui`. `CameraShaker` continua **desligado** (`VFXHelper.PunchFOV` via `spr`).
7. **Rig R6 & Review Gate:** Toda origem de arma usa attachments do rig **R6** (`BladeTip`, `MuzzlePoint`, `StaffTip`, `ShieldFace`). Qualquer asset novo passa primeiro por [`catalog-rng-quality-review`](../catalog-rng-quality-review/SKILL.md).

---

## 5. Auditoria Visual & Stress Test Obrigatórios

1. `rojo build -o CatalogRNG.rbxlx` (`exit 0`) e `stylua --check` nos módulos editados.
2. **Teste Automatizado no Studio (MCP `execute_luau`):** chame `PlayAttackVFX`, `PlaySkillVFX` (`Slot = 1`) e `PlaySkillVFX` (`Slot = 2`) para cada Gear nova/editada; valide `0 erros no Output`, `0 partes VFX com CanCollide/CanQuery = true`, e após `4.5s`: `0 instâncias órfãs em CatalogRNG_ActiveVFX` e `0 CatalogRNG_ImpactFrame presos em Lighting`.
3. **Inspeção Visual (`screen_capture`):** capture em tempo real as novas skills no Studio para validar legibilidade, contraste anime, enquadramento, alinhamento nos attachments reais e ausência de cilindros secos, removendo qualquer palco temporário em seguida.
