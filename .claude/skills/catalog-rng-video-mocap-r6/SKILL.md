---
name: catalog-rng-video-mocap-r6
description: >-
  Use this skill when turning a reference video (filmed, or AI-generated) into a
  100% R6 animation for Catalog RNG via monocular video mocap (BVH/FBX) and
  Blender 5.3: licence/provenance gate, capture rules for the source video,
  retarget to R6, the R6 "fake joint" fix (no elbows/knees), foot planting,
  one-frame spike removal, teleport/flip validation, in-place root, looping
  combos and anime stylisation on top of mocap. Do NOT use for hand-keyed
  animation from scratch (use blender-animation-r6), VFX (catalog-rng-anime-vfx-skills)
  or SFX (catalog-rng-sfx-upgrade). Never outputs R15.
---

# Catalog RNG — Vídeo → Mocap → Animação R6

> **Pré-requisitos:** `blender-core` + `blender-animation-r6` (o retarget BVH→R6 vem de lá: `retarget.py`).
> Integração em jogo: `catalog-rng-animation-upgrade` / `catalog-rng-gear-creation`. QA: `blender-asset-qa`.
> **Origem:** destilado de um tutorial de mocap por vídeo (RGB mocap + "Keyframe Coach"), mantendo só o que
> serve ao projeto: R6, servidor autoritativo e estilo anime. Tudo de R15, dedos e hacks não verificados foi descartado.

---

## 0. Portão de Licença (OBRIGATÓRIO antes de qualquer clipe ir para o jogo)

O jogo é **comercial** (Robux/DevEx). Vários modelos de mocap monocular e os corpos paramétricos em que se
apoiam (família SMPL/SMPL‑X, modelos *gated* no Hugging Face) têm **licença só para uso não comercial**.

| Item | O que verificar | Se falhar |
| --- | --- | --- |
| Ferramenta / app de mocap | LICENSE do repositório | Só protótipo interno |
| Modelo de pose (pesos) | Card do modelo / termos de acesso | Só protótipo interno |
| Modelo de corpo (SMPL‑X etc.) | Licença do site | Só protótipo interno |
| Vídeo de referência | Gravado por nós **ou** gerado por IA com termos comerciais do plano usado | ❌ Nunca usar vídeo de terceiros (YouTube etc.) |

- Registre **cada clipe** em `assets/mocap/PROVENANCE.md` (vídeo de origem, ferramenta, modelo, licenças, data).
  Sem registro não há export.
- Clipe de protótipo com licença não comercial **não pode** ser publicado como asset do jogo.
- Pesos e ferramentas pesadas ficam em `../CatalogRNG_Tools/mocap/` (nunca dentro do repo).

## 0.1 Segurança da ferramenta

- Nunca deixe um agente instalar repositório, skill ou script de terceiros **sem ler o código** antes.
- Logins, aceite de licença e formulários de acesso são sempre feitos **pelo usuário**. Nunca passe senhas ao agente.
- Rode a ferramenta num venv dedicado, sem tokens/credenciais no ambiente.

---

## 1. Regras do Vídeo de Origem (o que mais decide a qualidade)

1. **Um plano contínuo**, sem cortes (um corte quebra o tracking).
2. **Corpo inteiro no quadro o tempo todo**, sem ninguém passando na frente.
3. **Câmera parada** na altura da cintura/peito, um pouco de lado. Se ela se move, informe isso à ferramenta.
4. Roupa que **não esconda as pernas**. **Manequim cinza com juntas visíveis** é lido melhor que personagem anime.
5. Limitações conhecidas: **escaladas e saltos perdem a altura** (anime a trajetória vertical à mão por cima);
   de cabeça para baixo o detector pode perder a pessoa (se o prompt do detector for texto, use "person").
6. Corte para **um único trecho limpo** antes de capturar (ffmpeg `-ss/-to`).
7. Exporte **BVH** (preferível) ou FBX, a 30 fps.

### Vídeo gerado por IA (quando não há referência)
- Dois passos: imagem da pose inicial, depois vídeo (≈10 s) a partir dela.
- Prompt de imagem: um manequim cinza com juntas visíveis, pose X, câmera na cintura um pouco de lado, corpo inteiro, chão liso.
- Prompt de vídeo: plano único contínuo, câmera que nunca se move, corpo inteiro no quadro, golpes listados em ordem.
- **Combo em loop:** use a **mesma imagem como primeiro e último frame**.
- **Caminhada/corrida:** câmera acompanha, guarde **uma passada completa**, animação no lugar.
- Mortais: peça bastante espaço vazio acima do personagem.
- Mostre o custo ao usuário **antes** de gerar. Confirme os termos comerciais do plano (Portão 0).

---

## 2. Pipeline no Blender 5.3

```text
BVH ──import──► Mocap (armature)
       retarget.py (blender-animation-r6, --in-place)  ──►  RIG_R6 action
       mocap_r6_polish.py  (despike → fake joint → foot plant → validação)
       estilização manual (seção 3) → loop_check.py → blender-asset-qa → export
```

1. Importe o BVH (`bpy.ops.import_anim.bvh`) e confira a escala/eixo (Z-up) com `look`.
2. Retarget **sempre no lugar** (in-place): o deslocamento do personagem é do servidor/`Humanoid`, não da animação.
   ```text
   blender -b f.blend -P ../blender-animation-r6/scripts/retarget.py -- --source Mocap --target RIG_R6 --in-place --name M1_Slash
   ```
3. Polimento automático:
   ```text
   blender -b f.blend -P scripts/mocap_r6_polish.py -- --source Mocap --target RIG_R6 --save out.blend
   MCP: import mocap_r6_polish; print(mocap_r6_polish.run(source="Mocap", target="RIG_R6"))
   ```
   O que o script faz, nesta ordem:
   - **Despike:** troca frames isolados que pulam mais de `--spike-deg` (padrão 45°) e voltam, pela média dos vizinhos (resolve o "braço girando 130° num frame").
   - **Fake joint R6:** o R6 não tem cotovelo nem joelho. O topo do bloco desliza `--arm-slide` (0.5) em direção ao cotovelo e `--leg-slide` (0.6) em direção ao joelho, e o bloco **aponta para o pulso/tornozelo**. Assim o membro parece dobrar.
   - **Fallback de tombo:** quando o tronco inclina mais que `--tip-min`…`--tip-max` (50°…75°), o fake joint é desligado gradualmente (mortais e mergulhos voltam a blocos simples, sem pernas "loucas").
   - **Foot plant:** detecta contato (pé baixo e lento), trava o pé no ponto de apoio (correção horizontal limitada a `--max-plant` × comprimento da perna, com fade nas bordas) e impede que o pé atravesse o chão.
   - **Validação:** relata o maior giro por frame, frames com flip, saltos do quadril (teleporte), deslize dos pés em studs (antes/depois) e o frame de pico de velocidade da mão direita (sugestão de marker `Hit`).
4. Metas para aprovar: deslize de pé em contato **< 0,25 stud**, **0 flips** (> 90°/frame), **0 teleportes**.
   Se falhar, ajuste os parâmetros ou corrija à mão. Não exporte com falha.

## 3. Estilização (mocap realista → combate anime)

Mocap bruto é "mole" para o nosso combate. Por cima dele:
- **Time remap:** antecipação legível → golpe em 2–4 frames → **hold de 2–4 frames no impacto** → recuperação suave.
- Reduza as keys (Decimate no Graph Editor, tolerância ~1–2°) para poder editar à mão.
- **Arma:** o mocap não sabe para onde a lâmina aponta. Gire o `Right Arm` para o **fio liderar o corte**, alinhe com o arco do slash VFX e garanta que a lâmina não atravesse o corpo (ver `GearGripProfiles`).
- **Loop:** combos e locomoção precisam fechar. Rode `loop_check.py --fix` (blender-animation-r6).
- **Markers:** `Windup`, `HitStart`, `VFX`, `HitEnd`, `Recover` (use `hit_peak_frame` do relatório como ponto de partida).

## 4. Integração no jogo (Zero Trust)

- A animação é **cosmética**. Dano, hitbox, alcance e movimento continuam em `CombatService` com janelas de tempo do servidor.
  Markers só sincronizam VFX/SFX no cliente.
- Nada de root motion, IK ou fake joint em runtime no cliente: tudo fica gravado nos keyframes.
- Publique o clipe como **asset de animação** (dono = mesmo dono do place/grupo) (o sistema antigo `GearAnimRegistry` foi removido; confirme com o usuário como ligar o clipe ao jogo).
  `KeyframeSequenceProvider:RegisterKeyframeSequence` é para teste local; confirme na Creator Docs antes de depender dele em servidor publicado.
- Depois: `stylua --check src/` + `selene src/` + `rojo build -o CatalogRNG.rbxlx` e playtest com 2 clientes.

## 5. Proibido

- R15, ossos de dedo/cotovelo/joelho, ou animar escala de osso.
- Publicar clipe sem registro de proveniência ou com licença não comercial.
- Usar vídeo de terceiros como fonte.
- Instalar skill/ferramenta de terceiros sem revisão de código.
- Pular o portão `blender-asset-qa`.
