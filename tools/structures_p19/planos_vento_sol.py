"""Plantas de energia da fase 19: parque eólico (Create e Create Crafts & Additions) e campo solar (Mekanism)."""
from __future__ import annotations

import math

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.planos_nucleo import BASE, GLASS, LIGHT, P, QUARTZ, conc, power

CABLE = "mekanism:basic_universal_cable"
WHT, GRY, ORA, CYA = conc("white"), conc("gray"), conc("orange"), conc("cyan")


def blades(v, x, y, z, length, turn, tip=2):
    """Três pás de vela do Create no plano norte, afiladas e contíguas por face."""
    cells = {}
    for b_ in range(3):
        a = math.radians(turn + 120 * b_)
        ux, uy = math.sin(a), math.cos(a)
        prev = None
        for i in range(2, 2 * length + 1):
            t = i / 2
            w = 2.3 * min(1, t / 3) * (1 - .62 * max(0, t - 3) / (length - 3))
            for j in range(0, 2 * int(w + 1) + 1):
                s = j / 2
                if s > w:
                    break
                p = (round(ux * t + uy * (s - .5)), round(uy * t - ux * (s - .5)))
                cells[p] = max(cells.get(p, 0), t)
            c_ = (round(ux * t), round(uy * t))
            if prev and prev[0] != c_[0] and prev[1] != c_[1]:
                cells.setdefault((prev[0], c_[1]), t)
            cells.setdefault(c_, t)
            prev = c_
    n = 0
    for (dx, dy), t in cells.items():
        if abs(dx) + abs(dy) == 0:
            continue
        v.put(x + dx, y + dy, z, st("create:red_sail" if length - tip - 2.5 < t <= length - tip else "create:white_sail", facing="north"))
        n += 1
    v.put(x, y, z, "create:brass_casing")
    v.put(x, y, z - 1, "create:brass_casing"), v.put(x, y, z - 2, k.trapdoor("minecraft:iron_trapdoor", "north", "bottom", True))
    return n


def turbine(v, x, z, h, length, turn):
    """Torre tubular com escada, nacele, trem multiplicador 8:1 e alternador."""
    def tower(X, Y, Z):
        r = 2.95 - .6 * np.clip((Y - 1) / h, 0, 1)
        return (np.hypot(X, Z - z - .5) <= r) & (Y >= 1) & (Y <= h + 1)
    v.shape(x, lambda X, Y, Z: (np.hypot(X, Z - z - .5) <= 5.4) & (Y >= 0) & (Y <= 1), (6, 0, 0, z - 6, z + 6), BASE, hollow=False, stair_cost=30)
    v.shape(x, tower, (4, 1, h, z - 4, z + 4), lambda a, y, c: ORA if y in (h - 6, h - 5) else WHT, stair_cost=40, tight=True)
    v.fill(x, 1, z, x, h, z, CABLE), v.ladder(x, 1, h, z + 1, "north"), v.fill(x, 1, z + 2, x, h, z + 2, WHT)
    v.fill(x - 1, 1, z - 1, x + 1, 2, z - 1, AIR), v.door(x, 1, z - 3, "createdeco:industrial_iron_door", "north")
    v.fill(x, 1, z - 2, x, 2, z - 2, AIR), v.put(x, 3, z - 3, WHT), v.fill(x - 1, 3, z - 4, x + 1, 3, z - 4, ORA.sl()), v.put(x + 1, 3, z - 1, LIGHT), v.put(x - 1, 1, z - 1, AIR)
    for y in range(8, h, 8):
        v.put(x + 1, y, z, LIGHT)
    # nacele
    y0, yh = h + 1, h + 3
    def nacelle(X, Y, Z):
        e = np.clip(np.minimum(Z - (z - 4), (z + 7) - Z) / 1.6, 0, 1)
        return (np.abs(X) / (1.9 + .75 * e)) ** 4 + (np.abs(Y - y0 - 2.9) / (2.3 + .75 * e)) ** 4 <= 1
    v.shape(x, nacelle, (3, y0 - 1, y0 + 6, z - 4, z + 6), lambda a, y, c: GRY if y <= y0 else ORA if c in (z + 4, z + 5) else WHT, stair_cost=14, tight=True)
    v.clear(x - 1, y0 + 1, z - 3, x + 1, y0 + 4, z + 5), v.fill(x - 1, y0, z - 3, x + 1, y0, z + 5, "create:andesite_casing")
    v.put(x, y0, z, CABLE), v.put(x, y0, z + 1, k.trapdoor("minecraft:dark_oak_trapdoor", "north", "top"))
    v.eq(x, yh, z - 5, "create:windmill_bearing", facing="north"), v.fill(x - 1, yh - 1, z - 4, x + 1, yh + 1, z - 4, "create:andesite_casing")
    v.put(x, yh, z - 4, st("create:andesite_encased_shaft", axis="z"))
    v.put(x, yh, z - 3, st("create:large_cogwheel", axis="z"))
    v.put(x + 1, yh + 1, z - 3, st("create:cogwheel", axis="z")), v.put(x + 1, yh + 1, z - 2, st("create:large_cogwheel", axis="z"))
    v.put(x, yh + 2, z - 2, st("create:cogwheel", axis="z")), v.put(x, yh + 2, z - 1, st("create:large_cogwheel", axis="z"))
    v.put(x - 1, yh + 1, z - 1, st("create:cogwheel", axis="z"))
    v.eq(x - 1, yh + 1, z, "createaddition:alternator", facing="north")
    v.fill(x - 1, yh, z, x - 1, yh - 1, z, CABLE), v.put(x, yh - 1, z, CABLE)
    v.put(x + 1, y0 + 1, z + 4, "minecraft:barrel"), v.put(x, y0 + 4, z + 3, LIGHT)
    v.put(x, y0 + 6, z + 5, "create:rose_quartz_lamp"), v.put(x, y0 + 6, z + 2, "minecraft:lightning_rod")
    n = blades(v, x, yh, z - 6, length, turn)
    return n


@power("p19_plan_wind_farm", validation="visual", title="Parque eólico de três torres", era=4,
       function="Geração a partir de velas do Create, com alternadores nas naceles e subestação com armazenamento")
def wind_farm():
    v = P(34, 62, 58)
    total = [turbine(v, x, z, h, 14, t) for x, z, h, t in ((-18, 20, 30, 0), (17, 24, 34, 40), (-1, 44, 40, 75))]
    # estradas de serviço e valas de cabo
    path = "minecraft:gravel"
    def road(x1, z1, x2, z2):
        v.fill(x1, 0, z1, x2, 0, z2, path, keep=True)
    road(-1, 0, 1, 38), road(-18, 13, 17, 15), road(-19, 13, -17, 16), road(16, 13, 18, 20)
    v.fill(-18, 0, 12, 17, 0, 12, "minecraft:polished_andesite", keep=True), v.fill(-2, 0, 6, -2, 0, 38, "minecraft:polished_andesite", keep=True)
    for a, b_ in (((-18, 0, 20), (-18, 0, 12)), ((17, 0, 24), (17, 0, 12)), ((-18, 0, 12), (17, 0, 12)), ((-1, 0, 44), (-1, 0, 39)), ((-2, 0, 39), (-2, 0, 8)), ((-2, 0, 8), (5, 0, 8))):
        for x in range(min(a[0], b_[0]), max(a[0], b_[0]) + 1):
            for z in range(min(a[2], b_[2]), max(a[2], b_[2]) + 1):
                v.put(x, 0, z, CABLE)
    v.put(-1, 0, 39, CABLE)
    # subestação: casa de controle e pátio cercado
    v.fill(3, 0, 1, 16, 0, 11, BASE)
    v.fill(3, 0, 8, 5, 0, 8, CABLE)
    v.hall(4, 3, 10, 9, 1, 4, WHT, GRY, "minecraft:polished_andesite", ORA, step=3, kind="flat")
    v.door(7, 1, 3, "createdeco:industrial_iron_door", "north"), v.put(7, 3, 3, WHT), v.fill(6, 4, 2, 8, 4, 2, ORA.sl())
    v.put(5, 1, 8, CABLE), v.eq(5, 2, 8, "energymeter:meter", facing="north"), v.eq(6, 1, 8, "mekanism:basic_energy_cube", facing="north"), v.eq(7, 1, 8, "mekanism:basic_energy_cube", facing="north")
    v.eq(8, 1, 8, "mekanism:basic_energy_cube", facing="north")
    v.eq(9, 1, 5, "computercraft:computer_normal", facing="west"), v.put(9, 1, 6, "minecraft:barrel"), v.eq(9, 1, 7, "minecraft:lectern", facing="west", has_book="false", powered="false")
    v.put(7, 5, 6, LIGHT)
    for z in (4, 7):
        v.fill(13, 1, z, 14, 1, z + 1, BASE), v.eq(13, 2, z, "createaddition:modular_accumulator", bottom="true", top="false"), v.eq(13, 3, z, "createaddition:modular_accumulator", bottom="false", top="true")
        v.eq(14, 2, z, "immersiveengineering:capacitor_hv"), v.eq(14, 3, z, "createaddition:large_connector", facing="up", mode="none", variant="girder")
    v.fill(9, 0, 8, 13, 0, 8, CABLE), v.put(13, 1, 8, CABLE), v.put(8, 0, 8, CABLE)
    v.fence(11, 1, 16, 11, 1, gates=((11, 5), (11, 6)))
    v.floors = [("Subestação e torres", 0, 4, 2), ("Nacele baixa", 31, 36, 33)]
    v.text = {
        "Implantação": "Terreno plano, aberto e alto. O raio de cada rotor é de 14 blocos à frente da torre. Manter o plano das pás livre de árvores. As três torres "
                       "têm alturas de cubo diferentes, 33, 37 e 43 blocos sobre a base.",
        "Insumos": f"Vento gratuito do Create. Cerca de {total[0]}, {total[1]} e {total[2]} velas por rotor. Nenhum combustível.",
        "Conexões": "Rotor, windmill_bearing, eixo, três pares de engrenagem 2:1, alternador, cabo pelo centro da torre, vala até a casa de controle, medidor e cubos. "
                    "O pátio recebe a saída para a rede local.",
        "Partida": "1) Conferir se pás, cubo e ponta do cone estão unidos com Super Glue e livres da torre. 2) Ajustar o sentido no windmill_bearing. 3) Clicar no "
                   "mancal para montar o rotor. 4) Ler velocidade e tensão no Goggles. 5) Configurar as faces dos cubos: entrada no cabo e saída para a rede.",
        "Controle": "O computador da casa sai sem programa. O energymeter mostra a produção. Para parar uma torre, desmontar o rotor clicando no mancal.",
        "Segurança": "Parar o rotor antes de subir à nacele. A escada interna sai por alçapão de ferro, que precisa de botão ou alavanca.",
        "Manutenção": "Escada em toda a torre, luz a cada oito blocos e barril de peças na nacele.",
        "Limitações": "O alternador exige rotação mínima definida no servidor. Se a leitura ficar abaixo, acrescentar rotation_speed_controller. Orientação da face de eixo do "
                      "alternator a confirmar no jogo."}
    v.part(7, 1, 3, "minecraft:stone_button", 1, "ao lado de cada porta de ferro", "abertura das portas e alçapões")
    return v


@power("p19_plan_solar_field", validation="visual", title="Campo solar com seguidores", era=6,
       function="Geração diurna com mesas inclinadas, seguidores avançados e casa de inversores")
def solar_field():
    v = P(28, 20, 60)
    asphalt, step = conc("gray"), "minecraft:polished_andesite_slab"
    v.fill(-25, 0, 0, 25, 0, 55, "minecraft:gravel"), v.fill(-2, 0, 0, 2, 0, 52, asphalt), v.fill(-23, 0, 14, 23, 0, 16, asphalt)
    for z in range(2, 52, 4):
        v.put(0, 0, z, conc("white"))
    # mesas fixas em dois degraus, inclinadas para o sul, com cabo sob cada fileira
    pan, rows, n = "mekanismgenerators:solar_generator", (19, 25, 31, 37, 43, 49), 0
    for z in rows:
        for s in (-1, 1):
            for x in range(7, 24):
                v.put(s * x, 3, z, pan), v.put(s * x, 2, z, CABLE), v.put(s * x, 2, z + 1, pan), v.put(s * x, 1, z + 1, CABLE)
                n += 2
                if (x - 7) % 4 == 0:
                    v.put(s * x, 1, z, "minecraft:polished_andesite"), v.put(s * x, 1, z + 2, step)
            v.put(s * 7, 1, z, CABLE)
            v.fill(s * 4, 0, z, s * 7, 0, z, CABLE)
        v.put(-25, 1, z, "minecraft:polished_andesite"), v.put(25, 1, z, "minecraft:polished_andesite")
    # seguidores avançados na avenida central, sobre poste com cabo
    for z in rows:
        for s in (-1, 1):
            v.fill(s * 4, 0, z + 3 if z < 49 else z, s * 4, 0, z, CABLE)
            v.put(s * 4, 1, z, conc("cyan")), v.put(s * 4, 1, z, CABLE), v.eq(s * 4, 2, z, "mekanismgenerators:advanced_solar_generator", facing="south")
    for s in (-1, 1):
        v.fill(s * 4, 0, 12, s * 4, 0, 49, CABLE)
    v.fill(-4, 0, 12, 7, 0, 12, CABLE)
    # casa de inversores com duas alas e beiral fundo
    v.fill(5, 0, 1, 24, 0, 12, BASE), v.fill(7, 0, 12, 7, 0, 10, CABLE)
    v.hall(6, 3, 18, 10, 1, 4, WHT, GRY, "minecraft:polished_andesite", CYA, step=3, kind="flat")
    v.fill(6, 0, 9, 17, 0, 9, CABLE), v.put(7, 0, 10, CABLE)
    v.door(9, 1, 3, "createdeco:industrial_iron_door", "north"), v.put(9, 3, 3, WHT), v.door(18, 1, 6, "createdeco:industrial_iron_door", "east"), v.put(18, 3, 6, WHT)
    v.fill(7, 4, 1, 11, 4, 2, CYA.sl()), v.fill(7, 1, 1, 7, 3, 1, "create:metal_girder"), v.fill(11, 1, 1, 11, 3, 1, "create:metal_girder")
    for x in (8, 10, 12, 14, 16):
        v.eq(x, 1, 9, "mekanism:advanced_energy_cube", facing="north"), v.put(x, 2, 9, "createdeco:industrial_iron_sheet_metal"), v.put(x, 3, 9, "create:andesite_bars")
        v.eq(x + 1, 1, 9, "energymeter:meter", facing="north") if x in (8, 16) else v.put(x + 1, 1, 9, "createdeco:industrial_iron_hull")
    v.fill(15, 1, 4, 15, 3, 8, WHT), v.fill(15, 1, 6, 15, 2, 6, AIR), v.door(15, 1, 6, "createdeco:industrial_iron_door", "east")
    v.fill(16, 1, 4, 17, 1, 4, "minecraft:smooth_quartz"), v.eq(16, 2, 4, "computercraft:computer_normal", facing="south"), v.eq(17, 2, 4, "computercraft:monitor_normal", facing="south", orientation="north", state="none")
    v.eq(7, 1, 4, "minecraft:lectern", facing="east", has_book="false", powered="false"), v.put(7, 1, 5, "minecraft:barrel"), v.put(12, 1, 4, "minecraft:crafting_table"), v.put(13, 1, 4, "minecraft:barrel")
    for x in (9, 13, 17):
        v.put(x, 5, 6, LIGHT)
    # reservatório de lavagem e estação meteorológica
    v.silo(21, 7, 2.55, 1, 6, WHT, band=CYA, every=3)
    v.run("tfmg:steel_pipe", (18, 1, 12), (22, 1, 12), ends=(False, False)), v.run("tfmg:steel_pipe", (21, 1, 12), (21, 1, 10))
    v.fill(-12, 0, 4, -7, 0, 10, BASE), v.fill(-10, 1, 7, -10, 10, 7, "create:metal_girder"), v.fill(-11, 8, 7, -9, 8, 7, "minecraft:iron_bars"), v.put(-10, 11, 7, "minecraft:lightning_rod")
    v.put(-11, 1, 6, "minecraft:daylight_detector"), v.put(-9, 1, 8, "minecraft:daylight_detector"), v.eq(-8, 1, 5, "create_high_seas:wind_vane"), v.put(-11, 9, 7, LIGHT)
    v.fill(-23, 0, 3, -15, 0, 11, asphalt)                         # estacionamento coberto
    for x in (-23, -15):
        v.fill(x, 1, 10, x, 4, 10, "create:metal_girder")
    for i, z in enumerate(range(4, 12)):
        v.fill(-24, 4 + i // 4, z, -14, 4 + i // 4, z, CYA.sl("top" if i % 4 > 1 else "bottom"))
    v.fill(-23, 5, 10, -15, 5, 10, "create:metal_girder")
    for s in (-1, 1):
        for z in (20, 32, 44):
            v.fill(s * 25, 1, z, s * 25, 5, z, "create:metal_girder"), v.put(s * 25, 6, z, LIGHT)
    v.fence(-25, 0, 25, 55, 1, gates=tuple((x, 0) for x in range(-2, 3)))
    for x in (-3, 3):
        v.fill(x, 1, 0, x, 4, 0, CYA), v.put(x, 5, 0, LIGHT)
    v.floors = [("Campo e casa de inversores", 0, 4, 2)]
    v.text = {
        "Implantação": "Terreno plano com céu aberto o dia todo. As mesas descem para o sul e ficam seis blocos entre si, sem sombra. Nivelar antes de imprimir.",
        "Insumos": f"Luz do sol. {n} painéis comuns nas mesas e 12 avançados na avenida. Pode ser impresso por fileiras, da casa para o fundo.",
        "Conexões": "Cada fileira tem cabo sob os dois degraus, que desce ao tronco enterrado da avenida. O tronco chega à casa pelo norte e alimenta os cubos em linha.",
        "Partida": "1) Conferir o cabo de uma fileira com o Configurator. 2) Nos cubos, pôr entrada na face de baixo e saída na face da rede. 3) Ler o energymeter ao meio-dia.",
        "Controle": "Medidores na entrada e na saída. O computador sai sem programa. A biruta e os sensores de luz são auxiliares.",
        "Segurança": "Não há armazenamento para muitas noites. Prever banco de baterias. Manter o para-raios da estação meteorológica.",
        "Manutenção": "Corredor de três blocos entre fileiras. O tanque branco guarda água de lavagem, que é cenário, e a cobertura ciano abriga veículo de serviço.",
        "Limitações": "O advanced_solar_generator ocupa 3×3 acima do poste. O volume foi deixado livre, mas a impressora pode exigir colocar os 12 à mão. Chuva e bioma mudam a produção."}
    return v
