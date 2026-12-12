# PROJECT STATE — CATALOG RNG

> **Última Atualização:** 2026-12-10
> **Propósito:** Retrato curto do estado **atual**. O detalhe versão a versão de cada entrega fica em [`docs/historico/ENTREGAS.md`](docs/historico/ENTREGAS.md); consulte só quando precisar.
> **Regra de manutenção:** cada entrega nova entra aqui com no máximo 2–3 linhas; o detalhe vai para o topo do histórico.

---

## 1. Fatos Fixos do Ambiente (Nunca Assumir o Contrário)

- **Rig Oficial:** **100% R6** (`Torso`, `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`). **Não** use R15 (`RightHand`, `UpperTorso`, Layered Clothing).
- **UI:** Construída em código Luau em `src/StarterPlayer/StarterPlayerScripts/UI/` + botões HUD Framewisp (`FW_Index`, `FW_Boxes`, `FW_Potions`, `FW_Skills`, `FW_Cosmetics`, `FW_Skins`, `FW_Codes`, `FW_Roll`) no `StarterGui` (`DisplayOrder = 1`, escalados em runtime por `MiniHUDBuilder.luau`).
- **Blender 5.3 MCP:** conectado ao vivo via `mcp-for-blender`; skills em `.agents/skills/` (`blender-*`, `catalog-rng-map-building`, `catalog-rng-stud-maps`). Arquivo oficial do mapa: `assets/blend/map/mapa_arthur_studs.blend`. SFX fica fora do Blender (`catalog-rng-sfx-upgrade`).
- **Mapa em Evolução Controlada (ADR-002 revisto):** preservar geometria existente, tags `CollectionService` e `PromptAction`s. `Services/World/*` só em tarefas de mapa.
- **Ferramentas Externas:** `.venv-sfx/` e `tools/` (`Effekseer`, `MaterialMaker`, `roblox_blender_plugin`) ficam em `../CatalogRNG_Tools/`.

---

## 2. Inventário Atual

- **Scripts:** ~80 arquivos Luau (`--!strict`), sincronizados via `default.project.json` (Rojo 7.7.1).
- **Catálogo (`Config/`):** `Rarities.luau` (8 raridades), `CatalogItems.luau` (136 cosméticos + 12 tons de pele), `WeaponsData.luau` (29 Gears com `Skill1 [E]`/`Skill2 [R]`), `GearGripProfiles.luau` (29 perfis R6).
- **Validação:** `stylua.toml`, `selene.toml`, `rokit.toml`. `lune`/`luau-lsp` declarados mas pendentes de instalação local (`rokit trust` + `rokit install`). `stylua --check src/` já falha em ~19 arquivos antigos (pacotes de terceiros, LihFolk, `LocomotionController`): só não piorar os arquivos que editar.

---

## 3. Estado Atual do Mapa (Studio)

- **Lobby jogável = `workspace.MapV2`** (`LobbyBuilder` → `World/MapV2Lobby.luau`; sem `MapV2` volta o lobby procedural). Spawn `RollZoneSpawnLocation` em (−1182, 46). Arena PvP antiga desligada (`PvpConfig.ARENA_LEGACY_ENABLED = false`; geometria/pastas em `_Legacy_Backup/Arena_Antiga`).
  - Estruturas do mapa antigo (altar, espelho, índice, loja, portal) **desligadas** por `LEGACY_STRUCTURES_ENABLED = false` em `MapV2Lobby.luau`; pad vermelho da arena desligado por `ENABLE_LEGACY_ARENA_PAD = false` em `ZoneService.luau`. Portal/pad e prompts serão refeitos no mapa novo.
- **PvP no lobby (2026-12-10):** opcional, desligado por padrão. `Services/PvpStateService.luau` + `Config/PvpConfig.luau`, botão `UI/PvpHUD.luau`. Dano só com os dois em PvP e fora de `PvpSafeZone` (`MapV2.PvpSafeZones`: spawn, café, biblioteca, museu, loja); desligar exige 10 s sem dar/levar dano. `CombatService` usa `PvpStateService.PodeCausarDano`.
- **Loja grande (2026-12-10):** `MapV2.Landmarks.Loja` (`MapV3_LM_Loja_24.fbx`; Blender `scripts/loja_grande.py` → `scripts/loja_export.py`), colisão invisível em `Loja/Colisao`, luzes em `Loja/Luzes`. Prompt `OpenShop` no balcão abre `UI/Views/ShopView.luau` (abas; só Poções vende, as outras mostram "Em breve").
- **Landmarks** em `MapV2.Landmarks/<Biblioteca|Museu|Cafe|Mina|Praca|Loja>` (FBX `assets/fbx/map/MapV3_*.fbx` + manifests `v3_*_manifest.json`); luzes em `Landmarks/*/Luzes` (`NightOnly` + tag `NightOnlyLight`).
- **Backups:** tudo que foi substituído está em `ServerStorage._Legacy_Backup/*` (nada apagado). Ferramenta de importação: `ServerStorage._MapV3ImportTool` (`place(model)`, `removeOld()`) + `_MapV3Colors`.
- **Fonte da praça:** animação real gravada em `Praca/Fonte/Animacao` (cliente, para a >350 studs).
- **Cachoeira:** visual em `WaterfallController.luau` + `Config/WaterfallConfig.luau`; som ambiente em `Controllers/WaterfallAudioController.luau` (API de áudio nova: `AudioPlayer`/`AudioEmitter`/`AudioListener`; camadas em `WaterfallConfig.AudioLayers`; ducking via `SoundManager.GetGroup`; gerador `assets/sfx/gen_waterfall_ambience.py`).
- **Café:** 46 `Seat` em `Cafe/Assentos_Sentaveis`; sentar usa a animação nativa do `Animate` (Roblox).

### ⚠️ Ao reimportar peças do Blender (senão o Studio perde ajustes)

1. **Importador:** os FBX chegam espelhados. Use `T = CFrame.new(ref) * Angles(0,π,0) * r1.CFrame:Inverse()` e `p.CFrame = CFrame.new((T*p.CFrame).Position) * Angles(0,π,0)`.
2. **Escala que só existe no Studio:** Café ×0,6 em torno de (−1027.2, 17, 285); Biblioteca ×1,3 em torno de (−1262, 16, 330); Museu ×1,3 em torno de (−1333, 8, 84). Escalar também o `Range` das luzes.
3. **Lâmpadas/chamas/neons** (`lamp`, `lb_lamp`, `lb_fire*`, `gb_lamp`, `gb_neon`, `flame*`, `mu_lamp`): `Material=Neon` tom quente (atributo `Glow`); PointLights de lustres ≥2.2, alcance ×1.25.
4. **Studs:** `Material=Plastic` + `MaterialVariant="Studs"` só em chão, barrancos, caminhos, montanhas, árvores e detalhes (não nas construções `_LM_`, fonte, mina, cachoeira). Material anterior no atributo `PreStudsMaterial`.
5. **Colisão:** proxies `*_Collision` ficam `Transparency=1` e sólidos; gramados `Barrier_Grass*` com `PreciseConvexDecomposition` (o filtro de tufos é `grass_`, não `Grass`).
6. **Café — ordem dos scripts** (`assets/blend/map/scripts/`): `cafe_grao_brasa.py` → `cafe_ampliar.py` → `cafe_moveis_r6.py` → `cafe_alturas_r6.py` → `cafe_mesas_r6.py` → `cafe_terraco_liftfix.py`; exportar com `cafe_export_partes.py`. Depois recalcular os assentos (`cafe_seats.py` → `assets/fbx/map/v3_cafe_seats.json`) e reencostar os Seats por raycast.
7. **Loja:** posicionada por script (manifest `v3_loja_manifest.json` + `loja_collision.json` + `loja_lights.json`), não pela `_MapV3ImportTool`: malhas sem colisão (`Box`), só os `Loja_Collision_*` colidem; `lamp` vira Neon (`Glow`). Recriar `Loja_PromptBalcao` e `SafeZone_Loja` se reimportar.

---

## 4. Pendências Conhecidas

- **Animações de personagem removidas (2026-12-12):** combate, locomoção e armas usam só o `Animate` nativo R6 do Roblox; golpes não têm animação e o servidor usa tempo fixo de acerto. Código antigo no git (`GearAnimRegistry`, `GearAnimClips`, `HangoutLocomotionClips`, `CombatAnim`); KeyframeSequences em `ServerStorage.AnimsRemovidas_Backup` (place não salvo). Candidato a novo padrão: `assets/animations/arczis/` (licença a verificar).
- Dano PvP entre dois jogadores reais só foi coberto por teste Lune (Play com 2 clientes ainda não feito).
- Roll/Gacha não tem gancho de ducking de áudio (só combate).
- Testes: `lune run tests/run_all.luau` (1985 asserts; serviços com mocks em `tests/harness.luau` + `tests/test_services.luau`).

---

## 5. Próximos Passos Prioritários

1. **Ordem combinada (2026-12-08):** (a) mapa no Studio ✅; (b) cachoeira ✅; (d) MapV2 como lobby ✅; (c) SFX da cachoeira ✅.
2. Loja: produtos das abas Armas/Visuais/Ofertas (hoje "Em breve"). Reescrita do combate usando `PvpStateService.PodeCausarDano`.
3. Continuar e expandir o mapa no Blender 5.3 MCP (`catalog-rng-map-building`, `catalog-rng-stud-maps`, `blender-asset-qa`).
4. Novas Gears heroicas, animações R6 e VFX no Blender (`.agents/skills/blender-*` + `blender-asset-qa`).
5. Definir `GamePassId`s reais ao publicar monetização (Fase 4).
