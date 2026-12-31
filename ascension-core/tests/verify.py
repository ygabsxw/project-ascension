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
