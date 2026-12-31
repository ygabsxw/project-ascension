#!/bin/sh
# Uso: montar.sh <pasta libraries do launcher> <jar do JEI> <saida.jar>
set -eu
aqui=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp=$(find "$1" -name '*.jar' ! -name '*slim*' ! -name '*extra*' | sort -r | tr '\n' ':')$2
# neoforge-client traz as classes alteradas pelo NeoForge; precisa vir antes do jogo puro.
patched=$(find "$1" -name 'neoforge-*-client.jar')
javac --release 21 -proc:none -nowarn -cp "$patched:$cp" -d "$tmp" "$aqui"/src/sonda/*.java
cp -r "$aqui"/res/. "$tmp"/
jar cf "$3" -C "$tmp" .
