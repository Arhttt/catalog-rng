# Pesquisa GitHub — Animações, Game Feel, VFX & SFX para o Catalog RNG

> **Data da verificação ao vivo (GitHub API):** 2026-11-24  
> **Escopo:** Repositórios open-source verificados para **Roblox (Luau + Rojo + Wally)**, **Blender (`bpy` / R6 & R15 / FBX)**, **VFX Real-Time (Flipbooks, Meshes, Beams)** e **Game Audio / SFX (IA local, síntese, DSP, batch `.ogg`)** compatíveis com **Windows**.

---

## 1. Criação & Geração de Animações (Blender / IA / Mocap / Retargeting / Bridge Roblox)

| Repositório (Link GitHub) | ⭐ Estrelas | Status / Licença | Requisitos (Win/VRAM) | O que faz | Como melhora o Catalog RNG | Dificuldade |
| --- | ---: | --- | --- | --- | --- | --- |
| [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) | 35,557+ | Ativo · MIT | Windows · Blender 5.3 (`uvx`) | Ponte MCP ao vivo para controlar o Blender 5.3 (`execute_blender_code`, `look`, `get_scene_info`) | **Padrão ativo do projeto:** permite modelar, animar e validar diretamente na viewport do Blender 5.3 | Baixa |
| [`arjun988/blender-skills`](https://github.com/arjun988/blender-skills) | 5,599 | Ativo · MIT | AI Agents / Blender | Orquestrador (`blender-director`), `blender-modeler` e especialistas anti-erro de topologia e stack | Base das coleções (`COL_*`), ordem de modificadores e regras não-destrutivas das skills `.agents/skills/blender-*` | Baixa |
| [`freemocap/freemocap`](https://github.com/freemocap/freemocap) | 10,889 | Ativo (`2026-11-14`) · AGPL-3.0 | Windows · CPU (GPU opcional) | Mocap markerless via webcam/vídeo com add-on nativo para Blender | Captura movimentos corporais reais (poses de vitória RNG, emotes, windups) sem hardware caro | Média |
| [`GuyTevet/motion-diffusion-model`](https://github.com/GuyTevet/motion-diffusion-model) | 4,156 | Ativo (`2025-10-01`) · MIT | Windows/WSL2 · NVIDIA ≥ 6–8 GB VRAM | Modelo clássico de difusão Text-to-Motion (HumanML3D → SMPL/BVH) | Gera blocos base de locomoção/rejeito de movimento por texto para refinar em FK | Alta |
| [`EL4CTEO/blender-skills`](https://github.com/EL4CTEO/blender-skills) | 3,980 | Ativo · MIT | Windows · Blender 5.3 | Coleção de 29 skills testadas para **Blender 5.3** (`blender-core`, `qa_check`, `export_asset`, `bake_action`, `loop_check`) | **Núcleo executável** das 5 skills `.agents/skills/blender-*` com scripts Python compatíveis com API 5.x | Baixa |
| [`LevyBytes/AI-SKILL-blender`](https://github.com/LevyBytes/AI-SKILL-blender) | 5 | Ativo · MIT | AI Agents / Blender 5.x | Referência compacta de `bpy` e API Blender 5.x | Evita alucinação de nós e propriedades quebradas na API do Blender 5.3 | Baixa |
| [`zju3dv/GVHMR`](https://github.com/zju3dv/GVHMR) | 2,315 | Ativo (`2026-09-15`) · Pesquisa Não-Comercial (`NOASSERTION`) | Windows/WSL2 · NVIDIA ≥ 8 GB VRAM | Video-to-Mocap monocular SOTA com trajetória global no chão (sem *foot-sliding*) — sucessor moderno do [`yohanshin/WHAM`](https://github.com/yohanshin/WHAM) (⭐ 1,183 · MIT · `2024-04-18`) | Extrai combos de espada/martelo de vídeos de referência sem os pés deslizarem no chão | Alta |
| [`EricGuo5513/momask-codes`](https://github.com/EricGuo5513/momask-codes) | 1,354 | Estável (`2024-09-13`) · MIT | Windows/Python · NVIDIA ≥ 6–8 GB VRAM | MoMask (CVPR 2024) Text-to-Motion com exportação direta para `.bvh` | Gera protótipos rápidos de golpes, esquivas e quedas em `.bvh` prontos para retargeting | Média |
| [`shteeve3d/blender-wiggle-2`](https://github.com/shteeve3d/blender-wiggle-2) | 1,037 | Estável (`2024-04-18`) · GPL-3.0 | Windows · Blender Add-on | Física de mola (*spring bones*) com colisão e bake em 1 clique para keyframes | Adiciona *secondary motion* orgânica em capas, fitas, acessórios de armas e tampas de baús Gacha | Baixa |
| [`Mwni/blender-animation-retargeting`](https://github.com/Mwni/blender-animation-retargeting) | 743 | Ativo (`2026-08-09`) · Custom (sem SPDX) | Windows · Blender Add-on | Add-on leve de transferência de animações e poses entre armatures | Mapeia rápido esqueletos Mixamo/SMPL/BVH para rigs R15 ou R6 do Roblox | Baixa |
| [`Rokoko/rokoko-studio-live-blender`](https://github.com/Rokoko/rokoko-studio-live-blender) | 523 | Ativo (`2026-11-12`) · LGPL-3.0 | Windows · Blender Add-on | Ferramenta gratuita de retargeting automático (Mixamo/BVH → custom rigs) | Acelera retargeting em lote das 28 Gears salvando presets de mapeamento por esqueleto | Baixa |
| [`Roblox/roblox-blender-plugin`](https://github.com/Roblox/roblox-blender-plugin) | 262 | Ativo (`2026-04-20`) · MIT | Windows · Blender | Plugin oficial da Roblox para upload direto via Open Cloud API | Automatiza publicação de meshes e assets aprovados após o Preview Gate | Média |
| [`Cautioned/Blender-Animations-Plugin`](https://github.com/Cautioned/Blender-Animations-Plugin) | 123 | Ativo (`2026-11-06`) · GPL-3.0 | Windows · Blender + Studio Plugin | Bridge ativamente mantida de rigs e animações R6/R15 Blender ↔ Roblox Studio | Importa rigs R6/R15 reais do projeto para o Blender e exporta keyframes prontos pro Animation Editor | Baixa |
| [`dillydog580/animate-roblox-characters`](https://github.com/dillydog580/animate-roblox-characters) | 48 | Ativo (`2026-07-15`) · MIT | Windows · Blender | Fluxo de animação FK R6/R15 para Roblox orientado a IA com auditoria de frames | Complementa nosso pipeline FK puro garantindo paridade angular Blender ↔ Roblox Studio | Baixa |

> **Nota sobre sucessores (Cat. 1):** Prefira [`zju3dv/GVHMR`](https://github.com/zju3dv/GVHMR) em vez de [`yohanshin/WHAM`](https://github.com/yohanshin/WHAM) (sem updates desde `2024-04-18`) para Video-to-Mocap, observando que a licença do GVHMR é apenas para pesquisa/referência (exija animação autoral/FK derivada para uso comercial).

---

## 2. Animação, Juice & Game Feel dentro do Roblox / Luau

| Repositório (Link GitHub) | ⭐ Estrelas | Status / Licença | Requisitos | O que faz | Como melhora o Catalog RNG | Dificuldade |
| --- | ---: | --- | --- | --- | --- | --- |
| [`dphfox/Fusion`](https://github.com/dphfox/Fusion) | 825 | Ativo (`2026-02-02`) · MIT | Wally / Rojo | Framework de UI reativa com `Spring` e `Tween` nativos em Luau | Eleva roleta RNG (`RollStripBuilder`), modais de Pity e cartas Mythic/Godly com resposta elástica | Média |
| [`Quenty/NevermoreEngine`](https://github.com/Quenty/NevermoreEngine) | 638 | Ativo (`2026-11-23`) · MIT | Wally / Rojo | Suíte modular com `Spring`, `CameraStackService`, `IK` R15 e utilidades de animação | Base madura para empilhamento de câmeras em cutscenes de raridade e IK de pés/mãos | Média |
| [`Sleitnick/RbxUtil`](https://github.com/Sleitnick/RbxUtil) | 480 | Ativo (`2026-11-21`) · MIT | Wally / Rojo | Pacotes modulares: `Trove` (já em `Packages/`), **`Shake`** (sucessor moderno do `RbxCameraShaker`), `Signal`, `Timer` | Padroniza limpeza segura de `Hitstop`, sinais de `KeyframeMarker` e shakes modernos | Baixa |
| [`centau/vide`](https://github.com/centau/vide) | 365 | Ativo (`2026-10-26`) · MIT | Wally / Rojo | Biblioteca reativa ultrarrápida para UI em Luau com `spring()` nativo | Excelente alternativa leve para HUD de combate e notificações animadas | Média |
| [`evaera/roblox-lua-promise`](https://github.com/evaera/roblox-lua-promise) | 358 | Estável (`2024-08-06`) · MIT | Já em `Packages/Promise` | Promises canceláveis para fluxo assíncrono em Luau | Orquestra cutscenes RNG em múltiplas fases (zoom → abertura do baú → impact frame → drop) com cancelamento seguro | Baixa |
| [`howmanysmall/Janitor`](https://github.com/howmanysmall/Janitor) | 155 | Ativo (`2026-07-28`) · MIT | Wally / Rojo | Gerenciador rápido de limpeza de conexões, tweens e instâncias | Alternativa leve ao `Trove` para eventos temporários de hitbox/cutscene | Baixa |
| [`fraktality/spr`](https://github.com/fraktality/spr) | 148 | Estável (`2024-07-31`) · MIT | Wally / Rojo (1 arquivo) | Animação por mola harmônica em qualquer propriedade (`UDim2`, `CFrame`, `Color3`, `FOV`) | **Ganho imediato sem reescrever UI:** substitui tweens rígidos na roleta, hover de cards e zoom de câmera | Baixa |
| [`littensy/ripple`](https://github.com/littensy/ripple) | 141 | Ativo (`2026-07-18`) · MIT | Wally / Rojo | Motor de movimento `--!strict` (springs + tweens + callbacks) | Ideal para animar `RollAnimator` e barras do `BattleHUD` com tipagem estrita | Baixa |
| [`Sleitnick/RbxCameraShaker`](https://github.com/Sleitnick/RbxCameraShaker) | 128 | Legado/Estável (`2023-07-06`) · MIT | Já em `Packages/CameraShaker` | Port de EZ Camera Shake (sucedido por `Shake` no `Sleitnick/RbxUtil`) | Já integrado no `VFXHelper.luau`; migrar futuramente para `RbxUtil/Shake` para presets extras | Baixa |
| [`Swordphin/raycastHitboxRbxl`](https://github.com/Swordphin/raycastHitboxRbxl) | 69 | Legado/Estável (`2024-08-03`) · MIT | Já em `Packages/RaycastHitbox` | Hitbox por raycast em pontos de dano | Sucedido por [`TeamSwordphin/ShapecastHitbox`](https://github.com/TeamSwordphin/ShapecastHitbox) (⭐ 22 · MIT · Ativo `2025-08-12`), que usa `Shapecast` volumétrico para não perder acertos em espadas rápidas | Média |
| [`Roblox/otter`](https://github.com/Roblox/otter) | 23 | Ativo (`2026-09-02`) · MIT | Wally / Rojo | Biblioteca declarativa de molas mantida pela própria Roblox | Alternativa oficial enxuta para animações determinísticas de UI e câmera | Baixa |
| [`AlexanderLindholt/TweenPlus`](https://github.com/AlexanderLindholt/TweenPlus) | 23 | Ativo (`2026-11-15`) · MIT | Wally / Rojo | Sucessor moderno do [`boatbeaker/BoatTween`](https://github.com/boatbeaker/BoatTween) (⭐ 44 · MIT · `2023-11-22`) | Suporta tipos customizados (`NumberRange`, `ColorSequence`, atributos) e controle em `RenderStepped` | Baixa |

> **Nota sobre sucessores (Cat. 2):** O projeto já possui `Trove`, `Promise`, `Spring`, `CameraShaker` e `RaycastHitbox` em `src/ReplicatedStorage/Packages/`. Os upgrades diretos de maior retorno são `fraktality/spr` (UI/FOV) e `TeamSwordphin/ShapecastHitbox` (detecção volumétrica para adagas/espadas rápidas).

---

## 3. Criação de VFX, Flipbooks, Shaders & Texturas (Blender / CLI / Roblox Luau)

| Repositório (Link GitHub) | ⭐ Estrelas | Status / Licença | Requisitos | O que faz | Como melhora o Catalog RNG | Dificuldade |
| --- | ---: | --- | --- | --- | --- | --- |
| [`ImageMagick/ImageMagick`](https://github.com/ImageMagick/ImageMagick) | 17,924 | Ativo (`2026-11-24`) · ImageMagick | Windows CLI | Suite CLI para *alpha-bleed dilation*, redimensionamento `1024×1024` e empacotamento (`montage`) | Elimina halo escuro ao redor de flipbooks transparentes no Roblox e automatiza export `4×4`/`8×8` | Baixa |
| [`carson-katri/dream-textures`](https://github.com/carson-katri/dream-textures) | 8,257 | Ativo (`2026-09-17`) · GPL-3.0 | Windows · Blender · NVIDIA ≥ 6–8 GB VRAM | Geração de texturas *seamless* e estilizadas dentro do Blender | Ajuda a gerar variações de texturas PBR estilizadas e mapas base de runas/cristais | Média |
| [`RodZill4/material-maker`](https://github.com/RodZill4/material-maker) | 6,299 | Ativo (`2026-11-11`) · MIT | Windows Standalone (CPU/GPU leve) | Alternativa open-source ao Substance Designer para texturas procedurais em nós | Gera máscaras de slash sem costura, ruídos de dissolução, anéis de choque, runas e texturas para `Beam`s | Baixa |
| [`effekseer/Effekseer`](https://github.com/effekseer/Effekseer) | 2,133 | Ativo (`2026-10-30`) · MIT | Windows Standalone | Editor real-time de VFX estilo anime com exportação nativa para spritesheets (`4×4`/`8×8`) | Produz flipbooks explosivos de fogo, cortes cósmicos e magias para `ParticleEmitter.FlipbookLayout` em minutos | Baixa |
| [`wo1fsea/PyTexturePacker`](https://github.com/wo1fsea/PyTexturePacker) | 139 | Estável (`2024-07-05`) · MIT | Windows / Python | Empacotador programático de atlas e sprite sheets | Útil quando precisar gerar atlas customizados e metadados UV por script | Baixa |
| [`SamyBlue/Lightning-Beams`](https://github.com/SamyBlue/Lightning-Beams) | 87 | Estável (`2022-03-25`) · MIT | Luau / Rojo | Gerador procedural de raios Bézier com ruído Perlin | Upgrade direto para `Hyperlaser`, `Red Hyperlaser`, `Speed Coil`, `Azure Periastron` e auras `Godly+` | Baixa |
| [`pekkavaa/SpriteBatchRender`](https://github.com/pekkavaa/SpriteBatchRender) | 46 | Legado (`2021-09-07`) · GPL-2.0 | Blender Add-on | Renderizador em lote de sprite sheets no Blender | Referência para automação no Blender antes de rodar `assets/scripts/pack_flipbook.py` | Média |
| [`Pyseph/ObjectCache`](https://github.com/Pyseph/ObjectCache) | 20 | Ativo (`2025-03-19`) · MIT | Luau / Rojo | Pool de `Part`/`Model` via `workspace:BulkMoveTo` — sucessor moderno do antigo `PartCache` (alternativa strict Luau: [`cg955gtr/PartCache`](https://github.com/cg955gtr/PartCache) ⭐ 4 · `2026-06-13`) | Elimina gargalos de `Instance.new()`/`:Destroy()` em explosões, estilhaços `WedgePart` e spawns rápidos de VFX | Baixa |
| [`stylerhall/flipbook-packer`](https://github.com/stylerhall/flipbook-packer) | 19 | Estável (`2024-01-23`) · MIT | Python CLI | Empacota sequências de imagem VFX e canais RGB/Alpha | Complementa `pack_flipbook.py` para canalização avançada de fumaça/erosão | Baixa |
| [`nezuo/roblox-flipbook-packer`](https://github.com/nezuo/roblox-flipbook-packer) | 5 | Estável (`2023-03-18`) · MIT | CLI / Tool | Ajusta sprite sheets exatamente para os requisitos de grid de Flipbook do Roblox | Previne desalinhamento de células em `Grid4x4` e `Grid8x8` | Baixa |

---

## 4. Geração & Síntese de SFX (IA Open-Source, Procedural e Sintetizadores)

| Repositório (Link GitHub) | ⭐ Estrelas | Status / Licença | Requisitos (Win/VRAM) | O que faz | Como melhora o Catalog RNG | Dificuldade |
| --- | ---: | --- | --- | --- | --- | --- |
| [`facebookresearch/audiocraft`](https://github.com/facebookresearch/audiocraft) | 23,947 | Ativo (`2026-03-03`) · Código MIT (pesos **CC-BY-NC** — uso não-comercial!) | Windows/Python · NVIDIA ≥ 8–16 GB VRAM | Suíte da Meta com AudioGen (Text-to-SFX) e MusicGen | Bom para prototipagem e referência sonora (atenção à licença CC-BY-NC dos pesos!) | Média |
| [`surge-synthesizer/surge`](https://github.com/surge-synthesizer/surge) | 4,159 | Ativo (`2026-11-24`) · GPL-3.0 | Windows VST3/CLAP · CPU | Sintetizador híbrido open-source (wavetable, FM, modal/físico) | **100% livre comercialmente:** cria sub-bass de Slam, lasers *Hyperlaser*, sinos cristalinos e drones via `pedalboard` | Baixa |
| [`Stability-AI/stable-audio-tools`](https://github.com/Stability-AI/stable-audio-tools) | 3,920 | Ativo (`2026-11-01`) · MIT (pesos **Stable Audio Open Community License** — comercial grátis < US$ 1M/ano) | Windows/Python · NVIDIA ≥ 8–12 GB VRAM | Text-to-SFX estéreo 44.1 kHz até 47s (*Stable Audio Open*) | Gera camadas ricas de vento mágico, fogo, cristais estilhaçando e risers cinematográficos `Mythic+` | Média |
| [`haoheliu/AudioLDM2`](https://github.com/haoheliu/AudioLDM2) | 2,648 | Estável (`2024-09-29`) · Pesquisa (`NOASSERTION`) | NVIDIA ≥ 8 GB VRAM | Modelo clássico de difusão Text-to-Audio | Sucedido em agilidade e nitidez por **TangoFlux** e **Stable Audio Open** | Média |
| [`hkchengrex/MMAudio`](https://github.com/hkchengrex/MMAudio) | 2,329 | Ativo (`2026-02-23`) · MIT | Windows/Python · NVIDIA ≥ 8–12 GB VRAM | Video-to-Audio + Text-to-SFX sincronizado quadro a quadro (CVPR 2025) | Alimenta vídeos de preview do Blender e gera foley já sincronizado com o timing exato do golpe ou abertura do baú | Média |
| [`mtytel/vital`](https://github.com/mtytel/vital) | 2,218 | Estável (`2023-05-25`) · GPL-3.0 | Windows VST3/Standalone | Sintetizador spectral wavetable (já padrão em `audio-sfx.md`) | Base ideal de design manual para transientes metálicos, *sub-bass* 45–90 Hz e brilhos cristalinos | Baixa |
| [`declare-lab/TangoFlux`](https://github.com/declare-lab/TangoFlux) | 888 | Ativo (`2026-01-28`) · Código/pesos pesquisa (`NOASSERTION`) | Windows/Python · NVIDIA ≥ 6–8 GB VRAM | Flow-Matching 44.1 kHz ultrarrápido (~3.7s/clipe) com DPO (ICLR 2026) | Excelente fidelidade de prompt para impactos curtos, whooshes e foley elemental (checar licença antes de uso comercial final) | Média |
| [`chr15m/jsfxr`](https://github.com/chr15m/jsfxr) | 468 | Ativo (`2026-05-05`) · Unlicense | Windows · CPU (Node/Web) | Gerador procedural instantâneo de SFX retro/UI/arcade | Cria cliques de UI, bipes de *cooldown*, pick-ups de moeda e sons retrô para `classic_sword`/`bloxy_cola` sem GPU | Baixa |

---

## 5. Automação de Pipeline de Áudio & Batch Processing (`.ogg` / REAPER / DSP)

| Repositório (Link GitHub) | ⭐ Estrelas | Status / Licença | Requisitos | O que faz | Como melhora o Catalog RNG | Dificuldade |
| --- | ---: | --- | --- | --- | --- | --- |
| [`jiaaro/pydub`](https://github.com/jiaaro/pydub) | 9,805 | Ativo (`2026-03-19`) · MIT | Windows/Python + FFmpeg | Mixagem simples (`overlay`), fades e recorte de áudio em Python | Junta rapidamente 4 camadas (whoosh + transiente + sub + cauda) em lote por script | Baixa |
| [`librosa/librosa`](https://github.com/librosa/librosa) | 9,141 | Ativo (`2026-11-23`) · ISC | Windows/Python | Análise espectral, `effects.trim` e `pitch_shift` preservando duração | Corta silêncio inicial com precisão de milissegundos e cria 3–5 variações por arma sem alterar o timing | Baixa |
| [`spotify/pedalboard`](https://github.com/spotify/pedalboard) | 6,503 | Ativo (`2026-11-09`) · GPL-3.0 | Windows/Python (C++) | Cadeia de DSP rápida (Compressor, Limiter, Highpass, Reverb) + host **VST3 headless** | Processa centenas de arquivos em segundos **e** renderiza patches do **Surge XT** / **Vital** por código | Média |
| [`slhck/ffmpeg-normalize`](https://github.com/slhck/ffmpeg-normalize) | 1,544 | Ativo (`2026-11-17`) · MIT-style (`NOASSERTION`) | Windows CLI + FFmpeg | Normalização EBU R128 / True Peak `-1.0 dBTP` em lote para `.ogg` `48kHz`/`96kHz` | Garante volume padronizado e teto `-1.0 dBTP` obrigatório em todas as 28 Gears antes do upload | Baixa |
| [`ReaTeam/ReaScripts`](https://github.com/ReaTeam/ReaScripts) | 473 | Ativo (`2026-11-20`) · Community | Windows + REAPER | Biblioteca comunitária gigante de ReaScripts Lua/Python para REAPER | Automatiza nomeação de regiões, trim de silêncio e *Batch Render* direto para `assets/sfx/exported_ogg/` | Média |

> **Nota sobre ReaPack (`cfillion/reapack`):** O repositório do código-fonte [`cfillion/reapack`](https://github.com/cfillion/reapack) (⭐ 417 · LGPL-3.0) foi **arquivado em `2026-06-03`**, embora o pacote/índice `ReaTeam/ReaScripts` continue ativo para uso direto no REAPER.

---

## 6. Bibliotecas de Áudio no Roblox / Luau

| Repositório (Link GitHub) | ⭐ Estrelas | Status / Licença | Requisitos | O que faz | Como melhora o Catalog RNG | Dificuldade |
| --- | ---: | --- | --- | --- | --- | --- |
| [`Quenty/NevermoreEngine`](https://github.com/Quenty/NevermoreEngine) | 638 | Ativo (`2026-11-23`) · MIT | Wally / Rojo | Inclui `@quenty/soundplayer` (`SoundPlayer`, `LayeredSoundPlayer`, `SoundGroupTracker`) | Referência mais madura de arquitetura para SFX em camadas, `SoundGroup`s e randomização | Média |
| [`Sleitnick/RbxUtil`](https://github.com/Sleitnick/RbxUtil) | 480 | Ativo (`2026-11-21`) · MIT | Wally / Rojo | `Trove` + `Signal` + `Timer` | Garante desconexão segura de `GetMarkerReachedSignal("SFX")` e tween de ducking ao cancelar skill/morte | Baixa |
| [`howmanysmall/Janitor`](https://github.com/howmanysmall/Janitor) | 155 | Ativo (`2026-07-28`) · MIT | Wally / Rojo | Limpeza ultrarrápida de objetos temporários | Auxilia na limpeza de emitters e efeitos sonoros transitórios | Baixa |
| [`Pyseph/ObjectCache`](https://github.com/Pyseph/ObjectCache) | 20 | Ativo (`2025-03-19`) · MIT | Luau / Rojo | Pooling de `Part`/`Model` via `workspace:BulkMoveTo` | Substitui `Instance.new("Part")` + `Debris` em `SoundManager.PlaySound3D` zerando alocação em lutas intensas | Baixa |
| [`IITPP-Roblox/LocalAudio`](https://github.com/IITPP-Roblox/LocalAudio) | 8 | Ativo (`2025-11-13`) · MIT | Luau / Rojo | Reprodução orientada a dados no cliente sem instanciar centenas de `Sound`s parados | Reduz memória em ambiente com dezenas de armas/cutscenes de RNG. *(Evite o antigo [`Hasnain123Raza/ROBLOX-Audio-Manager`](https://github.com/Hasnain123Raza/ROBLOX-Audio-Manager) ⭐ 3, parado desde `2020-07-21`.)* | Baixa |

---

## Top 5 "Quick Wins" para Testar Hoje

1. **Effekseer (`effekseer/Effekseer`) + ImageMagick (`ImageMagick/ImageMagick`) + `pack_flipbook.py`:** Em menos de 30 minutos você cria flipbooks `4×4`/`8×8` anime com *alpha-bleed* sem borda escura para `Firebrand`, `Illumina` e `Ban Hammer`.
2. **Wiggle 2 (`shteeve3d/blender-wiggle-2`) + `Cautioned/Blender-Animations-Plugin`:** Dá vida imediata a baús Gacha rigados, capas e penduricalhos das armas em 1 clique no Blender antes de exportar.
3. **`fraktality/spr` (1 arquivo Luau) + `Pyseph/ObjectCache`:** Sem dependências pesadas — suaviza na hora a roleta RNG, cards de raridade e FOV com molas reais, e elimina criação/destruição repetida de partes em VFX/SFX 3D.
4. **`slhck/ffmpeg-normalize` + `spotify/pedalboard` + `librosa`:** Padroniza em lote toda a pasta `assets/sfx/` com corte de silêncio, compressor/limiter, `-1.0 dBTP` e exportação `.ogg` `48kHz`/`96kHz` Mono/Stereo pronta pro Roblox.
5. **`TeamSwordphin/ShapecastHitbox` + `SamyBlue/Lightning-Beams`:** Troca raycasts finos de espadas/adagas por shapecasts volumétricos justos e dá raios Bézier reais ao `Hyperlaser`, `Speed Coil` e `Azure Periastron`.

---

## Skills Geradas nesta Pesquisa
- [`.agents/skills/catalog-rng-animation-upgrade/SKILL.md`](../.agents/skills/catalog-rng-animation-upgrade/SKILL.md)
- [`.agents/skills/catalog-rng-vfx-upgrade/SKILL.md`](../.agents/skills/catalog-rng-vfx-upgrade/SKILL.md)
- [`.agents/skills/catalog-rng-sfx-upgrade/SKILL.md`](../.agents/skills/catalog-rng-sfx-upgrade/SKILL.md)
