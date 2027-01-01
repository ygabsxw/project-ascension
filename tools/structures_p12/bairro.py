"""Encaixes e arrimos compartilhados pelos bairros de superfície."""
from random import Random

from nbt_lib import StructureCanvas, nbt_string
from .kit import AIR
from . import talude
from .terreno import DIRS, NATURAL, _encaixe, vegetacao

PREFIXO = "ascension:residential_suburb/"
FRACO = "p12_suburb_despensa"
PISO = "minecraft:stone_bricks"
PASSEIO = "mcwpaths:andesite_running_bond"
VAZIO = "minecraft:empty"


def saida(c, x, z, lado, grupo, prefixo=PREFIXO):
    # Lote espera todas as ruas e lotes antes de abrir os taludes. O prédio
    # central abre os dele primeiro: é o maior corte e não cabe nas sobras.
    prioridade = 0 if grupo in ("travessa", "alameda") else -1 if "centro" in grupo else -2
    _encaixe(c, (x, 1, z), lado, VAZIO, prefixo + "entrada", prefixo + grupo, prioridade=prioridade)


def entrada(c, x, y, z, lado, prefixo=PREFIXO):
    _encaixe(c, (x, y, z), lado, prefixo + "entrada", VAZIO, VAZIO)


def patamar(c, g, lado, x0, fraco, prefixo=PREFIXO, fundo=14, patio=False):
    """Recorta a borda livre. A cortina de pedra desce até 14 blocos nas faces
    expostas. O miolo usa laje e pilares, preservando o porão da casa C."""
    assert fundo >= g
    dz = 1 if lado == "south" else -1
    z0 = c.sz - 1 if dz == 1 else 0
    # No estacionamento a encosta chegou a 15 acima da cota, além da
    # caixa baixa dos carros. Limpar até 16 só nas colunas do próprio pátio.
    altura = max(c.sy - g, talude.ALTURA + 1)
    novo = StructureCanvas(c.sx, altura + fundo, c.sz)
    ativos = {(x, z) for (x, y, z), (b, _, _) in c.blocks.items()
              if y > g and b not in (AIR, "minecraft:jigsaw") and not vegetacao(b)}
    rng = Random(120102 + c.sx + c.sz)
    piso = set()
    for x in range(c.sx):
        for z in range(c.sz):
            if prefixo != PREFIXO and (x, g, z) not in c.blocks and (x, z) not in ativos:
                continue
            margem = min(x, c.sx - 1 - x, z, c.sz - 1 - z)
            if (margem > rng.randrange(3) or (x, z) in ativos or abs(x - x0) <= 2 and abs(z - z0) < 4
                    or c.blocks.get((x, g, z), (AIR,))[0] not in NATURAL + (AIR,)):
                piso.add((x, z))
    for x, z in sorted(piso):
        borda = any((x + dx, z + dz) not in piso for dx, dz in DIRS.values())
        inicio = 0 if borda or x % 5 == z % 5 == 0 else fundo - 2
        for y in range(inicio, fundo):
            novo.set(x, y, z, "minecraft:cobblestone" if rng.random() < .35 else "minecraft:stone")
        for y in range(-g, altura):
            v = c.blocks.get((x, y + g, z), (AIR, (), None))
            if y < 0 and (v[0] in NATURAL or prefixo.startswith("ascension:p19_") and (x, y + g, z) not in c.blocks):
                continue
            if v[0] == "minecraft:jigsaw":
                v = (AIR, (), None)
            # Não depender de redstone para chegar ao cofre, à garagem ou à cobertura.
            if v[0] in ("mcwdoors:metal_door", "mcwdoors:metal_reinforced_door") or (
                    prefixo != PREFIXO and v[0] in ("mcwdoors:metal_hospital_door", "minecraft:iron_door")):
                v = ("minecraft:dark_oak_door", v[1], v[2])
            # O pós-processamento da progressão dá loot temático aos barris vazios.
            # Nos anexos, inclusive nos barris reaproveitados, só cabe a despensa.
            if fraco and v[0] == "minecraft:barrel" and not v[2]:
                v = (*v[:2], {"id": nbt_string(v[0]), "LootTable": nbt_string("ascension:chests/" + FRACO)})
            elif fraco and v[2] and "LootTable" in v[2]:
                v = (*v[:2], dict(v[2], LootTable=nbt_string("ascension:chests/" + FRACO)))
            novo.blocks[x, fundo + y, z] = v
    entrada(novo, x0, fundo + 1, z0, lado, prefixo)
    # Escadas laterais no arrimo, ao lado da entrada em nível.
    for x in (x0 - 2, x0 + 2):
        for y in range(fundo - 8, fundo + 1):
            novo.set(x, y, z0, "minecraft:ladder", {"facing": lado, "waterlogged": "false"})
            novo.set(x, y, z0 - dz, PISO)
    talude.interior(novo, fundo)
    talude.ligar(novo, fundo, lado)
    novo.identidade_pronta = fraco
    return novo
