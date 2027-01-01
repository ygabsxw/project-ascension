"""Native item elements in sixteenths. X across the grip, Y along the spindle.
The jaws follow the synchronized area switch even before a block is targeted.
"""
from gear_art import PALETTES, canvas
from pixels import png, rgb, tint


def shell(color, lo, hi, angle=0, axis='z'):
    u,v = 4*(color%4),4*(color//4)
    part = {'from':lo, 'to':hi, 'faces':{
        name:{'texture':'#surface','uv':[u,v,u+4,v+4]}
        for name in ('north','south','up','down','east','west')}}
    if angle:
        part['rotation']={'axis':axis,'angle':angle,'origin':[(a+b)/2 for a,b in zip(lo,hi)]}
    return part


def block(color, x, y, width, height, depth, tilt=0):
    lo = [round(a-b/2, 3) for a,b in zip((x,y,8), (width,height,depth))]
    hi = [round(a+b/2, 3) for a,b in zip((x,y,8), (width,height,depth))]
    return shell(color, lo, hi, tilt)


# Extra swatches shared by the motors, cutter teeth, indicators and sensor.
HARDWARE = ('262e40', '52657e', 'b7cddd', '58f7ee', 'b594ff', 'ffc477')
SIDES = (-1, 1)


def auger(opened):
    # Braced D grip, gearbox, stepped spiral and two outrigger cutters.
    parts = [
        block(1,8,3.08,1.94,4.84,1.96),
        block(3,7.09,1.02,4.31,1.23,2.58),
        block(11,5.39,3.13,1.09,4.48,1.27,22.5),
        block(5,7.76,5.56,5.9,1.32,3.87),
        block(4,8,7.14,5.38,3.29,4.27),
        block(10,8,7.08,3.86,1.85,4.45),
        block(13 if opened else 7,8,7.09,2.86,.48,4.61),
        block(6,8,8.77,5.53,.73,4.18),
        block(10,8,9.56,4.26,1.13,3.58),
        block(11,8,12.47,1.28,5.24,1.31),
        block(12,8,15.13,.97,1.46,.96),
    ]
    for row, diameter in enumerate((4.27,3.38,2.55,1.7)):
        parts.append(block(12,8,10.79+row*1.14,diameter,.76,max(1.48,diameter*.77),22.5))
    for side in SIDES:
        x = 8+side*(4.65 if opened else 2.93)
        if opened:
            parts.append(block(11,8+side*3.48,6.54,2.96,.91,1.62))
        parts += [
            block(3,x,8.09,1.14,3.78,2.04,-side*22.5 if opened else 0),
            block(5,x,6.76,1.35,1.24,2.32,45),
            block(12,x+side*(.77 if opened else 0),10.52 if opened else 9.97,
                  .89,2.15 if opened else 1.19,1.26),
        ]
    return parts


def excavator(opened):
    # A hydraulic bucket with a recessed centre and telescoping side plates.
    span = 4.64 if opened else 3.01
    parts = [
        block(10,8,1.13,4.8,1.19,1.59),
        block(11,8,5.83,1.77,6.92,1.84),
        block(5,8,3.28,3.26,1.31,2.11),
        block(3,8,7.65,3.53,1.95,3.05),
        block(13 if opened else 7,8,7.62,1.85,.45,3.19),
        block(10,8,9.03,6.97,1.52,2.66),
        block(4,8,11.57,5.86,4.52,1.26),
        block(11,8,11.84,1.12,4.59,1.64),
        block(6,8,13.49,2*span,.84,2.54),
        block(12,8,14.56,1.34,2.23,1.81),
    ]
    for side in SIDES:
        x = 8+side*span
        parts += [
            block(4,8+side*1.61,2.21,.82,2.71,1.27,side*22.5),
            block(6,8+side*.94,5.41,.49,2.98,1.14),
            block(5,x,11.52,1.31,4.89,2.35),
            block(11,x,9.44,1.47,1.43,2.84,45),
            block(12,x,14.44,1.17,2.05,1.71),
        ]
        if opened:
            parts += [block(3,8+side*3.64,11.22,1.96,4.17,1.05),
                      block(12,8+side*2.27,14.44,1.07,1.85,1.68)]
    return parts


def astral(opened):
    # A gold star between a bearded axe and a tapered pick. Sliding rails
    # extend the two different heads while the hand grip stays centred.
    travel = 1.34 if opened else 0
    left, right = 4.27-travel, 11.19+travel
    parts = [
        block(1,8,5.96,1.58,10.67,1.61),
        block(5,8,1.21,1.66,1.66,1.91,45),
        block(7,8,1.21,.77,.77,2.04,45),
        block(4,8,5.21,1.96,.76,1.94),
        block(7,8,7.01,.43,3.38,1.79),
        block(3,8,11.14,7.63+2*travel,1.53,1.93),
        block(6,8,13.55,1.28,3.46,1.25),
        block(7,8,15.05,1.18,1.18,1.34,45),
        block(5,8,11.14,3.23,3.23,2.67,45),
        block(1,8,11.14,2.31,2.31,2.84,45),
        block(7,8,11.14,.82,3.34,3.04),
        block(7,8,11.14,3.31,.79,3.09),
        block(13 if opened else 9,8,11.14,1.23,1.23,3.24,45),
        block(4,left,11.02,2.17,4.63,1.67),
        block(6,left-1.12,10.88,.94,5.83,1.13),
        block(5,left+.91,12.51,2.36,1.11,1.87,-22.5),
        block(5,left+.84,9.52,2.4,1.21,1.78,22.5),
        block(7,left,10.96,.68,2.73,2.07),
        block(5,right,11.02,3.47,1.61,2.11,-22.5),
        block(6,right+1.96,9.72,2.69,1.18,1.44,-45),
        block(7,right+2.77,8.36,.64,1.81,.83,22.5),
    ]
    for side in SIDES:
        parts.append(block(6,8+side*1.53,12.88,.66,2.57,1.52,-side*(45 if opened else 22.5)))
    return parts


def splitter(opened):
    # Wing-shaped jaws around a ceramic chisel and a nested diamond core.
    span = 5.08 if opened else 3.49
    parts = [
        block(2,8,5.79,1.92,10.64,2.01),
        block(5,8,.95,2.89,1.45,2.57),
        block(8,8,3.19,2.17,2.59,2.16),
        block(7,8,3.19,.58,1.84,2.34),
        block(5,8,5.34,2.43,.72,2.43),
        block(8,8,7.34,2.4,2.47,2.27),
        block(4,8,10.44,2*span,1.37,1.75),
        block(8,8,13.34,1.87,3.72,1.54),
        block(6,8,14.73,1.65,1.65,1.73,45),
        block(8,8,10.45,3.89,3.89,2.71,45),
        block(1,8,10.45,3.15,3.15,2.96,45),
        block(5,8,10.45,2.54,2.54,3.17,45),
        block(7,8,10.45,1.68,1.68,3.36,45),
        block(9,8,10.45,.86,.86,3.58,45),
    ]
    for side in SIDES:
        x = 8+side*span
        parts += [
            block(8,x,10.79,1.93,5.18,2.17,-side*22.5),
            block(5,x+side*.94,11.11,.75,4.71,2.31,-side*22.5),
            block(9,x+side*.53,13.6,1.07,2.77,1.46,side*22.5),
            block(5,x-side*.75,8.81,1.81,1.82,2.45,45),
            block(7 if opened else 1,x-side*.75,8.81,.87,.87,2.61,45),
        ]
        if opened:
            parts.append(block(7,8+side*3.19,10.44,1.61,.47,1.99))
    return parts


def prospector():
    # Copper field receiver with a glass dial, sweep arm and amethyst antenna.
    parts = [
        block(10,8,3.01,2.27,5.73,1.99),
        block(4,8,.88,2.79,1.03,2.37),
        block(6,8,4.84,2.96,.69,2.35),
        block(3,8,8.96,7.29,7.06,2.91),
        block(5,8,8.96,6.35,6.35,3.27,45),
        block(10,8,8.96,5.71,5.71,3.42,45),
        block(10,8,8.96,5.95,5.95,3.53),
        block(11,8,8.96,4.67,4.67,3.67,45),
        block(1,8,8.96,4.06,4.06,3.78,45),
        block(13,8.89,9.85,.41,2.81,3.97,-45),
        block(13,8,8.96,.93,.93,4.08,45),
        block(15,6.64,8.31,.57,.57,3.99),
        block(12,6.13,13.43,.65,3.73,1.18),
        block(14,6.13,15.03,1.21,1.21,1.37,45),
        block(2,9.74,12.67,1.18,1.85,1.61),
        block(13,9.74,13.63,1.24,.44,1.71),
        block(6,11.89,8.87,.86,1.66,1.56),
    ]
    for side in SIDES:
        parts += [block(12,8+side*2.62,8.96,.67,.31,3.88),
                  block(12,8,8.96+side*2.62,.31,.67,3.88)]
    return parts


POWERED = {
    'interplanetary_drill': ('interplanetary', auger),
    'interplanetary_excavator': ('interplanetary', excavator),
    'astral_multitool': ('astral', astral),
    'ascension_multitool': ('ascension', splitter),
}


def pose(rotation, translation, scale):
    return {'rotation':rotation, 'translation':translation, 'scale':[scale]*3}


def write_atlas(out, name, colors, folder="device"):
    texture = canvas()
    for i, color in enumerate(colors):
        for y in range(4):
            for x in range(4):
                light = 1.14 if y==0 or x==0 else .72 if x==3 or y==3 else 1
                texture[i//4*4+y][i%4*4+x] = tint(color,light)
    path = 'assets/ascensioncore/'
    png(out / (path+'textures/item/'+folder+'/'+name+'.png'), texture)
    return 'ascensioncore:item/'+folder+'/'+name


def create(name, out, write):
    if name == 'prospector':
        family, parts = 'interplanetary', prospector()
    else:
        family, build = POWERED[name]
        parts = build(False)
    tex = write_atlas(out, name, PALETTES[family] + list(map(rgb,HARDWARE)))
    scale = {'interplanetary_drill':1.08, 'interplanetary_excavator':.94,
             'astral_multitool':1, 'ascension_multitool':.96, 'prospector':1.02}[name]
    display = {
        'gui':pose([16,-23,-37],[0,0,0],scale),
        'ground':pose([0,0,-36],[0,2,0],.5),
        'fixed':pose([0,180,-38],[0,0,0],scale),
    }
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand] = pose([0,-54,-13],[-.48,3.82,-2.43],.56 if name!='prospector' else .61)
        display['thirdperson_'+hand] = pose([0,-90,22],[0,3.5,.6],.85)
    model = {'textures':{'surface':tex,'particle':tex},'display':display,'elements':parts}
    if name in POWERED:
        write(out,'assets/ascensioncore/models/device/'+name+'_area',dict(model,elements=build(True)))
        model['overrides'] = [{'predicate':{'ascensioncore:area':1},
                               'model':'ascensioncore:device/'+name+'_area'}]
    return model
