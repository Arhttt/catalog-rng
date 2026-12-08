# Análise do Workflow de Animação Assistida por IA (`YorusDevs / X8L-mP92zcA`) e Adaptação ao Catalog RNG

> **Escopo:** Estudo técnico do vídeo *"How I made all my Roblox sword animations with Opus 5.5"* ([`youtube.com/watch?v=X8L-mP92zcA`](https://www.youtube.com/watch?v=X8L-mP92zcA), canal `YorusDevs`, `06:36`) e adaptação oficial ao projeto **Catalog RNG** (`100% R6`, Zero Trust, Rojo, Blender-First/Preview Gate, mobile low-end e mapa intocável).

---

## 1. Síntese Factual do Vídeo (`[OBSERVADO]`)

- **Papel real da IA:** O autor afirma explicitamente que nem ele nem a IA animam bem do zero por prompt puro (`t=00:07–00:15`). `"Opus 5.5"` não é mencionado em áudio nem em tela; o fluxo usa um agente de IA (`Claude` ou `Codex`, `t=00:38–00:40`) para escrever e executar scripts de automação, conversão matemática, solver de IK, filtro geométrico anti-clipping e empacotamento em Luau.
- **Pipeline 1 — Packs da Unreal Engine (`Fab.com`):**
  1. Selecionar packs gratuitos/pagos verificando licença de uso fora da Unreal (`fab.com/eula · Standard License`, `t=01:05–01:10`).
  2. Exportar clipes em modo headless (`export_clip.py` via `unreal.AnimPoseExtensions`, `0 WINDOWS`, `t=01:28–01:36`) para JSON (`[px, py, pz, qx, qy, qz, qw]` em 71 ossos/frame).
  3. Retargeting para o rig destino (`t=01:51–02:17`) + passe automático de clearance frame a frame para manter a lâmina fora do torso/cabeça (`1,700 -> 67` frames com clipping corrigidos, `t=02:36–02:46`).
  4. Compilar em dados compactos de jogo em Luau lidos identicamente pelo cliente e pelo servidor (`CombatService.luau`, `t=02:53–03:07`).
- **Pipeline 2 — FreeMoCap (`t=03:22–05:59`):**
  - Requer **2 ou 3 câmeras sincronizadas** + tabuleiro Charuco impresso (`7×5`, `58mm`) + detector `MediaPipe` (`v2.0.0-alpha.25`) para gerar `.blend`/`.fbx`/`.bvh` (1 câmera gera profundidade zero, `t=04:10–04:14`).
  - Limitações explícitas: perda de torção em braços retos, ausência da espada na captura, ausência de plano de chão real e necessidade de FPS alto para golpes rápidos (`t=05:33–05:59`).
- **Regra do autor (`t=06:00–06:04`):** usar animações existentes (Unreal/FBX) sempre que existirem; recorrer ao FreeMoCap apenas para movimentos inéditos.

---

## 2. Adaptação Oficial ao Catalog RNG

### 2.1 Rig Oficial (`100% R6`) vs. Vídeo (`R15`)
- O vídeo visa **R15** (`15 parts`, IK de cotovelo em 2 segmentos, `UpperTorso`/`LowerTorso`, `LeftHand`).
- No **Catalog RNG**, todo combate, cosméticos e empunhadura são **estritamente R6** (`CLAUDE.md`). Portanto:
  - **Descartado:** retargeting R15, IK de cotovelo/joelho em 2 segmentos e `LeftHand` R15.
  - **Adotado:** exportação para **tabelas compactas data-driven em Luau** (`src/ReplicatedStorage/Utility/GearAnimClips/`), mantendo **conjugação exata `c0Rot:Inverse() * R * c0Rot`**, clamp seguro de `RootJoint`, pulso virtual `RightGearGrip`/`LeftGearGrip` e **`PlayingTrackCountWhileArmed == 0`** (zero `AnimationTrack` disputando `Motor6D.Transform` enquanto uma Gear está armada).

### 2.2 Cues Determinísticos, Zero Trust e Hitbox Server-Authoritative
- **Zero Trust preservado:** o cliente **nunca** envia eventos de acerto ou marcas de animação como fonte de verdade para dano.
- **Alinhamento cliente ↔ servidor:** cada clipe em `GearAnimClips` declara `Duration`, `HitTimeFrac` e `Cues` ordenados por progresso normalizado `t ∈ [0, 1]`.
  - No **servidor** (`CombatService.luau`), `hitDelay` consulta `GearAnimClips.GetHitDelay(...)` (com `math.clamp` de segurança) mantendo `GetPartBoundsInBox`, `BattleZone`, estamina, stun e bloqueio frontal 100% server-authoritative (sem substituir pela hitbox fina `blade(s,t)` em PvP rápido).
  - No **cliente** (`LocomotionController.luau`), `onStepped` dispara os `Cues` no progresso exato (`VFX` → `GearVFXDirector`, `SwingSFX`/`WindupSFX` → `GearSFXProfiles`, `TrailOn`/`TrailOff` → `setGearTrailTokenized`), pausando junto ao `Hitstop` e cancelando em stun/ragdoll.

### 2.3 QA Anti-Clipping R6 & Orçamento Mobile
- O script offline `assets/scripts/compile_r6_anim_clip.py` executa `run_blade_clearance_qa` via cinemática direta R6 (`RootJoint -> Torso -> RightArm/LeftArm -> RightGearGrip/LeftGearGrip -> BladeBase..BladeTip`), verificando interseção contra os volumes orientados (OBBs) de `Torso` e `Head` em **todos os frames** e aplicando ajuste conservador de ombro/pulso quando necessário.
- Métricas gravadas em `assets/previews/animations/<nome>/qa_report.json`: `blade_clip_frames_before`, `blade_clip_frames_after`, `max_penetration_before`, `max_penetration_after` e bloco `provenance`.
- **Orçamento Mobile:** clipes compartilhados por `AnimFamily` (`Sword`, `Katana`, `Greatsword`, `Hammer`, `Daggers`, `Shield`), reamostrados em **10–16 frames** por golpe (`<= 4 KB/golpe`, `< 120 KB` total), pré-bakeados uma única vez no boot (`ClipPlayer.Bake`) sem alocações por frame no `Stepped`.

### 2.4 Política de Licenças, Ferramentas Externas e Escopo
- **Fab.com / Unreal Engine:** se usada para extrair packs externos, a UE deve ficar **fora do repositório** (em `../CatalogRNG_Tools/`). Cada pack exige verificação prévia de licença (`Fab Standard License` permitindo uso fora da Unreal) registrada em `provenance` no `qa_report.json`.
- **FreeMoCap:** licença **AGPL-3.0** — nunca incorporar código-fonte do FreeMoCap ao repositório; usar estritamente como ferramenta local offline quando necessário.
- **Mapa intocável:** nenhuma etapa altera `Services/World/*`, `WorldSetup.luau` ou `WorldAnimator.luau`.
