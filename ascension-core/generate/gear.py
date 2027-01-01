"""Recipes, optional integrations and equipment asset assembly."""

import json
from pathlib import Path

import accessory_models
import gear_art
import device_models
import star_models
import tool_models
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

# Family adjectives, representative alloy and Silent Gear swatch.
SUITS = {
    "ascendium": ("de Ascêndio", "Ascendium", "ascendium_alloy", "54d4bc"),
    "abyssal": ("abissal", "Abyssal", "abyssal_alloy", "286eb2"),
    "lunar": ("lunar", "Lunar", "lunasteel", "b2b0d6"),
    "solar": ("solar", "Solar", "solar_alloy", "c88742"),
    "cryogenic": ("criogênico", "Cryogenic", "cryogenic_alloy", "67d0de"),
    "void": ("do Vazio", "Void", "void_alloy", "8e5cba"),
    "astral": ("astral", "Astral", "astral_alloy", "655fcc"),
    "ascension": ("da Ascensão", "Ascension", "ascension_alloy", "dbc17d"),
    "interplanetary": ("interplanetário", "Interplanetary", "interplanetary_alloy", "d38e4f"),
}
CLASSIC_FAMILIES = tuple(suit for suit in SUITS if suit != "interplanetary")
CLASSIC_TOOLS = {
    "pickaxe": ("Picareta", "Pickaxe", True),
    "axe": ("Machado", "Axe", False),
    "sword": ("Espada", "Sword", True),
    "shovel": ("Pá", "Shovel", True),
    "hoe": ("Enxada", "Hoe", True),
}
FINAL_LAYOUTS = {
    "pickaxe": ["LLL", " R ", " I "],
    "axe": ["LL ", "LR ", " I "],
    "shovel": [" L ", " R ", " I "],
    "hoe": ["LL ", " R ", " I "],
}
EXISTING_VARIANTS = {
    ("abyssal", "pickaxe"): ("abyssal_salvage_pick", "Picareta de resgate abissal", "Abyssal Salvage Pick", "salvage"),
    ("astral", "sword"): ("astral_sword", "Espada de ressonância astral", "Astral Resonance Sword", "sword"),
    ("ascension", "sword"): ("ascension_sword", "Lâmina da Ascensão", "Ascension Blade", "final_sword"),
}


def suit_suffix(suit, *, feminine=False, plural=False):
    singular = SUITS[suit][0]
    if feminine and suit in {"cryogenic", "interplanetary"}:
        singular = singular[:-1] + "a"
    if plural and suit in {"cryogenic", "interplanetary"}:
        return singular + "s"
    if plural and singular.endswith("al"):
        return singular[:-2] + "ais"
    if plural and singular.endswith("ar"):
        return singular + "es"
    return singular


def classic_tools():
    for suit in CLASSIC_FAMILIES:
        for tool, (pt, en, feminine) in CLASSIC_TOOLS.items():
            name, pt_name, en_name, shape = EXISTING_VARIANTS.get((suit, tool), (
                f"{suit}_{tool}", f"{pt} {suit_suffix(suit, feminine=feminine)}", f"{SUITS[suit][1]} {en}", tool,
            ))
            yield name, pt_name, en_name, suit, shape


SPECIAL_TOOLS = (
    ("interplanetary_drill", "Broca interplanetária", "Interplanetary Drill", "interplanetary", "drill"),
    ("interplanetary_excavator", "Escavadeira interplanetária", "Interplanetary Excavator", "interplanetary", "excavator"),
    ("astral_multitool", "Multiferramenta astral", "Astral Multitool", "astral", "multitool"),
    ("ascension_multitool", "Multiferramenta da Ascensão", "Ascension Multitool", "ascension", "final_multitool"),
)
TOOLS = (*classic_tools(), *SPECIAL_TOOLS)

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
        "Agache e clique com o botão direito para alternar. No modo de área, clique no bloco para escavar com FE.",
        "Sneak and right-click to toggle. In area mode, right-click a block to excavate using FE.",
    ),
    "tool.no_charge": ("Carga insuficiente.", "Insufficient charge."),
    "tool.cost": ("Modo de área: %s FE por bloco.", "Area mode: %s FE per block."),
    "charge": ("%s / %s FE", "%s / %s FE"),
    "armor.ascendium.chestplate": ("Melhora a mineração com ferramenta adequada.",
                                  "Improves mining with the correct tool."),
    "armor.abyssal.helmet": ("Prolonga o fôlego durante o mergulho.", "Extends breath while diving."),
    "armor.abyssal.chestplate": ("Melhora a mineração submersa.", "Improves submerged mining."),
    "armor.abyssal.leggings": ("Facilita o deslocamento na água.", "Improves movement in water."),
    "armor.abyssal.boots": ("Facilita o deslocamento na água.", "Improves movement in water."),
    "armor.lunar.boots": ("Amplia a queda segura em dois blocos.", "Extends safe falls by two blocks."),
    "armor.lunar.oxygen": (
        "Tanque de 2.400 mB. O conjunto completo usa oxigênio no vácuo. Reabasteça no Oxygen Loader.",
        "2,400 mB tank. A full space suit uses oxygen in a vacuum. Refill at an Oxygen Loader.",
    ),
    "armor.solar.chestplate": ("Reduz dano de fogo em 20% e o tempo em chamas em 25%.",
                               "Reduces fire damage by 20% and burn time by 25%."),
    "armor.solar.planetary": ("O conjunto completo protege do calor planetário do Ad Astra. Use uma fonte de oxigênio.",
                              "The full set protects against Ad Astra's planetary heat. Supply oxygen separately."),
    "armor.cryogenic.chestplate": ("Impede o acúmulo de congelamento na neve fofa.",
                                   "Prevents freezing from building up in powder snow."),
    "armor.cryogenic.boots": ("Permite caminhar sobre neve fofa e impede o congelamento nela.",
                              "Lets you walk on powder snow and prevents freezing in it."),
    "armor.cryogenic.planetary": ("O conjunto completo protege do frio planetário do Ad Astra. Use uma fonte de oxigênio.",
                                  "The full set protects against Ad Astra's planetary cold. Supply oxygen separately."),
    "armor.void.leggings": ("Acelera o passo agachado.", "Improves sneaking speed."),
    "armor.void.boots": ("Reduz a lentidão causada pelo terreno.", "Reduces slowdown from terrain."),
    "armor.interplanetary.chestplate": ("Reduz em 15% o tempo em chamas e o dano de congelamento.",
                                         "Reduces burn time and freeze damage by 15%."),
    "armor.interplanetary.boots": ("Amplia a queda segura em um bloco.", "Extends safe falls by one block."),
    "armor.astral.boots": ("Acrescenta 10% da velocidade base terrestre.", "Adds 10% of base land speed."),
    "armor.ascension.chestplate": ("Melhora a mineração com ferramenta adequada.", "Improves mining with the correct tool."),
    "armor.ascension.boots": ("Amplia a queda segura em um bloco.", "Extends safe falls by one block."),
    "classic.ascendium": ("Ferramenta adequada ganha 25% de velocidade em ardósia e rocha das profundezas.",
                          "Gain 25% mining speed on deepslate and deep rock with the correct tool."),
    "classic.abyssal": ("Melhora a velocidade de mineração submersa quando empunhada na mão principal.",
                        "Increases submerged mining speed while held in the main hand."),
    "classic.lunar": ("Alta durabilidade para expedições longas.",
                      "High durability for long expeditions."),
    "classic.solar": ("Ferramenta adequada ganha 25% de velocidade em basalto, obsidiana e pedra do Nether.",
                      "Gain 25% mining speed on basalt, obsidian and Nether rock with the correct tool."),
    "classic.cryogenic": ("Ferramenta adequada ganha 40% de velocidade em gelo e blocos de neve.",
                          "Gain 40% mining speed on ice and snow blocks with the correct tool."),
    "classic.void": ("Amplia em meio bloco o alcance de interação com blocos.",
                     "Adds half a block of block interaction range."),
    "classic.astral": ("Ferramenta de precisão compatível com recarga FE.",
                       "Precision tool compatible with FE charging."),
    "classic.ascension": ("Ferramenta de alto rendimento compatível com recarga FE.",
                          "High-performance tool compatible with FE charging."),
    "blade.ascendium": ("Lâmina robusta para proteger operações de mineração.",
                        "Sturdy blade for protecting mining operations."),
    "blade.abyssal": ("Causa 2 de dano extra quando o atacante está submerso.",
                      "Deals 2 extra damage when the attacker is submerged."),
    "blade.lunar": ("Alta durabilidade para expedições longas.",
                    "High durability for long expeditions."),
    "blade.solar": ("Causa 2 de dano extra a alvos que já estão em chamas.",
                    "Deals 2 extra damage to targets that are already on fire."),
    "blade.cryogenic": ("Aplica Lentidão I por 2,5 s em criaturas comuns suscetíveis. Pausa de 6 s.",
                        "Slows susceptible ordinary mobs for 2.5 s. 6 s cooldown."),
    "blade.void": ("Amplia em um quarto de bloco o alcance de interação com criaturas.",
                   "Adds a quarter block of entity interaction range."),
    "blade.astral": ("Causa 3 de dano extra a endermans, endermites, shulkers e ao dragão.",
                     "Deals 3 extra damage to endermen, endermites, shulkers and the dragon."),
    "blade.ascension": ("Lâmina de alto dano com reserva para módulos.",
                        "High-damage blade with energy storage for modules."),
    "service.astral": ("Segure e agache para restaurar 1 ponto/s. Custa 256 FE por ponto.",
                       "Hold and sneak to restore 1 durability/s. Costs 256 FE per point."),
    "service.ascension": ("Segure e agache para restaurar 2 pontos/s. Custa 480 FE por ponto.",
                         "Hold and sneak to restore 2 durability/s. Costs 480 FE per point."),
    "field.astral": ("Absorve 20% de uma explosão até 4 de dano. 400 FE por ponto, pausa de 2 s.",
                     "Absorbs 20% of explosion damage up to 4. 400 FE per point, 2 s cooldown."),
    "field.ascension": ("Absorve 20% de fogo, gelo ou explosão até 4 de dano. 800 FE por ponto, pausa de 3 s.",
                        "Absorbs 20% of fire, freeze or explosion damage up to 4. 800 FE per point, 3 s cooldown."),
    "accessory.wear": ("Equipe no Curios ou na mão secundária. Efeitos iguais não acumulam.",
                       "Equip in Curios or the off hand. Identical effects do not stack."),
    "accessory.energy_ring": ("Armazena FE e transfere até 1.024 FE/s ao equipamento compatível na mão principal.",
                              "Stores FE and transfers up to 1,024 FE/s to compatible equipment in the main hand."),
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


def unlocks(out, family, recipe_ids, materials):
    write(out, f"data/{NS}/advancement/recipes/equipment/{family}", {
        "parent": "minecraft:recipes/root",
        "criteria": {
            "materials": {
                "trigger": "minecraft:inventory_changed",
                "conditions": {"items": [{"items": ref(item)} for item in materials]},
            },
        },
        "requirements": [["materials"]],
        "rewards": {"recipes": list(map(ref, recipe_ids))},
    })


def pattern_pic(rows, palette):
    image = [[None] * 16 for _ in range(16)]
    shift_x = (16 - max(map(len, rows))) // 2
    shift_y = (16 - len(rows)) // 2
    for y, row in enumerate(rows, shift_y):
        for x, char in enumerate(row, shift_x):
            if char != " ":
                image[y][x] = palette[int(char)]
    return image


def ramp(base, accent):
    color = rgb(base)
    return [None, tint(color, .22), tint(color, .42), tint(color, .63),
            tint(color, .86), color, tint(color, 1.32), rgb(accent)]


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


def suit_display(slot):
    def pose(rotation,scale,y=0):
        return dict(rotation=rotation,translation=[0,y,0],scale=[scale]*3)
    display=dict(gui=pose([18,-24,0],.84 if slot=='helmet' else .96),
                 ground=pose([0,0,0],.48,3),fixed=pose([0,180,0],.91))
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand]=pose([0,-38,0],.51,2)
        display['thirdperson_'+hand]=pose([0,-90,0],.46,2)
    return display


def generate(out: Path, lang: dict):
    gallery = []

    def localize(key, pt, en):
        lang["pt_br"][key], lang["en_us"][key] = pt, en

    def asset(name, pt, en, sprite, tool=None, family=None):
        asset_path = f"assets/{NS}"
        png(out / f"{asset_path}/textures/item/{name}.png", sprite)
        model = {
            "parent": "minecraft:item/handheld" if tool else "minecraft:item/generated",
            "textures": {"layer0": ref(f"item/{name}")},
        }
        if tool in ARMOR:
            # SuitItems bakes the character mesh onto this sprite at resource load.
            layer = 2 if tool == 'leggings' else 1
            model = dict(textures=dict(particle=ref(f"item/suit/{family}_layer_{layer}")),
                         display=suit_display(tool))
        elif name in device_models.POWERED:
            model = device_models.create(name, out, write)
        elif name in star_models.MODELS:
            model = star_models.create(name, out)
        elif name in accessory_models.JEWELS:
            model = accessory_models.create(name, out, write)
        elif tool in CLASSIC_TOOLS or tool in ('salvage', 'final_sword'):
            model = tool_models.create(family, tool)
        write(out, f"{asset_path}/models/item/{name}", model)
        localize(f"item.{NS}.{name}", pt, en)
        gallery.append(sprite)

    for key, texts in HINTS.items():
        localize(f"gear.{NS}.{key}", *texts)

    for family in CLASSIC_FAMILIES:
        tool_models.stock(out, family)
    for name, pt, en, suit, shape in TOOLS:
        alloy = SUITS[suit][2]
        asset(name, pt, en, gear_art.tool_sprite(suit, shape), tool=shape, family=suit)
        materials = {"L": alloy, "R": "minecraft:stick", "P": "precision_rotor",
                     "C": "thermal_cell", "E": "minecraft:copper_ingot", "I": "ascension_insignia"}
        if shape == "salvage":
            materials["P"] = "minecraft:prismarine_shard"
        if suit == "astral":
            materials["C"] = "quantum_alloy"
        if shape == "final_sword":
            materials["C"] = "astral_alloy"
        rows = FINAL_LAYOUTS[shape] if suit == "ascension" and shape in FINAL_LAYOUTS else TOOL_PATTERNS[shape]
        shaped(out, name, rows, materials)

    for suit, (_, en_prefix, alloy, _) in SUITS.items():
        for part, (pt, en, rows) in ARMOR.items():
            name = f"{suit}_{part}"
            plural = part in ("leggings", "boots")
            suffix = suit_suffix(suit, feminine=plural, plural=plural)
            asset(name, f"{pt} {suffix}", f"{en_prefix} {en}", gear_art.armor_sprite(suit, part), tool=part, family=suit)
            if suit == "ascension":
                layout = {
                    "helmet": ["LIL", "LCL"], "chestplate": ["L L", "ICL", " L "],
                    "leggings": ["LIL", "LCL", "L L"], "boots": ["LIL", "R R"],
                }[part]
                shaped(out, name, layout, {"L": alloy, "R": "minecraft:phantom_membrane",
                                         "C": "astral_alloy", "I": "ascension_insignia"})
            else:
                inserts = {
                    "abyssal": "minecraft:prismarine_shard",
                    "cryogenic": "minecraft:packed_ice",
                    "void": "minecraft:chorus_fruit",
                    "astral": "minecraft:amethyst_shard",
                }
                insert = inserts.get(suit, "minecraft:copper_ingot")
                shaped(out, name, rows, {"L": alloy, "R": "minecraft:leather", "C": insert})
        for layer in (1, 2):
            texture=gear_art.worn_texture(suit, layer == 2)
            for folder in ('models/armor','item/suit'):
                png(out / f"assets/{NS}/textures/{folder}/{suit}_layer_{layer}.png",texture)
        recipes = [name for name, _, _, family, _ in TOOLS if family == suit] + [f"{suit}_{part}" for part in ARMOR]
        unlocks(out, suit, recipes, [alloy, "ascension_insignia"] if suit == "ascension" else [alloy])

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
    tag(out, "ad_astra", "item", "heat_resistant_armor", [ref("solar_" + slot) for slot in ARMOR])
    tag(out, "ad_astra", "item", "freeze_resistant_armor", [ref("cryogenic_" + slot) for slot in ARMOR])
    tag(out, "minecraft", "item", "freeze_immune_wearables",
        [ref("cryogenic_chestplate"), ref("cryogenic_boots")])
    tag(out, NS, "block", "tools/deep_stone", [
        "#c:ores_in_ground/deepslate", "minecraft:deepslate", "minecraft:cobbled_deepslate", "minecraft:tuff",
        ref("ascendium_ore"), ref("abyssium_ore"),
    ])
    tag(out, NS, "block", "tools/hot_rock", [
        "#c:ores_in_ground/netherrack", "minecraft:netherrack", "minecraft:basalt", "minecraft:smooth_basalt",
        "minecraft:polished_basalt", "minecraft:blackstone", "minecraft:magma_block", "minecraft:obsidian",
        "minecraft:crying_obsidian", ref("solarite_ore"),
    ])
    tag(out, NS, "block", "tools/ice", [
        "#minecraft:ice", "minecraft:snow", "minecraft:snow_block", ref("cryonite_ore"),
    ])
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
    tag(out, "minecraft", "item", "axes", [ref(name) for name, _, _, _, shape in TOOLS if shape == "axe"])
    tag(out, "minecraft", "item", "hoes", [ref(name) for name, _, _, _, shape in TOOLS if shape == "hoe"])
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
    # The bench shows the item's own baked model. Its lowest Z becomes the
    # underside when laid flat. SuitItems measures the baked armour at reload.
    bench=[]
    for name in [n for n,*_ in TOOLS]+[f'{s}_{slot}' for s in SUITS for slot in ARMOR]:
        source=out/f'assets/{NS}/models'
        model=json.loads((source/f'item/{name}.json').read_text())
        for area in range(1+len(model.get('overrides',[]))):
            if area:
                path=model['overrides'][0]['model'].split(':')[1]
                model=json.loads((source/(path+'.json')).read_text())
            bottom=min((box['from'][2] for box in model.get('elements',[])),default=8)
            bench.append(dict(id=name,area=bool(area),depth=8-bottom))
    write(out,'ascensioncore/bench_items',bench)
    return gallery
