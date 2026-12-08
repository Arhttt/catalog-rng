# Rubrica de Crítica de Arte & Anti-Defeitos (Catalog RNG)

Use esta rubrica durante o **Portão 1** de `catalog-rng-quality-review`:

| Defeito | Sintoma Visual | Critério de Reprovação | Correção Exigida |
| --- | --- | --- | --- |
| **Banana Simétrica** | Arco com espessura igual no início, meio e fim | Largura simétrica sem direcionalidade | Cabeça espessa (primeiros ~25% do arco) + cauda longa e afinada |
| **Mordida Quadrada** | Dentes ou recortes retangulares (`90°`) na borda do corte | Qualquer degrau ortogonal ao movimento | *Scallops* e *rips* tangenciais inclinados na direção da lâmina |
| **Flat Ends** | Frame do flipbook `4×4` termina cortado reto no meio da trajetória | Ponta truncada em seção plana em qualquer dos 16 quadros | Aplicar *taper* (largura `-> 0`) nas duas pontas de cada quadro |
| **Anel Nintendo 64** | Círculo uniforme, poligonal ou gradiente liso sem quebra | Anel estático com borda dura ou serrilhado geométrico | Raios radiais de comprimento variável + camada `Rim` irregular + `Glow` suave |
| **Caixa na Borda** | Quadrado visível envolvendo explosão ou chama no Roblox | Pixel com `alpha > 2` a `< 4px` da borda externa ou de célula | Reajustar escala/posição do traço e validar `edge hits: none` |
| **Risco de Sangue** | Gotículas ou manchas vermelhas isoladas | Respingos vermelhos em ataque/hit | Restringir vermelho a `Glow`, `Flame` ou `Smoke`; usar faíscas estelares âmbar/brancas |
| **Invisível em Mapa Claro** | Efeito branco translúcido some no Lobby/Arena diurnos | Baixo contraste contra piso claro/verde-azulado | Reforçar `Rim` colorido ou `DarkUnder` (`LightEmission = 0`) por trás do núcleo |
