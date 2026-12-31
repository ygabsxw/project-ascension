"""Check reachability of the first Star without renewable matter or any boss drop."""
from collections import Counter
from pathlib import Path
import json
import sys

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base/'generate'))
from processes import NATURAL, key, metal, processes, ALLOYS, MACHINES

root = base/'build/generated'
assets = root/'assets/ascensioncore'
read = lambda p: json.loads(p.read_text())
catalog = read(root/'ascensioncore/catalog.json')
ids = catalog['items']+catalog['blocks']+list(MACHINES)+['prospector']
assert len(ids)==len(set(ids))
for path in root.rglob('*.json'):
    read(path)
for name in ids:
    assert (assets/f'models/item/{name}.json').exists(),name
    for locale in ['pt_br','en_us']:
        assert any(k.endswith('.'+name) for k in read(assets/f'lang/{locale}.json')),name
jobs = processes()
assert len({j['id'] for j in jobs}) == len(jobs)
for j in jobs:
    assert 0<len(j['inputs'])<=9 and 0<j['power']<=2048 and j['count']>0
    for item in j['inputs']+[j['result'],j['sample']]:
        if item and item.startswith('ascensioncore:'):
            assert item.split(':')[1] in ids, item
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
for recipe in (root/'data/ascensioncore/recipe').glob('*_unpack.json'):
    un=read(recipe)
    packed=un['ingredients'][0]['item'].split(':')[1]
    compact=read(recipe.parent/(packed+'.json'))
    assert compact['ingredients']==[{'item':un['result']['id']}]*un['result']['count']
    assert compact['result']=={'id':key(packed),'count':1}
# Pick industrial alternatives where available, tracking leftover batches.
routes={j['result']:j for j in jobs if not j['id'].endswith(('_cultured','_ancestral_shard'))}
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
for name in ['ascension_sword','ascension_multitool','ascension_helmet','ascension_chestplate','ascension_leggings','ascension_boots']:
    r=read(root/f'data/ascensioncore/recipe/{name}.json')
    assert r['key']['I']['item']==key('ascension_insignia') and ''.join(r['pattern']).count('I')==1,name
assert len(list((assets/'textures/models/armor').glob('*.png')))==12
print(len(models),'unique item models and both locales, 12 worn textures, six post-Star gates')
