---
name: blender-core
description: Fundação obrigatória para qualquer tarefa no Blender 5.3 (MCP ao vivo via mcp-for-blender ou fallback headless). Regras de Data API bpy 5.x, hierarquia de coleções, transform_apply, lookup seguro de nós e roteamento para modelagem, animação R6, VFX e Asset QA.
---

# Blender Core (5.3 + MCP Ao Vivo) — Catalog RNG

> **Base combinada:** [`EL4CTEO/blender-skills`](https://github.com/EL4CTEO/blender-skills) + [`arjun988/blender-skills`](https://github.com/arjun988/blender-skills) + [`LevyBytes/AI-SKILL-blender`](https://github.com/LevyBytes/AI-SKILL-blender)  
> **Ambiente ativo:** Blender **5.3.0** conectado via `mcp-for-blender` (`addon v2.1`).  
> **Fallback headless:** `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"` com `scripts/run_in_blender.py`.

---

## 1. Roteamento Obrigatório

| Tarefa | Skill Especializada |
|---|---|
| Gears, armas, itens, props, PBR/Toon e exportação `.fbx`/`.glb` para Roblox | `blender-modeling-roblox` |
| UV/Texel Density, Smart Materials, Baking Cycles (`SurfaceAppearance`), Geometry Nodes e otimização | `blender-pro-craft-roblox` |
| Criação/continuação de mapa, kits modulares de cenário, landmarks e montagem no Studio | `catalog-rng-map-building` (+ `blender-modeling-roblox`) |
| Mapas em estilo Studs (grid 1-stud, `MaterialVariant`, `SurfaceAppearance` 1-stud, bake HD) | `catalog-rng-stud-maps` (+ `catalog-rng-map-building`) |
| Animações **100% R6**, loops, retargeting, `roblox_animations` (`Cautioned`) | `blender-animation-r6` |
| VFX Meshes (slash/impacto/aura) e Flipbooks `1024×1024` `Grid4x4` | `blender-vfx-stylized` |
| **Portão obrigatório pré-entrega** (topologia, normais, z-fighting, `look`) | `blender-asset-qa` |

> **Nota sobre Áudio:** **SFX NÃO é produzido no Blender.** Para sons `.ogg` e `SoundManager.luau`, use `catalog-rng-sfx-upgrade`.

---

## 2. Execução via MCP Ao Vivo vs Headless

### Via MCP ao vivo (`blender` server)
- Use `get_scene_info` antes de alterar uma cena aberta, `execute_blender_code` em passos curtos e `look` para inspecionar.
- **Namespace isolado:** cada chamada `execute_blender_code` cria um namespace limpo — reimporte `bpy`, `bmesh` e scripts em toda chamada (é instantâneo porque ficam em `sys.modules`; use `importlib.reload(...)` apenas se editar o arquivo):
  ```python
  import sys, importlib
  sys.path.insert(0, r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\blender-asset-qa\scripts")
  import qa_check; importlib.reload(qa_check)
  print(qa_check.run(objects=["SM_MinhaArma"], profile="roblox"))
  ```
- **Proteção da cena do usuário:** em sessão ao vivo, **nunca** execute `bpy.ops.wm.read_factory_settings()`, nunca apague objetos que você não criou e salve cópia (`bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)`) antes de lotes destrutivos.

### Via Headless (quando o Blender ao vivo estiver fechado)
```powershell
python .agents/skills/blender-core/scripts/run_in_blender.py --expr "import bpy; print(len(bpy.data.objects))"
python .agents/skills/blender-core/scripts/run_in_blender.py --blend caminho.blend meu_script.py -- --save out.blend
```
Diagnóstico rápido do ambiente: `scripts/env_report.py`.

---

## 3. Regras Inegociáveis de Blender 5.3 (`bpy`)

1. **Data API antes de `bpy.ops`:** prefira `bpy.data`, `bmesh`, `mesh.attributes` e `foreach_get/set` com `numpy`. Operadores dependem de seleção e 3D View.
2. **Quando `bpy.ops` for inevitável:** use sempre `with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):` e valide retorno `{'FINISHED'}`.
3. **Isolamento de Edit Mode:** `ob.data` não atualiza enquanto em Edit Mode. Use `bmesh.from_edit_mesh`/`update_edit_mesh` ou mude para `OBJECT` antes de ler.
4. **Hierarquia obrigatória de coleções (`arjun988`):**
   - `COL_Reference` (manequim R6 e referências)
   - `COL_Blockout` (primitivas de proporção)
   - `COL_Cutters` (`display_type = 'WIRE'`, `hide_render = True`)
   - `COL_Geo` (geometria final, prefixo `SM_` / `SK_`)
   - `COL_Map_Blockout` / `COL_Map_Geo` (para cenas de mapa, kits modulares e landmarks)
   - `COL_Rig` (armature R6)
   - `COL_VFX` (meshes/flipbooks VFX)
5. **Nomes e Transforms:** **nunca** deixe nomes padrão (`Cube.001`). Renomeie na criação. **Sempre** aplique rotação e escala (`transform_apply(rotation=True, scale=True)`) antes de `Bevel`, `Boolean`, rigging, bake ou exportação.
6. **Nós e Enums seguros:** busque shader nodes por `n.type == "BSDF_PRINCIPLED"` (nunca por `n.name`, que muda conforme idioma). Descubra enums com `[i.identifier for i in T.bl_rna.properties[p].enum_items]`.
7. **Dados liberados & Evaluated:** após aplicar/remover modificadores ou deletar IDs, referências antigas quebram — guarde nomes antes. Use `ob.evaluated_get(depsgraph).to_mesh()` e sempre chame `.to_mesh_clear()` depois; chame `bpy.context.view_layer.update()` antes de ler `matrix_world`.

---

## 4. Quebras da API 5.x (Não Errar com Tutoriais Antigos)

- `action.fcurves` **não existe** → use slots/layers/channelbags ou `pb.keyframe_insert(..., frame=f)`.
- `scene.node_tree` → `scene.compositing_node_group`.
- `material.use_nodes` → **depreciado** (novos materiais já têm `node_tree`).
- `BLENDER_EEVEE_NEXT` → voltou a ser **`BLENDER_EEVEE`**.
- `Boolean` solver `FAST` → **`FLOAT`** (padrões recomendados: `EXACT` ou `MANIFOLD`).
- `bone layers` → **`armature.collections` (`BoneCollection`)**.
- Atributos de edge (4.0+/5.3): `bevel_weight_edge`, `crease_edge`, `sharp_edge` em `me.attributes` (em vez de `edge.bevel_weight`).
- Detalhes completos e snippets validados:
  - [`references/api-changes-5x.md`](references/api-changes-5x.md)
  - [`references/bpy-patterns.md`](references/bpy-patterns.md)
