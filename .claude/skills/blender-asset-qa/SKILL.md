---
name: blender-asset-qa
description: Portão obrigatório de qualidade (QA) para qualquer malha, textura ou animação criada/editada no Blender 5.3 antes de exportar para Roblox. Detecta z-fighting, peças soltas, normais invertidas, não-manifold, n-gons, escala não aplicada e renderiza revisão multi-ângulo.
---

# Blender Asset QA — Portão Obrigatório (`Catalog RNG`)

> **Regra:** Nunca assuma que um modelo ou exportação ficou bom olhando apenas uma câmera. **Valide com números (`qa_check.py`) e depois olhe (`look`).**

---

## 1. Procedimento Obrigatório Antes de Concluir

1. **QA Automatizado (Perfil Roblox):**
   - **Via MCP ao vivo (`execute_blender_code`):**
     ```python
     import sys, importlib
     sys.path.insert(0, r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\blender-asset-qa\scripts")
     import qa_check; importlib.reload(qa_check)
     res = qa_check.run(objects=["SM_MinhaGear"], profile="roblox")
     print(res)
     ```
   - **Via Headless:**
     ```powershell
     python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/weapons/arma.blend .agents/skills/blender-asset-qa/scripts/qa_check.py -- --objects SM_MinhaGear --profile roblox
     ```
   - O perfil `roblox` verifica: teto de **20k tris/malha** (recomendamos `<= 10k` para Gears; para kits de mapa e landmarks veja `catalog-rng-map-building`), malha fechada/watertight quando aplicável, zero n-gons em áreas deformáveis, `<= 4` pesos por vértice, zero faces degeneradas, escala/rotação aplicadas, normais consistentes, color space correto (`Non-Color` para Normal/Roughness/Metallic/AO; `sRGB` para BaseColor/Emission) e `z-fighting`.
   - **Ativos de Mapa / Kits Modulares:** passe **um ativo lógico por vez** em `objects=[...]` (evita falso-positivo de `floating` entre peças independentes do cenário); `boundary_edges` só pode ser aceito como *warning* justificado em bases propositalmente enterradas sob terreno.
2. **Zere todos os `errors`:** repita `qa_check` até `"pass": true`. Qualquer `warning` aceito intencionalmente deve ser explicado ao usuário.
3. **Inspeção Visual Obrigatória:**
   - **MCP ao vivo:** chame `look(mode="angles")` em shading `material`/`solid` e depois em `wireframe` (ou `xray` para checar geometria interna desperdiçada); em peças de mapa/arquitetura, confirme folga/altura de passagem em relação ao manequim **R6 (`5 studs`)**.
   - **Headless:** `scripts/review_shots.py -- --objects ... --mode random` e `--mode wire`, salvando preview em `assets/previews/`.
4. **Reporte com números reais:** informe exatamente `tris`, quantidade de objetos/materiais, dimensões (`ob.dimensions`), problemas corrigidos e caminho/tamanho do arquivo exportado.

---

## 2. Diagnóstico Rápido (`qa_check` → Correção)

| Achado | Causa | Correção |
|---|---|---|
| `zfighting` | Duas faces na mesma direção com `< 1 mm` | Apague a duplicata oculta ou separe `>= 2–5 mm` na normal |
| `floating` | Peça/ilha desconectada sem encostar | Encaixe (`snap`), faça *bridge* ou una (`join` + *merge*) |
| `inside_out_islands` | Normais viradas para dentro (fica transparente no Roblox!) | `mesh.normals_make_consistent(inside=False)` |
| `nonmanifold_edges` / `wire_edges` | `> 2` faces na aresta ou arestas soltas | Dissolva/apague faces extras e `delete_loose` |
| `boundary_edges` | Buracos abertos | Feche com `fill_holes` / `edge_face_add` ou *cap* |
| `duplicate_verts` | Vértices sem solda | `remove_doubles(threshold=1e-4)` (preserve UV seams) |
| Escala negativa / não aplicada | Transformação no objeto | `transform_apply(rotation=True, scale=True)` |
| `feeds [...] but is sRGB` | Mapa Normal/Roughness/Metallic marcado como sRGB | `image.colorspace_settings.is_data = True` |
| Artefatos de shading em quina | `shade_smooth` sem marcar arestas duras | Marque `sharp_edge` + `Weighted Normal` (`keep_sharp=True`) |
