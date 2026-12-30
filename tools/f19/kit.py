"""Blocos de produção, kits orientáveis e catálogo de funções do Core."""
import re
from structures_p12.jigsaw_preview import rot_pos, rot_props

ROLES = {
    'genética': 'jurassicreborn|fossil|embryo|incubat',
    'energia': 'generator|battery|capacitor|solar|turbine|powah|alternator',
    'logística': 'hopper|chute|conveyor|belt|funnel|depot|storage|drawer|crate|barrel|chest|pipe|tank',
    'computação': 'computercraft|advancedperipherals|^ae2:|refinedstorage|monitor|terminal',
    'espaço': 'ad_astra|adastraplanets|cosmowarp|rocketnautics|oxygen',
    'veículos': 'aeronautics|submarine|offroad|propeller|railways|track|flight_control|rudder',
    'máquinas': 'mekanism|industrial|oritech|pneumatic|enderio|^create:|actuallyadditions',
    'fachada': 'brick|pillar|panel|siding|cladding|concrete|facade|wall|chipped|rechiseled',
    'piso': 'tile|floor|path|paving|catwalk|planks',
    'cobertura': 'roof|gutter|shingle', 'aberturas': 'door|window|glass|shutter',
    'luz': 'light|lamp|lantern|chandelier', 'segurança': 'fence|gate|securitycraft|alarm',
    'mobiliário': 'handcrafted|furniture|refurbished|cabinet|table|chair|sofa|bench|desk',
    'agricultura': 'farm|crop|seed|sprinkler|compost|beehive',
    'magia': 'botania|ars_nouveau|occultism|mana|arcane|altar',
    'pesquisa': 'analy|detector|sensor|lab_|microscope|telescope|research'
}
PATTERNS = [(k, re.compile(v)) for k,v in ROLES.items()]


def roles(block):
    return [k for k, pattern in PATTERNS if pattern.search(block)]


def module(canvas, origin, width, depth, cells, turns=0):
    """Rotate a north-facing kit as a unit. Never overwrite occupied cells."""
    ox, oy, oz = origin
    pending = {}
    for x,y,z,block,props in cells:
        if not (0 <= x < width and 0 <= z < depth):
            raise ValueError((x,y,z))
        rx,rz = rot_pos(x,z,width,depth,turns % 4)
        pos = ox+rx,oy+y,oz+rz
        if (pos in pending or canvas.blocks.get(pos,('minecraft:air',))[0] != 'minecraft:air'
                or not (0 <= pos[0] < canvas.sx and 0 <= pos[1] < canvas.sy and 0 <= pos[2] < canvas.sz)):
            raise ValueError(f'Colisão ou limite em {pos}')
        pending[pos] = block,rot_props(props, turns % 4)
    for pos,(block,props) in pending.items():
        canvas.set(*pos,block,props)


def service_bay(c, origin, equipment, turns=0):
    """Recessed workshop facade with a clear aisle in front of the machine."""
    cells = [(x,y,2,'create:industrial_iron_block',{}) for x in (0,4) for y in range(4)]
    cells += [(x,3,1,'minecraft:smooth_stone_slab',{'type':'top'}) for x in range(5)]
    cells += [(x,y,2,'minecraft:cyan_stained_glass',{}) for x in range(1,4) for y in range(3)]
    cells += [(1,0,1,*equipment),(3,0,1,'create:depot',{}),(2,3,2,'minecraft:sea_lantern',{})]
    module(c,origin,5,3,cells,turns)


# Hand-off presets for builders. No stored contents, energy or block-entity data.
# Facing north leaves the service aisle at z=0. Operators supply power and wiring.
STATIONS = {
    'samples': ['jurassicreborn:cleaning_station','computercraft:computer_normal','computercraft:monitor_normal'],
    'genetics': ['jurassicreborn:fossil_cleaner','jurassicreborn:dna_extractor','jurassicreborn:incubator'],
    'control': ['computercraft:computer_normal','computercraft:monitor_normal','ae2:drive'],
    'life_support': ['ad_astra:oxygen_loader','ad_astra:oxygen_distributor'],
    'marine': ['create_submarine:sonar','create_submarine:ballast_tank'],
    'workshop': ['mekanism:crusher','mekanism:enrichment_chamber','mekanism:energized_smelter'],
    'kitchen': ['refurbished_furniture:light_stove','minecraft:smoker','minecraft:barrel'],
}


def station(c, origin, kind, states, turns=0):
    """Equipment row with front and rear access. External wiring is manual."""
    cells=[]
    ids=STATIONS[kind]
    for x,block in enumerate(ids):
        props=states[block]
        placement={k:v for k,v in [('facing','north'),('face','floor'),('powered','false'),
                                    ('active','false'),('lit','false'),('waterlogged','false')]
                   if v in props.get(k,[])}
        cells.append((x,0,1,block,placement))
        for z in (0,2):
            for y in (0,1):
                cells.append((x,y,z,'minecraft:air',{}))
    module(c,origin,len(ids),3,cells,turns)
    return list(ids)
