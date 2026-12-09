---
name: stud-world-art-modeling
description: >-
  Direção de arte e modelagem profissional de mapas e props em estilo Studs
  para Roblox (Blender 5.3 MCP e Roblox Studio), baseada nos 8 pilares de
  cenários Studs de alto nível: relevo composto sem caixas lisas, bordas de
  grama em overhang com cipós/pedras, árvores em placas finas escalonadas,
  color-blocking em 3 tons, micro-storytelling, escala 1:1 consistente,
  profundidade atmosférica (Lighting/Atmosphere) e kit procedural stud_pro_kit.py.
  Use também para PRÉDIOS, FACHADAS, INTERIORES e LANDMARKS em voxel/studs (lojas,
  cafés, museus, casas, terraços): método profissional do Café Grão & Brasa com
  voxel_arch_kit.py (tijolo em amarração, cunhais, cornija, janelas recuadas, portas,
  toldos, letreiro pixel, pisos espinha-de-peixe/xadrez, lambri, varal de luzes,
  registro anti z-fighting) e checklist anti-genérico.
---

# Stud World Art Modeling — Guia Profissional de Cenários em Studs

> **Skills complementares:** [`catalog-rng-stud-maps`](../catalog-rng-stud-maps/SKILL.md) (matemática `1 stud = 0.28 m`, `MaterialVariant`, `SurfaceAppearance` e `stud_tools.py`) · [`catalog-rng-map-building`](../catalog-rng-map-building/SKILL.md) (contratos do jogo, tags `CollectionService` e colisão) · [`blender-asset-qa`](../blender-asset-qa/SKILL.md).

Esta skill transforma as qualidades visuais de mapas profissionais em Studs em **regras objetivas de modelagem 3D no Blender 5.3** e **iluminação no Roblox Studio**, além de fornecer o kit procedural pronto [`scripts/stud_pro_kit.py`](scripts/stud_pro_kit.py).

---

## 1. Os 8 Pilares da Modelagem Studs Profissional

### Pilar 1 — Relevo Composto ("Zero Caixas Lisas")
- **Paredões e penhascos:** nunca construa paredes planas contínuas. Crie **contrafortes avançando/recuando `2` a `6` studs**, intercale **2 a 3 tons** do mesmo material (ex.: cinza claro/médio/escuro ou terra claro/escuro) e incruste **pedras (`1–3` studs) e musgo** na face dos barrancos.
- **Props compostos:** nenhuma pedra, arbusto ou tronco é 1 bloco só. Construa cada prop com **4 a 10 sub-blocos encaixados e deslocados (`0.5` a `1.5` stud)** para gerar quinas que capturam luz e sombra.

### Pilar 2 — Grama "Escorrendo" (Overhang) & Transições em Dentes de Stud
- **Borda de penhascos:** a camada superior de grama verde deve **avançar `1` a `2` studs para fora** da parede de terra (`3` a `4.5` studs de espessura), descer em dentes irregulares e receber **cipós pendentes (`1` stud de largura × `2–5` studs de queda)**.
- **Transições de terreno (`Grama ↔ Areia ↔ Água`):** nunca use linhas retas contínuas. Recorte a junção em **degraus quadriculados (dentes de `2–8` studs)** e adicione uma faixa fina de transição mais escura na borda úmida junto à água.

### Pilar 3 — Árvores com Silhueta Forte (Nunca "Cubo no Palito")
- **Estilo Bonsai / Placas Finas:** tronco escuro com **raízes abertas na base** + galhos assimétricos + copas largas feitas de **placas horizontais finas (`1` a `2` studs de espessura)** escalonadas em 3 a 4 níveis.
- **Pinheiros Escalonados:** camadas quadradas afinando até o topo em degraus limpos (`3–5` níveis), com variação de verde entre claro e escuro.

### Pilar 4 — Color-Blocking em 3 Tons & Regra `60 / 30 / 10`
- **3 tons por objeto:** combine **borda/contorno escuro + corpo médio + miolo claro** em toras de madeira, caixas, baús, barracas e rochas (ex.: casca marrom escura, anel médio, miolo bege; baú roxo/vermelho com moldura dourada e fecho preto).
- **Hierarquia cromática (`60 / 30 / 10`):**
  - **60% Neutros suaves** (grama, pedra, terra, areia) para não cansar a vista.
  - **30% Estruturas médias** (madeira de casas, troncos, caminhos de laje).
  - **10% Acentos saturados** (flores amarelas/roxas, cogumelos vermelhos, toldos listrados, cachoeira azul, boias, baús) para guiar o olhar do jogador até pontos de interesse.

### Pilar 5 — Camadas de Escala (`Macro → Médio → Micro Storytelling`)
1. **Macro (Landmarks):** `1` ou `2` silhuetas altas visíveis de qualquer ponto do Lobby (casarão/moinho, cordilheira contínua, torre, vulcão).
2. **Médio (Guias de Navegação):** árvores, postes com fios, cercas, pontes, toldos de barraquinhas e placas que conduzem o jogador naturalmente do Spawn até as máquinas, loja e portal.
3. **Micro (Vida no Chão):** flores de `3–4` studs, cogumelos, tocos, lenha empilhada, pedras pequenas e **lajes de piso embutidas** ao longo dos caminhos (sem bloquear a corrida R6).

### Pilar 6 — Consistência Rigorosa `1:1` + Quebra Sutil de Rigidez
- Mantenha a **mesma escala de stud** da menor flor até o telhado do prédio principal (`1 unidade Blender = 1 stud` no modo `"studs"`).
- Deixe terreno e arquitetura **travados em `90°`** no grid inteiro de studs; aplique micro-rotações (`5°–15°`) **apenas** em props soltos pequenos (flores, pedrinhas, boias, tocos).

### Pilar 7 — Profundidade Atmosférica no Roblox Studio (`Lighting` + `Atmosphere`)
Mesmo a geometria mais simples ganha profundidade cinematográfica quando há separação entre **primeiro plano**, **plano médio** e **fundo**:

| Propriedade (`Lighting` / `Atmosphere`) | Recomendado (Dia Claro Studs) | Recomendado (Nublado / Dramático) | Efeito |
|---|---|---|---|
| `Lighting.Technology` | `ShadowMap` ou `Future` | `ShadowMap` / `Future` | Sombras nítidas nas quinas dos studs |
| `Lighting.ClockTime` | `15.5` (sol inclinado) | `16.8` (sol rasante) | Realça o relevo dos paredões e copas |
| `Lighting.ShadowSoftness` | `0.25` | `0.35` | Sombra legível sem borrar os blocos |
| `Atmosphere.Density` | `0.22 – 0.30` | `0.34 – 0.42` | Separa fundo (montanhas) da arena/lobby |
| `Atmosphere.Offset` | `0.15` | `0.10` | Mantém o jogador próximo 100% nítido |
| `Atmosphere.Color` / `Decay` | Azul claro `(198, 224, 255)` / `(120, 160, 210)` | Cinza-azulado `(178, 194, 212)` | Cria névoa suave de distância |
| `Atmosphere.Haze` / `Glare` | `Haze = 1.6`, `Glare = 0.25` | `Haze = 2.4`, `Glare = 0.15` | Mistura horizonte ao céu |

### Pilar 8 — Anti-Patterns ("O que NÃO Fazer")
- **Zero z-fighting:** dentro de um mesmo objeto composto, **nunca** coloque dois sub-blocos dividindo exatamente a mesma face `x0/x1/y0/y1/z0/z1` com normais na mesma direção — desloque (`stagger`) em `>= 0.06` stud, ou use `voxel_arch_kit.Builder.bx` (separa automaticamente só o que se sobrepõe).
- **Zero ilhas flutuantes:** todo detalhe (toldo listrado, moldura de baú, pétala, cipó, pedra de barranco) deve **penetrar `>= 0.1` stud** no corpo principal do objeto se pertencer ao mesmo `MeshPart`.
- **Zero mistura de estilos:** não coloque texturas foto-realistas sujas ou assets high-poly orgânicos no meio de blocos Studs limpos.

---

## 2. Kit Procedural `stud_pro_kit.py` (Blender 5.3 MCP & Headless)

Local: `.agents/skills/stud-world-art-modeling/scripts/stud_pro_kit.py`

### Funções disponíveis
1. `build_bonsai_stud_tree(col, name, location=(0,0,0), scale=1.0, seed=0)` — raízes abertas + tronco escalonado + copas em placas finas largas.
2. `build_pine_stud_tree(col, name, location=(0,0,0), scale=1.0, seed=0)` — pinheiro em degraus com variação tonal.
3. `build_compound_rock(col, name, location=(0,0,0), scale=1.0, seed=0, palette="slate")` — 6 blocos deslocados em 3 tons (`"slate"`, `"warm"`, `"moss"`).
4. `build_compound_bush(col, name, location=(0,0,0), scale=1.0, seed=0, with_berries=True)` — moita multicamadas com acentos de frutinhas/flores.
5. `build_stud_stump_and_logs(col, name, location=(0,0,0), mode="stump", scale=1.0)` — toco 3 tons com cogumelo (`"stump"`) ou pilha de toras (`"logs"`).
6. `build_micro_props_cluster(col, name, location=(0,0,0), kind="flower", seed=0)` — micro-props ligados à base (`"flower"`, `"mushroom"`, `"stepping_stone"`, `"hanging_vine"`).
7. `build_market_stall(col, name, location=(0,0,0), awning_color="red", scale=1.0)` — barraca de madeira com toldo inclinado listrado (`"red"` ou `"blue"`).
8. `build_stud_chest(col, name, location=(0,0,0), lid_color="purple", scale=1.0)` — baú com moldura dourada, tampa saturada (`"purple"`, `"red"`, `"blue"`) e fecho escuro.
9. `build_cliff_detail_strip(col, name, location=(0,0,0), length=24.0, height=18.0, seed=0)` — módulo de paredão com contrafortes, grama escorrendo (`overhang`), cipós e pedras incrustadas.

### Exemplo no Blender MCP (`execute_blender_code`)
```python
import sys, importlib, bpy
sys.path.insert(0, r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\stud-world-art-modeling\scripts")
import stud_pro_kit; importlib.reload(stud_pro_kit)

col = bpy.data.collections.get("COL_Map_Stud_Props") or bpy.data.collections.new("COL_Map_Stud_Props")
if col.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(col)

stud_pro_kit.build_bonsai_stud_tree(col, "SM_Tree_Bonsai_01", location=(40.0, 20.0, 0.0), scale=1.1, seed=1)
stud_pro_kit.build_market_stall(col, "SM_Stall_Red_01", location=(70.0, 20.0, 0.0), awning_color="red", scale=1.0)
stud_pro_kit.build_cliff_detail_strip(col, "SM_Cliff_Hero_01", location=(105.0, 20.0, 0.0), length=26.0, height=18.0, seed=2)
```

### Showcase Headless
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --factory-startup -b --python-exit-code 1 -P .agents/skills/stud-world-art-modeling/scripts/stud_pro_kit.py -- --demo --save assets/blend/map/stud_pro_kit_demo.blend
```

---

## 3. Arquitetura & Interiores Profissionais (`voxel_arch_kit.py`)

> **Leia antes de modelar qualquer prédio:** [`references/arquitetura-voxel-pro.md`](references/arquitetura-voxel-pro.md) — fluxo completo, receitas, checklist anti-genérico e pegadinhas de QA. Padrão-ouro: `assets/blend/map/scripts/cafe_grao_brasa.py` (+ `cafe_gb_interior.py`, `cafe_gb_terrace.py`).

**Regras de ouro (o que tira um prédio do "genérico"):**
1. **Ficha antes do código:** lote, pé-direito, andares, paleta com papéis (3 tons por material), lista de cômodos e escala R6 (porta 4×7, degrau 1, mesa 3, cadeira 2, balcão 3.5).
2. **Camadas, não caixas:** estrutura (`wall()` com vãos reais) → pele (tijolo em amarração com junta 0.1, cunhais, pilastras, embasamento, cornija em 3 camadas) → aberturas (janela recuada 0.4–0.75 com grade, guarnição, verga em soldado, peitoril, floreira; porta com almofadas, vidro, latão, bandeira) → cômodos → vida (props, plantas, luz).
3. **Toda parede com ≥ 3 planos de profundidade; nenhuma superfície > ~4×4 studs sem quebra; laterais e fundos tão detalhados quanto a frente.**
4. **Um elemento-assinatura legível de longe** (letreiro, xícara gigante, torre) + acento saturado ≤ 10% guiando até a entrada.
5. **Interior com história:** piso com padrão (espinha-de-peixe / xadrez), lambri + friso + cimalha, vigas no teto, mobiliário variado (4+ tipos de assento), objetos de uso (cardápio com preços, xícaras, livros), luz em camadas registrada em JSON.
6. **Partes por função e < 20k tris cada**; curvas e diagonais sempre em degraus (`disc`, `string_lights`, escoras a 45°).
7. **Loop visual antes do QA:** `look` de longe (3/4), fachada de perto e interior; pergunte "está genérico?" pelo menos 2 vezes.

```python
import sys, importlib, bpy
sys.path.insert(0, r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\stud-world-art-modeling\scripts")
import voxel_arch_kit as va; importlib.reload(va)
objs = va.demo()   # lojinha de prova: passa no qa_check (pass True, ~6k tris); apague depois
B = va.Builder(PALETA, no_studs={"glass", "brass", "black"}, alpha={"glass": 0.4}, mat_prefix="M_LOJA_")
fac = B.part("SM_Loja_Fachada")
va.brick_face(B, fac, "-y", 0, -10, 10, 1, 10.1, skips=[...]); va.window(B, fac, "-y", 0, -7.5, -4, 2.5, 6.5)
objs = B.finish(col, origin=ANCORA, scale=1.1)
```

Funções: `Builder` (`part`, `bx` com registro espacial anti z-fighting, `ex`, `fb`, `lb`, `disc`, `light`, `finish`), `wall`, `rect_minus`, `sub_intervals`, `text` (fonte pixel 3×5), `brick_face`, `pilaster`, `quoin`, `soldier_lintel`, `cornice`, `window`, `flowerbox`, `door_double`, `awning`, `herringbone_floor`, `checker_floor`, `wainscot`, `string_lights`, `umbrella`, `demo`.

---

## 4. Portão de QA Obrigatório Antes de Ir ao Studio

1. **Geometria & Limites Roblox (`blender-asset-qa`):** valide **todas as partes do asset juntas** com `qa_check.run(objects=[...], profile="roblox")` garantindo **`"pass": true`**, `< 20.000` triângulos por malha, `0` z-fighting, `0` ilhas flutuantes e `0` UVs fora de `[0, 1]`. Em prédios: use o `Builder.bx` (registro espacial, exclusão ±2 baldes), faça peças internas atravessarem a casca (o teste de paridade marca "floating" quando há laje acima) e nunca deixe folga de 0.03–0.05 entre peças — ver §5 de `references/arquitetura-voxel-pro.md`.
2. **Revisão Visual (`look`):** inspecione ângulo `three_quarter` + `front` ao lado da referência R6 (`5 studs` de altura) antes de exportar `.fbx` / `.glb`.
3. **Colisão & Contratos (`catalog-rng-map-building`):** use `Box` em blocos retos, `CanCollide = false` em micro-flores/cipós/paredões de fundo e preserve 100% das tags e os `8` `PromptAction`s do Catalog RNG.
