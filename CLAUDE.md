# CLAUDE.md — Diretrizes de Contexto e Economia de Tokens
Projeto: **Catalog RNG (Roblox Luau)**

Este arquivo é lido pelo **Claude Code**, **Gemini** e assistentes baseados em **GPT** para maximizar a precisão técnica e **reduzir o consumo de tokens em até 80%**.

---

## ⚡ 1. Regras de Ouro de Economia de Tokens (Token Economy)

1. **Edições Cirúrgicas (Nunca reescreva arquivos inteiros):**
   - Ao modificar scripts existentes, utilize substituições pontuais de blocos ou indique claramente a função modificada. Nunca reproduza 300 linhas de código inalterado apenas para alterar 3 linhas.
   
2. **Modularidade Estrita (Single Responsibility):**
   - Mantenha scripts e módulos enxutos (idealmente entre 80 e 150 linhas).
   - Não crie "God Scripts" com toda a lógica misturada. Separe em sub-módulos (`StaminaService`, `HitboxHandler`, `ParryValidator`, `RollCalculator`).
   - Módulos pequenos significam que a IA precisa ler e gerar muito menos tokens por iteração.

3. **Arquivos de Assinatura (Tipos em vez de Implementação):**
   - Para consultar APIs internas, leia primeiro os arquivos de configuração e definições de tipos (`export type`) em `src/ReplicatedStorage/Config/`. Evite ler códigos pesados de terceiros em `Packages/`.

4. **Comunicação Concisa:**
   - Seja direto e objetivo nas explicações. Priorize código funcional e decisões arquiteturais em vez de longos preâmbulos conversacionais.

---

## 🛠️ 2. Padrões Obrigatórios de Luau Moderno

* **Tipagem Estrita:** Sempre use `--!strict` no topo de todo script.
* **Biblioteca `task`:** Exclusivamente `task.wait()`, `task.spawn()`, `task.defer()`, `task.delay()`. Proibido `wait()`, `spawn()`, `delay()`.
* **Física:** Use `LinearVelocity`, `AlignOrientation`, `VectorForce`. Nunca `BodyVelocity` ou `BodyGyro`.
* **Serviços:** Instancie no topo via `game:GetService("...")`. Proibido `game.Players` ou `Workspace` maiúsculo.
* **Instanciação:** Crie instâncias sem o segundo argumento (`Instance.new("Part")`), configure propriedades e sete `.Parent` por último.

---

## 🔒 3. Fronteira de Segurança Cliente-Servidor (Zero Trust)

* **RNG Rolls:** O cliente apenas envia o pedido (`RollRemote:InvokeServer()`). O Servidor calcula probabilidades com `Random.new()`, aplica bônus de sorte, grava via `ProfileService` e retorna o resultado.
* **Combate:** O cliente dispara o aviso de ataque ou bloqueio. O Servidor valida estamina, parry frames, gerencia o `RaycastHitboxV4` e aplica dano. O cliente nunca informa dano.

---

## 📁 4. Mapa Rápido da Arquitetura

```text
assets/                  -- Blender (.blend/.fbx), PBR, flipbooks, SFX (.ogg) e previews/
docs/skills/             -- Regras de domínio (blender/, audio/, combat/, characters/, economy/, ui/)
.agents/skills/          -- Agent Skills executáveis (criação de Gears, VFX Anime, upgrades Blender/VFX/SFX)
src/
├── ReplicatedStorage/
│   ├── Config/          -- Metadados leves (Rarities, CatalogItems, WeaponsData, GearGripProfiles, EconomyConfig)
│   ├── Packages/        -- RaycastHitbox, CameraShaker, Spring, Trove, Promise, ObjectCache, LightningBeams
│   └── Utility/         -- VFXHelper, VFXTextures, VFXPrimitives, GearVFXDirector, GearVFX/*, GearAnimRegistry, GearSFXProfiles, SoundManager
├── ServerScriptService/
│   ├── Libs/            -- ProfileService (DataStore com Session-Lock)
│   └── Services/        -- RollService, CombatService, CombatRagdoll, GearVisualService, ZoneService, CustomizerService, World/
└── StarterPlayer/
    └── StarterPlayerScripts/
        ├── Controllers/ -- LocomotionController, RollController, ZoneController, UIController, WorldAnimator, AdminController
        └── UI/          -- UITheme, RollAnimator, ForgeView, SkillTreeView, InventoryViews, SkinsView
```

---

## 🏛️ 5. Padrão Moderno de Assets 3D, VFX, Animação & Preview Gate

* **Padrão Canônico de Gears, Animações R6 & VFX Anime (Runtime):** Todo novo equipamento, combo M1/M2, Skill `[E]`/`[R]`, aura passiva ou ajuste de empunhadura DEVE seguir obrigatoriamente [`.agents/skills/catalog-rng-gear-creation/SKILL.md`](.agents/skills/catalog-rng-gear-creation/SKILL.md) e [`.agents/skills/catalog-rng-anime-vfx-skills/SKILL.md`](.agents/skills/catalog-rng-anime-vfx-skills/SKILL.md) (módulos desacoplados, autoridade única por junta e zero fallback genérico).

* **Blender-First (Fim do "Estilo 2018"):** Novos Hero Assets (armas/gears, baús gacha, portais e props de destaque) devem ser modelados no **Blender** com bake PBR para `SurfaceAppearance` (respeitando `docs/skills/blender/blender-modeling.md`). `DetailHelpers.luau` / primitivas ficam restritas apenas a *blockouts* temporários ou manutenção de terreno legado.
* **Animações & Game Feel Modernos:** Prefira `AnimationTrack` autoral do Blender com Graph Editor e *Keyframe Markers* sincronizados com **Hitstop**, **Impact Frames**, **CameraShaker** e **Spring** (`docs/skills/blender/blender-animation.md`).
* **VFX & Áudio em Camadas:** Combine Meshes 3D de VFX do Blender + Flipbooks (`Grid4x4`/`Grid8x8`) + `Beam`s anti-torção (`VFXTextures.luau`) + SFX em `.ogg` mixados em `SoundGroup`s (`docs/skills/blender/blender-vfx.md`, `docs/skills/audio/audio-sfx.md`).
* **Preview Gate Obrigatório (`assets/previews/`):** Nunca exporte `.fbx` ou importe asset novo sem primeiro rodar `assets/scripts/blender_preview.py` e obter aprovação visual do usuário (`docs/skills/blender/blender-preview.md`).
