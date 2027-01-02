# Modelo: perfume girando com barras de acordes

Formato: 9:16, 1080×1920, 30 fps, 23 s. Abertura de 1,8 s, 3,6 s por perfume, fecho de 3,2 s. 100 BPM, cortes na batida.

## O que o dono manda
- Foto de frente e de costas de cada frasco, reta, com luz branca, sem adesivo na frente.
- Nome certo de cada perfume.

## Passos
1. `ret.py`: marcar os 4 cantos da face nas fotos. `tinta.py`: extrair letras e rótulo.
2. `frascos.py`: uma função por frasco (2 unidades de largura, base em z=0, frente em −y). Testar com `estudio.py`.
3. `cenas.py`: escolher um cenário pronto ou criar outro `c_<nome>`; o nome da função é o do frasco.
   Prontos: mar com anel de luz, deserto com laranja, couro e madeira, palácio com azulejos, templo com estrelas.
4. Pesquisar os acordes. Sem porcentagem quando a fonte não der; anotar a fonte no LEIAME.
5. Testar em baixa: `cenas.py <frasco> 0 teste.png .35 16` (cerca de 30 s). Conferir se dá para ler o rótulo.
6. `gira.py <frasco> <pasta>/<frasco> tudo`: retoma de onde parou, pula quadros prontos. Dois processos, 2 núcleos cada.
7. `montagem.py`: nome, acordes e cores em `P`, altura do topo do frasco em `TOPO`. Exportar com `../vinhos/exporta.sh`.

## Tempo por frasco (4 núcleos, sem placa de vídeo)
Cerca de 20 a 25 min de renderização. Trocar só texto, acordes, cores, ordem ou música não exige renderizar de novo se os quadros ainda existirem.

## Armadilhas
- Um cenário cinza uniforme faz o cromado sumir: ele precisa de algo para refletir.
- Metal escovado escurece nas bordas se o rebatedor da frente for estreito (`lc` em `cenas.py`).
- A área renderizada é a união da pose atual com a pose de frente; senão o frasco do fundo fixo aparece atrás.
- Vidro, líquido e tubinho não projetam sombra (`visible_shadow=False`), senão o interior fica preto.

## Ambiente
Python 3.13 com `bpy`, `numpy`, `opencv`, `Pillow`, `scipy`, `soundfile`. Usa `../vinhos/cena.py` e `../vinhos/fontes`.

## Reeditar estes 5 sem renderizar
Os quadros prontos estao em `quadros/` (webp). Para mudar texto, acordes, cores, ordem ou fecho, editar `montagem.py` e rodar
`python3 montagem.py quadros <saida> <quadros>` com os numeros 0 a 689 separados por virgula, divididos em 4 processos (cerca de 2 min). Depois, `../vinhos/exporta.sh` (cerca de 2 min).
A trilha esta em -11,2 LUFS: baixar 5,3 dB antes do `exporta.sh` para sair perto de -14.
Fecho: cartoes com os frascos inteiros (tiras estreitas cortavam os rotulos). Filtro de nome de arquivo: usar `_tmp`, nao `tmp`, porque a pasta de trabalho fica em `/tmp`.
