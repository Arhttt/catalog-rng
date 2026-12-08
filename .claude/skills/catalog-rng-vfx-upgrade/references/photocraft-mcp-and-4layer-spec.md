# Referência: PhotoCraft MCP & Especificação 4 Camadas Brancas + 4×4

Resumo operacional para a skill `catalog-rng-vfx-upgrade`, extraído do fluxo procedural com `storytold/photocraft` + Python:

## 1. Camadas Separadas (Branco `#FFFFFF` + Alpha)

| Camada | Filtro / Traço | Função na Composição |
| --- | --- | --- |
| `Glow` | Preenchimento amplo + `gaussianBlur` | Aura suave de profundidade atrás do corte |
| `Rim` | Contorno fino com *scallops* e fios | Silhueta externa nítida (crucial em arenas claras como o Catalog RNG) |
| `Body` (`Mid`) | Arco assimétrico (cabeça grossa, cauda longa) + *rips* internos no fluxo | Massa visual principal recolorida por `WeaponsData.AccentColor` |
| `Hot Core` | Faixa interna estreita, alta opacidade | Brilho central branco / `SecondaryColor` (`LightEmission = 1`) |

## 2. Sequência `4×4` (16 células de `256×256` em `1024×1024`)

- **Frames `0..7` (Grow In):** O arco varre da cauda para a frente mantendo **ambas as pontas afinadas**.
- **Frames `8..9` (Live / Hold):** Extensão máxima e contraste pleno entre `Hot Core` e `Rim`.
- **Frames `10..15` (Break Apart):** Cortes longitudinais/vazios internos abrem a fita até restarem fios curtos (*wisps*), nunca blocos quadrados.

## 3. Fluxo de Exportação Seguro no Windows

1. Renderizar 16 frames por camada com fundo transparente e `>= 4px` de respiro interno.
2. Empacotar `assets/scripts/pack_flipbook.py --grid 4 --size 1024`.
3. Validar `edge_hits_qa.py --input <png> --grid 4 --margin 4` → exigir `edge hits: none`.
4. Aplicar dilatação *alpha-bleed* (`ImageMagick`) preservando a margem de segurança externa/entre células.
5. Passar pelo **Preview Gate** (`blender_preview.py --mode vfx`) e preencher `asset_provenance_qa.json`.
