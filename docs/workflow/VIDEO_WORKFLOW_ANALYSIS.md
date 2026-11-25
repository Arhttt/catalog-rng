# Análise de Workflow em Vídeo — VFX Procedural por Código + MCP (Catalog RNG)

> **Fonte estudada:** [How Opus 5.5 drew every visual effect in my Roblox game](https://www.youtube.com/watch?v=7VQpF5ERE0M) — Canal **YorusDevs** · Duração **`05:01`** (`301s`) · Publicado em **`2026-11-08`**.
>
> **Cobertura e honestidade:** O vídeo foi analisado integralmente do `00:00` ao `05:01` (transcrição completa com timestamps + 60 frames extraídos a cada 5s + 10 frames em alta resolução 720p dos prompts, trechos de código e telas de editor). Todos os fatos retirados diretamente do áudio ou da tela estão marcados como **`[OBSERVADO]`** com timestamp; qualquer adaptação para o **Catalog RNG** está marcada como **`[PROPOSTA]`**. Não houve trechos sem cobertura.
>
> **Escopo Protegido (Mapa Intocável):** Por decisão de escopo do projeto, o mapa atual (`Services/World/*`, `WorldSetup.luau`, `WorldAnimator.luau`) está aprovado e **fora de escopo**. Qualquer aplicação do workflow do vídeo para cenários, iluminação de ambiente ou props do mapa é registrada apenas como **"não aplicável por decisão de escopo"**.

---

## 1. Resumo Executivo

- **`[OBSERVADO]` (`00:00–00:16`, `02:50–02:56`)**: O criador produziu cerca de **500 texturas de VFX** alimentando **37 pacotes de VFX** em seu jogo Roblox sem desenhar manualmente, usando um agente de IA local conectado via **MCP (Model Context Protocol)** ao editor de imagem open-source **PhotoCraft** (fork próprio **YorusPhoto**) combinado com scripts Python geométricos.
- **`[OBSERVADO]` (`00:55–01:19`, `02:32–03:25`)**: Em vez de gerar uma imagem pronta e chapada em geradores de imagem por IA, a IA escreve código geométrico (`anime_draw2.py`) para desenhar formas vetoriais (`[{"anchor": [x, y]}, ...]`) em **4 camadas brancas separadas** (`Rim`, `Body`/`Mid`, `Hot Core`, `Glow`) e em **flipbooks `4×4` (16 frames)** que crescem, sustentam e se desfazem com pontas afinadas (*tapered ends*).
- **`[OBSERVADO]` (`03:48–04:30`)**: O processo inclui 3 guardrails críticos após erros reais em produção: revisão visual humana contra arte "Nintendo 64" / simétrica; validação programática de margem mínima de **4 pixels livres nas bordas (`edge_hits`)** para eliminar caixas quadradas no Roblox; e bloqueio estrito contra respingos vermelhos que simulam sangue e causam moderação (`403 · User is moderated`).
- **`[PROPOSTA]` (Impacto no Catalog RNG):** O projeto já possui arquitetura runtime modular `O(1)` (`GearVFXDirector` + 5 módulos temáticos + `VFXPrimitives` com `ObjectCache` + `VFXTextures`), mas hoje depende de apenas **12 texturas estáticas** (`VFXTextures.luau`) e não possui nenhum flipbook `4×4` em `assets/flipbooks/`. Adotar o padrão de **4 camadas brancas + flipbook `4×4` + `edge_hits` + Preview Gate + LOD Mobile** eleva drasticamente a qualidade visual de combate e cutscenes `Mythic+` sem quebrar a economia nem tocar no mapa.

---

## 2. Objetivo do Workflow e Ferramentas Observadas

### Objetivo
Permitir que desenvolvedores sem habilidade de pintura manual produzam **flipbooks e máscaras 2D de VFX estilizado (anime)** em escala, totalmente **recoloríveis em runtime** e livres de artefatos de recorte ou moderação no Roblox Studio.

### Stack e Ferramentas

| Ferramenta / Artefato | Origem / Status no Vídeo | Função no Pipeline | Alternativa / Encaixe no Catalog RNG `[PROPOSTA]` |
| --- | --- | --- | --- |
| **PhotoCraft** (`github.com/storytold/photocraft`) | `[OBSERVADO]` `00:31–00:35`, `01:25` — Open-source (Rust, licença MIT / Apache-2.0) com MCP embutido | Editor de imagem com API MCP (`layer.new.layer`, `path.set`, `filter.blur.gaussianBlur`, screenshot do canvas) | Manter como editor MCP recomendado para iteração visual rápida em camada; fork **YorusPhoto** `[OBSERVADO]` (`00:29`) não possui link público na descrição — usar upstream **PhotoCraft** |
| **Agente IA com execução local** (Claude Opus 5.5 / Codex) | `[OBSERVADO]` título, `00:37–00:40`, `01:17` | Clonar/compilar o editor, gerar scripts Python vetoriais, chamar MCP, inspecionar screenshots e corrigir defeitos | Antigravity / agente local atuando via `catalog-rng-vfx-upgrade` e `catalog-rng-quality-review` |
| **Python procedural (`anime_draw2.py`)** | `[OBSERVADO]` `01:17`, `01:50` | Gerar âncoras JSON (`[{"anchor": [x, y]}]`) de arcos, *scallops*, *rips* e *wisps* com semente determinística (`random.Random(23)`) | Script Python local + `Pillow` + `edge_hits_qa.py` + `assets/scripts/pack_flipbook.py` (já existente) |
| **Photoshop** | `[OBSERVADO]` `00:44–00:50` | Citado como compatível, mas **desnecessário** | Não obrigatório; priorizar PhotoCraft / Python / Material Maker / Effekseer gratuitos |
| **Validador `edge_hits`** | `[OBSERVADO]` `04:05–04:10` | Verificar que nenhum pixel não transparente chega a menos de 4 px da borda (`1024`) | Padronizar em `.agents/skills/catalog-rng-vfx-upgrade/templates/edge_hits_qa.py` antes do *alpha-bleed* (`ImageMagick`) |
| **Roblox Studio (4 camadas empilhadas)** | `[OBSERVADO]` `03:25–03:37` | Upload das 4 folhas `new-slash-sheet.png ×4` e empilhamento em runtime por golpe | Mapear via `VFXTextures.luau` + `VFXPrimitives.luau` (`Grid4x4` `OneShot`) + LOD para mobile low-end + rig **R6** |

---

## 3. Fluxograma do Pipeline Completo (Da Ideia ao Runtime Validado)

```mermaid
flowchart TD
    A["Ideia de VFX / Gear ou Raridade (WeaponsData / Rarities)"] --> B["Conectar Agente IA ao PhotoCraft MCP ou Gerador Python (Pillow)"]
    B --> C["Desenhar forma por código com âncoras JSON em fundo escuro (sem gerador flat)"]
    C --> D["Revisão Visual Iterativa: Anti-banana, sem pontas retas, rasgos no fluxo do arco"]
    D --> E["Separar em 4 Camadas Brancas Puras: Rim / Body / Hot Core / Glow (1024x1024)"]
    E --> F["Expandir para Flipbook 4x4 (16 frames): 0-7 Grow / 8-9 Hold / 10-15 Break Apart (tapered)"]
    F --> G{"edge_hits >= 4px livres em todas as células?"}
    G -- "Falhou" --> F
    G -- "edge hits: none" --> H{"Regra Vermelho + Direção de Arte OK?"}
    H -- "Defeito / N64 / Risco sangue" --> D
    H -- "Aprovado" --> I["Alpha-Bleed (ImageMagick) + pack_flipbook.py + Preview Gate (assets/previews/vfx/)"]
    I --> J{"Preview + asset_provenance_qa.json aprovados?"}
    J -- "Reprovado" --> D
    J -- "Aprovado" --> K["Upload para Roblox + Cadastro em VFXTextures.luau"]
    K --> L["Runtime R6: Empilhar até 4 camadas via VFXPrimitives (ObjectCache + Trove) + LOD Mobile"]
```

---

## 4. Engenharia Reversa Cronológica (10 Etapas Completas)

### Etapa 1 — Intro e Demonstração do Escopo
1. **Timestamp:** `00:00` – `00:29` `[OBSERVADO]`.
2. **Objetivo:** Provar que o método funciona em escala real de produção antes de ensinar os passos, mantendo transparência sobre limitações `[OBSERVADO]`.
3. **O que o criador faz:** Exibe clipes de combate no Roblox com cortes, explosões, auras e raios (`00:00–00:09`); mostra uma planilha/grade gigante com cerca de **500 texturas** desenhadas por código (`00:10–00:16`); mostra um desenho de boneco palito com `"I CAN'T DRAW"` (`00:15`); abre o editor **YorusPhoto** vazio e exibe o corte desenhado ao vivo em `LIVE · NOV 6` (`00:20–00:29`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Roblox game (`85283177571368`), YorusPhoto (canvas escuro `1024×1024`), biblioteca de texturas de VFX `[OBSERVADO]`.
5. **Como funciona tecnicamente:** Todas as texturas exibidas na grade (`00:10`) são máscaras em escala de cinza/branco ou flipbooks pré-gerados por scripts e renderizados via código vetorial, permitindo reutilização em múltiplos golpes `[OBSERVADO]`.
6. **Prompts usados:** Nenhum prompt exibido nesta etapa `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Mostrar ao vivo não só o acerto final, mas também os erros que a IA comete (`00:25–00:29`), para calibrar expectativas reais de produção `[OBSERVADO]`.
8. **Resultado esperado:** Clareza sobre o resultado visual final alcançável em Roblox (combates estilo battlegrounds com múltiplos cortes e auras) sem pintura manual `[OBSERVADO]`.
9. **Problemas e limitações:** O resultado inicial mostrado (`00:00–00:09`) tem alta densidade de camadas e brilho intenso, o que em dispositivos móveis fracos pode gerar queda de FPS e poluição visual se usado sem orçamento/LOD `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Utilizar o catálogo já existente em `src/ReplicatedStorage/Utility/VFXTextures.luau` e a arquitetura `GearVFXDirector.luau` + `VFXPrimitives.luau` em rig **R6**, respeitando os limites de `MAX_PARTICLES_PER_BURST = 36` e o **Preview Gate** em `assets/previews/vfx/` antes de qualquer upload `[PROPOSTA]`.

---

### Etapa 2 — What You Need (Requisitos Mínimos)
1. **Timestamp:** `00:29` – `00:55` `[OBSERVADO]`.
2. **Objetivo:** Definir a stack mínima necessária e remover a barreira de entrada (habilidade artística ou software pago) `[OBSERVADO]`.
3. **O que o criador faz:** Apresenta o **YorusPhoto** como seu fork do **PhotoCraft** (grátis e open source) e explica que basta um agente de IA que rode comandos no PC (**Claude** ou **Codex**); descarta **Photoshop** como obrigatório e apresenta o padrão de instrução `"TELL YOUR AI: tell it what you want, in normal words"` (`00:50–00:55`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** YorusPhoto / PhotoCraft, agente IA local (Claude / Codex), alternativa opcional Photoshop `[OBSERVADO]`.
5. **Como funciona tecnicamente:** O agente de IA atua como operador de CLI/filesystem e cliente MCP, traduzindo descrições em linguagem natural para chamadas estruturadas de camadas, vetores e filtros `[OBSERVADO]`.
6. **Prompts usados (principais na tela):** `"tell it what you want, in normal [words]"` (`00:50–00:55`) `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Trocar um editor proprietário pago por um editor open-source extensível via MCP permite automação total sem depender de scripts frágeis de UI/mouse `[OBSERVADO]`.
8. **Resultado esperado:** Ambiente pronto para o agente criar e editar imagens programaticamente em Windows/Linux/macOS `[OBSERVADO]`.
9. **Problemas e limitações:** O fork exato **YorusPhoto** não tem link na descrição do vídeo (apenas `github.com/storytold/photocraft` é fornecido) `[OBSERVADO]`. Além disso, instruções vagas sem critérios objetivos geram arte genérica `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Utilizar o upstream oficial **PhotoCraft** (ou scripts Python com `Pillow` + `Blender`/`Effekseer`/`Material Maker` já documentados em `catalog-rng-vfx-upgrade`), garantindo registro de origem e licença comercial válida em `asset_provenance_qa.json` `[PROPOSTA]`.

---

### Etapa 3 — Step 1: Why Not an Image Generator
1. **Timestamp:** `00:55` – `01:19` `[OBSERVADO]`.
2. **Objetivo:** Explicar por que geradores de imagem por difusão/texto-para-imagem falham em VFX de jogos de ação e estabelecer a alternativa procedural `[OBSERVADO]`.
3. **O que o criador faz:** Mostra um slash gerado por IA geradora de imagens marcado como **`PRETTY`**, **`STUCK`**, **`1 SHAPE`** (`01:00`); em seguida mostra a decomposição isométrica em 4 planos separados (**`HOT CORE`**, **`BODY`**, **`RIM`**, **`GLOW`**) com rótulos **`OWN COLOR`** e **`OWN TIMING`** (`01:10`); por fim mostra o arquivo Python **`CLAUDE • ANIME_DRAW2.PY`** gerando geometria **`SHAPE BY SHAPE`** (`01:17`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Script Python **`anime_draw2.py`** usando `random.Random(23)` e dicionários de planos (`Rim`, `Mid`, `Core`, `rips`, `wisps`) `[OBSERVADO]`.
5. **Como funciona tecnicamente:** Em vez de rasterizar pixels por difusão (que mistura cor, brilho e fundo numa única camada), o script calcula parametricamente curvas de crescente (inspiradas em *One Piece Fighting Path*, segundo docstring visível em `01:17`: frames `0–7` sweep, `8–9` hold, `10–15` ruptura com *scallops*, *rips* e *wisps*) para cada papel visual separado `[OBSERVADO]`.
6. **Prompts usados / diretriz conceitual:** *"So don't ask your AI to imagine it. Ask it to draw it, shape by shape with code."* (`01:12–01:19`) `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Em VFX de combate, cada parte do golpe precisa de timing e paleta independentes (núcleo branco superbrilhante some diferente do halo colorido); imagem única "sticker" congela cor, brilho e alpha numa peça só `[OBSERVADO]`.
8. **Resultado esperado:** Pipeline baseado em **primitivas vetoriais/geométricas editáveis por código** e separadas por função visual `[OBSERVADO]`.
9. **Problemas e limitações:** Escrever geometria procedural do zero exige matemática de curvas e iteração visual; sem controle de semente e escala, o código pode gerar pontas ou recortes feios `[OBSERVADO]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Complementar `VFXPrimitives.SpawnAnimeSlash` (que hoje empilha 3 `Beam`s estáticos + 1 burst em `VFXPrimitives.luau` L334–393) com máscaras/flipbooks gerados forma-a-forma via código Python ou PhotoCraft MCP, versionados em `assets/` com Preview Gate `[PROPOSTA]`.

---

### Etapa 4 — Step 2: Connect Your AI to the Editor (MCP)
1. **Timestamp:** `01:19` – `01:44` `[OBSERVADO]`.
2. **Objetivo:** Integrar o agente de IA diretamente ao editor de imagem através de MCP, de forma automatizada `[OBSERVADO]`.
3. **O que o criador faz:** Compara o MCP de imagem ao MCP do Blender ("basicamente um cabo", `01:22–01:25`); exibe o repositório **`github.com/storytold/photocraft`** (MIT/Apache-2.0, **`MCP INCLUDED`**, `01:25`); exibe o prompt literal para a IA fazer clone, build e conexão sozinha (`01:35`); mostra a interface do YorusPhoto com chamadas reais **`layer.new.layer`**, **`path.set`** e **`filter.blur.gaussianBlur`** e a captura do canvas pela IA (`01:40–01:44`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** GitHub (`storytold/photocraft`), Rust/Cargo build (implícito pelo repo em Rust exibido na página do GitHub em `01:25`), servidor MCP do PhotoCraft, API interna `layer.new.layer`, `path.set`, `filter.blur.gaussianBlur` `[OBSERVADO]`.
5. **Como funciona tecnicamente:** O agente executa `git clone`, compila o binário/plugin MCP e registra o servidor na configuração MCP do cliente; em runtime, envia JSON de camadas/caminhos/filtros e recebe imagem renderizada do canvas para inspeção multimodal `[OBSERVADO]`.
6. **Prompts usados (literal na tela `01:35`):**
   > `"clone the photocraft repo from github.com/storytold/photocraft, build it, and connect to its MCP"` `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Delegar à própria IA a instalação e compilação do MCP reduz atrito para o desenvolvedor; permitir que a IA **veja o canvas** após cada edição fecha o ciclo de feedback (`desenhar → olhar → corrigir`) `[OBSERVADO]`.
8. **Resultado esperado:** IA conectada criando camadas (`Core`, `Mid`, `Glow`, `Rim`), traçando paths e aplicando Gaussian Blur em um canvas `1024×1024` `[OBSERVADO]`.
9. **Problemas e limitações:** Compilar um editor Rust completo localmente exige toolchain Rust/Cargo e tempo de build; em ambientes restritos sem build local de PhotoCraft, pode ser necessário fallback puro em Python (`Pillow`/`cairo`) + Preview Gate local `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Seguir as diretrizes de segurança do projeto: nunca contornar sandboxes ou credenciais; usar PhotoCraft MCP quando disponível localmente ou scripts Python em `assets/scripts/` gerando PNGs diretos para `assets/previews/vfx/` com aprovação visual antes de exportar `[PROPOSTA]`.

---

### Etapa 5 — Step 3: Drawing a Slash Live
1. **Timestamp:** `01:44` – `02:32` `[OBSERVADO]`.
2. **Objetivo:** Demonstrar na prática o loop iterativo de direção de arte por texto + inspeção visual até transformar um arco genérico em um slash anime expressivo `[OBSERVADO]`.
3. **O que o criador faz:** Pede o primeiro slash (`01:49`); mostra o payload JSON de pontos enviado ao editor (`01:50`); critica o 1º resultado simétrico ("a perfect moon or a banana", `01:55`); envia suas notas literais de estilo (`02:00`); ao pedir bordas rasgadas, aponta que a IA cortou "degraus quadrados" como mordidas (`02:05–02:12`, `"SOMEONE TOOK A BITE"`); a IA se autocorrige fazendo rasgos no fluxo do arco + pequenos rasgos internos (`02:15`); por fim separa nas 4 camadas **`RIM`**, **`BODY`**, **`HOT CORE`**, **`GLOW`** em 40 segundos (`02:20–02:27`). (`02:27–02:32`: chamada de inscrição.) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Editor MCP (YorusPhoto/PhotoCraft), JSON de pontos vetoriais `{"anchor": [x, y]}` (`01:50`), filtros de blur para o `Glow` `[OBSERVADO]`.
5. **Como funciona tecnicamente:** A IA não simula cursor de mouse; gera coordenadas 2D `[x, y]` em espaço `1024×1024` (`[80.4, 618.6]`, `[88.4, 583.0]`, etc., `01:50`), envia via `path.set`, preenche de branco e lê o PNG resultante para detectar simetria excessiva ou recortes artificiais `[OBSERVADO]`.
6. **Prompts e notas literais observados:**
   - Prompt inicial (`01:49`): `"draw a sword slash, in white, on a dark canvas"` `[OBSERVADO]`.
   - Notas literais exibidas na tela (`02:00`): `"arent perfectly symmetrical"`, `"no flat ends"`, `"a natural arc/curve no weird breaks"`, `"little natural unpredictable void inside"` + fala: `"a thick head and a long thin tail"` (`02:02–02:04`) `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Substituir crítica genérica ("faz mais bonito") por regras geométricas concretas (assimetria cabeça-cauda, continuidade tangencial do arco, vazios orgânicos alinhados ao movimento) é o que tira o traço do aspecto "banana vetorial" `[OBSERVADO]`.
8. **Resultado esperado:** Um corte anime assimétrico com cabeça densa, cauda longa afilada, rasgos internos fluidos e 4 camadas limpas (`Rim`, `Body`, `Hot Core`, `Glow`) `[OBSERVADO]`.
9. **Problemas e limitações:** A IA ainda erra a interpretação geométrica na primeira tentativa (ex.: mordidas quadradas em `02:10`), exigindo inspeção multimodal ou revisão humana para descartar tentativas ruins `[OBSERVADO]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Embutir essas regras geométricas como rubrica objetiva em `catalog-rng-quality-review` e produzir primeiro os previews estáticos na pasta `assets/previews/vfx/<efeito>/` antes de gerar flipbooks `[PROPOSTA]`.

---

### Etapa 6 — Step 4: Everything Is White
1. **Timestamp:** `02:32` – `02:56` `[OBSERVADO]`.
2. **Objetivo:** Desacoplar **geometria/luminância** de **cor** para multiplicar o rendimento de cada asset desenhado `[OBSERVADO]`.
3. **O que o criador faz:** Mostra novamente as 4 camadas brancas (`Hot Core`, `Body`, `Rim`, `Glow`) com o aviso **`ON PURPOSE`** (`02:35`); demonstra o mesmo corte colorido em **`POISON`** verde (`02:40`), além de Blue, Fire e Void (`02:39–02:44`); exibe o prompt literal (`02:49`); mostra uma grade com dezenas de variações coloridas provando como 1 desenho alimentou todos os **37 pacotes de VFX** do jogo (`02:50–02:56`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Camadas monocromáticas brancas (`#FFFFFF` com variação de alpha/blur) + colorização por propriedade em runtime no Roblox (`Color` / `ColorSequence`) `[OBSERVADO]`.
5. **Como funciona tecnicamente:** Quando uma textura é branca pura com alfa graduado, a multiplicação de cor de `ParticleEmitter.Color` / `Beam.Color` / `ImageLabel.ImageColor3` no Roblox preserva 100% do gradiente sem contaminar a matiz. Separar em 4 texturas permite que `Hot Core` permaneça branco/quase-branco enquanto `Rim` e `Glow` recebem as cores primária e secundária da habilidade `[OBSERVADO]`.
6. **Prompts usados (literal em `02:47–02:49`):**
   > `"draw it in four white layers, so the game can color them"` `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Se a IA desenhasse 37 versões coloridas manualmente, o custo de manutenção e memória de texturas explodiria e o jogo ficaria preso a poucas paletas. Com 4 camadas brancas, basta trocar `AccentColor` / `SecondaryColor` em código `[OBSERVADO]`.
8. **Resultado esperado:** Uma única família de 4 texturas brancas atendendo dezenas de armas/raridades com identidade visual distinta por camada `[OBSERVADO]`.
9. **Problemas e limitações:** Sem ajuste de brilho/contraste por camada (ou `LightEmission`), empilhar 4 texturas idênticas em branco pode estourar o `Bloom` ou apagar detalhes em cenários claros `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Encaixe direto em `WeaponsData.luau` (`AccentColor` → `Body`/`Rim`, `SecondaryColor` → `Glow`, branco puro → `Hot Core`) e `Rarities.luau` (`Common` até `Impossible`), respeitando o contraste contra o mapa fixo claro/verde-azulado (`BloomEffect.Threshold >= 1.05` conforme `catalog-rng-vfx-upgrade`) `[PROPOSTA]`.

---

### Etapa 7 — Step 5: Making It Move (Flipbook 4×4)
1. **Timestamp:** `02:56` – `03:25` `[OBSERVADO]`.
2. **Objetivo:** Transformar a arte estática em uma sequência animada (`4×4` = 16 frames) com início, meio e dissipação orgânicos `[OBSERVADO]`.
3. **O que o criador faz:** Exibe o prompt literal para criar um flipbook `4×4` (`03:05`); mostra os 16 frames gerados na primeira tentativa e destaca em círculos vermelhos os **`FLAT ENDS`** / **`CUT OFF`** onde o frame interrompe o crescimento do arco (`03:10–03:15`); aplica a correção afinando ambas as pontas (*tapered ends*) em todos os 16 frames (`03:17–03:19`); exibe a animação rodando suavemente com cor azul (`03:20–03:25`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Grade `4×4` (16 células sequenciais), controle temporal de arco (`0–7` grow in, `8–9` live/hold, `10–15` break apart segundo `anime_draw2.py` em `01:17`) `[OBSERVADO]`.
5. **Como funciona tecnicamente:** Cada célula do grid `4×4` renderiza um instante `t` da curva ao longo da trajetória. Na tentativa falha, o corte truncado em `u = u_max(t)` criava uma seção transversal reta. A correção força `largura(u) -> 0` nas duas extremidades de **cada frame individual**, mantendo silhueta pontiaguda durante toda a evolução `[OBSERVADO]`.
6. **Prompts usados (literal em `03:05`):**
   > `"make it a 4 by 4 flipbook. it grows in, it lives, and it breaks apart"` `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Um único sprite rodando ou escalando parece artificial no Roblox. Animar o nascimento e o esfarelamento dentro dos 16 quadros dá sensação de energia cortando o ar e se dissipando `[OBSERVADO]`.
8. **Resultado esperado:** Sprite sheet `1024×1024` (`Grid4x4`, células de `256×256`) pronto para `ParticleEmitter.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4` (`OneShot`) sem bordas retas em nenhum quadro `[OBSERVADO]`.
9. **Problemas e limitações:** Em `ParticleEmitter` do Roblox, texturas RGBA sem *alpha-bleed* sofrem vazamento de borda preta na filtragem bilinear; além disso, flips `4×4` têm apenas 16 passos (se usados muito lentos, parecem travados) `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Gerar os 16 frames por camada, rodar **primeiro** a checagem de margem (`edge_hits_qa.py`), aplicar **alpha-bleed** via ImageMagick e empacotar com `assets/scripts/pack_flipbook.py --grid 4 --size 1024`, validando com `blender_preview.py --mode vfx` antes de subir ao Studio `[PROPOSTA]`.

---

### Etapa 8 — Last Step: Into the Game
1. **Timestamp:** `03:25` – `03:48` `[OBSERVADO]`.
2. **Objetivo:** Importar os 4 sheets no Roblox Studio e compor os efeitos empilhados em combate real `[OBSERVADO]`.
3. **O que o criador faz:** Exibe o fluxo **YorusPhoto (`new-slash-sheet.png ×4`) → Roblox Studio** com o prompt literal (`03:27–03:33`); mostra comparativo lado a lado **`Same swing, before and after`** usando o corte recém-desenhado em azul sobre um ataque de espada (`03:30–03:41`); fecha mostrando o mesmo método aplicado a **`EVERY EFFECT`**: hits, fumaça, marcas no chão, raios e **`TORNADOS`** (`03:41–03:48`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Roblox Studio Asset upload (`new-slash-sheet.png ×4`), scripts Roblox empilhando os 4 flipbooks sobre o movimento do golpe `[OBSERVADO]`.
5. **Como funciona tecnicamente:** Os 4 assets enviados (`Rim`, `Body`, `Hot Core`, `Glow`) são reproduzidos sincronizados na mesma âncora/CFrame (ou via camadas empilhadas em `ParticleEmitter`/`Mesh`/`SurfaceGui`), tocando os 16 frames em sincronia no instante exato do ataque `[OBSERVADO]`.
6. **Prompts usados (literal em `03:29`):**
   > `"upload them, and stack the layers on every slash"` `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Usar exatamente o mesmo pipeline de 4 camadas + flipbook para slashes, impactos, fumaça, rachaduras de chão, raios e tornados unifica a direção de arte do jogo inteiro `[OBSERVADO]`.
8. **Resultado esperado:** Salto claro de leitura e impacto entre o golpe simples anterior e o golpe com 4 camadas animadas em combate (`03:35`) `[OBSERVADO]`.
9. **Problemas e limitações:** Empilhar 4 flipbooks em cada M1 de vários jogadores simultâneos sem controle de qualidade/distância aumenta overdraw de transparência — especialmente crítico em mobile low-end (onde transparência empilhada derruba fill-rate) `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Registrar os AssetIds em `VFXTextures.luau`, implementar empilhamento via `VFXPrimitives.luau` (com `ObjectCache` + `Trove` + `Anchored/CanCollide=false/CanQuery=false`) e introduzir **LOD Mobile** (Desktop = 4 camadas; Mobile Low-End = 2 camadas `Body + Hot Core` sem `Glow` extra). Nunca alterar props/iluminação do mapa `[PROPOSTA]`.

---

### Etapa 9 — What It Gets Wrong (Erros Críticos e Travas de QA)
1. **Timestamp:** `03:48` – `04:30` `[OBSERVADO]`.
2. **Objetivo:** Expor as 3 falhas recorrentes ao deixar a IA gerar VFX sozinha e mostrar as regras concretas que o criador criou para barrar cada uma `[OBSERVADO]`.
3. **O que o criador faz:**
   - **Falha 1 (`03:48–03:59` — `1. NO TASTE`):** A IA declara `"looks great, it's done ✅"`, mas o anel gerado fica medíocre; mostra nota literal criticando estilo **"Nintendo 64"** (`03:57`) e obriga redesenho `[OBSERVADO]`.
   - **Falha 2 (`03:59–04:10` — `2. SQUARES`):** Mostra explosão/faísca rodeada por um **quadrado visível** no canvas porque algum pixel tocou a borda; apresenta o check em código **`edge_hits("new-slash", 1024)` → `edge hits: none`** (`04:07`) exigindo 4 px de folga em todas as bordas `[OBSERVADO]`.
   - **Falha 3 (`04:10–04:23` — `3. RED`):** Explica que gotas vermelhas em slash vermelho parecem sangue e mostram erro real **`403 · User is moderated`** no Roblox (`04:15`); estabelece regra **`RED IS ONLY: ✓ GLOW, ✓ FLAME, ✓ SMOKE`** (`04:20`) e exibe resultado seguro ao final (`04:23–04:30`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Função verificadora `edge_hits(name, size)` (`04:07`), moderação automática de assets do Roblox Studio `[OBSERVADO]`.
5. **Como funciona tecnicamente:**
   - *Anti-N64:* requer inspeção visual humana com critérios estilísticos antes de aprovar.
   - *Anti-Quadrado:* em cada célula (`256×256` dentro de `1024×1024`), verifica os anéis de 4 pixels das bordas superior, inferior, esquerda e direita buscando `alpha > 0` (ou luminância acima do fundo).
   - *Anti-Moderação:* assets enviados ao Roblox passam por moderação automatizada de imagem; gotículas/respingos vermelhos disparam falso-positivo de *gore/blood* `[OBSERVADO]`.
6. **Prompts / notas literais observados:**
   - Nota de crítica (`03:57`): `"that ring makes thing look too much like Nintendo 64"` `[OBSERVADO]`.
   - Checagem (`04:07`): `hits = edge_hits("new-slash", 1024)` / `edge hits: none` `[OBSERVADO]`.
   - Regra do vermelho (`04:20`): `"RED IS ONLY: ✓ GLOW, ✓ FLAME, ✓ SMOKE"` `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Confiar no "pronto" da IA sem QA automático (`edge_hits`) nem olho humano ("taste") envia defeitos direto para o jogo; violar política de sangue resulta em banimento/punição de conta `[OBSERVADO]`.
8. **Resultado esperado:** Zero bordas retangulares em partículas, zero punições de moderação por assets vermelhos e barra mínima de qualidade estética consistente `[OBSERVADO]`.
9. **Problemas e limitações:** O script `edge_hits` mostrado no vídeo checa apenas margem externa; em flipbooks empacotados também é preciso checar **a borda interna de cada célula 256×256** (para o frame `(0,0)` não sangrar no frame `(1,0)`) `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Institucionalizar esses 3 controles dentro da nova skill `.agents/skills/catalog-rng-quality-review/SKILL.md`, rodando `edge_hits_qa.py` célula-a-célula e revisando qualquer asset vermelho (`firebrand`, `crimson_staff`, `red_hyperlaser`, `Mythic`) antes de aprovar o Preview Gate `[PROPOSTA]`.

---

### Etapa 10 — The Whole Workflow (Síntese e Próximo Passo)
1. **Timestamp:** `04:30` – `05:01` `[OBSERVADO]`.
2. **Objetivo:** Consolidar o ciclo completo em 4 passos memoráveis e apontar o próximo domínio (animações) `[OBSERVADO]`.
3. **O que o criador faz:** Resume os 4 pilares na tela: **`CONNECT IT` → `MAKE IT DRAW` → `WHITE LAYERS` → `ONE FRAME AT A TIME`** (`04:35`); convida para o Discord YorusDevs e anuncia o próximo vídeo sobre animações de espada com Unreal Engine + IA (`04:40–04:46`); tela final (`04:45–05:01`) `[OBSERVADO]`.
4. **Ferramentas e tecnologias:** Discord comunitário, teaser de Unreal Engine para animações (apenas citado para vídeo futuro) `[OBSERVADO]`.
5. **Como funciona tecnicamente:** Recapitulação do loop completo de produção 2D VFX `[OBSERVADO]`.
6. **Prompts usados:** Nenhum prompt novo `[OBSERVADO]`.
7. **Decisões importantes e raciocínio:** Destacar a **simplicidade estrutural** (4 passos) para tornar o processo repetível por toda equipe `[OBSERVADO]`.
8. **Resultado esperado:** Pipeline replicável para qualquer novo efeito 2D/flipbook do jogo `[OBSERVADO]`.
9. **Problemas e limitações:** O teaser de Unreal Engine (`04:40`) não traz detalhes técnicos neste vídeo e envolve outra engine; para o Catalog RNG o pipeline 3D/animação já é padronizado em **Blender + FK R6 (`GearAnimRegistry`)** `[PROPOSTA]`.
10. **Como reproduzir dentro das regras do Catalog RNG:** Manter animações em **Blender R6 + `GearAnimRegistry.luau`** (conforme `catalog-rng-gear-creation` e `catalog-rng-animation-upgrade`) e usar esta síntese de 4 passos especificamente para **VFX e UI** `[PROPOSTA]`.

---

## 5. Análise Crítica para o Catalog RNG

### Pontos Fortes do Workflow
1. **Custo zero de licença e controle paramétrico total (`[OBSERVADO]` `01:17`, `01:25`):** Código vetorial + PhotoCraft eliminam dependência de Photoshop e permitem reproduzir/ajustar qualquer frame por semente e parâmetros numéricos.
2. **Reuso exponencial com 4 camadas brancas (`[OBSERVADO]` `02:32–02:56`):** Casa perfeitamente com as **29 Gears** (`WeaponsData.luau`) e **8 Raridades** (`Rarities.luau`) do Catalog RNG — uma família de 4 texturas gera dezenas de skins elementais/raridades distintas.
3. **QA automatizável de borda e moderação (`[OBSERVADO]` `03:59–04:23`):** `edge_hits` e a regra do Vermelho resolvem dois erros reais muito comuns no Roblox.

### Pontos Fracos e Lacunas no Vídeo
1. **Dependência do fork privado YorusPhoto (`[OBSERVADO]` `00:31`):** Apenas `storytold/photocraft` é linkado; compilação Rust local pode falhar ou exigir setup pesado em algumas máquinas.
2. **Sem orçamento de performance / Mobile Low-End (`[PROPOSTA]`):** Empilhar 4 sheets animados de `ParticleEmitter` + glow a cada swing sem LOD pode causar queda severa de FPS e alto overdraw em celulares de entrada.
3. **Sem menção a Alpha-Bleed (`[PROPOSTA]`):** O Roblox aplica filtragem bilinear; sem dilatação RGB na borda alpha (*alpha-bleed*), partículas brancas/cinzas desenvolvem contorno escuro visível contra o céu claro do mapa.
4. **Sem registro de proveniência nem Preview Gate estruturado (`[PROPOSTA]`):** O vídeo pula de "gerou na hora" para "upload no Studio" (`03:27`), o que no Catalog RNG violaria a regra do **Preview Gate** (`assets/previews/`).

### O Que Adaptar vs. O Que NÃO Reproduzir

| Item | Decisão | Justificativa Técnica no Catalog RNG |
| --- | --- | --- |
| Desenho procedural em código + MCP | **ADAPTAR** | Substitui geração flat; gera máscaras limpas via PhotoCraft MCP ou Python/Pillow. |
| 4 Camadas Brancas (`Rim`, `Body`, `Hot Core`, `Glow`) | **ADAPTAR** | Integra com `AccentColor`/`SecondaryColor` de `WeaponsData` e `Rarities`. |
| Flipbooks `4×4` sem *flat ends* | **ADAPTAR** | Preenche a lacuna atual de `assets/flipbooks/` (hoje vazio) e eleva `VFXTextures.luau`. |
| `edge_hits` (`>= 4px`) + Regra Vermelho + Crítica Anti-N64 | **ADAPTAR** | Viram gates obrigatórios em `catalog-rng-quality-review` e `edge_hits_qa.py`. |
| Upload direto sem Preview Gate | **NÃO REPRODUZIR** | Viola `CLAUDE.md` / `assets/README.md`: todo asset deve passar por `assets/previews/` + aprovação visual antes de entrar no Studio. |
| Empilhar 4 camadas sempre sem LOD / sem Pool | **NÃO REPRODUZIR** | Derruba celulares low-end; obrigatório usar `ObjectCache` + `Trove` + redução de camadas em qualidade baixa. |
| Usar em efeitos de cenário/mapa do mundo | **NÃO APLICÁVEL (ESCOPO)** | O mapa atual (`Services/World/*`, `WorldSetup`, `WorldAnimator`) está aprovado e **intocável** por decisão de escopo. |

### Melhorias Recomendadas Sobre o Fluxo Original
1. **Estender `edge_hits` para validar cada sub-célula `256×256` de um grid `4×4`** (não apenas a borda externa `1024×1024`).
2. **Encadear `edge_hits_qa.py` → `ImageMagick alpha-bleed` → `pack_flipbook.py`** antes de enviar ao Roblox.
3. **Aplicar paleta harmonizada ao mapa fixo do Catalog RNG:** como o mapa usa tons claros, verde-azulado e madeira, o `DarkUnder` / `Rim` (camada de contorno escuro ou de contraste) e `BloomEffect.Threshold >= 1.05` são essenciais para que camadas brancas coloridas não "sumam" à luz do dia.
4. **Registrar proveniência, prompt e licença em `asset_provenance_qa.json`** dentro do Preview Gate.
