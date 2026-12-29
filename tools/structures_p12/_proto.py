import random
from nbt_lib import StructureCanvas
from structures_p12.kit import *
from structures_p12.interiors import plan_corridor, corridor_dressing, Room, furnish, place_room_loot

def proto():
    rng = random.Random(11)
    c = StructureCanvas(27, 26, 23)
    g = 4
    fill(c, 0, 0, 0, 26, g - 1, 22, "minecraft:stone")
    fill(c, 0, g, 0, 26, g, 22, "minecraft:grass_block")
    fill(c, 0, g, 18, 26, g, 22, "mcwpaths:andesite_running_bond")
    st = MODERN_OFFICE
    b = Building(c, 2, 2, 24, 16, g, 5, 4, st, rng)
    b.shell()
    b.windows(pattern="bay")
    b.entrance("south", 13, 2)
    core = b.stair_core(b.wx1 + 1, b.wz1 + 1, "x")
    for i in range(5):
        y = b.fy(i) + 1
        plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, y, 3, "x", 2, 5, st.interior, st.door, rng,
                      ["office", "kitchen", "bedroom", "living", "bathroom", "storage"] if i else ["lobby", "shop", "cafe"],
                      skip=core, light=st.light, wood=st.furniture_wood, loot_rooms=["p12_city_residential"])
    b.flat_roof()
    for x in (4, 12, 20):
        tree(c, x, g + 1, 20, "oak", rng)
    street_lamp(c, 8, g, 19)
    car(c, 17, g, 20, "east", "red", rng)
    weather(c, rng, 0.6)
    return finish(c)

def proto2():
    rng = random.Random(5)
    c = StructureCanvas(23, 18, 19)
    g = 2
    fill(c, 0, 0, 0, 22, g - 1, 18, "minecraft:dirt")
    fill(c, 0, g, 0, 22, g, 18, "minecraft:grass_block")
    st = TIMBER_MEDIEVAL
    b = Building(c, 3, 3, 17, 13, g, 2, 4, st, rng, bay=3)
    b.shell()
    b.windows(pattern="bay")
    b.entrance("south", 10, 1, canopy=False)
    core = b.stair_core(b.wx1 + 1, b.wz1 + 1, "x")
    plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, g + 1, 3, "x", 2, 5, st.interior, st.door, rng, ["kitchen", "living", "workshop"], skip=core, light=st.light, wood="spruce")
    plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, g + 5, 3, "x", 2, 5, st.interior, st.door, rng, ["bedroom", "bedroom", "storage"], skip=core, light=st.light, wood="spruce", loot_rooms=["p12_medieval_hamlet"])
    b.pitched_roof("x")
    overgrow_ground(c, 0, 0, 22, 18, g, rng, 0.3, trees=2)
    hedge(c, 0, g + 1, 16, 8, 16)
    weather(c, rng, 0.4)
    return finish(c)
