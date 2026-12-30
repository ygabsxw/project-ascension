"""From a stranded gantry to a fractured observatory beyond the ice line."""
import math
import random
from nbt_lib import StructureCanvas
from .common import (GLACIO_BIOMES, LAUNCH_FLAT_BIOMES, LUNAR_BIOMES, MERCURY_BIOMES,
                     OUTER_PLANETS_BIOMES, VENUS_BIOMES, dome_shell, ladder_column)
from .campus import site, wing, PIPE, STEEL, LIGHT
from . import kit as k

HULL = "ad_astra:iron_plating"
RIB = "ad_astra:iron_pillar"
DARK = "minecraft:polished_deepslate"
GLASS = "minecraft:light_blue_stained_glass"
STRIPE = "minecraft:orange_concrete"
HAB = k.LAB_CLEAN.with_(pilaster=RIB,accent="ad_astra:iron_panel",base="ad_astra:iron_factory_block",
                         wall=HULL,roof="ad_astra:iron_plating",floor="minecraft:light_gray_concrete")


def panels(c,x,y,z,n):
    for i in range(n):
        u = x+i*6
        k.fill(c,u+2,y+1,z+4,u+2,y+3,z+4,RIB)
        for p in range(10):
            for a in range(5):
                k.put(c,u+a,y+2+p//4,z+p,"minecraft:blue_terracotta" if a in (0,4) or p%4==0
                      else "minecraft:blue_stained_glass")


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


def pod(c,x,g,z,r,table,kind):
    """Ribbed research dome with lit work islands and a south vestibule."""
    dome_shell(c,x,g,z,10,9,10,GLASS,HULL)
    for u in range(x-8,x+9):
        for p in range(z-8,z+9):
            if math.hypot(u-x,p-z)<8.8:
                k.put(c,u,g,p,DARK if (u+p)%4 else "ad_astra:iron_panel")
    k.fill(c,x-2,g+1,z+6,x+2,g+4,z+11,HULL)
    k.fill(c,x-1,g+1,z+5,x+1,g+3,z+11,k.AIR)
    for p in (z+7,z+11):
        k.put(c,x,g+4,p,LIGHT)
        for u in (x-1,x+1):
            k.fill(c,u,g+1,p,u,g+3,p,GLASS)
        k.door(c,x,g+1,p,"minecraft:birch_door","north")
    for dx in (-5,4):
        for dz in range(-3,4):
            k.fill(c,x+dx,g+1,z+dz,x+dx+1,g+1,z+dz,STEEL if kind!="farm" else "minecraft:moss_block")
            if kind=="farm":
                k.put(c,x+dx,g+2,z+dz,"minecraft:azalea")
            elif dz%3==0:
                k.put(c,x+dx,g+2,z+dz,GLASS)
                k.put(c,x+dx+1,g+2,z+dz,LIGHT)
            else:
                k.put(c,x+dx,g+2,z+dz,PIPE)
        k.bench(c,x+(2 if dx>0 else -3),g+1,z,"south")
    k.fill(c,x-3,g+1,z-6,x+3,g+2,z-6,"minecraft:black_concrete")
    for i in (-2,0,2):
        k.put(c,x+i,g+2,z-6,LIGHT)
    k.loot(c,x,g+1,z-5,table,facing="south")


def surface(world,v):
    """Distinct field campaigns. Borehead collapse, acid sampling, solar arrays or ice cores."""
    theme,terrain,program = {
        "lunar":("lunar_colony","minecraft:andesite","workshop storage locker dorm"),
        "venus":("venus_lab","minecraft:red_terracotta","lab clinic pump lab"),
        "mercury":("mercury_obs","minecraft:basalt","control server generator lab"),
        "glacio":("glacio_cryo","minecraft:snow_block","clinic lab dorm kitchen"),
        "mars":("martian_garden","minecraft:terracotta","kitchen lab dorm workshop")
    }[world]
    t = "p12_"+theme
    g = 1 if world=="venus" else 2
    c,r = site(59,30,49,g,502+v,terrain)
    # Broken edge of native rock, no vegetation on airless surfaces.
    for i in range(160):
        x,z=r.randrange(59),r.randrange(49)
        k.put(c,x,g,z,r.choice([terrain,"minecraft:tuff","minecraft:gravel"]))
        if x<2 or x>56:
            k.fill(c,x,g,z,x,g+r.randint(0,3),z,terrain)
    for z in (26,27,28,29,30):
        k.fill(c,3,g,z,55,g,z,DARK)
        for x in range(4,55,6):
            k.put(c,x,g,z,LIGHT if z in (26,30) else HULL)
    left = v!=1
    a,b = (3,43) if left else (32,15)
    wing(c,r,(a,3,a+23,23),g,HAB,[program]+(["office control dorm archive"] if v!=2 else []),t)
    pod(c,b,g,13,r,t,"farm" if world=="mars" or v==2 else "lab")
    if world=="lunar":
        # Stepped extraction pit and bent headframe. Keep stair treads clear.
        x=14 if left else 40
        for i in range(3):
            k.fill(c,x-9+i,g-i,33+i,x+9-i,g-i,46-i,"minecraft:tuff")
            if i<2:
                k.fill(c,x-8+i,g-i,34+i,x+8-i,g-i,45-i,k.AIR)
        mast(c,x,0,39,15 if v==0 else 10)
        k.fill(c,x-7,9,39,x+6,9,39,STRIPE)
        k.fill(c,x-6,1,39,x-6,8,39,"minecraft:chain")
        k.loot(c,x+5,1,40,t,barrel=True)
        panels(c,b-9,g,34,3)
    elif world=="mercury":
        panels(c,4,g,34,5 if v else 4)
        mast(c,45,g,39,10)
        for x in range(-8,9):
            for z in range(-8,9):
                d=x*x+z*z
                if d<=65:
                    k.put(c,45+x,g+11+d//16,39+z,HULL if d<50 else STRIPE)
        k.fill(c,45,g+12,39,45,g+18,39,RIB)
        k.put(c,45,g+19,39,LIGHT)
    elif world=="venus":
        for x in range(8,49,10 if v else 13):
            k.tank(c,x,g+1,g+7+x%6,39,3,"ad_astra:iron_panel",STRIPE,STEEL)
            k.pipe_run(c,x,g+3,42,x,45)
        k.pipe_run(c,8,g+3,45,49,45)
        mast(c,54,g,36,20)
    else:
        panels(c,4,g,35,3)
        for x in range(28,53,6):
            if world=="glacio":
                for u in range(-2,3):
                    k.fill(c,x+u,g+1,39,x+u,g+r.randint(5,12)-abs(u),40,"minecraft:packed_ice")
                k.put(c,x,g+2,38,LIGHT)
            else:
                k.tank(c,x,g+1,g+5,39,2,HULL,STRIPE,STEEL)
        mast(c,24,g,33,15)
    k.crate_stack(c,a+3,g+1,24,r)
    k.weather(c,r,.16,vegetation=False)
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


def orbital(v):
    """A split solar wing and an abandoned cargo spine. No gravity or air supplied."""
    c=StructureCanvas(75,31,55,fill_air=False)
    r=random.Random(510+v)
    t="p12_orbital"
    for x in (4,53):
        for z in (3,34):
            k.fill(c,x+8,5,z+7,x+9,5,28,RIB)
            panels(c,x,2,z,3)
            k.fill(c,x,5,z+5,x+16,5,z+5,RIB)
    for x in range(75):
        k.fill(c,x,4,24,x,10,30,RIB if x%5==0 else GLASS)
        k.fill(c,x,5,25,x,9,29,k.AIR)
        k.fill(c,x,4,25,x,4,29,HULL)
        if x%6==0:
            k.put(c,x,10,27,LIGHT)
    if v:
        for x in (9,55):
            for z in (18,31):
                for i in range(3):
                    k.fill(c,x+i*4,5,z,x+2+i*4,8,z+5,"createdeco:blue_shipping_container" if i else STEEL)
        mast(c,38,10,27,15)
    else:
        pod(c,37,4,13,r,t,"farm")
        for x in range(26,49):
            for z in range(2,25):
                if math.hypot(x-37,z-13)<=10.5:
                    k.put(c,x,4,z,HULL)
    wing(c,r,(26,30,48,51),4,HAB,["lab server workshop locker","control dorm kitchen archive"],t,"north")
    k.fill(c,35,5,30,38,8,30,k.AIR)
    if not v:
        k.fill(c,36,5,24,38,7,24,k.AIR)
    for x in (6,66):
        k.crate_stack(c,x,5,25,r)
        k.loot(c,x,5,29,t,barrel=True)
        k.bench(c,x+1,5,29,"north")
    k.clear(c,65,3,35,71,7,38)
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
        "spacing": 38,
        "separation": 16,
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
         salt=120507,spacing=72,separation=36,loot_table="ascension:chests/p12_orbital",
         elements=[("orbital_derelict_station",3,lambda: orbital(0)),("orbital_derelict_freighter",2,lambda: orbital(1))]),
    dict(ESPACO_SPECS[1],id="mars_biosphere",title="Biosfera marciana",
         loot_table="ascension:chests/p12_martian_garden",biomes=["ad_astra:martian_wastelands"],salt=120508,spacing=76,separation=34,
         elements=[("mars_biosphere_f19a",2,base("mars_biosphere_f19a")),("mars_biosphere_f19b",1,base("mars_biosphere_f19b"))],
         legacy=["mars_biosphere_a","mars_biosphere_b"])
])
