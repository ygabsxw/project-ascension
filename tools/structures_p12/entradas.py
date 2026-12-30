"""Acertos pontuais de acesso, aplicados ao molde pronto, depois de equipamento, placas e desgaste.

Ficam no fim de propósito: mexer nos construtores muda os sorteios seguintes e reembaralha plantas, máquinas e placas.
As quatro orbitais nasceram com o casco fechado; duas peças antigas tinham um objeto em frente à porta do baú.
"""
from __future__ import annotations

AIR, STRIPE, LIGHT, FLOOR = "minecraft:air", "minecraft:orange_concrete", "simplylight:illuminant_block_on", "ad_astra:steel_factory_block"
SENTIDO = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}

# molde: (x, y, z da folha de baixo, sentido de quem entra, porta de ascension_portas.json, com patamar?)
ENTRADAS = {
    "asteroid_mining_rig": (8, 11, 10, "east", "mcwdoors:metal_warning_door", True),
    "deep_space_observatory": (9, 5, 19, "north", "mcwdoors:metal_windowed_door", True),
    "orbital_relay_satellite": (11, 4, 6, "south", "mcwdoors:metal_reinforced_door", True),
    "orbital_shipyard_berth": (9, 6, 12, "west", "mcwdoors:metal_windowed_door", False),  # a passarela já serve de patamar
}
# molde: (posição, bloco esperado, bloco novo)
TROCAS = {
    "coastal_lighthouse_drydock_b": ((9, 12, 23), "minecraft:chain", None),
    "city_dt_gallery": ((10, 5, 5), "refurbished_furniture:recycle_bin", AIR),
}


def acertar(loc, c):
    if loc in ENTRADAS:
        entrada(c, *ENTRADAS[loc])
    if loc in TROCAS:
        pos, velho, novo = TROCAS[loc]
        if c.blocks[pos][0] != velho:
            raise ValueError(f"{loc}: esperava {velho} em {pos}, há {c.blocks[pos][0]}")
        if novo:
            c.set(*pos, novo)
        else:
            del c.blocks[pos]


def entrada(c, x, y, z, sentido, porta, patamar):
    """Porta que abre na mão, moldura laranja, luz em cima e patamar 3×3 do lado de fora."""
    dx, dz = SENTIDO[sentido]
    for h, half in enumerate(("lower", "upper")):
        c.set(x, y + h, z, porta, {"facing": sentido, "half": half, "hinge": "left", "open": "false", "powered": "false"})
        for s in (-1, 1):
            c.set(x + dz * s, y + h, z + dx * s, STRIPE)
    c.set(x, y + 2, z, LIGHT)
    for fora in (1, 2, 3) if patamar else ():
        for s in (-1, 0, 1):
            c.set(x - dx * fora + dz * s, y - 1, z - dz * fora + dx * s, STRIPE if fora == 3 else FLOOR)
