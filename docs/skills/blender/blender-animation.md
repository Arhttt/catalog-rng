# Blender Animation & Modern Game Feel — Catalog RNG

Leia esta skill para criar, exportar e sincronizar **animações autorais feitas no Blender** (combate M1, skills, reações, baús rigados e cutscenes cinematográficas de RNG) no **Roblox Studio**.

---

## 1. Substituição do Padrão Antigo

- **Padrão Legado (`CombatAnimPoses.luau`):** keyframes procedurais em `CFrame` rígidos aplicados via `Motor6D.Transform` no `Stepped` servem apenas como *fallback* enquanto cada arma migra para o Blender.
- **Padrão Moderno:** Animações autorais em **R15** (ou rig custom de baú/boss) criadas no **Graph Editor** do Blender, importadas como `Animation` (`AnimationTrack`) e sincronizadas no Luau com **Markers**, **Hitstop**, **CameraShaker** e **Spring**.

---

## 2. Ferramentas Recomendadas no Blender

- **RBX_Toolbox / Blender-Animations-Plugin (Bridge):** importa o rig R15 do projeto direto para o Blender e exporta keyframes prontos para o **Animation Editor** do Roblox Studio.
- **Auto-Rig Pro + Animation Layers:** camadas não-destrutivas (base de respiração/idle + camada de golpe superior + camada de arma).
- **Graph Editor & NLA:** nunca deixe curvas lineares! Use *Bézier handles* com *ease-out* acentuado na antecipação e *ease-in* explosivo no impacto.

---

## 3. Anatomia Obrigatória de uma Animação Moderna (4 Fases + Peso Corporal)

1. **Anticipation (20–30% do clip):** Torção oposta de quadril (`LowerTorso`/`UpperTorso`), ombro recuado, cabeça focada no alvo; armas pesadas (`Ban Hammer`, `Darkheart`) demonstram massa antes de acelerar.
2. **Active Strike + Smear/Overshoot (10–15%):** Passagem rapidíssima (2–4 frames a `60 FPS` no Blender) com leve extensão além do arco final (*overshoot*) para passar velocidade extrema.
3. **Impact Hold / Follow-Through (20–30%):** Pausa de compressão corporal no ponto de contato + desaceleração orgânica do braço e da arma.
4. **Clean Recovery (25–35%):** Retorno fluido à *Combat Idle Stance* (com interpolação suave usando `FadeTime = 0.08..0.15` no `:Play()`).

> **Regra de Corpo Inteiro:** É proibido animar só braços e mãos. Quadris, joelhos, coluna, cabeça e mão livre devem contra-balancear cada golpe.

---

## 4. Contrato de Exportação, Prioridades e Animation Events (Markers)

Ao finalizar no **Animation Editor** do Roblox Studio, nomeie **Keyframe Markers** exatos nos frames chave:

| Marker | Quando Disparar | Ação no Cliente / Servidor |
| --- | --- | --- |
| `Windup` | Início do carregamento | Toca áudio sutil de preparação / brilho na arma |
| `HitStart` | Primeiro frame útil do golpe | Ativa `Trail` / `RaycastHitbox:HitStart()` |
| `VFX` | Ponto máximo do arco | Dispara Mesh de Slash / Flipbook na ponta (`BladeTipPoint`) |
| `SFX` | Frame do corte ou disparo | Chama `SoundManager.PlayLayered3D(...)` |
| `Hitstop` | Frame exato de contato | Aplica pausa de impacto sincronizada (`40–85ms`) |
| `HitEnd` | Fim da janela ativa | Desliga `Trail` e `RaycastHitbox:HitStop()` |

**Prioridades de `AnimationTrack`:**
- `Idle`: `Enum.AnimationPriority.Idle`
- `Movement` (corrida com arma): `Enum.AnimationPriority.Movement`
- `Block`: `Enum.AnimationPriority.Action`
- `M1 Combo`: `Enum.AnimationPriority.Action2`
- `Skills ([E]/[R])`: `Enum.AnimationPriority.Action3`
- `Reactions / Cutscene`: `Enum.AnimationPriority.Action4`

---

## 5. Sincronização de Game Feel no Luau

### A. Hitstop (Congelamento de Impacto)
No acerto de finishers, `Uppercut`, `Slam` e golpes pesados (`Ban Hammer`, `Greatsword`), pause o `AnimationTrack` do atacante (e do alvo no `HitStun`) por `0.045s – 0.085s` via `track:AdjustSpeed(0)` e restaure em `task.delay` usando `Trove` para **nunca travar a velocidade em `0`** se o player morrer ou for cancelado.

### B. Câmera & Sway Elástico
- **`CameraShaker` (`VFXHelper.Shake`):** micro-tremor direcional no frame `HitStart`/`Hitstop`, explosão no `MeteorSlam`.
- **`Spring` (`ReplicatedStorage.Packages.Spring`):** Punch suave de FOV (`-4` no windup, `+5` no lançamento/dash) e *weapon sway* orgânico ao mover a câmera.

### C. Cutscenes Cinematográficas de RNG (`Mythic` / `Godly` / `Impossible`)
- Para raridades altas, substitua a tela 2D simples por uma **sequência 3D na câmera**:
  1. Câmara faz zoom/órbita usando curva animada (ou Blender camera rig).
  2. Baú Gacha rigado abre com antecipação (tampa treme → destrava → abre com `Hitstop`).
  3. **Impact Frame** de 2–3 frames (`ColorCorrectionEffect`) + VFX Mesh + Flipbook + revelação do item girando com `Spring`.

---

## 6. Gate Obrigatório de Staging

Antes de importar o `.fbx` no Roblox Studio, renderize o preview da animação em [`assets/previews/animations/`](../../../assets/previews/animations/) via [`blender_preview.py`](../../../assets/scripts/blender_preview.py) (`--mode anim`) e aprove visualmente com o usuário ([`blender-preview.md`](./blender-preview.md)).
