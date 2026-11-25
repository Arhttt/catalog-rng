"""
preview_server.py — Servidor HTTP local para o Viewport 3D interativo (assets/previews/viewer/).
Serve assets/previews/ com MIME type correto para .glb, CORS liberado, Cache-Control: no-store,
e APIs locais para o Chat Refinador de Prompts (/api/refine-prompt e /api/save-request).

Uso:
  python assets/scripts/preview_server.py [--port 8765]
"""

import argparse
import datetime
import functools
import json
import os
import re
import unicodedata
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()


def _infer_blend_info(asset_name: str, mode: str) -> tuple[str, str]:
    safe_name = asset_name or "asset"
    if mode == "vfx":
        return "vfx", f"assets/blend/vfx/{safe_name}.blend"
    if mode == "anim":
        return "animations", f"assets/blend/animations/{safe_name}.blend"
    lowered = safe_name.lower()
    if "crate" in lowered or "bau" in lowered or "chest" in lowered:
        return "crates", f"assets/blend/crates/{safe_name}.blend"
    if "prop" in lowered or "portal" in lowered or "altar" in lowered:
        return "props", f"assets/blend/props/{safe_name}.blend"
    return "weapons", f"assets/blend/weapons/{safe_name}.blend"


def _contains_any(norm_text: str, keywords: tuple[str, ...]) -> bool:
    return any(kw in norm_text for kw in keywords)


def _infer_generator_script(asset_name: str) -> str | None:
    candidates = [
        f"assets/scripts/build_{asset_name}.py",
        f"assets/scripts/build_pilot_{asset_name}.py",
    ]
    if asset_name == "ban_hammer_combo":
        candidates.insert(0, "assets/scripts/build_ban_hammer_r6_combo.py")
    for rel in candidates:
        if os.path.exists(rel):
            return rel
    return None


def refine_prompt_locally(message: str, history: list, context: dict) -> dict:
    """Refina pedidos livres do usuário em um prompt técnico rico e estruturado para Blender + Roblox Studio."""
    user_turns: list[str] = []
    for item in history or []:
        if isinstance(item, dict) and item.get("role") == "user":
            txt = str(item.get("text", "")).strip()
            if txt:
                user_turns.append(txt)
    latest = (message or "").strip()
    if latest and (not user_turns or user_turns[-1] != latest):
        user_turns.append(latest)

    combined_raw = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(user_turns)) if user_turns else "1. Refinar asset atual."
    norm = _strip_accents(" ".join(user_turns))

    asset_name = str(context.get("assetName") or "asset")
    mode = str(context.get("mode") or "model")
    category, blend_path = _infer_blend_info(asset_name, mode)
    generator_path = _infer_generator_script(asset_name)
    qa = context.get("qa") or {}
    meshes = [str(m) for m in (context.get("meshes") or [])]
    hidden_meshes = [str(m) for m in (context.get("hiddenMeshes") or [])]
    visible_meshes = [m for m in meshes if m not in set(hidden_meshes)]
    attachments = [str(a) for a in (context.get("attachments") or [])]
    shading = str(context.get("shading") or "material")
    active_clip = context.get("activeClip") or None
    available_clips = [str(c) for c in (context.get("availableClips") or [])]
    anim_speed = context.get("animSpeed")

    tris = qa.get("total_triangles")
    budget = qa.get("recommended_budget", 6000 if mode == "anim" else 4000)
    bounds = qa.get("bounds_size_blender_units") or []
    bounds_txt = f"{bounds[0]} x {bounds[1]} x {bounds[2]} studs" if len(bounds) == 3 else "escala 1:1 (studs)"
    tris_txt = f"{tris:,} / {budget:,} tris" if isinstance(tris, int) else f"orçamento alvo <= {budget} tris"
    headroom = max(0, int(budget) - int(tris)) if isinstance(tris, int) and isinstance(budget, int) else None

    is_r15_rig = any("R15_" in m for m in meshes) or "r15" in asset_name.lower()
    is_r6_rig = (not is_r15_rig) and (any("R6_" in m for m in meshes) or "r6" in asset_name.lower() or mode == "anim")
    rig_label = "R15 articulado (LowerTorso/UpperTorso/Elbows/Knees/Feet)" if is_r15_rig else ("R6 clássico (Frente -Y, Direito -X, Esquerdo +X)" if is_r6_rig else "Mesh estático/rigado")

    detected: list[str] = []
    tech_notes: list[str] = []
    criteria: list[str] = []

    is_approval = _contains_any(
        norm,
        ("aprov", "exportar fbx", "exporta fbx", "manda pro jogo", "mandar para o jogo", "enviar para o studio", "pode exportar", "fechado", "coloca no studio", "coloca no jogo"),
    )

    # Detecção especializada para Animação (Locomoção & Combate)
    if mode == "anim" or _contains_any(norm, ("anim", "correr", "corrida", "andar", "walk", "run", "idle", "golpe", "ataque", "combo", "m1", "hitstop", "anticipation", "follow", "swing", "dash")):
        if _contains_any(norm, ("rapido", "devagar", "lento", "pressa", "cadencia", "fps", "velocidade", "aceler", "ritmo", "tempo")):
            detected.append("Ritmo & Cadência (FPS)")
            tech_notes.append(
                "Recalibrar duração do ciclo em frames @ 30 FPS e ajustar a curva de aceleração (impulso assimétrico com smear na passagem, evitando oscilação mecânica/pêndulo)."
            )
            criteria.append("Cadência natural e legível em 1x no Viewport, sem sensação de 'correndo com pressa' ou travado.")

        if _contains_any(norm, ("inclin", "tronco", "coluna", "peso", "vontade", "agressiv", "forte", "pesado", "leve", "corpo", "peito", "postura", "ombro", "cabeca")):
            detected.append("Peso Corporal & Postura")
            tech_notes.append(
                "Ajustar inclinação frontal do tronco (Torso pitch), contra-rotação de ombros (yaw), banking lateral (roll), double-bob vertical no HumanoidRootPart e estabilização da cabeça (counter-pitch com micro-lag de inércia)."
            )
            criteria.append("Silhueta de corpo inteiro coerente em 3/4 e lateral, transmitindo massa e intenção real de movimento.")

        if _contains_any(norm, ("articul", "perna", "braco", "joelho", "cotovelo", "quadril", "passo", "passada", "mao", "r6", "r15", "dobr")):
            detected.append("Articulação & Membros")
            if is_r15_rig:
                tech_notes.append(
                    "Refinar biomecânica R15: flexão de joelho para trás (+X) na recuperação, extensão no toe-off, cotovelos flexionados para frente (-X) e torção independente entre LowerTorso e UpperTorso."
                )
            else:
                tech_notes.append(
                    "Aplicar técnica R6 estilo Battlegrounds (TSB): deslocamento de pivô nos quadris (subir +Z e avançar -Y na passagem para simular dobra de joelho) e protração/retração nos ombros acompanhando a torção do tronco, respeitando Direito=-X e Esquerdo=+X."
                )
            criteria.append("Membros sem clipping no tronco/chão, sem buracos entre juntas e com leitura fluida em 360°.")

        if _contains_any(norm, ("travad", "duro", "fluido", "suave", "loop", "natural", "realista", "melhor", "bonit")):
            detected.append("Fluidez & Loop Perfeito")
            tech_notes.append(
                "Garantir loop perfeito (frame 1 idêntico ao último frame + 1), continuidade de quaternion (q.dot(prev_q) >= 0) e handles Bezier AUTO_CLAMPED no Graph Editor."
            )
            criteria.append("Transição invisível no fim do ciclo (zero tranco no loop).")

        if _contains_any(norm, ("combo", "golpe", "ataque", "m1", "hitstop", "martelo", "espada", "arma", "bater", "soco", "chute", "dash")):
            detected.append("Anatomia de Combate (4 Fases)")
            tech_notes.append(
                "Seguir docs/skills/blender/blender-animation.md: Anticipation (20–30%) -> Active Strike/Smear (10–15%) -> Impact Hold/Hitstop (20–30%) -> Clean Recovery (25–35%), com origem da arma alinhada em WeaponGrip."
            )

    # Detecção para Modelos 3D / PBR / VFX
    if _contains_any(norm, ("escala", "tamanho", "maior", "menor", "grande", "pequeno", "stud", "altura", "largura", "comprimento", "cabo", "proporcao", "grosso", "fino")):
        detected.append("Escala & Proporção")
        tech_notes.append(
            f"Validar proporção real ao lado do boneco R15 padrão (5.0 studs; bounds atuais: {bounds_txt}) e aplicar Ctrl+A -> Rotation & Scale (Scale = 1,1,1)."
        )

    if _contains_any(norm, ("forma", "silhueta", "bevel", "chanfro", "detalhe", "rebaixo", "topo", "lamina", "ponta", "espinho", "corte", "topologia", "tri", "poli", "aresta", "face", "normal")):
        detected.append("Geometria & Silhueta")
        budget_msg = f" (margem atual: +{headroom:,} tris dentro do alvo de {budget:,})" if headroom is not None else ""
        tech_notes.append(
            f"Refinar silhueta com bevels controlados e malha 100% manifold / Face Orientation azul, mantendo orçamento abaixo de {budget:,} tris{budget_msg}."
        )

    if _contains_any(norm, ("cores", "cor da", "cor do", "cor de", "mudar a cor", "trocar a cor", "paleta", "material", "metal", "ouro", "ferro", "aco", "couro", "madeira", "textura", "pbr", "roughness", "brilho", "fosco", "surfaceappearance", "vermelho", "azul", "roxo", "preto", "branco", "dourado", "prata")):
        detected.append("Materiais & PBR")
        tech_notes.append(
            "Ajustar PBR (Albedo sRGB, Roughness/Metalness calibrados e Normal Map OpenGL +Y até 1024x1024 em assets/textures/pbr/ quando aplicável ao SurfaceAppearance)."
        )

    if _contains_any(norm, ("emissiv", "glow", "neon", "luz", "runa", "simbolo", "emblema", "cristal", "energia", "aura", "brilhando")):
        detected.append("Emissivo & Anime Glow")
        tech_notes.append(
            "Manter detalhes emissivos em sub-malha/peça separada calibrada para o BloomEffect do Catalog RNG (Threshold 1.08, Intensity 0.45) sem estourar o branco."
        )

    if _contains_any(norm, ("vfx", "particula", "flipbook", "slash", "onda", "explosao", "impact", "faisca", "smoke", "fumaca", "tornado", "feixe", "anime")):
        detected.append("VFX Anime / Flipbook")
        tech_notes.append(
            "Seguir docs/skills/blender/blender-vfx.md: VFX meshes dedicadas entre 300–1.500 tris (sem colisão) ou flipbook 1024x1024 empacotado com assets/scripts/pack_flipbook.py."
        )

    if _contains_any(norm, ("handle", "pegada", "empunhadura", "hitbox", "dmgpoint", "attachment", "blade", "muzzle", "pivo", "pivot", "origin")):
        detected.append("Attachments & Hitbox")
        att_info = ", ".join(attachments) if attachments else "Handle, BladeBasePoint, BladeTipPoint, DmgPoint_1..N"
        tech_notes.append(
            f"Preservar/reposicionar Empties do contrato Roblox ({att_info}) com origem alinhada à empunhadura (Handle) para RaycastHitbox e Trails."
        )

    if is_approval:
        detected.append("Aprovação & Integração Studio")

    if not detected:
        if mode == "anim":
            detected.append("Refinamento de Animação")
            tech_notes.append(
                "Refinar poses-chave com peso corporal completo (quadril, coluna, cabeça, braços e pernas), curvas Bezier suaves e loop/recovery limpos seguindo docs/skills/blender/blender-animation.md."
            )
        else:
            detected.append("Refinamento Geral")
            tech_notes.append(
                "Preservar topologia limpa 100% manifold, UVs válidas sem esticamento e escala aplicada (1,1,1) em Blender Units = 1 stud."
            )

    focus_meshes_line = ""
    if visible_meshes and hidden_meshes:
        focus_meshes_line = f"\n- **Foco atual no Viewport:** meshes visíveis `{', '.join(visible_meshes)}` (ocultas: `{', '.join(hidden_meshes)}`)."
    elif meshes:
        focus_meshes_line = f"\n- **Sub-meshes:** `{', '.join(meshes)}`."

    att_line = f"\n- **Attachments:** `{', '.join(attachments)}`." if attachments else ""
    gen_line = f"\n- **Script gerador:** `{generator_path}`" if generator_path else ""
    clip_line = ""
    if mode == "anim":
        if isinstance(active_clip, dict) and active_clip.get("name"):
            dur_s = active_clip.get("duration")
            spd_txt = f" | Velocidade no preview: `{anim_speed}x`" if anim_speed else ""
            clip_line = f"\n- **Clip em inspeção agora:** `{active_clip['name']}` ({dur_s}s){spd_txt}"
        if available_clips:
            clip_line += f"\n- **Todos os clips do arquivo:** `{', '.join(available_clips)}`"

    skills_ref = (
        "`docs/skills/blender/blender-animation.md` e `docs/skills/blender/blender-preview.md`"
        if mode == "anim"
        else ("`docs/skills/blender/blender-vfx.md` e `docs/skills/blender/blender-preview.md`" if mode == "vfx" else "`docs/skills/blender/blender-modeling.md` e `docs/skills/blender/blender-preview.md`")
    )

    if is_approval:
        refined_prompt = (
            f"Aprovo o staging preview do asset `{asset_name}` (modo `{mode}`) e quero aplicar/exportar para o Roblox Studio.\n\n"
            f"CONTEXTO VERIFICADO:\n"
            f"- Fonte `.blend`: `{blend_path}`{gen_line}\n"
            f"- Rig / Tipo: `{rig_label}`\n"
            f"- QA atual: `{tris_txt}` | Bounds: `{bounds_txt}`{clip_line}{focus_meshes_line}{att_line}\n\n"
            f"SOLICITAÇÃO DO USUÁRIO:\n"
            f"{combined_raw}\n\n"
            f"EXECUÇÃO OBRIGATÓRIA:\n"
            f"1. Se houver ajustes finais listados acima, aplique primeiro em `{generator_path or blend_path}` e atualize o preview.\n"
            f"2. Exporte o `.fbx` aprovado via `assets/scripts/blender_export_roblox.py --category {category} --name {asset_name} --approve-preview` (escala `0.01`, `-Z Forward`, `+Y Up`, sem Leaf Bones).\n"
            f"3. Sincronize/integre no Roblox Studio (via Rojo) e valide `--!strict` sem erros no Output."
        )
        reply = (
            f"Preparei o prompt completo de **aprovação e envio para o Roblox Studio** de `{asset_name}` "
            f"com todos os caminhos exatos e validação `--approve-preview`."
        )
    else:
        tech_block = "\n".join(f"  - {n}" for n in tech_notes)
        criteria_block = "\n".join(f"  - {c}" for c in criteria) if criteria else "  - QA PASS (0 Non-Manifold, normais 100% azuis, silhueta limpa em 360°)."
        target_label = f"a animação `{asset_name}`" if mode == "anim" else (f"o VFX `{asset_name}`" if mode == "vfx" else f"o modelo `{asset_name}`")
        clip_focus_note = (
            f" (com foco principal no clip `{active_clip['name']}`)"
            if isinstance(active_clip, dict) and active_clip.get("name")
            else ""
        )
        refined_prompt = (
            f"Atualize {target_label}{clip_focus_note} no Blender seguindo {skills_ref}.\n\n"
            f"CONTEXTO EXATO DO PREVIEW:\n"
            f"- Fonte `.blend`: `{blend_path}`{gen_line}\n"
            f"- Rig / Convenção: `{rig_label}` | Shading no viewer: `{shading}`\n"
            f"- QA atual: `{tris_txt}` | Bounds: `{bounds_txt}`{clip_line}{focus_meshes_line}{att_line}\n\n"
            f"AJUSTES SOLICITADOS PELO USUÁRIO (INTERPRETAR E APLICAR TODOS):\n"
            f"{combined_raw}\n\n"
            f"DIRETRIZES TÉCNICAS DETALHADAS:\n"
            f"{tech_block}\n\n"
            f"CRITÉRIOS DE QUALIDADE PARA VALIDAR NA PRANCHA 2D:\n"
            f"{criteria_block}\n\n"
            f"STAGING GATE OBRIGATÓRIO (NÃO PULE):\n"
            f"1. Aplique as alterações diretamente em `{generator_path or blend_path}` (regerando `{blend_path}` limpo) mantendo transforms aplicados e normais 100% azuis.\n"
            f"2. NÃO exporte `.fbx` nem sobrescreva o Studio antes da minha revisão (a menos que eu peça explicitamente).\n"
            f"3. Rode `assets/scripts/blender_preview.py --mode {mode} --name {asset_name}` para atualizar `preview.glb`, `qa_report.json`, `catalog.json` e a prancha 2D.\n"
            f"4. Inspecione a prancha 2D gerada, confirme `QA PASS` e me avise para eu dar `F5` no Viewport 3D."
        )
        clip_suffix = (
            f" do clip `{active_clip['name']}`"
            if isinstance(active_clip, dict) and active_clip.get("name")
            else ""
        )
        reply = (
            f"Refinei seu pedido para `{asset_name}` ({', '.join(detected)}) com contexto completo"
            f"{clip_suffix}, caminhos exatos e critérios técnicos prontos para o agente executar."
        )

    # Sugestões inteligentes adaptadas ao modo (anim vs model/vfx)
    suggestions: list[str] = []
    if mode == "anim":
        if "Ritmo & Cadência (FPS)" not in detected:
            suggestions.append("Deixar o ritmo mais rápido e explosivo (menos cara de trote)")
        if "Peso Corporal & Postura" not in detected:
            suggestions.append("Inclinar mais o tronco para frente e aumentar a contra-rotação dos ombros")
        if "Articulação & Membros" not in detected:
            suggestions.append("Aumentar o truque de quadril/ombros R6 para parecer mais articulado")
        if not is_approval:
            suggestions.append("Aprovar animação atual e colocar no Roblox Studio")
    else:
        if "Escala & Proporção" not in detected:
            suggestions.append("Deixar a cabeça 20% maior em relação ao R15")
        if "Materiais & PBR" not in detected:
            suggestions.append("Mudar paleta para aço escuro com detalhes dourados e couro gasto")
        if "Emissivo & Anime Glow" not in detected:
            suggestions.append("Adicionar runas emissivas azuis/douradas nas bordas")
        if not is_approval:
            suggestions.append("Aprovar preview atual e exportar FBX final")

    return {
        "engine": "local",
        "reply": reply,
        "detectedCategories": detected,
        "refinedPrompt": refined_prompt,
        "suggestions": suggestions[:4],
    }


def refine_prompt_with_gemini(api_key: str, message: str, history: list, context: dict) -> dict:
    """Usa Gemini 2.5 Flash para refinar ainda mais o prompt com contexto 3D completo, com fallback local."""
    base_local = refine_prompt_locally(message, history, context)
    asset_name = context.get("assetName") or "asset"
    mode = context.get("mode") or "model"
    _, blend_path = _infer_blend_info(str(asset_name), str(mode))

    system_instruction = (
        "Você é um Technical Art Director especialista em Blender 5.3 + Roblox Studio para o projeto Catalog RNG. "
        "Sua função é pegar pedidos informais do usuário (em português) sobre um asset 3D sendo inspecionado no preview "
        "e transformar em um prompt altamente específico, acionável e técnico para o agente de código/Blender.\n"
        "Regras do Catalog RNG:\n"
        "- Escala 1 unidade Blender = 1 stud; exportação FBX usa global_scale=0.01 (-Z Forward, +Y Up).\n"
        "- Armas <= 4.000 tris, VFX <= 1.500 tris, Baús/Props <= 6.000 tris, hard cap 10.000 tris.\n"
        "- PBR SurfaceAppearance OpenGL (+Y Normal), <= 1024px. Emissivo pensado para Bloom Threshold 1.08.\n"
        "- Contratos Roblox: Handle, BladeBasePoint, BladeTipPoint, DmgPoint_1..N.\n"
        "- Preview Gate: nunca exportar .fbx antes da aprovação explícita do usuário; antes disso sempre atualizar .blend e rodar blender_preview.py.\n"
        "Responda SOMENTE em JSON válido com exatamente as chaves: "
        '{"reply": string (curto em pt-BR), "detectedCategories": [string], "refinedPrompt": string (em pt-BR com seções claras), "suggestions": [3 strings curtas de próximo passo]}.'
    )

    payload_text = json.dumps(
        {
            "blendPath": blend_path,
            "context": context,
            "history": history[-8:] if history else [],
            "latestUserMessage": message,
            "localBaselinePrompt": base_local["refinedPrompt"],
        },
        ensure_ascii=False,
    )

    body = json.dumps(
        {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"role": "user", "parts": [{"text": payload_text}]}],
            "generationConfig": {"temperature": 0.35, "responseMimeType": "application/json"},
        }
    ).encode("utf-8")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        text_out = raw["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(text_out)
        if not parsed.get("refinedPrompt"):
            raise ValueError("Missing refinedPrompt")
        return {
            "engine": "gemini-2.5-flash",
            "reply": str(parsed.get("reply") or base_local["reply"]),
            "detectedCategories": list(parsed.get("detectedCategories") or base_local["detectedCategories"]),
            "refinedPrompt": str(parsed["refinedPrompt"]),
            "suggestions": list(parsed.get("suggestions") or base_local["suggestions"])[:4],
        }
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, IndexError, ValueError, json.JSONDecodeError) as err:
        base_local["engine"] = f"local (fallback: {type(err).__name__})"
        return base_local


def save_pending_request(previews_root: str, payload: dict) -> str:
    """Salva o pedido refinado em assets/previews/pending_prompt.md para envio direto ao agente."""
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    asset_name = str(payload.get("assetName") or "asset")
    mode = str(payload.get("mode") or "model")
    qa = payload.get("qa") or {}
    refined_prompt = str(payload.get("refinedPrompt") or "").strip()
    raw_messages = [str(m) for m in (payload.get("rawMessages") or []) if str(m).strip()]

    raw_bullets = "\n".join(f"- {m}" for m in raw_messages) if raw_messages else "- (Sem mensagens brutas)"
    tris = qa.get("total_triangles", "?")
    budget = qa.get("recommended_budget", "?")
    bounds = qa.get("bounds_size_blender_units", [])

    md_content = (
        f"# Pending 3D Preview Revision Request\n\n"
        f"- **Data:** {now}\n"
        f"- **Asset:** `{asset_name}` (`{mode}`)\n"
        f"- **QA Snapshot:** `{tris} / {budget} tris` | Bounds: `{bounds}`\n\n"
        f"## Pedidos Originais no Chat\n"
        f"{raw_bullets}\n\n"
        f"## Prompt Refinado Pronto para Execução\n\n"
        f"```text\n{refined_prompt}\n```\n"
    )

    pending_path = os.path.join(previews_root, "pending_prompt.md")
    with open(pending_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    sub_dir_name = {"model": "models", "vfx": "vfx", "anim": "animations"}.get(mode, "models")
    asset_dir = os.path.join(previews_root, sub_dir_name, asset_name)
    if os.path.isdir(asset_dir):
        with open(os.path.join(asset_dir, "last_request.json"), "w", encoding="utf-8") as f:
            json.dump({"savedAt": now, **payload}, f, indent=2, ensure_ascii=False)

    return "assets/previews/pending_prompt.md"


class PreviewHTTPHandler(SimpleHTTPRequestHandler):
    previews_root = ""

    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".glb": "model/gltf-binary",
        ".gltf": "model/gltf+json",
        ".json": "application/json",
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".css": "text/css",
        ".png": "image/png",
        ".jpg": "image/jpeg",
    }

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def _send_json(self, status: int, data: dict):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        if self.path in ("/", ""):
            self.send_response(302)
            self.send_header("Location", "/viewer/index.html")
            self.end_headers()
            return
        super().do_GET()

    def do_POST(self):
        path_only = self.path.split("?", 1)[0]
        try:
            body = self._read_json_body()
        except Exception as err:
            self._send_json(400, {"error": f"JSON inválido: {err}"})
            return

        if path_only == "/api/refine-prompt":
            message = str(body.get("message") or "")
            history = body.get("history") or []
            context = body.get("context") or {}
            api_key = str(body.get("geminiApiKey") or os.environ.get("GEMINI_API_KEY") or "").strip()
            if api_key:
                result = refine_prompt_with_gemini(api_key, message, history, context)
            else:
                result = refine_prompt_locally(message, history, context)
            self._send_json(200, result)
            return

        if path_only == "/api/save-request":
            rel_path = save_pending_request(self.previews_root, body)
            self._send_json(200, {"ok": True, "path": rel_path})
            return

        self._send_json(404, {"error": f"Endpoint não encontrado: {path_only}"})


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def main():
    parser = argparse.ArgumentParser(description="Servidor local do Staging 3D Viewport.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    previews_root = os.path.join(os.path.dirname(script_dir), "previews")
    os.makedirs(previews_root, exist_ok=True)

    PreviewHTTPHandler.previews_root = previews_root
    handler = functools.partial(PreviewHTTPHandler, directory=previews_root)
    server = ReusableThreadingHTTPServer((args.host, args.port), handler)
    print(f"[preview_server] Serving {previews_root} at http://{args.host}:{args.port}/viewer/index.html", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
