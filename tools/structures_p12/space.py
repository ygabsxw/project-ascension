"""From a stranded gantry to a fractured observatory beyond the ice line."""
import math
from .common import (GLACIO_BIOMES, LAUNCH_FLAT_BIOMES, LUNAR_BIOMES, MERCURY_BIOMES,
                     OUTER_PLANETS_BIOMES, VENUS_BIOMES, ladder_column)
from .campus import site, wing, STEEL, LIGHT
from . import kit as k

HULL = "ad_astra:iron_plating"
RIB = "ad_astra:iron_pillar"
DARK = "minecraft:polished_deepslate"
STRIPE = "minecraft:orange_concrete"
HAB = k.LAB_CLEAN.with_(pilaster=RIB,accent="ad_astra:iron_panel",base="ad_astra:iron_factory_block",
                         wall=HULL,roof="ad_astra:iron_plating",floor="minecraft:light_gray_concrete")


def mast(c,x,g,z,h,metal=RIB):
    for dx in (-2,2):
        for dz in (-2,2):
            k.fill(c,x+dx,g+1,z+dz,x+dx,g+h,z+dz,metal)
    for j in range(1,h+1):
        for a in (-2,2):
            k.put(c,x+a,g+j,z+j%4-2,"minecraft:iron_bars")
            k.put(c,x+2-j%4,g+j,z+a,"minecraft:iron_bars")
        if j%5==0:
            k.ring(c,x-2,g+j,z-2,x+2,z+2,STRIPE)
            k.put(c,x+2,g+j,z+2,LIGHT)
    k.fill(c,x-2,g+h,z-2,x+2,g+h,z+2,metal)
    ladder_column(c,x,g+1,g+h,z+3,0,-1,"south",metal)
    k.fill(c,x,g+h+1,z,x,g+h+4,z,"minecraft:iron_bars")
    k.put(c,x,g+h+5,z,"minecraft:redstone_torch")


def launch(v):
    """Launch scrubbed. Hose still docked, flame trench scarred, empty shuttle bus lane."""
    c,r = site(67,38,53,2,501+v,"immersiveengineering:concrete")
    t = "p12_launch_center"
    wing(c,r,(2,3,26,24),2,k.MODERN_OFFICE,["lobby locker office clinic","control server lab archive"]
         + (["control office server control"] if v else []),t)
    for z in range(53):
        for x in (29,35):
            k.put(c,x,2,z,"minecraft:yellow_concrete")
        if z%6<3:
            k.put(c,32,2,z,"minecraft:white_concrete")
    for x in (6,16,24):
        k.tank(c,x,3,11+(x%3)*2,41,3,STEEL,STRIPE,STEEL)
        k.pipe_run(c,x,5,44,x,47)
    k.pipe_run(c,6,5,47,61,47)
    k.pipe_run(c,61,5,47,61,18)
    k.truck(c,15,2,31,"east","white",r)
    for z in ([13,36] if v else [23]):
        k.fill(c,39,3,z-8,58,5,z+8,DARK)
        k.fill(c,49,3,z-8,51,4,z+8,k.AIR)
        for x in range(41,58):
            for p in range(z-7,z+8):
                d=math.hypot(x-50,p-z)
                if 5<=d<6 or d<=1.5:
                    k.put(c,x,5,p,"minecraft:white_concrete")
                elif d<5:
                    k.put(c,x,5,p,r.choice([DARK,"minecraft:blackstone","minecraft:basalt"]))
        for i in range(3):
            k.fill(c,36+i,3+i,z-2,36+i,3+i,z+2,k.stair("minecraft:stone_brick_stairs","east"))
        mast(c,61,2,z,20 if v else 30,STEEL)
        for y in range(12,24 if not v else 18,5):
            k.fill(c,54,y,z,59,y,z+1,STEEL)
            k.fill(c,54,y+1,z,59,y+1,z,"minecraft:iron_bars")
        if not v:
            # Inert pathfinder with inspection band, boosters and fairing.
            for y in range(6,29):
                rad = 2 if y<25 else max(0,(28-y)//2)
                for dx in range(-rad,rad+1):
                    for dz in range(-rad,rad+1):
                        if dx*dx+dz*dz<=rad*rad+1:
                            k.put(c,50+dx,y,z+dz,STRIPE if y in (9,18,25) else "minecraft:white_concrete")
            for x in (46,54):
                k.tank(c,x,6,14,z,1,STEEL,STRIPE,STEEL)
    k.loot(c,60,23 if v else 33,13 if v else 23,t,barrel=True)
    k.loot(c,20,3,36,t)
    k.weather(c,r,.23)
    return k.finish(c)


def sanctuary(v):
    """A failed dig beside a fractured ring, concentric gate or sunken stepped altar."""
    c,r=site(55,33,51,2,509+v,"minecraft:deepslate")
    t="p12_outer_sanctuary"
    for x in range(55):
        for z in range(51):
            d=math.hypot(x-27,z-23)
            if d<20 or abs(x-27)<4:
                k.put(c,x,2,z,"minecraft:purple_glazed_terracotta" if int(d)%6==0 else DARK)
    for i in range(4+2*v):
        a=i*math.tau/(4+2*v)
        x,z=27+round(18*math.cos(a)),23+round(18*math.sin(a))
        for y in range(3,r.randrange(10,25)):
            w=2 if y<7 else 1 if y<15 else 0
            k.fill(c,x-w,y,z-w,x+w,y,z+w,"minecraft:chiseled_polished_blackstone" if y%4 else "minecraft:crying_obsidian")
            if y%5==0:
                k.put(c,x,y,z+w,LIGHT)
    if v==2:
        for j in range(9):
            k.fill(c,15+j,3+j,11+j,39-j,3+j,35-j,DARK)
            k.ring(c,15+j,3+j,11+j,39-j,35-j,"minecraft:purpur_block")
            k.fill(c,26,3+j,35-j,28,3+j,35-j,k.stair("minecraft:polished_blackstone_stairs","north"))
    else:
        for z in ([17,23,29] if v else [23]):
            for x in range(-12,13):
                for y in range(-10,12):
                    d=math.hypot(x,y)
                    if 9<=d<11 and not (x>4 and y>5 and z==23):
                        k.fill(c,27+x,13+y,z-1,27+x,13+y,z+1,LIGHT if x%5==0 and y%3==0 else "minecraft:polished_blackstone_bricks")
    # Os três núcleos de contenção do santuário são apenas cenografia.
    for x in (22,27,32):
        base=12 if v==2 else 3
        if v==2 and x!=27:
            k.fill(c,x,9,20,x,11,20,DARK)
        k.fill(c,x,base,20,x,base+4,20,"minecraft:purple_stained_glass")
        k.put(c,x,base+2,20,"minecraft:sea_lantern")
        for dy in (0,4):
            k.put(c,x,base+dy,20,"minecraft:chiseled_polished_blackstone")
    k.loot(c,27,12 if v==2 else 3,24,t,barrel=True)
    wing(c,r,(2,31,20,48),2,HAB,["lab archive storage dorm"],t)
    k.crate_stack(c,22,3,39,r)
    k.weather(c,r,.22,vegetation=False)
    return k.finish(c)


def base(loc):
    """Modelo com forma própria (tools/structures_p19/bases.py). Importado só na hora de gerar."""
    def build():
        from structures_p19 import bases
        return bases.build(loc)
    return build


# "legacy": modelos que saíram do pool. O arquivo fica no pack, porque um mundo aberto pode ter uma construção
# começada com ele; audit_structures.py confere que continua lá.
EXTRA_LOOT = {"p12_orbital":{"type":"minecraft:chest","pools":[{"rolls":3,"entries":[
    {"type":"minecraft:item","name":item,"weight":w} for item,w in [
        ("minecraft:iron_ingot",5),("minecraft:redstone",6),("minecraft:bread",4),
        ("minecraft:spyglass",1),("minecraft:copper_ingot",4)]]}]}}
ESPACO_SPECS: list[dict] = [
    {
        "id": "terrestrial_launch_center",
        "category": "espaco",
        "title": "Centro de Lançamento Terrestre",
        "biomes": LAUNCH_FLAT_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 78,
        "separation": 34,
        "salt": 120501,
        "loot_table": "ascension:chests/p12_launch_center",
        "additional_loot_tables": [],
        "elements": [
            ("terrestrial_launch_center_a", 3, lambda: launch(0)),
            ("terrestrial_launch_center_b", 2, lambda: launch(1)),
        ],
    },
    {
        "id": "lunar_mining_colony",
        "category": "espaco",
        "title": "Colônia e mina lunar",
        "biomes": LUNAR_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 104,
        "separation": 50,
        "salt": 120502,
        "loot_table": "ascension:chests/p12_lunar_colony",
        "additional_loot_tables": [],
        "elements": [
            ("lunar_mining_colony_f19a", 3, base("lunar_mining_colony_f19a")),
            ("lunar_mining_colony_f19b", 2, base("lunar_mining_colony_f19b")),
            ("lunar_mining_colony_f19c", 2, base("lunar_mining_colony_f19c")),
        ],
        "legacy": ["lunar_mining_colony_a", "lunar_mining_colony_b", "lunar_mining_colony_c"],
    },
    {
        "id": "venus_atmospheric_lab",
        "category": "espaco",
        "title": "Laboratório Atmosférico de Vênus",
        "biomes": VENUS_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -2,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 36,
        "separation": 16,
        "salt": 120503,
        "loot_table": "ascension:chests/p12_venus_lab",
        "additional_loot_tables": [],
        "elements": [
            ("venus_atmospheric_lab_f19a", 3, base("venus_atmospheric_lab_f19a")),
            ("venus_atmospheric_lab_f19b", 2, base("venus_atmospheric_lab_f19b")),
        ],
        "legacy": ["venus_atmospheric_lab_a", "venus_atmospheric_lab_b"],
    },
    {
        "id": "mercury_solar_observatory",
        "category": "espaco",
        "title": "Base e Observatório Solar de Mercúrio",
        "biomes": MERCURY_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 36,
        "separation": 16,
        "salt": 120504,
        "loot_table": "ascension:chests/p12_mercury_obs",
        "additional_loot_tables": [],
        "elements": [
            ("mercury_solar_observatory_f19a", 3, base("mercury_solar_observatory_f19a")),
            ("mercury_solar_observatory_f19b", 2, base("mercury_solar_observatory_f19b")),
        ],
        "legacy": ["mercury_solar_observatory_a", "mercury_solar_observatory_b"],
    },
    {
        "id": "glacio_cryo_outpost",
        "category": "espaco",
        "title": "Estação criogênica de Glacio",
        "biomes": GLACIO_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 38,
        "separation": 16,
        "salt": 120505,
        "loot_table": "ascension:chests/p12_glacio_cryo",
        "additional_loot_tables": [],
        "elements": [
            ("glacio_cryo_outpost_f19a", 3, base("glacio_cryo_outpost_f19a")),
            ("glacio_cryo_outpost_f19b", 2, base("glacio_cryo_outpost_f19b")),
        ],
        "legacy": ["glacio_cryo_outpost_a", "glacio_cryo_outpost_b"],
    },
    {
        "id": "outer_planets_sanctuary",
        "category": "espaco",
        "title": "Ruínas Alienígenas, Antimatéria e Santuário Cósmico",
        "biomes": OUTER_PLANETS_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 36,
        "separation": 16,
        "salt": 120506,
        "loot_table": "ascension:chests/p12_outer_sanctuary",
        "additional_loot_tables": [],
        "elements": [
            ("outer_planets_sanctuary_a", 3, lambda: sanctuary(0)),
            ("outer_planets_sanctuary_b", 2, lambda: sanctuary(1)),
            ("outer_planets_sanctuary_c", 2, lambda: sanctuary(2)),
        ],
    },
]

ESPACO_SPECS.extend([
    dict(ESPACO_SPECS[1],id="orbital_derelict",title="Estação orbital e cargueiro à deriva",
         biomes=["ad_astra:orbit"],heightmap=None,start_y=144,terrain_adaptation="none",
         salt=120507,spacing=140,separation=68,loot_table="ascension:chests/p12_orbital",
         elements=[("orbital_derelict_station_f19",3,base("orbital_derelict_station_f19")),
                   ("orbital_derelict_freighter_f19",2,base("orbital_derelict_freighter_f19"))],
         legacy=["orbital_derelict_station","orbital_derelict_freighter"]),
    dict(ESPACO_SPECS[1],id="mars_biosphere",title="Biosfera marciana",
         loot_table="ascension:chests/p12_martian_garden",biomes=["ad_astra:martian_wastelands"],salt=120508,spacing=76,separation=34,
         elements=[("mars_biosphere_f19a",2,base("mars_biosphere_f19a")),("mars_biosphere_f19b",1,base("mars_biosphere_f19b"))],
         legacy=["mars_biosphere_a","mars_biosphere_b"])
])
