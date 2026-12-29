#!/usr/bin/env python3
"""Phase 12 Create Schematicannon library — 28 new original CC0-1.0 blueprints (24 static buildings + 4 vehicle shells).

Rules (enforced by tools/audit_structures.py):
- Vanilla and decorative Core blocks. Confirm the Create material bill before printing.
- Zero LootTable NBT, zero entities, zero machine/block-entity NBT (Schematicannon prints blocks only).
- Vehicle shells are static hulls: Create/Aeronautics/Deep Seas parts are added by the player after printing.
"""
from __future__ import annotations

import random
from nbt_lib import StructureCanvas
from . import kit as k
from .campus import wing
from .common import cylinder, dome_shell, framed_shell, gable_roof, ladder_column, ribbon_windows


def workshop_front(c,x,z,X,Z,y,h):
    for u in range(x+1,X-2,4):
        k.fill(c,u,y+2,z,u+2,y+h-2,z,"minecraft:glass_pane")
    for u in (x,X):
        for p in range(z+2,Z-2,4):
            k.fill(c,u,y+2,p,u,y+h-2,p+2,"minecraft:glass_pane")
            k.fill(c,u,y+1,p-1,u,y+h-1,p-1,"minecraft:stone_bricks")
            k.put(c,u+(1 if u==x else -1),y+h-1,p,k.lantern(True))
    for u in (x+1,X-4):
        k.fill(c,u,y+2,Z,u+2,y+3,Z,"minecraft:glass_pane")
        k.fill(c,u,y+4,Z,u+2,y+4,Z,"minecraft:stone_brick_slab")


def _pad(sx, sy, sz, floor="minecraft:polished_andesite"):
    c = StructureCanvas(sx, sy, sz, fill_air=False)
    c.fill(0, 0, 0, sx - 1, 0, sz - 1, floor)
    return c


# ----------------------------------------------------------------- HABITAÇÃO E URBANO

def sc_modern_house():
    c = _pad(26,16,21,"minecraft:smooth_stone")
    r = random.Random(120601)
    wing(c,r,(0,0,18,17),0,k.MODERN_OFFICE.with_(wall="minecraft:white_concrete",
         accent="minecraft:oak_planks"),["living kitchen office bathroom","bedroom bedroom living bathroom"],clean=True)
    k.fill(c,18,5,2,25,5,15,"minecraft:oak_planks")
    for z in (2,15):
        k.fill(c,24,1,z,24,4,z,"minecraft:stone_bricks")
    k.ring(c,18,6,2,25,15,"minecraft:glass_pane")
    k.fill(c,16,6,10,19,8,11,k.AIR)
    k.door(c,17,6,10,"minecraft:birch_door","east")
    k.door(c,17,6,11,"minecraft:birch_door","east","right")
    k.bench(c,21,6,4,"south",3)
    k.planter(c,20,6,13,4,2,r)
    k.fill(c,20,0,4,23,0,13,"minecraft:water")
    k.hedge(c,1,1,19,6,19)
    return c


def sc_manor_mansion():
    c = _pad(31,25,25,"minecraft:stone_bricks")
    r = random.Random(120602)
    wing(c,r,(2,2,28,20),0,k.BRICK_TOWNHOUSE.with_(accent="minecraft:stone_bricks"),
         ["living kitchen cafe archive office living","bedroom bathroom bedroom bedroom archive bedroom"],
         pitch=True,clean=True)
    for x in (10,12,18,20):
        k.fill(c,x,1,22,x,9,22,"minecraft:quartz_pillar")
    for j in range(5):
        k.fill(c,9+j,10+j,20,21-j,10+j,23,"minecraft:stone_bricks")
    for x in (4,25):
        k.fill(c,x,1,8,x+1,19,9,"minecraft:bricks")
        k.planter(c,x-2,1,22,5,2,r)
    return c


def sc_apartment_block():
    c = _pad(23,27,21)
    wing(c,random.Random(120603),(1,0,21,17),0,k.BRICK_TOWNHOUSE,
         ["lobby kitchen living storage"]+["bedroom kitchen living bathroom"]*3, clean=True)
    for y in (5,10,15):
        for x in (4,14):
            k.fill(c,x,y,16,x+4,y,19,"minecraft:smooth_stone")
            k.ring(c,x,y+1,16,x+4,19,"minecraft:iron_bars")
            k.fill(c,x+2,y+1,16,x+2,y+3,17,k.AIR)
            k.door(c,x+2,y+1,16,"minecraft:oak_door","south")
    return c

def sc_train_station():
    c = _pad(29, 11, 15, "minecraft:stone_bricks")
    c.fill(0, 0, 9, 28, 0, 13, "minecraft:gravel")
    for z in (10, 12):
        c.fill(0, 1, z, 28, 1, z, "minecraft:rail", {"shape": "east_west"})
    c.fill(0, 1, 1, 28, 1, 8, "minecraft:smooth_stone")
    c.fill(0, 1, 8, 28, 1, 8, "minecraft:yellow_concrete")
    for x in range(1, 29, 5):
        c.fill(x, 2, 8, x, 6, 8, "minecraft:polished_deepslate")
    c.fill(0, 7, 6, 28, 7, 13, "minecraft:deepslate_tile_slab")
    framed_shell(c, 8, 1, 0, 20, 7, 6, "minecraft:bricks", "minecraft:stone_bricks", roof="minecraft:deepslate_tiles")
    c.fill(12, 2, 6, 16, 4, 6, "minecraft:air")
    c.fill(11, 2, 0, 13, 4, 0, "minecraft:glass")
    for x in (5, 14, 23):
        c.place_lantern(x, 6, 10, hanging=True)
    for x in (2,22):
        k.bench(c,x,2,4,"south",4)
    k.fill(c,9,2,2,13,2,2,"minecraft:spruce_planks")
    k.put(c,10,3,2,k.lantern())
    k.bench(c,16,2,2,"south",3)
    k.put(c,19,2,2,"minecraft:barrel")
    gable_roof(c,7,0,21,6,7,"minecraft:brick_stairs","minecraft:brick_slab","minecraft:bricks",axis="x")
    return c


def sc_arch_bridge():
    c = StructureCanvas(33, 12, 7, fill_air=False)
    for x in range(33):
        arch = int(round(8 * (1 - ((x - 16) / 16) ** 2)))
        c.fill(x, max(0, arch - 1), 1, x, arch, 5, "minecraft:stone_bricks")
        c.set(x, arch + 1, 1, "minecraft:stone_brick_wall")
        c.set(x, arch + 1, 5, "minecraft:stone_brick_wall")
        c.fill(x, arch, 2, x, arch, 4, "minecraft:polished_andesite")
    for x in (0, 32):
        c.fill(x, 0, 0, x, 3, 6, "minecraft:stone_bricks")
    for x in (8, 24):
        y = int(round(8 * (1 - ((x - 16) / 16) ** 2))) + 2
        c.place_lantern(x, y, 1)
        c.place_lantern(x, y, 5)
    return c


def sc_public_park():
    c = _pad(21, 8, 21, "minecraft:grass_block")
    c.fill(9, 0, 0, 11, 0, 20, "minecraft:gravel")
    c.fill(0, 0, 9, 20, 0, 11, "minecraft:gravel")
    c.fill(8, 0, 8, 12, 0, 12, "minecraft:stone_bricks")
    c.fill(9, 1, 9, 11, 1, 11, "minecraft:stone_brick_wall")
    c.set(10, 1, 10, "minecraft:water")
    for tx, tz in ((4, 4), (16, 4), (4, 16), (16, 16)):
        c.fill(tx, 1, tz, tx, 4, tz, "minecraft:oak_log")
        c.fill(tx - 1, 4, tz - 1, tx + 1, 5, tz + 1, "minecraft:oak_leaves", {"persistent": "true"})
        c.set(tx, 4, tz, "minecraft:oak_log")
    for bx, bz, f in ((7, 4, "east"), (13, 16, "west")):
        c.fill(bx, 1, bz, bx, 1, bz + 1, "minecraft:spruce_stairs", {"facing": f})
    for lx, lz in ((8, 2), (12, 18), (2, 12), (18, 8)):
        c.set(lx, 1, lz, "minecraft:stone_brick_wall")
        c.place_lantern(lx, 2, lz)
    return c


# ----------------------------------------------------------------- INDÚSTRIA E ENERGIA

def sc_modular_factory():
    c = _pad(25, 12, 19)
    framed_shell(c, 0, 0, 0, 24, 9, 18, "minecraft:light_gray_concrete", "minecraft:polished_deepslate", floor="minecraft:polished_andesite", roof="minecraft:smooth_stone")
    for rx in (2, 8, 14, 20):
        c.fill(rx, 10, 1, rx + 2, 10, 17, "minecraft:deepslate_tiles")
        c.fill(rx + 2, 10, 1, rx + 2, 11, 17, "minecraft:glass")
    c.fill(9, 1, 18, 15, 6, 18, "minecraft:air")
    c.fill(12, 0, 2, 12, 0, 17, "minecraft:yellow_concrete")
    for x in (4, 20):
        for z in (5, 13):
            c.place_lantern(x, 8, z, hanging=True)
    workshop_front(c,0,0,24,18,0,9)
    for x in (3,20):
        k.fill(c,x,1,3,x+1,1,12,"minecraft:smooth_stone")
        k.put(c,x,2,3,"minecraft:crafting_table")
        k.put(c,x,2,9,"minecraft:barrel")
        k.fill(c,x,7,2,x,7,16,"factory_blocks:large_pipes")
    return c


def sc_logistics_warehouse():
    c = _pad(27, 11, 17)
    framed_shell(c, 0, 0, 0, 26, 9, 16, "minecraft:orange_terracotta", "minecraft:polished_deepslate", floor="minecraft:polished_andesite", roof="minecraft:smooth_stone_slab")
    for dx in (3, 11, 19):
        c.fill(dx, 1, 16, dx + 4, 5, 16, "minecraft:air")
    for rx in (3, 9, 15, 21):
        for y in (1, 4):
            c.fill(rx, y, 3, rx + 2, y, 11, "minecraft:spruce_planks")
    for x in (6, 13, 20):
        c.place_lantern(x, 8, 8, hanging=True)
    for x in (3,9,15,21):
        for z in (3,11):
            k.fill(c,x,1,z,x,6,z,"minecraft:stripped_spruce_log")
            k.put(c,x+1,2,z,"minecraft:barrel")
    workshop_front(c,0,0,26,16,0,9)
    return c


def sc_electronics_lab():
    c = _pad(23,11,19)
    wing(c,random.Random(120604),(1,1,21,17),0,k.LAB_CLEAN,
         ["lab workshop office lab"],clean=True)
    return c

def sc_scenic_reactor_hall():
    c = _pad(23, 16, 23, "minecraft:gray_concrete")
    framed_shell(c, 0, 0, 0, 22, 8, 22, "minecraft:white_concrete", "minecraft:polished_deepslate", floor="minecraft:polished_andesite", roof="minecraft:smooth_stone")
    c.fill(5, 8, 5, 17, 8, 17, "minecraft:air")
    cylinder(c, 11, 1, 12, 11, 5, "minecraft:light_gray_concrete", band="minecraft:yellow_concrete", hollow=True)
    dome_shell(c, 11, 12, 11, 5, 3, 5, "minecraft:white_concrete", "minecraft:polished_deepslate", clear_interior=True)
    c.fill(10, 1, 16, 12, 3, 16, "minecraft:air")
    c.fill(9, 1, 9, 13, 1, 13, "minecraft:cyan_stained_glass")
    c.fill(9, 1, 22, 13, 4, 22, "minecraft:air")
    workshop_front(c,0,0,22,22,0,8)
    return c


def sc_greenhouse():
    c = _pad(17, 9, 13, "minecraft:stone_bricks")
    for x in range(17):
        roof = 5 + min(x, 16 - x, 3)
        for z in range(13):
            if x in (0, 16) or z in (0, 12):
                c.fill(x, 1, z, x, roof, z, "minecraft:glass")
            c.set(x, roof, z, "minecraft:glass" if z % 4 else "minecraft:dark_prismarine")
    c.fill(7, 1, 12, 9, 3, 12, "minecraft:air")
    for bx in (2, 11):
        c.fill(bx, 0, 2, bx + 3, 0, 10, "minecraft:farmland", {"moisture": "7"})
        c.fill(bx + 1, 0, 2, bx + 1, 0, 10, "minecraft:water")
    c.place_lantern(8, 7, 6, hanging=True)
    for x in (1,15):
        for z in (1,6,11):
            k.fill(c,x,1,z,x,5,z,"minecraft:stripped_spruce_log")
            k.put(c,x,6,z,"minecraft:glowstone")
    k.put(c,7,1,1,"minecraft:composter")
    k.put(c,9,1,1,"minecraft:barrel")
    return c


def sc_farm_barn():
    c = _pad(19, 12, 15, "minecraft:cobblestone")
    framed_shell(c, 0, 0, 0, 18, 6, 14, "minecraft:red_terracotta", "minecraft:stripped_spruce_log", floor="minecraft:spruce_planks", roof="minecraft:spruce_planks")
    gable_roof(c, 0, 0, 18, 14, 6, "minecraft:dark_oak_stairs", "minecraft:dark_oak_slab", "minecraft:red_terracotta", axis="z")
    c.fill(7, 1, 14, 11, 5, 14, "minecraft:air")
    c.fill(7, 1, 0, 11, 4, 0, "minecraft:air")
    for x in (2, 14):
        for z in (3, 7, 11):
            c.fill(x, 1, z, x + 2, 1, z, "minecraft:oak_fence")
    c.fill(2, 1, 1, 4, 2, 2, "minecraft:hay_block")
    c.place_lantern(9, 5, 7, hanging=True)
    workshop_front(c,0,0,18,14,0,6)
    return c


# ----------------------------------------------------------------- AVIAÇÃO E MAR

def sc_airport_terminal():
    c = _pad(41,21,29,"minecraft:smooth_stone")
    r = random.Random(120605)
    wing(c,r,(1,1,25,21),0,k.MODERN_OFFICE,["lobby cafe locker office shop storage"],clean=True)
    k.fill(c,30,1,6,36,11,12,"minecraft:white_concrete")
    k.clear(c,31,1,7,35,11,11)
    k.fill(c,28,12,4,38,12,14,"minecraft:gray_concrete")
    k.walls(c,29,13,5,37,16,13,"minecraft:cyan_stained_glass")
    k.fill(c,28,17,4,38,17,14,"minecraft:gray_concrete")
    k.fill(c,30,13,6,36,13,6,"minecraft:polished_andesite")
    for x in (31,34):
        k.bench(c,x,13,8,"north")
        k.put(c,x,16,8,k.lantern(True))
    k.clear(c,33,1,12,33,3,12)
    ladder_column(c,33,1,12,7,0,-1,"south")
    k.fill(c,0,0,24,40,0,28,"minecraft:black_concrete")
    for x in range(1,40,5):
        k.fill(c,x,0,26,x+2,0,26,"minecraft:white_concrete")
    return c

def sc_large_hangar():
    c = _pad(31, 15, 27, "minecraft:gray_concrete")
    for z in range(27):
        for x in range(31):
            h = int(round(13 * (1 - ((x - 15) / 15.5) ** 2)))
            if z in (0,) or x in (0, 30):
                c.fill(x, 1, z, x, max(1, h), z, "minecraft:light_gray_concrete")
            c.set(x, max(1, h) + 1, z, "minecraft:deepslate_tiles" if z % 6 else "minecraft:polished_deepslate")
    c.fill(15, 0, 1, 15, 0, 26, "minecraft:yellow_concrete")
    for z in (6, 13, 20):
        c.place_lantern(8, 10, z, hanging=True)
        c.place_lantern(22, 10, z, hanging=True)
    for x in (5,25):
        k.fill(c,x,1,2,x,1,16,"minecraft:smooth_stone")
        for z in (2,8,14):
            k.put(c,x,2,z,"minecraft:barrel")
            k.fill(c,x,3,z,x,7,z,"minecraft:iron_bars")
            k.put(c,x,8,z,"minecraft:sea_lantern")
    k.fill(c,8,4,0,22,7,0,"minecraft:light_blue_stained_glass")
    return c


def sc_port_warehouse():
    c = StructureCanvas(23, 11, 19, fill_air=False)
    for x in range(1, 23, 5):
        for z in (1, 17):
            c.fill(x, 0, z, x, 2, z, "minecraft:stripped_dark_oak_log")
    c.fill(0, 3, 0, 22, 3, 18, "minecraft:spruce_planks")
    framed_shell(c, 1, 3, 1, 15, 9, 12, "minecraft:bricks", "minecraft:polished_deepslate", floor="minecraft:spruce_planks", roof="minecraft:deepslate_tiles")
    c.fill(6, 4, 12, 10, 7, 12, "minecraft:air")
    c.fill(18, 4, 3, 18, 10, 3, "minecraft:yellow_concrete")
    c.fill(18, 10, 3, 18, 10, 14, "minecraft:yellow_concrete")
    c.fill(18, 6, 14, 18, 9, 14, "minecraft:chain")
    for x in (4, 20):
        c.set(x, 4, 17, "minecraft:oak_fence")
        c.place_lantern(x, 5, 17)
    workshop_front(c,1,1,15,12,3,6)
    for x in (3,12):
        for z in range(3,10,3):
            k.fill(c,x,4,z,x+1,5,z,"minecraft:barrel")
            k.put(c,x,8,z,k.lantern(True))
    return c


def sc_submarine_drydock():
    c = StructureCanvas(21, 12, 31, fill_air=False)
    c.fill(0, 0, 0, 20, 7, 30, "minecraft:stone_bricks")
    c.fill(3, 1, 1, 17, 7, 29, "minecraft:air")
    c.fill(3, 1, 30, 17, 7, 30, "minecraft:light_gray_concrete")
    for z in range(3, 28, 4):
        c.fill(9, 1, z, 11, 2, z, "minecraft:stripped_dark_oak_log", {"axis": "x"})
    ladder_column(c, 3, 1, 7, 3, -1, 0, "east", "minecraft:stone_bricks")
    for x in (2, 18):
        c.fill(x, 8, 15, x, 11, 15, "minecraft:orange_concrete")
    c.fill(2, 11, 15, 18, 11, 15, "minecraft:orange_concrete")
    c.fill(10, 8, 15, 10, 10, 15, "minecraft:chain")
    return c


def sc_underwater_habitat():
    c = StructureCanvas(17, 11, 17, fill_air=False)
    c.fill(1, 0, 1, 15, 0, 15, "minecraft:prismarine_bricks")
    dome_shell(c, 8, 0, 8, 7, 9, 7, "minecraft:light_blue_stained_glass", "minecraft:dark_prismarine", clear_interior=True)
    c.fill(7, 0, 7, 9, 0, 9, "minecraft:air")
    c.set(8, 9, 8, "minecraft:sea_lantern")
    c.set(3, 1, 8, "minecraft:crafting_table")
    for z in (5,11):
        k.bench(c,6,1,z,"north" if z>8 else "south",4)
        k.put(c,10,1,z,"minecraft:barrel")
    k.fill(c,12,1,6,12,1,10,"minecraft:prismarine_bricks")
    k.put(c,12,2,8,k.lantern())
    return c


def sc_aquarium():
    c = _pad(23, 10, 15, "minecraft:smooth_quartz")
    framed_shell(c, 0, 0, 0, 22, 8, 14, "minecraft:white_concrete", "minecraft:dark_prismarine", floor="minecraft:smooth_quartz", roof="minecraft:smooth_stone")
    for tx in (2, 13):
        c.fill(tx, 1, 2, tx + 7, 6, 5, "minecraft:glass")
        c.fill(tx + 1, 1, 3, tx + 6, 5, 4, "minecraft:water")
    c.fill(9, 1, 14, 13, 4, 14, "minecraft:air")
    c.place_lantern(11, 7, 9, hanging=True)
    workshop_front(c,0,0,22,14,0,8)
    for x in (3,15):
        k.bench(c,x,1,10,"north",4)
        k.fill(c,x,1,3,x+4,1,4,"minecraft:sand")
        k.put(c,x,2,4,"minecraft:sea_lantern")
    return c


# ----------------------------------------------------------------- GENESIS

def sc_park_visitor_center():
    c = _pad(25, 14, 21, "minecraft:smooth_sandstone")
    framed_shell(c, 1, 0, 2, 23, 7, 18, "minecraft:cut_sandstone", "minecraft:stripped_dark_oak_log", floor="minecraft:polished_andesite", roof="minecraft:dark_oak_planks")
    dome_shell(c, 12, 7, 10, 7, 5, 6, "minecraft:weathered_cut_copper", "minecraft:stripped_dark_oak_log", clear_interior=True)
    c.fill(10, 1, 18, 14, 5, 18, "minecraft:air")
    c.fill(8, 1, 9, 16, 1, 11, "minecraft:polished_blackstone")
    c.fill(9, 3, 10, 15, 3, 10, "minecraft:bone_block", {"axis": "x"})
    for x in (11, 13):
        c.fill(x, 2, 9, x, 3, 11, "minecraft:bone_block", {"axis": "z"})
    workshop_front(c,1,2,23,18,0,7)
    for x in (4,17):
        k.bench(c,x,1,13,"north",4)
        k.fill(c,x,1,4,x+3,2,4,"minecraft:bookshelf")
        k.put(c,x,3,4,k.lantern())
        k.fill(c,x,1,7,x+3,1,7,"minecraft:jungle_planks")
    return c


def workshop_front(c,x,z,X,Z,y,h):
    for u in range(x+1,X-2,4):
        k.fill(c,u,y+2,z,u+2,y+h-2,z,"minecraft:glass_pane")
    for u in (x,X):
        for p in range(z+2,Z-2,4):
            k.fill(c,u,y+2,p,u,y+h-2,p+2,"minecraft:glass_pane")
            k.fill(c,u,y+1,p-1,u,y+h-1,p-1,"minecraft:stone_bricks")
            k.put(c,u+(1 if u==x else -1),y+h-1,p,k.lantern(True))
    for u in (x+1,X-4):
        k.fill(c,u,y+2,Z,u+2,y+3,Z,"minecraft:glass_pane")
        k.fill(c,u,y+4,Z,u+2,y+4,Z,"minecraft:stone_brick_slab")


def _paddock(sx, sz, wall_h, fence_mat):
    c = _pad(sx, wall_h + 3, sz, "minecraft:grass_block")
    for x in range(sx):
        for z in (0, sz - 1):
            c.set(x, 1, z, "minecraft:stone_bricks")
            c.fill(x, 2, z, x, wall_h, z, fence_mat)
    for z in range(sz):
        for x in (0, sx - 1):
            c.set(x, 1, z, "minecraft:stone_bricks")
            c.fill(x, 2, z, x, wall_h, z, fence_mat)
    return c


def sc_herbivore_paddock():
    c = _paddock(25, 25, 4, "minecraft:oak_fence")
    c.fill(4, 0, 4, 9, 0, 9, "minecraft:water")
    c.fill(16, 1, 16, 18, 2, 18, "minecraft:hay_block")
    c.fill(11, 1, 24, 13, 3, 24, "minecraft:air")
    r = random.Random(120610)
    for x,z in ((7,15),(16,7),(17,14)):
        k.tree(c,x,1,z,"oak",r,h=4)
    for x in (9,15):
        k.fill(c,x,1,21,x,4,21,"minecraft:jungle_log")
        k.put(c,x,5,21,k.lantern())
    k.fill(c,11,1,21,13,3,24,k.AIR)
    for z in (21,23):
        k.fill(c,10,1,z,14,3,z,"minecraft:jungle_planks")
        k.door(c,12,1,z,"minecraft:jungle_door","north")
    k.fill(c,10,4,21,14,4,24,"minecraft:jungle_slab")
    for x in (10,14):
        k.fill(c,x,1,22,x,3,24,"minecraft:glass")
    return c


def sc_carnivore_paddock():
    c = _paddock(25, 25, 8, "minecraft:iron_bars")
    for x in range(0, 25, 6):
        c.set(x, 9, 0, "minecraft:sea_lantern")
        c.set(x, 9, 24, "minecraft:sea_lantern")
    c.fill(9, 1, 24, 15, 9, 26 - 2, "minecraft:polished_deepslate")
    c.fill(11, 2, 24, 13, 6, 24, "minecraft:iron_bars")
    c.fill(10, 0, 10, 14, 0, 14, "minecraft:coarse_dirt")
    r = random.Random(120610)
    for x,z in ((7,15),(16,7),(17,14)):
        k.tree(c,x,1,z,"oak",r,h=4)
    for x in (9,15):
        k.fill(c,x,1,21,x,4,21,"minecraft:jungle_log")
        k.put(c,x,5,21,k.lantern())
    k.fill(c,11,1,21,13,3,24,k.AIR)
    for z in (21,23):
        k.fill(c,10,1,z,14,3,z,"minecraft:jungle_planks")
        k.door(c,12,1,z,"minecraft:jungle_door","north")
    k.fill(c,10,4,21,14,4,24,"minecraft:jungle_slab")
    for x in (10,14):
        k.fill(c,x,1,22,x,3,24,"minecraft:glass")
    return c


def sc_geodesic_aviary():
    c = _pad(25, 16, 25, "minecraft:moss_block")
    dome_shell(c, 12, 0, 12, 11, 14, 11, "minecraft:glass", "minecraft:polished_deepslate", clear_interior=True)
    c.fill(11, 1, 23, 13, 4, 24, "minecraft:air")
    c.fill(10, 1, 10, 14, 7, 14, "minecraft:andesite")
    c.fill(10, 8, 10, 14, 8, 14, "minecraft:hay_block")
    r = random.Random(120610)
    for x,z in ((7,15),(16,7),(17,14)):
        k.tree(c,x,1,z,"oak",r,h=4)
    for x in (9,15):
        k.fill(c,x,1,21,x,4,21,"minecraft:jungle_log")
        k.put(c,x,5,21,k.lantern())
    k.fill(c,11,1,21,13,3,24,k.AIR)
    for z in (21,23):
        k.fill(c,10,1,z,14,3,z,"minecraft:jungle_planks")
        k.door(c,12,1,z,"minecraft:jungle_door","north")
    k.fill(c,10,4,21,14,4,24,"minecraft:jungle_slab")
    for x in (10,14):
        k.fill(c,x,1,22,x,3,24,"minecraft:glass")
    return c


# ----------------------------------------------------------------- ESPAÇO

def sc_lunar_dome_colony():
    c = _pad(29, 11, 17, "minecraft:light_gray_concrete")
    for cx in (7, 21):
        dome_shell(c, cx, 0, 8, 6, 8, 6, "minecraft:light_blue_stained_glass", "minecraft:white_concrete", clear_interior=True)
    c.fill(13, 0, 7, 15, 4, 9, "minecraft:white_concrete")
    c.fill(12, 1, 8, 16, 3, 8, "minecraft:air")
    c.fill(7, 1, 14, 7, 3, 15, "minecraft:air")
    c.place_door(7, 1, 14, "minecraft:iron_door", facing="north")
    k.fill(c,11,0,7,17,4,9,"minecraft:white_concrete")
    k.clear(c,10,1,8,18,3,8)
    k.clear(c,7,1,11,7,3,15)
    k.door(c,7,1,14,"minecraft:birch_door","north")
    for x in (7,21):
        k.fill(c,x-2,1,5,x+2,1,5,"minecraft:smooth_stone")
        k.put(c,x,2,5,k.lantern())
        k.put(c,x+2,1,10,"minecraft:barrel")
        k.bench(c,x-2,1,10,"north")
        k.put(c,x,7,8,"minecraft:sea_lantern")
    return c


def sc_orbital_station_module():
    c = StructureCanvas(25, 9, 9, fill_air=False)
    for x in range(3, 22):
        for dy in range(-3, 4):
            for dz in range(-3, 4):
                d = dy * dy + dz * dz
                if d <= 10:
                    c.set(x, 4 + dy, 4 + dz, "minecraft:white_concrete" if d >= 5 else "minecraft:air")
    for x in (3, 21):
        c.fill(x, 2, 2, x, 6, 6, "minecraft:light_gray_concrete")
        c.fill(x, 3, 3, x, 5, 5, "minecraft:air")
    for x in (0, 1, 2, 22, 23, 24):
        c.fill(x, 4, 1, x, 4, 7, "minecraft:blue_stained_glass")
    for x in range(6, 20, 4):
        c.set(x, 6, 4, "minecraft:sea_lantern")
    k.fill(c,4,2,3,20,2,5,"minecraft:light_gray_concrete")
    for x in range(6,20,4):
        k.put(c,x,3,3,"minecraft:barrel")
        k.put(c,x,3,5,"minecraft:smooth_stone")
        k.put(c,x,4,5,"minecraft:glass_pane")
        k.put(c,x,4,7,"minecraft:glass")
        k.put(c,x,4,1,"minecraft:glass")
    return c


# ----------------------------------------------------------------- VEÍCULOS (cascos estáticos)

def sc_vehicle_offroad_truck():
    c = StructureCanvas(9, 5, 5, fill_air=False)
    c.fill(0, 1, 0, 8, 1, 4, "minecraft:polished_deepslate")
    for x in (1, 7):
        for z in (0, 4):
            c.set(x, 0, z, "minecraft:black_concrete")
    c.fill(5, 2, 0, 8, 3, 4, "minecraft:orange_concrete")
    c.fill(5, 3, 0, 5, 3, 4, "minecraft:light_blue_stained_glass")
    c.fill(6, 2, 1, 7, 3, 3, "minecraft:air")
    c.fill(0, 2, 0, 4, 2, 0, "minecraft:spruce_fence")
    c.fill(0, 2, 4, 4, 2, 4, "minecraft:spruce_fence")
    c.fill(5, 4, 0, 8, 4, 4, "minecraft:orange_concrete")
    k.fill(c,8,3,1,8,3,3,"minecraft:glass")
    k.clear(c,6,2,0,6,3,0)
    for z in (0,4):
        k.put(c,8,2,z,"minecraft:sea_lantern")
    return c


def sc_vehicle_prop_plane():
    c = StructureCanvas(15, 5, 13, fill_air=False)
    c.fill(2, 1, 5, 12, 2, 7, "minecraft:white_concrete")
    c.fill(9, 3, 5, 10, 3, 7, "minecraft:light_blue_stained_glass")
    c.fill(9, 2, 6, 10, 2, 6, "minecraft:air")
    c.fill(6, 2, 0, 8, 2, 12, "minecraft:white_concrete")
    c.fill(6, 2, 0, 8, 2, 0, "minecraft:red_concrete")
    c.fill(6, 2, 12, 8, 2, 12, "minecraft:red_concrete")
    c.fill(0, 2, 4, 2, 2, 8, "minecraft:white_concrete")
    c.fill(0, 3, 6, 1, 4, 6, "minecraft:red_concrete")
    c.set(13, 2, 6, "minecraft:polished_deepslate")
    for z in (4, 8):
        c.set(9, 0, z, "minecraft:black_concrete")
    c.set(2, 0, 6, "minecraft:black_concrete")
    for z in (4,8):
        k.fill(c,9,1,z,9,2,z,"minecraft:polished_deepslate")
    k.clear(c,10,2,5,10,3,5)
    return c


def sc_vehicle_cargo_boat():
    c = StructureCanvas(19, 7, 7, fill_air=False)
    for x in range(19):
        w = min(3, x // 2 + 1, (18 - x) // 2 + 1)
        c.fill(x, 0, 3 - w + 1, x, 0, 3 + w - 1, "minecraft:spruce_planks")
        c.fill(x, 1, 3 - w, x, 2, 3 + w, "minecraft:spruce_planks")
        if w >= 2:
            c.fill(x, 1, 3 - w + 1, x, 2, 3 + w - 1, "minecraft:air")
    c.fill(2, 1, 2, 5, 4, 4, "minecraft:white_concrete")
    c.fill(3, 2, 2, 4, 3, 4, "minecraft:air")
    c.fill(2, 3, 2, 2, 3, 4, "minecraft:glass")
    c.fill(9, 1, 2, 14, 2, 4, "minecraft:barrel")
    c.fill(11, 3, 3, 11, 6, 3, "minecraft:stripped_spruce_log")
    k.clear(c,5,2,3,5,3,3)
    k.put(c,4,5,3,k.lantern())
    return c


def sc_vehicle_exploration_submarine():
    c = StructureCanvas(17, 7, 7, fill_air=False)
    for x in range(1, 16):
        r = 2 if x in (1, 2, 14, 15) else 3
        for dy in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d = dy * dy + dz * dz
                if d <= r * r:
                    c.set(x, 3 + dy, 3 + dz, "minecraft:yellow_concrete" if d >= (r - 1) ** 2 else "minecraft:air")
    c.fill(14, 3, 2, 15, 4, 4, "minecraft:light_blue_stained_glass")
    c.fill(7, 6, 3, 9, 6, 3, "minecraft:polished_deepslate")
    c.set(0, 3, 3, "minecraft:polished_deepslate")
    k.fill(c,1,2,2,1,4,4,"minecraft:yellow_concrete")
    k.put(c,15,3,3,"minecraft:glass")
    k.clear(c,8,4,3,8,5,3)
    k.put(c,8,6,3,k.trapdoor("minecraft:oak_trapdoor","north"))
    for x in (4,11):
        k.put(c,x,3,0,"minecraft:glass")
        k.put(c,x,3,6,"minecraft:glass")
        k.put(c,x,5,3,"minecraft:sea_lantern")
    return c


VEHICLE_ASSEMBLY = {
    "ascension_vehicle_offroad_truck": {
        "mods": ["Create", "Create Aeronautics (Offroad)", "Sable"],
        "montagem": "Imprima o casco, substitua os 4 blocos pretos por rodas/suspensões Offroad, instale o assento e o controlador na cabine, aplique Super Glue (create:super_glue) em todo o chassi e monte pelo controlador.",
        "massa": "Centralize a carga entre os eixos e teste a suspensão primeiro com a caçamba vazia.",
        "propulsao": "Use offroad:wheel_mount e offroad:tire. Teste a tração com os dois eixos alinhados e torque baixo.",
        "controle": "Assento + controlador Offroad; teste em terreno plano antes de subir encostas.",
        "combustivel": "Conforme o motor escolhido (combustível líquido ou energia rotacional).",
        "seguranca": "Não monte dentro de claims alheios; desmonte antes de sair do mundo em multiplayer lotado.",
        "desmontagem": "Pare o veículo, use o controlador para desmontar e quebre a cola com a chave (Wrench).",
    },
    "ascension_vehicle_prop_plane": {
        "mods": ["Create", "Create Aeronautics", "Sable"],
        "montagem": "Imprima o casco, coloque a hélice/propulsor Aeronautics no bloco de nariz (polished_deepslate), assento + controle na cabine envidraçada, rodas nos 3 blocos pretos, Super Glue em tudo e monte.",
        "massa": "Substitua o concreto das asas por superfícies leves e simétricas. Confira o centro de massa antes de decolar.",
        "propulsao": "Acople aeronautics:wooden_propeller ao aeronautics:propeller_bearing e teste o sentido de rotação.",
        "controle": "Controle de voo Aeronautics; superfícies do leme (vermelho) podem receber rolamentos de controle.",
        "combustivel": "Conforme motor/propulsor escolhido.",
        "seguranca": "Teste a decolagem em pista longa (veja o schematic de aeroporto/hangar); voe com Distant Horizons desligado se o FPS cair.",
        "desmontagem": "Pouse, pare a hélice e desmonte pelo controlador.",
    },
    "ascension_vehicle_cargo_boat": {
        "mods": ["Create", "Create: High Seas", "Sable"],
        "montagem": "Imprima na água rasa ou numa doca seca, instale vela High Seas (create_high_seas) no mastro, leme na casa de comando, Super Glue no casco e monte.",
        "massa": "Distribua a carga nos dois bordos e verifique a linha de flutuação.",
        "propulsao": "Vela High Seas ou propulsor Create submerso.",
        "controle": "Monte create_high_seas:rudder na popa e teste a âncora antes de navegar.",
        "combustivel": "Vento (vela) ou energia rotacional.",
        "seguranca": "Imprima sem carga. Confira os barris e faça a primeira viagem em águas abrigadas.",
        "desmontagem": "Atraque, desmonte pelo timão e quebre a cola.",
    },
    "ascension_vehicle_exploration_submarine": {
        "mods": ["Create", "Create: Deep Seas", "Sable"],
        "montagem": "Imprima numa doca seca (schematic ascension_submarine_drydock), instale propulsor Deep Seas na popa (polished_deepslate), lastro e controle Deep Seas no interior, Super Glue no casco selado e monte antes de inundar a doca.",
        "massa": "Instale ballast_tank e ballast_vent aos pares na proa e na popa. Teste a emersão antes de levar carga.",
        "propulsao": "Monte create_submarine:submarine_propeller na popa. Confira a rotação antes de soltar as amarras.",
        "controle": "Instale create_submarine:sonar na cabine e create_submarine:oxygene_diffuser no compartimento vedado.",
        "combustivel": "Energia rotacional/elétrica conforme o propulsor.",
        "seguranca": "Use o traje do Deep Seas e leve oxigênio de reserva. Confira a escotilha em água rasa.",
        "desmontagem": "Volte à doca seca, esvazie a água se necessário e desmonte pelo console.",
    },
}


P12_SCHEMATIC_SPECS = [
    ("ascension_modern_house", "Casa Moderna", "Casa de dois andares com terraço e piscina.", "static_building", sc_modern_house),
    ("ascension_manor_mansion", "Mansão Senhorial", "Mansão de dois andares com pórtico, escadaria e biblioteca.", "static_building", sc_manor_mansion),
    ("ascension_apartment_block", "Prédio de Apartamentos", "Bloco de quatro andares com poço de escada.", "static_building", sc_apartment_block),
    ("ascension_train_station", "Estação Ferroviária", "Plataforma coberta com duas vias e edifício de bilheteria.", "static_building", sc_train_station),
    ("ascension_arch_bridge", "Ponte em Arco", "Ponte de pedra de 33 blocos com guarda-corpo e iluminação.", "static_building", sc_arch_bridge),
    ("ascension_public_park", "Praça e Parque Público", "Parque com fonte, árvores, bancos e postes.", "static_building", sc_public_park),
    ("ascension_modular_factory", "Fábrica Modular", "Galpão com telhado dente-de-serra e portão largo para linhas Create.", "static_building", sc_modular_factory),
    ("ascension_logistics_warehouse", "Armazém Logístico", "Armazém com três docas e porta-paletes.", "static_building", sc_logistics_warehouse),
    ("ascension_electronics_lab", "Laboratório de Eletrônica", "Sala limpa dividida para AE2, RS2 e computação.", "static_building", sc_electronics_lab),
    ("ascension_scenic_reactor_hall", "Usina Cenográfica", "Salão com cúpula de contenção para abrigar reatores Mekanism/Extreme Reactors.", "static_building", sc_scenic_reactor_hall),
    ("ascension_greenhouse", "Estufa", "Estufa abobadada com canteiros irrigados.", "static_building", sc_greenhouse),
    ("ascension_farm_barn", "Celeiro e Fazenda", "Celeiro com baias e portões duplos.", "static_building", sc_farm_barn),
    ("ascension_airport_terminal", "Terminal de Aeroporto", "Terminal envidraçado, torre de controle e faixa de pista.", "static_building", sc_airport_terminal),
    ("ascension_large_hangar", "Hangar Grande", "Hangar em arco de 31×27 para aeronaves Aeronautics.", "static_building", sc_large_hangar),
    ("ascension_port_warehouse", "Armazém Portuário", "Píer sobre estacas com armazém e guindaste.", "static_building", sc_port_warehouse),
    ("ascension_submarine_drydock", "Doca Seca de Submarinos", "Câmara 15×7×29 com comporta e berços para submarinos Deep Seas.", "static_building", sc_submarine_drydock),
    ("ascension_underwater_habitat", "Habitat Subaquático", "Cúpula com entrada por moonpool. Drene e confira a vedação.", "static_building", sc_underwater_habitat),
    ("ascension_aquarium", "Aquário", "Pavilhão com dois tanques de exibição.", "static_building", sc_aquarium),
    ("ascension_park_visitor_center", "Centro de Visitantes", "Rotunda original com escultura de fósseis.", "static_building", sc_park_visitor_center),
    ("ascension_herbivore_paddock", "Recinto de Herbívoros", "Cercado 25×25 com lago e feno.", "static_building", sc_herbivore_paddock),
    ("ascension_carnivore_paddock", "Recinto de Carnívoros", "Recinto 25×25 com muro de 8 blocos, iluminação e portão reforçado.", "static_building", sc_carnivore_paddock),
    ("ascension_geodesic_aviary", "Aviário Geodésico", "Cúpula de vidro 25×25 com rocha de ninhos.", "static_building", sc_geodesic_aviary),
    ("ascension_lunar_dome_colony", "Colônia Lunar/Marciana", "Duas cúpulas ligadas por túnel; vede e adicione Oxygen Distributor.", "static_building", sc_lunar_dome_colony),
    ("ascension_orbital_station_module", "Módulo de Estação Orbital", "Módulo cilíndrico com escotilhas e painéis.", "static_building", sc_orbital_station_module),
    ("ascension_vehicle_offroad_truck", "Casco de Caminhonete Offroad", "Casco estático. Instale controles e propulsão manualmente e teste em área isolada.", "vehicle_shell", sc_vehicle_offroad_truck),
    ("ascension_vehicle_prop_plane", "Casco de Avião a Hélice", "Casco estático. Instale controles e propulsão manualmente e teste em área isolada.", "vehicle_shell", sc_vehicle_prop_plane),
    ("ascension_vehicle_cargo_boat", "Casco de Barco de Carga", "Casco estático. Instale controles e propulsão manualmente e teste em área isolada.", "vehicle_shell", sc_vehicle_cargo_boat),
    ("ascension_vehicle_exploration_submarine", "Casco de Submarino de Exploração", "Casco estático. Instale controles e propulsão manualmente e teste em área isolada.", "vehicle_shell", sc_vehicle_exploration_submarine),
]

def printable(builder):
    def build():
        c = builder()
        for pos,(block,props,nbt) in list(c.blocks.items()):
            if nbt:
                raise ValueError(f"Dados de entidade em {builder.__name__} {pos}")
            if block == k.AIR:
                del c.blocks[pos]
        return k.finish(c)
    return build


P12_SCHEMATIC_SPECS = [(sid,title,desc,kind,printable(builder))
                       for sid,title,desc,kind,builder in P12_SCHEMATIC_SPECS]
