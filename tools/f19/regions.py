"""Local freight corridors. Run with python3 tools/f19/regions.py."""
import random
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from f19.catalog import OUT, read, ROOT, DATA, RECORDS, save, compile_records, EMPTY, AIR
from f19.kit import service_bay, station
from assentar import assentar
from nbt_lib import StructureCanvas, write_gzip_nbt
from structures_p12.common import place_jigsaw
from structures_p12 import kit as k
from structures_p12.interiors import Room, furnish

STEEL='create:industrial_iron_block'
DECK='minecraft:polished_andesite'
LIGHT='minecraft:sea_lantern'
POLE='immersiveengineering:steel_scaffolding_standard'
GATE='ascension:p19_link_gate'
PREFIX='p19_link_'
# Title, optional organizational label, surfaces, four sockets, era, spacing.
REGIONS={
    'industrial':('Corredor das Fundições','Ascension Industries',
        'minecraft:plains minecraft:savanna regions_unexplored:dry_bushland biomesoplenty:dryland biomesoplenty:grassland',
        ['works','power','town','dock'],4,78),
    'science':('Campus da Serra','Aether Institute',
        'minecraft:meadow regions_unexplored:highland_fields biomesoplenty:field bloomingnature:cold_grassland',
        ['school','dish','lab','pad'],5,86),
    'rural':('Linha dos Celeiros','',
        'minecraft:plains minecraft:sunflower_plains regions_unexplored:prairie regions_unexplored:barley_fields biomesoplenty:pasture biomesoplenty:prairie bloomingnature:cypress_fields',
        ['town','mill','farm','silo'],3,60),
    'coast':('Cais do Canal','Abyssal Research',
        'minecraft:beach regions_unexplored:grassy_beach regions_unexplored:gravel_beach biomesoplenty:gravel_beach',
        ['town','dock','beacon','yard'],4,76),
    'genesis':('Ramal da Reserva','Genesis Corporation',
        'minecraft:sparse_jungle regions_unexplored:sparse_rainforest biomesoplenty:tropics biomesoplenty:lush_savanna',
        ['reserve','lab','pad','dock'],5,96),
}
# North-facing equipment, room and actual usage in the satellite.
LOTS={
    'works':('Oficina de britagem','workshop',k.INDUSTRIAL_STEEL,'mekanism:crusher','flint'),
    'power':('Subestação térmica','generator',k.INDUSTRIAL_STEEL,'mekanismgenerators:heat_generator','redstone'),
    'town':('Casa do chefe da linha','living',k.BRICK_TOWNHOUSE,'create:depot','bread'),
    'school':('Escola técnica','classroom',k.CIVIC_STONE,'computercraft:computer_normal','book'),
    'dish':('Posto de radioastronomia','control',k.MODERN_OFFICE,'computercraft:computer_normal','copper_ingot'),
    'lab':('Triagem de fósseis','lab',k.LAB_CLEAN,'jurassicreborn:fossil_cleaner','bone'),
    'mill':('Moinho de cereais','storage',k.TIMBER_MEDIEVAL,'create:millstone','wheat'),
    'farm':('Horta e empacotamento','shop',k.TIMBER_MEDIEVAL,'create:depot','carrot'),
    'silo':('Silos de grãos','storage',k.INDUSTRIAL_STEEL,'create:millstone','wheat_seeds'),
    'beacon':('Farolete de aproximação','office',k.CIVIC_STONE,'create:gearbox','lantern'),
    'reserve':('Posto de manejo','clinic',k.TROPICAL_PARK,'jurassicreborn:feeder','apple'),
    'pad':('Heliponto de apoio','control',k.MODERN_OFFICE,'create:encased_fan','compass'),
    'dock':('Terminal de barcaças','storage',k.INDUSTRIAL_STEEL,'create:mechanical_pump','string'),
    'yard':('Dique de reparos','workshop',k.INDUSTRIAL_STEEL,'create:gearbox','iron_nugget'),
}


def export(key,c,title,kind,eq,manual,**extra):
    slug=PREFIX+key
    plan=kind=='schematic'
    path=ROOT/f'pack/schematics/ascension_{slug}.nbt' if plan else DATA/f'structure/{slug}.nbt'
    c=k.finish(c)
    k_corte=assentar(slug,c)
    write_gzip_nbt(path,c.to_nbt())
    if not plan:
        loc='ascension:'+slug
        el=dict(element_type='minecraft:single_pool_element',location=loc,projection='rigid',processors=EMPTY)
        save(DATA/f'worldgen/template_pool/{slug}.json',dict(name=loc,fallback=EMPTY,elements=[dict(weight=1,element=el)]))
    record=dict(id=slug,title=title,kind=kind,category='infraestrutura',function=title,organization='',
        dimension='minecraft:overworld',biomes=[],era=3,equipment=eq,decoration=[STEEL],
        recoverable=[] if plan else eq,recovery='Conferir ferramenta no Jade. Desligar e testar a reinstalação.' if not plan else 'Construção com materiais próprios.',
        manual=manual,compatibility='Core · operação e Schematicannon pendentes',validation='pendente')
    record.update(extra)
    if k_corte:
        record['placement']=dict(record['placement'],ground=record['placement']['ground']-k_corte,assentado=True)
    save(RECORDS/f'{slug}.json',record)


def lot(key):
    title,room,style,machine,item=LOTS[key]
    rng=random.Random(key)
    c=StructureCanvas(25,23,29,fill_air=True)
    c.fill(0,0,0,24,2,28,'minecraft:stone')
    c.fill(0,3,0,24,3,28,'minecraft:grass_block')
    c.fill(10,3,0,14,3,15,DECK)
    c.fill(2,3,3,22,3,5,DECK)
    place_jigsaw(c,12,4,0,'north_up',GATE,EMPTY,EMPTY)
    k.street_lamp(c,21 if key=='pad' else 9,3,2)
    k.bench(c,15,4,4,'north',3)
    k.planter(c,17,4,1,4,2,rng)
    wide=key in ('town','school','lab','works','mill')
    x=3 if wide else 9
    z=9 if wide else 15
    b=k.Building(c,x,z,22,25,3,1,5,style,rng)
    b.shell()
    b.windows(pattern='bay' if wide else 'ribbon')
    b.entrance('north',12)
    if key in ('town','farm','mill'):
        b.pitched_roof()
    else:
        b.flat_roof(details=False)
    furnish(Room(c,x+1,z+2,14,23,4,4,kind=room,rng=rng,doors=[(12,z)]),LIGHT)
    # Keep the main route clear. No machine NBT, disconnected equipment.
    c.fill(11,4,z+1,12,6,20,AIR)
    c.fill(12,4,19,20,6,20,AIR)
    props={} if machine in ('create:depot','create:gearbox','create:millstone','jurassicreborn:fossil_cleaner') else {'facing':'north'}
    service_bay(c,(16,4,21),(machine,props))
    c.place_loot_chest(15,4,21,'ascension:chests/'+PREFIX+key)
    save(DATA/f'loot_table/chests/{PREFIX+key}.json',dict(type='minecraft:chest',pools=[
        dict(rolls=2,entries=[dict(type='minecraft:item',name='minecraft:'+v) for v in (item,'paper','torch')])]))
    equipment={machine,'create:depot'}
    if key in ('lab','school','works'):
        # Secondary wing, accessed through the central aisle. A separate dry
        # bench faces the projection screen, leaving both ends walkable.
        if key=='lab':
            equipment.update(station(c,(16,4,11),'samples',read(OUT/'states.json'),2))
            c.fill(5,4,12,5,5,16,'minecraft:bookshelf')
            c.fill(6,4,17,8,4,17,'minecraft:smooth_quartz')
            for x in (6,8):
                c.set(x,5,17,'minecraft:flower_pot')
            c.set(7,5,17,'minecraft:skeleton_skull')
        elif key=='school':
            c.fill(16,5,10,20,6,10,'minecraft:green_concrete')
            c.fill(16,4,11,17,4,11,'minecraft:lectern',{'facing':'south'})
        else:
            c.fill(16,4,11,20,4,11,'create:andesite_casing')
            c.fill(16,5,11,20,5,11,'create:shaft',{'axis':'x'})
            equipment.add('create:shaft')
        for x in (16,19):
            for z in (14,17):
                c.set(x,4,z,'handcrafted:oak_table')
                c.set(x,4,z+1,'handcrafted:oak_chair',{'facing':'north'})
                c.set(x,7,z,LIGHT)
        c.fill(14,4,10,14,6,13,'minecraft:light_gray_stained_glass')
        c.fill(14,4,17,14,6,18,'minecraft:light_gray_stained_glass')
        c.fill(16,4,5,20,4,5,'minecraft:polished_andesite')
        k.bench(c,16,5,5,'north',4)
    if key in ('silo','power','works','mill'):
        for a in (3,8) if not wide else (5,):
            k.tank(c,a,4,14,9 if not wide else 4,2,STEEL,'minecraft:yellow_terracotta',DECK)
        if not wide:
            c.fill(3,13,9,8,13,9,'minecraft:polished_deepslate')
    elif key=='beacon':
        k.tank(c,4,4,15,12,3,'minecraft:white_concrete','minecraft:red_concrete',DECK)
        k.tank(c,4,16,19,12,2,'minecraft:glass',None,STEEL)
        c.fill(4,16,12,4,18,12,LIGHT)
        c.fill(4,20,12,4,21,12,'minecraft:lightning_rod')
    elif key=='pad':
        for i in range(1,12):
            for j in range(2,13):
                distance=(i-6)**2+(j-7)**2
                if distance<=28:
                    c.set(i,3,j,'minecraft:white_concrete' if distance>=22 or (j in range(5,10) and (i in (4,8) or j==7)) else 'minecraft:gray_concrete')
        for a in (2,10):
            for d in (3,11):
                c.set(a,3,d,LIGHT)
        c.fill(13,3,3,19,3,4,DECK)
    elif key=='dish':
        c.fill(5,4,10,5,10,10,POLE)
        for i in range(-4,5):
            for j in range(-4,5):
                if i*i+j*j<=17:
                    c.set(5+i,11+(i*i+j*j)//8,10+j,'minecraft:white_concrete')
        c.fill(5,12,10,5,15,10,'minecraft:iron_bars')
        c.set(5,16,10,LIGHT)
    elif key in ('dock','yard'):
        c.fill(1,1,8,6,3,28,'minecraft:water' if key=='dock' else AIR)
        c.fill(7,3,7,8,3,28,'minecraft:spruce_planks')
        c.fill(8,4,11,8,12,11,POLE)
        c.fill(2,12,11,10,13,11,'minecraft:yellow_concrete')
        c.fill(3,8,11,3,11,11,'minecraft:chain')
        c.set(3,7,11,STEEL)
        k.crate_stack(c,9,4,10,rng)
    elif key in ('farm','reserve'):
        for i in range(1,8):
            for j in range(8,26):
                if i in (1,7) or j in (8,25):
                    c.set(i,4,j,'minecraft:oak_fence')
                elif key=='farm':
                    c.set(i,3,j,'minecraft:water' if i==4 else 'minecraft:farmland')
                    if i!=4:
                        c.set(i,4,j,'minecraft:wheat',{'age':str(rng.randrange(4,8))})
        c.set(7,4,12,'minecraft:oak_fence_gate',{'facing':'east'})
        if key=='reserve':
            k.tree(c,4,4,20,rng=rng,h=5)
    else:
        k.tree(c,5,4,4,rng=rng,h=4)
    export(key,c,title,'piece',sorted(equipment),['Verificar a alimentação e a frente da bancada.'],
           era=max(v[4] for v in REGIONS.values() if key in v[3]))


def artery(key):
    title,org,biomes,ports,era,spacing=REGIONS[key]
    c=StructureCanvas(89,15,25,fill_air=True)
    c.fill(0,0,0,88,3,24,'minecraft:stone')
    c.fill(0,4,0,88,4,24,DECK)
    for x in range(89):
        c.fill(x,4,9,x,4,17,'minecraft:packed_mud' if key=='rural' else 'minecraft:gray_concrete')
        if x%6<3 and key!='rural':
            c.set(x,4,13,'minecraft:white_concrete')
        c.set(x,4,3,'minecraft:gravel')
        c.set(x,5,3,'minecraft:rail',{'shape':'east_west'})
        if x%12==5:
            k.street_lamp(c,x,4,19)
        if x in (16,72):
            for a in (x-2,x,x+2):
                c.fill(a,4,9,a,4,17,'minecraft:white_concrete')
    for slot,(x,z,face) in zip(ports,[(16,0,'north'),(72,0,'north'),(16,24,'south'),(72,24,'south')]):
        place_jigsaw(c,x,5,z,face+'_up','ascension:p19_link_exit',GATE,'ascension:'+PREFIX+slot)
    # Cut-and-cover rail gallery under a landscaped embankment, open portals at both ends.
    if key in ('science','industrial'):
        for x in range(33,56):
            rib=x%5==3 or x==55
            for z in (0,6):
                c.fill(x,5,z,x,10,z,STEEL if rib else 'minecraft:stone_bricks')
            c.fill(x,10,1,x,10,5,STEEL if rib else DECK)
            if rib:
                c.set(x,10,3,LIGHT)
            c.fill(x,11,0,x,11,6,'minecraft:grass_block')
            if x%4:
                c.set(x,12,4,'minecraft:short_grass')
    else:
        for x in range(35,54):
            c.fill(x,1,0,x,3,24,'minecraft:water')
            if x in (36,44,52):
                for z in (1,5,9,17,22):
                    c.fill(x,1,z,x,3,z,'minecraft:stone_bricks')
            for z in (0,6,20,24):
                c.set(x,3,z,STEEL)
                c.set(x,5,z,'minecraft:iron_bars')
    # Two loading platforms, lamps, freight and a covered passenger stop.
    for a in (3,76):
        for x in (a,a+8):
            c.fill(x,5,7,x,9,7,POLE)
        c.fill(a,9,5,a+8,9,8,STEEL)
        c.fill(a+1,9,6,a+7,9,6,'minecraft:cyan_stained_glass')
        c.set(a+4,9,6,LIGHT)
        k.bench(c,a+2,5,7,'north',3)
        c.set(a+6,5,6,'create:depot')
    export(key,c,title,'natural',['create:depot'],['Via de vagonetes. Prolongar nas duas pontas, mantendo a bitola e a altura.'],
        category='região '+dict(science='científica',coast='costeira',genesis='Genesis').get(key,key),
        era=era,organization=org,biomes=biomes.split(),
        validation={'rural':'colocado','industrial':'visual'}.get(key,'pendente'),
        placement=dict(mode='coast' if key=='coast' else 'land',ground=4,spacing=spacing,depth=2,radius=64))


def ramp():
    # One-block rise per eight blocks. All rails sit on a full block and
    # the road ascends in half-block steps. Both ends meet the local cross-section.
    c=StructureCanvas(17,10,25)
    for x in range(17):
        y=2+int(x>=5)+int(x>=13)
        c.fill(x,0,0,x,y,24,'minecraft:stone_bricks')
        c.fill(x,y,0,x,y,24,DECK)
        c.fill(x,y,9,x,y,17,'minecraft:gray_concrete')
        rise=x in (4,12)
        if rise:
            c.fill(x,y+1,9,x,y+1,17,'minecraft:smooth_stone_slab',{'type':'bottom'})
        c.set(x,y+1,3,'minecraft:rail',{'shape':'ascending_east' if rise else 'east_west'})
        for edge in (0,24):
            c.set(x,y,edge,STEEL)
            c.set(x,y+1,edge,'minecraft:iron_bars')
    export('ramp',c,'Rampa de acesso ao ramal','schematic',['minecraft:rail'],[
        'Alinhar o primeiro piso Y=2 com a estrada existente. A saída em X=16 fica dois blocos acima.',
        'Liberar cinco blocos de altura e apoiar toda a base. Via de vagonetes em Z=3.',
        'Subidas voltadas para leste em X=4 e X=12. Reassentar trilhos após imprimir se necessário.'])


def plan(key,title):
    c=StructureCanvas(17,13,17)
    for x in range(17):
        c.fill(x,4,0,x,4,16,DECK)
        c.fill(x,4,8,x,4,14,'minecraft:gray_concrete')
        if x%6<3:
            c.set(x,4,11,'minecraft:white_concrete')
        c.set(x,5,3,'create:track',{'shape':'xo','turn':'false','waterlogged':'false'})
        for z in (0,6,16):
            c.set(x,3,z,STEEL)
            if key=='viaduct':
                c.set(x,5,z,'minecraft:iron_bars')
                if x in (1,8,15):
                    c.fill(x,0,z,x,2,z,'minecraft:stone_bricks')
            else:
                c.fill(x,5,z,x,11,z,STEEL if x%4==0 else 'minecraft:stone_bricks')
        if key=='gallery':
            c.fill(x,11,0,x,11,16,DECK)
            if x%4==0:
                for z in (3,11):
                    c.set(x,11,z,LIGHT)
    export(key,c,title,'schematic',['create:track'],[
        'Alinhar em X, piso Y=4. Repetir a cada 17 blocos e apoiar as bases em solo firme.',
        'Escavar e drenar antes de imprimir. Liberar o vão de Y=5 a 10.',
        'Confirmar 17 create:track em Z=3, Y=5. Reassentar com Create no eixo X se a rede não conectar.',
        'Linha de trem independente. Para integrar ao ramal de vagonetes, trocar a via inteira e ampliar os portais conforme o veículo.'])


if __name__=='__main__':
    for key in LOTS:
        lot(key)
    for key in REGIONS:
        artery(key)
    ramp()
    plan('viaduct','Viaduto rodoferroviário')
    plan('gallery','Galeria rodoferroviária')
    compile_records(write=True)
