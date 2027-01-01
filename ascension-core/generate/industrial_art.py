"""Hand-pixelled panels. In the unrotated model the operator stands north."""
import json

from pixels import png, rgb, tint

# 12x12 inserts surrounded by a two-pixel zinc frame.
INSERTS = {
    'exotic_refinery': """
.---....---.
.+==.##.==+.
.###.##.###.
.oo#.##.#oo.
.o+#.##.#o+.
.==#.##.#==.
.+o#.##.#++.
.+=#.##.#==.
.###.##.###.
.---.==.---.
....#++#....
----....----""",
    'precision_assembler': """
##--####--##
##oo####oo##
..==....==..
..||....||..
..##....##..
..==....==..
..oo....oo..
............
-####--####-
==+==++==+==
..##....##..
--..----..--""",
    'ascension_fabricator': """
....-==-....
..-==..==-..
.-=#.##.#=-.
.=#.----.#=.
-=.-.oo.-.=-
+.#-o++o-#.+
+.#-o++o-#.+
-=.-.oo.-.=-
.=#.----.#=.
.-=#.##.#=-.
..-==..==-..
....-==-....""",
    'precision_casing': """
##--------##
#-########-#
-#========#-
-#........#-
-#--------#-
-#........#-
-#--------#-
-#........#-
-#--------#-
-#========#-
#-########-#
##--------##""",
    'resonant_casing': """
-==------==-
=#-######-#=
=-#------#-=
-#-######-#-
-#-#====#-#-
-#-#=..=#-#-
-#-#=..=#-#-
-#-#====#-#-
-#-######-#-
=-#------#-=
=#-######-#=
-==------==-""",
    'induction_coil': """
-##########-
--||----||--
.++++++++++.
.==========.
..||####||..
.++++++++++.
.==========.
..||####||..
.++++++++++.
.==========.
--||----||--
-##########-""",
    'assembly_head': """
#----------#
.==========.
#-########-#
..||....||..
..||....||..
.-##----##-.
.#++++++++#.
..==....==..
..##....##..
............
===------===
##-######-##""",
    'sealed_retort': """
--########--
..========..
.-########-.
.#||......#.
.#|...o...#.
.#|.o...o.#.
.#|o==oo==#.
.#|=oooo=o#.
.#==oooo==#.
.-########-.
..========..
--########--""",
    'feed': """
##--------##
#..######..#
..#......#..
.#...==...#.
.#..====..#.
.#.======.#.
.#...==...#.
.#...==...#.
.#........#.
..#......#..
#..######..#
##--------##""",
    'power': """
---######---
--#......#--
-#....==..#-
#....==....#
#...==.....#
#..======..#
#..======..#
#.....==...#
#....==....#
-#..==....#-
--#......#--
---######---""",
}


def panel(name, color, active=False):
    c = rgb(color)
    palette = dict(zip('.#-|', map(rgb, ('10182b','293347','48566b','aebed1'))))
    palette.update({'=': tint(c,.84), '+': tint(c,1.5), 'o': tint(c,active) if active else tint(c,.38)})
    lines = INSERTS[name].strip().splitlines()
    assert len(lines)==12 and all(len(l)==12 for l in lines), name
    pic=[]
    for y in range(16):
        row=[]
        for x in range(16):
            edge = min(x,y,15-x,15-y)
            if edge>1:
                p=palette[lines[y-2][x-2]]
                if x+y>16:
                    p=tint(p,.86)
            elif x in (1,14) and y in (1,14):
                p=palette['|' if y==1 else '-']
            else:
                p=rgb(('1e2535','12192a')[x+y>=15] if edge==0 else ('75879a','39445a')[x+y>=15])
            row.append(p)
        pic.append(row)
    return pic

# Small machined surfaces reused like real workshop finishes. Bounding boxes and
# feature placement for each part are authored below in Minecraft model units.
FINISH = {
    'mint': ('177f81','37d8bc','baffec'),
    'frame': ('232b37', '43516a', '83909b'),
    'steel': ('384655', '647787', 'afbbc5'),
    'porcelain': ('5b5751', 'a8a394', 'e3dfd1'),
    'green': ('15332c', '286f5f', '75c5a7'),
    'blue': ('1a2a4b', '36578a', '85acec'),
    'bronze': ('4a2c23', '98603f', 'db9b68'),
    'gold': ('523d2b', 'a5763e', 'e2c37a'),
    'rubber': ('121722', '25303a', '5e6977'),
}

FACES = ('north', 'south', 'east', 'west', 'up', 'down')


def solid(low, high, material, **overrides):
    return {'from':low, 'to':high,
            'faces':{side:{'texture':'#'+overrides.get(side,material),'uv':[0,0,16,16]}
                     for side in FACES}}


def surfaces(assets):
    base = assets/'textures/block/industrial'
    for material, colors in FINISH.items():
        shade, normal, edge = map(rgb, colors)
        pixels = []
        for y in range(16):
            row = []
            for x in range(16):
                if y == 0 or x == 0:
                    p = edge
                elif y == 15 or x == 15 or (y, x) in ((2,13), (13,2)):
                    p = shade
                else:
                    p = tint(normal, 1+(15-y)/110) if (y%5 != 4) else tint(normal, .94)
                row.append(p)
            pixels.append(row)
        png(base/(material+'.png'), pixels)


def finish_keys():
    return {k: 'ascensioncore:block/industrial/'+k for k in FINISH}


def controller_sockets():
    # Item ports face the operator's left and right. The three lightning
    # plates remain flush with the surfaces touched by actual power cables.
    return [
        solid((14,5,5),(16,11,11),'green',east='input'),
        solid((0,5,5),(2,11,11),'bronze',west='output'),
        solid((5,15,5),(11,16,11),'frame',up='energy'),
        solid((4,0,4),(12,1,12),'frame',down='energy'),
        solid((5,5,14),(11,11,16),'frame',south='energy'),
    ]


def separator_controls():
    # A jacketed crucible seen through the central inspection port. Two
    # return pipes turn back into the condenser above the furnace.
    parts=[
        solid((1,1,1),(15,3,15),'frame'),
        solid((2,3,4),(14,12,14),'green'),
        solid((3,12,4),(13,14,13),'steel'),
        solid((4,14,5),(12,15,12),'green'),
        solid((4,3,1),(12,12,4),'rubber'),
        solid((5,5,.5),(11,11,1),'bronze',north='panel'),
        solid((5,3,0),(11,4,1),'frame'),
        solid((6,4,.25),(10,5,1),'signal'),
        solid((5,12,2),(11,13,4),'green'),
    ]
    for x in (1,12):
        parts.extend([
            solid((x,3,1),(x+3,5,4),'steel'),
            solid((x+.5,5,1.5),(x+2.5,12,3.5),'bronze'),
            solid((x,12,1),(x+3,14,4),'bronze'),
            solid((x+.5,14,2),(x+2.5,15,9),'bronze'),
            solid((x+.25,7,1.25),(x+2.75,9,3.75),'signal'),
            solid((x,10,1),(x+3,11,4),'green'),
        ])
    for x in (1,14):
        for y in (4,7,10):
            parts.append(solid((x,y,11.5),(x+1,y+1,14),'steel'))
    return parts


def assembly_controls():
    # A short roller bed runs out of the open throat. Only the lit block
    # lowers its twin grippers, leaving the mechanical guide posts fixed.
    parts=[
        solid((1,1,1),(15,3,15),'frame'),
        solid((2,3,8),(14,13,14),'blue'),
        solid((4,3,0),(12,4,8),'rubber'),
        solid((1,11,1),(15,14,8),'blue'),
        solid((4,14,3),(12,15,12),'frame'),
        solid((5,10,0),(11,14,1),'frame',north='panel'),
    ]
    for z in (1,3,5,7):
        parts.append(solid((4,4,z),(12,5,z+1),'steel'))
    for x in (2,12):
        parts.extend([
            solid((x,3,1),(x+2,5,8),'blue'),
            solid((x,5,4),(x+2,11,7),'steel'),
            solid((x,5,1),(x+2,9,3),'frame'),
            solid((x,9,1),(x+2,11,3),'gold'),
            solid((x,3,0),(x+2,4,1),'signal'),
        ])
    return parts


def gripper():
    return [solid((6,8,3),(10,11,7),'steel'),
            solid((5,7,2),(11,8,7),'signal'),
            *[solid((x,6,3),(x+1,7,6),'gold') for x in (5,10)]]


def punch():
    # Telescopes into the fixed head. The underside stops at the die, y=4.
    return [solid((6.5,8,6.5),(9.5,11.5,9.5),'steel'),
            solid((5,7.5,4),(11,8,12),'blue'),
            solid((5.5,7,5),(10.5,7.5,11),'gold'),
            # Wrap the moving crosshead around all four sides of the die so
            # the stroke stays visible across the line and from above.
            solid((4.25,7.5,2),(11.75,9.5,4),'gold'),
            solid((4.25,7.5,12),(11.75,9.5,14),'gold'),
            solid((1,7.5,6),(5,9.5,10),'gold'),
            solid((11,7.5,6),(15,9.5,10),'gold'),
            solid((.75,8,6.5),(1,9,9.5),'signal'),
            solid((15,8,6.5),(15.25,9,9.5),'signal'),
            solid((5,8,1.75),(11,9,2),'signal'),
            solid((5,8,14),(11,9,14.25),'signal')]


def synthesis_core():
    # Four gilded prongs guard the suspended star. A rear spine supports
    # the FE socket above the aperture without covering the front.
    parts=[
        solid((1,1,1),(15,3,15),'frame'),
        solid((4,3,2),(12,4,13),'porcelain'),
        solid((5,4,4),(11,5,10),'gold'),
        solid((6,5,5),(10,6,9),'signal'),
        solid((4,4,11),(12,15,14),'frame'),
        solid((5,14,5),(11,15,11),'gold'),
        solid((6,13,5),(10,14,9),'signal'),
        solid((4,2,0),(12,5,1),'gold',north='panel'),
        solid((6,3,1),(10,4,2),'frame'),
    ]
    for x in (2,12):
        parts.extend([
            solid((x,3,5),(x+2,12,11),'gold'),
            solid((x,12,5),(x+2,14,11),'porcelain'),
            solid((x,6,3),(x+2,11,5),'porcelain'),
            solid((x+.5,7,2.5),(x+1.5,10,3),'signal'),
            solid((x,4,1),(x+2,6,5),'gold'),
            solid((x,3,1),(x+2,4,2),'frame'),
        ])
    return parts


def rotor():
    parts=[
        solid((6,8,4),(10,11,8),'core'),
        solid((7,6.5,5),(9,8,7),'core'),
        solid((7,11,5),(9,12.5,7),'core'),
        solid((7,8.5,3),(9,10.5,4),'signal'),
    ]
    for x in (4.5,10):
        parts.append(solid((x,9,5),(x+1.5,10,7),'core'))
    return parts


CONTROLS = {
    'exotic_refinery': separator_controls,
    'precision_assembler': assembly_controls,
    'ascension_fabricator': synthesis_core,
}


def precision_deck():
    parts=[
        solid((0,0,0),(16,2,16),'frame'),
        solid((2,2.25,2),(14,11.75,14),'steel'),
        solid((0,12,0),(16,14,16),'frame'),
        solid((1,14,1),(15,15,15),'rubber'),
    ]
    for x in (0,13):
        for z in (0,13):
            parts.extend([solid((x,2,z),(x+3,4,z+3),'blue'),
                          solid((x+.5,4,z+.5),(x+2.5,10,z+2.5),'frame'),
                          solid((x,10,z),(x+3,12,z+3),'blue')])
    for i in (1,14):
        parts.extend([solid((4,4,i),(12,10,i+1),'frame',north='face',south='face'),
                      solid((i,4,4),(i+1,10,12),'frame',east='face',west='face')])
    return parts


def deck_rails(cross_x, cross_z):
    parts=[]
    if cross_x:
        parts.extend(solid((0,15,z),(16,16,z+1),'steel') for z in (3,12))
    if cross_z:
        runs=((0,3),(4,12),(13,16)) if cross_x else ((0,16),)
        parts.extend(solid((x,15,a),(x+1,16,b),'steel') for x in (3,12) for a,b in runs)
    if not parts:
        parts.append(solid((3,15,3),(13,16,13),'blue'))
    return parts


def sealed_chamber(above, below):
    # Lids and feet disappear at a stack joint. The sight strips show
    # the heated charge, with copper pipes continuous across blocks.
    lo,hi=0 if below else 3,16 if above else 12
    parts=[solid((4,lo,4),(12,hi,12),'green')]
    for x in (2,12):
        for z in (2,12):
            parts.append(solid((x,lo,z),(x+2,hi,z+2),'bronze'))
    for i in (3,12):
        parts.extend([
            solid((5,lo,i),(11,hi,i+1),'rubber',north='face',south='face'),
            solid((i,lo,5),(i+1,hi,11),'rubber',west='face',east='face'),
        ])
    for y in (4,10):
        parts.append(solid((1.5,y,1.5),(14.5,y+1,14.5),'steel'))
    if not below:
        parts.extend([solid((1,0,1),(15,2,15),'frame'),
                      solid((2,2,2),(14,3,14),'green')])
    if not above:
        parts.extend([solid((1,12,1),(15,13,15),'green'),
                      solid((3,13,3),(13,14,13),'steel'),
                      solid((5,14,5),(11,15,11),'bronze'),
                      solid((6,15,6),(10,16,10),'frame')])
    return parts


def press_actuator():
    parts=[
        solid((1,0,1),(15,2,15),'frame'),
        solid((4,2,1),(12,3,15),'rubber'),
        solid((5,3,5),(11,4,11),'steel'),
        solid((1,12,2),(15,14,14),'blue'),
        solid((3,14,4),(13,15,12),'frame'),
        solid((5,15,5),(11,16,11),'blue'),
        solid((5,10,5),(11,12,11),'rubber'),
        solid((5,9,4),(11,10,12),'blue'),
        solid((6,8,5),(10,9,11),'gold'),
    ]
    for x in (1,12):
        for z in (3,10):
            parts.extend([solid((x,2,z),(x+3,5,z+3),'blue'),
                          solid((x+1,5,z+1),(x+2,11,z+2),'steel'),
                          solid((x,11,z),(x+3,12,z+3),'gold')])
    for z in (1,14):
        parts.append(solid((4,11,z),(12,14,z+1),'frame',north='face',south='face'))
    return parts

def resonant_foundation():
    # White ceramic sandwiches a dark field cage. Four golden traces
    # converge on the contact in the middle of each tile.
    parts=[solid((0,0,0),(16,2,16),'frame'),
           solid((1,2,1),(15,3,15),'gold'),
           solid((2,3.25,2),(14,11.75,14),'frame'),
           solid((0,12,0),(16,14,16),'porcelain'),
           solid((1,14,1),(15,15,15),'rubber'),
           solid((5,15,5),(11,16,11),'gold',up='face')]
    for x in (1,12):
        for z in (1,12):
            parts.append(solid((x,3,z),(x+3,12,z+3),'porcelain'))
    for a,b in ((0,5),(11,16)):
        parts.extend([solid((7,15,a),(9,16,b),'gold'),
                      solid((a,15,7),(b,16,9),'gold')])
    for i in (1,14):
        parts.extend([solid((5,4,i),(11,11,i+1),'gold',north='face',south='face'),
                      solid((i,4,5),(i+1,11,11),'gold',west='face',east='face')])
    return parts


def light_strips(assets,write,name,ramp,segments):
    # A strip follows each exposed facet, leaving rails and posts clear.
    path='block/industrial/'+name
    png(assets/('textures/'+path+'.png'),[[rgb(c)]*16 for c in ramp+ramp[::-1]])
    facets=[]
    for a,b,r in segments:
        for side,lo,hi in [('north',(a,7,r),(b,9,r+.1)),('south',(a,7,15.9-r),(b,9,16-r)),
                           ('west',(r,7,a),(r+.1,9,b)),('east',(15.9-r,7,a),(16-r,9,b))]:
            face=dict(texture='#light',uv=[0,0,16,16],tintindex=0)
            facets.append({'from':lo,'to':hi,'faces':{side:face},'shade':False})
    tex='ascensioncore:'+path
    write(assets,'models/block/'+name,dict(parent='minecraft:block/block',
        textures=dict(light=tex,particle=tex),elements=facets))


def production_lights(assets,write):
    """Unlit housing stays in the chunk. Overlay just the active panel pixels."""
    def overlay(name,pixels,facets):
        path='block/industrial/'+name
        png(assets/('textures/'+path+'.png'),pixels)
        tex='ascensioncore:'+path
        elements=[]
        for side,low,high in facets:
            face=dict(texture='#lamp',uv=[0,0,16,16],tintindex=0)
            elements.append(dict(shade=False,**{'from':low,'to':high,'faces':{side:face}}))
        write(assets,'models/block/'+name,dict(parent='minecraft:block/block',
            textures=dict(lamp=tex,particle=tex),elements=elements))

    def windows(inset,low,high):
        r=inset-.035
        return [('north',(5,low,r),(11,high,r+.1)),('south',(5,low,15.9-r),(11,high,16-r)),
                ('west',(r,low,5),(r+.1,high,11)),('east',(15.9-r,low,5),(16-r,high,11))]

    top=[('up',(5,15.96,5),(11,16.035,11))]
    # Four identical paths meet at a stepped amber ring, then light its centre.
    amber=list(map(rgb,['fffcd5','ffce55','ff821d','cc4c0c','802d09']))
    for frame in range(10):
        panel_pixels=[[None]*16 for _ in range(16)]
        for y in range(2,14):
            for x in range(2,14):
                u,v=min(x,15-x),min(y,15-y)
                a,b=sorted((u,v))
                step={(2,3):0,(2,4):0,(3,3):1,(3,4):1,(4,4):2,(4,5):2,
                      (5,5):3,(5,6):3,(6,6):4,(6,7):4,(7,7):5}.get((a,b))
                if step is None or frame<step: continue
                age=frame-step
                if step==4 and frame>=6:
                    age=frame-5
                if age<len(amber):
                    panel_pixels[y][x]=amber[age]
        overlay('resonance_'+str(frame),panel_pixels,windows(1,4,11)+top)

    # Sight glass between the steel bands. A sloping meniscus rolls across
    # the charge as bubbles rise and break at the surface.
    wave=(0,1,2,1,0,-1,-2,-1)
    for frame in range(8):
        pixels=[[None]*16 for _ in range(16)]
        surface=[7+wave[(frame+x//3)%8]+wave[frame] for x in range(16)]
        for x in range(2,14):
            for y in range(1,15):
                depth=y-surface[x]
                color='0a2630' if depth<0 else 'b5fff0' if depth==0 else '30ebc0' if depth==1 else '15b99a' if depth<4 else '0c6d68'
                if x in (2,13): color='164751' if depth<0 else '228378'
                pixels[y][x]=rgb(color)
        for i,x in enumerate((4,8,11)):
            y=13-(2*frame+5*i)%12
            if y<=surface[x]-3: continue
            pixels[y][x]=rgb('d2ffef')
            if i!=1: pixels[y+1][x]=rgb('58ffdc')
        overlay('retort_'+str(frame),pixels,windows(3,5.02,9.98))

    # Only single coils have this exposed terminal above the ceramic collar.
    colors=list(map(rgb,['e86b13','ff9730','ffc954','ffe291','fffbc4']))
    cap=[[colors[min(4,x,y,15-x,15-y)] for x in range(16)] for y in range(16)]
    overlay('coil_tip',cap,[(side,(5.975,9,5.975),(10.025,10.025,10.025))
                            for side in ('north','south','east','west','up')])

    # Follow the exact bolt on the FE plate. Keep its metal frame visible.
    bolt=[[None]*16 for _ in range(16)]
    for y,row in enumerate(INSERTS['power'].strip().splitlines(),2):
        for x,pixel in enumerate(row,2):
            if pixel=='=': bolt[y][x]=rgb('ffffff')
    overlay('refined',bolt,top)


def induction_pillar(above, below):
    short=not (above or below)
    lo=0 if below else 2
    hi=16 if above else 8 if short else 14
    parts=[solid((4,lo,4),(12,hi,12),'rubber')]
    if not below:
        parts.append(solid((1,0,1),(15,2,15),'porcelain'))
    if not above:
        if short:
            parts.extend([solid((4,8,4),(12,9,12),'porcelain'),
                          solid((6,9,6),(10,10,10),'gold')])
        else:
            parts.append(solid((1,14,1),(15,16,15),'porcelain'))
    for y in ((2.5,5.5) if short else (2.5,5.5,8.5,11.5)):
        # Stepped windings read as octagons in plan view.
        metal='gold' if y in (5.5,11.5) else 'bronze'
        parts.extend([solid((3,y,3),(13,y+2,13),metal),
                      solid((5,y,2),(11,y+2,3),metal),
                      solid((5,y,13),(11,y+2,14),metal),
                      solid((2,y,5),(3,y+2,11),metal),
                      solid((13,y,5),(14,y+2,11),metal)])
    if not short:
        for x in (1,13):
            for z in (1,13):
                parts.append(solid((x,lo,z),(x+2,hi,z+2),'porcelain'))
    return parts


def diagnostics(assets,write):
    from modules import MODULES, SIGNALS

    # The LCD measures 10 by 5. Double each scanline to keep square pixels
    # on a standard 16 by 16 texture. Read both sides from left to right.
    def lcd(x,y,width,height,tex,tinted=False):
        result=[]
        for side,lo,hi in [('south',4.51,4.56),('north',.44,.49)]:
            u=x if side=='south' else 16-x-width
            face=dict(texture='#'+tex,uv=[0,0,16,16])
            if tinted:
                face['tintindex']=0
                shift=.04 if side=='south' else -.04
                lo+=shift
                hi+=shift
            result.append({'from':[u,y,lo],'to':[u+width,y+height,hi],
                           'shade':False,'faces':{side:face}})
        return result

    def part(name,texture,elements):
        loc='ascensioncore:block/station/'+texture
        write(assets,'models/block/station/'+name,dict(parent='minecraft:block/block',
            textures=dict(pixel=loc,particle=loc),elements=elements))

    base=assets/'textures/block/station'
    for entry in MODULES:
        signal=rgb(SIGNALS[entry['tier']-1])
        image=[[rgb('081627')]*16 for _ in range(8)]
        for y,line in enumerate(entry['glyph'].split('/')):
            for x,c in enumerate(line):
                if c!='.':
                    image[y+1][x+1]=signal
        for x in range(5):
            image[1][9+x]=signal if x<entry['tier'] else rgb('203149')
        for x in range(4):
            image[4][8+2*x]=image[5][8+2*x]=rgb('284355')
        name=entry['id']
        png(base/(name+'.png'),[row for row in image for _ in range(2)])
        part(name,name,lcd(3,10.5,10,5,'pixel'))

    png(base/'white.png',[[rgb('ffffff')]*16 for _ in range(16)])
    # A continuous glass lens. Only the two outer slices have end faces.
    for name,ends in [('rail',()),('rail_start',('north',)),('rail_end',('south',))]:
        rails=[]
        for x in (1.5,12.5):
            band=solid((x-.02,12,5.98 if 'north' in ends else 6),
                       (x+2.02,13.025,6.77 if 'south' in ends else 6.75),'pixel')
            band['shade']=False
            band['faces']={side:band['faces'][side] for side in ('up','east','west',*ends)}
            for face in band['faces'].values():
                face['tintindex']=0
            rails.append(band)
        part(name,'white',rails)
    for i in range(4):
        contact=solid((6.24+i,10.62,5.4),(6.76+i,12.29,7.32),'pixel')
        contact['shade']=False
        for face in contact['faces'].values():
            face['tintindex']=0
        bars=lcd(8+1.25*i,11.75,.625,1.25,'pixel',True)
        part('contact_'+str(i),'white',[contact,*bars])


def station(assets,write):
    diagnostics(assets,write)
    # The station has no facing property. The diagnostics are visible on
    # both sides of the raised display, with a work cradle on the south.
    name='modification_station'
    path='block/'+name
    key='ascensioncore:'+path
    palette=dict(zip('.-+ogw',map(rgb,('091828','154354','39ddcb','ffb64b','277887','cefff4'))))
    lines=[
        '................','.gggggggggggggg.','................','..-+++-....ooo..',
        '.-+www+-........','.+w---w+..+++++.','.+-+++-+........','.+-+.+-+..+++...',
        '.+-+++-+........','.+w---w+..gggg..','.-+www+-........','..-+++-...oo....',
        '...o.o..........','................','.gggggggggggggg.','................']
    png(assets/('textures/'+path+'.png'),[[palette[c] for c in line] for line in lines])
    parts=[
        solid((0,0,0),(16,2,16),'frame'),
        solid((1,2,1),(15,8,15),'blue'),
        solid((0,8,0),(16,9,16),'steel'),
        solid((1,9,1),(15,10,15),'rubber'),
        solid((2,10,1),(14,16,4),'frame'),
        solid((3,10.5,4),(13,15.5,4.5),'steel',south='screen'),
        solid((3,10.5,.5),(13,15.5,1),'steel',north='screen'),
        # Separate cartridge socket behind the insulated work surface.
        solid((4,10,4.75),(12,10.5,7.5),'rubber'),
        solid((4,10,7.5),(12,11,15.75),'mint'),
        solid((4,11,7.5),(12,11.5,15.5),'frame'),
        solid((4.25,11.5,7.75),(11.75,11.625,15.25),'rubber'),
        solid((3,3,15),(13,7,15.5),'frame'),
    ]
    for x in (1,12):
        parts.extend([solid((x,10,5),(x+3,12,14),'steel'),
                      solid((x+.5,12,6),(x+2.5,13,12),'rubber'),
                      solid((x,3,0),(x+3,7,1),'steel')])
    for x in (6,7,8,9):
        parts.append(solid((x+.15,10.5,5.44),(x+.85,12.25,7.28),'gold'))
    for x in (0,15):
        for y in (3,5,7):
            parts.append(solid((x,y,4),(x+1,y+1,12),'frame'))
    for x,material in ((4,'mint'),(6,'mint'),(10,'bronze')):
        parts.append(solid((x,5,15.5),(x+1.5,6,16),material))
    model(assets,write,path,parts,dict(finish_keys(),screen=key,particle=key))
    write(assets,'models/item/'+name,{'parent':key})
    write(assets,'blockstates/'+name,{'variants':{'':{'model':key}}})


def model(assets, write, path, elements, textures):
    # Skip a face if one neighbour covers it entirely, including flush joints.
    for box in elements:
        for side,axis,positive in [('west',0,False),('east',0,True),('down',1,False),
                                   ('up',1,True),('north',2,False),('south',2,True)]:
            plane=box['to' if positive else 'from'][axis]
            for other in elements:
                lo,hi=other['from'],other['to']
                if not (lo[axis]<=plane<hi[axis] if positive else lo[axis]<plane<=hi[axis]):
                    continue
                if all(lo[i]<=box['from'][i] and box['to'][i]<=hi[i] for i in range(3) if i!=axis):
                    del box['faces'][side]
                    break
    write(assets,'models/'+path, {
        'parent': 'minecraft:block/block',
        'textures': textures,
        'elements': [box for box in elements if box['faces']],
    })


def part(name, assets, write):
    path = 'block/'+name
    key = 'ascensioncore:'+path
    textures = dict(finish_keys(), face=key, particle=key)
    switchover = {
        'sealed_retort': ('stack_above', 'stack_below', sealed_chamber),
        'induction_coil': ('stack_above', 'stack_below', induction_pillar),
        'precision_casing': ('rail_x', 'rail_z', lambda x,z: precision_deck()+deck_rails(x,z)),
    }
    if name in switchover:
        first, second, describe = switchover[name]
        variants = {}
        for a in (False, True):
            for b in (False, True):
                suffix = f'_{int(a)}{int(b)}' if a or b else ''
                model(assets, write, path+suffix, describe(a,b), textures)
                variants[f'{first}={str(a).lower()},{second}={str(b).lower()}'] = {'model':key+suffix}
    else:
        elements = press_actuator() if name == 'assembly_head' else resonant_foundation()
        model(assets, write, path, elements, textures)
        variants = {'': {'model': key}}
    write(assets,'blockstates/'+name, {'variants':variants})
    write(assets,'models/item/'+name, {'parent':key})


def glow(color, brightness):
    c = rgb(color)
    return [[tint(c, brightness * (1.14 if x < 8 and y < 8 else .93))
             for x in range(16)] for y in range(16)]


def animation(assets, path, speed):
    metadata = assets/('textures/'+path+'.png.mcmeta')
    metadata.write_text(json.dumps({'animation': {'frametime': speed, 'interpolate': True}})+'\n', encoding='utf8')


def controller(name, image, assets, write):
    from processes import MACHINES
    path='block/'+name
    key='ascensioncore:'+path
    color=MACHINES[name][1]
    if name == 'exotic_refinery':
        surfaces(assets)
        production_lights(assets,write)
        light_strips(assets,write,'vent_light',
                     ['0ca568','0ec97d','19e88c','26f896','34ffa7','56ffb3','68ffc0','88ffcd'],
                     [(6,10,.93)])
    panels={'_on':sum((panel(name,color,strength) for strength in (.76,1,1.32,1)), []),
            '_in':panel('feed','49cbbc'), '_out':panel('feed','fd9a57')[::-1], '_fe':panel('power','ffc758')}
    animation(assets, path+'_on', 5 if name == 'precision_assembler' else 8)
    if name == 'ascension_fabricator':
        light_strips(assets,write,'coil_light',
                     ['ff750d','ff9621','ffb72b','ffd343','ffeb70','fff291','fff9bf','ffffde'],
                     [(3.1,4.95,2.93),(5.05,10.95,1.93),(11.05,12.9,2.93)])
        panels['_core'] = glow('efa74e', .72)
        panels['_core_on'] = sum((glow('ffd06d', strength) for strength in (.88,1,1.35,1)), [])
        animation(assets, path+'_core_on', 5)
    signal={'exotic_refinery':'ff7432','precision_assembler':'43dcff','ascension_fabricator':'54fcdc'}[name]
    panels['_signal']=glow(signal,.32)
    panels['_signal_on']=sum((glow(signal,f) for f in (.92,1.12,1.38,1.12)),[])
    animation(assets,path+'_signal_on',4)
    for suffix,picture in panels.items():
        png(assets/('textures/'+path+suffix+'.png'),picture)
    for suffix in ('','_on'):
        textures = dict(finish_keys(), panel=key+suffix, input=key+'_in', output=key+'_out',
                        energy=key+'_fe', particle=key)
        if name == 'ascension_fabricator':
            textures['core'] = key+'_core'+suffix
        textures['signal']=key+'_signal'+suffix
        parts=CONTROLS[name]()+controller_sockets()
        moving={'precision_assembler':gripper,'ascension_fabricator':rotor}.get(name)
        if moving:
            if suffix:
                if moving==gripper:
                    # Fixed sleeve covers the stem throughout its two-pixel travel.
                    parts.append(solid((5.75,9,2.75),(10.25,11,7.25),'frame'))
                    model(assets,write,'block/punch',punch(),textures)
                model(assets,write,'block/'+moving.__name__,moving(),textures)
            else:
                parts.extend(moving())
        model(assets, write, path+suffix, parts, textures)
    write(assets,'blockstates/'+name,{'variants':{
        f'facing={face},lit={str(lit).lower()}':dict(model=key+('_on' if lit else ''),y=rot*90)
        for rot,face in enumerate(('north','east','south','west')) for lit in (False,True)}})
    write(assets,'models/item/'+name,{'parent':key})


def translations(text):
    entries = {
        'missing_at': ('Falta %s em %s, %s, %s.', 'Missing %s at %s, %s, %s.'),
        'ready': ('Estrutura formada', 'Structure formed'),
        'waiting': ('Aguardando insumos', 'Waiting for inputs'),
        'sample': ('Falta o catalisador · veja o JEI', 'Missing catalyst · check JEI'),
        'invalid': ('Combinação inválida · consulte o JEI', 'Invalid inputs · check JEI'),
        'full': ('Saída cheia para este lote', 'Output blocked for this batch'),
        'unloaded': ('Aguardando chunks da estrutura', 'Waiting for structure chunks'),
        'paused': ('Pausa por redstone', 'Paused by redstone'),
        'energy': ('Energia insuficiente', 'Insufficient energy'),
        'reserve': ('Reserve %s FE para iniciar', 'Store %s FE to start'),
        'running': ('Em operação', 'Running'),
        'module': ('Recoloque a cabeça do lote duplo', 'Replace the parallel assembly head'),
        'refinery_title': ('Refinaria de exóticos', 'Exotic Refinery'),
        'misaligned': ('Vire o painel para %s', 'Face the panel %s'),
        'face.north': ('norte', 'north'),
        'face.south': ('sul', 'south'),
        'face.east': ('leste', 'east'),
        'face.west': ('oeste', 'west'),
        'formed': ('Formada', 'Formed'),
        'incomplete': ('Incompleta', 'Incomplete'),
        'orientation': ('Painel na direção errada', 'Panel facing the wrong way'),
        'chunks': ('Aguardando chunks', 'Waiting for chunks'),
        'ports': ('Entrada à esquerda e saída à direita. FE acima, atrás ou embaixo.',
                  'Input left and output right. FE above, behind or below.'),
        'io_status': ('Portas de acesso', 'Access ports'),
        'ports_help': ('De frente para o painel: insira à esquerda e retire à direita. '
                       'Conecte FE acima, atrás ou embaixo. A redstone pausa a produção.',
                       'Facing the panel: insert left and extract right. '
                       'Connect FE above, behind or below. A redstone signal pauses production.'),
        'exotic_refinery': (
            'Na base, forme uma cruz de carcaças de precisão com retorta no centro, '
            'e complete os dois cantos traseiros. Empilhe duas retortas por canto. '
            'Instale a recuperação térmica atrás do painel.',
            'On the bottom layer, make a cross of precision casings with a retort in the center '
            'and fill the two rear corners. Stack two retorts on each rear corner. '
            'Fit heat recovery behind the panel.'),
        'precision_assembler': (
            'Ponha quatro carcaças em linha para trás do painel. Alargue a segunda e a quarta filas '
            'com carcaças nas laterais. Instale um cabeçote atrás do painel e um no fundo à esquerda.',
            'Run four casings back from the panel. Add casings on both sides of the second and '
            'fourth rows. Place one press behind the panel and one on the back left.'),
        'ascension_fabricator': (
            'Faça um anel de oito carcaças abaixo do painel e estenda uma carcaça à esquerda e '
            'à direita. Coloque uma bobina em cada canto e outra sobre cada bobina traseira. '
            'Feche as torres traseiras com três carcaças ligadas.',
            'Lay a ring of eight casings below the control panel with one more to the left and '
            'one to the right. Place a coil on each corner and another atop each rear coil. '
            'Bridge the rear towers with three casings.'),
        'hint': ('Agache e use a mão vazia para consultar a montagem.',
                 'Sneak and use an empty hand to inspect the assembly.'),
        'discount': ('Retorta · −25% FE/t', 'Retort · −25% FE/t'),
        'discount_idle': ('Retorta instalada', 'Retort fitted'),
        'parallel': ('Cabeçote · 2 lotes', 'Press · 2 batches'),
        'parallel_idle': ('Cabeçote instalado', 'Press fitted'),
        'charge': ('Reserva de ciclo', 'Cycle reserve'),
        'upgrade': ('Módulo opcional · %s', 'Optional module · %s'),
        'upgrade_refinery': ('Retorta atrás do painel · −25% FE/t.',
                             'Retort behind the panel · −25% FE/t.'),
        'upgrade_assembly': ('Cabeçote no terceiro bloco da linha · dois lotes com dobro de insumos e FE/t.',
                             'Press on the third block of the line · two batches at double inputs and FE/t.'),
        'upgrade_absent': ('Módulo opcional ausente', 'Optional module absent'),
        'jei.base': ('Lote básico · %s FE', 'Base batch · %s FE'),
        'jei.exotic_refinery': ('Retorta extra · −25% FE/t', 'Extra retort · −25% FE/t'),
        'jei.precision_assembler': ('Lote duplo · 2× FE/t', 'Double batch · 2× FE/t'),
        'jei.ascension_fabricator': ('Reserva de %s FE', 'Reserve %s FE'),
        'layout': ('Vista de cima · painel para %s', 'Top view · panel faces %s'),
        'layer': ('Nível %s · %s', 'Layer %s · %s'),
        'legend': ('P painel · * opcional · . livre', 'P panel · * optional · . open'),
        'layout_part': ('%s · %s × %s', '%s · %s × %s'),
        'status_label': ('Operação', 'Operation'),
        'rate': ('%s FE/t', '%s FE/t'),
        'lot': ('%s FE ao custo atual', '%s FE at current rate'),
        'remaining': ('%s s de trabalho restante', '%s s of work remaining'),
        'inputs': ('Entrada', 'Input'),
        'output': ('Saída', 'Output'),
        'catalyst': ('O catalisador fica no painel.', 'The catalyst stays in the panel.'),
    }
    for key, (pt, en) in entries.items():
        text('machine.ascensioncore.'+key, pt, en)
