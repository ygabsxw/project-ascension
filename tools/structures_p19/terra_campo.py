"""Posto de topografia: primeiro contato com as equipes de campo, Eras I e II."""
import random

from structures_p19.base import *
from structures_p12.interiors import Room, bed

BIOMES = ["minecraft:plains", "minecraft:forest", "minecraft:birch_forest", "minecraft:meadow",
          "regions_unexplored:deciduous_forest", "biomesoplenty:woodland", "bloomingnature:aspen_forest"]
LOOT = {"p19_survey_camp": table((3, [("bread", 4), ("torch", 4), ("string", 2), ("paper", 3), "compass"]),
                                 (1, [("farmersdelight:canvas", 3), ("create:andesite_alloy", 2), "map"]))}


def tent(c, x, y, z, length, cloth, stripe, rng):
    """Barraca de lona em A, aberta ao sul, com estrutura de madeira aparente."""
    for i in range(length):
        for d, h in ((3, 0), (2, 1), (1, 2)):
            for sx, face in ((-d, "east"), (d, "west")):
                k.put(c, x + sx, y + h, z + i, stripe if i in (0, length - 1) else cloth)
        k.put(c, x, y + 3, z + i, S("minecraft:stripped_spruce_log", axis="z"))
        k.fill(c, x - 1, y, z + i, x + 1, y + 1, z + i, AIR)
        for a in (-2, -1, 0, 1, 2):
            k.put(c, x + a, y - 1, z + i, "minecraft:spruce_planks" if i else "minecraft:coarse_dirt")
    for d, h in ((2, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 2)):  # rear flap
        for a in {-d, d}:
            k.put(c, x + a, y + h, z, cloth)
    for a in (-4, 4):  # guy ropes
        k.put(c, x + a, y, z + length - 1, S("minecraft:spruce_fence"))
        k.put(c, x + a, y, z + 1, S("minecraft:spruce_fence"))


@natural("p19_survey_camp", title="Posto de topografia", category="exploração", function="Acampamento de reconhecimento e mapas",
         era=1, organization="Ascension Industries", biomes=BIOMES, placement=place("land", 3, 34, 1, 24),
         floors=[("Acampamento", 3, 6, 4)], loot=LOOT,
         manual=["Peças de madeira e lona saem com ferramentas simples. Nenhuma máquina presente."],
         validation="visual", recovery="Mesa de cartografia, barris e lampiões retirados à mão ou com machado.")
def survey_camp():
    rng = random.Random(1901)
    c = canvas(25, 15, 23)
    ground(c, 3, "minecraft:grass_block", seed=19, patch=("minecraft:coarse_dirt", .68))
    tent(c, 7, 4, 5, 6, "minecraft:white_wool", "minecraft:orange_wool", rng)
    bed(Room(c, 6, 6, 8, 10, 4, 2, rng=rng), 6, 7, "north", "orange")
    chest(c, 8, 4, 6, "p19_survey_camp", "south")
    # Map table under a cloth awning.
    for x in (13, 18):
        for z in (6, 10):
            k.fill(c, x, 4, z, x, 6, z, S("minecraft:stripped_spruce_log", axis="y"))
    for x in range(12, 20):
        for z in range(5, 12):
            k.put(c, x, 7, z, k.slab("minecraft:spruce_slab") if z in (5, 11) else ("minecraft:orange_wool" if x % 3 == 0 else "minecraft:white_wool"))
    k.put(c, 15, 4, 8, "minecraft:cartography_table")
    k.put(c, 16, 4, 8, st("handcrafted:spruce_table"))
    k.put(c, 16, 5, 8, "minecraft:flower_pot")
    k.put(c, 16, 5, 7, st("supplementaries:globe", facing="south"))
    k.put(c, 16, 4, 7, st("handcrafted:spruce_table"))
    k.put(c, 15, 4, 9, k.stair("minecraft:spruce_stairs", "south"))
    k.put(c, 14, 4, 7, st("refurbished_furniture:spruce_crate", open="false"))
    k.put(c, 17, 4, 7, st("supplementaries:sack", open="false"))
    k.put(c, 17, 4, 6, S("minecraft:barrel", facing="up", open=False))
    k.put(c, 14, 4, 6, S("minecraft:lectern", facing="south", has_book=False, powered=False))
    k.put(c, 15, 6, 8, k.lantern(True))
    # Theodolite on its tripod and the measured line with range poles.
    for a, b in ((-1, 0), (1, 0), (0, 1)):
        k.put(c, 12 + a, 4, 16 + b, S("minecraft:spruce_fence"))
    k.put(c, 12, 4, 16, S("minecraft:spruce_fence"))
    k.put(c, 12, 5, 16, st("minecraft:lightning_rod", facing="up"))
    k.put(c, 12, 6, 16, st("minecraft:lightning_rod", facing="south"))
    for i, z in enumerate((18, 20)):
        for h, color in enumerate(("red", "white", "red")):
            k.put(c, 12, 4 + h, z, S("minecraft:spruce_fence") if h == 0 else f"minecraft:{color}_wool" if h == 2 else S("minecraft:spruce_fence"))
    # Cold fire, seats, wood pile and the trial pit.
    k.put(c, 9, 4, 15, S("minecraft:campfire", facing="north", lit=False, signal_fire=False, waterlogged=False))
    for x, z, f in ((7, 15, "east"), (9, 17, "north"), (9, 13, "south")):
        k.put(c, x, 4, z, k.stair("minecraft:spruce_stairs", OPP[f]))
    k.put(c, 7, 4, 13, st("farmersdelight:cutting_board", facing="south"))
    k.put(c, 7, 3, 13, "minecraft:stripped_spruce_log")
    k.put(c, 11, 4, 14, st("supplementaries:sack", open="false"))
    for x, z in ((6, 8), (7, 8), (8, 8), (6, 9), (7, 9), (8, 9)):
        k.put(c, x, 4, z, st("farmersdelight:canvas_rug"))
    for z in (13, 14):
        for y in (4, 5):
            k.put(c, 4, y, z, S("minecraft:spruce_log", axis="z"))
    k.fill(c, 17, 2, 15, 20, 3, 18, AIR)
    k.fill(c, 17, 1, 15, 20, 1, 18, "minecraft:coarse_dirt")
    for x, z in ((17, 15), (19, 16), (18, 18)):
        k.put(c, x, 1, z, "minecraft:stone")
    k.put(c, 17, 2, 18, k.stair("minecraft:cobblestone_stairs", "south"))
    for x in (16, 21):
        for z in (14, 19):
            k.put(c, x, 4, z, S("minecraft:spruce_fence"))
    rubble(c, 21, 4, 12, 2, rng, ["minecraft:coarse_dirt", "minecraft:gravel", "minecraft:cobblestone"])
    k.tree(c, 3, 4, 19, "birch", rng, 6)
    k.scatter_plants(c, 1, 1, 23, 21, rng, .16)
    return c
