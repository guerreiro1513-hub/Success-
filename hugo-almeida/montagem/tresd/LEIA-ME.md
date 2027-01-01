# 3D da v11 (logo, frase e WhatsApp)
1. Em uma pasta fora do projeto: `npm i three opentype.js simple-icons` e copie `fontes/*.ttf` para ela. Python: `pip install ai-edge-litert opencv-python-headless`.
2. `NODE_PATH=$(npm root -g) node montagem/tresd/render3d.cjs <pasta> _cache/3d logo:2.6667 cta:5.8 fim:2.4`
3. Músicas em `musica/opcoes/musica{1,2,3}.wav` (não versionadas: são faixas comerciais).
4. `python3 -B montagem/montar.py`
