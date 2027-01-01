"""Two-sided components and eight distinct domains for the Ascension Star."""
from device_models import block as b, pose, write_atlas
from pixels import rgb
from processes import DOMAINS

# Obsidian, graphite, steel, silver, white, bronze, gold, pale gold.
METAL = '100e23 24273e 526280 aac2d4 f5ffff 924627 ef9b30 ffdf79'
SIDES = (-1,1)


def diamond(c,x,y,w,z):
    return b(c,x,y,w,w,z,45)


def cross(c,x,y,w,h,z):
    return [b(c,x,y,w,h,z), b(c,x,y,h,w,z+.08)]


def quarters(c,x,y,w,h,z,tilt=0):
    # Repeat a part with fourfold symmetry about the axle. Dimensions swap
    # each quarter turn so that the model only uses supported JSON angles.
    return [b(c,x,y,w,h,z,tilt),b(c,16-y,x,h,w,z+.05,tilt),
            b(c,16-x,16-y,w,h,z,tilt),b(c,y,16-x,h,w,z+.05,tilt)]


def rotor():
    # Four swept blades, copper counterweights and a through axle.
    return [
        *quarters(2,8.62,11.89,2.52,6.45,2.12,-22.5),
        *quarters(9,9.61,12.99,4.69,3.52,2.39,-22.5),
        *quarters(11,9.47,13.34,4.25,1.88,2.69,-22.5),
        *quarters(12,9.21,13.91,3.54,.56,2.97,-22.5),
        *quarters(6,7.97,11.71,1.04,1.94,3.21,-22.5),
        diamond(1,8,8,4.84,3.76),b(3,8,8,4.89,4.89,4.21),
        diamond(5,8,8,3.06,4.91),diamond(7,8,8,2.32,5.29),
        diamond(0,8,8,1.23,5.52),
    ]


def cell():
    # Paired hot and cold channels clamped between ribbed contact plates.
    p=[b(0,8,8,8.22,10.96,5.21),b(5,8,8,1.04,10.35,5.66),
       b(7,8,8,.44,9.76,5.98),diamond(1,8,8,3.28,6.86),
       diamond(6,8,8,2.45,7.12),diamond(4,8,8,1.29,7.34)]
    for s in SIDES:
        c=8 if s<0 else 12
        x=8+2.36*s
        p.extend([b(c,x,8,3.12,9.11,5.67),b(c+1,x,8,2.27,8.43,6.02),
                  b(c+2,x,8,.99,7.67,6.23),b(2,8,8+s*5.03,10.49,1.66,6.49),
                  b(3,8,8+s*5.54,9.21,.54,6.78),b(1,8,8+s*6.31,6.56,1.16,5.31),
                  b(6,8,8+s*6.96,4.53,.91,4.18)])
        for i in range(3):
            p.append(b(c+1,8+s*4.57,5.47+2.51*i,1.47,1.32,4.57))
    return p


def sensor():
    # A tilted reflector, feed horn, pivot and a stepped base.
    return [
        b(1,7.25,1.8,9.87,2.13,5.78),b(3,7.25,2.36,10.27,.81,6.04),
        b(2,7.25,4.41,3.22,4.67,4.21),b(6,7.25,3.18,4.69,.87,4.69),
        b(8,7.91,6.16,5.51,2.82,5.36,22.5),diamond(3,7.44,5.68,2.59,5.77),
        diamond(1,7.44,5.68,1.71,6.04),diamond(11,7.44,5.68,.98,6.36),
        b(9,8.44,8.19,8.85,3.19,4.76,-22.5),b(10,4.24,10.84,2.46,5.49,4.35,22.5),
        b(10,12.11,7.79,5.97,2.22,4.46,22.5),b(3,4.15,11.89,1.43,4.84,4.83,22.5),
        b(3,12.75,8.57,5.36,1.24,4.94,22.5),b(11,8.06,9.45,7.16,1.16,5.19,-22.5),
        b(1,9.56,11.39,1.05,5.89,2.09,-22.5),b(6,10.54,13.52,2.46,1.61,3.13,-22.5),
        b(7,10.87,14.19,1.57,1.41,3.39,-22.5),diamond(14,11.04,14.73,.96,3.75),
    ]


def resonator():
    # Astral tuning fork. The central crystal is mounted on a narrow spine.
    p=[b(1,8,3.01,3.74,5.05,3.88),b(6,8,1.24,4.85,1.29,4.36),
       b(7,8,3.08,1.01,2.54,4.13),b(8,8,5.26,8.73,2.47,3.45),
       b(10,8,5.58,6.78,1.14,3.83),b(6,8,7.94,.86,5.63,1.21),
       diamond(5,8,10.47,3.64,3.12),diamond(7,8,10.47,2.89,3.47),
       diamond(4,8,10.47,1.63,3.71),b(12,8,10.47,.64,5.29,3.95)]
    for s in SIDES:
        x=8+s*4.49
        p.extend([b(9,x,9.78,2.04,9.46,2.87),
                  b(11,x,10.43,.81,7.46,3.13),b(6,x,13.52,2.67,1.32,3.54),
                  diamond(12,x,14.53,1.53,2.68),diamond(6,x,5.96,2.39,3.95),
                  diamond(8,x,5.96,1.22,4.24)])
    return p


def industrial():
    # Eight-tooth drive gear around an emerald pressure die.
    return [*quarters(2,8,14.03,2.85,2.78,2.98),
            *quarters(3,12.21,12.21,2.68,2.89,2.86,45),
            b(8,8,8,10.44,10.44,3.38),diamond(9,8,8,8.87,3.68),
            *quarters(11,8,12.47,4.31,1.64,3.95),
            *quarters(10,11.2,11.2,3.47,1.51,4.13,-45),
            b(0,8,8,6.45,6.45,4.46),diamond(1,8,8,5.85,4.71),
            diamond(6,8,8,4.43,4.93),diamond(8,8,8,3.46,5.25),
            diamond(11,8,8,2.56,5.61),diamond(4,8,8,1.21,5.96)]


def energy():
    # A split redstone arc around a lightning bolt.
    p=[b(8,8,8,9.52,8.66,2.63),diamond(1,8,8,7.53,3.08),
       b(9,7.36,11.16,3.33,7.86,4.11,-22.5),
       b(9,8,8,7.79,2.57,4.28),b(9,8.69,4.81,3.23,7.68,4.07,-22.5),
       b(11,7.54,11.35,2.43,7.89,4.59,-22.5),
       b(7,8,8,7.16,1.81,4.83),b(11,8.55,4.68,2.37,7.91,4.67,-22.5),
       b(12,7.13,10.71,.87,5.89,5.15,-22.5),b(4,8.81,5.26,.81,5.84,5.26,-22.5)]
    for s in SIDES:
        x=8+s*5.72
        p.extend([b(9,x,8,2.58,5.86,3.39),b(10,x,8,1.31,5.27,3.63),
                  b(6,x,8,2.91,1.27,3.86),b(12,x,8,1.76,.52,4.09)])
        for d in SIDES:
            p.append(b(10,8+s*4.49,8+d*4.18,1.77,4.19,2.86,s*d*45))
    return p


def space():
    # Gas giant, slanted ring, two moons and polar cloud bands.
    p=[diamond(8,8,8,8.63,4.56),b(9,8,8,9.66,9.68,5.22),
       diamond(10,8,8,7.61,5.79),b(11,8,8,7.83,7.79,6.27),
       b(12,7.39,10.73,6.09,1.31,6.59),b(9,8.46,6.24,6.53,1.54,6.71),
       b(4,6.77,11.04,2.79,.55,6.78),b(8,8,7.42,15.42,1.91,6.96,22.5),
       b(6,8,7.54,15.13,1.16,7.22,22.5),b(7,8,7.67,14.35,.55,7.39,22.5),
       diamond(6,3.11,12.94,2.47,2.32),diamond(7,3.11,12.94,1.81,2.65),
       diamond(3,12.77,3.26,1.87,2.79),diamond(4,12.77,3.26,1.15,3.07)]
    for s in SIDES:
        p.extend([b(6,8+s*6.64,8+s*2.75,1.32,2.05,6.12,-22.5),
                  b(5,8+s*5.35,9.14+s*2.17,3.49,1.11,3.01,22.5)])
    return p


def quantum():
    # Linked offset squares wrap around a shared echo shard.
    p=[diamond(1,8,8,4.91,2.25),b(6,8,8,1.41,8.74,2.46,-45)]
    for s in SIDES:
        x,y=8+s*2.22,8+s*2.24
        c=9 if s>0 else 13
        for d in SIDES:
            for e in SIDES:
                z=2.77+s*.39+d*.11+e*.05
                p.extend([b(c,x+d*2.17,y+e*2.17,6.79,1.59,z,-45*d*e),
                          b(c+1,x+d*2.17,y+e*2.17,5.84,.71,z+.38,-45*d*e)])
        p.extend([diamond(c+1,x,y,1.98,3.94),diamond(4,x,y,.86,4.31)])
    return p+[diamond(6,8,8,2.87,4.48),diamond(8,8,8,2.11,4.73),diamond(12,8,8,1.23,4.96)]


def arcane():
    # A spellbook held open by its crystal bookmark.
    p=[b(5,8,4.53,2.11,6.47,4.61),b(7,8,4.53,.77,5.97,4.93),
       b(9,8,8.46,.94,6.84,1.27),diamond(8,8,11.46,4.81,2.77),
       diamond(11,8,11.46,3.83,3.16),diamond(9,8,11.46,2.61,3.52),
       *cross(12,8,11.46,3.37,.91,3.97),diamond(4,8,11.46,1.21,4.25)]
    for s in SIDES:
        x=8+3.43*s
        p.extend([b(8,x,5.26,6.31,6.72,3.26+s*.04,s*22.5),
                  b(9,x,5.42,6.1,6.12,3.56+s*.04,s*22.5),
                  b(7,x,6.03,5.61,5.17,3.86+s*.04,s*22.5),
                  b(15,x,6.47,5.25,4.72,4.14,s*22.5),
                  b(10,x,6.92,3.61,.68,4.34,s*22.5),
                  b(9,x,5.44,2.44,.58,4.48,s*22.5),
                  diamond(7,8+s*5.51,9.43,1.37,2.21)])
    return p


def biotic():
    # A new shoot breaking through a honey-coloured seed.
    p=[diamond(5,8,4.76,5.83,4.08),b(6,8,4.88,6.73,5.79,4.41),
       diamond(7,8,4.91,4.35,4.76),diamond(13,8,4.91,3.21,5.03),
       diamond(14,8,4.91,2.08,5.33),diamond(4,8,4.91,.95,5.57),
       b(8,8,9.14,1.82,5.73,2.18),b(11,8,9.26,.79,4.91,2.49)]
    for s in SIDES:
        x,y=8+s*3.27,11.24+s*.41
        p.extend([b(8,x,y,6.53,3.97,2.88+s*.03,s*22.5),
                  b(9,x,y+.31,5.13,4.36,3.16,s*45),
                  b(10,x,y+.38,5.97,2.94,3.45,s*22.5),
                  b(12,x,y,5.72,.71,3.68,s*22.5),
                  b(11,8+s*1.61,9.98,.82,4.21,3.85+s*.04,-s*45),
                  b(9,8+s*3.52,5.36,1.49,5.41,3.41,-s*22.5),
                  b(11,8+s*3.72,5.93,.68,3.72,3.72,-s*22.5)])
    return p


def dimensional():
    # An obsidian doorway with a recessed ender eye and staggered runes.
    p=[b(0,8,8,9.63,9.73,2.12),diamond(8,8,8,8.98,2.39),
       b(9,8,8,7.71,8.46,2.68),diamond(8,8,8,5.83,3.15),
       diamond(13,8,8,4.87,3.56),b(14,8,8,7.99,2.22,3.85),
       diamond(15,8,8,3.62,4.17),b(0,8,8,1.83,4.54,4.52),
       diamond(4,7.36,9.38,.93,4.85)]
    for s in SIDES:
        x=8+s*5.06
        p.extend([b(1,x,8,2.32,9.42,4.01),b(10,x,8,.96,8.15,4.26),
                  diamond(6,x,8,1.93,4.71),diamond(12,x,8,1.05,5.04),
                  diamond(6,8,8+s*6.17,2.09,3.96),diamond(11,8,8+s*6.17,1.32,4.24)])
        for d in SIDES:
            p.extend([b(8,8+s*2.89,8+d*4.86,5.67,1.98,3.47+s*.04,-s*d*22.5),
                      b(11,8+s*2.89,8+d*4.86,4.74,.72,3.72+s*.04,-s*d*22.5)])
    return p


def computing():
    # Wide gold contacts remain legible in a 16-pixel inventory slot.
    p=[b(1,8,8,11.09,11.09,2.44),b(9,8,8,9.87,9.87,2.86),
       b(8,8,8,8.81,8.81,3.18),b(10,8,8,5.51,5.51,3.86),
       b(0,8,8,4.34,4.34,4.16),diamond(11,8,8,2.63,4.52),
       diamond(4,8,8,1.21,4.89)]
    for x in (4.46,8,11.54):
        p.extend(quarters(6,x,14.26,1.65,2.64,1.63))
    return p+quarters(11,6.62,11.4,.72,2.26,3.55)+quarters(7,4.29,11.71,1.16,1.16,3.64)


def shard():
    # A broken rose-coloured prism caught in a pair of asymmetrical claws.
    return [b(8,8,8,5.08,9.61,4.89,-22.5),diamond(9,9.91,12.39,3.97,4.71),
            b(10,8.14,8,3.19,11.47,5.23,-22.5),b(11,7.44,8.44,1.26,11.06,5.54,-22.5),
            b(12,8.72,11.38,.71,4.23,5.81,-22.5),diamond(9,6.13,3.41,3.54,4.21),
            b(1,4.77,5.37,2.57,6.84,5.41,22.5),b(5,4.5,5.62,1.17,6.26,5.91,22.5),
            b(7,4.07,6.72,.57,3.32,6.21,22.5),b(1,9.83,5.48,2.56,6.21,5.64,-45),
            b(6,9.58,5.39,1.21,5.78,5.95,-45),diamond(5,6.54,3.77,3.12,6.14),
            diamond(7,6.54,3.77,2.31,6.47),diamond(13,6.54,3.77,1.37,6.74),
            b(13,8.33,8.52,3.13,.63,5.98,22.5)]


def insignia():
    p=[b(1,8,5.52,4.08,6.03,2.35),diamond(6,8,3.51,3.79,2.62),
       diamond(13,8,3.51,2.38,2.89),diamond(5,8,8.78,6.18,3.16),
       diamond(7,8,8.78,5.07,3.52),diamond(8,8,8.78,3.81,3.82),
       *cross(14,8,8.78,4.78,1.19,4.18),diamond(4,8,8.78,1.95,4.49)]
    for s in SIDES:
        for i in range(3):
            x,y=8+s*(4.89-i*.72),11.97-i*2.26
            p.append(b(5, x,y,4.47,2.33,1.56+.24*i,s*22.5))
            p.append(b(7 if i==0 else 6,x,y+.38,4.22,1.28,1.69+.24*i,s*22.5))
    return p


def star():
    # Stepped cardinal rays extend beyond the shorter diagonal rays. Alternating
    # depths keep the shoulders behind the eight inlaid pieces of the crown.
    p=[diamond(5,8,8,7.61,2.14),b(6,8,8,7.07,7.07,2.32),
       *cross(6,8,8,10.47,3.29,2.64),*cross(7,8,8,13.08,1.81,2.87),
       *cross(4,8,8,15.84,.85,3.11)]
    for s in SIDES:
        p.extend([b(6,8,8,10.93,2.61,2.45+s*.06,s*45),
                  b(7,8,8,13.89,1.14,2.79+s*.035,s*45)])
    # Clockwise from the apex in the same order as the Fabricator recipe.
    for i,(dx,dy) in enumerate([(0,4.21),(3.04,3.04),(4.21,0),(3.04,-3.04),
                                (0,-4.21),(-3.04,-3.04),(-4.21,0),(-3.04,3.04)]):
        p.append(diamond(8+i,8+dx,8+dy,1.53,3.51))
    return p+[diamond(1,8,8,4.39,3.79),diamond(7,8,8,3.83,4.07),
              diamond(4,8,8,3.19,4.39),diamond(15,8,8,2.31,4.67),
              *cross(4,8,8,3.86,.76,4.97),diamond(4,8,8,1.31,5.33)]


# Slots 8–12 are a colour ramp, 13–15 are highlights of the second material.
MODELS = {
    'precision_rotor': (rotor,'0f3841 08625e 159687 3ad7b5 a4ffda 844b34 d07938 ffbd62'),
    'thermal_cell': (cell,'18529e 38bde7 9cfaff f2ffff b5301e f46b22 ffd549 fff4ae'),
    'orbital_sensor': (sensor,'2d274e 555281 8983bf bcb5f0 f8ecff 34849e 50e4fc bcf7ff'),
    'resonator': (resonator,'21153c 493490 7462d1 bfa2ff fbedb3 168597 31e8e6 c4ffff'),
    'ancestral_shard': (shard,'54153d 992658 c73671 fc6097 ffb9cc 944edb e490ff ffeaff'),
    'ascension_insignia': (insignia,'124659 1d7293 2fbeb2 76eee9 dbfff7 26657f 65fff5 d4ffff'),
    'industrial_domain': (industrial,'0c3b40 0c665e 1c9e7b 42eaa8 b0ffe0 157ea3 39cef6 a5f7ff'),
    'energy_domain': (energy,'611737 a22a18 ef5517 ff9f1c fff99d 993c38 eb7429 ffbb34'),
    'space_domain': (space,'2b2454 504286 7368c7 b1adff e3ddff 853b72 ff9984 ffd29b'),
    'quantum_domain': (quantum,'401c61 963ae1 e87bff ff9fee ffe1fc 138ba9 47fff2 affffb'),
    'arcane_domain': (arcane,'451539 841e63 b43385 ff58b4 ffb9e3 4a244e a36c63 ffe5be'),
    'biotic_domain': (biotic,'194935 277643 67bd39 98e44e daff70 087989 52faf3 b6fff2'),
    'dimensional_domain': (dimensional,'311551 55268e 7930cc b368ff ecc2ff 128887 3effbf bcffe8'),
    'computing_domain': (computing,'0d2d50 075683 189dba 54e7ff d4faff 7851c3 c084ee fedbff'),
}
MODELS['ascension_star']=(star,' '.join(v[1] for v in DOMAINS.values()))


def create(name, out):
    make,colors=MODELS[name]
    tex=write_atlas(out,name,map(rgb,(METAL+' '+colors).split()),'star')
    display={'gui':pose([11,-15,0],[0,0,0],1),
             'fixed':pose([0,180,0],[0,0,0],1),
             'ground':pose([0,0,0],[0,2,0],.46)}
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand]=pose([0,-53,0],[-.42,3.67,-2.52],.47)
        display['thirdperson_'+hand]=pose([0,-90,0],[0,2,.4],.61)
    return {'textures':{'surface':tex,'particle':tex},'display':display,'elements':make()}



# The storage block echoes the eight points without projecting into adjacent solids.
RELIEF = [(7,2,2,4,.4),(7,10,2,4,.4),(2,7,4,2,.4),(10,7,4,2,.4),(6,6,4,4,.75)]


def star_block():
    colors=list(map(rgb,(METAL+' '+MODELS['ascension_star'][1]).split()))
    def pixel(x,y):
        u,v=min(x,15-x),min(y,15-y)
        if min(u,v)==0:
            return 6 if x+y<16 else 5
        if min(u,v)==1:
            return 5 if max(u,v)>5 else 1
        if u==v==7:
            return 4
        if u>=6 and v>=6:
            return 15 if u!=v else 7
        if u==7 or v==7:
            return 7 if x<8 and y<8 else 6
        if u==v:
            return 7 if u>2 else 6
        if u+v>=10:
            return 5
        return 1 if u+v<7 else 0
    return [[colors[pixel(x,y)] for x in range(16)] for y in range(16)]
