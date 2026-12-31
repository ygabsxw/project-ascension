"""Regressão do pior caso de `tools/structures_p12/percurso.py --delta`: ninguém anda em cima da lava nem das colunas.

    python tests/phase19/percurso_delta.py

Corredor fechado com nove pisos que o minecraft:delta pode trocar por lava (x 9 a 17, y 5, z 1) e o baú do outro lado, em (21, 8, 1).
Antes a barreira que marcava a lava contava como chão, e a rota passava por cima dela em y 8.

A lava também escorre: a chapa do teto em cima de uma luminária vira lava, derruba a luminária e enche a sala. Foi assim na Usina Terminador do
servidor (30/12), e o molde de verdade entra aqui inteiro como era em c49a99d (lido do git), só com o telhado antigo e como está hoje.

No fim, a altura do que se pisa: cerca tem colisão de 1,5, e em Vênus (pulo de 1,41) e na Terra (1,25) ninguém sobe nela a partir do chão.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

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


def sala(luminaria, teto="minecraft:stone"):
    """O corredor todo em tijolo do Nether, com uma peça pendurada em (13, 10, 1). No teto, só a chapa em cima dela é de outro material."""
    c = {p: ("minecraft:nether_bricks" if v[0] == "minecraft:stone" else v[0], v[1]) for p, v in corredor("minecraft:nether_bricks").items()}
    c[13, 11, 1] = (teto, {})
    if luminaria:
        c[13, 10, 1] = (luminaria, {})
    return c


def tres_fontes(fontes=((2, 7, 10), (3, 7, 9), (3, 7, 11))):
    """Teia em (3, 7, 10) sobre um vão, cercada de fontes. Com três, a lava cai e também anda: (4, 7, 10), (4, 6, 10), (5, 6, 10) e o corredor em
    x 5, y 3, que ela cobre de z 7 a 13. O baú fica em (5, 3, 19) e a entrada em z 0. Caso do Dev Minecraft 3."""
    size, bau = (9, 10, 22), (5, 3, 19)
    c = {(x, y, z): ("minecraft:nether_bricks", {}) for x in range(9) for y in range(2, 10) for z in range(22)}
    vaos = [(5, y, z) for y in (3, 4) for z in range(20)] + [(5, 5, 10), (5, 6, 10), (4, 6, 10), (4, 7, 10), (3, 6, 10), (3, 5, 10), (3, 8, 10)]
    for p in vaos + [(x, y + 1, z) for x, y, z in fontes]:
        c.pop(p, None)
    c[3, 7, 10], c[bau] = ("minecraft:cobweb", {}), ("minecraft:chest", {})
    for p in fontes:
        c[p] = ("minecraft:stone", {})
    assert P.fontes_do_delta(c, 6) == set(fontes)
    modo = dict(MODO, solo=3)
    assert not P.baus_sem_rota(c, size, [bau], modo, None)
    lava = P.escorre(c, set(fontes), size, 2)
    return sorted(z for x, y, z in lava if (x, y) == (5, 3)), not P.baus_sem_rota(P.pior_caso(c, size, 6, False), size, [bau], modo, None)


def usina_de(commit):
    """O .nbt inteiro da usina como estava em `commit`, montado e testado no lugar do atual."""
    nome = "p19_space_mercury_crawler.nbt"
    nbt = subprocess.run(["git", "show", f"{commit}:pack/kubejs/data/ascension/structure/{nome}"], cwd=P.ROOT, capture_output=True, check=True).stdout
    ler = P.read_gzip_nbt
    with tempfile.TemporaryDirectory() as pasta:
        velho = Path(pasta) / nome
        velho.write_bytes(nbt)
        P.preview._cache.clear()
        P.read_gzip_nbt = P.preview.read_gzip_nbt = lambda p: ler(velho if Path(p).name == nome else p)
        try:
            return usina(None)
        finally:
            P.read_gzip_nbt = P.preview.read_gzip_nbt = ler
            P.preview._cache.clear()


def usina(telhado):
    """O molde publicado, com as chapas em cima das luminárias em tijolo do Nether (como está) ou no material antigo. None: o molde como vier."""
    for semente in range(1, 40):
        cells, size, baus, modo = P.montar("p19_space_mercury_crawler", semente)
        if all(p == v[1] for p, v in baus.items()):  # peça sem giro: as posições são as do molde
            break
    cells = dict(cells)
    for x in (21, 26, 31, 36, 46) if telhado else ():
        assert cells[x, 25, 31][0] == "minecraft:nether_bricks", (x, cells[x, 25, 31])
        if telhado == "antigo":
            cells[x, 25, 31] = ("ad_astra:steel_plating" if x == 46 else "createdeco:brass_sheet_metal", {})
    return P.baus_sem_rota(P.pior_caso(cells, size, modo["solo"] + 4, False), size, sorted(baus), modo, None)


CERCA = ("createdeco:brass_mesh_fence", dict(north="true", south="true", east="false", west="false"))
MURO = ("minecraft:cobblestone_wall", dict(north="low", south="low", east="none", west="none", up="true"))
LAJE = ("minecraft:stone_slab", dict(type="bottom"))
PEDRA = ("minecraft:stone", {})
ESCADA = lambda lado: ("minecraft:stone_stairs", dict(facing=lado, half="bottom", shape="straight"))  # noqa: E731


def passa(lugar, *pecas):
    """O corredor com as peças (x, y, bloco) no meio, para o pulo medido em `lugar`."""
    c = corredor()
    for x, y, bloco in pecas:
        c[x, y, 1] = bloco
    c[20, 6, 1] = ("minecraft:stone", {})  # degrau até o baú, para sobrar só o obstáculo
    return not P.baus_sem_rota(c, SIZE, [BAU], dict(MODO, pulo=P.pulo([lugar])), None)


def alturas():
    terra, venus, mercurio = "minecraft:plains", "ad_astra:venus_wastelands", "ad_astra:mercury_deltas"
    portao = ("immersiveengineering:steel_fence_gate", dict(facing="east", in_wall="false", open="false"))
    return [
        ("cerca no chão fecha o corredor na Terra", passa(terra, (10, 6, CERCA)), False),
        ("cerca no chão fecha o corredor em Vênus", passa(venus, (10, 6, CERCA)), False),
        ("cerca no chão se pula em Mercúrio", passa(mercurio, (10, 6, CERCA)), True),
        ("muro fecha o corredor em Vênus", passa(venus, (10, 6, MURO)), False),
        ("portão de cerca fechado abre na mão e deixa passar em Vênus", passa(venus, (10, 6, portao)), True),
        ("cerca em cima do portão fecha o corredor em Vênus", passa(venus, (10, 6, portao), (10, 7, CERCA)), False),
        ("bloco inteiro no lugar da cerca se sobe na Terra", passa(terra, (10, 6, PEDRA)), True),
        ("de cima de uma laje se sobe na cerca na Terra", passa(terra, (9, 6, LAJE), (10, 6, CERCA)), True),
        ("de cima de um bloco vizinho se passa pela cerca na Terra", passa(terra, (9, 6, PEDRA), (10, 6, CERCA)), True),
        ("cerca com teto a dois blocos não deixa passar", passa(terra, (9, 6, PEDRA), (10, 6, CERCA), (10, 9, PEDRA)), False),
        ("de laje para bloco um andar acima são 1,5: não sobe em Vênus", passa(venus, (9, 6, LAJE), (10, 6, PEDRA), (10, 7, PEDRA)), False),
        ("escada pelo lado baixo sobe dois andares na Terra", passa(terra, (9, 6, ESCADA("east")), (10, 6, PEDRA), (10, 7, ESCADA("east"))), True),
    ]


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
    lustre = "ad_astra:small_white_industrial_lamp"
    casos += [
        ("lava do teto derruba a luminária e fecha a sala", abre(sala(lustre), False), False),
        ("luminária sob tijolo do Nether fica no lugar", abre(sala(lustre, "minecraft:nether_bricks"), False), True),
        ("teto com ar embaixo não vira lava", abre(sala(None), False), True),
        ("lava que cai entre três fontes também anda para os lados e fecha o corredor", tres_fontes(), (list(range(7, 14)), False)),
        ("entre duas fontes ela só cai", tres_fontes(((2, 7, 10), (3, 7, 9))), ([], True)),
        ("Usina Terminador de c49a99d ainda perde o baú do fundo com o pulo medido de Mercúrio", usina_de("c49a99d"), [(47, 18, 31)]),
        ("Usina Terminador com o telhado antigo reprova no baú do fundo, como no servidor", usina("antigo"), [(47, 18, 31)]),
        ("Usina Terminador com o telhado atual mantém os dois baús", usina("atual"), []),
    ]
    casos += alturas()
    flor = corredor()
    flor[10, 6, 1] = ("minecraft:azure_bluet", {})
    postos, _, _ = P.alcance(flor, SIZE, MODO, None)
    casos.extend([
        ("azure bluet deixa o jogador andar na altura do piso", (10, 6, 1) in postos, True),
        ("azure bluet não serve de apoio para os pés", (10, 7, 1) in postos, False),
    ])
    ruins = [n for n, obtido, certo in casos if obtido != certo]
    for n, obtido, certo in casos:
        print("OK   " if obtido == certo else "FALHA", n)
    print(f"{len(casos) - len(ruins)}/{len(casos)}")
    return bool(ruins)


if __name__ == "__main__":
    sys.exit(main())
