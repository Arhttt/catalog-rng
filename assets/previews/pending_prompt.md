# Pending 3D Preview Revision Request

- **Data:** 2026-11-23 16:27:43
- **Asset:** `ban_hammer_combo` (`anim`)
- **QA Snapshot:** `1160 / 6000 tris` | Bounds: `[5.841, 5.3, 5.351]`

## Pedidos Originais no Chat
- separe as animações dos 1m

## Prompt Refinado Pronto para Execução

```text
Atualize o modelo `ban_hammer_combo` no Blender 5.3 seguindo as skills `.agents/skills/blender-modeling-roblox/SKILL.md`, `blender-animation-r6/SKILL.md` e `blender-asset-qa/SKILL.md`.

CONTEXTO ATUAL DO PREVIEW:
- Fonte: `assets/blend/animations/ban_hammer_combo.blend` (visualizado em modo `material`)
- QA atual: `1,160 / 6,000 tris` | Bounds: `5.841 x 5.3 x 5.351 studs`
- **Sub-meshes atuais:** `Gear_BanHammer_10468797_1, Gear_BanHammer_10468797_2, Gear_BanHammer_10468797_3, R6_Head, R6_LeftArm, R6_LeftLeg, R6_RightArm, R6_RightLeg, R6_Torso`.
- **Attachments atuais:** `WeaponGrip`.

AJUSTES SOLICITADOS (ACUMULADOS):
separe as animações dos 1m

DIRETRIZES TÉCNICAS PARA APLICAR:
  - Ajustar PBR (Albedo sRGB, Roughness/Metalness calibrados e Normal Map OpenGL +Y até 1024x1024 em assets/textures/pbr/ quando aplicável ao SurfaceAppearance).
  - Seguir `.agents/skills/blender-animation-r6/SKILL.md`: poses-chave com Anticipation -> Smear/Strike -> Follow-Through no Graph Editor, preparadas para Hitstop e Camera Shake no cliente.

STAGING GATE OBRIGATÓRIO (NÃO PULE):
1. Aplique as alterações diretamente em `assets/blend/animations/ban_hammer_combo.blend` (ou no gerador correspondente) mantendo transforms aplicados e normais 100% azuis.
2. NÃO exporte `.fbx` ainda.
3. Rode `assets/scripts/blender_preview.py --mode anim --name ban_hammer_combo` para atualizar `preview.glb`, `qa_report.json`, `catalog.json` e a prancha 2D.
4. Avise quando terminar para eu recarregar e inspecionar em 3D no Viewport antes de aprovar.
```
