"""Check generated resources and the first Star without cultivation or boss drops."""
import argparse
from collections import Counter
from pathlib import Path
import json
import sys

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base/'generate'))
from processes import NATURAL, DOMAINS, PARTS, key, metal, processes, ALLOYS, MACHINES, PRODUCTION_ROUTES

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--generated', type=Path, default=base/'build/generated')
parser.add_argument('--registry', type=Path, help='snapshot local com a lista minecraft:item')
args = parser.parse_args()
root = args.generated
assets = root/'assets/ascensioncore'
read = lambda p: json.loads(p.read_text())
catalog = read(root/'ascensioncore/catalog.json')
ids = catalog['items']+catalog['blocks']+list(MACHINES)+['prospector','modification_station']
assert len(ids)==len(set(ids))
for path in root.rglob('*.json'):
    read(path)
for name in ids:
    assert (assets/f'models/item/{name}.json').exists(),name
    for locale in ['pt_br','en_us']:
        assert any(k.endswith('.'+name) for k in read(assets/f'lang/{locale}.json')),name
jobs = processes()
assert jobs == read(root/'ascensioncore/processes.json')
assert len({j['id'] for j in jobs}) == len(jobs) == 50 + len(read(root/'ascensioncore/modules.json'))
for j in jobs:
    assert 0<len(j['inputs'])<=9 and 0<j['power']<=2048 and j['count']>0
    for item in j['inputs']+[j['result'],j['sample']]:
        if item and item.startswith('ascensioncore:'):
            assert (assets/('models/item/'+item.split(':')[1]+'.json')).is_file(), item
series = [j for j in jobs if j['id'].endswith('_series')]
assert {j['result'] for j in series} == {key('resonant_casing'), key('induction_coil')}
for j in series:
    assert j['sample'] == key('ascension_insignia') and j['sample'] not in j['inputs']
    assert j['machine'] == 'ascension_fabricator' and j['count'] == 4
    assert j['ticks'] * j['power'] == 245760
# The controller accepts supersets. No complete recipe may shadow another.
for j in jobs:
    needed = set(j['inputs']) | ({j['sample']} if j['sample'] else set())
    for other in jobs:
        if other is j or j['machine'] != other['machine']:
            continue
        assert not (set(other['inputs']) <= needed and
                    (not other['sample'] or other['sample'] in needed)), (j['id'], other['id'])
for m in NATURAL:
    sources=[j for j in jobs if j['result']==key(metal(m))]
    assert len(sources)==2 and all(j['sample']==key(m+'_sample') for j in sources)
    assert key('raw_'+m) in sources[0]['inputs']
for a in ALLOYS:
    if a=='ascension_alloy':
        continue
    mix=read(root/f'data/ascensioncore/recipe/mixing/{a}.json')
    job=next(j for j in jobs if j['id']==a)
    assert [i['item'] for i in mix['ingredients']]==job['inputs']
    assert mix['results']==[{'id':job['result'],'count':job['count']}]
    for item in job['inputs']:
        if not item.startswith(('ascensioncore:', 'minecraft:')):
            assert {'type':'neoforge:item_exists','item':item} in mix['neoforge:conditions']
for name, variant, count, inputs in PRODUCTION_ROUTES:
    recipe = read(root/f'data/ascensioncore/recipe/{name}{variant}.json')
    assert recipe['result'] == {'id':key(name), 'count':count}
    assert recipe['ingredients'] == [{'item':key(item)} for item in inputs]
for recipe in (root/'data/ascensioncore/recipe').glob('*_unpack.json'):
    un=read(recipe)
    packed=un['ingredients'][0]['item'].split(':')[1]
    compact=read(recipe.parent/(packed+'.json'))
    assert compact['ingredients']==[{'item':un['result']['id']}]*un['result']['count']
    assert compact['result']=={'id':key(packed),'count':1}
# Pick industrial alternatives where available, tracking leftover batches.
routes={}
for job in jobs:
    if not job['id'].endswith('_cultured'):
        routes.setdefault(job['result'], job)
stock, cost, samples=Counter(), Counter(), set()
def produce(item, stack=()):
    assert item not in stack, stack
    if stock[item]:
        stock[item]-=1
    elif item in routes:
        j=routes[item]
        if j['sample']:
            samples.add(j['sample'])
        for source in j['inputs']:
            produce(source, stack+(item,))
        cost['FE']+=j['power']*j['ticks']
        stock[item]+=j['count']-1
    else:
        assert not item.startswith('ascensioncore:') or item.startswith('ascensioncore:raw_'),item
        cost[item]+=1
produce(key('ascension_star'))
assert samples=={key(m+'_sample') for m in [*NATURAL,'ascension']}
assert all(cost[key('raw_'+m)] for m in NATURAL)
print(len(ids),'core entries,',len(jobs),'batches. First Star excluding infrastructure:',dict(cost))
# Validate gear, crafting recipes, generated item models, armour and cross-mod assets.
models = {p.stem for p in (assets/'models/item').glob('*.json')}
all_items = {key(name) for name in models}
assert set(ids) < models
for code in ('pt_br', 'en_us'):
    translations=read(assets/f'lang/{code}.json')
    for n in models:
        assert any(f'{prefix}.ascensioncore.{n}' in translations for prefix in ('item','block')),n
for model in (assets/'models').rglob('*.json'):
    obj=read(model)
    for texture in obj.get('textures',{}).values():
        if texture.startswith('ascensioncore:'):
            assert texture.startswith(('ascensioncore:item/','ascensioncore:block/')), (model,texture)
            assert (assets/('textures/'+texture.split(':')[1]+'.png')).is_file(),texture
    if obj.get('parent','').startswith('ascensioncore:'):
        assert (assets/('models/'+obj['parent'].split(':')[1]+'.json')).is_file(),model
for r in (root/'data/ascensioncore/recipe').rglob('*.json'):
    obj=read(r)
    if 'pattern' in obj:
        assert set(''.join(obj['pattern']))-{' '}==set(obj['key']),r
    for part in [*obj.get('ingredients',[]),*obj.get('key',{}).values(),obj.get('result',{})]:
        item=part.get('item',part.get('id',''))
        if item.startswith('ascensioncore:'):
            assert item in all_items,(r,item)
for name in models-set(ids):
    assert (root/f'data/ascensioncore/recipe/{name}.json').exists(),name
for name in ('ascension_'+part for part in ('sword','pickaxe','axe','shovel','hoe','multitool','helmet','chestplate','leggings','boots')):
    r=read(root/f'data/ascensioncore/recipe/{name}.json')
    assert r['key']['I']['item']==key('ascension_insignia') and ''.join(r['pattern']).count('I')==1,name
assert len(list((assets/'textures/models/armor').glob('*.png')))==18
print(len(models),'unique item models and both locales, 18 worn textures, post-Star gates')

if args.registry:
    registered = set(read(args.registry)['minecraft:item']) | all_items
    required = {item for j in jobs for item in [*j['inputs'], j['result'], j['sample']] if item}
    def direct_items(value):
        if isinstance(value, list):
            for entry in value:
                yield from direct_items(entry)
        elif 'item' in value:
            yield value['item']

    for path in (root/'data/ascensioncore/recipe').rglob('*.json'):
        recipe = read(path)
        for ingredient in [*recipe.get('ingredients', []), *recipe.get('key', {}).values()]:
            required.update(direct_items(ingredient))
    missing = required - registered
    assert not missing, missing
    print(len(required), 'explicit item IDs matched to the catalog or registry snapshot')

from gear import SUITS, TOOLS, ARMOR, CLASSIC_FAMILIES, ACCESSORIES
from gear_art import tool_sprite
from mineral_models import FORMS
import struct

def dimensions(path):
    head=path.read_bytes()[:26]
    assert head[:8]==b'\x89PNG\r\n\x1a\n' and head[24:26]==bytes([8,6]),path
    return struct.unpack('>II',head[16:24])

assert len(CLASSIC_FAMILIES)==8 and len(SUITS)==9 and len(TOOLS)==44
for suit in CLASSIC_FAMILIES:
    for part in ('pickaxe','axe','shovel','hoe','sword',*ARMOR):
        n='abyssal_salvage_pick' if (suit,part)==('abyssal','pickaxe') else suit+'_'+part
        recipe=read(root/f'data/ascensioncore/recipe/{n}.json')
        assert recipe['result']['id']==key(n) and recipe['key']['L']['item']==key(SUITS[suit][2])
        assert n in models and dimensions(assets/f'textures/item/{n}.png')==(16,16)
for suit in SUITS:
    for layer in (1,2):
        assert dimensions(assets/f'textures/models/armor/{suit}_layer_{layer}.png')==(64,32)
solids=set()
def verify_solid(name,model,texture,max_parts=30):
    assert set(model['display'])=={'gui','ground','fixed','firstperson_righthand','firstperson_lefthand',
                                  'thirdperson_righthand','thirdperson_lefthand'}
    for view in ('firstperson','thirdperson'):
        assert model['display'][view+'_lefthand']==model['display'][view+'_righthand']
    assert model['textures']['surface']==f'ascensioncore:item/{texture}'
    assert dimensions(assets/f'textures/item/{texture}.png')==(16,16)
    assert 10<=len(model['elements'])<=max_parts
    for box in model['elements']:
        assert all(0<=a<b<=16 for a,b in zip(box['from'],box['to'])), (name,box)
        assert set(box['faces'])=={'north','south','up','down','west','east'}
        assert all(face['texture']=='#surface' and all(0<=v<=16 for v in face['uv'])
                   for face in box['faces'].values())
        if 'rotation' in box:
            assert box['rotation']['axis']=='z' and box['rotation']['angle'] in (-45,-22.5,22.5,45)
    solids.add(json.dumps([{k:v for k,v in part.items() if k!='faces'} for part in model['elements']]))


probe=read(assets/'models/item/prospector.json')
assert 'overrides' not in probe
verify_solid('prospector',probe,'device/prospector')
for name,_,_,suit,shape in TOOLS:
    model=read(assets/f'models/item/{name}.json')
    if shape in ('drill','excavator','multitool','final_multitool'):
        variant,=model['overrides']
        assert variant=={'predicate':{'ascensioncore:area':1},'model':f'ascensioncore:device/{name}_area'}
        area=read(assets/f'models/device/{name}_area.json')
        assert area['display']==model['display']
        for state in (model,area):
            verify_solid(name,state,'device/'+name)
    else:
        assert len(model['elements'])<=24
        verify_solid(name,model,'forge/'+suit)
    pixels={(x,y) for y,row in enumerate(tool_sprite(suit,shape)) for x,c in enumerate(row) if c}
    todo=[pixels.pop()]
    for x,y in todo:
        for pt in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if pt in pixels:
                pixels.remove(pt)
                todo.append(pt)
    assert not pixels,(name,pixels)
assert len(solids)==49
for name,*_ in ACCESSORIES:
    model=read(assets/f'models/item/{name}.json')
    verify_solid(name,model,'device/'+name)
    if name=='magnetizer':
        assert model['overrides']==[{'predicate':{'ascensioncore:active':1},
                                     'model':'ascensioncore:device/magnetizer_on'}]
        active=read(assets/'models/device/magnetizer_on.json')
        assert active['display']==model['display']
        verify_solid(name,active,'device/'+name)
    else:
        assert 'overrides' not in model
assert len(solids)==56
print("40 classic, 9 special and 7 accessory 3D models, both hands and seven display contexts")
# Project the module's front, including the four pins, onto the original grid.
# Screens and pictograms must remain legible at the native inventory resolution.
from modules import icon
specs=read(root/'ascensioncore/modules.json')
before=len(solids)
for spec in specs:
    name=spec['id']
    model=read(assets/f'models/item/{name}.json')
    verify_solid(name,model,name,max_parts=48)
    sprite=icon(spec)
    front=[[None]*16 for _ in range(16)]
    for box in sorted(model['elements'],key=lambda part:part['to'][2]):
        left,bottom,_=box['from']
        right,top,_=box['to']
        u,v,w,h=box['faces']['south']['uv']
        for y in range(16):
            for x in range(16):
                if left<=x+.5<right and bottom<=15.5-y<top:
                    px=int(u+(x+.5-left)*(w-u)/(right-left))
                    py=int(v+(top-15.5+y)*(h-v)/(top-bottom))
                    front[y][x]=sprite[py][px]
    pins=[b for b in model['elements'] if b['from'][1]<1.5]
    assert [round(8.25+.5*((b['to'][0]+b['from'][0])/2-8),2) for b in pins]==[6.5,7.5,8.5,9.5]
    assert all(12.25<=15.73+.5*(b['from'][1]-8)<12.29 for b in pins)
    assert front==sprite,name
assert len(solids)-before==len(specs)==31
print("31 module models match the original 16x16 front projections")
assert len(FORMS)==32
for name,(m,form) in FORMS.items():
    verify_solid(name,read(assets/f'models/item/{name}.json'),'mineral/'+m)
star_items=set(PARTS)|{d+'_domain' for d in DOMAINS}|{'ascension_star','ascension_insignia','ancestral_shard'}
before=len(solids)
for name in star_items:
    verify_solid(name,read(assets/f'models/item/{name}.json'),'star/'+name)
assert len(solids)-before==len(star_items)==15
for block in [*(m+'_ore' for m in NATURAL),'ascension_star_block']:
    model=read(assets/f'models/block/{block}.json')
    cube,*relief=model['elements']
    assert cube['from']==[0]*3 and cube['to']==[16]*3
    assert {face['cullface'] for part in relief for face in part['faces'].values()}==set(cube['faces'])
    for part in relief:
        assert len(part['faces'])==5 and len({f['cullface'] for f in part['faces'].values()})==1
        assert all(-1<=a<b<=17 for a,b in zip(part['from'],part['to']))
        assert all(0<=x<=16 for f in part['faces'].values() for x in f['uv'])
print("32 mineral models, 15 star items and 8 blocks with relief culled on covered faces")
for machine in MACHINES:
    variants=read(assets/f'blockstates/{machine}.json')['variants']
    assert len(variants)==8
    for (facing,angle) in zip(('north','east','south','west'),range(0,360,90)):
        for lit in ('true','false'):
            variant=variants[f'facing={facing},lit={lit}']
            assert variant['y']==angle
            assert (assets/('models/'+variant['model'].split(':')[1]+'.json')).is_file()
    assert (assets/f'textures/block/{machine}.png').read_bytes()!=(assets/f'textures/block/{machine}_on.png').read_bytes()
# Each LCD reads the cartridge's actual symbol and grade on both sides.
import zlib
from modules import MODULES
assert len(MODULES)<64
placements=read(root/'ascensioncore/bench_items.json')
assert len(placements)==84 and len({p['id'] for p in placements})==80
for p in placements:
    name=p['id']
    path=f"device/{name}_area" if p['area'] else f'item/{name}'
    boxes=read(assets/f'models/{path}.json').get('elements',[])
    if not boxes:
        suit,slot=name.rsplit('_',1)
        layer=2 if slot=='leggings' else 1
        assert suit in SUITS and slot in ARMOR and p['depth']==0
        model=read(assets/f'models/{path}.json')
        assert model['textures']['particle']==key(f'item/suit/{suit}_layer_{layer}')
        assert (assets/f'textures/item/suit/{suit}_layer_{layer}.png').read_bytes()==(assets/f'textures/models/armor/{suit}_layer_{layer}.png').read_bytes()
        assert len(model['display'])==7
    assert 11.64+.47*(p['depth']+min((b['from'][2] for b in boxes),default=8)-8)==11.64
    for box in boxes:
        import math
        angle=math.radians(box.get('rotation',{}).get('angle',0))
        for x in (box['from'][0],box['to'][0]):
            for y in (box['from'][1],box['to'][1]):
                cx,cy=[(a+b)/2 for a,b in zip(box['from'],box['to'])][:2]
                assert abs(cx-8+(x-cx)*math.cos(angle)-(y-cy)*math.sin(angle))*.47<4
                assert abs(cy-8+(y-cy)*math.cos(angle)+(x-cx)*math.sin(angle))*.47<4
for entry in MODULES:
    name=entry['id']
    lcd=read(assets/f'models/block/station/{name}.json')
    assert {f for e in lcd['elements'] for f in e['faces']}=={'south','north'}
    assert lcd['textures']['pixel']==key('block/station/'+name)
    path=assets/f'textures/block/station/{name}.png'
    assert dimensions(path)==(16,16)
    raw=path.read_bytes()
    rows=zlib.decompress(raw[41:41+int.from_bytes(raw[33:37],'big')])
    sprite=icon(entry)
    for y,row in enumerate(entry['glyph'].split('/')):
        for x,mark in enumerate(row):
            offset=2*(y+1)*65+1+(x+1)*4
            expected=bytes(sprite[y+5][x+6]) if mark!='.' else bytes.fromhex('081627')
            assert rows[offset:offset+3]==expected,(name,x,y)
rails=read(assets/'models/block/station/rail.json')['elements']
assert len(rails)==2
for end,side in [('start','north'),('end','south')]:
    cap=read(assets/f'models/block/station/rail_{end}.json')['elements']
    assert len(cap)==2 and all(set(b['faces'])=={'up','east','west',side} for b in cap)
assert all(b['from'][1]==12 for b in rails)
assert all('#green'!=f['texture'] for b in read(assets/'models/block/modification_station.json')['elements'] for f in b['faces'].values())
for x,rail in zip((1.5,12.5),rails):
    assert rail['from'][0]<x and rail['to'][0]>x+2 and rail['to'][1]>13
    assert rail['from'][2]==6 and rail['to'][2]+7*.75==12
    assert all(f['tintindex']==0 for f in rail['faces'].values())
for i in range(4):
    contact,bars,rear=read(assets/f'models/block/station/contact_{i}.json')['elements']
    assert contact['from'][0]<6.5+i<contact['to'][0] and contact['to'][1]==12.29 and contact['from'][2]<6.2<contact['to'][2]
    assert bars['to'][2]>4.56 and rear['from'][2]<.44
# Check all stack joints, rail crossings, controller states and the workbench.
workshop_models=set()
for block in [*MACHINES,'modification_station','precision_casing','resonant_casing',
              'sealed_retort','assembly_head','induction_coil']:
    variants=read(assets/f'blockstates/{block}.json')['variants']
    for path in {v['model'].split(':')[1] for v in variants.values()}:
        workshop_models.add(path)
        model=read(assets/f'models/{path}.json')
        faces=Counter()
        planes={}
        for box in model['elements']:
            assert all(0<=a<b<=16 for a,b in zip(box['from'],box['to'])),path
            for side,face in box['faces'].items():
                tex=face['texture'][1:]
                faces[side,tex]+=1
                resource=model['textures'][tex].split(':')[1]
                assert (assets/f'textures/{resource}.png').is_file(),resource
                axis=('west','east','down','up','north','south').index(side)//2
                edge='from' if side in ('west','down','north') else 'to'
                layer=planes.setdefault((side,box[edge][axis]),[])
                for other in layer:
                    assert any(box['to'][i]<=other['from'][i] or other['to'][i]<=box['from'][i]
                               for i in range(3) if i!=axis),(path,side,box,other)
                layer.append(box)
        if block in MACHINES:
            for side,tex in [('north','panel'),('east','input'),('west','output'),
                             ('up','energy'),('down','energy'),('south','energy')]:
                assert faces[side,tex]==1,(path,side)
            assert model['textures']['signal'].endswith('_on')==path.endswith('_on')
assert len(workshop_models)==21
# Moving solids are drawn separately, never duplicated in the active housing.
for name,travel in [('gripper',(-1,1)),('punch',(-3,0)),('rotor',(0,0))]:
    moving=read(assets/f'models/block/{name}.json')
    for box in moving['elements']:
        assert 0<=box['from'][1]+travel[0]<box['to'][1]+travel[1]<=16
        for face in box['faces'].values():
            path=moving['textures'][face['texture'][1:]].split(':')[1]
            assert (assets/f'textures/{path}.png').is_file()
        if name=='rotor':
            for x in (box['from'][0],box['to'][0]):
                for y in (box['from'][1],box['to'][1]):
                    assert .95**2*((x-8)**2+(y-9.5)**2)<3.5**2
    if name!='punch':
        controller='ascension_fabricator' if name=='rotor' else 'precision_assembler'
        housing=read(assets/f'models/block/{controller}_on.json')
        assert not any(box in housing['elements'] for box in moving['elements'])
for name,count in [('coil_light',3),('vent_light',1)]:
    band=read(assets/f'models/block/{name}.json')
    assert Counter(side for facet in band['elements'] for side in facet['faces'])==dict.fromkeys(('east','north','south','west'),count)
    assert all(not facet['shade'] and len(facet['faces'])==1 for facet in band['elements'])
    assert (assets/f'textures/block/industrial/{name}.png').is_file()
tip=read(assets/'models/block/coil_tip.json')['elements']
assert {next(iter(b['faces'])) for b in tip}=={'north','south','east','west','up'}
assert all(b['from'][1]==9 and 10<b['to'][1]<10.05 for b in tip)
for prefix,count,faces in [('resonance_',10,5),('retort_',8,4),('refined',1,1)]:
    frames=set()
    for i in range(count):
        name=prefix+str(i) if count>1 else prefix
        mask=read(assets/f'models/block/{name}.json')
        assert len(mask['elements'])==faces
        assert all(not b['shade'] and len(b['faces'])==1 for b in mask['elements'])
        frames.add((assets/f'textures/block/industrial/{name}.png').read_bytes())
    assert len(frames)==count
print("21 workshop models, connectors, overlaps, three moving parts and both light strips checked")
# Reachability includes controllers AND their required passives. Treat only
# harvested ore, externally certified samples and non-Core resources as inputs.
prerequisites={
    'exotic_refinery':['precision_casing','sealed_retort'],
    'precision_assembler':['precision_casing','assembly_head'],
    'ascension_fabricator':['resonant_casing','induction_coil'],
}
routes=[]
for path in (root/'data/ascensioncore/recipe').glob('*.json'):
    recipe=read(path)
    ingredients=recipe.get('ingredients',recipe.get('key',{}).values())
    routes.append((recipe['result']['id'],[i.get('item','') for i in ingredients]))
for job in jobs:
    inputs=job['inputs']+[job['sample'] or '']+[key(i) for i in prerequisites[job['machine']]+[job['machine']]]
    if not job['id'].endswith('_cultured'):
        routes.append((job['result'],inputs))
def workshop_at(era):
    ores = [m for m, (_, _, _, unlocked, _) in NATURAL.items() if unlocked <= era]
    available = {key('raw_' + m) for m in ores} | {key(m + '_sample') for m in ores}
    if era >= 10:
        available.add(key('ascension_sample'))
    while True:
        products = {output for output, inputs in routes
                    if all(not i.startswith('ascensioncore:') or i in available for i in inputs)}
        if products <= available:
            return available
        available.update(products)

assert {key(name) for name in ('exotic_refinery', 'precision_assembler', 'precision_rotor')} <= workshop_at(5)
assert key('ascension_fabricator') in workshop_at(9)
assert workshop_at(9).isdisjoint({key(name) for name in ('ascension_alloy','ascension_star','ascension_insignia')})
available = workshop_at(10)
assert all_items-available=={key('ancestral_shard'),*(key(m+'_ore') for m in NATURAL)},all_items-available
print('72 basic pieces, 44 connected tools, 24 controller states. All crafted products reachable with external gates.')

# The recipe book and JEI must agree. A mirrored shaped grid is also a match.
book=[recipe for path in (root/'data/ascensioncore/advancement/recipes/equipment').glob('*.json')
      for recipe in read(path)['rewards']['recipes']]
assert len(book)==len(set(book))==80
assert set(book)=={key(n) for n,*_ in TOOLS} | {key(f+'_'+p) for f in SUITS for p in ARMOR}
patterns={}
for path in (root/'data/ascensioncore/recipe').glob('*.json'):
    recipe=read(path)
    encode=lambda i: json.dumps(i,sort_keys=True)
    if 'pattern' in recipe:
        grid=tuple(tuple(encode(recipe['key'][k]) if k!=' ' else '' for k in row) for row in recipe['pattern'])
        fingerprint=('shaped',min(grid,tuple(row[::-1] for row in grid)))
    else:
        fingerprint=('shapeless',tuple(sorted(map(encode,recipe['ingredients']))))
    assert fingerprint not in patterns,(patterns.get(fingerprint),path)
    patterns[fingerprint]=path
print(len(patterns),'unique workbench ingredient layouts and',len(book),'unique equipment unlocks')
