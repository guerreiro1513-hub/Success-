# Fase 1 — Auditoria dos arquivos

| Perfume | Arquivo | Resolução | Formato / cor | Frasco (L×A px) | Fundo | Observação |
|---|---|---|---|---|---|---|
| Yara | yara.webp | 1000×1000 | WebP RGB | 349×861 | branco + reflexo no piso | reflexo removido no recorte |
| Asad | asad.png | 1000×1000 | PNG paleta 8 bits com alfa | 391×898 | transparente | convertido para RGBA; borda limpa |
| Hawas Black | hawas-black.jpg | 1000×1000 | JPEG RGB | 509×911 | branco | mão do fotógrafo refletida no vidro (é da foto; H1 proíbe apagar) |
| Club de Nuit | cdn-intense.jpg | 587×1000 | JPEG RGB | 580×953 | branco + reflexo | foto em 3/4 |

Os originais estão intactos em `source/`. Os recortes são RGBA de 8 bits por canal: as fontes são de 8 bits,
então 16 bits não acrescentaria informação (desvio do item 2 da Fase 1). Nenhum upscale por IA.
