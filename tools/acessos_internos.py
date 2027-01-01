"""Ajustes após a distribuição de loot. Coordenadas locais dos moldes já assentados."""
from collections import Counter

from nbt_lib import TAG_INT, nbt_compound, nbt_int, nbt_list

FABRICAS = {"automotive_factory_a": (81, 98, 30), "automotive_factory_b": (54, 88, 16)}
BARRIS = {
    # Desencostar o estoque atrás das prateleiras, mantendo cada barril no próprio andar.
    "abandoned_hospital_a": [
        ((20, 11, 8), (22, 11, 11)), ((20, 11, 9), (25, 11, 9)),
        ((29, 11, 8), (28, 11, 10)), ((36, 15, 8), (34, 15, 9)),
        ((22, 19, 20), (24, 19, 19)), ((27, 20, 20), (26, 19, 18)),
        ((20, 23, 20), (17, 23, 18)),
    ],
    "abandoned_hospital_b": [
        ((6, 20, 20), (7, 19, 18)), ((10, 19, 20), (9, 19, 18)),
        ((12, 31, 20), (10, 31, 20)), ((16, 31, 20), (15, 31, 18)),
    ],
    "shopping_arcade_a": [((4, 20, 31), (4, 20, 28))],
    "p19_terra_alpine_village": [((x, 16, z), (x + dx, 16, z))
                                 for x, dx, zs in ((9, 2, (33, 41)), (17, -2, (35, 41))) for z in zs],
    "p19_terra_alpine_village_b": [((x, 20, z), (x, 20, z + dz))
                                   for z, dz, xs in ((12, 2, (19, 27)), (20, -2, (21, 27))) for x in xs],
}
ALVOS = set(FABRICAS) | set(BARRIS) | {"mercury_solar_observatory_f19a", "rail_depot", "mars_biosphere_f19b", "mars_colony_outpost"}
AR = ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void")


def ajustar(stem, blocos, paleta, estado):
    """Mantém a tag inteira dos recipientes. Falha se o desenho de origem mudar."""
    por_pos = {tuple(v.value for v in b.value["pos"].value): b for b in blocos}

    def nome(b):
        return paleta[b.value["state"].value].value["Name"].value

    def colocar(p, bloco, props=None, aceita=()):
        b = por_pos.get(p)
        if b is None:
            b = nbt_compound({"pos": nbt_list(TAG_INT, [nbt_int(i) for i in p])})
            por_pos[p] = b
            blocos.append(b)
        elif "nbt" in b.value or nome(b) not in (*AR, *aceita):
            raise ValueError(f"{stem}: posição ocupada em {p} por {nome(b)}")
        b.value["state"] = nbt_int(estado("minecraft:" + bloco, props or {}))

    def mover(de, para):
        src, dst = por_pos[de], por_pos[para]
        if nome(src) != "minecraft:barrel" or nome(dst) not in AR or "nbt" in dst.value:
            raise ValueError(f"{stem}: barril ou espaço livre ausente em {de} -> {para}")
        src.value["pos"], dst.value["pos"] = dst.value["pos"], src.value["pos"]
        por_pos[de], por_pos[para] = dst, src

    def escada(x, z, face, aceita=()):
        for y in range(1, 5):
            colocar((x, y, z), "ladder", {"facing": face, "waterlogged": "false"}, aceita)

    if stem in FABRICAS:
        # Passarelas à altura dos porta-paletes. O corredor inferior continua livre.
        x1, x2, z1 = FABRICAS[stem]
        for z in range(z1 - 1, z1 + 11):
            colocar((x1 - 1, 4, z), "polished_andesite")
            if (z - z1) % 4 in (2, 3):
                for x in range(x1, x2 + 1):
                    colocar((x, 4, z), "polished_andesite")
        for y in range(1, 4):
            colocar((x1 - 1, y, z1 - 1), "polished_andesite")
        escada(x1 - 1, z1 - 2, "north")
        if stem == "automotive_factory_b":
            # O baú fica no escritório do mezanino.
            escada(65, 77, "west", ("minecraft:polished_andesite", "minecraft:potted_oxeye_daisy"))
    elif stem == "mars_biosphere_f19b":
        for x in range(17, 22):
            colocar((x, 1, 16), "smooth_quartz")
    elif stem == "mars_colony_outpost":
        # Descarrega a fileira central do veículo e abre passagem entre as duas restantes.
        for z in range(40, 43):
            for y in (3, 4):
                mover((53, y, z), (51 + z - 40, 1, 34 + y))
        colocar((53, 1, 43), "polished_blackstone")
    elif stem in BARRIS:
        for de, para in BARRIS[stem]:
            mover(de, para)
    elif stem == "mercury_solar_observatory_f19a":
        # Só o canto fechado das estantes. Fora dele há ar lateral e o delta
        # deixa o barril em paz. O preenchimento evita expor o chão do canto.
        mover((20, 1, 31), (23, 1, 31))
        colocar((20, 1, 31), "nether_bricks")
    elif stem == "rail_depot":
        for x in (58, 66):
            colocar((x - 1, 3, 33), "polished_andesite")
    return Counter(nome(b) for b in blocos if nome(b) not in AR)
