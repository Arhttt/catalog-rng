---
name: blender-animation-r6
description: Especialista em animação 100% R6 no Blender 5.3 via MCP ao vivo ou headless. Cobre Actions por slots/channelbags (API 5.x), curvas Bezier/Game Feel, loop_check, bake_action, retargeting e integração com addon roblox_animations (Cautioned) e GearAnimClips.
---

# Animação R6 no Blender 5.3 — Catalog RNG

> **Pré-requisito:** carregue `blender-core`. Use `blender-asset-qa` para review visual (`look(mode="frames")`).  
> **Base combinada:** `EL4CTEO/blender-skills` (`blender-animation`) + `arjun988/blender-skills` (`animation`) + [`Cautioned/Blender-Animations-Plugin`](https://github.com/Cautioned/Blender-Animations-Plugin).

---

## 1. Regras Inegociáveis R6 do Projeto

- **Hierarquia Oficial R6 (proibido ossos R15):**
  `HumanoidRootPart` → `Torso` → `{Head, Right Arm, Left Arm, Right Leg, Left Leg}` (+ eventual osso auxiliar de `Gear/Handle` somente se não quebrar o export R6).
- **Proibido animar escala de osso (`scale`):** o Roblox ignora ou quebra escala de osso R6. Anime apenas `location` (raiz/quadril desconectado) e **`rotation_quaternion`** (`QUATERNION` evita gimbal lock; converta com `pb.convert_rotation_mode("QUATERNION", bake=False)`).
- **Locomoção Base Congelada:** não altere `assets/blend/animations/r6_locomotion.blend` nem as animações base de andar/correr/respirar sem ordem explícita do dono do projeto.
- **Addon no Blender 5.3:** o plugin `roblox_animations` (`Cautioned`) já está instalado em `Blender\5.3\scripts\addons\roblox_animations` para import/export direto com o plugin *RBXMonkey / Blender Animations* no Roblox Studio.

---

## 2. Modelo de Dados Blender 5.3 (Actions & Channelbags)

- **`action.fcurves` NÃO existe no Blender 5.x!**
- Uma `Action` possui **slots** (um por objeto/armature) e **layers → strips → channelbags → F-curves**.
- Para chavear em Python sem erro:
  ```python
  from bpy_extras import anim_utils
  scene.frame_set(f)  # SEMPRE ajuste o frame antes de alterar pb.matrix ou keyframe_insert!
  pb.rotation_mode = "QUATERNION"
  pb.rotation_quaternion = q
  pb.keyframe_insert("rotation_quaternion", frame=f)
  # Para acessar F-curves manualmente em 5.3:
  slot = act.slots.get(f"OB{arm.name}") or act.slots.new(id_type="OBJECT", name=arm.name)
  cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
  ```

---

## 3. Pipeline de Qualidade (Estilo Estúdio, Sem Animação Robótica)

1. **Blocking (`CONSTANT`):** marque as poses-chave nos frames principais (Windup/Antecipação, Impacto/Swing, Follow-through, Recuperação) com `30 fps` (`scene.render.fps = 30`).
2. **Breakdowns:** adicione *in-betweens* definindo **arcos claros** na ponta da arma e inclinação de `Torso` + contrapeso do `Left Arm` (nunca anime só o `Right Arm`!).
3. **Spline & Spacing (`BEZIER`):** mude para `BEZIER` (`AUTO_CLAMPED` para evitar overshoot acidental) e ajuste o espaçamento no Graph Editor: **windup lento → golpe explosivo (2–4 frames) → overshoot leve → recuperação suave**.
4. **Polish:** adicione *overlap* (cabeça e torso chegando 1–2 frames depois/antes do braço), *moving holds* (nenhuma pose 100% congelada) e estabilidade de pés no chão (`Right Leg`/`Left Leg`).
5. **Review obrigatório via MCP:** execute `look(mode="frames", frame_count=8)` para inspecionar a silhueta em movimento antes de exportar.

---

## 4. Scripts de Produção (`scripts/`)

- **Checagem de Loop (Idles, Loops, Auras):** garante frame final == frame inicial sem *pop* ou engasgo:
  `scripts/loop_check.py -- --object RIG_R6 --action Idle [--fix]`
- **Bake de Control Rig/IK → Skeleton R6 Limpo:** gera 1 action limpa por clipe + NLA strip com `fake_user = True` e muta constraints após o bake:
  `scripts/bake_action.py -- --source RIG_Control --target RIG_Export --actions Swing1 Swing2`
- **Retargeting (BVH / Mixamo → R6):** transfere delta de rotação mundial respeitando a pose de repouso:
  `scripts/retarget.py -- --source Mocap --target RIG_R6 --map auto --name MeuClip`
- **Integração no Projeto:** salve o `.blend` em `assets/blend/animations/<nome>.blend`, exporte `.fbx`/keyframes pelo `roblox_animations` ou sincronize os ângulos de keyframe em `src/ReplicatedStorage/Utility/GearAnimClips/` + `GearAnimRegistry.luau` com marcadores (`Windup`, `HitStart`, `VFX`, `HitEnd`, `Recover`).
