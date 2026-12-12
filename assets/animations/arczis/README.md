# Animações R6 do "Arczis Combat System"

Extraídas em 2026-12-12 de `Arczis Combat System.rbxm` (pack de terceiro, autor "Arczi").
Só as `KeyframeSequence` foram aproveitadas; os scripts do pack **não** entram no projeto.

> **Licença: não verificada.** Antes de publicar estas animações ou usá-las no jogo ao vivo,
> confirme os termos do autor (página do Creator Store/DevForum de onde o pack veio).

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `ArczisCombatAnimations.rbxm` | As 14 sequências originais, com os nomes do pack. |
| `BattleCombatR6Anims_Arczis.rbxm` | Pasta `BattleCombatR6Anims` pronta para o gancho de teste do `LocomotionController` (nomes já trocados). |

## Mapeamento para o gancho `resolveCombatTestIds`

| Pack | Nome no drop-in | Duração | Uso no projeto |
| --- | --- | --- | --- |
| Punch1_Optimized | LMB1 e LMB3 | 0.98s | M1 sem arma, golpes 1 e 3 |
| Punch2_Optimized | LMB2 e LMB4 | 0.98s | M1 sem arma, golpes 2 e 4 |
| Fists_Lunge_Optimized_Optimized | DashAttack | 0.98s | M2 sem arma |
| Blocking | Blocking | pose fixa (loop) | Bloqueio |
| Blocking(hit) | BlockHit | 0.27s | Bloqueio recebendo golpe |
| hurt_1 / hurt_2 | Hurt1 / Hurt2 | 0.50s / 0.58s | Reação a dano |
| Idle | Idle1 | 4.53s (loop) | Idle de combate |
| walking | Walk | 1.00s (loop) | Andar em combate |

Sem slot no projeto hoje: `Equip` (0.92s), `Running` (0.55s), `Blockbroken` (2.20s, guard break),
`Player1Clash_Optimized` / `Player1ClashWin` (mecânica de clash).
Faltam no pack: Uptilt, Downsmash, dashes direcionais e Knockback (continuam vazios).

## Limite importante

> **2026-12-12:** o gancho `resolveCombatTestIds` foi removido junto com todo o código de animação
> (o jogo hoje usa só o `Animate` nativo). O mapeamento acima continua valendo como referência de
> nomes, mas a integração precisa ser refeita.

O gancho antigo usava `KeyframeSequenceProvider:RegisterKeyframeSequence`, que **só funciona no Studio**.
Para valer no jogo publicado, cada animação precisa ser publicada na conta/grupo do jogo e o
código passar a ler os Asset IDs.
