"""Expand actual generated industrial and shapeless batches with stock carried between Stars."""
from collections import Counter
import csv
import json
from pathlib import Path

phase = Path(__file__).resolve().parents[1]
generated = phase.parent/'ascension-core/build/generated'
jobs = json.loads((generated/'ascensioncore/processes.json').read_text())
bench = generated/'data/ascensioncore/recipe'
ns = 'ascensioncore:'
def job(name):
    return next(j for j in jobs if j['id']==name)

star = job('ascension_star')
domains = [i for i in star['inputs'] if i.endswith('_domain')]
assert len(set(domains)) == 8 and star['sample']==ns+'ascension_sample'
assert json.loads((bench/'ascension_insignia.json').read_text())['result']['count']==8
with (phase/'docs/F21_STAR.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['produto','rota','insumos','catalisador','FE','ticks','quantidade'])
    for j in jobs:
        if j['result'] in domains or j['id'] in ('ascension_star','ascension_alloy','resonator','resonator_industrial') or j['id'].endswith('_series'):
            writer.writerow([j['result'],j['id'],' + '.join(j['inputs']),j['sample'],j['power']*j['ticks'],j['ticks'],j['count']])

# Workshop controllers and mandatory passives, counted from Assembly.java. No upgrades.
setup={'exotic_refinery':1,'precision_casing':14,'sealed_retort':5,'precision_assembler':1,
       'assembly_head':2,'ascension_fabricator':1,'resonant_casing':13,'induction_coil':6}
def simulate(with_setup, industrial):
    stock=Counter()
    def take(item, count=1, parents=()):
        assert item not in parents, parents
        if not item.startswith(ns) or item.startswith(ns+'raw_'):
            costs[item]+=count
            return
        name=item.removeprefix(ns)
        for _ in range(count):
            if not stock[item]:
                if name in setup:
                    data=json.loads((bench/(name+'.json')).read_text())
                    assert data['type']=='minecraft:crafting_shapeless' and data['result']['id']==item
                    for entry in data['ingredients']:
                        take(entry['item'] if 'item' in entry else '#'+entry['tag'],1,parents+(item,))
                    stock[item]+=data['result']['count']
                else:
                    j=job('resonator_industrial' if industrial and name=='resonator' else name)
                    assert j['result']==item and not j['id'].endswith(('_series','_cultured'))
                    for component in j['inputs']:
                        take(component,1,parents+(item,))
                    if j['sample']:
                        samples.add(j['sample'])
                    costs['FE']+=j['ticks']*j['power']
                    costs[j['machine']+'_ticks']+=j['ticks']
                    stock[item]+=j['count']
            stock[item]-=1
    samples=set()
    for step in range(3):
        costs=Counter()
        if step==0 and with_setup:
            for part,n in setup.items():
                take(ns+part,n)
        take(ns+'ascension_star')
        assert len(samples)==8
        if step==0:
            assert sum(k.startswith(ns+'raw_') for k in costs)==7
            if not with_setup and not industrial:
                assert costs['FE']==3052800
        yield dict(fabrica='construir' if with_setup else 'pronta',rota='controlador' if industrial else 'estrela do Nether',
                   estrela=step+1,**costs,sobras=' | '.join(f'{v} {k}' for k,v in sorted(stock.items()) if v))
rows=[row for setup_flag in (False,True) for route in (False,True) for row in simulate(setup_flag,route)]
cols=list(dict.fromkeys(k for row in rows for k in row if k!='sobras'))+['sobras']
with (phase/'docs/F21_STAR_COST.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=cols,restval=0,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
for row in rows:
    print(row['fabrica'],row['rota'],row['estrela'],row['FE'],sum(v for k,v in row.items() if k.endswith('_ticks'))/20)
