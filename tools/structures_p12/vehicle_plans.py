"""Static chassis for ore, sea rescue and aerial freight routes."""
from nbt_lib import StructureCanvas
from . import kit as k


def ore_wagon():
    c = StructureCanvas(9, 8, 19)
    for z in range(1, 18):
        width = 2 if z < 3 or z > 15 else 3
        k.fill(c, 4-width, 2, z, 4+width, 2, z, "minecraft:polished_deepslate")
        for x in (4-width, 4+width):
            k.fill(c, x, 3, z, x, 4, z, "minecraft:spruce_planks")
            k.put(c, x, 5, z, k.slab("minecraft:dark_oak_slab"))
    for z in (2, 16):
        k.fill(c, 2, 3, z, 6, 4, z, "minecraft:spruce_planks")
        k.put(c, 4, 1, z, "minecraft:yellow_concrete")
        k.fill(c, 3, 3, z, 5, 3, z, "minecraft:iron_bars")
    for z in range(5, 15, 3):
        k.fill(c, 2, 3, z, 3, 3, z, "minecraft:barrel")
        k.fill(c, 5, 3, z, 6, 3, z, "minecraft:barrel")
    return c


def rescue_catamaran():
    c = StructureCanvas(15, 10, 24)
    for x in (3, 11):
        for z in range(1, 23):
            width = 0 if z < 4 or z > 20 else 1
            k.fill(c, x-width, 1, z, x+width, 1, z, "minecraft:dark_oak_planks")
            k.fill(c, x-width, 2, z, x+width, 2, z, "minecraft:red_terracotta")
    k.fill(c, 2, 3, 4, 12, 3, 20, "minecraft:spruce_planks")
    k.ring(c, 2, 4, 4, 12, 20, "minecraft:iron_bars")
    k.clear(c, 6, 4, 20, 8, 4, 20)
    k.walls(c, 4, 4, 5, 10, 6, 10, "minecraft:white_concrete")
    k.fill(c, 5, 5, 5, 9, 6, 5, "minecraft:light_blue_stained_glass")
    k.door(c, 7, 4, 10, "minecraft:birch_door", "north")
    k.fill(c, 3, 7, 4, 11, 7, 11, "minecraft:smooth_stone")
    k.bench(c, 5, 4, 7, "south", 3)
    for x in (4, 10):
        k.fill(c, x, 4, 14, x, 4, 17, "minecraft:barrel")
    k.fill(c, 7, 8, 7, 7, 9, 7, "minecraft:iron_bars")
    return c


def freight_airship():
    c = StructureCanvas(21, 15, 27)
    for z in range(1, 26):
        width = min(z, 26-z, 4)
        k.fill(c, 10-width, 2, z, 10+width, 2, z, "minecraft:spruce_planks")
        if width >= 2:
            for x in (10-width, 10+width):
                k.put(c, x, 3, z, "minecraft:spruce_fence")
    k.walls(c, 7, 3, 5, 13, 6, 11, "minecraft:birch_planks")
    k.fill(c, 8, 4, 5, 12, 5, 5, "minecraft:light_blue_stained_glass")
    k.door(c, 10, 3, 11, "minecraft:birch_door", "north")
    k.fill(c, 6, 7, 4, 14, 7, 12, "minecraft:spruce_slab")
    for x in (7, 13):
        k.fill(c, x, 3, 15, x, 3, 20, "minecraft:barrel")
        for z in (8, 19):
            k.fill(c, x, 4, z, x, 11, z, "minecraft:stripped_spruce_log")
    for z in range(4, 23):
        width = min(z-3, 23-z, 5)
        k.fill(c, 10-width, 11, z, 10+width, 11, z, "minecraft:white_wool")
        k.ring(c, 10-width, 12, z, 10+width, z, "minecraft:orange_wool")
        k.fill(c, 10-max(0,width-2), 13, z, 10+max(0,width-2), 13, z, "minecraft:white_wool")
    for x in (4,16):
        k.fill(c,x,2,18,x,2,21,"minecraft:yellow_concrete")
    return c


PLANS = [
    ("ascension_vehicle_ore_wagon", "Vagão de minério", ore_wagon, {
        "montagem": "Alinhe os dois marcadores amarelos sobre os pontos de bogey. Monte pela Train Station. Aplique Super Glue apenas ao vagão.",
        "massa": "Distribua os barris entre os dois bogeys. Use um segundo vagão se faltar espaço.",
        "propulsao": "Trem do Create. Adicione locomotiva com Train Controls.",
        "controle": "Train Controls manual ou Schedule com parada e condição de transferência.",
        "combustivel": "Confira a propulsão do mod e o Schedule da rota selecionada.",
        "seguranca": "Teste o gabarito em curvas e cruzamentos. Mantenha a via livre.",
        "desmontagem": "Pare na Train Station da montagem, esvazie os barris e desmonte.",
    }),
    ("ascension_vehicle_rescue_catamaran", "Catamarã de resgate", rescue_catamaran, {
        "montagem": "Cole os dois cascos ao piso suspenso. Instale rudder na popa, anchor no convés e propulsão pelo Ponder do High Seas.",
        "massa": "Distribua suprimentos e mergulhadores entre os dois bordos.",
        "propulsao": "Vela ou Boat Engine do High Seas.",
        "controle": "Leme na cabine e acesso à âncora no convés.",
        "combustivel": "Use a fonte indicada para o motor no JEI ou teste a vela com vento.",
        "seguranca": "Teste em águas rasas. Deixe livre a rampa traseira para resgate.",
        "desmontagem": "Atraque em local raso, baixe a âncora e desmonte pelo controle.",
    }),
    ("ascension_vehicle_freight_airship", "Dirigível cargueiro", freight_airship, {
        "montagem": "Troque a camada superior de lã por envelopes do Aeronautics conforme o Ponder. Monte propulsores nos apoios amarelos.",
        "massa": "Comece vazio. Compare massa, sustentação e empuxo após adicionar carga.",
        "propulsao": "Par de hélices ou propulsores do Propulsion: Simulated.",
        "controle": "Piloto com assistência de atitude opcional de Flight Control. Teste cada eixo separadamente.",
        "combustivel": "Motor rotacional para hélices ou fluido aceito pelo propulsor. Reserve margem de retorno.",
        "seguranca": "Voe baixo em área livre. Limite altitude, recuse aproximação com perda de controle e leve equipamento de resgate.",
        "desmontagem": "Pouse, isole propulsão e alimentação e desmonte depois de imobilizar o aparelho.",
    }),
]
