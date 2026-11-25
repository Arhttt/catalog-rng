---
name: catalog-rng-vfx-upgrade
description: >-
  Use this skill when designing, baking, packing, or optimizing VFX in Catalog
  RNG: procedural shape-by-shape drawing via PhotoCraft MCP or Python scripts,
  4-white-layer decoupled assets (Rim, Body, Hot Core, Glow), 4x4 tapered
  flipbooks with edge_hits >= 4px QA, custom 3D VFX meshes, procedural slash/rune
  textures (Material Maker), Effekseer + ImageMagick alpha-bleed + pack_flipbook.py,
  ObjectCache pooling, Lightning-Beams, and RNG rarity auras/reveals
  (Mythic/Godly/Impossible). Do NOT use for character rigging or keyframe
  animation (use catalog-rng-animation-upgrade), SFX/audio (use
  catalog-rng-sfx-upgrade), or editing world/map modules (out of scope).
---

# Catalog RNG — VFX, Flipbooks & Pooling Upgrade Pipeline

> **Complementaridade (não duplique):** Siga sempre a arquitetura de 5 camadas,
> orçamento de triângulos e regras de `ImpactFrame` descritas em
> [`docs/skills/blender/blender-vfx.md`](../../docs/skills/blender/blender-vfx.md),
> as texturas anti-torção de [`VFXTextures.luau`](../../../src/ReplicatedStorage/Utility/VFXTextures.luau) e
> [`docs/skills/combat/gears-vfx-and-animations.md`](../../docs/skills/combat/gears-vfx-and-animations.md),
> e o Preview Gate em [`docs/skills/blender/blender-preview.md`](../../docs/skills/blender/blender-preview.md).

---

## 1. Stack Recomendada (Verificada no GitHub)

| Repositório | Função Exata na Pipeline | Requisitos / Notas |
| --- | --- | --- |
| [`effekseer/Effekseer`](https://github.com/effekseer/Effekseer) (⭐ 2,133 · MIT) | Criação rápida de VFX estilo anime (cortes, explosões, auras) exportando PNG sprite sheet direto | Windows Standalone · CPU |
| [`RodZill4/material-maker`](https://github.com/RodZill4/material-maker) (⭐ 6,299 · MIT) | Geração procedural de máscaras de slash, runas, *dissolve noise*, *ShockRing* e PBR | Windows Standalone · GPU leve |
| [`ImageMagick/ImageMagick`](https://github.com/ImageMagick/ImageMagick) (⭐ 17,924) | CLI para **alpha-bleed** (elimina borda preta de transparência no Roblox) e montagem `4×4`/`8×8` | Windows CLI (`winget`) |
| [`Pyseph/ObjectCache`](https://github.com/Pyseph/ObjectCache) (⭐ 20 · MIT) | Pooling ultrarrápido de `Part`/`MeshPart` de VFX via `workspace:BulkMoveTo` (sucessor do antigo `PartCache`) | Luau / Rojo |
| [`SamyBlue/Lightning-Beams`](https://github.com/SamyBlue/Lightning-Beams) (⭐ 87 · MIT) | Raios Bézier com ruído Perlin para `Hyperlaser`, `Speed Coil`, `Azure Periastron` e auras `Godly+` | Luau / Rojo |
| [`AlexanderLindholt/TweenPlus`](https://github.com/AlexanderLindholt/TweenPlus) (⭐ 23 · MIT) | Tweens em `RenderStepped` para `NumberRange`, `ColorSequence` e atributos de shader fake | Luau / Rojo |

---

## 2. Instalação e Setup Rápido (Windows / Wally)

```powershell
# 1. Ferramentas nativas Windows (Effekseer + Material Maker + ImageMagick)
winget install ImageMagick.ImageMagick
# Baixe os releases ZIP portáteis para ferramentas gráficas:
# - Effekseer:       https://github.com/effekseer/Effekseer/releases
# - Material Maker:  https://github.com/RodZill4/material-maker/releases

# 2. Dependências Python já suportadas por assets/scripts/pack_flipbook.py
uv pip install pillow
```
Para Luau/Rojo, adicione [`Pyseph/ObjectCache`](https://github.com/Pyseph/ObjectCache) e [`SamyBlue/Lightning-Beams`](https://github.com/SamyBlue/Lightning-Beams) em `src/ReplicatedStorage/Packages/` (ou via `wally.toml`) e valide com `rojo build -o CatalogRNG.rbxlx`.

---

## 3. Fluxo de Trabalho End-to-End (Catalog RNG)

1. **Texturas & Máscaras (`Material Maker` / `Effekseer` / `Blender`):**
   - **Slash / Beam / Runas:** crie máscaras em escala de cinza com borda macia (`U` = ao longo do corte, `V` = largura) no **Material Maker** (`1024×1024` máx.).
   - **Flipbooks Animados (`Grid4x4` ou `Grid8x8`):** anime o efeito no **Effekseer** ou **Blender** (`Film > Transparent`), exporte 16 ou 64 PNGs ou uma folha `4×4`/`8×8`.
2. **Pós-processo Anti-Borda Preta + Empacotamento (`ImageMagick` + `pack_flipbook.py`):**
   - Aplique *alpha-bleed dilation* nos frames antes de empacotar para evitar auréola escura em filtragem bilinear no Roblox, e limite o resultado final a `1024×1024 px`.
3. **Preview Gate Obrigatório (ANTES do upload para o Studio):**
   - Salve em `assets/flipbooks/` ou `assets/blend/vfx/`, rode `blender_preview.py --mode vfx --name <efeito>` e valide visualmente na página `http://127.0.0.1:8765/`.
4. **Runtime Sem Lag no Roblox (`VFXHelper`, `VFXTextures`, `CombatWeaponVFX`):**
   - Use **Meshes VFX pooled via `ObjectCache`** + **`Beam`s anti-torção (`CFrame.fromMatrix`)** + **`Lightning-Beams`** para eletricidade + **`ImpactFrame` protegido por `Trove`** em Finishers e cutscenes `Mythic+`.

---

## 3B. Pipeline Procedural por Código + 4 Camadas Brancas + Flipbook `4×4` (Baseado em PhotoCraft MCP)

> Referência completa: [`references/photocraft-mcp-and-4layer-spec.md`](./references/photocraft-mcp-and-4layer-spec.md) · Validador QA: [`templates/edge_hits_qa.py`](./templates/edge_hits_qa.py).

Quando precisar de máscaras e flipbooks anime altamente legíveis **sem depender de geradores de imagem flat** (que produzem stickers chapados difíceis de recolorir):

1. **Desenhe Forma-a-Forma com Código / MCP (nunca geração flat):**
   - Conecte ao editor open-source [`storytold/photocraft`](https://github.com/storytold/photocraft) via MCP (`layer.new.layer`, `path.set` via âncoras JSON `[{"anchor":[x,y]}]`, `filter.blur.gaussianBlur`) ou use um script Python determinístico (`random.Random` + `Pillow`) em `assets/scripts/`.
   - **Regras obrigatórias de forma:** assimetria intencional (cabeça espessa, cauda longa afilada), curva contínua sem quebras estranhas, rasgos internos alinhados ao fluxo do arco (nunca "degraus quadrados" tipo mordida) e **pontas afinadas (`tapered ends`) em 100% dos frames** (proibido `flat ends`).
2. **Separe em 4 Camadas Brancas Puras (`1024×1024`, `#FFFFFF` + Alpha):**
   - `Rim` (borda recortada / fios) · `Body` (massa principal + rasgos internos) · `Hot Core` (faixa central estreita de brilho máximo) · `Glow` (halo suavizado por Gaussian Blur).
   - Como todas são brancas, **1 único conjunto de 4 assets alimenta todas as 29 Gears e 8 Raridades** (`WeaponsData` / `Rarities`), colorindo cada camada independentemente em runtime.
3. **Expanda para Flipbook `4×4` (16 Frames = `256×256` por célula):**
   - Frames `0–7`: *Grow In* (crescimento da cauda até a ponta) · Frames `8–9`: *Hold* · Frames `10–15`: *Break Apart* (fragmentação em fios).
4. **Valide Margem com `edge_hits_qa.py` ANTES do Alpha-Bleed:**
   ```powershell
   python .agents/skills/catalog-rng-vfx-upgrade/templates/edge_hits_qa.py `
     --input assets/flipbooks/slash_body_4x4.png --grid 4 --margin 4
   ```
   Deve imprimir **`edge hits: none` (`exit 0`)**. Isso impede caixas quadradas visíveis no jogo e vazamento entre quadros vizinhos.
5. **Regra Anti-Moderação Roblox (Cor Vermelha) & Consistência com o Mapa Fixo:**
   - **Vermelho é permitido apenas como:** `Glow`, `Flame` ou `Smoke`. **Nunca** desenhe gotículas ou respingos vermelhos (risco de moderação `403` por parecer sangue).
   - O mapa atual (`Services/World/*`, `WorldSetup`, `WorldAnimator`) é **fixo e intocável** (tons claros, verde-azulado, madeira): mantenha contraste suficiente via camada `Rim`/contorno escuro em habilidades de combate e alinhe cores de destaque à tabela [`Rarities.luau`](../../../src/ReplicatedStorage/Config/Rarities.luau).
   - Todo asset gerado por IA/código deve registrar ferramenta, prompt e licença comercial em `asset_provenance_qa.json` (ver [`catalog-rng-quality-review`](../catalog-rng-quality-review/SKILL.md)) e passar pelo Preview Gate em **rig R6** antes de entrar no Studio.

---

## 4. Receitas & Templates Prontos

### Receita 1 — Alpha-Bleed + Empacotamento `1024×1024` (`ImageMagick` + `pack_flipbook.py`)
```powershell
$rawFrames = "assets/previews/vfx/mythic_burst_frames"
$cleanFrames = "assets/previews/vfx/mythic_burst_bleed"
New-Item -ItemType Directory -Force -Path $cleanFrames | Out-Null

# Dilata a cor dos pixels opacos para os pixels transparentes vizinhos (fim do contorno preto no Roblox!)
Get-ChildItem "$rawFrames\*.png" | ForEach-Object {
    magick $_.FullName `
        "(" +clone -alpha extract ")" `
        "(" -clone 0 -alpha off -morphology Dilate Disk:3 ")" `
        -delete 0 -swap 0,1 -compose CopyOpacity -composite `
        "$cleanFrames\$($_.Name)"
}

python assets/scripts/pack_flipbook.py `
    --input $cleanFrames `
    --output assets/flipbooks/mythic_burst_4x4.png `
    --grid 4 --size 1024
```

### Receita 2 — Pool de VFX Zero-GC com `ObjectCache` + `BulkMoveTo` (`--!strict` Luau)
```luau
--!strict
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Packages = ReplicatedStorage:WaitForChild("Packages")
local ObjectCache = require(Packages:WaitForChild("ObjectCache"))

local VFXPool = {}

local function createMeshTemplate(meshId: string): MeshPart
	local m = Instance.new("MeshPart")
	m.Name = "PooledVFXSlash"
	m.Anchored = true
	m.CanCollide = false
	m.CanQuery = false
	m.CanTouch = false
	m.CastShadow = false
	m.DoubleSided = true
	m.Material = Enum.Material.Neon
	-- Para MeshId real importado do Blender, clone o template pré-carregado de ReplicatedStorage
	m.Size = Vector3.new(4, 0.4, 4)
	return m
end

function VFXPool.NewCache(template: BasePart, prewarmCount: number)
	local folder = Instance.new("Folder")
	folder.Name = "PooledVFX_" .. template.Name
	folder.Parent = workspace
	return ObjectCache.new(template, prewarmCount, folder)
end

function VFXPool.SpawnCrescent(cache: any, originCF: CFrame, color: Color3, duration: number)
	local part = cache:GetPart(originCF) :: BasePart
	part.Color = color
	part.Transparency = 0.15
	part.Size = Vector3.new(3.2, 0.3, 3.2)

	local tw = TweenService:Create(part, TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		CFrame = originCF * CFrame.Angles(0, math.rad(75), 0),
		Size = Vector3.new(6.8, 0.15, 6.8),
		Transparency = 1,
	})
	tw:Play()
	task.delay(duration + 0.02, function()
		if part.Parent then
			cache:ReturnPart(part)
		end
	end)
end

return VFXPool
```

### Receita 3 — Impact Frame + Flash de Raridade Seguro (`Trove`-Guarded, `--!strict` Luau)
```luau
--!strict
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Packages = ReplicatedStorage:WaitForChild("Packages")
local Trove = require(Packages:WaitForChild("Trove"))

local function triggerRarityImpactFrame(rarityTint: Color3, invertSecondFrame: boolean)
	local clean = Trove.new()
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "CatalogRNG_ImpactFrame"
	cc.Saturation = -1
	cc.Contrast = 0.9
	cc.Brightness = 0.16
	cc.Parent = Lighting
	clean:Add(cc)

	clean:Add(task.delay(0.032, function()
		if not cc.Parent then return end
		if invertSecondFrame then
			cc.Contrast = -1.75
			cc.TintColor = rarityTint
			task.wait(0.026)
		end
		clean:Destroy()
	end))

	-- Failsafe absoluto: nunca deixa a tela do jogador presa em P&B
	clean:Add(task.delay(0.18, function()
		clean:Destroy()
	end))
end
```

---

## 5. Checklist de Qualidade, Performance & Armadilhas

- [ ] **Orçamento Rígido:** Mesh VFX `<= 1.500` triângulos, Flipbook `<= 1024×1024 px` (`Grid4x4` ou `Grid8x8`), máximo de `<= 40` partículas emitidas por burst de skill para não derrubar mobile.
- [ ] **Alpha-Bleed Obrigatório:** Nunca exporte texturas com fundo preto/branco sem dilatar a cor nas bordas transparentes (senão aparece contorno escuro feio em volta da fumaça/corte).
- [ ] **Margem `edge_hits >= 4px` Validada:** Rodar `edge_hits_qa.py` na folha `1024×1024` e em todas as células `4×4` (`edge hits: none`).
- [ ] **Regra Anti-Sangue no Vermelho & Proveniência:** Nenhum respingo/gotícula em assets vermelhos; origem/licença registrada em `asset_provenance_qa.json`; compatibilidade verificada em **rig R6** sem propor alterações no mapa.
- [ ] **Propriedades de Segurança em Peças Efêmeras:** `Anchored = true`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false`.
- [ ] **Zero Vazamento:** Toda corrotina, `RenderStepped`, `Beam` ou `ColorCorrectionEffect` deve estar registrada em `Trove` ou `Debris:AddItem`.
- [ ] **Pós-Processamento Sob Controle:** Mantenha `BloomEffect.Threshold >= 1.05` (não estoure o brilho da UI/Lobby).
- [ ] **Preview Gate Respeitado:** Nenhum mesh VFX ou flipbook entra em produção sem passar por `assets/previews/vfx/` e aprovação do usuário.
