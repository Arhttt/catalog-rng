# Prompts do Vídeo e Adaptações para o Catalog RNG

> Todos os textos literais da coluna **Original `[OBSERVADO]`** foram extraídos diretamente dos frames e narração de [YorusDevs (`7VQpF5ERE0M`)](https://www.youtube.com/watch?v=7VQpF5ERE0M). As versões da coluna **Adaptado para Catalog RNG `[PROPOSTA]`** incorporam rig **R6**, paleta das `Rarities`/`WeaponsData`, Preview Gate, orçamento mobile e preservação total do mapa.

---

## 1. Catálogo de Prompts Literais `[OBSERVADO]`

| Timestamp | Contexto | Texto Literal Exibido / Falado |
| :---: | --- | --- |
| `00:50–00:55` | Regra geral | `"tell it what you want, in normal [words]"` |
| `01:35` | Setup PhotoCraft + MCP | `"clone the photocraft repo from github.com/storytold/photocraft, build it, and connect to its MCP"` |
| `01:49` | Primeiro desenho de corte | `"draw a sword slash, in white, on a dark canvas"` |
| `02:00` | Notas de forma (texto na tela + áudio) | `"arent perfectly symmetrical"`, `"no flat ends"`, `"a natural arc/curve no weird breaks"`, `"little natural unpredictable void inside"` + áudio: *"a thick head and a long thin tail"* |
| `02:49` | Desacoplamento de cor | `"draw it in four white layers, so the game can color them"` |
| `03:05` | Geração do flipbook animado | `"make it a 4 by 4 flipbook. it grows in, it lives, and it breaks apart"` |
| `03:29` | Integração no jogo | `"upload them, and stack the layers on every slash"` |
| `03:57` | Crítica de qualidade visual | `"that ring makes thing look too much like Nintendo 64"` |

---

## 2. Prompts Prontos Adaptados para o Catalog RNG `[PROPOSTA]`

### A. Setup de Geração Vetorial via MCP ou Python Fallback
```text
Conecte-se ao editor PhotoCraft via MCP (github.com/storytold/photocraft) ou, se indisponível, crie um script Python em assets/scripts/ usando Pillow.
Trabalhe em canvas 1024x1024 com fundo escuro de referência e desenhe forma-a-forma por coordenadas JSON/vetoriais (nunca gerador flat de imagem).
Após cada etapa, renderize um preview para inspeção visual e mantenha registro da ferramenta/modelo em assets/previews/vfx/<nome>/asset_provenance_qa.json.
```

### B. Novo Slash 4-Camadas Branco para `SwordsVFX` / `Periastrons` (M1 e Skills R6)
```text
Desenhe um corte de espada anime (sword slash) em branco puro (#FFFFFF com alpha) em um canvas 1024x1024 dividido em 4 camadas separadas:
1) Rim (borda recortada com scallops seguindo o fluxo do arco e fios finos na cauda)
2) Body (corpo assimétrico: cabeça espessa, cauda longa e afinada, pequenos rasgos internos alinhados ao movimento — nunca degraus quadrados)
3) Hot Core (faixa central estreita de altíssimo brilho para LightEmission=1)
4) Glow (halo suave gerado com gaussianBlur sobre a silhueta)

Regras obrigatórias de forma:
- Não perfeitamente simétrico; arco natural contínuo sem quebras bruscas.
- Ambas as pontas afinadas até largura zero (PROIBIDO flat ends).
- A partir da forma base aprovada no Preview Gate, gere um flipbook 4x4 (16 frames, 256x256 por célula): frames 0-7 crescem da cauda para a ponta, 8-9 sustentam o pico e 10-15 se rompem em fios até desaparecer.
- Rode edge_hits_qa.py com margem mínima de 4 pixels em todas as bordas da folha E de cada célula 256x256.
```

### C. Anel de Impacto / Shockwave Anti-"Nintendo 64" (para `Ban Hammer` / `MeteorSlam` / Finisher M1 #4)
```text
Desenhe um flipbook 4x4 em camadas brancas (Rim, Body, Hot Core, Glow) de um anel de choque radial para o impacto de ataque em rig R6.
Evite geometria poligonal rígida ou círculo uniforme estilo "Nintendo 64": use raios de pressão orgânicos em comprimentos variados, quebras tangenciais na borda do anel e dissipação limpa entre os frames 10-15.
Valide >= 4px livres em todas as células com edge_hits_qa.py, aplique alpha-bleed antes do pack_flipbook.py e garanta leitura clara sobre pisos claros e verde-azulados sem alterar iluminação ou peças do mapa.
```

### D. Fumaça e Chamas Seguras (Regra Anti-Moderação Roblox para `Firebrand`, `Crimson Staff`, `Mythic`)
```text
Desenhe um flipbook 4x4 em 4 camadas brancas para explosão/corte flamejante.
Regra estrita de moderação Roblox (cor vermelha): produza apenas formas contínuas de Glow, Flame (línguas de chama alongadas) e Smoke (nuvens estilizadas). É terminantemente proibido desenhar gotículas isoladas, respingos ou pingos que possam lembrar sangue quando coloridos de vermelho (#FF3C5A / Firebrand).
Entregue preview para aprovação visual em assets/previews/vfx/ e inclua fallback de 2 camadas (Body + Hot Core) para orçamento mobile low-end.
```

### E. Integração Luau `--!strict` após Aprovação no Preview Gate
```text
Com os 4 AssetIds aprovados no Preview Gate e registrados em src/ReplicatedStorage/Utility/VFXTextures.luau, atualize o helper em VFXPrimitives.luau (e o handler específico em GearVFX/) seguindo:
- Luau --!strict, task.*, game:GetService(...), Instance.new(class) com .Parent por último.
- `Anchored=true, CanCollide=false, CanQuery=false, CanTouch=false, CastShadow=false` (pooling `ObjectCache` + `Trove`).
- Cores dinâmicas vindas de `WeaponsData` (`AccentColor`/`SecondaryColor`) ou `Rarities`.
- LOD automático para mobile low-end (desativa camada `Glow` e reduz partículas em 50%).
- NÃO tocar em `Services/World/*`, `WorldSetup.luau` ou `WorldAnimator.luau`.
```

---

## 3. Prompts de Animação R6 Assistida por IA (`YorusDevs / X8L-mP92zcA`)

### 3.1 Prompts Literais do Vídeo `[OBSERVADO]`

| Timestamp | Etapa | Prompt Literal Exibido |
| :---: | --- | --- |
| `01:40–01:46` | Exportação Unreal Headless | `"open my unreal project with no window, and export every bone of this clip, frame by frame"` |
| `02:19–02:24` | Retarget + Mãos na Espada | `"move this onto the roblox r15 body, and keep both hands on the sword"` |
| `02:48–02:50` | Passe Anti-Clipping | `"check every frame, and keep the blade out of the body"` |
| `02:54–02:56` | Dados no Jogo | `"turn these into game data, and play them on my character"` |
| `03:57–03:59` | Setup FreeMoCap | `"install freemocap for me"` |
| `04:25–04:28` | Processamento Mocap | `"use freemocap to turn these into an animation"` |
| `05:09–05:12` | Retarget Mocap | `"take this capture and put it on a roblox r15 body"` |

### 3.2 Templates Adaptados para o Catalog RNG (`100% R6`) `[PROPOSTA]`

#### A. Exportação Opcional de Pack Unreal Licenciado (`../CatalogRNG_Tools/`)
```text
Verifique primeiro se o ativo no Fab.com usa Fab Standard License permitindo uso fora da Unreal Engine e registre a origem.
Em ../CatalogRNG_Tools/, rode o script headless Unreal Python (export_clip.py) para exportar o clipe em JSON com pos/quat em world space por osso e frame, sem abrir janela gráfica.
Nunca copie assets da Unreal ou packs brutos para dentro de src/ ou assets/blend/.
```

#### B. Retargeting R6 + Clearance QA + Preview Gate (`compile_r6_anim_clip.py`)
```text
Converta o clipe fonte (.json da Unreal ou .fbx Mixamo/Fab) para o rig R6 oficial do Catalog RNG usando assets/scripts/compile_r6_anim_clip.py:
- Mapeie apenas os 6 ossos R6 (Torso, Head, RightArm, LeftArm, RightLeg, LeftLeg) + pulsos virtuais RightGearGrip/LeftGearGrip (PROIBIDO gerar dados R15 ou IK de cotovelo).
- Execute run_blade_clearance_qa frame a frame contra Torso e Head R6, ajustando ombro/pulso até blade_clip_frames_after == 0.
- Gere o .blend e rode blender_preview.py --mode anim --frames 8 para produzir preview.glb, folha PNG e qa_report.json (incluindo provenance).
- Aguarde aprovação visual da folha PNG antes de compilar o módulo Luau final.
```

#### C. Compilação em `GearAnimClips` & Integração Luau `--!strict`
```text
Após aprovação no Preview Gate, compile o clipe em 10-16 frames compactos para src/ReplicatedStorage/Utility/GearAnimClips/ (<= 4 KB por golpe, compartilhado por AnimFamily).
- Adicione Cues normalizados (WindupSFX, SwingSFX, VFX, TrailOn, TrailOff) e HitTimeFrac para sincronizar GearVFXDirector, GearSFXProfiles e o hitDelay server-side em CombatService.luau.
- Preserve PlayingTrackCountWhileArmed == 0 em LocomotionController.luau e zero alterações em Services/World/*, WorldSetup.luau ou WorldAnimator.luau.
```
