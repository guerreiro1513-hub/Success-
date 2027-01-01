# 3D da v12 (logo, frase e WhatsApp)
1. Em uma pasta fora do projeto: `npm i three opentype.js simple-icons` e copie `fontes/*.ttf` para ela. Python: `pip install ai-edge-litert opencv-python-headless`.
2. `NODE_PATH=$(npm root -g) node montagem/tresd/render3d.cjs <pasta> _cache/3d logo:2.6667 cta:5.8 fim:3`
3. Música escolhida em `musica/opcoes/musica2.wav` (não versionada: faixa comercial). `montagem/compor_musica.py` gera duas trilhas originais, hoje sem uso.
4. `python3 -B montagem/montar.py`
