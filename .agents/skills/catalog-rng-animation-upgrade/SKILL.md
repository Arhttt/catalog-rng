---
name: catalog-rng-animation-upgrade
description: >-
  Use this skill when creating, retargeting, or upgrading character/weapon/crate
  animations and Luau game feel in Catalog RNG (29 Gears M1/M2/Skills, R6
  locomotion, mocap/Mixamo retargeting in Blender, Keyframe Markers, Hitstop,
  springs, ShapecastHitbox, and Mythic/Godly/Impossible RNG cutscenes & UI
  roll-strip springs). Do NOT use for static 3D asset modeling, VFX
  flipbooks/shaders (use catalog-rng-vfx-upgrade), or SFX/audio pipelines (use
  catalog-rng-sfx-upgrade).
---

# Catalog RNG — Animation & Game Feel Upgrade Pipeline

> **Complementaridade (não duplique):** Consulte primeiro os padrões internos em
> [`blender-animation-r6`](../blender-animation-r6/SKILL.md)
> (Blender 5.3 channelbags, `QUATERNION`, curvas Bezier, `loop_check` e `bake_action`),
> [`docs/skills/combat/gears-vfx-and-animations.md`](../../docs/skills/combat/gears-vfx-and-animations.md)
> (matriz das 29 Gears e regras Motor6D R6) e
> [`blender-asset-qa`](../blender-asset-qa/SKILL.md)
> (Asset QA & Preview Gate obrigatório via MCP `look`).

---

## 1. Stack Recomendada (Verificada no GitHub)

| Repositório | Função Exata na Pipeline | Requisitos / Notas |
| --- | --- | --- |
| [`Cautioned/Blender-Animations-Plugin`](https://github.com/Cautioned/Blender-Animations-Plugin) (⭐ 123 · GPL-3.0) | Bridge Blender ↔ Roblox Studio para importar rigs R6/R15 reais e exportar keyframes | Windows · Blender + Studio Plugin |
| [`Rokoko/rokoko-studio-live-blender`](https://github.com/Rokoko/rokoko-studio-live-blender) (⭐ 523 · LGPL-3.0) | Retargeting gratuito Mixamo / BVH / SMPL → rigs R6 e R15 com presets salvos | Windows · Blender Add-on |
| [`shteeve3d/blender-wiggle-2`](https://github.com/shteeve3d/blender-wiggle-2) (⭐ 1,037 · GPL-3.0) | Física de mola (*secondary motion*) em capas, fitas, acessórios e baús Gacha com bake 1-clique | Windows · Blender Add-on |
| [`zju3dv/GVHMR`](https://github.com/zju3dv/GVHMR) (⭐ 2,315) / [`freemocap/freemocap`](https://github.com/freemocap/freemocap) (⭐ 10,889) | Video-to-Mocap opcional offline (`GVHMR` apenas pesquisa; `freemocap` **AGPL-3.0**, exige 2–3 câmeras calibradas + Charuco + detector `MediaPipe` para gerar `.blend`; 1 câmera gera profundidade 0; não recomendado para espadas rápidas) | `GVHMR`: NVIDIA ≥ 8 GB VRAM · `freemocap`: CPU ok em `../CatalogRNG_Tools/` |
| Unreal Engine Headless Export (`export_clip.py` opcional) + [`Fab.com`](https://www.fab.com) | Extração de clipes licenciados (`Fab Standard License` utilizável fora da Unreal) para JSON (`[px,py,pz,qx,qy,qz,qw]`) antes de `compile_r6_anim_clip.py` | Fica fora do repo (`../CatalogRNG_Tools/`); checar EULA por pack |
| [`fraktality/spr`](https://github.com/fraktality/spr) (⭐ 148 · MIT) & [`dphfox/Fusion`](https://github.com/dphfox/Fusion) (⭐ 825 · MIT) | Molas harmônicas para `RollStripBuilder`, revelação `Mythic+`, câmera FOV e sway (`spr` já ativo em `Packages/`) | Luau / Rojo |
| [`Sleitnick/RbxUtil`](https://github.com/Sleitnick/RbxUtil) (⭐ 480 · MIT) | `Trove` (já ativo em `Packages/`) para limpeza determinística de hitstop e conexões | Luau / Rojo |

---

## 2. Instalação e Setup Rápido (Windows / Blender / Rojo)

### A. Blender Add-ons
1. Baixe os `.zip` de release no GitHub (`Blender-Animations-Plugin`, `rokoko-studio-live-blender`, `blender-wiggle-2`).
2. No Blender: **Edit → Preferences → Add-ons → Install from Disk...** e ative os três na barra lateral (`N`).

### B. Projeto Roblox (`Packages/` + Rojo)
Os pacotes ativos autorizados pelo [`CLAUDE.md`](../../../CLAUDE.md) em `src/ReplicatedStorage/Packages/` são **`Trove`**, **`ObjectCache`**, **`spr`** e **`LightningBeams`** (não adicione uso de `Promise`, `RaycastHitbox`, `ShapecastHitbox` ou `Spring.luau`):
```powershell
rojo build -o CatalogRNG.rbxlx
```

### C. Mocap / Extração Externa (Opcional, fora do repo em `../CatalogRNG_Tools/`)
```powershell
# FreeMoCap (AGPL-3.0, uso exclusivamente externo; exige detector MediaPipe para gerar .blend)
uv venv .venv-mocap; .\.venv-mocap\Scripts\Activate.ps1; uv pip install freemocap
```

---

## 3. Fluxo de Trabalho End-to-End (Catalog RNG)

1. **Rig-Alvo Oficial (100% R6 para Personagens):**
   - Personagens de combate e locomoção usam exclusivamente **R6** (`LocomotionController.luau`, `GearVisualService.luau`, `assets/scripts/build_linked_sword_fk_r6.py`) com FK puro e conjugação `c0Rot:Inverse() * R * c0Rot` (nunca gere animações R15 para jogadores).
   - Rigs customizados são usados apenas para **Baús Gacha** ou props especiais importados via `Cautioned/Blender-Animations-Plugin`.
2. **Captura ou Base de Movimento (Blender):**
   - *Manual/FK (recomendado para golpes rápidos 0.35–0.65s):* crie 5 poses (`Guard → Anticipation → Contact → Follow-Through → Recovery`) como em `assets/scripts/build_linked_sword_fk_r6.py`.
   - *Mixamo/Mocap:* importe FBX/BVH e use **Rokoko Retargeting** ou `retarget_mixamo_to_r6.py` para mapear para o rig **R6**; limpe giros de >140° entre keyframes vizinhos.
   - *Secondary Motion:* aplique **Wiggle 2** em ossos de capa, fita ou tampa de baú e clique em **Bake Wiggle to Keyframes** antes de exportar.
3. **Preview Gate Obrigatório (ANTES de exportar `.fbx`):**
   ```powershell
   blender --background "assets/blend/animations/<acao>.blend" --python "assets/scripts/blender_preview.py" -- --mode anim --name <acao> --frames 8
   ```
   Verifique a folha PNG em `assets/previews/animations/<acao>/` (pés sem deslizar, zero clipping no torso, mesma frente `-Y` → `-Z` do Roblox) e aguarde aprovação visual do usuário.
4. **Exportação e Markers no Studio:**
   - Exporte `.fbx` via `assets/scripts/blender_export_roblox.py` ou compile para `src/ReplicatedStorage/Utility/GearAnimClips/` (preferido para combate armado R6).
   - Quando usar `AnimationTrack` (ex.: cutscenes, baús ou combate desarmado), adicione os `KeyframeMarker`s oficiais (`Windup`, `HitStart`, `VFX`, `SFX`, `Hitstop`, `HitEnd`) definidos em [`blender-animation-r6`](../blender-animation-r6/SKILL.md).

### 3B. Pipeline Data-Driven R6 (FBX / Unreal JSON / Blender → Clearance QA → `GearAnimClips`)
1. **Ingestão & Retargeting R6 (`assets/scripts/compile_r6_anim_clip.py`):**
   - Aceita `.fbx` (Mixamo/Fab), `.json` (exportação headless Unreal: `[px,py,pz,qx,qy,qz,qw]`) ou presets multi-frame no Blender (`--build-all-melee`).
   - Mapeia estritamente os 6 ossos R6 (`Torso`, `Head`, `RightArm`, `LeftArm`, `RightLeg`, `LeftLeg`) + pulsos virtuais `RightGearGrip`/`LeftGearGrip`, preservando continuidade de quaternions e clamp de `RootJoint`. **Proibido** gerar alvos R15 ou IK de cotovelo.
2. **Passe Automatizado Anti-Clipping (`run_blade_clearance_qa`):**
   - Testa o segmento da lâmina (`BladeBase -> BladeTip`) contra as caixas orientadas (OBBs) de `Torso` e `Head` R6 frame a frame, aplicando ajuste conservador em ombro/pulso e gravando `blade_clip_frames_before` / `blade_clip_frames_after` no `qa_report.json`.
3. **Preview Gate & Compilação Compacta:**
   - Gera `.blend` e folha PNG via `blender_preview.py --mode anim --frames 8`; somente após inspeção visual compila para `src/ReplicatedStorage/Utility/GearAnimClips/` em 10–16 amostras/golpe (`Cues` normalizados + `HitTimeFrac` compartilhado com `CombatService.luau`).
5. **Integração Luau (`--!strict`):**
   - Clipes armados são amostrados por `GearAnimRegistry` + `LocomotionController` (mantendo `PlayingTrackCountWhileArmed == 0`); hitbox permanece 100% server-side (`GetPartBoundsInBox` em `CombatService.luau`).

---

## 4. Receitas & Templates Prontos

### Receita 1 — Bake de Secondary Motion em Lua/Python (`bpy` + Wiggle 2) para Baús/Acessórios
```python
import bpy

# Garante que todas as bones com Wiggle 2 ativado sejam convertidas em keyframes reais antes do .fbx
arm = bpy.data.objects["GachaCrate_Rig"]
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
bpy.ops.pose.select_all(action="SELECT")
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 45
if hasattr(bpy.ops, "wiggle") and hasattr(bpy.ops.wiggle, "bake"):
    bpy.ops.wiggle.bake()
bpy.ops.nla.bake(frame_start=1, frame_end=45, only_selected=True, visual_keying=True, bake_types={"POSE"})
```

### Receita 2 — Sync de `AnimationTrack` Markers + `Trove`-Safe Hitstop (`--!strict` Luau)
```luau
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Packages = ReplicatedStorage:WaitForChild("Packages")
local Trove = require(Packages:WaitForChild("Trove"))

export type MarkerHandlers = {
	OnHitStart: (() -> ())?,
	OnVFX: (() -> ())?,
	OnSFX: (() -> ())?,
	OnHitEnd: (() -> ())?,
}

local function playSyncedCombatTrack(track: AnimationTrack, speed: number, handlers: MarkerHandlers): any
	local clean = Trove.new()
	clean:Connect(track:GetMarkerReachedSignal("HitStart"), function()
		if handlers.OnHitStart then handlers.OnHitStart() end
	end)
	clean:Connect(track:GetMarkerReachedSignal("VFX"), function()
		if handlers.OnVFX then handlers.OnVFX() end
	end)
	clean:Connect(track:GetMarkerReachedSignal("SFX"), function()
		if handlers.OnSFX then handlers.OnSFX() end
	end)
	clean:Connect(track:GetMarkerReachedSignal("HitEnd"), function()
		if handlers.OnHitEnd then handlers.OnHitEnd() end
	end)
	clean:Connect(track:GetMarkerReachedSignal("Hitstop"), function(param: string?)
		local dur = math.clamp(tonumber(param) or 0.06, 0.03, 0.12)
		local resumeSpd = if track.Speed > 0.05 then track.Speed else speed
		track:AdjustSpeed(0)
		clean:Add(task.delay(dur, function()
			if track.IsPlaying then
				track:AdjustSpeed(resumeSpd)
			end
		end))
	end)
	clean:Connect(track.Stopped, function()
		clean:Destroy()
	end)
	track:Play(0.06, 1.0, speed)
	return clean
end
```

### Receita 3 — Cutscene de Revelação RNG + Roleta com `spr` e `Promise` (`--!strict` Luau)
```luau
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Packages = ReplicatedStorage:WaitForChild("Packages")
local spr = require(Packages:WaitForChild("spr"))
local Promise = require(Packages:WaitForChild("Promise"))

-- Anima card de raridade Mythic/Godly/Impossible com overshoot orgânico sem TweenService engessado
local function popRarityCard(card: GuiObject, accentColor: Color3)
	card.Visible = true
	card.Size = UDim2.fromScale(0.18, 0.18)
	spr.target(card, 0.58, 16, {
		Size = UDim2.fromScale(0.42, 0.48),
	})
	local stroke = card:FindFirstChildOfClass("UIStroke")
	if stroke then
		spr.target(stroke, 0.75, 14, { Color = accentColor, Thickness = 3 })
	end
	return Promise.delay(0.85):andThen(function()
		spr.target(card, 0.85, 12, { Size = UDim2.fromScale(0.38, 0.44) })
	end)
end
```

---

## 5. Checklist de Qualidade, Performance & Armadilhas

- [ ] **Preview Gate cumprido:** Preview renderizado em `assets/previews/animations/<nome>/` e aprovado pelo usuário antes do `.fbx`.
- [ ] **Paridade de Eixos R6/R15:** Personagem no Blender encara `-Y` (frente Roblox `-Z`); nunca exporte ações Mixamo sem checar rotação de `Torso`/`RootJoint` (`+180°` se vier virado).
- [ ] **FK Puro em Combate Rápido:** Evite IK para golpes de 0.35–0.65s (IK pode girar ombros em `160°` em 1 frame). Limite giros de torso consecutivos a `<= 140°` entre keyframes para `CFrame:Lerp` não inverter o arco.
- [ ] **Idle Armado não congela pernas:** Quando o player anda com uma Gear equipada (`CombatIdle` / `SwordIdle`), mantenha prioridades coerentes (`Idle < Movement < Action2..4`) ou anime só tronco/braços para o `Walk`/`Run` dominar as pernas.
- [ ] **Zero Travamento de Hitstop:** Sempre embrulhe `track:AdjustSpeed(0)` e `task.delay` em `Trove` ligado a `Humanoid.Died` e `track.Stopped` para nunca deixar a animação congelada em `0`.
- [ ] **Licença & Proveniência Registradas:** Packs do Fab/Mixamo ou capturas FreeMoCap devem ter origem e licença (ex.: `Fab Standard License` utilizável fora da Unreal) gravadas em `qa_report.json`.
- [ ] **Zero Clipping Severo Lâmina × Corpo (`blade_clip_frames_after == 0`):** Validar `run_blade_clearance_qa` antes do Preview Gate.
- [ ] **Orçamento Mobile (`GearAnimClips`):** Clipe compilado `<= 4 KB` por golpe (`<= 120 KB` total), compartilhado por `AnimFamily` e zero alocação de tabelas no `Stepped`.
- [ ] **Padrão Luau Estreito (`CLAUDE.md`):** `--!strict`, `task.*` apenas, `game:GetService(...)`, **zero** union de literais numéricos (`1 | 2` quebra typecheck — use `number`), servidor autoritativo em `CombatService.luau` (`GetPartBoundsInBox`).
