"""Compile independent F19 records, only after checking references and budgets."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import audit_structures as policy
import block_states
from nbt_lib import read_gzip_nbt
from structures_p12 import jigsaw_preview as preview
from f19.kit import roles
from f19 import spacing

DATA = policy.DATA
RECORDS = ROOT/'pack/structures/f19'
OUT = ROOT/'dist/p19'
SLUG = re.compile('p19_[a-z0-9_]+')
EMPTY = 'minecraft:empty'
AIR = 'minecraft:air'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')


def require(ok,*why):
    if not ok:
        raise ValueError(' '.join(map(str,why)))


def unsafe(block):
    return (block in policy.FORBIDDEN_BLOCKS | policy.UNSAFE_MULTIBLOCK_ACTIVE
            or block.split(':')[0] in policy.ENDGAME_EXPLOIT_NAMESPACES
            or re.search(r'creative|chunk_?loader|command_block|spawner|debug_stick|:barrier$|:light$|:bedrock$|:end_portal|:structure_void|:moving_piston|:reinforced_deepslate|:accelerator',block))


def local(ref):
    require(ref.startswith('ascension:') and SLUG.fullmatch(ref[10:]),'referência externa',ref)
    return ref[10:]


def registration(m):
    slug = m['id']
    name = 'ascension:'+slug
    p = m['placement']
    mode,g,r,d,s = (p[k] for k in ('mode','ground','radius','depth','spacing'))
    orbit = mode=='orbit'
    fixed = mode=='fixed'  # Y absoluto dentro da rocha, como nas cavernas do Nether
    require(mode in ('land','coast','seabed','orbit','fixed') and m['biomes'],slug,mode)
    require(all(type(v) is int for v in (g,r,d,s)) and 1<=d<=12 and 1<=r<=116
            and (32<=g<=220 if orbit else 5<=g<=100 if fixed else 0<=g<m['size'][1]),slug,p)
    require(fixed == (m['dimension']=='minecraft:the_nether'),slug,'use mode fixed no Nether')
    require(s >= (72 if orbit or m['era']>=7 else 48 if max(m['size'])>=64 else 32)
            and s<=4096 and max(m['size'][::2])<=2*r+1,slug,'spacing/radius')
    if orbit:
        require(set(m['biomes'])=={'ad_astra:orbit'} and m['dimension'].endswith('_orbit'),slug,'orbit')
    else:
        require('ad_astra:orbit' not in m['biomes'],slug,'use mode orbit')
    if m['dimension']=='minecraft:overworld':
        require(not any(b.startswith(('ad_astra:','adastraplanets:')) for b in m['biomes']),slug,'bioma espacial')
    spec = dict(type='minecraft:jigsaw',biomes='#ascension:has_structure/'+slug,
                step='underground_decoration' if fixed else 'surface_structures',spawn_overrides={},start_pool=name,size=d,
                # Assentado (tools/assentar.py): o molde começa no piso, que nasce no nível do terreno.
                start_height={'absolute':g if orbit or fixed else -g if slug=='p19_small_prospect_mine' else 0 if p.get('assentado') else -g-1},
                # Com subsolo ou palafita, o aterro partiria da base da caixa e abriria um fosso em volta.
                terrain_adaptation='none' if orbit or fixed or g>=10 else 'beard_thin',
                max_distance_from_center=r,use_expansion_hack=False)
    if m.get('projection') == 'terrain_matching':
        require(mode == 'land' and g == 0 and d == 3, slug, 'avenida')
        spec.update(terrain_adaptation='none', start_height={'absolute': 0}, liquid_settings='ignore_waterlogging')
    if mode in ('coast','seabed'):
        spec['liquid_settings']='ignore_waterlogging'  # senão escadas e lajes do interior nascem alagadas
    if not (orbit or fixed):
        spec['project_start_to_heightmap']='OCEAN_FLOOR_WG' if mode=='seabed' else 'WORLD_SURFACE_WG'
    placement = dict(type='minecraft:random_spread',spacing=s,separation=s//2,
                     salt=zlib.crc32(name.encode()) & 0x7fffffff)
    if m['dimension']=='minecraft:overworld' and mode=='land':
        placement['exclusion_zone']=dict(other_set='minecraft:villages',chunk_count=8)
    files = {DATA/f'worldgen/structure/{slug}.json':spec,
             DATA/f'worldgen/structure_set/{slug}.json':dict(structures=[dict(structure=name,weight=1)],placement=placement),
             DATA/f'tags/worldgen/biome/has_structure/{slug}.json':dict(replace=False,values=m['biomes'])}
    if mode=='land' and m['dimension'] in ('aether:the_aether','minecraft:the_end'):
        # Nas ilhas, uma coluna vazia mede altura 0 e a construção nasceria cortada no fundo do mundo.
        # O Lithostitched só deixa gerar com chão no centro e nos quatro lados.
        chao = {'type':'lithostitched:height_filter','range_type':'absolute','heightmap':'WORLD_SURFACE_WG',
                'permitted_range':{'min_inclusive':g+8,'max_inclusive':319}}
        lado = max(m['size'][::2])//3
        files[DATA/f'lithostitched/worldgen_modifier/{slug}.json'] = {
            'type':'lithostitched:set_structure_spawn_condition','structures':name,'append':True,
            'spawn_condition':{'type':'lithostitched:all_of','conditions':[chao]+[
                {'type':'lithostitched:offset','offset':[x,0,z],'condition':chao}
                for x,z in ((lado,0),(-lado,0),(0,lado),(0,-lado))]}}
    return files


def inspect(m,reg,states):
    slug = m['id']
    plan = m['kind']=='schematic'
    require(SLUG.fullmatch(slug) and m['kind'] in ('natural','schematic','piece'),slug)
    require(m['validation'] in ('pendente','visual','colocado','operado') and 1<=m['era']<=10,slug)
    for k in ('title','category','function','compatibility','recovery','organization'):
        require(isinstance(m[k],str) and (m[k].strip() or k=='organization'),slug,k)
    for k in ('manual','biomes','equipment','decoration','recoverable'):
        require(isinstance(m[k],list) and all(isinstance(i,str) and i for i in m[k]),slug,k)
    require(not plan or m['manual'] and not m['recoverable'],slug,'manual')
    require(m['dimension'] in reg['minecraft:dimension'] and set(m['biomes'])<=reg['minecraft:worldgen/biome'],slug,'dimension/biomes')
    path = ROOT/f'pack/schematics/ascension_{slug}.nbt' if plan else DATA/f'structure/{slug}.nbt'
    n = read_gzip_nbt(path)
    size = n['size']
    require(set(n)=={'DataVersion','entities','size','palette','blocks'} and n['blocks'],slug,'template inválido')
    require(n['DataVersion']==3955 and n['entities']==[] and len(size)==3 and min(size)>0,slug,'NBT')
    for label,base,top,cut in m.get('floors',[]):
        require(label and 0<=base<=cut<=top<size[1],slug,'floors')
    for state in n['palette']:
        b = state['Name']
        require(b in reg['minecraft:block'] and not unsafe(b),slug,b)
        require(plan or b not in policy.LATE_GATED_ITEMS,slug,'era',b)
        props = state.get('Properties',{})
        for key,value in props.items():
            require(value in states[b].get(key,[]),slug,b,key,value)
        if not plan:
            require(not b.startswith('ascension:') and b not in {'minecraft:dragon_egg','minecraft:netherite_block','minecraft:end_portal_frame'},slug,b)
            for key in ('active','running','burning','working','formed','assembled'):
                require(props.get(key)!='true',slug,b,key)
    seen,counts,links,loot,containers={},Counter(),[],set(),[]
    for cell in n['blocks']:
        pos = tuple(cell['pos'])
        require(len(pos)==3 and pos not in seen and all(0<=i<j for i,j in zip(pos,size))
                and 0<=cell['state']<len(n['palette']),slug,pos)
        state = n['palette'][cell['state']]
        b = seen[pos] = state['Name']
        tag = cell.get('nbt',{})
        if tag.get('name')==spacing.CENTRO:
            b = seen[pos] = tag['final_state'].partition('[')[0]  # ao nascer, o encaixe central volta a ser este bloco
            require(not plan and tag['pool']==EMPTY and state['Properties']=={'orientation':'up_north'}
                    and b in reg['minecraft:block'] and not unsafe(b),slug,pos,tag)
            tag = {}
        if b=='minecraft:jigsaw':
            require(not plan and set(tag)=={'id','pool','name','target','final_state','joint'} and
                    tag['id']==b and tag['final_state']==AIR and tag['joint']=='aligned',slug,pos,tag)
            face,up=state['Properties']['orientation'].split('_')
            x,y,z=pos
            require(up=='up' and {'west':x,'north':z,'east':size[0]-1-x,'south':size[2]-1-z}[face]==0,slug,pos)
            require(all(re.fullmatch(r'(ascension|minecraft):[a-z0-9_./-]+',tag[k]) for k in ('name','target')),slug,pos)
            if tag['pool']!=EMPTY:
                local(tag['pool'])
            links.append(tag)
            continue
        if b!=AIR:
            counts[b]+=1
        if tag:
            require(not plan,slug,pos,'NBT de planta')
            require(not plan and b in ('minecraft:chest','minecraft:barrel') and
                    set(tag)=={'id','LootTable'} and tag['id']==b,slug,pos,'NBT proibido')
            containers.append(pos)
            loot.add(tag['LootTable'])
    for x,y,z in containers:
        require(seen.get((x,y+1,z),AIR) in policy.LID_SAFE,slug,'tampa',x,y,z)
    for ref in loot:
        require(re.fullmatch('ascension:chests/p19_[a-z0-9_]+',ref),slug,ref)
        table = read(DATA/f'loot_table/{ref[10:]}.json')
        require(table['type']=='minecraft:chest' and set(table)=={'type','pools'} and 1<=len(table['pools'])<=4,ref)
        for pool in table['pools']:
            require(set(pool)=={'rolls','entries'} and type(pool['rolls']) is int and 1<=pool['rolls']<=5 and pool['entries'],ref)
            for entry in pool['entries']:
                item=entry['name']
                require(entry['type']=='minecraft:item' and set(entry)<={'name','type','weight'}
                        and type(entry.get('weight',1)) is int and 1<=entry.get('weight',1)<=1000
                        and item in reg['minecraft:item'] and not unsafe(item)
                        and item not in ('minecraft:dragon_egg','minecraft:nether_star','minecraft:netherite_block','minecraft:elytra')
                        and not item.startswith('ascension:') and item not in policy.LATE_GATED_ITEMS,ref,item)
    eq=set(m['equipment'])
    require(eq|set(m['decoration'])<=counts.keys() and set(m['recoverable'])<=eq,slug,'declarações')
    require(any(not i.startswith('minecraft:') for i in counts),slug,'sem mods')
    require(all(reg['item_mapping'][i]!='minecraft:air' for i in m['recoverable']),slug,'bloco sem item')
    require(not eq & policy.POSITIVE_EMC_ITEMS and len(containers)<=16 and sum(counts[i] for i in eq)<=64,slug,'orçamento/EMC')
    require(sum(counts.values())<=250000,slug,'volume')
    m.update(size=size,materials=dict(counts.most_common()),mods=sorted({b.split(':')[0] for b in counts}),
             loot=sorted(loot),nbt_file=path.relative_to(ROOT).as_posix())
    return links


def compile_records(write=False,inventory=False):
    require(all((OUT/f'{k}.json').is_file() for k in ('registry','states','items')),
            'Importar os três registros em dist/p19 conforme FASE19_CONTRACT.md')
    reg={k:set(v) for k,v in read(OUT/'registry.json').items()}
    states=read(OUT/'states.json')
    items=read(OUT/'items.json')
    require(set(states)==set(items)==reg['minecraft:block'],'dumps de Core divergentes')
    reg['item_mapping']=items
    assets=block_states.load() if inventory else {}
    if inventory:
        save(OUT/'blocks.json',{b:dict(item=items[b],asset=b in assets,roles=roles(b),states=states[b],
            restricted=bool(unsafe(b) or b in policy.LATE_GATED_ITEMS)) for b in sorted(reg['minecraft:block'])})
    finais=spacing.tudo(write)  # espaçamento final e regras de distância; registration() dá os nominais
    models,links,outputs={},{},{}
    salts={read(p)['placement']['salt'] for p in (DATA/'worldgen/structure_set').glob('*.json') if not p.stem.startswith('p19_')}
    for path in sorted(RECORDS.glob('*.json')):
        m=read(path)
        slug=m['id']
        require(path.stem==slug and slug not in models,slug)
        models[slug]=m
        links[slug]=inspect(m,reg,states)
        if m['kind']=='natural':
            files=registration(m)
            salt=files[DATA/f'worldgen/structure_set/{slug}.json']['placement']['salt']
            require(salt not in salts,slug,'salt')
            salts.add(salt)
            outputs.update(files)
    outputs.update(finais)
    pools={}
    for path in (DATA/'worldgen/template_pool').glob('p19_*.json'):
        pool=read(path)
        require(local(pool['name'])==path.stem and pool['fallback']==EMPTY and pool['elements'],path)
        choices=pools[path.stem]=[]
        for choice in pool['elements']:
            e=choice['element']
            loc=local(e['location'])
            require(e['element_type']=='minecraft:single_pool_element' and e['projection']==models[loc].get('projection','rigid')
                    and e['projection'] in ('rigid','terrain_matching')
                    and e['processors']==EMPTY and 1<=choice['weight']<=150
                    and models[loc]['kind']!='schematic',path,loc)
            choices.append(loc)
    for slug,sockets in links.items():
        for j in sockets:
            if j['pool']!=EMPTY:
                for child in pools[local(j['pool'])]:
                    require(any(k['name']==j['target'] for k in links[child]),slug,child,'encaixe')
    preview._cache.clear()
    for slug,m in models.items():
        if m['kind']!='natural':
            continue
        require(slug in pools[slug],slug,'pool inicial')
        spec=outputs[DATA/f'worldgen/structure/{slug}.json']
        require(all(models[loc]['size'][0]<=2*spec['max_distance_from_center']+1 and
                    models[loc]['size'][2]<=2*spec['max_distance_from_center']+1 for loc in pools[slug]),
                slug,'variante inicial fora do raio')
        result=preview.assemble('ascension:'+slug,spec=spec)
        require(not result['dangling'] and len(result['pieces'])<=64 and
                sum(b!=AIR for b,_ in result['blocks'].values())<=250000,slug,result['dangling'])
        m['composition']=result['pieces']
    for folder, suffix, expected in [('structure','nbt',{k for k,m in models.items() if m['kind']!='schematic'}),
                                    ('worldgen/structure','json',{k for k,m in models.items() if m['kind']=='natural'}),
                                    ('worldgen/structure_set','json',{k for k,m in models.items() if m['kind']=='natural'}),
                                    ('lithostitched/worldgen_modifier','json',{p.stem for p in outputs if p.parent.name=='worldgen_modifier'})]:
        orphan={p.stem for p in (DATA/folder).glob('p19_*.'+suffix)}-expected
        require(not orphan,'sem ficha',orphan)
    for path in (ROOT/'pack/schematics').glob('ascension_p19_*.nbt'):
        require(models[path.stem.removeprefix('ascension_')]['kind']=='schematic',path)
    used={ref.removeprefix("ascension:chests/") for m in models.values() for ref in m['loot']}
    orphan={p.stem for p in (DATA/'loot_table/chests').glob('p19_*.json')}-used
    require(not orphan,'loot sem uso',orphan)
    for path,obj in outputs.items():
        if write:
            save(path,obj)
        else:
            require(path.exists() and read(path)==obj,path,'registro divergente')
    save(OUT/'catalog.json',models)
    print(Counter(m['kind'] for m in models.values()),len(outputs),'registros globais')
    return models


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--inventory',action='store_true')
    args=parser.parse_args()
    compile_records(args.write,args.inventory)
