"""Cômodos com teto em cave_air nas construções que nascem onde o Biomes O' Plenty espalha brotos.

O broto (biomesoplenty:sprout) é colocado depois da estrutura, em qualquer bloco que seja minecraft:air, e pega
piso de pedra. No Overworld vem de patch_sprouts_*, na altura da superfície original (o que alcança térreo e
subsolo); no Nether, de sprouts_undergrowth. cave_air é ar para o jogo e não passa no filtro.

Só muda ar que tem teto em cima e parede nos quatro lados, dentro da mesma peça. Pátio aberto, jardim e
estufa (piso de terra) ficam como estão. Roda sobre os NBT publicados e é idempotente; o
apply_structure_progression.py chama este passo no final.

Uso: python tools/apply_interior_air.py [--dry-run]
"""
from __future__ import annotations

import json
import re
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

from nbt_lib import nbt_compound, nbt_int, nbt_string, read_gzip_nbt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "pack/kubejs/data/ascension"
# Biomas cujo JSON do BOP 21.1.0.15 lista um sorteio de broto.
BIOMAS = frozenset("biomesoplenty:" + b for b in (
    "mystic_grove", "forested_field", "volcanic_plains", "rocky_rainforest", "field", "pumpkin_patch",
    "lush_savanna", "fungal_jungle", "orchard", "undergrowth"))
AR = ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void")
# Não fazem teto nem parede: copas, plantas, fios, grades e miudezas.
MIUDO = re.compile(r"leaves|vine|chain|lantern|sign|banner|torch|button|lever|rail|carpet|cobweb|scaffolding|decal|"
                   r"awning|_rod|wire|cable|pipe|ladder|flower|sapling|short_grass|tall_grass|fern|bush|mushroom|"
                   r"sprout|:snow$|water|lava|_light$")
# Grades fecham o lado de um cômodo, mas não servem de teto.
SO_PAREDE = re.compile(r"(_fence|_wall|iron_bars|_pane|_gate)$")
TERRA = re.compile(r"(grass_block|:dirt|coarse_dirt|rooted_dirt|podzol|mycelium|farmland|moss_block|:mud|:sand|red_sand|"
                   r"soul_soil|nylium)$")
# Plantado em cima da terra: não conta como piso ao procurar canteiro.
PLANTA = re.compile(r"leaves|vine|flower|sapling|grass$|fern|bush|mushroom|sprout|wheat|carrots|potatoes|beetroots|crop|_stem|"
                    r"azalea|roots|berry|cabbage|onion|tomato|rice|cane")


@lru_cache(None)
def parede(nome):
    return nome not in AR and not MIUDO.search(nome)


@lru_cache(None)
def teto(nome):
    return parede(nome) and not SO_PAREDE.search(nome)


def comodos(blocos, tamanho):
    """Posições de minecraft:air que ficam dentro de um cômodo. blocos: {(x, y, z): nome}."""
    sx, _, sz = tamanho
    colunas = {}
    for (x, y, z), nome in blocos.items():
        if teto(nome):
            colunas[x, z] = max(y, colunas.get((x, z), -1))

    linhas = {}                                   # (eixo, y, fixo) -> menor e maior parede
    for (x, y, z), nome in blocos.items():
        if parede(nome):
            for chave, v in (((0, y, z), x), ((1, y, x), z)):
                a, b = linhas.get(chave, (v, v))
                linhas[chave] = min(a, v), max(b, v)

    def cercado(x, y, z):
        for chave, v in (((0, y, z), x), ((1, y, x), z)):
            faixa = linhas.get(chave)
            if faixa is None or not faixa[0] < v < faixa[1]:
                return False
        return True

    dentro = {(x, y, z) for (x, y, z), nome in blocos.items()
              if nome in ("minecraft:air", "minecraft:cave_air") and colunas.get((x, z), -1) > y and cercado(x, y, z)}

    # estufa e canteiro coberto: o cômodo inteiro com bastante terra no piso fica como está
    fora, vistos = set(), set()
    for inicio in dentro:
        if inicio in vistos:
            continue
        regiao, fila = [], deque([inicio])
        vistos.add(inicio)
        while fila:
            x, y, z = p = fila.popleft()
            regiao.append(p)
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if q in dentro and q not in vistos:
                    vistos.add(q)
                    fila.append(q)
        base = {}
        for x, y, z in regiao:
            base[x, z] = min(y, base.get((x, z), y))
        pisos = []
        for (x, z), y in base.items():            # primeiro bloco firme abaixo, por coluna
            for h in range(y - 1, -1, -1):
                nome = blocos.get((x, h, z), "minecraft:air")
                if nome not in AR and not PLANTA.search(nome):
                    pisos.append(nome)
                    break
        if pisos and sum(bool(TERRA.search(n)) for n in pisos) >= 0.2 * len(pisos):
            fora.update(regiao)
    return {p for p in dentro - fora if blocos[p] == "minecraft:air"}


def _pool(nome):
    f = DATA / f"worldgen/template_pool/{nome.split(':', 1)[1]}.json"
    if not nome.startswith("ascension:") or not f.exists():
        return []
    d = json.loads(f.read_text(encoding="utf-8"))
    locais = [e["element"]["location"].split(":", 1)[1] for e in d["elements"] if "location" in e["element"]]
    return locais, d.get("fallback", "minecraft:empty")


def pecas_alvo():
    """NBTs das construções naturais que podem nascer num dos BIOMAS, seguindo os pools de cada uma."""
    alvo = set()
    for f in sorted((DATA / "worldgen/structure").glob("*.json")):
        spec = json.loads(f.read_text(encoding="utf-8"))
        ref = spec.get("biomes", "")
        if not str(ref).startswith("#ascension:"):
            continue
        tag = DATA / f"tags/worldgen/biome/{ref.split(':', 1)[1]}.json"
        biomas = {v if isinstance(v, str) else v["id"] for v in json.loads(tag.read_text(encoding="utf-8"))["values"]}
        if not biomas & BIOMAS:
            continue
        fila, pools = [spec["start_pool"]], set()
        while fila:
            nome = fila.pop()
            if nome in pools or not _pool(nome):
                continue
            pools.add(nome)
            locais, reserva = _pool(nome)
            fila.append(reserva)
            for local in locais:
                path = DATA / f"structure/{local}.nbt"
                if path in alvo or not path.exists():
                    continue
                alvo.add(path)
                fila.extend(b["nbt"]["pool"] for b in read_gzip_nbt(path)["blocks"]
                            if "pool" in b.get("nbt", {}))
        # peças já vistas por outra construção ainda podem puxar pools que faltam nesta
    return sorted(alvo)


def aplicar_nbt(path, dry_run=False):
    n = read_gzip_nbt(path)
    paleta = n["palette"]
    blocos = {tuple(b["pos"]): paleta[b["state"]]["Name"] for b in n["blocks"]}
    mudar = comodos(blocos, n["size"])
    if mudar and not dry_run:
        _gravar(path, mudar)
    return len(mudar)


def _gravar(path, mudar):
    from apply_structure_progression import read_gzip_nbt_typed, write_gzip_nbt_typed

    raiz = read_gzip_nbt_typed(path)
    paleta, blocos = raiz.value["palette"].value, raiz.value["blocks"].value
    nomes = [p.value["Name"].value for p in paleta]
    if "minecraft:cave_air" in nomes:
        novo = nomes.index("minecraft:cave_air")
    else:
        novo = len(paleta)
        paleta.append(nbt_compound({"Name": nbt_string("minecraft:cave_air")}))
    for b in blocos:
        if tuple(v.value for v in b.value["pos"].value) in mudar:
            b.value["state"] = nbt_int(novo)
    write_gzip_nbt_typed(path, raiz)


def aplicar(dry_run=False):
    pecas = pecas_alvo()
    mudadas = {p.stem: q for p in pecas if (q := aplicar_nbt(p, dry_run))}
    modo = "[DRY-RUN] " if dry_run else ""
    print(f"{modo}Interiores em cave_air: {len(mudadas)} peças alteradas de {len(pecas)} nos biomas com broto, "
          f"{sum(mudadas.values())} blocos.")
    return mudadas


if __name__ == "__main__":
    aplicar("--dry-run" in sys.argv[1:])
