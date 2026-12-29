"""Occupied wings, service yards and exterior circulation shared by the smaller sites."""
import random
from nbt_lib import StructureCanvas
from . import kit as k, interiors as rooms
from .common import foundation, clear_above

STEEL = "immersiveengineering:sheetmetal_steel"
PIPE = "factory_blocks:large_pipes"
LIGHT = "minecraft:sea_lantern"
BRICK = "minecraft:stone_bricks"


def site(w, h, d, g, seed, surface="minecraft:grass_block"):
    c = StructureCanvas(w, h, d, fill_air=False)
    foundation(c, g, "minecraft:stone", surface)
    clear_above(c, g+1)
    return c, random.Random(seed)


def wing(c, rng, rect, g, style, program, table=None, front="south", pitch=False, clean=False):
    """Entrance and stair run parallel with a through hall. Keep two clear lanes at landings."""
    x,z,X,Z = rect
    mid = (x+X)//2
    b = k.Building(c,x,z,X,Z,g,len(program),5,style,rng)
    b.shell()
    b.windows(h=2, lintel=True)
    b.entrance(front,mid,door_block="minecraft:spruce_door" if pitch else "minecraft:birch_door")
    if pitch:
        b.pitched_roof()
    else:
        b.flat_roof(skylight=None)
    for i,names in enumerate(program):
        y = b.fy(i)+1
        rooms.plan_corridor(c,x+2,z+2,X-2,Z-2,y,4,"z",4,6,style.interior,
                            "minecraft:spruce_door" if pitch else "minecraft:birch_door",
                            rng,names.split(),light=style.light,wood=style.furniture_wood,
                            color=style.rug,abandoned=0 if clean else .35,
                            loot_rooms=[table] if table and i==len(program)-1 else [])
        for p in range(z+3,Z-1,4):
            k.put(c,mid-1,y+3,p,style.light)
            k.put(c,mid-2,y-1,p,style.accent)
    if len(program)>1:
        b.stair_core(mid,z+4,axis="z")
    return b


def district(v, industry=False, data=False):
    g = 2
    c,r = site(55,28,49,g,1034+v,"minecraft:polished_andesite" if data else "minecraft:grass_block")
    table = "p12_"+("data_center" if data else "industrial_village" if industry else "medieval_hamlet")
    paving = "immersiveengineering:concrete" if industry else "minecraft:cobblestone"
    for x in range(55):
        for z in range(49):
            if 23<=x<=30 or 21<=z<=27:
                k.put(c,x,g,z,paving if r.random()<.8 else "minecraft:gravel")
                if industry and (x==26 or z==24) and (x+z)%5<2:
                    k.put(c,x,g,z,"minecraft:white_concrete")
    # Different street silhouettes: long inn, guild tower, paired half-timbered houses.
    if data:
        plans = [("server server pump locker","server server control server","archive office server server"),
                 ("control server generator server",),("lab server archive office","control office storage server")]
    elif industry:
        plans = [("workshop storage generator garage",),("shop workshop storage locker","office archive control lab"),
                 ("cafe kitchen shop workshop","dorm living bedroom bathroom","bedroom bathroom dorm living")]
    else:
        plans = [("cafe kitchen shop storage","bedroom living bedroom bathroom"),
                 ("shop archive storage living","archive bedroom living bedroom","bedroom archive bedroom living"),
                 ("living kitchen bedroom storage",)]
    corners = [(2,2,21,19),(32,2,52,19),(2,29,21,46),(32,29,52,46)]
    yard = (v+1)%4
    for i,(x,z,X,Z) in enumerate(corners):
        if i==yard:
            continue
        j = (i+v)%3
        s = (k.MODERN_OFFICE if j==2 else k.INDUSTRIAL_STEEL) if data else (
            k.BRICK_TOWNHOUSE if j==2 else k.INDUSTRIAL_STEEL) if industry else k.TIMBER_MEDIEVAL
        wing(c,r,(x+j,z,X,Z),g,s,plans[j],table,"south" if i<2 else "north",not industry)
        if not data:
            k.fill(c,x+4,g+1,z+5,x+5,g+5*len(plans[j])+(6 if industry else 9),z+6,"minecraft:bricks")
        else:
            for a in range(x+4,X-2,4):
                k.fill(c,a,g+1,z,a,g+5*len(plans[j]),z,PIPE)
    x,z,X,Z = corners[yard]
    if industry:
        k.fill(c,x,g,z,X,g,Z,paving)
        for a in range(3 if v==1 else 2):
            u = x+4+a*6
            k.tank(c,u,g+1,g+6+2*a,z+5,2,STEEL,"minecraft:orange_concrete",STEEL)
            k.pipe_run(c,u,g+4,z+7,u,z+10)
            k.pipe_run(c,u,g+4,z+10,x+2,z+10)
        k.fill(c,x+2,g+1,z+10,x+2,g+4,z+10,PIPE)
        k.truck(c,x+11,g,z+14,"east","blue",r)
        k.crate_stack(c,x+3,g+1,z+14,r)
        if data or v==2:
            for a in (x+3,X-3):
                k.fill(c,a,g+1,z+1,a,g+16,z+1,"minecraft:iron_bars")
                k.fill(c,a-2,g+12,z+1,a+2,g+12,z+1,STEEL)
                k.put(c,a,g+17,z+1,"minecraft:redstone_torch")
    else:
        # Market awnings and well, orchard or threshing yard.
        for a in (x+2,x+10):
            for u in (a,a+5):
                for p in (z+2,z+6):
                    k.fill(c,u,g+1,p,u,g+3,p,"minecraft:spruce_fence")
            for u in range(a,a+6):
                k.fill(c,u,g+4,z+2,u,g+4,z+6,"minecraft:white_wool" if u%2 else "minecraft:red_wool")
            k.fill(c,a+1,g+1,z+6,a+4,g+1,z+6,"minecraft:spruce_planks")
            k.put(c,a+2,g+2,z+6,k.lantern())
        if v==0:
            k.ring(c,x+7,g+1,z+11,x+11,z+15,BRICK)
            k.fill(c,x+8,g,z+12,x+10,g+1,z+14,"minecraft:water")
        elif v==1:
            for a in range(x+3,X,6):
                k.tree(c,a,g+1,z+13,"oak",r)
        else:
            for a in range(x+2,X-2,4):
                k.fill(c,a,g+1,z+12,a+2,g+r.randint(1,3),z+14,"minecraft:hay_block")
    for a in (22,31):
        for p in (5,19,29,43):
            if industry:
                k.street_lamp(c,a,g,p)
            else:
                k.fill(c,a,g+1,p,a,g+2,p,"minecraft:spruce_fence")
                k.put(c,a,g+3,p,k.lantern())
    if data:
        k.loot(c,x+5,g+1,z+14,"p12_auto_factory",barrel=True)
    if not data:
        for a in (1,53):
            for p in (4,18,32,44):
                k.shrub(c,a,g+1,p,r,size=1)
    k.weather(c,r,.32 if industry else .12)
    return k.finish(c)
