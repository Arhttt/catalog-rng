# Arquitetura Voxel/Stud Profissional — Método do Café Grão & Brasa

Referência de padrão-ouro: `assets/blend/map/scripts/cafe_grao_brasa.py` (+ `cafe_gb_interior.py`, `cafe_gb_terrace.py`).
Kit reutilizável: [`../scripts/voxel_arch_kit.py`](../scripts/voxel_arch_kit.py) (demo `va.demo()` passa no QA).

O que separa um prédio "genérico" de um profissional não é o tamanho, é a **densidade de decisões**: cada
parede tem 3–5 camadas de profundidade, cada material tem 3 tons, cada ambiente conta uma história.

---

## 1. Fluxo de trabalho (não pule etapas)

1. **Ficha antes do código.** Escreva o lote (ex.: 40×32), pé-direito (14), andares, fachada principal,
   paleta com papéis (tijolo ×3, madeira escura ×2 + clara ×2, acento, metal, creme, concreto ×3, vidro)
   e a lista de cômodos/zonas. Escala humana R6: porta 4×7, degrau 1, mesa 3, cadeira 2, balcão 3.5,
   corrimão 3.
2. **Coordenadas de desenho.** Trabalhe em studs “de desenho” (x −20..20, y 0..32, z 0 = chão) e só
   escale no `finish(scale=…)`. Frente = face `-y`. Escreva as alturas-chave como constantes
   (`FZ` piso, `CZ` forro, `DZ` deck, `PZ` mureta) e derive tudo delas.
3. **Estrutura primeiro** (paredes macias com buracos reais via `wall()`), depois **pele** (tijolo,
   cunhais, pilastras, cornija), depois **aberturas** (janelas, portas), depois **cômodos**, depois
   **vida** (props, plantas, luz). Cada etapa é uma função; cada zona vira uma *Part* (malha) própria.
4. **Partes por função e < 20k tris**: Estrutura, Estrutura_Piso, Fachada, FachadaLateral, Balcao,
   Assentos, Decoracao, Iluminacao, Terraco, Terraco_Gradil, Calcada (café = 11 malhas, ~105k tris).
5. **Loop visual**: rode → `look` (3/4 de longe, fachada de perto, interior de cima sem laje) → corrija.
   Pelo menos 2 rodadas só de crítica visual ("está genérico?") antes do QA.
6. **QA** (`qa_check.run(objects=[todas as partes juntas], profile="roblox")`) até `pass True`.
7. **Mapa não-destrutivo**: backup `.blend` (`cp -n`), mesma âncora/rotação/altura, duplicatas linkadas,
   fundação refeita mantendo frente e escadaria (ver `assets/blend/map/scripts/place_cafe_gb.py`).
8. **Luzes em JSON** (`assets/fbx/map/<nome>_lights.json`, posições em studs relativas à âncora) para
   recriar no Studio, com `lighting_suggestion` (ClockTime, Atmosphere).

---

## 2. Receitas de exterior (todas em `voxel_arch_kit.py`)

| Elemento | Receita | Função |
|---|---|---|
| Parede de tijolo | 1.9×0.9 com junta 0.1 recuada, amarração alternada, 3 tons sorteados, mais escuro até 3.5 de altura, 7% saltados +0.05, n de −0.06 a 0.15 | `brick_face` |
| Juntas vs. divisões | **desloque as juntas 0.03**: `wall()` divide a parede em inteiros/bordas de vão e a ponta do tijolo ficaria coplanar | interno |
| Pilastra | saliência 0.4, fiadas alternando 1 inteiro / 2 meios, a cada ~10 studs | `pilaster` |
| Cunhal (quoin) | pedra clara alternando comprido/curto nas duas faces do canto | `quoin` |
| Embasamento | concreto 1.5 de altura projetando 0.4, borda superior em 2 tons | `fb` direto |
| Cornija | 3 camadas (0.4/0.6/0.8 de projeção) sobrepostas 0.05, dentículos sob a do meio, capeamento por cima; penetra −0.09 (mais fundo que tijolo) | `cornice` |
| Janela | vão real, caixilho recuado 0.4–0.75, grade cols×rows, vidro α 0.4, guarnição saliente, verga em soldado + pedra-chave, peitoril em 2 camadas, floreira com mãos-francesas | `window` |
| Porta | batente, montantes e travessas, **painel de fundo + almofada** (almofada solta = "floating"), vidro alto, chapa de chute de latão, puxadores, bandeira com número | `door_double` |
| Toldo | degraus de 0.5 de avanço / 0.22 de queda, listras de 1 stud, franja alternada, trilho, escoras 45° em degraus **sobrepostos** | `awning` |
| Letreiro | placa de madeira que penetra a parede + moldura de latão + texto pixel (`n0 < 0`, para penetrar) + 2 luminárias pescoço-de-ganso (SpotLight 2700K) | `text` |
| Telhado plano/terraço | deck em tábuas 0.9 com fresta 0.1 e comprimentos aleatórios, ralo, mureta de tijolo + gradil (barras a cada 0.6) + corrimão de madeira | ver `cafe_gb_terrace.py` |
| Redondos | octógono escalonado com 2 caixas cruzadas (`disc`) | `disc` |
| Curvas/catenárias | fio em 40 passos pequenos, **1 caixa por passo** (L com duas caixas gera z-fight) | `string_lights` |
| Guarda-sol | camadas encolhendo 0.48, **listras alinhadas entre camadas** (círculos concêntricos de cor = "alvo", feio) | `umbrella` |

**Calçada e entorno**: placas 4×4 com junta, meio-fio, boca-de-lobo, árvore com grade de ferro, banco,
poste retrô, lixeira, cavalete com preço, bicicleta, vasos na porta. A vida do lado de fora vende o prédio.

**Fachadas laterais nunca ficam pelados**: janela menor, porta de serviço com sacos e caixotes, escada
de incêndio, ar-condicionado, calha e tubo de descida, trepadeira, caixa de medidor.

---

## 3. Receitas de interior

- **Piso**: espinha-de-peixe 2 tons (`herringbone_floor`) na área de público; xadrez (`checker_floor`)
  na área molhada/balcão; **pule ladrilhos escondidos** (sob balcão/móveis) com `hidden`/`holes`
  para poupar tris.
- **Paredes**: lambri de réguas até 4 (`wainscot`), friso de latão + chapim, cimalha no forro,
  uma **parede de destaque** em tijolo, peitoris internos sob as janelas.
- **Teto**: vigas a cada 6, ripas finas entre vigas, trilhos de spots.
- **Balcão em L**: frente de ripas verticais alternando 2 tons, tampo de mármore com veios, rodapé de
  latão; lado do barista com portas inox, gavetas, máquina de espresso 2 grupos, moedor, caixa,
  gorjeta, vitrine refrigerada **oca** (3 prateleiras de doces) — nunca encha um volume opaco com itens.
- **Assentos variados**: mesas redondas de 2, mesa comunitária com 8 banquetas (com travessas
  ligando as pernas), booth estofado com botões, balcão de janela com banquetas altas, canto de
  leitura (poltrona, abajur, estante, tapete).
- **Vida**: plantas (3 tipos), quadros (4 motivos), relógio, mural de avisos, porta de WC, extintor,
  lixeiras de reciclagem, cabideiro com guarda-chuva, xícaras/laptop/livro nas mesas, cardápio em
  lousa com preços e pontilhado.
- **Luz em camadas**: pendentes de latão no balcão, lâmpadas de filamento, arandelas no booth,
  spots no cardápio, luz de vitrine; registre tudo com `B.light(...)`.

---

## 4. Regras anti-genérico (checklist de crítica visual)

- [ ] Nenhuma superfície > ~4×4 studs sem quebra (junta, friso, saliência, objeto, mancha).
- [ ] Toda parede tem ≥ 3 planos de profundidade (recuo do vão, plano do tijolo, moldura saliente).
- [ ] Todo material repetido tem 3 tons sorteados por bloco.
- [ ] Silhueta reconhecível de longe (um elemento-assinatura: xícara gigante, torre, letreiro).
- [ ] Cada ambiente tem um "porquê" (balcão de café, cardápio com preços, horta no terraço…).
- [ ] Laterais e fundos detalhados tanto quanto a frente (o jogador anda em volta).
- [ ] Escala R6 conferida ao lado do boneco de referência.
- [ ] Acento saturado ≤ 10% (toldos, flores, letreiro) guiando o olhar para a entrada.

---

## 5. Pegadinhas técnicas que custaram horas (leia antes do QA)

1. **Jitter global satura.** O `_uniq` antigo (registro de planos por valor absoluto) esgota quando
   muitos props repetem a mesma altura (mesas, quadros, spots) → centenas de z-fights. Use o
   `Builder.bx` do kit: o registro é **espacial** (só evita planos de caixas que realmente se
   sobrepõem) e exclui **±2 baldes** de 1 mm — com ±1 sobram faces a 0.98 mm e o QA reprova.
2. **Caixa exata sobre caixa exata.** Duas `ex()` que se sobrepõem com a mesma face (cantos de
   tijolo de duas fachadas, ripas do balcão no canto do L, tijolos atrás da cornija) dão z-fight.
   Corte uma das corridas antes do canto ou use profundidades diferentes (tijolo −0.06, cornija −0.09).
3. **Fiadas escondidas**: não gere tijolo atrás de cornija/capeamento — é z-fight + tris jogados fora.
4. **"Floating" que não flutua**: peças internas totalmente encerradas (filamento dentro da lâmpada,
   grãos dentro do pote, itens dentro de geladeira sólida) são reportadas como *floating* quando há
   laje/telhado acima (o teste de paridade do raio erra). Correção: a peça interna deve **atravessar**
   a casca (filamento até o soquete, grãos pelo fundo do pote) ou o volume deve ser oco.
5. **Folgas de 0.03–0.05** (pedivela sob o quadro da bicicleta, degraus de escora, lâmpada sob o braço
   da arandela, travessa entre pernas) são as peças realmente soltas mais comuns: sempre sobreponha.
6. **Intervalos aleatórios**: sorteie UM deslocamento e some nas duas pontas
   (`z0 + fz, z1 + fz`), nunca dois `uniform` independentes (gera caixas de 0.02 ou invertidas).
7. **Texto**: `n0` negativo (penetra a placa) e tamanho que caiba entre as travessas.
8. **Rebuild deixa malhas órfãs** (`finalize_bmesh_object` remove o objeto, não a malha): limpe
   `bpy.data.meshes` com o prefixo antes de salvar.
9. **Cena compartilhada**: se outra sessão usa o mesmo Blender, não deixe coleções de teste na cena.

---

## 6. Esqueleto mínimo de um prédio novo

```python
import sys, importlib, bpy
sys.path.insert(0, r"<repo>\.agents\skills\stud-world-art-modeling\scripts")
import voxel_arch_kit as va; importlib.reload(va)

PAL = {"brick1": "A0522D", "brick2": "8B4513", "brick3": "B5653A", "cream": "F3E5C8", "cream2": "E6D3AE",
       "olive": "556B2F", "olive_d": "3F5022", "glass": ("BFD9E6", 0.1), "conc": "B9B4AA", "conc2": "A39E94",
       "black": ("1E1E1E", 0.5), "wood_d": "4A3020", "wood_d2": "5C3A21", "brass": ("B8860B", 0.35), ...}
B = va.Builder(PAL, no_studs={"glass", "brass", "black"}, alpha={"glass": 0.4}, mat_prefix="M_LOJA_")
est, fac = B.part("SM_Loja_Estrutura"), B.part("SM_Loja_Fachada")
va.wall(B, est, "cream", 0, -10, 10, 0, 1, 0.8, 11, holes=[(-7.5, -4, 2.5, 6.5), (-1.6, 1.6, 1, 7.6)])
va.brick_face(B, fac, "-y", 0, -10, 10, 1, 10.1, skips=[...])
va.window(B, fac, "-y", 0, -7.5, -4, 2.5, 6.5)
va.door_double(B, fac, "-y", 0, -1.6, 1.6, 1, 6.2, 7.6, number=12)
va.cornice(B, fac, (-10, 10, 0, 10), 10.1)
objs = B.finish(col, origin=(x, y, z), scale=1.1)
# QA: qa_check.run(objects=[o.name for o in objs], profile="roblox") -> pass True
```

Para um estilo diferente (pedra, madeira, moderno), troque a paleta e passe `style={"bricks": (...),
"frame": "...", "stripe": (...)}` — as receitas continuam as mesmas.
