"""Native, low-poly tools. The haft follows +Y, the cutting edge faces -X."""
from device_models import block
from gear_art import PALETTES, canvas
from pixels import png, rgb, tint


def stock(out, family):
    # Sixteen 4x4 swatches. Grain and leather use the last row of the atlas.
    colors = PALETTES[family] + list(map(rgb, (
        'ad6d37', '5b3427', 'd09553', '493133', '855337', 'c2c9d2')))
    atlas = canvas()
    for i, color in enumerate(colors):
        for y in range(4):
            for x in range(4):
                shade = 1.11 if y == 0 else .67 if y == 3 else .84 if x == 3 else 1
                if i in (10, 11, 12, 14):
                    shade = (.72, 1.05, .94, .65)[x] * (.87 if (x+y*3)%5 == 1 else 1)
                atlas[4*(i//4)+y][4*(i%4)+x] = tint(color, shade)
    png(out / f'assets/ascensioncore/textures/item/forge/{family}.png', atlas)


# Keep the five working profiles recognisable. The shaft, socket and head use
# the construction of the matching suit, from a pit lamp to a ceramic housing.
SIDES = (-1, 1)
PROFILES = {
    # shaft, grip, shaft width, grip length
    'ascendium': (10,11,1.31,3.5),
    'abyssal': (1,3,1.42,4.2),
    'lunar': (15,2,1.08,3.3),
    'solar': (3,11,1.53,3.8),
    'cryogenic': (4,1,1.16,4.3),
    'void': (0,3,1.13,3.9),
    'astral': (3,1,1.2,3.2),
    'ascension': (8,2,1.36,3.6),
}


def haft(family, shape):
    shaft, wrap, width, grip = PROFILES[family]
    length = {'sword':4.4, 'shovel':10, 'axe':13.74}.get(shape,13.88)
    if shape == 'sword':
        grip = 2.82
    end = grip + .66
    parts = [block(shaft,8,(length+.53)/2,width,length-.53,width),
             block(wrap,8,.66+grip/2,width+.28,grip,width+.28)]
    if family == 'ascendium':
        parts += [block(1,8,.69,1.97,1.05,1.97),block(7,8,.88,1.99,.25,2.02),
                  block(4,8,end,1.9,.68,1.86),block(2,8,end-.39,1.81,.28,1.82)]
    elif family == 'abyssal':
        parts += [block(2,8,.82,1.32,1.32,1.89,45),block(7,8,end,1.79,.32,1.78),
                  block(1,8,1.56,1.85,.45,1.91),block(1,8,2.54,1.85,.45,1.91)]
        if shape != 'sword':
            parts.append(block(7,8,7.42,.39,4.57,1.49))
    elif family == 'lunar':
        parts += [block(5,8,.59,2.12,.82,1.84),block(7,8,1.14,1.52,.32,1.52),
                  block(5,8,end,1.82,.61,1.74)]
        if shape != 'sword':
            parts += [block(2,8,7.16,1.49,1.79,1.44),block(7,8,7.54,.81,.29,1.59)]
    elif family == 'solar':
        parts += [block(4,8,.67,2.31,.94,2.1),block(7,8,.32,1.72,.4,2.19),
                  block(4,8,end,2.12,.6,1.95),block(7,8,end-.45,1.86,.29,1.88)]
        if shape != 'sword':
            parts.append(block(7,8,6.81,.44,3.51,1.6))
    elif family == 'cryogenic':
        parts += [block(5,8,1.04,1.66,1.66,1.83,45),block(7,8,1.04,.91,.91,1.96,45),
                  block(3,8,end,1.76,.86,1.73)]
        if shape != 'sword':
            parts += [block(6,8,end+.52,1.64,.32,1.62),block(6,8,7.6,.51,3.4,1.23)]
    elif family == 'void':
        parts += [block(1,8,.83,1.91,1.42,1.79),block(7,8,.69,1.96,.19,1.85),
                  block(4,8,end,2.14,.63,1.72,-22.5)]
        if shape != 'sword':
            parts += [block(4,8,y,1.53,.8,1.48,-22.5) for y in (5.82,7.63)]
            parts.append(block(5,8,6.71,.4,.83,1.21,45))
    elif family == 'astral':
        parts += [block(5,8,1.03,1.84,1.84,1.87,45),block(7,8,1.03,.94,.94,1.97,45),
                  block(7,8,end,1.75,.39,1.69)]
        if shape != 'sword':
            parts += [block(5,8,6.32,1.34,1.34,1.45,45),block(7,8,6.32,.63,.63,1.59,45)]
    else:
        parts += [block(5,8,.75,2.28,1.01,2.13),block(8,8,1.38,1.95,.45,1.83),
                  block(5,8,end,2.19,.49,1.92),block(7,8,2.49,.43,1.64,1.72)]
        if shape != 'sword':
            parts.append(block(4,8,6.96,.65,4.94,1.42))
    return parts


def socket(family, y):
    # The badge crosses both faces so it reads in either hand.
    if family == 'ascendium':
        return [block(1,8,y,2.75,2.01,2.52),block(5,8,y+.65,3.03,.56,2.61),
                block(7,8,y,.84,.82,2.75)]
    if family == 'abyssal':
        return [block(3,8,y,2.04,2.04,2.5,45),block(1,8,y,1.61,1.33,2.59),
                block(7,8,y,1.22,.39,2.71)]
    if family == 'lunar':
        return [block(2,8,y,2.22,2.29,2.49),block(6,8,y+.63,2.39,.8,2.56),
                block(7,8.48,y-.35,.57,.49,2.63)]
    if family == 'solar':
        return [block(3,8,y,2.91,2.07,2.51),block(5,8,y+.83,3.09,.64,2.66),
                block(7,8,y,2.14,.32,2.7)]
    if family == 'cryogenic':
        return [block(6,8,y,2.03,2.03,2.46,45),block(4,8,y,1.45,1.45,2.56,45),
                block(7,8,y,.83,.83,2.69,45)]
    if family == 'void':
        return [block(1,8,y,2.09,2.09,2.53,45),block(7,8,y,1,1,2.67,45),
                block(4,8,y+.71,2.69,.51,2.71,22.5)]
    if family == 'astral':
        return [block(3,8,y,1.94,1.94,2.43,45),block(7,8,y,1.37,1.37,2.57,45),
                block(9,8,y,.51,1.61,2.62)]
    return [block(1,8,y,2.24,2.24,2.46,45),block(5,8,y,1.91,1.91,2.59,45),
            block(7,8,y,1.1,1.1,2.7,45),block(9,8,y,.55,.55,2.77,45)]


def pickaxe(family):
    # Two descending arms with a continuous inner bevel and a point on each end.
    parts = socket(family,13.35)
    for s in SIDES:
        def arm(c, reach, y, w, h, d, angle=0):
            parts.append(block(c,8+s*reach,y,w,h,d,s*angle))
        if family == 'ascendium':
            arm(4,2.68,13.12,3.5,2.14,2.17,-22.5)
            arm(2,3.45,12.83,.75,2.31,2.31,-22.5)
            arm(5,5.15,11.4,3.53,1.68,1.63,-45)
            arm(6,6.68,9.66,1.17,1.89,1.03,22.5)
            arm(6,7.12,8.61,.58,.98,.77,22.5)
        elif family == 'abyssal':
            arm(3,2.67,12.95,4.14,2.18,2.22,-22.5)
            arm(7,2.87,12.79,2.91,.33,2.31,-22.5)
            arm(5,4.83,11.63,3.49,1.63,1.69,-45)
            arm(6,5.98,9.47,1.16,2.64,1.08,22.5)
            arm(7,6.42,8.08,.61,1.11,.73)
            arm(4,3.78,13.97,2.04,.92,1.38,22.5)
        elif family == 'lunar':
            arm(5,2.79,13.26,3.73,1.74,1.87)
            arm(2,4.09,12.87,1.64,1.64,2.08,45)
            arm(6,5.42,11.54,3.35,1.55,1.44,-45)
            arm(5,6.82,10.04,.9,1.85,.97,22.5)
            arm(7,4.09,12.87,.57,.57,2.18,45)
        elif family == 'solar':
            arm(4,2.96,12.78,4.21,2.5,2.34,-22.5)
            arm(7,3.38,12.52,3.68,.42,2.44,-22.5)
            arm(5,5.19,11.24,3.57,1.97,2.03,-45)
            arm(6,6.66,9.61,1.27,2.35,1.13,22.5)
            arm(7,7.12,8.35,.66,1,.88,22.5)
            arm(3,2.82,13.92,2.85,.83,2.54,-22.5)
        elif family == 'cryogenic':
            arm(3,2.21,13.13,3.09,1.88,1.99,-22.5)
            arm(5,4.56,11.63,4.82,1.93,1.74,-45)
            arm(9,5.55,10.42,4.2,.77,.97,-45)
            arm(6,3.11,13.95,.94,2.94,1.57,-22.5)
            arm(7,3.46,12.81,1,1,1.94,45)
        elif family == 'void':
            arm(1,2.43,12.94,3.86,1.81,2.18,-22.5)
            arm(5,4.42,12.08,3.46,1.34,1.81,-22.5)
            arm(4,5.91,10.86,1.58,3.38,1.98,22.5)
            arm(6,6.39,9.05,.68,2.4,1.06)
            arm(7,2.59,12.87,.35,1.9,2.25,-22.5)
        elif family == 'astral':
            arm(4,2.61,12.65,3.89,1.88,2,-45)
            arm(6,5.13,10.82,3.54,1.61,1.4,-22.5)
            arm(7,6.64,9.65,.88,2.06,.91,22.5)
            arm(5,3.97,11.29,1.72,1.72,2.21,45)
            arm(7,3.97,11.29,.63,.63,2.29,45)
            arm(5,2.17,13.87,2.58,.87,1.61,22.5)
        else:
            arm(8,2.58,13.05,3.61,2.32,2.15,-22.5)
            arm(4,4.04,12.39,.91,2.53,2.31,-22.5)
            arm(5,5.37,11.04,3.96,1.71,1.83,-45)
            arm(9,6.66,9.49,1.19,2.19,1.15,22.5)
            arm(6,7.14,8.27,.65,1.09,.85,22.5)
            arm(7,2.69,12.95,2.01,.39,2.41,-22.5)
    return parts

def hoe(family):
    # A raised crossbar, a bent elbow and one flared, downturned cutting shoe.
    parts = socket(family,13.15)
    if family == 'ascendium':
        parts += [block(4,5.39,13.15,3.65,1.7,1.67),
                  block(2,4.21,13.11,.73,2.07,1.93),
                  block(5,3.14,12.58,2.15,1.69,1.87,45),
                  block(4,2.44,11.31,1.62,2.07,2.73,22.5),
                  block(6,1.98,10.32,1.85,.78,3.55,22.5)]
    elif family == 'abyssal':
        parts += [block(3,5.56,12.9,3.49,1.88,1.88,22.5),
                  block(7,5.5,12.92,3.17,.3,1.99,22.5),
                  block(5,3.63,11.86,2.27,1.47,1.79,45),
                  block(4,2.61,10.52,1.42,2.31,2.58,22.5),
                  block(6,2.21,9.7,1.54,.84,3.67,22.5),
                  block(5,4.21,13.65,1.89,.8,1.56,-22.5)]
    elif family == 'lunar':
        parts += [block(6,5.35,13.34,3.83,1.32,1.44),
                  block(2,3.69,13.12,1.66,1.95,2.06),
                  block(7,3.69,13.11,.74,.35,2.13),
                  block(5,3.26,11.55,1.42,2.68,2.41),
                  block(6,2.91,10.18,2.06,.78,3.91),
                  block(3,4.04,12,.65,1.14,1.7)]
    elif family == 'solar':
        parts += [block(3,5.38,13,3.77,2.32,2.02),block(5,5.22,13.85,3.47,.83,2.25),
                  block(7,5,12.86,2.87,.37,2.18),
                  block(4,3.28,12.43,2.18,2.05,2.12,45),
                  block(5,2.65,11.27,2,2.1,3.17),
                  block(6,2.45,10.08,2.39,.93,4.02)]
    elif family == 'cryogenic':
        parts += [block(4,5.44,13.09,3.99,1.7,1.94),
                  block(6,4.11,13.79,.85,2.63,1.24,22.5),
                  block(5,3.63,12.63,2.04,2.04,2.15,45),
                  block(7,3.63,12.63,.77,.77,2.25,45),
                  block(5,2.91,11.19,1.59,2.39,2.44,22.5),
                  block(9,2.49,10.09,1.44,1.03,3.35,22.5)]
    elif family == 'void':
        parts += [block(1,5.58,13.11,3.76,1.46,1.91),
                  block(5,4.47,13.2,2.51,.98,2.03,-22.5),
                  block(7,5.59,13.09,.29,1.67,2.16),
                  block(3,3.05,12.35,1.62,2.94,2.22,22.5),
                  block(5,2.48,10.7,1.4,1.67,2.87),
                  block(6,2.94,10.03,2.2,.69,3.55)]
    elif family == 'astral':
        parts += [block(4,5.45,13.2,3.88,1.43,1.78,22.5),
                  block(5,4.26,12.71,1.67,1.67,2,45),
                  block(7,4.26,12.71,.65,.65,2.1,45),
                  block(5,3.12,11.74,3.31,1.34,1.69,45),
                  block(6,2.13,10.58,1.38,2.14,2.56),
                  block(7,2.04,9.64,1.77,.68,3.38)]
    else:
        parts += [block(8,5.42,13.16,3.36,1.79,1.97),
                  block(7,5.51,13.21,2.05,.32,2.08),
                  block(5,3.72,12.67,1.85,1.85,2.33,45),
                  block(9,3.72,12.66,.84,.84,2.43,45),
                  block(8,3.12,11.37,1.73,2.26,2.79,22.5),
                  block(5,2.65,10.49,2.15,.94,3.93,22.5),
                  block(6,2.44,10.05,2.09,.46,4.02,22.5)]
    return parts


def axe(family):
    # Keep the broad bit and short poll. The cheek follows the suit's shoulders.
    edge, face, poll = {
        'ascendium':(5.92,4,2), 'abyssal':(5.2,3,5), 'lunar':(5.02,5,2),
        'solar':(6.54,4,3), 'cryogenic':(5.69,5,3), 'void':(6.21,3,1),
        'astral':(5.88,4,3), 'ascension':(6.31,8,5),
    }[family]
    parts = socket(family,12.25)+[
        block(poll,9.74,12.17,1.72,1.92,1.96),
        block(4,5.9,12.23,2.61,2.25,1.88),
        block(face,4.08,12.04,2.52,edge-1.37,1.58),
        block(6,2.64,12.03,1.05,edge,1.04),
        block(9,2.01,12.04,.38,edge-.63,.53),
    ]
    if family == 'ascendium':
        parts += [block(1,5.98,10.89,2.28,.74,1.93,22.5),block(5,4.92,13.73,2.66,1,1.65,-22.5),
                  block(7,4.37,12.19,.69,.69,1.79),block(5,10.49,12.16,.61,2.42,2.08)]
    elif family == 'abyssal':
        parts += [block(4,4.08,10.23,2.08,2.31,1.38,-22.5),
                  block(5,4.59,14.29,2.51,.85,1.43,-22.5),
                  block(7,4.42,12.31,2.26,.44,1.83,22.5),
                  block(6,10.28,12.68,1.89,.71,1.39,22.5)]
    elif family == 'lunar':
        parts += [block(2,5.55,12.21,.78,3.34,2.05),
                  block(6,4.08,13.41,2.28,.72,1.76),
                  block(7,4.14,11.22,1.18,.45,1.77),
                  block(6,10.5,12.14,.8,2.28,2.16)]
    elif family == 'solar':
        parts += [block(3,4.98,10.31,3.25,1.32,1.49,22.5),
                  block(5,4.78,14.15,3.01,1.12,1.65,-22.5),
                  block(4,10.42,12.2,1.07,2.65,2.12)]
        parts += [block(7,4.36,y,2.55,.31,1.79,22.5) for y in (11.19,12.1,13.01)]
    elif family == 'cryogenic':
        parts += [block(6,4.49,14.05,1.31,2.78,1.26,22.5),
                  block(6,5.84,13.81,.85,1.98,1.29,22.5),
                  block(7,4.25,12.01,1.3,1.3,1.76,45),
                  block(6,10.39,12.17,1.62,1.62,1.69,45)]
    elif family == 'void':
        parts += [block(5,4.44,14.12,3.24,.95,1.76,-22.5),
                  block(1,4.9,10.32,2.95,.84,1.68,22.5),
                  block(5,4.24,11.9,1.61,.37,1.71,45),
                  block(4,10.61,12.64,1.77,.82,1.59,22.5)]
    elif family == 'astral':
        parts += [block(6,4.92,13.84,2.61,.82,1.36,-22.5),
                  block(3,4.88,10.39,2.83,.94,1.47,22.5),
                  block(7,4.23,12.19,1.28,1.28,1.83,45),
                  block(5,10.41,12.64,.87,2.12,1.86,-45)]
    else:
        parts += [block(5,5.16,13.78,3.11,.74,1.98,-22.5),
                  block(5,5.16,10.47,3.11,.74,1.98,22.5),
                  block(4,4.16,12.13,.84,3.69,1.81),
                  block(9,10.3,12.19,.94,2.53,2.15)]
    return parts

def shovel(family):
    # The scoop is recessed between raised rails. Its shoulder carries the socket.
    width, pan, rail = {
        'ascendium':(4.34,4,5), 'abyssal':(3.86,3,5), 'lunar':(4.21,5,6),
        'solar':(4.66,3,5), 'cryogenic':(4.05,5,6), 'void':(3.93,1,5),
        'astral':(4.24,4,6), 'ascension':(4.54,8,5),
    }[family]
    parts = socket(family,9.39)+[
        block(pan,8,11.83,width,3.98,.83),
        block(pan,8,13.71,3.14,3.14,.71,45)]
    for s in SIDES:
        parts += [block(rail,8+s*width/2,11.77,.89,3.8,1.36),
                  block(6,8+s*1.22,14.22,.76,2.67,.99,s*45)]
        if family == 'ascendium':
            parts.append(block(2,8+s*1.56,10.27,1.94,.74,1.59))
        elif family == 'abyssal':
            parts += [block(7,8+s*1.12,12.14,.32,2.72,.97),
                      block(4,8+s*1.96,10.19,.76,2.25,1.23,-s*22.5)]
        elif family == 'lunar':
            parts.append(block(2,8+s*2.14,10.45,1.17,1.23,1.49))
        elif family == 'solar':
            parts += [block(7,8+s*.95,12.09,.43,3.16,1.08),
                      block(4,8+s*2.32,11.21,1.29,1.92,1.53)]
        elif family == 'cryogenic':
            parts += [block(5,8+s*2.39,12.19,.97,2.79,1.07,-s*22.5),
                      block(9,8+s*1.24,14.36,.29,3.12,1.11,s*45)]
        elif family == 'void':
            parts.append(block(3,8+s*1.79,10.39,.96,2.75,1.44,s*22.5))
        elif family == 'astral':
            parts.append(block(5,8+s*1.81,10.86,.89,2.64,1.54,-s*45))
        else:
            parts.append(block(9,8+s*1.49,11.34,.64,2.71,1.21,s*22.5))
    if family == 'ascendium':
        parts.append(block(3,8,11.78,.91,2.89,1.29))
    elif family == 'lunar':
        parts += [block(2,8,12.4,2.25,1.46,1.09),block(7,8,12.39,1.35,.35,1.23)]
    elif family == 'cryogenic':
        parts.append(block(7,8,12.66,1.53,1.53,1.06,45))
    elif family == 'void':
        parts += [block(4,8,12.2,2.15,2.15,1.12,45),block(1,8,12.2,1.47,1.47,1.19,45),
                  block(7,8,12.2,.51,1.39,1.29)]
    elif family == 'astral':
        parts += [block(7,8,12.54,.43,3.49,1.26),block(7,8,12.55,1.72,1.73,1.33,45)]
    elif family == 'ascension':
        parts.append(block(5,8,12.29,.74,4.32,1.26))
    return parts


def sword(family):
    # Keep a continuous blade and a contrasting fuller. The guard echoes the pauldrons.
    width, body, fuller, length = {
        'ascendium':(2.99,4,3,5.95), 'abyssal':(2.54,3,7,5.14),
        'lunar':(2.39,5,3,5.62), 'solar':(3.51,4,7,6.43),
        'cryogenic':(2.86,5,7,5.85), 'void':(2.91,3,1,5.93),
        'astral':(2.64,4,3,5.34), 'ascension':(3.17,8,5,6.16),
    }[family]
    tip = 15.95-width/2
    parts = socket(family,4.3)+[
        block(body,8,4.55+(tip-4.55)/2,width-.98,tip-4.55,.91),
        block(body,8,tip,width*.707,width*.707,.76,45),
        block(fuller,8,9.53,.38 if family!='void' else .95,8.02,1.04),
        block(4,8,4.34,length,.86,1.27)]
    for s in SIDES:
        parts.append(block(6,8+s*(width/2-.29),(4.94+tip)/2,.59,tip-4.94,.61))
        if family == 'ascendium':
            parts += [block(2,8+s*2.85,4.83,.88,1.93,1.39,-s*22.5),
                      block(5,8+s*3.19,5.45,1.25,.58,1.45)]
        elif family == 'abyssal':
            parts += [block(5,8+s*2.91,4.76,2.31,.78,1.41,s*22.5),
                      block(6,8+s*3.71,5.54,.57,1.67,1.19,-s*22.5)]
        elif family == 'lunar':
            parts += [block(6,8+s*2.82,4.28,.66,1.68,1.49),
                      block(7,8+s*2.82,4.31,.72,.33,1.57)]
        elif family == 'solar':
            parts += [block(5,8+s*2.78,4.19,2.45,1.19,1.42,-s*22.5),
                      block(3,8+s*1.78,5.31,.8,2.02,1.14,-s*22.5)]
        elif family == 'cryogenic':
            parts += [block(6,8+s*2.86,5.31,1.02,3.51,1.23,-s*22.5),
                      block(9,8+s*2.06,5.22,.49,2.59,1.43)]
        elif family == 'void':
            parts.append(block(1,8+s*2.91,4.31,.88,3.11,1.38,-45))
        elif family == 'astral':
            parts += [block(5,8+s*2.73,5.08,2.95,.93,1.39,s*45),
                      block(7,8+s*2.29,4.58,.85,.85,1.53,45)]
        else:
            parts += [block(9,8+s*2.36,4.77,2.47,1.24,1.41,s*22.5),
                      block(5,8+s*3.55,5.47,.81,1.91,1.51,-s*22.5)]
    if family == 'ascendium':
        parts.append(block(7,8,6.17,.53,.8,1.16))
    if family == 'solar':
        parts += [block(3,8,y,1.57,.36,1.12) for y in (6.28,7.02)]
    if family == 'lunar':
        parts += [block(2,8,6.23,1.35,1.13,1.13),block(7,8,6.23,.74,.34,1.23)]
    if family == 'ascension':
        parts += [block(5,8,6.29,1.37,1.37,1.24,45),block(7,8,6.29,.73,.73,1.36,45)]
    if family == 'void':
        parts += [block(7,8,9.52,.22,6.24,1.19),block(5,6.36,6.76,.92,1.18,1.16,45)]
    if family == 'astral':
        parts += [block(7,8,y,w,w,1.15,45) for y,w in ((7.21,.92),(9.01,.59),(10.58,.38))]
    return parts


HEADS = {'pickaxe':pickaxe, 'axe':axe, 'hoe':hoe, 'sword':sword, 'shovel':shovel}


def create(family, shape):
    shape = {'salvage':'pickaxe', 'final_sword':'sword'}.get(shape,shape)
    parts = haft(family,shape) + HEADS[shape](family)

    def pose(r,t,k):
        return {'rotation':r,'translation':t,'scale':[k]*3}
    scale = {'pickaxe':1.02, 'axe':1.13, 'sword':1.24, 'hoe':1.14, 'shovel':1.18}[shape]
    display = {
        'gui':pose([15,-24,-41],[0,-.6 if shape in ('hoe','axe') else 0,0],scale),
        'ground':pose([0,0,-36],[0,2,0],.5),
        'fixed':pose([0,180,-41],[0,0,0],scale*1.02),
    }
    # Minecraft mirrors Y and Z for the off hand on its own.
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand] = pose([0,-62,-14],[-.36,3.85,-2.32],
                                           .57 if shape == 'pickaxe' else .66)
        display['thirdperson_'+hand] = pose([0,-90,22],[0,3.5,.6],.91)
    tex = 'ascensioncore:item/forge/'+family
    return {'textures':{'surface':tex,'particle':tex}, 'display':display,
            'elements':parts}
