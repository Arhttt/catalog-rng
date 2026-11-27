# Modern Audio & Layered SFX Pipeline — Catalog RNG

Leia esta skill antes de produzir, editar ou integrar qualquer efeito sonoro (combate, RNG roll, UI, cutscenes ou ambiente) em [`SoundManager.luau`](../../../src/ReplicatedStorage/Utility/SoundManager.luau).

---

## 1. Substituição do Padrão Antigo (2007–2011)

- **Problema Atual:** Quase toda a `SOUND_LIBRARY` usa IDs legados do Roblox (`12222216`, `12222200`, `12222046`, `12221984`, `12221976`) reciclados apenas variando `PlaybackSpeed`, sem camadas, sem `SoundGroup`s e sem *ducking*.
- **Padrão Moderno:** Design externo em camadas (**REAPER + Audacity + Vital**) exportado no formato ideal do Roblox (`.ogg`), mixado em `SoundGroup`s hierárquicos com *ducking* dinâmico e proteção contra polifonia excessiva.

---

## 2. Stack Externa Recomendada (Fora do Blender)

| Ferramenta | Função na Pipeline | Custo |
| --- | --- | --- |
| **REAPER (DAW Principal)** | Composição em múltiplas camadas, automação de filtros/pitch e *Batch Render* direto para `.ogg` | Avaliação gratuita / Licença indie acessível |
| **Vital (Sintetizador Spectral Wavetable)** | Criação de *sub-bass* de impacto, disparos *sci-fi*, transientes metálicos e brilhos cristalinos de RNG | Gratuito (tier base muito completo) |
| **Audacity** | Limpeza rápida de ruído, remoção de silêncio inicial (*trim*), cortes e checagem de forma de onda | Gratuito / Open Source |
| **Foley CC0 (Sonniss GDC / Freesound)** | Materiais orgânicos (madeira, metal, vento, fogo, estilhaços de gelo) para misturar com os patches do Vital | Gratuito (verificar licença CC0) |

---

## 3. Especificações Técnicas de Exportação para o Roblox

Salve os projetos brutos em [`assets/sfx/raw/`](../../../assets/sfx/raw/) e os arquivos prontos em [`assets/sfx/exported_ogg/`](../../../assets/sfx/exported_ogg/):

| Parâmetro | Padrão Obrigatório | Motivo |
| --- | --- | --- |
| **Formato** | **Ogg Vorbis (`.ogg`)** | Zero *silence padding* no início (diferente de `.mp3`), garantindo resposta imediata no frame do impacto |
| **Sample Rate** | **`48.000 Hz`** (`96.000 Hz` se o som for tocado em `PlaybackSpeed < 0.7` no Luau) | Evita perda de agudos e artefatos metálicos ao baixar pitch em golpes pesados |
| **Canais** | **Mono** para SFX 3D (`PlaySound3D`); **Stereo** apenas para UI, Música e Cutscenes | O motor de espacialização 3D do Roblox exige Mono para panear corretamente |
| **Normalização** | Pico máximo **`-1.0 dBTP`**, sem clipping, *fade-out* limpo de `10–30ms` no fim | Evita estalos/cliques e mantém volume consistente entre todas as 29 Gears |

---

## 4. Design de Som em Camadas (Layering no Luau & DAW)

Todo impacto ou habilidade importante deve combinar **3 a 4 camadas**:
1. **Whoosh / Swish:** Movimento de ar antes do contato (disparado no marker `Windup` / `HitStart`).
2. **Transiente de Impacto:** Estalo seco / metal / carne (0–40ms) para dar definição no meio da briga.
3. **Sub-Bass Punch:** Grave sintético (45–90 Hz no Vital) exclusivo para **Finishers, Guard Break e MeteorSlam**.
4. **Cauda Elemental:** Chiado de gelo, crepitar de fogo, arco elétrico ou eco mágico.

No [`SoundManager.luau`](../../../src/ReplicatedStorage/Utility/SoundManager.luau):
- **Randomização:** Varie `PlaybackSpeed` (`±8%` a `±14%`) e `Volume` (`±10%`) para golpes repetidos nunca soarem mecânicos.
- **Anti-Spam / Polifonia:** Limite instâncias simultâneas do mesmo `SoundEffect` (cooldown mínimo `0.035s–0.05s` e teto de ~8 sons 3D ativos por categoria) para evitar estourar a mixagem em lutas com vários players.

---

## 5. Hierarquia de `SoundGroup` e Ducking Dinâmico

Organize em `SoundService`:
```text
SoundService
├── Master (SoundGroup)
│   ├── Combat (SoundGroup)     -- M1, Skills, Impacts, Parry
│   ├── UI (SoundGroup)         -- Cliques, Roleta, Notificações
│   ├── Cutscene (SoundGroup)   -- Revelação Mythic / Godly / Impossible
│   └── Ambience (SoundGroup)   -- Vento, água do lobby, clima
```

- **Ducking Dinâmico:** Quando uma cutscene de RNG (`Mythic+`) iniciar ou um `MeteorSlam` / `GuardBreak` acertar próximo ao jogador local, faça *tween* rápido de `Ambience.Volume` (`-> 0.25`) e `Combat.Volume` (durante cutscene `-> 0.3`), restaurando em `0.45s` após o pico.
- **Preservar Preferência da Roleta:** Mantenha o `RollTick` discreto (`12221976`, `SoftEQ = true`, sem sino estridente na revelação comum), reservando fanfarras cinematográficas apenas para itens raros quando solicitado.
