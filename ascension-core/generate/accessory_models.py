"""Small, two-sided jewellery and charms. Colours 0–7 are shared metals."""
from device_models import SIDES, block, pose, write_atlas
from pixels import rgb

METALS = '141929 29324a 536782 9eafc8 e6f5ff 8e4424 e48a3c ffda78 '


def energy():
    # Hollow copper shank and four windings around an exposed power cell.
    parts = [
        block(6,8,1.87,5.2,1.79,2.5),
        block(7,8,1.88,3.64,.54,2.7),
        block(1,8,12.03,7.74,3.16,3.63),
        block(9,8,12.11,5.79,3.79,3.93),
        block(11,8,12.25,3.28,3.28,4.31,45),
        block(12,8,12.25,2.31,2.31,4.66,45),
        block(13,8,12.25,.78,2.47,4.88),
    ]
    for side in SIDES:
        x=8+side*5.01
        parts.extend([
            block(6,8+side*3.47,3.33,1.85,4.66,2.37,-side*45),
            block(9,x,6.95,1.98,5.37,2.82),
            block(11,x,7.27,.62,4.38,3.03),
            block(6,x,5.49,2.45,.86,3.24),
            block(7,x,8.63,2.48,.86,3.31),
            block(5,8+side*4.17,10.44,2.55,3.94,3.44,side*45),
            block(6,8+side*3.49,11.98,1.16,4.06,4.12),
            block(7,8+side*2.42,12.07,.71,3.83,4.23),
        ])
    return parts


def orbital():
    # Suspended lunasteel planet, with a sloping orbit and a small satellite.
    parts = [
        block(2,8,9.86,2.51,2.51,1.67,45),
        block(7,8,9.86,1.17,1.17,1.89,45),
        block(3,8,5.41,6.87,6.87,2.32,45),
        block(8,8,5.41,6.17,6.17,2.57,45),
        block(9,8,5.4,6.62,5.86,3.03),
        block(10,8,5.49,4.9,4.91,3.61,45),
        block(11,7.64,5.88,4.08,4.08,3.95),
        block(12,7.03,6.66,2.02,1.11,4.12,22.5),
        block(3,8,5.18,13.28,1.11,4.38,22.5),
        block(4,8,5.3,11.75,.46,4.55,22.5),
        block(6,12.86,7.23,1.82,1.82,4.81,45),
        block(7,12.86,7.23,1.12,1.12,4.94,45),
    ]
    for side in SIDES:
        parts.append(block(2,8+side*3.13,12.45,1.14,6.99,1.08,-side*45))
        for i in range(3):
            parts.append(block(3 if i!=1 else 4,8+side*(1.91+1.69*i),
                               11.22+1.69*i,1.56,1.67,1.35,-side*45))
    return parts


def magnet(active=False):
    # Opposing poles, copper induction coils and a switched contact in the yoke.
    parts = [
        block(1,8,2.81,5.63,2.56,2.94),
        block(3,8,1.88,4.84,1.25,3.19),
        block(2,8,3.01,2.69,2.69,3.66,45),
        block(12 if active else 0,8,3.01,1.74,1.74,3.99,45),
        block(4 if active else 2,8,3.01,.57,1.38,4.18)
    ]
    for side in SIDES:
        x=8+side*4.56
        color=8 if side<0 else 10
        parts.extend([
            block(2,8+side*3.27,4.01,2.83,4.73,2.81,-side*45),
            block(1,x,7.56,3.02,5.78,3.12),
            block(color,x,11.07,3.28,4.73,3.46),
            block(color+1,x,11.16,1.63,3.39,3.63),
            block(4 if active else 3,x,13.91,3.61,1.72,3.89),
            block(13 if active else 2,x,13.79,2.31,.54,4.16),
        ])
        for i in range(3):
            parts.append(block(6 if i!=1 else 7,x,6.31+i*1.11,3.74,.85,3.83))
        if active:
            parts.append(block(12,x-side*2.09,13.51,1.59,.64,1.13,-side*22.5))
    if active:
        parts.extend([block(13,7.07,13.04,2.36,.79,1.28,-22.5),
                      block(4,8.94,13.03,2.39,.77,1.43,22.5)])
    return parts


def vital():
    # Ruby heart in a gold cradle. The centre line forms a pulse.
    parts = [
        block(5,8,6.67,8.56,8.56,2.42,45),
        block(7,8,6.88,8.14,8.14,2.76,45),
        block(8,8,7.27,7.53,7.53,3.1,45),
        block(9,8,7.6,6.4,6.4,3.53,45),
    ]
    for side in SIDES:
        x=8+side*3.02
        parts.extend([
            block(6,x,10.09,6.14,6.14,2.59+side*.04,45),
            block(8,x,10.11,5.67,5.67,3.26+side*.04,45),
            block(10,x,10.07,4.84,4.84,3.69+side*.04,45),
            block(11,x-side*.29,10.14,3.75,3.67,3.86),
            block(12,x-.59,11.13,1.78,.84,4.08,22.5),
            block(7,8+side*4.23,5.12,1.07,4.67,3.45,-side*45),
        ])
    parts.extend([
        block(10,8,8.24,5.5,4.58,4.02),
        block(4,5.2,8.38,3.09,.63,4.37),
        block(4,7.06,9.01,.65,1.82,4.49,-22.5),
        block(4,8,8.14,.66,3.84,4.61,22.5),
        block(4,9.08,7.44,.69,2.40,4.53,-22.5),
        block(4,10.76,8.38,2.88,.64,4.28),
        block(7,8,2.52,2.07,2.07,3.87,45),
        block(9,8,2.52,1.08,1.08,4.07,45),
    ])
    return parts


def thermal():
    # Opposed heat sinks, separate hot and cold reservoirs and a central spindle.
    parts = [
        block(1,8,8,10.74,9.21,3.21),
        block(2,8,8,8.73,8.74,3.47,45),
        block(0,8,8,8.41,9.72,3.72),
        block(6,8,8,1.32,13.91,3.87),
        block(7,8,8,.51,12.94,4.08),
        block(1,8,8,4.05,4.05,4.61,45),
        block(3,8,8,3.23,3.23,4.89,45),
        block(0,8,8,2.39,2.39,5.14,45),
        block(4,8,8,.74,2.46,5.39,-45),
    ]
    for side in SIDES:
        color=8 if side<0 else 11
        x=8+side*2.49
        parts.extend([
            block(2,8,8+side*6.52,4.97,1.52,3.59),
            block(color,x,8,3.49,8.87,3.98),
            block(color+1,x,8,2.36,7.91,4.14),
            block(color+2,x,8,.93,6.99,4.34),
            block(3,8+side*4.67,8,1.15,9.79,3.78),
        ])
        for i in range(4):
            parts.append(block(color+1,8+side*5.96,5.02+1.99*i,2.13,1.15,2.34))
    return parts


def dimensional():
    # Split obsidian band crowned by an ender pearl in a pointed violet setting.
    parts = [
        block(8,8,1.81,4.99,1.49,2.07),
        block(12,8,1.81,1.74,1.74,2.49,45),
        block(1,8,11.84,4.64,4.64,3.18,45),
        block(11,8,11.84,3.92,3.92,3.49,45),
        block(8,8,11.84,3.24,3.24,3.86,45),
        block(13,8,11.84,2.78,2.78,4.07,45),
        block(14,8,11.87,1.68,2.88,4.36),
        block(4,7.74,12.54,.68,.68,4.63,45),
    ]
    for side in SIDES:
        x=8+side*5.13
        parts.extend([
            block(9,8+side*3.68,3.27,1.52,5.01,2.31,-side*45),
            block(10,x,6.55,1.76,4.86,2.62),
            block(11,8+side*3.61,3.29,.49,3.39,2.67,-side*45),
            block(8,8+side*3.76,9.51,2.42,5.33,2.92,side*45),
            block(10,8+side*4.52,10.86,1.75,5.11,2.75,-side*45),
            block(12,8+side*4.65,11.08,.77,3.99,3.01,-side*45),
            block(11,x,7.85,2.12,2.12,3.24,45),
            block(13,x,7.85,1.08,1.08,3.49,45),
        ])
    return parts


# The last swatches of each atlas are the stone, glass and enamel of that piece.
JEWELS = {
    'energy_ring': (energy, '133644 15505d 168b91 28c5ce 7cfaff e7ffff 184c53 409fb5'),
    'orbital_amulet': (orbital, '29254f 4e5086 7178b9 9ca9ee dbf3ff 626883 abb2de eceeff'),
    'magnetizer': (magnet, 'bc3735 ff7963 168780 46e9cd ffb32b fff692 ff8655 62fcff'),
    'vital_core': (vital, '711536 a01445 c62952 f34c65 ffadab ffdae5 e0b979 ffffff'),
    'thermal_stabilizer': (thermal, '186197 32beee b1fbff c03d19 ff842a ffdc69 419dd6 e0f8ff'),
    'dimensional_ring': (dimensional, '25173e 523475 8346bd bc79ff f1bdff 169789 62ffde faf8ff'),
}


def create(name, out, write):
    build, stones = JEWELS[name]
    texture = write_atlas(out, name, map(rgb,(METALS+stones).split()))
    display = {
        'gui':pose([10,-15,0],[0,0,0],1.02),
        'ground':pose([0,0,0],[0,2,0],.48),
        'fixed':pose([0,180,0],[0,0,0],1),
    }
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand]=pose([0,-53,0],[-.45,3.7,-2.56],.46)
        display['thirdperson_'+hand]=pose([0,-90,0],[0,2,.4],.57)
    model={'textures':{'surface':texture,'particle':texture},'display':display,'elements':build()}
    if name=='magnetizer':
        write(out,'assets/ascensioncore/models/device/magnetizer_on',dict(model,elements=magnet(True)))
        model['overrides']=[{'predicate':{'ascensioncore:active':1},'model':'ascensioncore:device/magnetizer_on'}]
    return model
