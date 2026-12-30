"""Plantas de porto da Ascension Industries: módulo repetível de cais de contêineres."""
from structures_p19.mar_comum import *

W, D = 7, 10                      # camada da lâmina d'água e do tabuleiro; pés em D + 1
SX, SY, SZ = 80, 50, 64           # frente do módulo ao longo de X; mar ao norte
Q = 22                            # primeira linha do tabuleiro
Y = D + 1
RF_, RR = 26, 40                  # trilhos do pórtico, mar e terra
LX1, LX2 = 33, 47                 # pernas do pórtico (duas colunas cada)
BY, BX = 37, 40                   # viga da lança e eixo do carro
TRK = 36                          # eixo da via Create
IE = "immersiveengineering:"
CONC, TILE, LEAD = IE + "concrete", IE + "concrete_tile", IE + "concrete_leaded"
ORG, ORGS_ = IE + "sheetmetal_colored_orange", IE + "slab_sheetmetal_colored_orange"
WHT, WHTS, GRY, BLU = (IE + "sheetmetal_colored_white", IE + "slab_sheetmetal_colored_white", IE + "sheetmetal_colored_gray",
                       IE + "sheetmetal_colored_blue")
ASPH, YLINE, WLINE = "minecraft:gray_concrete", "minecraft:yellow_concrete", "minecraft:white_concrete"
HAZ = S("chipped:hazard_yellow_concrete", facing="north")
GLS = "minecraft:light_blue_stained_glass"
CAT = S("createdeco:industrial_iron_catwalk", bottom=False, waterlogged=False)
LAD = "createdeco:industrial_iron_ladder"
BARS = S("createdeco:industrial_iron_bars")
SCAF = S(IE + "steel_scaffolding_standard", waterlogged=False)
CHEST = S("minecraft:chest", facing="west", type="single", waterlogged=False)
BARREL = S("minecraft:barrel", facing="up", open=False)
IN_X, OUT_X, BZ1, BZ2 = 16, 20, 40, 52   # correias de entrada e saída


@plan("p19_plan_container_quay", title="Cais de contêineres", category="porto", era=6, organization="Ascension Industries",
      function="módulo repetível de 80 blocos com berço, pórtico, via de carga, pátio e armazém",
      floors=[("Estacas e água", 0, W, 5), ("Cais, pátio e armazém", D, D + 5, D + 3), ("Passarela e sala de máquinas do pórtico", 31, 40, 39)],
      manual=[
          "Insumos principais: concreto e chapa metálica do Immersive Engineering, concreto cinza, contêineres do Create Deco, vigas de metal, trilho do Create. A lista exata sai na mesa do Schematicannon; os baús, barris e cofres vêm vazios.",
          "Orientação: o mar fica ao norte (z=0) e o acesso rodoviário ao sul, em x=62 a 68. O módulo tem 80 blocos de frente e emenda leste com oeste sem sobra: tabuleiro, trilhos, via, faixas e cerca casam em x=0 e x=79.",
          "Nível da água: a última camada de água deve ficar em y=7 da planta, três blocos abaixo do piso do cais (y=10). Em mar no nível 62, a base da planta fica em Y=55. Não há água na impressão; as células de mar ficam livres.",
          "Fundo: as estacas descem até y=0, sete blocos abaixo da lâmina. Em fundo mais baixo, prolongue cada estaca até a rocha. Em fundo mais alto, escave o berço (z=0 a 21).",
          "Berço: feito para o p19_vehicle_container_ship, de 68 blocos de comprimento, 15 de boca e calado estimado de 4 blocos, com 3 de folga sob a quilha. Encoste o navio com a proa a oeste em x=4, eixo em z=12: a terceira baia fica sob o pórtico (x=38 a 43). O convés dele fica um bloco acima do cais: use uma prancha de 3 blocos. Se o navio flutuar mais baixo ou mais alto, ajuste a prancha.",
          "Amarração: há um rope_connector do Simulated na borda, em x=4 e x=76. A corda e o ponto no navio são por conta do jogador.",
          "Pórtico: a estrutura é fixa e não anda nos trilhos de z=26 e z=40. O carro corre em Z, de z=4 a z=42. Para atender outra baia, desloque o navio ao longo do cais.",
          "Carro do pórtico: gantry_shaft em (40,37,2 a 43), gantry_carriage em (40,36,30), rope_pulley em (41,36,30) e quadro de içamento em y=35. A supercola não entra na planta: cole o carro à polia, e o quadro ao contêiner suspenso. O quadro precisa tocar a polia por baixo.",
          "Comando do pórtico: o link em (40,39,20) dá sinal ao gantry_shaft. Pela regra do Create, com sinal o carro para e a rotação passa para a polia. O link em (40,39,46) inverte o sentido no gearshift. Escolha as frequências e repita nos transmissores da cabine, em (46,33,20) e (48,33,20).",
          "Energia: motor do pórtico em (40,37,48), com conector em (40,38,48). Motor das correias em (14,11,52), com conector em (13,11,52). São motores do Create Crafts & Additions; leve o fio e regule a rotação em cada um. A fonte de energia não faz parte da planta.",
          "Correias: create:belt não entra na impressão. Há duas, em x=16 e x=20, y=11, de z=40 a z=52, com 13 blocos cada. Retire o tapete laranja que marca o traçado (11 por correia) e ligue o eixo de z=40 ao de z=52 com o item belt_connector. Os funis de y=12 devem se ajustar à correia; se não, recoloque.",
          "Fluxo: a correia de x=16 leva do trem ao cofre de entrada; a de x=20 leva do cofre de saída ao trem. O gearshift em (18,11,52) precisa do sinal da alavanca para as duas correrem em sentidos opostos. Se correrem trocadas, inverta a rotação do motor.",
          "Via: reta em z=36, contínua entre módulos. Instale a track_station em (12,11,38) apontando para a via com o item na mão antes de imprimir, ou reposicione depois. O vagão precisa de portable_storage_interface à altura de y=12, voltada ao sul.",
          "Partida: confira eixos e cola, teste o carro vazio em rotação baixa, depois a polia sem carga, e só então um contêiner. Mantenha gente fora da faixa de z=22 a z=43 durante o içamento.",
          "Repetição: imprima o próximo módulo 80 blocos a leste ou oeste, no mesmo Y. Cada módulo traz pórtico, armazém e guarita; retire os que sobrarem. Feche as pontas do cais com guarda-corpo.",
          "Limitações: planta conferida só por imagem. Pórtico, correias, interfaces e atracação não foram testados no jogo. Navio montado e carro em movimento custam desempenho; meça antes de abrir mais de um berço."],
      recovery="Tudo sai com picareta ou chave inglesa. Baixe a carga e pare os motores antes de desmontar o carro.",
      compatibility="Create, Create Deco, Create Crafts & Additions, Immersive Engineering, Simulated e Chipped · planta estática · operação pendente",
      validation="visual")
def container_quay():
    """Mar ao norte, faixa do pórtico, via, pátio de pilhas, armazém a oeste e guarita a leste."""
    rng = random.Random(1906)
    c = canvas(SX, SY, SZ)
    deck(c)
    cope(c)
    railway(c)
    crane(c)
    warehouse(c)
    belts(c)
    yard(c, rng)
    gate(c)
    k.finish(c)
    seam(c)
    c.finished = True
    return c


# ----------------------------------------------------------------------------- tabuleiro

def deck(c):
    """Laje sobre vigas e estacas até o fundo, com faixas pintadas contínuas nas duas bordas."""
    for x in range(SX):
        for z in range(Q, SZ):
            road = 62 <= x <= 68 and z >= 43
            if z in (RF_, RR):
                m = GRY
            elif z in (RF_ - 1, RF_ + 1, RR - 1, RR + 1):
                m = LEAD
            elif 28 <= z <= 33:
                m = YLINE if z in (28, 33) else WLINE if z == 30 and x % 8 < 4 else ASPH
            elif road:
                m = YLINE if x in (62, 68) and z > 43 else WLINE if x == 65 and z % 4 < 2 and z > 45 else ASPH
            elif z == 43:
                m = YLINE
            elif 34 <= z <= 38:
                m = "minecraft:polished_andesite" if z in (34, 38) else "minecraft:andesite"
            elif z > 43:
                m = TILE if (x // 4 + z // 4) % 2 else CONC
            else:
                m = CONC
            k.put(c, x, D, z, m)
        for z in range(Q, SZ):                       # vigas longitudinais sob trilhos, bordas e pátio
            if z in (Q, Q + 1, RF_, 33, RR, 47, 55, SZ - 1):
                k.put(c, x, D - 1, z, CONC)
    for x in range(4, SX, 8):
        k.fill(c, x, D - 1, Q, x, D - 1, SZ - 1, CONC)
        for z in (Q + 1, RF_, 33, RR, 47, 55, SZ - 2):
            k.fill(c, x, 0, z, x, D - 2, z, S(IE + "concrete_pillar"))
            for a, e in ((-1, 0), (1, 0), (0, 1), (0, -1)):
                k.put(c, x + a, D - 2, z + e, k.stair(IE + "stairs_concrete", {(-1, 0): "east", (1, 0): "west", (0, 1): "north", (0, -1): "south"}[a, e], "top"), keep=True)
        if x % 16 == 4:                              # estacas inclinadas de contravento
            for z in (RF_, RR):
                for y in range(0, D - 1):
                    k.fill(c, x, y, z + 1 + (D - 2 - y) // 2, x, y, z + 1 + (D - 1 - y) // 2, CONC, keep=True)


def cope(c):
    """Borda de atracação: meio-fio, cabeços, defensas, escadas de mar e guarda-corpo recuado."""
    for x in range(SX):
        k.fill(c, x, D - 2, Q, x, D - 1, Q, CONC)
        if x % 16 not in (7, 8):
            k.put(c, x, Y, Q, k.slab(IE + "slab_concrete"))
        k.put(c, x, D, Q, HAZ if x % 4 < 2 else CONC)
    for x in range(4, SX, 8):
        k.fill(c, x - 1, W - 2, Q - 1, x, D, Q - 1, "minecraft:black_concrete")      # defensa de borracha
        k.fill(c, x - 1, D - 3, Q, x, D - 3, Q, CONC)
        k.put(c, x - 1, D, Q - 1, GRY), k.put(c, x, D, Q - 1, GRY)
        k.put(c, x, Y, Q + 1, "minecraft:polished_blackstone"), k.put(c, x, Y + 1, Q + 1, k.slab("minecraft:polished_blackstone_slab"))
    for x in (4, 76):
        eq(c, x + 2 if x == 4 else x - 2, Y, Q + 1, "simulated:rope_connector", facing="up")
    for x in (8, 72):
        k.fill(c, x, W - 3, Q, x, D, Q, CONC)
        for y in range(W - 3, D + 1):
            k.put(c, x, y, Q - 1, S(LAD, facing="north", waterlogged=False))
    for x in (20, 60):                               # postes de luz com refletores
        k.fill(c, x, Y, 42, x, Y + 1, 42, CONC)
        k.fill(c, x, Y + 2, 42, x, Y + 13, 42, S(IE + "steel_post"))
        k.fill(c, x - 1, Y + 14, 42, x + 1, Y + 14, 42, GRY)
        for a in (-1, 1):
            k.put(c, x + a, Y + 14, 41, S(IE + "floodlight", facing="north", active=False, waterlogged=False))
            k.put(c, x + a, Y + 14, 43, S(IE + "floodlight", facing="south", active=False, waterlogged=False))


def railway(c):
    """Via reta do Create, contínua entre módulos, com estação."""
    for x in range(SX):
        k.put(c, x, Y, TRK, st("create:track", shape="xo", turn=False, waterlogged=False))
    eq(c, 12, Y, TRK + 2, "create:track_station", assembling=False)


# ----------------------------------------------------------------------------- pórtico

def stay(c, z1, y1, z2, y2, x):
    """Tirante em meio bloco entre dois pontos do plano x."""
    n = abs(z2 - z1)
    for i in range(n + 1):
        z = z1 + (i if z2 > z1 else -i)
        h = round(2 * (y1 + (y2 - y1) * i / n))
        k.put(c, x, h // 2, z, k.slab(ORGS_, "top" if h % 2 else "bottom"), keep=True)


def crane(c):
    for x in (LX1, LX2):
        for z in (RF_, RR):
            zz = (z, z + 1) if z == RF_ else (z - 1, z)
            k.fill(c, x, Y + 2, zz[0], x + 1, BY + 1, zz[1], ORG)
            for a in range(-2, 4):                   # truque de rodas
                k.put(c, x + a, Y, z, S("minecraft:polished_basalt", axis="z") if a % 2 else GRY)
                k.put(c, x + a, Y + 1, z, ORG)
            k.put(c, x - 3, Y, z, YLINE), k.put(c, x + 4, Y, z, YLINE)
            k.fill(c, x, Y + 1, zz[0], x + 1, Y + 1, zz[1], ORG)
            k.fill(c, x, Y + 3, zz[0], x + 1, Y + 3, zz[1], HAZ)
        k.fill(c, x, 20, RF_, x + 1, 21, RR, ORG)     # viga do portal
        for i in range(13):                          # contravento em K
            k.put(c, x, 22 + i, RF_ + 2 + i * 10 // 13, GRY), k.put(c, x + 1, 22 + i, RF_ + 2 + i * 10 // 13, GRY)
        k.fill(c, x, BY - 1, RF_, x + 1, BY, RR, ORG)
    for z in (RF_, RR):                              # travessas: a do mar passa por cima do carro
        k.fill(c, LX1, BY + 2, z, LX2 + 1, BY + 3, z, ORG)
        k.fill(c, LX1, Y + 1, z, LX2, Y + 1, z, ORG)
    for x in (38, 42):                               # vigas gêmeas da lança
        k.fill(c, x, BY, 1, x, BY + 1, 46, ORG)
        for z in range(1, 47, 6):
            k.put(c, x, BY, z, HAZ)
        k.fill(c, x, BY + 2, RF_, x, BY + 9, RF_, ORG)
        stay(c, RF_, BY + 9, 4, BY + 2, x), stay(c, RF_, BY + 8, 15, BY + 2, x), stay(c, RF_, BY + 9, 45, BY + 6, x)
    k.fill(c, 38, BY + 10, RF_, 42, BY + 10, RF_, ORG), k.fill(c, 39, BY + 6, RF_, 41, BY + 6, RF_, ORG)
    k.put(c, BX, BY + 11, RF_, "minecraft:redstone_lamp"), k.fill(c, 39, BY, 1, 41, BY + 1, 1, HAZ)
    for z in list(range(2, 44, 6)) + [43]:
        k.fill(c, 39, BY + 1, z, 41, BY + 1, z, GRY)
    # trem de acionamento: motor, inversor, eixo dentado, carro e polia
    for z in range(2, 44):
        k.put(c, BX, BY, z, st("create:gantry_shaft", facing="north", part="start" if z == 43 else "end" if z == 2 else "middle", powered=False))

    eq(c, BX, BY - 1, 30, "create:gantry_carriage", facing="down", axis_along_first=True)
    eq(c, BX + 1, BY - 1, 30, "create:rope_pulley", axis="x")
    k.fill(c, 38, BY - 2, 30, 43, BY - 2, 31, YLINE), k.fill(c, 39, BY - 2, 31, 42, BY - 2, 31, GRY)
    k.fill(c, 38, BY - 4, 30, 43, BY - 3, 31, S("createdeco:blue_shipping_container", axis="x", large=False))
    k.fill(c, 39, BY + 1, 20, 41, BY + 1, 20, CONC)
    eq(c, BX, BY + 2, 20, "create:redstone_link", facing="up", receiver=True)
    # passarela lateral de serviço
    for z in range(3, 45):
        for x in (43, 44):
            k.put(c, x, BY - 1, z, CAT)
            k.fill(c, x, BY, z, x, BY + 1, z, AIR)
        k.put(c, 45, BY, z, RAIL), k.put(c, 45, BY - 1, z, CAT)
    for x in (43, 44, 45):
        k.put(c, x, BY, 2, RAIL), k.put(c, x, BY - 1, 2, CAT)
    house(c)
    cabin(c)
    # torre de escada na perna de terra
    x1, x2, z1, z2 = LX2 + 2, LX2 + 5, RR - 1, RR + 2
    for x in (x1, x2):
        for z in (z1, z2):
            k.fill(c, x, Y, z, x, BY + 1, z, S(IE + "steel_post"))
    stops = (Y, 15, 19, 23, 27, 31, 34, BY)
    for n, (y, top) in enumerate(zip(stops, stops[1:])):  # patamares com escada de mão alternada
        lx = x1 if n % 2 else x2
        lz = z1 + 1 if n % 2 else z2 - 1
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if (x, z) not in ((x1, z1), (x1, z2), (x2, z1), (x2, z2)):
                    k.put(c, x, top - 1, z, CAT)
                    if (x in (x1, x2) or z in (z1, z2)) and top < BY:
                        k.put(c, x, top, z, RAIL, keep=True)
        k.fill(c, lx, y, lz, lx, top, lz, ORG if top < BY else AIR)
        k.fill(c, lx, y, lz, lx, top - 1, lz, ORG)
        ix = lx + (1 if n % 2 else -1)
        for v in range(y, top):
            k.put(c, ix, v, lz, S(LAD, facing="east" if n % 2 else "west", waterlogged=False))
    for x in range(LX1 + 13, x2 + 1):                # ligação da torre com a passarela
        for z in (RR + 1, RR + 2):
            k.put(c, x, BY - 1, z, CAT, keep=True)
            k.fill(c, x, BY, z, x, BY + 1, z, AIR)
        k.put(c, x, BY, RR + 3, RAIL) if x > 45 else None
        k.put(c, x, BY - 1, RR + 3, CAT) if x > 45 else None
    for z in (RR + 1, RR + 2):
        k.put(c, 45, BY, z, AIR), k.put(c, x2 + 1, BY, z, RAIL), k.put(c, x2 + 1, BY - 1, z, CAT)
    for x in range(x1, x2 + 1):
        k.put(c, x, BY, RR - 1, RAIL)


def house(c):
    """Sala de máquinas sobre a cauda da lança."""
    x1, x2, z1, z2, y = 35, 45, 45, 54, BY - 1
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            corner = x in (x1, x2) and z in (z1, z2)
            wall = x in (x1, x2) or z in (z1, z2)
            k.put(c, x, y, z, GRY)
            for v in range(y + 1, y + 6):
                k.put(c, x, v, z, (GRY if corner else BLU if v == y + 4 else GLS if v == y + 2 and wall and (x + z) % 3 == 0 else WHT) if wall else AIR)
            k.put(c, x, y + 6, z, GRY if wall else k.slab(WHTS))
    for z in range(z1 + 2, z2, 3):
        k.put(c, BX, y + 7, z, S("minecraft:iron_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False), keep=True)
        k.put(c, BX, y + 6, z, GRY)
    k.fill(c, 38, y - 1, z1, 38, y - 1, z2 - 1, ORG), k.fill(c, 42, y - 1, z1, 42, y - 1, z2 - 1, ORG)
    k.put(c, BX, BY, 44, S("create:shaft", axis="z", waterlogged=False)), k.put(c, BX, BY, 45, S("create:shaft", axis="z", waterlogged=False))
    k.put(c, BX, BY + 1, 44, GRY), k.fill(c, 39, BY + 1, 44, 41, BY + 1, 44, GRY)
    eq(c, BX, BY, 46, "create:gearshift", axis="z")
    k.put(c, BX, BY + 1, 46, CONC), k.put(c, BX - 1, BY + 1, 46, CONC), k.put(c, BX - 1, BY, 46, CONC)
    eq(c, BX, BY + 2, 46, "create:redstone_link", facing="up", receiver=True)
    k.put(c, BX, BY, 47, S("create:shaft", axis="z", waterlogged=False))
    eq(c, BX, BY, 48, "createaddition:electric_motor", facing="north")
    k.put(c, BX, BY, 49, GRY)
    eq(c, BX, BY + 1, 48, IE + "connector_lv", facing="down")
    for x in (36, 37):
        k.fill(c, x, BY, z2 - 1, x, BY + 1, z2 - 1, "factory_blocks:metalbox")
    k.put(c, 37, BY, z2 - 2, BARREL), k.put(c, 36, BY, z2 - 3, "minecraft:smithing_table")
    k.put(c, 43, BY, z2 - 1, "factory_blocks:circuit"), k.put(c, 42, BY, z2 - 1, "factory_blocks:pgcircuit")
    k.door(c, 44, BY, z1, "mcwdoors:metal_reinforced_door", "south")
    k.put(c, 43, y + 5, 49, k.lantern(True)), k.put(c, 37, y + 5, 49, k.lantern(True))


def cabin(c):
    """Cabine do operador, pendurada ao lado da lança, com piso de vidro na frente."""
    x1, x2, z1, z2, y = 45, 49, 18, 23, BY - 5
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            wall = x in (x1, x2) or z in (z1, z2)
            k.put(c, x, y, z, GLS if z < z1 + 2 and not (x in (x1, x2)) else GRY)
            for v in range(y + 1, y + 4):
                k.put(c, x, v, z, (GRY if x in (x1, x2) and z in (z1, z2) else WHT if v == y + 1 and z > z1 or v == y + 3 or z == z2 else GLS) if wall else AIR)
            k.put(c, x, y + 4, z, GRY if wall else WHT)
            if x == x2 or z in (z1, z2) and x > x1:
                k.put(c, x, y + 5, z, RAIL)
    for z in range(z1 + 1, z2):
        k.fill(c, 45, BY, z, 45, BY + 1, z, AIR)
    for v in range(y + 1, y + 5):
        k.put(c, 48, v, z2 - 1, S(LAD, facing="north", waterlogged=False))
    k.put(c, 47, y + 1, 21, S("create:blue_seat", waterlogged=False))
    for x in (46, 48):
        k.put(c, x, y + 1, 19 + 1, "factory_blocks:metalbox")
        eq(c, x, y + 1, 20, "create:redstone_link", facing="up", receiver=False)
        k.put(c, x, y + 1, 19, CONC)
        k.put(c, x, y + 2, 19, S("minecraft:lever", face="floor", facing="north", powered=False))
    k.put(c, 46, y + 3, 22, k.lantern(True))


# ----------------------------------------------------------------------------- armazém e correias

AX1, AX2, AZ1, AZ2 = 3, 27, 46, 60


def warehouse(c):
    """Armazém de telhado em arco baixo, com escritório em dois níveis e portão para o pátio."""
    y = Y
    mid = (AZ1 + AZ2) // 2
    def top(z):
        return y + 6 + round(3.4 * (1 - ((z - mid) / 8.6) ** 2) * 2) / 2
    for x in range(AX1, AX2 + 1):
        for z in range(AZ1, AZ2 + 1):
            wall = x in (AX1, AX2) or z in (AZ1, AZ2)
            k.put(c, x, D, z, CONC if wall else "minecraft:polished_andesite" if (x + z) % 6 else "minecraft:smooth_stone")
            t = top(z)
            for v in range(y, int(t)):
                m = AIR
                if wall:
                    m = CONC if v == y else BLU if v == y + 4 else GLS if v == y + 5 and (x % 4 not in (3, 0) if z in (AZ1, AZ2) else (z - AZ1) % 4 not in (0, 3)) else WHT
                k.put(c, x, v, z, m)
    for x in range(AX1 - 1, AX2 + 2):                # cobertura em arco com nervuras
        rib = (x - AX1) % 6 == 0
        for z in range(AZ1 - 1, AZ2 + 2):
            t = top(z)
            if x in (AX1, AX2) and AZ1 <= z <= AZ2:
                k.put(c, x, int(t) - (0 if t % 1 else 1), z, WHT)
            k.put(c, x, int(t), z, (GRY if rib else k.slab(IE + "slab_sheetmetal_steel", "double")) if t % 1 else k.slab(IE + "slab_sheetmetal_steel"))
            if t % 1 == 0 and rib:
                k.put(c, x, int(t), z, GRY)
    for x in range(AX1, AX2 + 1, 6):                 # pilares externos e tesouras
        for z, e in ((AZ1, -1), (AZ2, 1)):
            k.fill(c, x, y, z + e, x, y + 5, z + e, GRY)
        if AX1 < x < AX2:
            for z in range(AZ1 + 1, AZ2):
                k.put(c, x, y + 6, z, S("create:metal_girder", axis="z", x=False, z=True, top=False, bottom=False, waterlogged=False), keep=True)
            for z in (AZ1 + 4, AZ2 - 4):
                k.put(c, x, y + 5, z, k.lantern(True))
    # portão do pátio (leste) com porta de correr recolhida e marquise
    k.fill(c, AX2, y, 51, AX2, y + 3, 56, AIR)
    k.fill(c, AX2, y + 4, 50, AX2, y + 4, 57, GRY), k.fill(c, AX2 + 1, y + 4, 50, AX2 + 1, y + 4, 57, GRY)
    k.fill(c, AX2 + 1, y, 57, AX2 + 1, y + 3, 57, HAZ), k.fill(c, AX2 + 1, y, 50, AX2 + 1, y + 3, 50, HAZ)
    k.fill(c, AX2 + 2, y + 5, 49, AX2 + 2, y + 5, 58, k.slab(WHTS)), k.fill(c, AX2 + 1, y + 5, 49, AX2 + 1, y + 5, 58, k.slab(WHTS))
    k.door(c, 24, y, AZ1, "mcwdoors:metal_reinforced_door", "south")
    k.fill(c, 23, y + 2, AZ1 - 1, 25, y + 2, AZ1 - 1, k.slab(WHTS))
    # escritório: térreo do conferente e mezanino
    ox, oz = 10, 53
    for x in range(AX1 + 1, ox + 1):
        for z in range(oz, AZ2):
            wall = x == ox or z == oz
            for v in range(y, y + 3):
                k.put(c, x, v, z, (GLS if v == y + 1 and (x + z) % 3 else WHT) if wall else AIR)
            k.put(c, x, y + 3, z, "minecraft:spruce_planks")
            if wall:
                k.put(c, x, y + 4, z, RAIL)
    k.door(c, ox, y, 56, "minecraft:spruce_door", "west"), k.put(c, ox, y + 2, 56, WHT)
    k.fill(c, 4, y, 59, 6, y, 59, "minecraft:spruce_planks"), k.put(c, 4, y + 1, 59, S("refurbished_furniture:computer", facing="north", powered=False))
    k.put(c, 5, y, 58, S("refurbished_furniture:dark_oak_chair", facing="south", tucked=False))
    k.put(c, 8, y, 59, "minecraft:cartography_table"), k.fill(c, 4, y, 54, 4, y + 1, 54, "minecraft:bookshelf"), k.put(c, 6, y, 54, BARREL)
    k.put(c, 7, y + 2, 57, k.lantern(True))
    for i in range(4):                               # escada para o mezanino, por fora da parede
        k.put(c, 7 + i - 3, y + i, oz - 1, k.stair("minecraft:spruce_stairs", "east"))
        k.fill(c, 7 + i - 3, y, oz - 1, 7 + i - 3, y + i - 1, oz - 1, "minecraft:spruce_planks") if i else None
    k.put(c, 8, y + 3, oz - 1, "minecraft:spruce_planks"), k.put(c, 8, y + 4, oz, AIR)
    k.put(c, 9, y + 4, oz - 1, RAIL), k.put(c, 8, y + 4, oz - 2, RAIL)
    k.put(c, 9, y + 3, oz - 1, "minecraft:spruce_planks"), k.put(c, 8, y + 3, oz - 2, "minecraft:spruce_planks")
    for x, z in ((4, 59), (5, 59), (4, 58), (7, 59), (8, 59)):
        k.put(c, x, y + 4, z, BARREL if x > 5 else "create:cardboard_block")
    k.put(c, 4, y + 5, 59, "create:cardboard_block")
    # prateleiras vazias e cofres
    for x in (12, 13):
        for z in range(55, 60):
            k.put(c, x, y, z, (BARREL if x == 12 else "create:cardboard_block") if z % 2 else "minecraft:spruce_planks"), k.put(c, x, y + 1, z, k.slab("minecraft:spruce_slab"))
            k.put(c, x, y + 2, z, k.slab("minecraft:spruce_slab", "top")) if z in (55, 59) else None
    for x0 in (IN_X, OUT_X):
        k.fill(c, x0 - 1, y, BZ2 + 1, x0 + 1, y + 2, BZ2 + 5, st("create:item_vault", axis="z", large=False))
    for z in range(AZ1 + 1, 50):                     # paletes junto à parede norte
        for x in (5, 6, 8, 9, 11, 12):
            if (x + z) % 5:
                k.put(c, x, y, z, k.slab("minecraft:spruce_slab"))
            if x in (5, 6) and z < 49:
                k.fill(c, x, y, z, x, y + z % 2, z, "create:cardboard_block")


def belts(c):
    """Duas correias de 13 blocos sob galeria, marcadas por tapete laranja entre dois eixos: trem para cofre e cofre para trem."""
    y = Y
    for x, face in ((IN_X, "south"), (OUT_X, "north")):
        for z in range(BZ1, BZ2 + 1):
            k.fill(c, x, y, z, x, y + 2, z, AIR)
            k.put(c, x, y, z, S("create:shaft", axis="x", waterlogged=False) if z in (BZ1, BZ2) else "minecraft:orange_carpet")
        eq(c, x, y + 1, BZ1 - 1, "create:portable_storage_interface", facing="north")
        k.put(c, x, y, BZ1 - 1, CONC)
        for z, f in ((BZ1, "south"), (BZ2, "north")):
            eq(c, x, y + 1, z, "create:andesite_funnel", facing=f, extracting=f == face)
    for x in (15, 17, 19):
        k.put(c, x, y, BZ2, S("create:shaft", axis="x", waterlogged=False))
    eq(c, 14, y, BZ2, "createaddition:electric_motor", facing="east")
    eq(c, 13, y, BZ2, IE + "connector_lv", facing="east")
    eq(c, 18, y, BZ2, "create:gearshift", axis="x")
    k.put(c, 18, y, BZ2 + 1, CONC), k.put(c, 18, y + 1, BZ2 + 1, CONC)
    k.put(c, 18, y + 1, BZ2, S("minecraft:lever", face="floor", facing="north", powered=False))
    # galeria externa
    for x in range(14, 23):
        for z in range(BZ1 + 1, AZ1):
            k.put(c, x, y + 4, z, k.slab(WHTS) if x not in (14, 22) else k.slab(ORGS_))
    for x in (14, 18, 22):
        for z in (BZ1 + 1, AZ1 - 2):
            k.fill(c, x, y, z, x, y + 3, z, S(IE + "steel_post"))
    k.put(c, 18, y + 3, 43, k.lantern(True))
    for x in (IN_X, OUT_X):
        for a in (-1, 1):
            k.fill(c, x + a, y, AZ1, x + a, y + 2, AZ1, GRY)
        k.put(c, x, y + 2, AZ1, GRY)
        k.fill(c, x, y + 1, AZ1, x, y + 1, AZ1, AIR)


# ----------------------------------------------------------------------------- pátio e guarita

COLORS = ("orange", "light_blue", "green", "red", "yellow", "white", "cyan", "brown", "blue", "gray")


def box(c, x, y, z, color, long=6):
    """Contêiner 2×2×6 do Create Deco, ao longo de X, com testeira nas pontas."""
    k.fill(c, x, y, z, x + long - 1, y + 1, z + 1, S(f"createdeco:{color}_shipping_container", axis="x", large=False))


def big(c, x, z, color, open_):
    """Contêiner visitável 9×4×4, com porta aberta para o lado open_ e baús vazios no fundo."""
    m = f"{IE}sheetmetal_colored_{color}"
    x2, y = x + 8, Y
    for a in range(x, x2 + 1):
        for z0 in range(z, z + 4):
            for v in range(y, y + 4):
                e = (z0 in (z, z + 3)) + (v == y + 3)
                k.put(c, a, v, z0, m if e else AIR)
            if z0 in (z, z + 3) and (a - x) % 2 == 0:
                k.put(c, a, y + 3, z0, GRY)
    back, front = (x, x2) if open_ == "east" else (x2, x)
    k.fill(c, back, y, z, back, y + 3, z + 3, m)
    k.fill(c, front, y + 3, z, front, y + 3, z + 3, GRY)
    s = 1 if open_ == "east" else -1
    k.put(c, back + s, y, z + 1, S("minecraft:chest", facing=open_, type="right" if open_ == "west" else "left", waterlogged=False))
    k.put(c, back + s, y, z + 2, S("minecraft:chest", facing=open_, type="left" if open_ == "west" else "right", waterlogged=False))
    k.put(c, back + 2 * s, y + 2, z + 1, k.lantern(True))
    k.put(c, back + 3 * s, y, z + 1, BARREL)


def yard(c, rng):
    """Quadras de pilhas com corredores de três blocos."""
    n = 0
    for zi, z in enumerate((46, 48, 52)):
        for xi, x in enumerate((31, 38, 45, 52)):
            for h in range(((2, 4, 3, 2), (3, 4, 4, 1), (3, 2, 1, 3))[zi][xi]):
                box(c, x, Y + 2 * h, z, COLORS[(n * 7 + h * 3) % 10])
                n += 1
    big(c, 31, 57, "red", "east"), big(c, 48, 57, "cyan", "west")
    box(c, 32, Y + 4, 57, "yellow"), box(c, 32, Y + 4, 59, "gray"), box(c, 50, Y + 4, 58, "green")
    for x in range(30, 59):                          # numeração das quadras no piso
        if x % 7 in (2, 3):
            k.put(c, x, D, 50, WLINE)
        k.put(c, x, D, 55, YLINE)
        k.put(c, x, D, 45, YLINE)


def gate(c):
    """Guarita elevada, cancela, cobertura da pista e cerca contínua ao sul."""
    y = Y
    for x in range(SX):
        if not 62 <= x <= 68:
            k.put(c, x, y, SZ - 2, k.slab(IE + "slab_concrete", "double"))
            k.fill(c, x, y + 1, SZ - 2, x, y + 2, SZ - 2, S(IE + "steel_post") if x % 8 == 4 else BARS)
    for x in (61, 69):
        k.fill(c, x, y, SZ - 2, x, y + 3, SZ - 2, HAZ)
    x1, x2, z1, z2 = 71, 77, 50, 56
    for x in range(x1 - 1, x2 + 1):
        for z in range(z1 - 1, z2 + 2):
            k.put(c, x, y, z, CONC if x1 <= x and z1 <= z <= z2 else k.slab(IE + "slab_concrete"))
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x == x1 and z in (z1, z2)):          # frente chanfrada para a pista
                k.put(c, x, y, z, k.slab(IE + "slab_concrete"))
                continue
            wall = x in (x1, x2) or z in (z1, z2)
            for v in range(y + 1, y + 5):
                k.put(c, x, v, z, (WHT if v in (y + 1, y + 4) or x == x2 else GRY if (x, z) in ((x1 + 1, z1), (x1 + 1, z2), (x2, z1), (x2, z2)) else GLS) if wall else AIR)
    for x in range(61, x2 + 2):                      # cobertura única sobre pista e guarita
        for z in range(z1 - 1, z2 + 2):
            edge = x in (61, x2 + 1) or z in (z1 - 1, z2 + 1)
            k.put(c, x, y + 5, z, ORG if edge else k.slab(WHTS, "double"))
            k.put(c, x, y + 6, z, k.slab(IE + "slab_sheetmetal_steel")) if not edge and x > 69 else None
    for z in (z1, z2):
        k.fill(c, 61, y, z, 61, y + 4, z, GRY)
    k.door(c, 74, y + 1, z2, "mcwdoors:metal_reinforced_door", "north")
    k.put(c, 74, y + 2 + 1, z2, WHT)
    for x in (73, 74, 75):
        k.put(c, x, y, z2 + 2, k.stair(IE + "stairs_concrete", "north")) if x == 74 else None
    k.fill(c, 72, y + 1, 52, 72, y + 1, 54, "minecraft:smooth_quartz")
    k.put(c, 72, y + 2, 52, S("refurbished_furniture:computer", facing="east", powered=False))
    k.put(c, 73, y + 1, 53, S("refurbished_furniture:dark_oak_chair", facing="west", tucked=False))
    k.put(c, 76, y + 1, 51, BARREL), k.put(c, 76, y + 2, 51, S("minecraft:potted_fern"))
    k.fill(c, 76, y + 1, 54, 76, y + 2, 54, "minecraft:bookshelf"), k.put(c, 76, y + 1, 52, S("refurbished_furniture:oak_drawer", facing="west", left=False, right=False, open=False))
    k.put(c, 74, y + 4, 53, k.lantern(True)), k.put(c, 65, y + 4, 53, k.lantern(True))
    # cancela
    k.fill(c, 69, y, 58, 69, y + 1, 58, YLINE)
    for i, x in enumerate(range(62, 69)):
        k.put(c, x, y + 1, 58, BARS)
    k.fill(c, 61, y, 58, 61, y + 1, 58, S(IE + "steel_post"))
    # vagas e balizas na faixa leste
    for x in (71, 74, 77):
        k.fill(c, x, D, 44, x, D, 47, WLINE)


def seam(c):
    """Nas bordas x=0 e x=79, liga cerca e grades ao módulo vizinho."""
    for x, side in ((0, "west"), (SX - 1, "east")):
        for y in range(Y, Y + 4):
            v = c.blocks.get((x, y, SZ - 2))
            if v and side in dict(v[1]):
                c.blocks[(x, y, SZ - 2)] = (v[0], tuple(sorted({**dict(v[1]), side: "true"}.items())), v[2])
