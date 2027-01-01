"""Original pixel maps shared by the inventory, skin UVs and validation sheets."""
from pixels import rgb, tint

# Ink, graphite, seam, shadow, body, light, rim, signal, glass, glint.
SWATCHES = {
    'ascendium': '101825 202d39 38485a 12595d 13817a 27baa2 74f4c9 ffc56a 0f424b e1fff2',
    'abyssal': '0b122b 12203b 254964 193c74 1d6099 358aca 6dbcf4 44ffe6 073854 d9ffff',
    'lunar': '1a1833 30304b 534e71 706e99 979ac1 c1c5df e7ecff ffac56 393165 fff8f2',
    'solar': '291622 42232a 644244 943924 c55428 eb8135 ffc168 ffdb49 4f1c23 fff6b5',
    'cryogenic': '10213d 1b3655 335c7b 24759b 41aed0 87e4f6 c8faff 7798ff 1a416d ffffff',
    'void': '100d22 201836 392957 533375 7943ab a261dc d496fd 74fce4 240f40 f7ceff',
    'astral': '111125 252449 414777 403884 5f54bf 837beb b6bafa ffe799 2a2266 f4faff',
    'ascension': '211d2a 383649 575875 a56829 d79433 f6c663 ffe9a0 68e4e1 c8ccd9 ffffff',
    'interplanetary': '201920 292533 565362 804939 b6612f d88b50 ffc582 72e4e9 473034 fff8da',
}
PALETTES = {k: list(map(rgb, s.split())) for k,s in SWATCHES.items()}


def canvas(w=16, h=16):
    return [[None]*w for _ in range(h)]


def outline(pic, ink):
    points = [(x,y) for y,r in enumerate(pic) for x,c in enumerate(r) if c]
    for x,y in points:
        for u,v in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if 0<=u<16 and 0<=v<16 and pic[v][u] is None:
                pic[v][u]=ink
    return pic


def stamp(pic, x, y, rows, p):
    for j,row in enumerate(rows):
        for i,k in enumerate(row):
            if k not in ' .':
                assert 0<=x+i<len(pic[0]) and 0<=y+j<len(pic), (x,y,row)
                pic[y+j][x+i]=p[int(k)]


HAFTS = {
 'ascendium':'654 543 221 521 521 521 765 231 553 432 332',
 'abyssal':'763 421 341 451 551 321 711 421 851 451 221',
 'lunar':'652 552 211 221 221 533 664 553 744 331 221',
 'solar':'743 543 411 421 411 421 754 632 552 432 321',
 'cryogenic':'962 541 241 251 251 341 651 965 652 321 321',
 'void':'643 521 511 221 212 212 714 523 411 511 321',
 'astral':'753 641 521 521 752 531 421 431 653 331 221',
 'ascension':'985 655 831 531 521 521 684 955 841 431 221',
 'interplanetary':'643 552 221 211 241 541 741 554 432 421 321',
}


def tool_sprite(family, shape):
    p = PALETTES[family]
    pic = canvas()
    if shape not in SPECIAL:
        from smithy import forge
        return forge(family, shape, p)
    end = 11
    for x, section in enumerate(HAFTS[family].split()[:end],1):
        y = 15-x
        a,b,c = map(int,section)
        pic[y-1][x],pic[y][x],pic[y][x+1] = p[a],p[b],p[c]
    if family == 'astral':
        stamp(pic,2,10,['..7','.65','62','3'],p)
    elif family == 'ascension':
        stamp(pic,1,11,['...5','.985','656','54'],p)
    stamp(pic,5,1,SPECIAL[shape].split('/'),p)
    return outline(pic,p[0])


SPECIAL = {
 'drill':'........96/.......653/.....9664/....6563/...22543/..674223/.6545573/4522573/357543/.333',
 'excavator':'....6.6.6/...65.5.5/..6543535/.65555554/65422243/4547743/342253/.354/.33',
 'multitool':'..66...96/.6554.653/65433554/34.2774/..35772/.6543455/6543..35/443....6/.3',
 'final_multitool':'..96...96/.98553689/98535598/65.2975/..57972/.9854359/9853..589/653....96/.3',
}


# Fully painted face plates, breastplates, shoulder pauldrons, thigh/knee,
# ankle and sole. Inventory silhouettes are painted separately in suit_icons.py.
# Dots are intentional openings in the UV mesh.
PLATES = {
'ascendium':(
 '25466452/54377345/66355366/10022001/47900974/34211243/25133152/.232232.',
 '43....34/65322356/34655643/23699632/12377321/42155124/65422456/13455431/21233212/45422454/22277222/.11..11.',
 '5665/4544/2733/5443/2322/3113/..../..../..../..../..../....',
 '6443/4322/1521/1421/3321/5674/3443/2112/4322/..../..../....',
 '..../..../..../..../..../..../..../5644/2733/4332/6544/2112'),
'abyssal':(
 '.455554./65211256/52777725/17958871/17888871/52777725/44122144/.312213.',
 '25....52/17544571/52177125/35255253/43177134/52122125/35188153/12477421/25255252/13122131/.22..22./........',
 '.554/6543/7722/5341/2311/4112/3521/1721/..../..../..../....',
 '2442/3521/4711/3521/1241/2772/3543/2211/3171/..../..../....',
 '..../..../..../..../..../..../.22./3541/4741/3543/2772/2112'),
'lunar':(
 '.566665./64111146/51896881/51888881/41888881/54188145/26744762/.265562.',
 '55....55/26555562/62111126/55177615/45121215/45166615/35111115/26544562/12655621/21122112/45477454/........',
 '.666/6555/5444/2722/1221/4554/2442/..../..../..../..../....',
 '6555/5544/4474/2222/3113/5665/4554/2222/1221/..../..../....',
 '..../..../..../..../..../..../..../2222/5665/4444/6555/2222'),
'solar':(
 '33255233/54266245/65433456/11777711/37100173/43566534/54211245/23233232',
 '64....46/35544553/12655621/54266245/36544563/13677631/52133125/36522563/13466431/44211244/22177122/.21..12.',
 '7665/6554/4322/6654/4311/5532/3211/4432/..../..../..../....',
 '5543/4321/6543/3321/5421/6775/4554/2211/3421/..../..../....',
 '..../..../..../..../..../..../6543/3221/5543/4321/6776/2312'),
'cryogenic':(
 '..9669../69566596/55699655/23655632/69077096/45200254/34255243/.325523.',
 '96....69/565..565/45699654/25366352/63255236/56244265/35633653/23577532/.523325./.244442./.122221./........',
 '6.96/9565/6554/3543/2432/.33./.2../..../..../..../..../....',
 '9654/6553/3542/2311/2432/5965/3543/2312/.42./..../..../....',
 '..../..../..../..../..../..../6.96/9655/5433/4532/6965/2432'),
'void':(
 '651..234/45311255/23544652/12655321/77000177/41210035/35177124/.321115.',
 '65....33/354..255/12544366/41235653/53267721/35478032/.2357764/..134553/.3411232/25341154/1233212./.2......',
 '65../456./3355/2134/.325/..17/..21/..../..../..../..../....',
 '654./3543/1255/.213/..34/..77/4552/3321/211./..../..../....',
 '..../..../..../..../..../..../65../454./2355/1272/3554/2111'),
'astral':(
 '.65..56./35677653/44599544/15766751/21077012/53188135/35211253/.236632.',
 '56....65/456..654/23577532/53199135/67799776/43177134/25366352/12544521/41255214/25122152/.122221./........',
 '.665/6574/5797/4473/1231/2354/..23/..../..../..../..../....',
 '6643/4553/2752/1271/2321/5675/3754/2311/142./..../..../....',
 '..../..../..../..../..../..../.65./6543/2753/1372/5654/2212'),
'ascension':(
 '99566599/85499458/35977953/45111154/83700738/98244289/15866851/.128821.',
 '95....59/89544598/54899845/35966953/21477412/85199158/98544589/19855891/41988914/85122158/45477454/..2112..',
 '9965/9884/5453/1898/1588/2144/.11./..../..../..../..../....',
 '9854/8943/1588/1221/2442/5975/3584/2188/1411/..../..../....',
 '..../..../..../..../..../..../.99./9855/5488/1878/9955/2112'),
'interplanetary':(
 '26555562/55222255/42177124/17899871/17888871/42477424/35422453/22155122',
 '54....45/35644653/21566512/52211225/45477454/31255213/56122165/45211254/23455432/12133121/55277255/........',
 '6655/5433/7722/3542/2111/2341/..../..../..../..../..../....',
 '6544/5443/2772/2111/3532/4554/2211/3543/2211/..../..../....',
 '..../..../..../..../..../..../..../5443/2722/4543/6554/2222'),
}


def maps(family):
    head, chest, arm, leg, boot = ([r.strip() for r in block.split('/')] for block in PLATES[family])
    for rows,w,h in ((head,8,8),(chest,8,12),(arm,4,12),(leg,4,12),(boot,4,12)):
        assert len(rows)==h and all(len(r)==w for r in rows), (family,rows)
    return head,chest,arm,leg,boot


def armor_sprite(family, part):
    from suit_icons import icon
    p = PALETTES[family]
    rows = icon(family, part)
    w = max(map(len, rows))
    assert w <= 14 and len(rows) <= 14, (family,part,w)
    pic = canvas()
    stamp(pic, (16-w)//2, (16-len(rows))//2, rows, p)
    return outline(pic, p[0])


BACKS = {
    'ascendium':('352253','457754','433334','322223'),
    'abyssal':('254452','512215','712217','412214'),
    'lunar':('455554','526625','521125','527725'),
    'solar':('533335','217712','533335','211112'),
    'cryogenic':('526625','359953','435534','213312'),
    'void':('654132','531254','312455','127753'),
    'astral':('521125','237732','579975','237732'),
    'ascension':('958859','851158','417714','598895'),
    'interplanetary':('521125','237732','255552','231132'),
}


# Profiles run from the rear rim to the visor. Mirror at the opposite temple.
TEMPLES = {
    'ascendium':'23335554/35554334/55432665/32217722/44125517/33124522/23211234/12233221',
    'abyssal':'22234554/35455552/46532127/34517218/27176518/21527217/31211452/12233321',
    'lunar':'34556665/55666554/65111211/54177118/54167118/45211218/32155415/12233222',
    'solar':'32234454/45345664/64235465/22211212/57531717/23211454/55443223/22322112',
    'cryogenic':'25566596/45695665/25654564/32543655/54324567/35421454/25321123/12333221',
    'void':'12553332/33546322/45124654/21132543/17771247/34117432/21531125/12321121',
    'astral':'25465543/36455434/42575145/24597561/31475317/53151234/24322315/12233222',
    'ascension':'23569985/34899845/58533459/35127121/98177147/85121158/34455845/12322121',
    'interplanetary':'22345553/35544444/54422122/42255117/77277118/42233117/35211424/12233222',
}


def worn_texture(family, inner):
    """Vanilla UV boxes. Legs share mirrored UVs. Leave outer boots clear above the ankle."""
    p=PALETTES[family]
    head,chest,arm,leg,boot=maps(family)
    pic=canvas(64,32)
    back=BACKS[family]
    # A transparent corner on the front of the vanilla cube exposes the
    # underside of the lid. Keep the contour open only on the inventory icon.
    head[0]=head[0].replace('.','2')
    temple=TEMPLES[family].split('/')

    def wrap(u,v,w,h,d,face,kind,lid=True,sole=True):
        stamp(pic,u+d,v+d,face,p)
        for y,row in enumerate(face):
            # Continue seams around the sides. Lenses stop at the ear cups.
            for x in range(d):
                if not row.strip('.'):
                    continue
                for dx,side in ((u,row[0]),(u+d+w,row[-1])):
                    if side=='.' and y>1 and kind!='head':
                        continue
                    k=int(side) if side!='.' else 3
                    if kind=='head':
                        k=int(temple[y][x if dx==u else 7-x])
                    elif x in (1,2):
                        k=(2 if y%4 else 4) if kind!='arm' else int(row[x] if row[x]!='.' else '1')
                    pic[v+d+y][dx+x]=tint(p[k],.87)
            if not row.strip('.'):
                continue
            if kind in ('head','chest'):
                rear='2'+back[y%4]+'2' if kind=='chest' or y in (3,4,5,6) else '34455443'
                if kind=='chest' and y<2:
                    rear=row
            else:
                rear=row.replace('7','2').replace('9','5')
            stamp(pic,u+2*d+w,v+d+y,[rear],p)
        for y in range(d):
            for x in range(w):
                if lid:
                    k=5 if x==0 or y==0 else 3 if x==w-1 or y==d-1 else 4
                    if kind=='head' and x in (3,4):
                        k=int(back[y%4][2])
                    pic[v+y][u+d+x]=p[k]
                if sole:
                    pic[v+y][u+d+w+x]=p[2 if y%2 else 1]
    if inner:
        belt=['22222222','54577545','12211221']
        wrap(16,16,8,12,4,['........']*9+belt,'waist',False,False)
        wrap(0,16,4,12,4,leg,'leg',True,False)
    else:
        wrap(0,0,8,8,8,head,'head',True,False)
        wrap(16,16,8,12,4,chest,'chest',True,False)
        wrap(40,16,4,12,4,arm,'arm',True,False)
        wrap(0,16,4,12,4,boot,'boot',False,True)
    # 2x2 UV islands for the modeled details, in the unused hat rectangle.
    # Give each facet its own value so the bevels still read in diffuse light.
    for k, color in enumerate(p):
        u, v = 32 + k%4*8, k//4*4
        for side, light in enumerate((.85, 1, .76, .92)):
            for j, gain in enumerate((1.08, .91)):
                x = u + side*2
                pic[v+2+j][x:x+2] = [tint(color, light*gain), tint(color, light*gain*.95)]
        for j in range(2):
            pic[v+j][u+2:u+6] = [tint(color, 1.15), tint(color, 1.08), tint(color, .69), tint(color, .67)]
    return pic
