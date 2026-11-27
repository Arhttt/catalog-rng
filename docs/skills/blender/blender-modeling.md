# Blender 3D Modeling & PBR Pipeline — Catalog RNG

Leia esta skill antes de modelar, otimizar, texturizar ou exportar qualquer **Hero Asset** (Gears/Armas, Baús Gacha, Portais, Props modulares, Acessórios R6) do **Blender 4.x+** para o **Roblox Studio**.

> **Regra Inegociável:** Todo modelo finalizado no Blender DEVE passar pelo **Staging/Preview Gate** em [`assets/previews/models/`](../../../assets/previews/models/) ([`blender-preview.md`](./blender-preview.md)) antes da exportação `.fbx` final.

---

## 1. Substituição do Padrão 2018

- **Proibido em Hero Assets:** empilhar dezenas de `Part`/`Cylinder`/`Ball` com materiais planos (`DiamondPlate`/`Metal`) como modelo final de produção (`DetailHelpers.luau` fica restrito a *blockout* temporário).
- **Obrigatório:** Malha limpa no Blender (`MeshPart`) + UV sem distorção + PBR bakeado para `SurfaceAppearance`.

---

## 2. Escala, Eixos e Configuração de Exportação FBX

| Parâmetro | Valor Obrigatório | Motivo |
| --- | --- | --- |
| **Unidade de modelagem no Blender** | `1 unidade = 1 stud` (ou metros com conversão no script) | Garante leitura imediata ao lado do manequim R6 (`5.0` unidades) |
| **`global_scale` no FBX** | `0.01` (`FBX_SCALE_ALL`) | Evita meshes gigantes `100x` na importação do Studio |
| **Eixos** | `Forward = -Z`, `Up = Y` | Alinha frente do personagem/arma com `CFrame.LookVector` |
| **Transforms** | `Ctrl + A` → `Rotation & Scale` aplicados (`Scale = 1,1,1`) | Impede distorção em `Motor6D`, cages e colliders |
| **Pivot / Origin** | Base no chão (`Z = 0`) para props/baús; ponto de empunhadura no `Handle` para armas | Facilita `GetPivot()`, posicionamento na Arena e `RightGripAttachment` |
| **Leaf Bones** | Desativado (`add_leaf_bones = False`) | Evita ossos fantasmas no rig importado |

Use o validador oficial em [`assets/scripts/blender_export_roblox.py`](../../../assets/scripts/blender_export_roblox.py):
```powershell
blender --background assets/blend/weapons/ban_hammer.blend --python assets/scripts/blender_export_roblox.py -- --category weapons --name ban_hammer --approve-preview
```

---

## 3. Orçamentos de Triângulos (Triangle Budgets)

| Categoria | Orçamento Alvo | Limite Rígido Roblox | `CollisionFidelity` |
| --- | --- | --- | --- |
| **VFX Mesh (Slash / Domo / Tornado)** | `300 – 1.500 tris` | `10.000 tris` / `MeshPart` | `Box` (`CanCollide = false`, `CanQuery = false`) |
| **Weapon / Gear (Mão do Player)** | `1.500 – 4.000 tris` | `10.000 tris` / `MeshPart` | `Box` |
| **Baú Gacha / Hero Prop** | `2.500 – 6.000 tris` | `10.000 tris` / `MeshPart` | `Hull` ou `Default` (apenas base) |
| **Personagem / Boss Custom** | `8.000 – 18.000 tris` | `20.000 tris` | `Box` + Root collider |

- **Topologia limpa:** Prefira *bevels* controlados com *Weighted Normals* ou *Normal Map* bakeado em vez de *Subdivision Surface* alta na malha final.
- **Face Orientation 100% azul:** Zero normais invertidas; zero arestas *non-manifold* ou faces sobrepostas (*Z-fighting*).

---

## 4. Texturas PBR e `SurfaceAppearance`

Bake de Cycles (High-Poly → Low-Poly ou procedural → imagem) com **Bake Wrangler** ou Cycles Bake nativo, gerando até **1024×1024 px** em [`assets/textures/pbr/`](../../../assets/textures/pbr/):

| Mapa PBR | Sufixo de Arquivo | Color Space | Canal / Notas |
| --- | --- | --- | --- |
| **Albedo / Diffuse** | `<nome>_Color.png` | `sRGB` | Sem iluminação/AO pesado cozido; saturação limpa |
| **Normal Map** | `<nome>_Normal.png` | `Non-Color` | **Formato OpenGL (`+Y` Green Up)** — nunca DirectX |
| **Roughness** | `<nome>_Roughness.png` | `Non-Color` | Escala de cinza (`0` = espelho, `1` = fosco) |
| **Metalness** | `<nome>_Metalness.png` | `Non-Color` | Binário na prática (`0` dielétrico, `1` metal bruto) |

- No Studio, configure `SurfaceAppearance.AlphaMode = Overlay` (ou `Transparency` para detalhes recuados/emissivos combinados com peça `Neon` interna).
- Mantenha *Texel Density* uniforme entre peças do mesmo asset (use **Texel Density Checker**).

---

## 5. Contrato de Armas, Baús Rigados e Rig R6

- **Armas / Gears (`WeaponEquipper.luau` + `RaycastHitbox`):**
  - Toda Gear modelada no Blender deve ter um `Part`/`MeshPart` raiz **`Handle`** alinhado com a mão (`RightGripAttachment`) e `Attachment`s filhos nomeados:
    - `BladeBasePoint` e `BladeTipPoint` (para `Trail` e origem de VFX)
    - `MuzzlePoint` (para armas `Ranged` / cajados)
    - `DmgPoint_1`, `DmgPoint_2`, ... `DmgPoint_N` distribuídos ao longo da cabeça/lâmina para detecção precisa via `ReplicatedStorage.Packages.RaycastHitbox`.
- **Baús Gacha (`assets/blend/crates/`):**
  - Exportar com `Armature` simples (`Root`, `LidBone`, `LatchBone`) ou `PrimaryPart` + tampa separada pivotada na dobradiça para permitir `AnimationTrack` na cutscene de roll.
- **Compatibilidade R6 (Obrigatório):**
  - O projeto usa **rig 100% R6**. Nunca produza roupas/acessórios baseados em Layered Clothing (`WrapLayer`, `InnerCage`/`OuterCage` R15-only); valide proporção e folga contra o manequim **R6** em `blender_preview.py`.

---

## 6. Automação com Blender MCP & Add-ons Recomendados

- **MCP Server:** [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) (`mcp-for-blender` via PyPI) para construir *blockouts*, aplicar modificadores, posicionar luzes e disparar scripts `bpy` em tempo real.
- **Add-ons:** **RBX_Toolbox / Roblox Bridge**, **Auto-Rig Pro** (exportação Game Engine), **Bake Wrangler** (PBR em lote), **Texel Density Checker**, **Voxel Heat Diffuse Skinning**.
