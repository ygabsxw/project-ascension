"""Native module cartridges. Coordinates follow the existing 16x16 icon, from top left."""
from device_models import pose

# Swatches already present on every module. Keep the artwork as the single
# texture so the connector, tier and glyph cannot drift from the station icon.
INK=(4,1)
STEEL=(5,12)
SILVER=(5,2)
SIGNAL=(2,7)
GLASS=(5,10)
NAVY=(5,4)


def swatch(point):
    x,y=point
    return [x,y,x+1,y+1]


def slab(x,y,w,h,depth,edge=STEEL,face=None,inset=0):
    uv=swatch(face) if face else [x,y,x+w,y+h]
    side=swatch(edge)
    tiles={'south':uv,'north':[uv[2],uv[1],uv[0],uv[3]],
           'up':side,'down':side,'west':side,'east':side}
    # Slightly narrower rims keep their side walls off the underlying shell.
    return {'from':[x+inset,16-y-h+inset,round(8-depth/2,3)],
            'to':[x+w-inset,16-y-inset,round(8+depth/2,3)],
            'faces':{direction:{'texture':'#surface','uv':tile} for direction,tile in tiles.items()}}


def height(group,x,y):
    # Lens, shield boss, diamond, arrows and energy paths rise towards their focus.
    d=abs(x-2)+abs(y-2)
    if group in ('vision','fortune','shield','synthesis','eternal','dash'):
        return max(0,3-d)
    if group=='area':
        return 2 if (x+y)%2==0 else 0
    if group in ('speed','efficiency'):
        return x//2
    if group in ('flight','heat','smelt','battery','magnet'):
        return (4-y)//2
    if group in ('filter','collect','fall','food'):
        return y//2
    if group in ('oxygen','aquatic','cold','silk'):
        return abs(x-2)
    return int(x==2)*2


def emboss(entry):
    # Merge adjacent pixels at the same height. The original shape and holes
    # survive even on the thin strokes of the 5x5 pictograms.
    pixels={(x,y):height(entry['group'],x,y)
            for y,line in enumerate(entry['glyph'].split('/'))
            for x,value in enumerate(line) if value!='.'}
    while pixels:
        x,y=next(iter(pixels))
        step=pixels[x,y]
        w=h=1
        while pixels.get((x+w,y))==step:
            w+=1
        while all(pixels.get((u,y+h))==step for u in range(x,x+w)):
            h+=1
        for u in range(x,x+w):
            for v in range(y,y+h):
                del pixels[u,v]
        yield slab(6+x,5+y,w,h,4.18+step*.28,NAVY,SIGNAL)


def cartridge(entry):
    # Shoulders, recessed display, raised frame, status bar and four contacts.
    p=[slab(4,1,8,2,2.31,NAVY),slab(3,2,10,11,2.42,NAVY,inset=.035),
       slab(2,3,12,10,2.68,STEEL),slab(1,4,14,8,2.04,INK,inset=.16),
       slab(4,2,8,2,3.82,SILVER,inset=.07),slab(3,11,10,2,3.74,STEEL,inset=.08),
       slab(4,4,8,7,3.09,NAVY,inset=.05),slab(5,5,7,6,3.24,GLASS,GLASS,inset=.025),
       slab(4,3,entry['tier'],1,4.32,NAVY,SIGNAL,inset=.12),slab(3,13,10,1,1.35,INK)]
    for x in (4,6,8,10):
        p.append(slab(x,13,1,2,2.06,SILVER,inset=.045))
    for x in (2,12):
        p.extend([slab(x,4,2,7,3.64,STEEL,inset=.09),
                  slab(3 if x==2 else 11,3,2,2,3.97,SILVER,inset=.17),
                  slab(x,10,2,2,3.93,STEEL,inset=.18)])
    # Edge fittings stay inside the original silhouette. They are most visible
    # when the item is in hand, or viewed in profile.
    group=entry['group']
    if group in ('heat','cold','smelt','flight','efficiency','speed'):
        rails=[(5,1,STEEL),(7,1,SIGNAL),(9,1,STEEL)]
    elif group in ('shield','eternal','fall','area','magnet'):
        rails=[(4,3,STEEL),(9,3,STEEL)]
    elif group in ('aquatic','oxygen','food','regeneration','battery','repair'):
        rails=[(5,1,SILVER),(6,3,SIGNAL),(9,1,SILVER)]
    else:
        rails=[(6,2,SIGNAL),(9,1,STEEL)]
    for x in (1,14):
        for y,h,color in rails:
            p.append(slab(x,y,1,h,3.28,color,inset=.06))
    p.extend(emboss(entry))
    return p


def create(entry):
    tex='ascensioncore:item/'+entry['id']
    # Keep the display aligned to the inventory pixel grid at small sizes.
    display={'gui':pose([0,0,0],[0,0,0],1),
             'fixed':pose([0,180,0],[0,0,0],1),
             'ground':pose([0,0,0],[0,2,0],.45)}
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand]=pose([0,-53,0],[-.45,3.71,-2.54],.46)
        display['thirdperson_'+hand]=pose([0,-90,0],[0,2,.4],.58)
    return {'textures':{'surface':tex,'particle':tex},'display':display,'elements':cartridge(entry)}
