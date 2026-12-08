# CATALOG RNG — MASTER DESIGN DOCUMENT
> **Versão:** 1.1 (Alinhado ao Rig R6)  
> **Última atualização:** Novembro 2026  
> **Nota de Escopo:** Este documento define a **visão de Game Design**. Para arquitetura técnica atualizada, números exatos de economia e estado vivo do código, consulte [`PROJECT_STATE.md`](../PROJECT_STATE.md), [`ARCHITECTURE.md`](../ARCHITECTURE.md) e `src/ReplicatedStorage/Config/`.

---

## 🗺️ ÍNDICE RÁPIDO

| Seção | Descrição |
|---|---|
| [§1 Visão Geral](#1-visão-geral-do-jogo) | Conceito, público-alvo, loop central |
| [§2 Mapa & Zonas](#2-mapa-e-zonas-do-mundo) | Layout das áreas, intenção de design |
| [§3 Sistema de RNG](#3-sistema-de-rng--sorteio) | Roleta, raridades, pity, poções |
| [§4 Sistema de Inventário](#4-sistema-de-inventário) | Cosméticos e Gears — separados |
| [§5 Customizador](#5-customizador-de-skins) | Provador de avatar |
| [§6 Área de Batalha](#6-área-de-batalha-pvp) | Combate tático, matchmaking livre |
| [§7 Sistema de Combate](#7-sistema-de-combate-tático-r6) | Mecânicas detalhadas (R6) |
| [§8 Economia](#8-economia-do-jogo) | Moedas, Pity, Poções de Sorte |
| [§9 Arquitetura Técnica](#9-arquitetura-técnica) | Pastas, módulos, fluxo C/S |
| [§10 Regras de IA](#10-regras-para-ia--desenvolvimento) | Anti-alucinação, token economy |

---

## 1. Visão Geral do Jogo

**Catalog RNG** é um jogo de sorteio (RNG) no estilo "gacha de avatar" para Roblox. O jogador gira uma roleta para obter itens reais do catálogo do Roblox — roupas, cabelos, chapéus, acessórios e gears — para construir skins únicas e opcionalmente batalhar na arena.

### Pilares de Design
1. **Progressão Visual:** A principal recompensa é colecionar e exibir combinações criativas de avatar.
2. **Separação de Públicos:** Quem quer relaxar e girar nunca é forçado a interagir com combate; quem quer lutar tem espaço dedicado.
3. **Reaproveitamento do Catálogo:** Itens reais e icônicos do Roblox (Dominus, Classic Sword, Valk) geram nostalgia e valor imediato.

### Público-Alvo
- Fãs de jogos de RNG (Sol's RNG, etc.)
- Fãs de customização de avatar (Dress to Impress, Catalog Avatar Creator)
- Jogadores de PvP casual (The Strongest Battlegrounds, BedWars)

---

## 2. Mapa e Zonas do Mundo

### Layout Geral (Vista de Cima)

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   [ ZONA DE GIRAR ]         │         [ ZONA DE BATALHA ]  │
│                             │                              │
│   • Spawn Point (centro)    │   • Arena circular          │
│   • Máquinas de Giro (x3)   │   • Bordas eliminam (Fall)  │
│   • Provador de Skins       │   • Obstáculos e plataformas│
│   • Index / Enciclopédia    │   • Barrier: impede saída   │
│   • Loja de Poções          │     de projéteis            │
│   • Social Plaza            │                             │
│                             │  ← PORTAIS de entrada →     │
│        BARREIRA VISUAL (Névoa / Parede de Vidro)           │
└─────────────────────────────────────────────────────────────┘
```

### 2.1 Zona de Girar (Área Principal)

**Função:** Área social e principal do jogo. Nenhum PvP aqui.

| Elemento | Descrição |
|---|---|
| **Spawn Point** | Centro da Zona de Girar. Todo player começa aqui sem skin. |
| **Máquinas de Giro** | 3 máquinas distintas: Cosméticos, Gears e Especial (limitada/evento) |
| **Provador de Skins** | Espelho interativo onde o player monta e salva seus outfits |
| **Index / Enciclopédia** | Parede de itens: exibe todos disponíveis, raros sombreados até serem obtidos |
| **Loja de Poções** | Troca moedas por Poções de Sorte (+luck%) |
| **Social Plaza** | Área aberta para exibir skins; outros players podem inspecionar seu avatar |

> [!IMPORTANT]
> **PvP, gears equipadas e dano estão completamente desabilitados na Zona de Girar.** Nenhum script de combate carrega nesta área. Isso é validado pelo servidor com `ZoneService`.

### 2.2 Zona de Batalha (Arena PvP)

**Função:** Área opt-in de combate. O player **escolhe** entrar por um portal.

| Elemento | Descrição |
|---|---|
| **Portal de Entrada** | Teleporta o player para dentro da arena e equipa a gear selecionada |
| **Arena Circular** | Plataforma central com obstáculos e bordas mortais |
| **Sistema de Vida** | HP fixo por partida (100 HP), regenera ao sair da arena |
| **Saída/Fuga** | Portal de volta disponível a qualquer momento (cooldown de 3s para evitar abuse) |
| **Placar** | UI local mostra kills/deaths da sessão atual |

> [!NOTE]
> A gear equipada na batalha é **apenas um modelo visual** ligado a um arquétipo de combate. A lógica de dano é toda do servidor, não do script original da gear.

---

## 3. Sistema de RNG / Sorteio

### 3.1 Tipos de Caixa (Máquinas)

| Máquina | O que sai | Custo por Giro |
|---|---|---|
| **Cosméticos** | Cabelos, chapéus, roupas, acessórios | 0 Coins (grátis) |
| **Gears** | Armas de todos os arquétipos | 15 Coins |
| **Especial** | Cosméticos + Gears (`Rare`+) | 45 Coins |

### 3.2 Tabela de Raridades

| Raridade | Cor | Chance (base) | Anúncio no servidor |
|---|---|---|---|
| **Comum** | Cinza | 1 em 2 (50%) | ❌ |
| **Incomum** | Verde | 1 em 4 (25%) | ❌ |
| **Raro** | Azul | 1 em 20 (5%) | ❌ |
| **Épico** | Roxo | 1 em 100 (1%) | ❌ |
| **Lendário** | Dourado | 1 em 1.000 | ✅ |
| **Mítico** | Vermelho | 1 em 25.000 | ✅ |
| **Divino** | Ciano | 1 em 100.000 | ✅ |

### 3.3 Sistema de Pity (Garantia)

Para evitar que jogadores fiquem horas sem item Lendário+:

```
Pity Lendário:   garantido a cada 500 giros sem um Lendário+
Pity Mítico:     garantido a cada 5.000 giros sem um Mítico+
Pity Divino:     garantido a cada 50.000 giros sem um Divino
```

O contador de Pity é **por máquina** e salvo no `ProfileService`.

### 3.4 Multiplicadores de Sorte

| Fonte | Multiplicador | Duração |
|---|---|---|
| Poção Pequena | ×2 | 5 min |
| Poção Grande | ×5 | 5 min |
| Poção Lendária | ×10 | 3 min |
| Poção Divina | ×25 | 3 min |

> [!CAUTION]
> Multiplicadores de sorte **só reduzem o denominador da probabilidade**; nunca garantem um item específico. Calcule no servidor: `chanceAjustada = chanceBase * multiplicador`.

### 3.5 Fluxo do Giro (Segurança)

```
Cliente                     Servidor
  │                              │
  │── RollRequest(machineId) ───►│ Valida cooldown (antispam)
  │                              │ Verifica custo (coins suficientes)
  │                              │ Aplica multiplicador de sorte
  │                              │ Sorteia item (Random.new())
  │                              │ Verifica Pity
  │                              │ Salva item no inventário (ProfileService)
  │                              │ Debita coins
  │◄── RollResult(itemData) ─────│
  │                              │
  Reproduz animação de roleta    │
  Exibe item e raridade          │
```

---

## 4. Sistema de Inventário

### 4.1 Separação Obrigatória

O inventário é dividido em **dois compartimentos** completamente independentes:

```luau
export type PlayerInventory = {
    -- COMPARTIMENTO 1: Cosméticos
    Cosmetics: {
        Hairs: { [string]: CosmeticEntry },
        Hats: { [string]: CosmeticEntry },
        Shirts: { [string]: CosmeticEntry },
        Pants: { [string]: CosmeticEntry },
        Accessories: { [string]: CosmeticEntry },
    },

    -- COMPARTIMENTO 2: Gears (Armas)
    Gears: {
        [string]: GearEntry  -- GearId -> GearEntry
    },

    -- META
    Coins: number,
    TotalRolls: { [string]: number },    -- por máquina
    PityCounters: { [string]: number },  -- por máquina
    LuckMultiplier: number,
    ActivePotion: ActivePotionData?,
    SavedSkins: { [string]: SavedSkinData }, -- outfits salvos no provador
}
```

> [!IMPORTANT]
> Um item Cosmético **nunca aparece** no equipamento da Arena, e uma Gear **nunca interfere** no Provador de Skins. São sistemas completamente separados.

---

## 5. Customizador de Skins

### 5.1 Fluxo de Uso

1. Player interage com o **Espelho** na Zona de Girar.
2. UI abre com abas: Cabelo / Chapéus / Roupas / Acessórios.
3. Exibe apenas itens que o jogador **possui no inventário**.
4. Player monta a combinação desejada em um mannequin preview (ViewportFrame).
5. Player salva o outfit com um nome (máx. 5 slots de Skin salvos).
6. Ao clicar "Usar Skin", o servidor aplica via `Humanoid:ApplyDescription()`.

### 5.2 Regra de Aplicação de Skin

```luau
-- CORRETO: sempre aplicado pelo servidor para garantir replicação
function CustomizerService.ApplySkin(player: Player, skinData: SavedSkinData)
    local character = player.Character
    if not character then return end
    local humanoid = character:FindFirstChildOfClass("Humanoid")
    if not humanoid then return end

    local desc = HumanoidDescription.new() -- monta a partir do skinData
    -- ... preencher campos do desc
    humanoid:ApplyDescription(desc)
end
```

---

## 6. Área de Batalha PvP

### 6.1 Fluxo de Entrada

```
1. Player está na Zona de Girar
2. Player abre a UI e escolhe qual Gear equipar (da sua coleção)
3. Player anda até o Portal de Batalha e confirma entrada
4. Servidor valida que o player possui a gear selecionada
5. Servidor equipa o modelo visual da gear (sem script original)
6. Servidor teleporta o player para a Arena
7. Combate habilitado apenas dentro da arena (ZoneService.IsInBattleZone)
```

### 6.2 Regras da Arena

| Regra | Detalhe |
|---|---|
| **HP** | 100 HP fixo por sessão. Não regenera durante luta. |
| **Morte** | Respawn na borda da arena (não volta para Zona de Girar automaticamente) |
| **Fuga** | Portal de saída sempre disponível (3s de cooldown por uso) |
| **Gears** | Apenas 1 gear equipada por vez (a selecionada antes de entrar) |
| **Dano Fora** | Absolutamente zero dano fora da arena — validado no servidor por ZoneService |

---

## 7. Sistema de Combate Tático (R6)

### 7.1 Mecânicas Centrais

| Mecânica | Tecla | Detalhe |
|---|---|---|
| **Ataque (Combo M1)** | Clique Esquerdo | Cadeia de 4 golpes. Buffer de input. |
| **Esquiva / Dash** | `Q` | Dash na direção do movimento. I-Frames: 0.25s. Custo: 20 Stamina. |
| **Bloqueio** | `F` (segurar) | Reduz dano em 75%. Consome barra de Postura. |
| **Parry Perfeito** | `F` (timing) | Janela: 0.15–0.20s antes do impacto. Anula dano e contra-ataca. |
| **Habilidade** | `E` | Apenas Épico+. Cooldown variável por arma. |

### 7.2 Arquétipos de Arma

| Arquétipo | Swing Speed | Dano Base | Poise Dano | Habilidade |
|---|---|---|---|---|
| Espada (1-Hand) | 1.0× | 10–18 | 15–22 | Épico+ |
| Espadão (2-Hand) | 0.85× | 25–45 | 35–50 | Épico+ |
| Adagas (Dual) | 1.4× | 8–14 | 8–12 | Épico+ |
| Cajado (Magic) | 1.0× | 12–30 + projétil | 15–25 | Sempre |

### 7.3 Fluxo de Combate (Segurança)

```
Cliente                         Servidor
  │── CombatEvent{Attack} ──────►│
  │                              │ Valida: vivo? stunned? cooldown ok?
  │                              │ Ativa RaycastHitboxV4 na arma
  │                              │ ───► OnHit: alvo em Parry? em Block?
  │                              │      Calcula dano final
  │                              │      Aplica dano / stun / guard break
  │◄── SyncEvent{HitResult} ─────│
  │                              │
  Reproduz VFX e SFX local       │
```

> [!CAUTION]
> **O cliente NUNCA envia dano. Nunca.** Qualquer `RemoteEvent` que tente enviar um valor de dano ao servidor deve ser ignorado e loggado como exploit.

### 7.4 Integração Gear ↔ Arquétipo

Quando uma Gear do catálogo é obtida no RNG:
1. O servidor lê o `AssetModelId` da tabela `WeaponsData.luau`.
2. Clona o modelo, **remove todos os scripts originais** da gear.
3. Acopla o modelo no braço direito do rig **R6** via `Motor6D` (`GearGripMotor` em `Right Arm`, calibrado em `GearGripProfiles.luau` + `GearVisualService.luau`).
4. O combate atual usa detecção espacial server-side (`GetPartBoundsInBox` em `CombatService.luau`), mantendo `BladeBasePoint` / `BladeTipPoint` / `DmgPoint` para VFX e utilidades.
5. O arquétipo (Sword, Greatsword, etc.) define **toda** a lógica de combate.

---

## 8. Economia do Jogo

### 8.1 Fontes de Coins & Diamantes (Valores Rebalanceados)

| Fonte | Coins | Diamantes |
|---|---|---|
| Comum / Incomum / Raro duplicado | `+1` / `+2` / `+5` | `0` |
| Épico duplicado | `+15` | `0` |
| Lendário duplicado | `+50` | `+2` |
| Mítico / Divino / Impossível duplicado | `+250` / `+1.000` / `+5.000` | `+10` / `+40` / `+150` |

### 8.2 Gastos de Coins & Diamantes

| Gasto | Custo |
|---|---|
| Giro Cosméticos | 0 Coins (grátis) |
| Giro Gears | 15 Coins |
| Giro Especial (`Rare`+) | 45 Coins |
| Poção ×2 (5 min) | 75 Coins |
| Poção ×5 (5 min) | 300 Coins |
| Poção ×10 (3 min) | 1.000 Coins |
| Poção Divina ×25 (3 min) | 30 Diamantes |
| Baú de 400 Coins (Loja de Diamantes) | 15 Diamantes |

---

## 9. Arquitetura Técnica

### 9.1 Estrutura de Pastas

```
src/
├── ReplicatedStorage/
│   ├── Config/
│   │   ├── Rarities.luau          ← Pesos, cores, anúncio
│   │   ├── WeaponsData.luau       ← Tabela de Gears (Id, AssetId, Arquétipo, Stats)
│   │   └── CatalogItems.luau      ← Tabela de Cosméticos (Id, AssetId, Categoria)
│   ├── Packages/
│   │   ├── RaycastHitbox/         ← Hitbox de combate v4
│   │   ├── CameraShaker/          ← Tremores de câmera
│   │   ├── Spring.luau            ← Molas para UI e câmera
│   │   ├── Trove.luau             ← Gestão de ciclo de vida
│   │   └── Promise/               ← Operações assíncronas
│   └── Utility/
│       ├── VFXHelper.luau         ← Faíscas, Highlights, Tremores
│       └── SoundManager.luau      ← SFX 3D com variação de pitch
│
├── ServerScriptService/
│   ├── Libs/
│   │   └── ProfileService.luau    ← DataStore com Session-Lock
│   └── Services/
│       ├── RollService.luau       ← Sorteio, Pity, Coins, Poções
│       ├── CombatService.luau     ← Validação de golpes, Parry, HP
│       ├── CustomizerService.luau ← ApplyDescription, Skins salvas
│       ├── ZoneService.luau       ← Controle de zonas (Girar vs Batalha)
│       └── ProfileDataService.luau← Inicializa/carrega perfis dos players
│
├── StarterPlayer/
│   └── StarterPlayerScripts/
│       └── Controllers/
│           ├── CombatController.luau ← Input M1, Q, F, E na arena
│           ├── RollController.luau   ← UI de roleta e animações
│           ├── UIController.luau     ← HUD principal, inventário
│           └── ZoneController.luau   ← Detecta zona local, habilita/desabilita UI
│
└── StarterGui/
    ├── HUD/
    ├── RollUI/
    ├── InventoryUI/
    ├── CustomizerUI/
    └── BattleHUD/
```

### 9.2 Remotes (Comunicação C/S)

```
ReplicatedStorage/Remotes/
├── Roll/
│   ├── RollRequest   (RemoteFunction) ← cliente pede giro, servidor responde com item
│   └── RollAnnounce  (RemoteEvent)    ← servidor avisa todos: "X tirou item Mítico!"
├── Combat/
│   ├── CombatAction  (RemoteEvent)    ← {Action: "Attack"|"Block"|"Parry"|"Dash"}
│   └── CombatSync    (RemoteEvent)    ← servidor replica resultado do hit
├── Cosmetic/
│   ├── ApplySkin     (RemoteEvent)    ← aplica skin salva no personagem
│   └── SaveSkin      (RemoteFunction) ← salva outfit atual
└── Zone/
    └── ZoneChanged   (RemoteEvent)    ← servidor avisa o cliente de mudança de zona
```

### 9.3 ZoneService — Lógica de Separação de Zonas

O `ZoneService` é o guardião que separa a experiência de girar do combate:

```luau
-- Zonas definidas por CollectionService tags nos BaseParts do mapa
-- Tag: "BattleZone" → área de PvP
-- Tag: "RollZone"   → área social (padrão)

-- Ao entrar na BattleZone:
--   • CombatService habilitado para o player
--   • Gear equipada automaticamente

-- Ao sair da BattleZone (portal ou morte):
--   • CombatService desabilitado
--   • Gear desconectada
--   • HP resetado para 100
--   • Player teleportado para borda da RollZone
```

---

## 10. Regras para IA & Desenvolvimento

> [!IMPORTANT]
> **Leia esta seção ANTES de escrever qualquer linha de código.**

### 10.1 Anti-Alucinação de APIs (Luau Moderno)

| ❌ PROIBIDO | ✅ OBRIGATÓRIO |
|---|---|
| `wait(n)` | `task.wait(n)` |
| `spawn(fn)` | `task.spawn(fn)` |
| `delay(n, fn)` | `task.delay(n, fn)` |
| `BodyVelocity` | `LinearVelocity` |
| `BodyGyro` | `AlignOrientation` |
| `BodyPosition` | `AlignPosition` |
| `game.Players` | `game:GetService("Players")` |
| `Workspace.Foo` | `workspace.Foo` |
| `Instance.new("Part", parent)` | `local p = Instance.new("Part"); p.Parent = parent` |
| `:connect()` | `:Connect()` |
| `:Remove()` | `:Destroy()` |
| `FindPartOnRay()` | `workspace:Raycast()` |

### 10.2 Orquestração & Economia de Tokens para IAs

1. **Orquestra obrigatória em tarefas difíceis (Nível 3–4):** Use o maestro + tiers (`flash_lite` scouts → `flash` builders → `pro` auditor), definidos em [`AGENTS.md`](../AGENTS.md) e [`.agents/skills/catalog-rng-orchestrator/SKILL.md`](../.agents/skills/catalog-rng-orchestrator/SKILL.md).
2. **Leitura cirúrgica sem perder qualidade:** Nunca leia arquivos grandes inteiros nem pastas proibidas (`Packages/`, `ProfileService.luau`, `backups/`). Nunca pule `--!strict`, validação server-side, `Trove` ou testes `lune`.
3. **Produção 3D / R6 / VFX via Blender 5.3 MCP (Padrão Oficial):**
   - Toda nova Gear heroica, animação **100% R6** ou VFX Mesh/Flipbook `4×4` é construída no **Blender 5.3** via MCP ao vivo (`mcp-for-blender`) seguindo as 5 skills `.agents/skills/blender-core`, `blender-modeling-roblox`, `blender-animation-r6`, `blender-vfx-stylized` e o portão obrigatório `blender-asset-qa` (`qa_check --profile roblox` + `look`).
   - **SFX permanece fora do Blender:** produza `.ogg` via `catalog-rng-sfx-upgrade` (`SoundManager.luau`).

### 10.3 Regras de Segurança (Anti-Exploit)

| Sistema | Responsabilidade do Cliente | Responsabilidade do Servidor |
|---|---|---|
| **RNG** | Enviar pedido de giro | Sortear, verificar Pity, salvar inventário, cobrar coins |
| **Combate** | Enviar intenção (`Attack`, `Block`, `Dash`) | Validar estado, ativar hitbox, calcular dano, aplicar HP |
| **Skin** | Enviar ID da skin salva para aplicar | Validar posse, aplicar `HumanoidDescription` |
| **Zona** | Andar até o portal | Detectar entrada, habilitar/desabilitar combate, teleportar |

### 10.4 Prioridade de Implementação

Implemente nesta ordem. Não pule etapas:

```
1. ProfileDataService.luau    → base de dados de todos os players
2. Rarities.luau + CatalogItems.luau → tabelas de itens
3. RollService.luau           → lógica core do jogo
4. ZoneService.luau           → separação de zonas
5. CustomizerService.luau     → aplicação de skins
6. WeaponsData.luau           → tabela de gears
7. CombatService.luau         → combate validado no servidor
8. Controllers (cliente)      → input e feedback visual
9. UI completa                → HUD, Roleta, Inventário, Customizador
```

---

*Este documento define a visão de Game Design do Catalog RNG.*
*Em caso de divergência técnica com o código, prevalecem `PROJECT_STATE.md`, `ARCHITECTURE.md` e `src/ReplicatedStorage/Config/`.*
