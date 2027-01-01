"""Rough minerals, cut ingots and engineered materials at the native atlas scale."""
from veins import deposit
from mineral_models import palette as mineral_palette, ALLOY_SOURCE
from gear_art import canvas, outline, stamp
from pixels import rgb, tint
from processes import NATURAL

SYMBOLS = {
 'industrial':'54445/5...5/5.7.5/5...5/54445','energy':'...7./..65./.7677/..65./.7...',
 'space':'..7../.656./.575./65656/..5..','quantum':'.7.7./5.6.5/.676./5.6.5/.7.7.',
 'arcane':'..7../.676./57.75/.676./..7..','biotic':'...76/..657/.665./.75../5....',
 'dimensional':'76667/6.5../6.777/6...6/76667','computing':'.5.5./56665/.676./56665/.5.5.',
}


ROUGH = {
 'ascendium':'....6655/...65443277/..6544327552/.75432265443/78433224333/87226654332/72265443227/.2355432278/..2332288/....112',
 'abyssium':'......765/....765543/..765433222/.65432276543/543276554332/27655433222/75433227654/.332765433/..2233322',
 'lunarium':'...7796/..7665427/.754454665/75488455442/65554444482/54427654443/3448544333/.23444322/...2222',
 'solarite':'....76/.7.7654...6/7656543..65/65444338654/84332876543/28787654332/7655443288/854332288/.8228833/..2222',
 'cryonite':'......9/.....965/.....654/..9..654/..656544..9/.6545543.65/.5443543654/9544343554/6543323433/.43322332/..22222',
 'voidium':'.......654/......5431/...765431/..542231..4/.432112354/432143543/32176543/2154432/.3331',
 'astralium':'....7678/..7665438/.754443228/85437432658/84376425443/82334222338/7822236543/.78785432/...8833',
}
CAST = {
 'ascendium_ingot':'.....96666665/....655555554/...65444444452/..654333333452/.655555555542/966666666543/54444444332/3225555222/233333332',
 'abyssium_ingot':'......66555/....66544443/..66543333543/.654335555432/655555544332/43333333322/2555555543/332222222/14444432/1222222',
 'lunarium_ingot':'.....9999666/....665555556/...65555555543/..655555544443/.965555444443/966666666642/55555444432/4444433332/333333332',
 'solarite_ingot':'....7766655/...766554454/..76554555443/.765544444543/766666655554/55444444332/4335553322/233333332',
 'cryonite_crystal':'.......9/......965/.....96554/....9655543/...96555443/..96555443/.96555443/96555443/6544443/543333/43332/.222',
 'voidium_ingot':'......5544/.....642231/....6421114/...76531143/..54321643/.54211643/64211543/5344653/346543/.2222',
 'astralium_ingot':'.....996665/....65557554/...6544444543/..65475444343/.96544445543/65556666543/3444555432/233733332/.2222222',
 'ascendium_alloy':'....99666577/...9654437865/..965443786542/.6544437865432/6555557865432/343337885432/25555788432/2333322232/.22222222',
 'abyssal_alloy':'.....7666655/...765444455/..7543333543/.65433335432/76666666532/2222222232/7555555543/333333333/755555543/22222222',
 'lunasteel':'.....99999996/....655555554/...6555555543/..6555555543/.9666666663/5444444443/333333333/966666662/44444443/2222222',
 'solar_alloy':'.....7766556/....765545656/...76554565432/..76554565432/.76554565432/76656656643/5543343343/333223223/25544554/2222222',
 'cryogenic_alloy':'.....777776/....75555677/...8549654788/..85496547882/.85496547882/75555557782/8444444882/235553322/12222222',
 'interplanetary_alloy':'.....9997777/....965777788/...9657777882/..9657777882/.9657777882/9667777882/844444442/777777782/25555543/2222222',
 'void_alloy':'......766554/....76543332/...642113332/..642117754/.642114543/76555554322/3444443222/231113332/23333222',
 'astral_alloy':'.....996665/....65544556/...6554774543/..75447445432/.65554455432/96666666532/5444444432/333773332/.2222222',
 'quantum_alloy':'....76666677/...754444754/..7543337543/.75433375432/76666677543/5222222543/377777753/22222222',
 'ascension_alloy':'.....9999776/....966677766/...96667776684/..96667776684/.96667776684/99997776668/8666777668/344433344/27777772/1222222',
}
ACCENTS = {
 'ascendium':'738995 364350', 'abyssium':'68c0da 2c425e', 'lunarium':'abaabc 636078',
 'solarite':'ffed92 713928', 'cryonite':'d2edff 637696', 'voidium':'ef80ff 191535',
 'astralium':'ffdc95 313144', 'ascendium_alloy':'a4c8c4 425461', 'abyssal_alloy':'79cedc 253e60',
 'lunasteel':'fbf9ff 686486', 'solar_alloy':'ffdf6e 77413c','cryogenic_alloy':'c3d9ed 51677e',
 'interplanetary_alloy':'b9e8ee 485768','void_alloy':'59e4d3 392356','astral_alloy':'f6dba6 453177',
 'quantum_alloy':'95faf3 2f3050','ascension_alloy':'ffd055 676375',
}
SAMPLES = {
 'ascendium':'..65/.654/6543/4433','abyssium':'...5/..54/6543/3355/5543',
 'lunarium':'..6/64.5/5365/4553','solarite':'..7/765/6545/3453',
 'cryonite':'..9/..65/9654/5543/4433','voidium':'...6/..53/.542/642/32',
 'astralium':'..7/654/5736/3334','ascension':'..9/.767/7654/6532',
}


def specimen(name, palette):
    pic = canvas()
    frame = list(map(rgb,'111928 263348 50637a 95abba cedce4 f9ffff'.split()))
    stamp(pic,4,1,'..1111/.4544431/.2222221/.4011011/.5011011/.4011011/.4011011/.4011011/.3011011/.3011011/.2222221/144333321/122222211'.split('/'),frame)
    stamp(pic,7,10-len(SAMPLES[name].split('/')),SAMPLES[name].split('/'),palette)
    pic[2][9] = palette[5]
    return outline(pic,frame[0])


# Wrap the fracture centres across edges so raw blocks meet without a frame.
def aggregate(name):
    palette=mineral_palette(name)
    seeds = {
        'ascendium':[(2,2),(11,3),(4,9),(13,11),(7,15)],
        'abyssium':[(3,1),(11,3),(4,6),(14,8),(6,11),(1,14),(10,15)],
        'lunarium':[(3,3),(11,1),(7,9),(14,10),(2,14)],
        'solarite':[(1,1),(7,3),(14,5),(2,8),(8,11),(1,14),(13,14)],
        'cryonite':[(2,4),(6,11),(10,5),(14,10),(11,15)],
        'voidium':[(1,2),(5,6),(10,2),(12,9),(3,12),(9,15)],
        'astralium':[(2,2),(6,5),(12,3),(1,9),(10,11),(3,14),(14,14)],
    }
    def facet(x,y):
        def distance(point):
            u,v = point
            dx,dy = (x-u+8)%16-8,(y-v+8)%16-8
            if name == 'abyssium':
                return dx*dx+4*(dy+dx*.25)**2
            if name == 'cryonite':
                return 4*(dx+dy*.42)**2+dy*dy
            return dx*dx+dy*dy
        u,v = min(seeds[name],key=distance)
        dx,dy = (x-u+8)%16-8,(y-v+8)%16-8
        tone = 7 if dx+dy < -2 else 6 if dx < 1 else 5
        if dx+dy > 3 or dy > 3:
            tone = 2
        if name in ('astralium','lunarium') and (dx,dy) in ((1,-1),(0,0)):
            tone = 7 if dx else 8
        if name=='solarite' and dx==0 and dy<=0:
            tone = 8
        if name=='ascendium' and (dx,dy)==(-1,0):
            tone = 11
        if name=='abyssium' and dy==-1:
            tone = 11
        if name=='astralium' and dx==dy==0:
            tone = 11
        if name=='cryonite' and dx==-1 and dy<0:
            tone = 9
        if name=='voidium':
            if tone==2 or dx==dy:
                tone = 4
            if (dx,dy)==(0,-1) and u in (1,10,12):
                tone = 11
            if (dx,dy)==(1,1) and v==6:
                tone = 2
        return palette[tone]
    return [[facet(x,y) for x in range(16)] for y in range(16)]


def panel(name):
    # Face metal, reflected light, inset seam, inlay.
    colors = {
        'ascendium_alloy':'344d50 486366 213639 44bca0',
        'abyssal_alloy':'203655 354c6b 11243c 4180aa','lunasteel':'999ab6 c0c2dc 797e9e d3cfe5',
        'solar_alloy':'9c4d34 b76540 77392d f79c4e','cryogenic_alloy':'638aab 88abcd 47678b a1eafd',
        'interplanetary_alloy':'87949f afbdc6 596673 e49156','void_alloy':'262237 39314a 171728 7858a3',
        'astral_alloy':'3d3969 534d84 28274b b39cdd','quantum_alloy':'624681 795b98 443258 68d3dd',
        'ascension_alloy':'d6d7db f8f7f0 656578 ebb951','ascension_star':'a67333 d6994a 754934 ffd470',
    }
    if name in NATURAL:
        palette=mineral_palette(name)
        tone={'lunarium':7,'cryonite':7,'voidium':5}.get(name,6)
        body,light,seam,accent=(palette[i] for i in (tone,tone+1,tone-1,8 if name=='voidium' else tone+2))
    else:
        body,light,seam,accent = map(rgb,colors[name].split())
        if name in ALLOY_SOURCE:
            palette=mineral_palette(ALLOY_SOURCE[name])
            accent=palette[11] if name not in ('solar_alloy','cryogenic_alloy','ascension_alloy') else palette[8]
    def face(x,y):
        edge = min(x,y,15-x,15-y)
        if name in ALLOY_SOURCE:
            # Inset corner clasps leave a quiet centre on large walls.
            if min(x,15-x)+min(y,15-y)==3 and edge:
                return accent
            if edge==1 and (x in (1,14) and y in (1,14)):
                return seam
        if name=='lunarium':
            k=(y+1)%5
            if y<15 and k==0: return seam
            if k==1: return light
            if x in (10,11) and k==3: return palette[6]
        if name=='solarite':
            if 6<=x<=9 and 6<=y<=9:
                return accent if abs(x-7.5)+abs(y-7.5)==2 else body
            if x+y in (6,7,8) and edge>0: return light
        if name=='ascendium' and x in (2,13) and 5<=y<=10:
            return palette[11] if y in (7,8) else seam
        if name=='cryonite':
            d = (x+2*y)%32
            return light if d in (7,8,9) and x<11 else seam if d>21 and y<13 else tint(body,.96 if x>y else 1)
        if name=='abyssium':
            line = (y+(x//5 if x<8 else (15-x)//5))%8
            return seam if line==7 else light if line==0 else body
        if name=='astralium':
            if (x,y) in [(3,5),(12,11)]: return palette[11]
            if abs(x-3)+abs(y-5)==1: return accent
            return tint(body, .93 if x+y>21 else 1.07 if x+y<9 else 1)
        if name=='voidium':
            if (x,y) in [(3,4),(12,11)]: return palette[11]
            if (x,y) in [(0,5),(1,5),(2,4),(3,4),(4,3),(5,3)]: return accent
            return seam if edge==0 else light if x+y<6 else body
        if name in ('ascendium','ascendium_alloy') and y==2 and x in (2,3,4):
            return accent
        if name=='ascendium_alloy' and x in (6,9):
            return seam if y>4 else light
        if name=='lunasteel' and y in (5,10):
            return seam
        if name=='solarite' and x in (2,13) and y in (2,13):
            return accent
        if name=='solar_alloy' and x in (3,12):
            return accent if 6<=y<=9 else seam
        if name=='cryogenic_alloy' and (x+y)%16 in (5,6):
            return accent if 4<x<9 else light
        if name=='interplanetary_alloy' and y in (3,12):
            return accent
        if name=='void_alloy' and min(x,15-x)+min(y,15-y)<4:
            return accent if edge==1 else seam
        if name=='astral_alloy' and x+y in (6,24):
            return accent if x%4==0 else light
        if name=='abyssal_alloy' and y in (3,4,11,12):
            return seam if y%2 else light
        if name=='quantum_alloy' and (x==3 and y<5 or y==5 and 3<=x<=7):
            return accent if x==7 else seam
        if name in ('ascension_alloy','ascension_star') and y in (2,13):
            return accent if 4<=x<=11 else seam
        if x==15 or y==15: return seam
        if x==0 or y==0: return light
        return tint(body,1.025 if x+y<12 else .975 if x+y>20 else 1)
    return [[face(x,y) for x in range(16)] for y in range(16)]


def mineral(name, kind, color, stone):
    base = name.removeprefix('raw_').removesuffix('_block').removesuffix('_ore').removesuffix('_sample').removesuffix('_ingot').removesuffix('_crystal')
    if kind=='storage' and not name.startswith('raw_'):
        return panel(base)
    metal = rgb('ffeeda' if name=='ascension_alloy' else color)
    palette = [tint(metal,k) for k in (.18,.27,.41,.59,.79,1,1.46)]
    palette += list(map(rgb,ACCENTS.get(base,'ffeeaa 564469').split()))+[rgb('f4ffff')]
    if kind=='ore': return deposit(base)
    if kind=='sample': return specimen(base,palette)
    if kind=='storage': return aggregate(base)
    rows = (ROUGH[base] if kind=='raw' else CAST[name]).split('/')
    pic = canvas()
    stamp(pic,(16-max(map(len,rows)))//2,(16-len(rows))//2,rows,palette)
    return outline(pic, palette[0])
