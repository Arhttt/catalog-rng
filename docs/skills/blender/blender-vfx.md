# Blender VFX Meshes, Flipbooks & Layered Effects — Catalog RNG

Leia esta skill antes de criar novos efeitos de combate (M1, Skills `[E]`/`[R]`), auras de raridade ou efeitos de cutscene RNG para o **Catalog RNG**.

---

## 1. Arquitetura Moderna de VFX em 5 Camadas

Esqueça partículas quadradas padrão ou `Part`s estáticas sem textura. Todo VFX moderno do projeto combina até **5 camadas sincronizadas**:

| Camada | Ferramenta / Instância | Papel Visual |
| --- | --- | --- |
| **1. Mesh VFX 3D Customizada** | `MeshPart` do Blender (`<= 1.500 tris`, `DoubleSided = true`, UV contínuo) + textura scrolling (`SurfaceAppearance` ou `TextureID` + `SpecialMesh` / `Decal` / `Beam`) | Arcos crescentes espessos, cones de onda de choque, domos, tornados em espiral, coroas de cristal |
| **2. Flipbook Animado (`ParticleEmitter`)** | `ParticleEmitter` `1024×1024` (`FlipbookLayout = Grid4x4` ou `Grid8x8`), gerado no Blender + [`pack_flipbook.py`](../../../assets/scripts/pack_flipbook.py) | Fogo orgânico, fumaça cel-shaded anime, explosões de energia, faíscas dinâmicas |
| **3. Ribbons & Beams Anti-Torção** | `Beam` / `Trail` com [`VFXTextures.luau`](../../../src/ReplicatedStorage/Utility/VFXTextures.luau) (`DarkUnder` `LightEmission = 0` + Core `Brightness = 3.5..4.5`) | Cortes curvos envolventes ao redor do avatar e raios elétricos orgânicos |
| **4. Impact Frames & Pós-Processamento** | `ColorCorrectionEffect` (duração `0.03s–0.06s`, `2–3 frames`), `PointLight` pulsado e `BloomEffect` calibrado (`Threshold >= 1.05`) | Contraste dramático P&B ou invertido em finishers, *Parry Perfeito* e rolls `Mythic+` |
| **5. Feedback Físico / Câmera** | `VFXHelper.luau` (`CameraShaker` + `Spring` FOV) + estilhaços `WedgePart` / `MeshPart` | Faz o golpe parecer pesado e tátil |

---

## 2. Pipeline de Meshes 3D de VFX no Blender

- Crie formas dedicadas para efeitos em [`assets/blend/vfx/`](../../../assets/blend/vfx/):
  - **Slash Crescent Mesh:** meia-lua com espessura afilada nas pontas e UV retangular (`U` = ao longo do corte, `V` = da borda externa até a cauda) para animar textura/transparência suavemente.
  - **Shockwave Ring / Dome:** toro achatado ou semi-esfera com UV polar limpo para ondas de impacto no chão (`Ban Hammer`, `MeteorSlam`).
  - **Vortex Cone / Tornado:** cone torcido por *Simple Deform (Twist)* para skills de ciclone (`Cyclone`, `Azure Periastron`).
- **Configuração obrigatória no Roblox:**
  - `Anchored = true`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false`, `DoubleSided = true`.
  - Sempre anime escala + rotação + fade out simultâneos via `TweenService` ou `RunService.RenderStepped` (com `Debris:AddItem` garantido).

---

## 3. Pipeline de Flipbooks (Blender → `pack_flipbook.py` → `ParticleEmitter`)

1. Simule ou anime o efeito no Blender (fumaça estilizada em *Shader Nodes* / *Metaballs* / *Mantaflow*, explosão radial ou raio elétrico) com câmera ortográfica em fundo transparente (`Film > Transparent`).
2. Renderize `16` (`4×4`) ou `64` (`8×8`) frames PNG sequenciais para uma pasta temporária.
3. Empacote em **no máximo `1024×1024 px`** usando [`assets/scripts/pack_flipbook.py`](../../../assets/scripts/pack_flipbook.py):
   ```powershell
   python assets/scripts/pack_flipbook.py --input <pasta_frames> --output assets/flipbooks/ban_explosion_4x4.png --grid 4
   ```
4. No Roblox `ParticleEmitter`:
   - `FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4` (ou `Grid8x8`)
   - `FlipbookMode = Enum.ParticleFlipbookMode.OneShot` (impactos/explosões) ou `Loop` (auras/fogo)
   - `FlipbookFramerate = NumberRange.new(24, 32)`
   - `FlipbookStartRandom = true` (para fumaça/faíscas repetidas nunca parecerem clones)

---

## 4. Impact Frames (Regra de Alto Impacto)

Use `ImpactFrame` apenas em momentos de pico para não cansar a vista:
- **Gatilhos:** `Parry Perfeito`, `Guard Break`, `Finisher M1 #4` de armas pesadas, `MeteorSlam` (`Ban Hammer`), e revelação de item **`Mythic` / `Godly` / `Impossible`**.
- **Implementação segura em `VFXHelper.luau`:**
  - Frame 1 (`~0.03s`): `ColorCorrectionEffect` local com `Saturation = -1`, `Contrast = 0.85`, `Brightness = 0.15` (flash anime P&B).
  - Frame 2 (`~0.025s`, opcional em finishers épicos): `Contrast = -1.8` (negativo invertido rápido) ou tint da raridade.
  - Remoção imediata e garantia via `Trove` / `Debris` para nunca deixar a tela presa em P&B.

---

## 5. Gate de Pré-visualização Obrigatório

Todo mesh de VFX ou flipbook criado no Blender deve primeiro gerar um preview em [`assets/previews/vfx/`](../../../assets/previews/vfx/) (`--mode vfx`) e ser aprovado visualmente antes do `.fbx` ou upload final ([`blender-preview.md`](./blender-preview.md)).
