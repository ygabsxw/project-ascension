#!/bin/sh
# Uso: fila.sh <arquivo> — roda medir.py com cada linha, em ordem. Dá para acrescentar linhas durante a fila.
aqui=$(cd "$(dirname "$0")" && pwd)
n=1
while linha=$(sed -n "${n}p" "$1") && [ -n "$linha" ]; do
  eval "python3 '$aqui/medir.py' $linha"
  n=$((n + 1))
done
echo FIM
