# Blender Visual Preview & Staging Approval Gate — Catalog RNG

Esta skill define a **Etapa 5 obrigatória** da pipeline visual do projeto: **nenhum modelo 3D, animação ou VFX criado no Blender pode ser exportado para `.fbx` final ou importado no Roblox Studio sem antes gerar e aprovar sua pré-visualização visual em `assets/previews/`.**

---

## 1. Fluxo Obrigatório (Staging → Review → Export)

1. **Construa / Anime no Blender** salvando o fonte `.blend` em [`assets/blend/`](../../../assets/blend/).
2. **Gere o Preview Automático** com [`assets/scripts/blender_preview.py`](../../../assets/scripts/blender_preview.py):
   - **Para Modelos 3D (`weapons`, `crates`, `props`):**
     ```powershell
     blender --background assets/blend/weapons/ban_hammer.blend --python assets/scripts/blender_preview.py -- --mode model --name ban_hammer --budget weapon --turntable
     ```
     *Saída em [`assets/previews/models/<name>/`](../../../assets/previews/models/):*
     - `front.png` (com **boneco R15 padrão de 5 studs** ao lado para validar escala)
     - `side.png`, `three_quarter.png`, `closeup.png`
     - `wireframe.png` (topologia e densidade)
     - `face_orientation.png` (**azul = normal para fora**, qualquer vermelho = normal invertida!)
     - `preview.glb` + [`assets/previews/catalog.json`](../../../assets/previews/catalog.json) (para inspeção 3D interativa estilo Blender no navegador)
     - `qa_report.json` (triângulos totais vs orçamento, UVs, escalas não aplicadas, arestas *non-manifold*, texturas PBR)
     - `<name>_review_sheet.png` (prancha consolidada para análise rápida)
   - **Viewport 3D Interativo no Navegador (Estilo Blender):**
     ```powershell
     python assets/scripts/preview_server.py --port 8765
     ```
     Abra `http://127.0.0.1:8765/` para girar em 360°, dar zoom/pan, alternar `Material (PBR)` / `Solid` / `Wireframe` / `Normals (Azul/Vermelho)` (teclas `1`–`4`), visualizar o manequim **R15 (5 studs)** e os **Attachments** (`Handle`, `DmgPoint_*`), e usar o **Chat Refinador de Prompts** (tecla `C`) para transformar pedidos de ajuste em prompts técnicos e salvar em [`assets/previews/pending_prompt.md`](../../../assets/previews/pending_prompt.md).
   - **Para VFX 3D / Flipbooks (`--mode vfx`) e Animações (`--mode anim`):**
     ```powershell
     blender --background assets/blend/vfx/ban_slash.blend --python assets/scripts/blender_preview.py -- --mode vfx --name ban_slash --frames 8
     ```
     *Saída em [`assets/previews/vfx/<name>/`](../../../assets/previews/vfx/) ou [`assets/previews/animations/<name>/`](../../../assets/previews/animations/):*
     - Sequência de frames em fundo escuro neutro (`#0F111A`) + prancha `<name>_<mode>_sheet.png`.
3. **Revisão Visual Pelo Usuário (Sempre Publicar no Site 3D):**
   - Sempre que terminar qualquer modelo 3D, animação ou VFX no Blender, **publique obrigatoriamente no site de preview 3D** (`preview.glb` + `catalog.json` via `blender_preview.py`), garanta que [`assets/scripts/preview_server.py`](../../../assets/scripts/preview_server.py) esteja ativo na porta `8765`, e envie o link direto `http://127.0.0.1:8765/?asset=<mode>/<name>` junto com a prancha 2D e os números do `qa_report.json`.
   - **PARE e aguarde aprovação explícita ou ajustes pedidos** (o usuário pode revisar no viewport 3D ou usar o Chat Refinador em `assets/previews/pending_prompt.md`).
4. **Exportação Final Autorizada (`--approve-preview`):**
   - Somente após aprovação, rode [`assets/scripts/blender_export_roblox.py`](../../../assets/scripts/blender_export_roblox.py) com `--approve-preview` para gerar o `.fbx` limpo em `assets/fbx/`.

---

## 2. Checklist de Inspeção Antes de Apresentar ao Usuário

- [ ] **Escala real:** Proporção coerente ao lado do boneco R15 padrão (espadas ~3.5–5 studs; Ban Hammer ~4.5–5.5 studs; baús ~4.5–5.5 studs de largura).
- [ ] **Orçamento de triângulos:** Dentro do alvo (`<= 1.5k` VFX, `<= 4k` armas, `<= 6k` baús/props) e sempre abaixo de `10.000 tris`.
- [ ] **Face Orientation:** Zero faces vermelhas (normais invertidas).
- [ ] **UV & PBR:** Sem esticamento evidente no `closeup.png`; mapas `_Color`, `_Normal` (+Y OpenGL), `_Roughness` e `_Metalness` conectados.
- [ ] **VFX/Animação:** Silhueta legível em fundo escuro, *anticipation* e *follow-through* visíveis nos frames e zero clipping nos extremos.

---

## 3. Prompt Reutilizável (Copie e Cole Sempre que Pedir Novo Asset/VFX/Animação)

```text
Crie [NOME DO ASSET / VFX / ANIMAÇÃO] para o Catalog RNG seguindo a pipeline moderna em docs/skills/blender/ (blender-modeling.md, blender-animation.md, blender-vfx.md e blender-preview.md).

REGRAS OBRIGATÓRIAS DE STAGING (NÃO PULE):
1. Modele / anime primeiro no Blender salvando o arquivo fonte em assets/blend/<categoria>/<nome>.blend.
2. NÃO exporte para .fbx nem importe no Roblox Studio ainda.
3. Execute assets/scripts/blender_preview.py para gerar a pré-visualização completa em assets/previews/ (com boneco R15 de referência, renders multi-ângulo/close-up, wireframe, Face Orientation, qa_report.json — ou frames em fundo escuro para VFX/animação).
4. Me mostre as imagens/prancha do preview e o resumo técnico (triângulos, escala, PBR/curvas) e AGUARDE minha aprovação antes de gerar o .fbx final e integrar ao jogo.
```
