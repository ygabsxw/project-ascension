"""Regressão do pior caso de `tools/structures_p12/percurso.py --delta`: ninguém anda em cima da lava nem das colunas.

    python tests/phase19/percurso_delta.py

Corredor fechado com nove pisos que o minecraft:delta pode trocar por lava (x 9 a 17, y 5, z 1) e o baú do outro lado, em (21, 8, 1).
Antes a barreira que marcava a lava contava como chão, e a rota passava por cima dela em y 8.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from structures_p12 import percurso as P  # noqa: E402

BAU, SIZE = (21, 8, 1), (24, 13, 3)
MODO = dict(mar=False, flutua=False, solo=6, barba=False, pulo=2)


def corredor(piso="minecraft:stone", embaixo="minecraft:stone"):
    c = {(0, 5, z): ("minecraft:stone", {}) for z in range(3)}
    for x in range(1, 24):
        for y in range(5, 12):
            for z in range(3):
                if y in (5, 11) or z != 1 or x == 23:
                    c[x, y, z] = ("minecraft:stone", {})
    for x in range(9, 18):
        c[x, 5, 1], c[x, 4, 1] = (piso, {}), (embaixo, {})
    c[21, 6, 1] = c[21, 7, 1] = ("minecraft:stone", {})
    c[BAU] = ("minecraft:chest", {})
    return c


def abre(cells, coluna=None):
    if coluna is not None:
        cells = P.pior_caso(cells, SIZE, 5, coluna)
    return not P.baus_sem_rota(cells, SIZE, [BAU], MODO, None)


def main():
    lava = P.pior_caso(corredor(), SIZE, 5, False)
    novas = {p for p, v in lava.items() if v != corredor().get(p)}
    vao = corredor()
    for x in range(9, 18):
        del vao[x, 4, 1]
    inteira = corredor("minecraft:nether_bricks")
    for x in range(23):
        inteira[x, 5, 1] = ("minecraft:nether_bricks", {})
    casos = [
        ("sem o pior caso, o corredor está aberto", abre(corredor()), True),
        ("a lava ocupa só as nove células do piso", novas == {(x, 5, 1) for x in range(9, 18)} and {lava[p][0] for p in novas} == {"minecraft:lava"}, True),
        ("nove pisos de lava fecham o corredor", abre(corredor(), False), False),
        ("lava e colunas juntas fecham o corredor", abre(corredor(), True), False),
        ("trilha de tijolo do Nether nos nove pisos resiste à lava", abre(corredor("minecraft:nether_bricks"), False), True),
        ("trilha no corredor inteiro resiste à lava e às colunas", abre(inteira, True), True),
        ("piso com vão embaixo não vira lava", abre(vao, False), True),
    ]
    for lava_em, nome in (((13,), "um"), ((12, 13), "dois")):
        c = corredor()
        for x in lava_em:
            c[x, 5, 1] = ("minecraft:lava", {})
        casos.append((f"vão de {nome} de lava não se cruza nem pulando", abre(c), False))
    for bloco in ("minecraft:barrier", "minecraft:lava", "oritech:still_oil_block"):
        casos.append((f"{bloco} não serve de chão", abre(corredor(bloco)), False))
    ruins = [n for n, obtido, certo in casos if obtido != certo]
    for n, obtido, certo in casos:
        print("OK   " if obtido == certo else "FALHA", n)
    print(f"{len(casos) - len(ruins)}/{len(casos)}")
    return bool(ruins)


if __name__ == "__main__":
    sys.exit(main())
