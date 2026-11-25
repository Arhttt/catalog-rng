# Referência Técnica — PhotoCraft MCP, 4 Camadas Brancas, Flipbook `4×4` e QA de Bordas

> Extraído de [YorusDevs — How Opus 5.5 drew every visual effect in my Roblox game](https://www.youtube.com/watch?v=7VQpF5ERE0M) (`[OBSERVADO]`) com complementos obrigatórios para o pipeline do **Catalog RNG** (`[PROPOSTA]`).

---

## 1. Arquitetura PhotoCraft + MCP `[OBSERVADO]`

- **Repositório upstream:** `https://github.com/storytold/photocraft` (editor em Rust, licença MIT ou Apache-2.0, servidor MCP incluso — `01:25`).
- **Especificação de canvas observada (`01:42`):** `1024 × 1024 px`, `72 ppi`, `RGB/8`, fundo escuro neutro para inspeção de contraste de camadas brancas.
- **Primitivas de API observadas (`01:42`, `01:50`):**
  - `layer.new.layer` — cria camada isolada por papel (`Rim`, `Body`/`Mid`, `Hot Core`/`Core`, `Glow`).
  - `path.set` — envia lista ordenada de âncoras 2D JSON (`[{"anchor": [80.4, 618.6]}, ...]`) para preenchimento vetorial preciso sem simulação de mouse.
  - `filter.blur.gaussianBlur` — suaviza exclusivamente a camada `Glow` (ou bordas secundárias), preservando nitidez em `Core` e `Rim`.
  - Captura de imagem do canvas — retorna renderização para autoinspeção multimodal do agente.

---

## 2. Anatomia das 4 Camadas Brancas Desacopladas `[OBSERVADO]` + `[PROPOSTA]`

Desenhadas propositalmente em **branco puro (`#FFFFFF`) com canal alpha** (`02:19–02:56`) para que o código Luau aplique matizes independentes:

| Ordem (Z / Stack) | Nome no Vídeo | Papel Visual | Colorização Sugerida no Catalog RNG `[PROPOSTA]` |
| :---: | --- | --- | --- |
| **1 (Fundo)** | `Glow` | Halo difuso amplo gerado com `gaussianBlur` | `weapon.AccentColor` ou `weapon.SecondaryColor` com baixa opacidade (`0.45–0.75`) |
| **2** | `Rim` | Borda/contorno externo recortado (*scallops*, *wisps*) | `weapon.AccentColor` (ou cor escura de contraste para leitura sobre o mapa claro diurno!) |
| **3** | `Body` (`Mid`) | Corpo principal da forma, rasgos internos (*rips*) e massa do arco | Gradiente `weapon.AccentColor` → `weapon.SecondaryColor` |
| **4 (Topo)** | `Hot Core` (`Core`) | Núcleo estreito e super brilhante de alta energia | `Color3.new(1, 1, 1)` ou mistura `85% Branco + 15% SecondaryColor` (`LightEmission = 1`) |

> **Nota para leitura no mapa fixo `[PROPOSTA]`:** Diferente de arenas noturnas, o mapa do Catalog RNG possui áreas claras/diurnas (tons claros, verde-azulado, madeira). Ao usar 4 camadas no estilo anime, configure `Rim` ou um `Beam` subjacente escuro (`DarkUnder`, `LightEmission = 0`) em golpes principais para manter silhueta nítida sem escurecer o mapa.

---

## 3. Estrutura Temporal de Flipbook `4×4` (16 Frames) `[OBSERVADO]`

Observado no código `anime_draw2.py` (`01:17`) e na correção do Step 5 (`03:02–03:25`):

- **Sheet final:** `1024 × 1024 px` dividido em grade **`4 × 4`** (cada célula = **`256 × 256 px`**).
- **Fases dos 16 quadros (`0..15`):**
  1. **Frames `0..7` (Grow In):** O arco nasce da cauda em direção à ponta da lâmina (`sweep`), aumentando espessura e envelope com o movimento.
  2. **Frames `8..9` (Live / Hold):** Pico de extensão, núcleo máximo e presença total do corte.
  3. **Frames `10..15` (Break Apart / Dissolve):** Rasgos transversais atravessam o arco; borda em *scallops* se fragmenta; cauda deixa fios finos (*wisps*) até zerar.
- **Regra obrigatória anti-*flat-ends* (`03:10–03:25`):** Em **todos os 16 frames**, tanto a cabeça quanto a cauda do arco devem afinar até largura zero (*tapered points*). Nunca cortar um frame em seção transversal reta onde a curva interrompe.

---

## 4. Regras de QA Programático e Moderação `[OBSERVADO]` + `[PROPOSTA]`

### A. Regra de Margem `edge_hits` (`04:05–04:10`)
- **Problema:** Qualquer pixel visível (`alpha > 0`) próximo demais da borda de uma textura ou célula cria uma linha/caixa quadrada ao ser escalado ou filtrado no Roblox.
- **Regra do vídeo:** Nenhum pixel não transparente pode ficar a menos de **`4 pixels`** da borda (`hits = edge_hits("new-slash", 1024)` → `edge hits: none`).
- **Extensão obrigatória no Catalog RNG (`[PROPOSTA]`):** Validar **também** a margem interna de **cada uma das 16 células (`256×256`)** do flipbook `4×4`, para evitar sangramento de um frame para o vizinho durante filtragem bilinear/trilinear no GPU mobile.
- **Script padrão do projeto:** `.agents/skills/catalog-rng-vfx-upgrade/templates/edge_hits_qa.py`.

### B. Regra Anti-Moderação para Cor Vermelha (`04:10–04:23`)
- **Risco observado:** Erro `403 · User is moderated` ao subir sprites de cortes vermelhos contendo gotículas/respingos interpretados como sangue.
- **Regra dura:**
  - **Permitido em vermelho:** `Glow` (aura difusa), `Flame` (chama contínua/línguas de fogo) e `Smoke` (fumaça/névoa densa).
  - **Proibido em vermelho:** Gotículas isoladas, respingos (*splatter*), gotas caindo ou manchas orgânicas no solo.
- **Aplicação direta no Catalog RNG (`[PROPOSTA]`):** Ao evoluir VFX de `firebrand`, `crimson_staff`, `red_hyperlaser`, `epicsauce`, `Mythic` e `Impossible`, mantenha partículas de faísca em formato estelar/cristalino (`StarFlare`) ou tonalidade laranja/âmbar/branca no núcleo, nunca gotas vermelhas arredondadas.
