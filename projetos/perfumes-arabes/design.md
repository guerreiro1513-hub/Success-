# Fase 3 — Design

**Ritmo:** 90 BPM, 20 quadros por batida, frases de 6 batidas. Trocas em 2,667 / 6,667 / 10,667 / 14,667 / 18,667 s. Total 24,0 s (720 quadros).

| Cena | Base / brilho / acento | Pódio | Altura do frasco | Escala máx. sobre a fonte |
|---|---|---|---|---|
| Yara | #2A1416 / #E8B4B0 / #F3E3D3 | vidro | 760 | 1,08x |
| Asad | #070708 / #C9A45C / #8A6A2F | preto | 760 | 1,03x |
| Hawas Black | #060607 / #B87333 / #5A3A22 | preto | 760 | 1,02x |
| Club de Nuit | #0E0F11 / #BFC3C8 / #4A4E55 | preto | 740 | 0,95x |
| Final | #050505 → #1A1307 → #3A2A10 | barra preta | 442 (os quatro) | < 1x |

**Pódio:** elipse 560×120 em (540, 1340), 0,25 volta/s, 12 raios e brilho cônico. **Fontes:** Cormorant Garamond 600 e Montserrat 500, embutidas.
**Movimento:** rotateY ±12° (Club de Nuit −8° a +12°), período 4 s, 0° em t = 1,4 s; respiro 1,025; zoom máximo 1,22 já somando o respiro.

## Onde os números do prompt se contradizem (vale a regra mais rígida)
| Pedido | Conflito | Solução |
|---|---|---|
| Yara 860, Asad 840, CdN 780 px | topo y ≥ 530/572 (10.1) e ampliação ≤ 1,10x (Q5) | reduzidos em passos de 20 px |
| Saída com rotateY +25° (seção 9) | limite de ±14° (7.4, Q8) | saída em +14° |
| Título 96/92 px | margem direita de 120 px (seção 6) | 82 px |
| Zoom de 122% com o texto fixo | frasco cobriria a linha "Feminino/Masculino" | a linha some no zoom e volta depois |
| Gancho 2,40 s / final 5,20 s | troca na batida | 2,667 s / 5,333 s |
