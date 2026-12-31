"""Recipes, optional integrations and original equipment pixel art."""

import json
from pathlib import Path

from pixels import png, rgb, tint

NS = "ascensioncore"
TOOL_PATTERNS = {
    "pickaxe": ["LLL", " R ", " R "],
    "axe": ["LL ", "LR ", " R "],
    "shovel": [" L ", " R ", " R "],
    "hoe": ["LL ", " R ", " R "],
    "sword": [" L ", " L ", " R "],
    "salvage": ["LLL", " PR", " R "],
    "drill": ["LPL", "ECE", " R "],
    "excavator": ["L L", "LPL", "ERC"],
    "multitool": ["LPL", "ECE", "L R"],
    "final_multitool": ["LPL", "ICE", "  R"],
    "final_sword": [" LL", " CL", "RI "],
}

# Names, shared material color, emissive-looking accent and distinct motif.
SUITS = {
    "ascendium": ("de Ascendium", "Ascendium", "ascendium_alloy", "54d4bc", "c2fff1", 0),
    "abyssal": ("abissal", "Abyssal", "abyssal_alloy", "286eb2", "4eedfb", 1),
    "lunar": ("lunar", "Lunar", "lunasteel", "b2b0d6", "bce7ff", 2),
    "interplanetary": ("interplanetário", "Interplanetary", "interplanetary_alloy", "d38e4f", "ffcb76", 3),
    "astral": ("astral", "Astral", "astral_alloy", "655fcc", "b5abff", 4),
    "ascension": ("da Ascensão", "Ascension", "ascension_alloy", "dbc17d", "fffad3", 5),
}

TOOLS = (
    ("ascendium_pickaxe", "Picareta de Ascendium", "Ascendium Pickaxe", "ascendium", "pickaxe"),
    ("ascendium_axe", "Machado de Ascendium", "Ascendium Axe", "ascendium", "axe"),
    ("ascendium_shovel", "Pá de Ascendium", "Ascendium Shovel", "ascendium", "shovel"),
    ("ascendium_hoe", "Enxada de Ascendium", "Ascendium Hoe", "ascendium", "hoe"),
    ("ascendium_sword", "Espada de Ascendium", "Ascendium Sword", "ascendium", "sword"),
    ("abyssal_salvage_pick", "Picareta de resgate abissal", "Abyssal Salvage Pick", "abyssal", "salvage"),
    ("lunar_pickaxe", "Picareta lunar", "Lunar Pickaxe", "lunar", "pickaxe"),
    ("lunar_shovel", "Pá lunar", "Lunar Shovel", "lunar", "shovel"),
    ("interplanetary_drill", "Broca interplanetária", "Interplanetary Drill", "interplanetary", "drill"),
    ("interplanetary_excavator", "Escavadeira interplanetária", "Interplanetary Excavator", "interplanetary", "excavator"),
    ("astral_multitool", "Multiferramenta astral", "Astral Multitool", "astral", "multitool"),
    ("astral_sword", "Espada de ressonância astral", "Astral Resonance Sword", "astral", "sword"),
    ("ascension_multitool", "Multiferramenta da Ascensão", "Ascension Multitool", "ascension", "final_multitool"),
    ("ascension_sword", "Lâmina da Ascensão", "Ascension Blade", "ascension", "final_sword"),
)

ARMOR = {
    "helmet": ("Capacete", "Helmet", ["LLL", "LCL"]),
    "chestplate": ("Peitoral", "Chestplate", ["L L", "LCL", "LLL"]),
    "leggings": ("Grevas", "Leggings", ["LLL", "LCL", "L L"]),
    "boots": ("Botas", "Boots", ["L L", "R R"]),
}
ACCESSORIES = (
    ("energy_ring", "Anel energético", "Energy Ring", "31a6c9", "b3ffff", "ring",
     ["PEP", "L L", " L "], {"L": "ascendium_alloy", "P": "minecraft:copper_ingot", "E": "precision_rotor"}),
    ("orbital_amulet", "Amuleto orbital", "Orbital Amulet", "9eadd3", "def6ff", "pendant",
     [" R ", "LPL", " L "], {"L": "lunasteel", "P": "orbital_sensor", "R": "minecraft:chain"}),
    ("magnetizer", "Magnetizador", "Magnetizer", "4bc0b0", "ff926e", "magnet",
     ["L L", "CEC", "PPP"],
     {"L": "ascendium_alloy", "P": "minecraft:iron_ingot", "C": "minecraft:copper_ingot", "E": "minecraft:redstone"}),
    ("vital_core", "Núcleo vital", "Vital Core", "aa5775", "ff8d9f", "core",
     ["LPL", "PEP", "LPL"],
     {"L": "abyssal_alloy", "P": "minecraft:gold_nugget", "E": "minecraft:ghast_tear"}),
    ("thermal_stabilizer", "Estabilizador térmico", "Thermal Stabilizer", "6cbbd7", "fbc862", "thermal",
     ["LPL", "PEP", "LPL"],
     {"L": "cryogenic_alloy", "P": "minecraft:copper_ingot", "E": "solar_alloy"}),
    ("dimensional_ring", "Anel dimensional", "Dimensional Ring", "8861c4", "f1b7ff", "dimensional",
     ["PEP", "L L", " L "], {"L": "void_alloy", "P": "minecraft:ender_pearl", "E": "quantum_alloy"}),
)

ARMOR_SILHOUETTES = {
    "helmet": ["     ######", "   ##########", "  ############", "  ############", "  ############", "  ##        ##",
               "  ##        ##", "  ####    ####", "   ##      ##"],
    "chestplate": ["  ###      ###", " #####    #####", " ##############", " ##############", " ##############",
                   "  ### #### ###", "    ########", "    ########", "    ########", "    ########", "    ########",
                   "     ######"],
    "leggings": ["   ##########", "  ############", "  ############", "  ############", "  #####  #####",
                 "  #####  #####", "  ####    ####", "  ####    ####", "  ####    ####", "   ###    ###",
                 "   ###    ###"],
    "boots": ["   ####  ####", "   ####  ####", "   ####  ####", "   ####  ####", "  #####  #####",
              "  #####  #####", " ######  ######", " ######  ######"],
}

ACCESSORY_PIXELS = {
    "ring": ["    11221", "   1247421", "  126666421", " 14673376431", " 14634 36431", " 1463   3631",
             " 1364   3531", "  136434531", "   1355531", "    13331"],
    "pendant": ["1           1", "12         21", " 121     121", "  121   121", "   121 121", "    11611",
                "   1467641", "   1655561", "  165777561", "  163777361", "   1644461", "    12321", "     111"],
    "magnet": [" 1771   1661", " 1751   1461", " 1751   1461", " 1311   1311", " 1641   1361", " 16421 12361",
               "  164212361", "   1655361", "    12221", "     111"],
    "core": ["   111 111", "  144717441", " 14777677741", " 14746564741", " 14767776741", "  146776741",
             "   1455741", "    14341", "     121", "      1"],
    "thermal": ["     111", "   1144411", "  145555641", " 1467777641", " 1466666641",
                " 1322222231", " 1377777731", " 1344444431", "   1122211"],
    "dimensional": ["     111", "    16761", "  116747611", " 17733333771", " 1432   2341", " 153     351",
                    " 153     351", " 1433   3341", "  135333531", "   1344431", "    11111"],
    "insignia": ["  211  112", "  17511751", " 1575775751", "  15577551", "  11777711", " 1577777751",
                 "  11777711", "    1751", "    1441", "     11"],
}

HINTS = {
    "tool.area": ("Modo 3×3", "3×3 mode"),
    "tool.single": ("Modo de mineração individual", "Single-block mode"),
    "tool.controls": (
        "Agache e clique com o botão direito para alternar. No modo 3×3, clique no bloco para escavar com FE.",
        "Sneak and right-click to toggle. In 3×3 mode, right-click a block to excavate using FE.",
    ),
    "tool.no_charge": ("Carga insuficiente.", "Insufficient charge."),
    "charge": ("%s / %s FE", "%s / %s FE"),
    "armor.abyssal": (
        "Capacete prolonga o fôlego. Peitoral melhora a mineração submersa. Grevas e botas ajudam a nadar.",
        "Helmet extends breath. Chestplate improves submerged mining. Leggings and boots help swimming.",
    ),
    "armor.lunar": ("Com Ad Astra, abasteça o peitoral no Oxygen Loader e use o conjunto completo.",
                   "With Ad Astra, refill the chestplate at the Oxygen Loader and wear a complete suit."),
    "armor.interplanetary": ("Peitoral reduz o tempo em chamas. Botas amortecem quedas curtas.",
                             "Chestplate reduces burn duration. Boots cushion short falls."),
    "armor.astral": ("As botas aprimoram a velocidade de movimento em terra.", "Boots increase movement speed on land."),
    "armor.ascension": ("O conjunto oferece alta defesa. As botas aprimoram a velocidade.",
                        "The suit offers high defense. The boots increase movement speed."),
    "sword.astral": ("Causa dano extra a criaturas do End.", "Deals extra damage to End creatures."),
    "sword.ascension": ("Lâmina de alto dano para qualquer classe de inimigo.", "High-damage blade for any enemy type."),
    "accessory.wear": ("Equipe no Curios ou na mão secundária. Efeitos iguais não acumulam.",
                       "Equip in Curios or the off hand. Identical effects do not stack."),
    "accessory.energy_ring": ("Armazena FE e transfere até 1.024 FE/s à ferramenta Ascension na mão principal.",
                              "Stores FE and transfers up to 1,024 FE/s to the held Ascension tool."),
    "accessory.orbital_amulet": ("Aumenta em dois blocos a distância de queda segura.",
                                  "Increases safe fall distance by two blocks."),
    "accessory.magnetizer": ("Agache e clique para ligar. Recolhe itens visíveis a até quatro blocos.",
                             "Sneak and click to toggle. Picks up visible items up to four blocks away."),
    "accessory.vital_core": ("Concede dois corações de vida máxima.", "Grants two hearts of maximum health."),
    "accessory.thermal_stabilizer": ("Reduz em 25% o tempo em chamas e o dano de congelamento.",
                                     "Reduces burn duration and freezing damage by 25%."),
    "accessory.dimensional_ring": ("Em mãos, agache e clique para avançar até 4 blocos. 8.000 FE por uso. Recarga de 20 s.",
                                   "Hold, sneak and click to step up to 4 blocks. 8,000 FE per use. 20 s cooldown."),
    "magnet.enabled": ("Coleta ligada", "Collection enabled"),
    "magnet.disabled": ("Coleta desligada", "Collection disabled"),
    "dash.unavailable": ("O salto exige chão livre à frente, 8.000 FE e recarga completa.",
                         "The step requires clear ground ahead, 8,000 FE and a full cooldown."),
}


def write(out, name, data):
    path = out / (name + ".json")
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def ref(name):
    return name if ":" in name else f"{NS}:{name}"


def ingredient(name):
    return {"tag": name[1:]} if name.startswith("#") else {"item": ref(name)}


def shaped(out, item, rows, inputs):
    letters = set("".join(rows).replace(" ", ""))
    write(out, f"data/{NS}/recipe/{item}", {
        "type": "minecraft:crafting_shaped",
        "pattern": rows,
        "key": {symbol: ingredient(inputs[symbol]) for symbol in sorted(letters)},
        "result": {"id": ref(item), "count": 1},
    })


def tag(out, namespace, kind, name, contents):
    write(out, f"data/{namespace}/tags/{kind}/{name}", {"replace": False, "values": contents})


def pattern_pic(rows, palette, part=None, theme=0):
    image = [[None] * 16 for _ in range(16)]
    used = {(x, y) for y, line in enumerate(rows) for x, char in enumerate(line) if char != " "}
    shift_x = (16 - max(map(len, rows))) // 2
    shift_y = (16 - len(rows)) // 2
    for x, y in used:
        char = rows[y][x]
        if part:
            top = (x, y - 1) not in used
            bottom = (x, y + 1) not in used
            left = (x - 1, y) not in used
            right = (x + 1, y) not in used
            slot = 6 if top else 2 if bottom else 3 if right else 5 if left else 4 + (x // 3 + y // 2) % 2
            if not any((top, bottom, left, right)):
                chest_mark = part == "chestplate" and abs(x - 7.5) + abs(y - 4) < 3
                helmet_mark = part == "helmet" and y in (3, 4) and 3 <= x <= 12
                limb_mark = part in ("leggings", "boots") and (x + theme * y) % (4 + theme % 2) == 0
                if chest_mark or helmet_mark or limb_mark:
                    slot = 7 if (x + y) % 5 != 0 else 6
        else:
            slot = int(char)
        image[y + shift_y][x + shift_x] = palette[slot]
    return image


def ramp(base, accent):
    color = rgb(base)
    return [None, tint(color, .22), tint(color, .42), tint(color, .63),
            tint(color, .86), color, tint(color, 1.32), rgb(accent)]


def diagonal(image, start, end, outer, inner):
    # Integer line with square 1 px outline and a shaded underside.
    ax, ay = start
    bx, by = end
    steps = max(abs(bx - ax), abs(by - ay))
    for step in range(steps + 1):
        x = round(ax + (bx - ax) * step / steps)
        y = round(ay + (by - ay) * step / steps)
        for i, j in ((-1, 0), (0, -1), (1, 0), (0, 1)):
            if 0 <= x + i < 16 and 0 <= y + j < 16:
                image[y + j][x + i] = outer
    for step in range(steps + 1):
        x = round(ax + (bx - ax) * step / steps)
        y = round(ay + (by - ay) * step / steps)
        image[y][x] = inner


HEADS = {
    "pickaxe": (5, 1, ["  122221", " 166666541", " 144334441", " 11  13541", "      1341", "       121", "        1"]),
    "salvage": (5, 0, ["   1171", "  1667641", " 145444341", " 11  13431", "      1341", "      1351", "       71"]),
    "axe": (5, 0, ["     1121", "     16751", "     16651", "   1166541", "  13665411", " 13554111", " 13431", "  111"]),
    "hoe": (4, 2, [" 122222221", "1666666651", "1444444441", "11  43441", "     1431", "      11"]),
    "shovel": (7, 0, ["    111", "   16751", "  1676551", " 14666541", " 1455441", "  14331", "   121"]),
    "drill": (4, 0, ["         71", "        761", "       7641", "     117441", "   1466511", "  1765361",
                   " 163367541", "1443765441", "146655431", " 1344311", "  1111"]),
    "excavator": (4, 1, ["     1   1", "     71  71", "     471 71", "    1466661", "  11665551",
                       " 146754441", " 143775431", " 13212221", "  111111"]),
    "multitool": (4, 0, ["   111  171", "  16551 761", " 1455566441", " 1346667741",
                        "  116776541", " 146677541", " 13554411", "  13231", "   111"]),
    "final_multitool": (4, 0, ["   117  117", "  16771 771", " 1776566741", " 1566677751",
                              "  117777751", " 176777651", " 15665411", "  15531", "   111"]),
}


def tool_sprite(shape, palette, variant):
    image = [[None] * 16 for _ in range(16)]
    handle = rgb("486067") if variant > 1 else rgb("705744")
    if "sword" in shape:
        diagonal(image, (2, 13), (6, 9), palette[1], handle)
        diagonal(image, (6, 9), (13, 2), palette[1], palette[6])
        for x, y in ((11, 2), (10, 3), (9, 4), (8, 5), (7, 6), (6, 7), (5, 8)):
            image[y][x] = palette[7 if variant >= 4 else 5]
        diagonal(image, (3, 7), (8, 12), palette[1], palette[7 if variant >= 4 else 3])
        image[13][2] = palette[7]
        if shape == "final_sword":
            for x, y in ((12, 4), (13, 3), (12, 1), (14, 0), (15, 2), (7, 5), (9, 2)):
                image[y][x] = palette[6 if (x + y) % 2 else 7]
        return image
    diagonal(image, (2, 13), (9, 6), palette[1], handle)
    for x, y in ((2, 13), (4, 11), (6, 9)):
        image[y][x] = palette[3 if variant < 3 else 6]
    start_x, start_y, rows = HEADS[shape]
    for y, line in enumerate(rows, start_y):
        for x, char in enumerate(line, start_x):
            if char != " ":
                image[y][x] = palette[int(char)]
    return image


def worn_texture(palette, theme, inner):
    image = [[None] * 64 for _ in range(32)]

    def panel(x0, y0, width, height, region, face):
        for y in range(height):
            for x in range(width):
                if region == "boots" and y < height - 4:
                    continue
                if region == "waist" and y < height - 4:
                    continue
                if region == "head" and face == "front" and 2 <= x < width - 2 and y in range(3, 6):
                    # The transparent slit keeps vanilla skin visible behind the helmet frame.
                    continue
                if region == "arm" and y >= height - 2:
                    continue
                border = min(x, y, width - x - 1, height - y - 1)
                if border == 0:
                    shade = 2 if face in ("back", "right") else 3
                else:
                    shade = 4 + ((x // 2 + y // 3 + theme) % 3)
                if face in ("front", "left", "right"):
                    if ((theme in (1, 4) and x in (1, width - 2) and y % 4 in (0, 1))
                        or (theme in (0, 3) and (x + y) % 5 == 0 and y in (2, 3, height - 3))
                        or (theme in (2, 5) and y == height // 2 and x not in (0, width - 1))):
                        shade = 7
                    if region == "torso" and face == "front" and abs(x - 3.5) + abs(y - 4.5) <= (2 + theme % 2):
                        shade = 7 if y in (4, 5) else 3
                image[y0 + y][x0 + x] = palette[shade]

    def cube(u, v, width, height, depth, region, omit_lids=False):
        if not omit_lids:
            panel(u + depth, v, width, depth, "lid", "top")
            panel(u + depth + width, v, width, depth, "lid", "bottom")
        panel(u, v + depth, depth, height, region, "right")
        panel(u + depth, v + depth, width, height, region, "front")
        panel(u + depth + width, v + depth, depth, height, region, "left")
        panel(u + depth * 2 + width, v + depth, width, height, region, "back")

    if inner:
        cube(16, 16, 8, 12, 4, "waist", omit_lids=True)
        cube(0, 16, 4, 12, 4, "legs")
    else:
        cube(0, 0, 8, 8, 8, "head")
        cube(16, 16, 8, 12, 4, "torso")
        cube(40, 16, 4, 12, 4, "arm")
        cube(0, 16, 4, 12, 4, "boots", omit_lids=True)
        panel(8, 16, 4, 4, "lid", "bottom")
    return image


def silent_gear(out, name, material, base, attack, speed, durability):
    write(out, f"data/{NS}/silentgear_materials/{name}", {
        "type": "silentgear:simple",
        "parent": "silentgear:empty",
        "crafting": {
            "can_salvage": False,
            "categories": ["metal", "endgame"],
            "gear_type_blacklist": [],
            "ingredient": {"item": ref(material)},
            "part_substitutes": {},
        },
        "display": {
            "color": f"#FF{base.upper()}",
            "main_texture_type": "HIGH_CONTRAST",
            "name": {"translate": f"item.{NS}.{material}"},
            "name_prefix": {"translate": f"item.{NS}.{material}"},
        },
        "properties": {
            "silentgear:main": {
                "durability": durability,
                "armor_durability": 35,
                "armor": 18,
                "armor/boots": 3,
                "armor/helmet": 3,
                "armor/leggings": 5,
                "armor/chestplate": 7,
                "armor_toughness": 2.5,
                "attack_damage": attack,
                "enchantment_value": 14,
                "harvest_speed": speed,
                "harvest_tier": {
                    "incorrect_blocks_for_tool": "minecraft:incorrect_for_netherite_tool",
                    "level_hint": "4",
                    "name": "netherite",
                },
                "rarity": 60,
                "repair_value": 0.12,
            },
        },
    })


def generate(out: Path, lang: dict):
    gallery = []

    def localize(key, pt, en):
        lang["pt_br"][key], lang["en_us"][key] = pt, en

    def asset(name, pt, en, sprite, tool=False):
        asset_path = f"assets/{NS}"
        png(out / f"{asset_path}/textures/item/{name}.png", sprite)
        write(out, f"{asset_path}/models/item/{name}", {
            "parent": "minecraft:item/handheld" if tool else "minecraft:item/generated",
            "textures": {"layer0": ref(f"item/{name}")},
        })
        localize(f"item.{NS}.{name}", pt, en)
        gallery.append(sprite)

    for key, texts in HINTS.items():
        localize(f"gear.{NS}.{key}", *texts)

    for name, pt, en, suit, shape in TOOLS:
        _, _, alloy, base, accent, theme = SUITS[suit]
        asset(name, pt, en, tool_sprite(shape, ramp(base, accent), theme), tool=True)
        materials = {"L": alloy, "R": "minecraft:stick", "P": "precision_rotor",
                     "C": "thermal_cell", "E": "minecraft:copper_ingot", "I": "ascension_insignia"}
        if shape == "salvage":
            materials["P"] = "minecraft:prismarine_shard"
        if suit == "astral":
            materials["C"] = "quantum_alloy"
        if shape == "final_sword":
            materials["C"] = "astral_alloy"
        shaped(out, name, TOOL_PATTERNS[shape], materials)

    for suit, (pt_suffix, en_prefix, alloy, base, accent, theme) in SUITS.items():
        palette = ramp(base, accent)
        for part, (pt, en, rows) in ARMOR.items():
            name = f"{suit}_{part}"
            suffix = pt_suffix
            if part in ("leggings", "boots"):
                suffix = {"abissal": "abissais", "lunar": "lunares", "interplanetário": "interplanetárias",
                          "astral": "astrais"}.get(pt_suffix, pt_suffix)
            asset(name, f"{pt} {suffix}", f"{en_prefix} {en}", pattern_pic(ARMOR_SILHOUETTES[part], palette, part, theme))
            if suit == "ascension":
                layout = {
                    "helmet": ["LIL", "LCL"], "chestplate": ["L L", "ICL", " L "],
                    "leggings": ["LIL", "LCL", "L L"], "boots": ["LIL", "R R"],
                }[part]
                shaped(out, name, layout, {"L": alloy, "R": "minecraft:phantom_membrane",
                                         "C": "astral_alloy", "I": "ascension_insignia"})
            else:
                shaped(out, name, rows, {"L": alloy, "R": "minecraft:leather",
                                         "C": "minecraft:prismarine_shard" if suit == "abyssal" else "minecraft:copper_ingot"})
        for layer in (1, 2):
            png(out / f"assets/{NS}/textures/models/armor/{suit}_layer_{layer}.png",
                worn_texture(palette, theme, layer == 2))

    for name, pt, en, base, accent, shape, rows, materials in ACCESSORIES:
        asset(name, pt, en, pattern_pic(ACCESSORY_PIXELS[shape], ramp(base, accent)))
        shaped(out, name, rows, materials)
    write(out, f"data/{NS}/recipe/vital_core_from_ancestral_shard", {
        "type": "minecraft:crafting_shaped",
        "pattern": ["LPL", "PEP", "LPL"],
        "key": {"L": ingredient("abyssal_alloy"), "P": ingredient("minecraft:gold_nugget"),
                "E": ingredient("ancestral_shard")},
        "result": {"id": ref("vital_core"), "count": 1},
    })
    asset("ascension_insignia", "Insígnia da Ascensão", "Ascension Insignia",
          pattern_pic(ACCESSORY_PIXELS["insignia"], ramp("dbb751", "fff5c3")))
    write(out, f"data/{NS}/recipe/ascension_insignia", {
        "type": "minecraft:crafting_shapeless",
        "ingredients": [ingredient("ascension_star")],
        "result": {"id": ref("ascension_insignia"), "count": 8},
    })

    for slot, names in {"ring": ("energy_ring", "dimensional_ring"), "necklace": ("orbital_amulet",),
                        "charm": ("vital_core", "thermal_stabilizer", "magnetizer")}.items():
        tag(out, "curios", "item", slot, list(map(ref, names)))
    write(out, f"data/{NS}/curios/entities/ascension_accessories", {"entities": ["minecraft:player"],
                                                                 "slots": ["ring", "necklace", "charm"]})
    tag(out, "ad_astra", "item", "space_suit_items", [ref("lunar_" + slot) for slot in ARMOR])
    tag(out, "minecraft", "item", "freeze_immune_wearables", [ref("lunar_" + slot) for slot in ARMOR])
    tag(out, NS, "block", "mineable/multitool", ["#minecraft:mineable/pickaxe", "#minecraft:mineable/shovel", "#minecraft:mineable/axe"])
    tag(out, NS, "block", "area_exclusions", [
        "#minecraft:doors", "#minecraft:beds", "#minecraft:rails", "minecraft:spawner", "minecraft:trial_spawner", "minecraft:vault",
    ])
    tag(out, NS, "item", "magnetizer_excluded", [ref(name + "_sample") for name in (
        "ascendium", "abyssium", "lunarium", "solarite", "cryonite", "voidium", "astralium", "ascension",
    )] + [ref("ascension_star")])
    tag(out, NS, "entity_type", "void_origin", ["minecraft:enderman", "minecraft:endermite", "minecraft:shulker", "minecraft:ender_dragon"])

    tools = [ref(name) for name, *_ in TOOLS]
    powered = [ref(name) for name, _, _, _, shape in TOOLS if shape in ("drill", "excavator", "multitool", "final_multitool")]
    tag(out, "ftbultimine", "item", "excluded_tools", powered)
    tag(out, "minecraft", "item", "swords", [ref(name) for name, _, _, _, shape in TOOLS if "sword" in shape])
    tag(out, "minecraft", "item", "pickaxes", [ref(name) for name, _, _, _, shape in TOOLS
        if shape in ("pickaxe", "salvage", "drill", "multitool", "final_multitool")])
    tag(out, "minecraft", "item", "shovels", [ref(name) for name, _, _, _, shape in TOOLS if shape in ("shovel", "excavator")])
    tag(out, "minecraft", "item", "axes", [ref("ascendium_axe")])
    tag(out, "minecraft", "item", "hoes", [ref("ascendium_hoe")])
    for part, vanilla in {"helmet": "head_armor", "chestplate": "chest_armor", "leggings": "leg_armor", "boots": "foot_armor"}.items():
        tag(out, "minecraft", "item", vanilla, [ref(f"{suit}_{part}") for suit in SUITS])
    armor = [ref(f"{suit}_{part}") for suit in SUITS for part in ARMOR]
    tag(out, "minecraft", "item", "trimmable_armor", armor)
    # Powered tools handle their own area limits. A data map contributes only our four entries.
    write(out, "data/apotheosis/data_maps/item/loot_category_overrides",
          {"replace": False, "values": {name: "apotheosis:none" for name in powered}})
    tag(out, "apotheosis", "item", "cannot_be_duplicated", [*tools, *armor, ref("ascension_insignia"), *(ref(row[0]) for row in ACCESSORIES)])
    silent_gear(out, "ascendium", "ascendium_alloy", SUITS["ascendium"][3], 4.0, 9.0, 2180)
    silent_gear(out, "astral", "astral_alloy", SUITS["astral"][3], 6.0, 12.5, 2850)
    return gallery
