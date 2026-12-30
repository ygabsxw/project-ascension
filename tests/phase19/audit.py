"""Cross-check the locked Core, player references and worldgen inputs. Read only."""
from collections import Counter
from pathlib import Path
import json
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import pack

out=ROOT/'dist/p19'
registry={k:set(v) for k,v in json.loads((out/'registry.json').read_text(encoding='utf-8')).items()}
lock=pack.select_profile(pack.load_lock(),'core')
for side in ('client','server'):
    mods=ROOT/f'dist/p17/final/{side}/mods'
    if mods.exists():
        files=pack.files_for(lock,side)
        for row in files:
            pack.verify_file(row,mods/row['filename'])
        print(side,len(files),'JARs conferidos')
quests=ROOT/'pack/config/ftbquests/quests'
text='\n'.join(p.read_text(encoding='utf-8') for p in quests.rglob('*.snbt'))
refs=set(re.findall(r'\bid:\s*"([a-z0-9_.-]+:[a-z0-9_/.-]+)"',text))
print('FTB IDs',len(refs),'fora de itens', sorted(refs-registry['minecraft:item'])[:25])
print('recompensas @p',len(re.findall(r'command: "[^"]*@p',text)))
fluids=set()
for file in (ROOT/'pack/kubejs/server_scripts').glob('0[34]_*.js'):
    header=file.read_text(encoding='utf-8').split('ServerEvents.recipes')[0]
    fluids.update(re.findall('"([a-z0-9_]+:[a-z0-9_]+)"',header))
tags={'rocketnautics:rocket_fuel','rocketnautics:oxidizer'}
print('fluidos e alvos de tags',len(fluids),'sem registro',fluids-tags-registry['minecraft:fluid'])
data=ROOT/'pack/kubejs/data/ascension'
sets=[]
for p in (data/'worldgen/structure_set').glob('*.json'):
    placement=json.loads(p.read_text(encoding='utf-8'))['placement']
    sets.append(placement['salt'])
    assert placement['spacing']>placement['separation']>=0
    exclusion=placement.get('exclusion_zone')
    if exclusion:
        assert exclusion['other_set'] in registry['minecraft:worldgen/structure_set']
    values=json.loads((data/'tags/worldgen/biome/has_structure'/p.name).read_text(encoding='utf-8'))['values']
    values=[v if isinstance(v,str) else v['id'] for v in values]
    assert set(values)<=registry['minecraft:worldgen/biome'],p
assert len(sets)==len(set(sets))
print(len(sets),'conjuntos sem salt duplicado, tags verificadas')
log=out/'world.log'
if log.exists():
    broken=re.findall('Parsing error loading recipe ([^ ]+): ',log.read_text(encoding='utf-8'))
    print('receitas com falha',Counter(x.partition(':')[0] for x in broken))
    (out/'recipe-errors.txt').write_text('\n'.join(sorted(broken))+'\n')
