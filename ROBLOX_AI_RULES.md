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

1. **Blender-First & Staging Gate Obrigatório:**
   - **Proibido criar Hero Assets, armas novas ou baús empilhando dezenas de `Part`s (`estilo 2018`).** Construções de produção devem ser modeladas no **Blender**, com PBR bakeado (`SurfaceAppearance`: `_Color`, `_Normal` OpenGL `+Y`, `_Roughness`, `_Metalness`) e exportadas via `assets/scripts/blender_export_roblox.py` (`global_scale = 0.01`, `-Z` forward, `+Y` up).
   - **Preview Obrigatório (`docs/skills/blender/blender-preview.md`):** Antes de exportar `.fbx`, gere a pré-visualização em `assets/previews/` (`blender_preview.py`) ao lado do boneco R15 + wireframe + Face Orientation e aguarde aprovação visual.
   - Roupas e armaduras devem respeitar a malha R15 e **Layered Clothing** (`InnerCage`, `OuterCage`).
   - Armas heroicas (`gears`) devem conter `Handle`, `BladeBasePoint`, `BladeTipPoint`, `MuzzlePoint` e attachments `DmgPoint_1..N` para suporte progressivo ao `RaycastHitbox` (`CombatService` ainda aceita `GetPartBoundsInBox` como fallback legado).

2. **Animações Autorais, Hitstop & Câmera:**
   - Novos ataques, skills, baús e cutscenes devem usar **`AnimationTrack` exportada do Blender** (curvas Bézier no Graph Editor com *anticipation*, *overshoot* e *follow-through*) + **Keyframe Markers** (`Windup`, `HitStart`, `VFX`, `SFX`, `Hitstop`, `HitEnd`), mantendo `CombatAnimPoses.luau` apenas como fallback legado.
   - **Hitstop & Impact Frames:** Sincronize pausas curtas (`track:AdjustSpeed(0)` de `40–85ms` limpos via `Trove`) e `ColorCorrectionEffect` de 2–3 frames em finishers, parries e rolls `Mythic+`.
   - Use **`ReplicatedStorage.Packages.CameraShaker`** (ruído de Perlin) para tremores e **`ReplicatedStorage.Packages.Spring`** para *weapon sway*, FOV punch e UX responsiva.

3. **VFX Moderno em Camadas (`docs/skills/blender/blender-vfx.md`):**
   - Combine **Meshes 3D de VFX do Blender** (`<= 1.500 tris`, `DoubleSided = true`) + **Flipbooks** (`1024×1024`, `Grid4x4`/`Grid8x8` no `ParticleEmitter`) + **Beams/Trails** anti-torção (`VFXTextures.luau` + contraste escuro) + luz dinâmica (`PointLight`) + `BloomEffect` calibrado.

4. **Áudio & SFX Moderno (`docs/skills/audio/audio-sfx.md`):**
   - Produza SFX externamente (**REAPER + Vital + Audacity** em `.ogg`, `48kHz`/`96kHz`, Mono para 3D / Stereo para 2D/UI), com variação de pitch, *layering* (whoosh + impacto + sub-bass), `SoundGroup`s e *ducking* em `SoundManager.luau`. Evite reutilizar áudios padrão de 2007–2011.

---

## 3. Segurança e Arquitetura Cliente-Servidor (Anti-Exploit)

* **RNG Rolls:** O cliente solicita o giro (`RollRemote:InvokeServer()`). O Servidor calcula probabilidades, aplica poções/multiplicadores de sorte e grava via `ProfileService`. O cliente só recebe o resultado para animar a tela.
* **Combate:** O cliente só avisa intenção de ação (M1, Parry, Dash). O Servidor verifica estamina, parry frames, ativa a hitbox (`RaycastHitboxV4`) e calcula o dano.

---

## 4. Pacotes Instalados no Projeto

* **`ReplicatedStorage.Packages.RaycastHitbox`**: Detecção de acertos físicos com múltiplos raios (`DmgPoints`) na lâmina da arma.
* **`ReplicatedStorage.Packages.CameraShaker`**: Tremores de câmera para impacto visceral e cutscenes.
* **`ReplicatedStorage.Packages.Spring`**: Simulação física de molas para UI e câmera elástica.
* **`ReplicatedStorage.Packages.Trove`**: Limpeza de ciclo de vida e memória.
* **`ReplicatedStorage.Packages.Promise`**: Operações assíncronas do Catálogo e DataStore.
* **`ServerScriptService.Libs.ProfileService`**: Gerenciador de DataStore com *Session-Locking*.
