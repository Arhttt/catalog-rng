# ROBLOX LUAU & AI DEVELOPMENT GUIDELINES
Projeto: **Catalog RNG**

Este documento estabelece as regras e padrões de arquitetura para qualquer Inteligência Artificial ou desenvolvedor trabalhando neste repositório. O objetivo é garantir código robusto, livre de alucinações de APIs obsoletas, performático, visualmente impressionante e à prova de exploits.

---

## 1. Padrões do Luau Moderno

1. **Tipagem Estrita:**
   - Sempre declare `--!strict` na primeira linha de qualquer script ou ModuleScript.
   - Utilize tipos explícitos para argumentos de funções, retornos e tabelas de configuração (`export type ...`).

2. **Serviços do Roblox:**
   - Sempre utilize `game:GetService("NomeDoServico")` no topo do arquivo.
   - **Proibido:** `game.Players`, `game.ReplicatedStorage`, `Workspace` em maiúsculo (use a variável global `workspace`).
   ```luau
   local Players = game:GetService("Players")
   local ReplicatedStorage = game:GetService("ReplicatedStorage")
   local TweenService = game:GetService("TweenService")
   local RunService = game:GetService("RunService")
   local Debris = game:GetService("Debris")
   ```

3. **Biblioteca `task` (Nunca use funções legadas de tempo):**
   - **Proibido:** `wait()`, `spawn()`, `delay()`.
   - **Obrigatório:** `task.wait()`, `task.spawn()`, `task.defer()`, `task.delay()`.

4. **Instanciação Segura:**
   - **Proibido:** Passar o `Parent` no segundo argumento de `Instance.new("Part", parent)`.
   - **Obrigatório:** Instanciar, configurar propriedades e atribuir o `.Parent` por último.

5. **Física Moderna (Constraints):**
   - **Proibido:** `BodyVelocity`, `BodyGyro`, `BodyPosition` (descontinuados pelo Roblox).
   - **Obrigatório:** `LinearVelocity`, `AlignOrientation`, `AlignPosition`, `VectorForce` com `Attachment`.

6. **Eventos e Métodos:**
   - Sempre use `:Connect()`, nunca `:connect()`.
   - Sempre use `:Destroy()`, nunca `:Remove()`.

---

## 2. Efeitos Visuais (VFX), Game Feel, Modelagem Blender & Áudio

1. **Blender 5.3 MCP + Asset QA Obrigatório ([`.agents/skills/blender-core/SKILL.md`](.agents/skills/blender-core/SKILL.md)):**
   - **Proibido criar Hero Assets, armas novas ou baús empilhando dezenas de `Part`s (`estilo 2018`).** Construções de produção devem ser modeladas no **Blender 5.3** (via MCP ao vivo `mcp-for-blender` ou headless), seguindo [`blender-modeling-roblox`](.agents/skills/blender-modeling-roblox/SKILL.md), com texturas bakeadas (`SurfaceAppearance`: `_Color`, `_Normal` OpenGL `+Y`, `_Roughness`, `_Metalness`) e exportadas via `export_asset.py --preset roblox` (`assets/fbx/`).
   - **Asset QA Obrigatório ([`blender-asset-qa`](.agents/skills/blender-asset-qa/SKILL.md)):** Antes de exportar `.fbx`, valide `qa_check.py --profile roblox` e inspecione visualmente via MCP `look` (`solid`/`material` + `wireframe`) ao lado do boneco **R6** até `"pass": true`.
   - Roupas e acessórios devem respeitar o rig **R6** oficial do projeto (sem Layered Clothing R15).
   - Armas heroicas (`gears`) devem conter `Handle`, `BladeBase`, `BladeTip`, `MuzzlePoint` (e `StaffTip`/`ShieldFace` quando aplicável). O combate atual usa detecção espacial server-side (`GetPartBoundsInBox`) em `CombatService.luau`.

2. **Animações Autorais R6 ([`blender-animation-r6`](.agents/skills/blender-animation-r6/SKILL.md)), Hitstop & Câmera:**
   - Novos ataques, skills, baús e cutscenes devem ser animados no Blender 5.3 com rig **R6** (`roblox_animations` / `Cautioned`, curvas Bézier no Graph Editor com *anticipation*, *overshoot* e *follow-through*, canal `QUATERNION`, sem escalar ossos) + **Keyframe Markers** (`Windup`, `HitStart`, `VFX`, `SFX`, `Hitstop`, `HitEnd`), mantendo `CombatAnimPoses.luau` apenas como fallback legado.
   - **Hitstop & Impact Frames:** Sincronize pausas curtas (`track:AdjustSpeed(0)` de `40–85ms` limpos via `Trove`) e `ColorCorrectionEffect` de 2–3 frames em finishers, parries e rolls `Mythic+`.
   - Use **`ReplicatedStorage.Packages.CameraShaker`** (ruído de Perlin) para tremores e **`ReplicatedStorage.Packages.spr`** para UX responsiva e FOV punch.

3. **VFX Moderno em Camadas ([`blender-vfx-stylized`](.agents/skills/blender-vfx-stylized/SKILL.md)):**
   - Combine **Meshes 3D de VFX do Blender** (`<= 1.500 tris`, `DoubleSided = true`) + **Flipbooks `4×4` em 4 camadas brancas desacopladas** (`Glow`, `Rim`, `Body`, `Hot Core` em `1024×1024`, QA `edge_hits >= 4px`, com LOD mobile em `VFXPrimitives.luau`) + **Beams/Trails** anti-torção (`VFXTextures.luau`) + luz dinâmica (`PointLight`) + `BloomEffect` calibrado. Respeite a **Regra do Vermelho** (sem nuvens/gotas opacas de sangue em golpes vermelhos).

4. **Áudio & SFX Moderno (`docs/skills/audio/audio-sfx.md`):**
   - Produza SFX externamente (**REAPER + Vital + Audacity** em `.ogg`, `48kHz`/`96kHz`, Mono para 3D / Stereo para 2D/UI), com variação de pitch, *layering* (whoosh + impacto + sub-bass), `SoundGroup`s e *ducking* em `SoundManager.luau`. Evite reutilizar áudios padrão de 2007–2011.

---

## 3. Segurança e Arquitetura Cliente-Servidor (Anti-Exploit)

* **RNG Rolls:** O cliente solicita o giro (`RollRemote:InvokeServer()`). O Servidor calcula probabilidades, aplica poções/multiplicadores de sorte e grava via `ProfileService`. O cliente só recebe o resultado para animar a tela.
* **Combate:** O cliente só avisa intenção de ação (M1, M2, Parry, Dash, Skill1/2). O Servidor (`CombatService.luau`) verifica estamina, cooldowns, parry frames, executa a detecção espacial server-side (`GetPartBoundsInBox`) e calcula o dano.

---

## 4. Pacotes Instalados no Projeto (Alinhado ao ADR-004)

* **Ativos (uso recomendado):**
  * **`ReplicatedStorage.Packages.Trove`**: Limpeza determinística de conexões, instâncias e tracks.
  * **`ReplicatedStorage.Packages.ObjectCache`**: Pool O(1) para instâncias de VFX e áudio.
  * **`ReplicatedStorage.Packages.spr`**: Animações suaves por mola para UI/UX.
  * **`ReplicatedStorage.Packages.LightningBeams`**: Efeitos de raios e arcos elétricos.
  * **`ReplicatedStorage.Packages.CameraShaker`**: Tremores de câmera para impacto visceral e cutscenes (junto de `VFXHelper.PunchFOV`).
  * **`ServerScriptService.Libs.ProfileService`**: Gerenciador de DataStore com *Session-Locking*.
* **Legados / Não introduzir novas dependências (ADR-004):** `Promise`, `RaycastHitbox`, `ShapecastHitbox` e `Spring.luau` (o combate ativo em `CombatService.luau` usa detecção espacial server-side via `GetPartBoundsInBox`).
