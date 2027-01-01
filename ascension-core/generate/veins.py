"""Exposed mineral faces in the host stone. Pixel coordinates run from the top left."""
from random import Random
from mineral_models import palette
from pixels import tint

# Paint fractured seams first. The larger uninterrupted facets project from
# the surface by a fraction of a pixel. Each face is culled with its host.
VEINS = {
    'ascendium': [(1,1,'...78/..875/.8765/7754/54'),(6,4,'....87/...875/..8765/.8765/7764/654/54'),
                  (11,9,'..87/.876/7654/554'),(2,10,'..b/.a68/8765/654/45'),(12,2,'b7/a4')],
    'abyssium': [(1,1,'87/675.........8/.6754.....876/..b776546776/...4b887765/.....4454'),
                 (1,7,'..........87/8.......8765/675..b88764/.68777654/..4b654/....4'),(9,12,'..b87/8765/54')],
    'lunarium': [(1,2,'..989/998765/7655'),(9,1,'.98/8765/55'),(6,6,'..98998/9987765/765554'),
                 (1,8,'89/775/54'),(3,12,'...989/998765/654'),(11,11,'..98/9876/65'),(4,5,'b')],
    'solarite': [(1,1,'.88/8987/8765/.54'),(8,2,'..89/.9987/88765/7654/.44'),(3,7,'..8/.987/8765/.65'),
                 (9,9,'.98/8987/8765/654'),(1,12,'87/65'),(6,13,'98/65'),(13,7,'87/64')],
    'cryonite': [(1,2,'....9/....98/9..987/98.876/879876/.78765..9/.6765..98/..654.987/...56876/....765/....54'),
                 (11,1,'..9/.98/987/76/5'),(10,11,'9..8/8797/.76/.5'),(1,12,'98/76')],
    'voidium': [(1,1,'........54/.......874/......875/...46785/..58754..4/.5874...475/4874...4785/574...4785/44...4785/....4874/...4875/..485/..54'),
                (6,6,'4b/54'),(12,3,'5b/74'),(11,12,'87/54'),(1,10,'75')],
    'astralium': [(1,1,'..b/..87/b8976/.675/..5'),(8,5,'...b/...87/..687/.7898b/b68765/..585/...6/...4'),
                  (2,10,'.b/798/65'),(11,1,'b7/65'),(6,7,'8'),(1,7,'b'),(6,14,'b'),(13,12,'8')],
}
# x, y, width, height, depth. Restrict relief to exposed mineral pixels.
FACETS = {
    'ascendium': [(3,2,2,2,.53),(8,6,2,2,.68),(6,8,2,1,.32),(3,12,2,1,.44),(12,10,2,2,.47)],
    'abyssium': [(3,4,3,1,.34),(5,5,4,1,.54),(10,9,2,1,.36),(3,10,4,1,.64),(11,13,2,1,.44)],
    'lunarium': [(1,3,5,1,.45),(9,2,3,1,.32),(8,6,4,1,.52),(6,7,4,1,.68),(4,13,4,1,.39)],
    'solarite': [(2,2,2,2,.62),(9,3,3,2,.77),(4,8,2,2,.48),(10,10,2,2,.64),(6,13,2,1,.29)],
    'cryonite': [(5,3,1,5,.9),(4,5,1,3,.47),(2,5,1,3,.52),(8,8,1,3,.68),(12,2,1,3,.49)],
    'voidium': [(7,3,2,1,.42),(4,5,2,1,.51),(2,7,2,1,.31),(8,8,2,1,.46),(6,10,2,1,.38)],
    'astralium': [(3,2,1,3,.53),(2,3,1,1,.39),(11,6,1,5,.78),(9,8,2,1,.45),(3,11,2,1,.58)],
}


def deposit(m):
    colors=palette(m)
    rng=Random(m)
    pic=[]
    for y in range(16):
        row=[]
        for x in range(16):
            # Broken bedding, crater flecks, ferric mottling and glacial shear.
            if m in ('ascendium','abyssium'):
                u,v=(x+5*(y//4))%8,y%4
                k=.67 if v==3 or u==0 and v!=0 else 1.13 if v==0 else .91
            elif m=='lunarium':
                d=min((x-u)**2+(y-v)**2 for u,v in [(4,6),(12,10),(8,1)])
                k=.69 if d<3 else 1.15 if d<7 else 1
            elif m=='solarite':
                k=.67+.11*((x//4+(y+x//4)//3)%5)
            elif m=='cryonite':
                k=1.12 if (x+y//2)%6<2 else .84 if (x+y//2)%6==4 else .98
            elif m=='voidium':
                k=.79 if (x+3*y+y//3)%11 in (1,2) else 1.03
            else:
                k=.76 if (x-y//2)%7<2 else 1.07
            row.append(tint(colors[2],k+rng.choice([-.065,0,0,.075])))
        pic.append(row)
    dots={(x+i,y+j):int(c,16) for x,y,patch in VEINS[m] for j,line in enumerate(patch.split('/'))
          for i,c in enumerate(line) if c!='.'}
    for x,y,w,h,_ in FACETS[m]:
        assert all((u,v) in dots for u in range(x,x+w) for v in range(y,y+h)), (m,x,y)
    for (x,y),t in dots.items():
        for u,v in [(x,y+1),(x+1,y)]:
            if (u,v) not in dots and u<16 and v<16:
                pic[v][u]=colors[0]
        pic[y][x]=colors[t]
    return pic


def ore_model(m):
    return relief_model('ascensioncore:block/'+m+'_ore', FACETS[m])


def relief_model(tex, facets):
    # Plane coordinates, signed normal and UV orientation of each cube face.
    directions={'south':(0,1,2,1,1,-1),'north':(0,1,2,-1,-1,-1),
                'east':(2,1,0,1,-1,-1),'west':(2,1,0,-1,1,-1),
                'up':(0,2,1,1,1,1),'down':(0,2,1,-1,1,-1)}
    def face(uv,side):
        return {'texture':'#stone','uv':uv,'cullface':side}
    parts=[{'from':[0]*3,'to':[16]*3,'faces':{s:face([0,0,16,16],s) for s in directions}}]
    for side,(a,b,n,sign,du,dv) in directions.items():
        for x,y,w,h,d in facets:
            lo,hi=[0]*3,[0]*3
            lo[a]=x if du>0 else 16-x-w
            lo[b]=y if dv>0 else 16-y-h
            hi[a],hi[b]=lo[a]+w,lo[b]+h
            lo[n],hi[n]=(16,16+d) if sign>0 else (-d,0)
            faces={s:face([x,y+h-1,x+1,y+h],side) for s,axes in directions.items() if axes[2]!=n}
            faces[side]=face([x,y,x+w,y+h],side)
            parts.append({'from':lo,'to':hi,'faces':faces})
    return {'parent':'minecraft:block/block','textures':{'stone':tex,'particle':tex},'elements':parts}
