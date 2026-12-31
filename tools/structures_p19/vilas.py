"""Repartição dos conjuntos da fase 19. Cada peça continua com ficha e pool auditáveis."""
from functools import lru_cache, partial
from random import Random
from nbt_lib import nbt_string
from structures_p12 import cidades as cidade
from structures_p12.bairro import PASSEIO, patamar
from structures_p12.kit import AIR, bench, fill, put, tree
from . import base


def resgate(original, nome):
    # A garagem e o comando compartilham a porta do vestiário em x=32.
    limites = {"a": (5, 14, 51, 41, 24), "torre": (32, 7, 43, 18, 5),
               "heliporto": (46, 4, 64, 24, 8)}
    if nome in limites:
        x, z, x2, z2, entrada = limites[nome]
        c = cidade.recorte(original, x, z, x2, z2, 15 if nome == "heliporto" else None)
        if nome == "a":
            # Não deixar a beirada da cobertura da torre e a escada do heliponto.
            fill(c, 28, 5, 0, 37, 35, 4, AIR)
            fill(c, 21, 4, 0, 25, 4, 3, PASSEIO)
            fill(c, 41, 5, 0, 46, 14, 5, AIR)
            fill(c, 22, 4, 22, 26, 4, 27, PASSEIO)
        if nome == "heliporto":
            fill(c, 0, 5, 16, 4, 14, 20, AIR)
        if nome == "torre":
            fill(c, 0, 5, 10, 11, 6, 11, AIR)
        return c, 4, entrada
    c = base.canvas(15, 11, 15)
    rng = Random(2204)
    fill(c, 0, 0, 0, 14, 0, 14, "minecraft:grass_block")
    if nome == "treino":
        fill(c, 2, 0, 1, 12, 0, 13, "minecraft:gravel")
        for x in (3, 6, 9):
            fill(c, x, 1, 4, x+1, x-1, 5, "minecraft:bricks")
            for y in range(1, x):
                c.set(x, y, 6, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
    elif nome == "viaturas":
        fill(c, 1, 0, 1, 13, 0, 14, "minecraft:gray_concrete")
        cidade.urban.truck(c, 4, 0, 7, "south", "red", rng)
        cidade.urban._ambulance(c, 10, 0, 6, "north", rng)
    elif nome == "bosque_fechado":
        for x, z in ((3, 5), (10, 3), (10, 10)):
            tree(c, x, 1, z, "spruce", rng, 7)
        bench(c, 4, 1, 9, "south", 3)
    elif nome in ("hangar", "socorro", "abrigo", "bosque"):
        c = cidade.anexo({"hangar": "apoio", "socorro": "campanha", "abrigo": "visitas",
                           "bosque": "bosque"}[nome])
    else:
        raise ValueError(nome)
    return c, 0, 7


def esportes(original, nome):
    # A arquibancada é contínua. Quadra com placar e piscina têm recintos separados.
    if nome == "a":
        c = cidade.recorte(original, 3, 2, 55, 22)
        fill(c, 23, 5, 19, 27, 5, 20, PASSEIO)
        return c, 5, 25
    if nome == "quadra":
        c = cidade.recorte(original, 5, 23, 37, 44, 24)
        fill(c, 22, 5, 17, 26, 5, 21, PASSEIO)
        return c, 5, 16
    if nome == "piscina":
        return cidade.recorte(original, 38, 23, 54, 43, 14), 5, 8
    if nome == "vestiario":
        return cidade.anexo("apoio"), 0, 7
    if nome in ("bilheteria", "bosque"):
        return cidade.anexo(nome), 0, 7
    c = base.canvas(15, 12, 15)
    fill(c, 0, 0, 0, 14, 0, 14, "minecraft:grass_block")
    if nome == "piquenique":
        for x in (3, 10):
            tree(c, x, 1, 3, "birch", Random(x), 6)
            fill(c, x-1, 1, 8, x+2, 1, 8, "minecraft:spruce_planks")
            for z in (6, 10):
                bench(c, x-1, 1, z, "south" if z == 6 else "north", 3)
    elif nome == "exercicio":
        fill(c, 2, 0, 2, 12, 0, 12, "minecraft:orange_terracotta")
        for x in (3, 7, 11):
            h = 2 + x//4
            for z in (4, 9):
                fill(c, x, 1, z, x, h, z, "minecraft:cyan_concrete")
            fill(c, x, h, 5, x, h, 8, "minecraft:iron_bars")
    elif nome == "medalhas":
        for x, h in ((3, 2), (6, 3), (9, 1)):
            fill(c, x, 1, 6, x+2, h, 8, "minecraft:smooth_quartz")
            fill(c, x+1, 1, 4, x+1, 7, 4, "minecraft:iron_bars")
            fill(c, x+2, 6, 4, x+3, 7, 4, "minecraft:orange_wool" if h == 3 else "minecraft:cyan_wool")
    elif nome == "suco":
        cidade.mercado(c, "feira", Random(712))
    else:
        raise ValueError(nome)
    return c, 0, 7


def modelo(sid, original, nome):
    prefixo = "ascension:" + sid + "/"
    if nome in ("avenida", "travessa"):
        c = cidade.via(sid, "a", nome == "travessa")
        for _, _, tag in c.blocks.values():
            if tag and "pool" in tag and tag["pool"].value.startswith(prefixo):
                tag["pool"] = nbt_string(tag["pool"].value.replace(prefixo, "ascension:" + sid + "_grupo_"))
    else:
        construir = {cidade.RESGATE: resgate, cidade.ESPORTE: esportes}[sid]
        local, g, x = construir(original(), nome)
        if sid == cidade.ESPORTE:
            fill(local, x-2, g, local.sz-1, x+2, g, local.sz-1, PASSEIO)
        fill(local, x, g+1, local.sz-1, x, g+2, local.sz-1, AIR)
        c = patamar(local, g, "south", x, nome != "a", prefixo, 10 if g else 9)
        c.equipment = set(original().equipment) if nome == "a" else set()
        for pos, (b, props, tag) in c.blocks.items():
            if b == "computercraft:wireless_modem_advanced":
                c.set(*pos, "factory_blocks:cables")
            if b == "immersiveengineering:capacitor_lv":
                c.set(*pos, "factory_blocks:metalbox")
            if b in ("powah:solar_panel_basic", "extended_industrialization:lv_solar_panel"):
                c.set(*pos, "immersiveengineering:slab_sheetmetal_colored_blue", {"type": "bottom"})
            if b.startswith("mcwdoors:metal_") and b.endswith("_door"):
                c.blocks[pos] = "minecraft:dark_oak_door", props, tag
            if tag and "LootTable" in tag and nome != "a":
                tag["LootTable"] = nbt_string("ascension:chests/p19_city_despensa")
    # O passeio identifica a soleira inclusive nos anexos de materiais básicos.
    if nome not in ("avenida", "travessa"):
        put(c, x, 10 if g else 9, c.sz-1, PASSEIO)
    return c


def registrar(sid, construtor):
    original = lru_cache(maxsize=1)(construtor)
    spec = base.SPECS[sid]
    meta = spec.meta
    meta["placement"].update(ground=0, depth=3, radius=50)
    meta.update(projection="terrain_matching", floors=[], validation="pendente")
    spec.build = partial(modelo, sid, original, "avenida")
    norte, sul, fundos = cidade.BAIRROS[sid]
    grupos = {n: [n] for n in (*norte, *sul, *fundos, "travessa")}
    grupos[fundos[-1]].append("bosque")
    grupos["centro_a"] = ["a"]
    for grupo, nomes in grupos.items():
        spec.pools[sid + "_grupo_" + grupo] = [(sid + "_" + n, 1) for n in nomes]
        for nome in nomes:
            slug = sid + "_" + nome
            base.piece(slug, title=meta["title"] + " · " + ("centro" if nome == "a" else nome.replace("_", " ")),
                       category=meta["category"], function=meta["function"], era=meta["era"],
                       organization=meta["organization"], biomes=meta["biomes"],
                       projection="terrain_matching" if nome == "travessa" else "rigid")(
                           partial(modelo, sid, original, nome))
            base.SPECS[slug].module = spec.module
    if sid == cidade.RESGATE:
        spec.loot["p19_city_despensa"] = base.table((1, [("apple", 4), ("paper", 3), ("bread", 3), "stick"]))
