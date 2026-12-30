"""Offline regional acceptance and distribution checks against the isolated Core dump."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from f19.catalog import OUT,ROOT,DATA,read,compile_records,unsafe
from structures_p12.vistoria import walk_check
from structures_p12.jigsaw_preview import assemble,rot_props
from nbt_lib import read_gzip_nbt
from pack import load_lock,select_profile,files_for,overrides

models=compile_records()
lock=load_lock()
for field in ('filename','project_id'):
    assert len(set(m[field] for m in lock['mods']))==len(lock['mods'])
assert len(set(m['hashes']['sha1'] for m in lock['mods']))==len(lock['mods'])
for profile in ('core','visual','fallback','cosmonautics'):
    chosen=select_profile(lock,profile)
    for side in ('client','server'):
        paths={rel.as_posix() for source,rel in overrides(profile,side)}
        for m in models.values():
            assert (m['nbt_file'][5:] in paths)==(profile!='cosmonautics' and (side=='client' or m['kind']!='schematic'))
        if profile=='core':
            jars=ROOT/f'dist/p17/final/{side}/mods'
            if jars.is_dir():
                assert {p.name for p in jars.glob('*.jar')}=={m['filename'] for m in files_for(chosen,side)}
        print(profile,side,len(files_for(chosen,side)))
for m in models.values():
    if not m['id'].startswith('p19_link_'):
        continue
    if m['kind']=='natural':
        result=assemble('ascension:'+m['id'])
        assert len(result['pieces'])==5 and not result['dangling']
        rails=[p for p,(block,_) in result['blocks'].items() if block=='minecraft:rail']
        assert len(rails)==89
        for x,y,z in rails:
            assert all(result['blocks'][x,y+i,z][0]=='minecraft:air' for i in range(1,4))
        print(m['id'],result['size'],sum(b!='minecraft:air' for b,_ in result['blocks'].values()))
    elif m['kind']=='piece':
        n=read_gzip_nbt(ROOT/m['nbt_file'])
        cells={tuple(b['pos']):(n['palette'][b['state']]['Name'],{},b.get('nbt')) for b in n['blocks']}
        assert walk_check(cells,m['size'])==(1,[]),m['id']
    elif m['id']=='p19_link_ramp':
        assert m['materials']['minecraft:rail']==17
    else:
        assert m['materials']['create:track']==17
for shape in ('east_west','ascending_north','north_east','xo'):
    p={'shape':shape}
    for _ in range(4):
        p=rot_props(p,1)
    assert p['shape']==shape
assert unsafe('create:creative_motor') and unsafe('create_power_loader:brass_chunk_loader')
print('F19 OK')
from f19.kit import station,STATIONS
from nbt_lib import StructureCanvas
states=read(OUT/'states.json')
for kind in STATIONS:
    for turns in range(4):
        c=StructureCanvas(3,2,3)
        station(c,(0,0,0),kind,states,turns)
        for block,props,nbt in c.blocks.values():
            assert not nbt and not unsafe(block)
            assert all(v in states[block][k] for k,v in props)
        try:
            station(c,(0,0,0),kind,states,turns)
        except ValueError:
            continue
        raise AssertionError('colisão não detectada')
print('Kits OK')
