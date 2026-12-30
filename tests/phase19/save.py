"""Read a natural structure in 1.21.1 Anvil chunks after save-all flush."""
import sys
import zlib
from pathlib import Path
from functools import lru_cache
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from nbt_lib import _Reader

world=Path(sys.argv[1])
x,z=map(int,sys.argv[2:4])
sid=sys.argv[4]


@lru_cache(None)
def chunk(cx,cz):
    path=world/'region'/f'r.{cx//32}.{cz//32}.mca'
    with path.open('rb') as f:
        f.seek(4*(cx%32+32*(cz%32)))
        off=int.from_bytes(f.read(3),'big')
        assert off, (cx,cz)
        f.seek(off*4096)
        n=int.from_bytes(f.read(4),'big')
        assert f.read(1)==b'\x02'
        reader=_Reader(zlib.decompress(f.read(n-1)))
    assert reader.read(1)==b'\x0a'
    reader.read_str()
    result=reader.read_payload(10)
    assert result['Status']=='minecraft:full'
    return result


def state(i,y,j):
    section=next(s for s in chunk(i//16,j//16)['sections'] if s['Y']==y//16)
    data=section['block_states']
    palette=data['palette']
    if len(palette)==1:
        return palette[0]
    bits=max(4,(len(palette)-1).bit_length())
    word,offset=divmod((y%16)*256+(j%16)*16+i%16,64//bits)
    return palette[(data['data'][word]>>(bits*offset))&((1<<bits)-1)]


start=chunk(x//16,z//16)['structures']['starts'][sid]
pieces=start['Children']
assert len(pieces)==5, pieces
rails=[]
loot=[]
be=Counter()
for piece in pieces:
    a,b,c,d,e,f=piece['BB']
    print(piece['pool_element']['location'], piece['BB'])
    for u in range(a//16,d//16+1):
        for v in range(c//16,f//16+1):
            for entity in chunk(u,v)['block_entities']:
                if a<=entity['x']<=d and b<=entity['y']<=e and c<=entity['z']<=f:
                    be[entity['id']]+=1
                    if 'p19_link_' in str(entity):
                        loot.append(entity.get('LootTable',entity['id']))
    if piece==pieces[0]:
        for i in range(a,d+1):
            for j in range(c,f+1):
                block=state(i,b+5,j)
                if block['Name']=='minecraft:rail':
                    rails.append((i,j))
                    assert block['Properties']['shape']==('east_west' if d-a>f-c else 'north_south')
                    assert state(i,b+4,j)['Name']!='minecraft:air'
                    assert all(state(i,h,j)['Name']=='minecraft:air' for h in range(b+6,b+9))
print('rail',len(rails),'loot',loot,'block entities',sum(be.values()),be.most_common(16))
assert len(rails)==89 and all(abs(i-u)+abs(j-v)==1 for (i,j),(u,v) in zip(rails,rails[1:]))
assert len(loot)==4
