#!/usr/bin/env bash
# Cada fala chegou partida em dois arquivos. Junta as metades, sem recodificar,
# em falas/inteiros/ (não versionado: são cópias do que já está no repositório).
set -euo pipefail
cd "$(dirname "$0")"
T="$PWD/falas/tomadas-nao-usadas"; F="$PWD/falas"
mkdir -p falas/inteiros
junta() {
  local lista; lista=$(mktemp)
  printf "file '%s'\nfile '%s'\n" "$2" "$3" > "$lista"
  ffmpeg -v error -y -f concat -safe 0 -i "$lista" -map 0:v:0 -map 0:a:0 -c copy -tag:v hvc1 "falas/inteiros/$1.mov"
  rm -f "$lista"
}
junta video1 "$F/bloco1.mov"          "$T/bloco1_tomada2.mov"   # IMG_2072, em pé
junta video2 "$F/bloco3.mov"          "$T/bloco3_tomada2.mov"   # IMG_2086, consulta inicial
junta video3 "$T/bloco2_tomada2.mov"  "$F/bloco2.mov"           # IMG_2115, WhatsApp
