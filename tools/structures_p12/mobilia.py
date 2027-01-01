"""Mobília das instalações terrestres. Coordenadas locais na altura dos pés."""
from __future__ import annotations


class Sala:
    """Fileiras de frente para a sala, sem ocupar paredes, máquinas ou passagens."""

    def __init__(self, canvas, y):
        self.c = canvas
        self.y = y

    def por(self, x, z, bloco, altura=0, **props):
        pos = x, self.y + altura, z
        anterior = self.c.blocks.get(pos)
        if not anterior or anterior[0] != "minecraft:air" or anterior[2]:
            raise ValueError(f"Mobília em {pos} sobre {anterior}")
        self.c.set(*pos, bloco if ":" in bloco else "minecraft:" + bloco, props)

    def cama(self, x, z, cor, frente="north"):
        dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[frente]
        for a, b, parte in ((x, z, "foot"), (x + dx, z + dz, "head")):
            self.por(a, b, cor + "_bed", facing=frente, part=parte, occupied="false")

    def linha(self, x, z, frente, itens):
        """Da esquerda do mapa para a direita ou de norte a sul. + empilha peças."""
        lateral = frente in ("east", "west")
        for i, coluna in enumerate(itens.split()):
            if coluna == "-":
                continue
            for h, nome in enumerate(coluna.split("+")):
                bloco, props = estado(nome, frente)
                self.por(x + (0 if lateral else i), z + (i if lateral else 0), bloco, h, **props)


def estado(nome, frente):
    rf = "refurbished_furniture:"
    lado = dict(facing=frente)
    simples = {"pia": "white_kitchen_sink", "bacia": "white_basin", "vaso": "white_toilet"}
    if nome in simples:
        return rf + simples[nome], lado
    if nome in ("armario", "arquivo"):
        madeira = "spruce" if nome == "armario" else "birch"
        return rf + madeira + "_storage_cabinet", dict(**lado, hinge="left", open="false")
    if nome in ("mesa", "inox", "balcao"):
        cor = {"mesa": "spruce", "inox": "gray", "balcao": "white"}[nome]
        return rf + cor + "_kitchen_cabinetry", dict(**lado, shape="default")
    if nome == "gaveta":
        return rf + "white_kitchen_drawer", dict(**lado, open="false")
    if nome == "cadeira":
        return rf + "spruce_chair", dict(**lado, tucked="false")
    if nome == "banco":
        return rf + "gray_stool", {}
    if nome == "caixa":
        return rf + "spruce_crate", {"open": "false"}
    if nome == "barril":
        return "barrel", dict(**lado, open="false")
    if nome == "livros":
        return "supplementaries:book_pile", dict(books="3", waterlogged="false")
    if nome == "papeis":
        return "cluttered:paper_pile", dict(**lado, waterlogged="false")
    if nome == "luz":
        return "lantern", dict(hanging="false", waterlogged="false")
    if nome == "esmeril":
        return "grindstone", dict(**lado, face="floor")
    if nome in ("lectern", "loom", "stonecutter"):
        return nome, lado
    if nome == "radio":
        return "note_block", dict(powered="false", note="0", instrument="harp")
    if nome == "painel":
        return "black_concrete", {}
    if nome == "chave":
        return "lever", dict(**lado, face="floor", powered="false")
    return nome, {}


def galerias(s, nivel):
    # Os bancos e pontos de serviço ficam encostados nas paredes. A faixa
    # pintada e suas duas vizinhas continuam livres, inclusive nas curvas.
    linha = s.linha
    alas = (
        ("inox+chave bacia", "banco mesa+papeis", "armario barril", "caixa caixa+caixa",
         "inox+luz arquivo", "composter mesa+potted_fern", "balcao+potted_bamboo pia"),
        ("barril crafting_table", "caixa+caixa caixa", "esmeril armario", "mesa+livros lectern",
         "banco inox+papeis", "caixa barril", "bacia gaveta"),
        ("banco bacia", "arquivo arquivo", "mesa+papeis banco", "armario mesa+luz",
         "balcao+potted_fern gaveta", "banco banco", "bookshelf lectern"),
    )[nivel]
    for (x, z, f), itens in zip(((12, 24, "east"), (16, 31, "west"), (62, 24, "east"),
                                  (62, 32, "east"), (37, 13, "east"), (41, 18, "west"),
                                  (37, 39, "east")), alas):
        linha(x, z, f, itens)
    # Nas paredes das galerias horizontais, interromper os conjuntos antes das esquinas.
    norte = (("caixa armario", "barril caixa+caixa", "inox+papeis banco", "bacia inox+chave"),
             ("banco armario", "caixa+caixa barril", "arquivo mesa+livros", "inox+luz crafting_table"),
             ("banco banco", "mesa+potted_fern arquivo", "bacia armario", "bookshelf mesa+papeis"))[nivel]
    for x, itens in zip((19, 25, 32, 55), norte):
        linha(x, 27 if x != 32 else 25, "south", itens)
    sul = (("barril caixa caixa", "inox+chave inox+luz", "balcao+potted_fern bacia", "composter barril"),
           ("caixa+caixa caixa", "barril crafting_table", "caixa mesa+papeis", "banco mesa+livros"),
           ("mesa+potted_bamboo banco", "armario bacia", "banco banco", "arquivo lectern"))[nivel]
    for x, itens in zip((25, 31, 43, 49), sul):
        linha(x, 44, "south", itens)
    linha(41, 42, "west", ("mesa+potted_bamboo banco", "caixa armario", "banco banco")[nivel])
    # Átrio de cada andar. Nada no poço, nos lances da escada e no eixo da cruz.
    if nivel == 2:
        linha(43, 24, "south", "balcao+potted_fern pia gaveta")
        linha(44, 31, "north", "arquivo balcao+papeis")
        s.cama(43, 32, "white", "south")
        s.cama(45, 32, "light_blue", "south")
        linha(34, 30, "north", "banco mesa+livros banco")
    elif nivel == 1:
        linha(36, 24, "south", "mesa+livros lectern")
        linha(42, 24, "south", "barril caixa caixa+caixa")
        linha(43, 32, "north", "crafting_table esmeril armario")
    else:
        linha(35, 24, "south", "inox+radio inox+chave inox+papeis")
        linha(42, 24, "south", "bacia arquivo")
        linha(44, 31, "north", "barril inox+luz")


def bunker(c):
    # Cada nível conserva as quatro salas industriais e os dois acessos originais.
    for n in range(3):
        galerias(Sala(c, 1 + n * 8), n)

    # Posto de proteção na saída do poço. Sem bloquear a escada em (70, 46).
    Sala(c, 28).linha(68, 44, "east", "armario bacia")
    s = Sala(c, 17)
    l = s.linha
    # Segurança, rádio e arquivo. A divisória quebrada permanece como estava.
    l(6, 6, "east", "armario armario mesa+luz")
    l(19, 6, "south", "mesa+radio mesa+chave mesa+papeis")
    l(12, 17, "north", "cartography_table mesa+livros banco")
    l(17, 19, "north", "arquivo armario")
    l(20, 17, "north", "arquivo mesa+radio")
    l(60, 19, "north", "mesa+papeis lectern arquivo")
    l(68, 19, "north", "bookshelf mesa+livros")
    # Dormitório e refeitório. Banho privativo atrás do biombo, junto às camas.
    l(6, 50, "east", "pia mesa+potted_fern")
    l(12, 51, "north", "banco banco - banco")
    l(12, 52, "north", "mesa+flower_pot mesa mesa+potted_brown_mushroom mesa")
    l(22, 39, "west", "vaso - bacia")
    for z in range(38, 41):
        for h in range(3):
            s.por(20, z, "light_blue_stained_glass", h)
    l(22, 49, "west", "gaveta pia balcao")
    # Depósito, entrada e inventário do turno.
    l(55, 39, "east", "caixa barril")
    l(60, 38, "south", "arquivo armario")
    l(55, 43, "east", "caixa caixa+caixa")
    l(60, 45, "south", "mesa+papeis cadeira")
    l(55, 49, "east", "armario barril")
    l(61, 52, "north", "caixa caixa+caixa lectern")
    l(66, 53, "north", "barril caixa")

    s = Sala(c, 9)
    l = s.linha
    # Prensas e oficina. Bancadas de ferramentas fora do curso das prensas.
    l(6, 6, "south", "armario crafting_table inox+esmeril")
    l(12, 6, "south", "caixa inox+papeis barril")
    l(19, 6, "south", "stonecutter inox+luz")
    l(12, 19, "north", "bacia armario")
    l(55, 6, "east", "caixa+caixa barril")
    l(60, 6, "south", "crafting_table inox+esmeril armario")
    l(66, 6, "south", "bacia inox+papeis")
    l(60, 19, "north", "caixa armario")
    # Recebimento, pesagem e expedição, deixando a ferrovia desimpedida.
    l(12, 38, "south", "caixa barril caixa+caixa")
    l(19, 38, "south", "lectern arquivo")
    l(12, 53, "north", "caixa caixa+caixa")
    l(19, 53, "north", "mesa+papeis banco")
    l(55, 39, "east", "armario arquivo")
    l(55, 43, "east", "banco mesa+papeis")
    l(66, 41, "south", "mesa+radio mesa+chave")
    l(60, 52, "north", "cartography_table mesa+livros")
    l(67, 52, "north", "caixa barril")

    s = Sala(c, 1)
    l = s.linha
    # Manutenção das turbinas, posto do eletricista, bancada de hidráulica.
    l(13, 7, "south", "armario inox+chave")
    l(22, 7, "west", "barril esmeril")
    l(6, 13, "east", "inox+papeis banco")
    l(13, 13, "south", "inox+chave inox+radio")
    l(20, 13, "west", "armario caixa")
    l(12, 19, "north", "crafting_table inox+luz")
    l(55, 6, "east", "armario caixa")
    l(67, 6, "south", "mesa+radio mesa+chave")
    l(60, 13, "south", "banco inox+papeis")
    l(70, 13, "south", "arquivo armario")
    l(60, 19, "north", "barril mesa+luz")
    l(12, 38, "south", "bacia inox+chave")
    l(19, 38, "south", "barril armario")
    l(6, 43, "east", "caixa crafting_table")
    l(22, 43, "west", "esmeril bacia")
    l(6, 49, "east", "gaveta pia")
    l(12, 53, "north", "barril caixa")
    l(19, 53, "north", "inox+papeis armario")
    # Estufa de emergência ao lado do circuito de água, com mudas e fungos.
    l(55, 39, "east", "composter mesa+potted_bamboo")
    l(61, 39, "south", "balcao+potted_fern balcao+potted_azalea_bush")
    l(55, 44, "east", "mesa+potted_brown_mushroom mesa+potted_red_mushroom")
    l(55, 49, "east", "barril bacia")
    l(61, 53, "north", "mesa+potted_fern mesa+potted_flowering_azalea_bush")
    l(66, 53, "north", "composter balcao+potted_bamboo")


def sem_vegetacao(c):
    """Interior em cave_air. O Biomes O' Plenty sorteia brotos (patch_sprouts_* no Overworld) depois da estrutura,
    em todo bloco que seja minecraft:air; cave_air é ar para o jogo e não passa nesse filtro.
    As demais construções passam por apply_interior_air.py."""
    for pos, (nome, props, dados) in list(c.blocks.items()):
        if nome == "minecraft:air":
            c.blocks[pos] = "minecraft:cave_air", props, dados


def dormitorio(c):
    """Andar de cima da ala leste (8 camas). Livres: o eixo x=74..78 entre a escada e a sala, e a chegada da passarela."""
    s = Sala(c, 11)
    l = s.linha
    for x, z in ((71, 8), (82, 8), (71, 16), (82, 16)):          # divisória baixa entre as camas de cada par
        l(x, z, "east", "bookshelf bookshelf bookshelf")
    for x, z in ((70, 9), (81, 9), (70, 17), (81, 17)):          # mesa de apoio de cada cama
        s.por(x, z, "refurbished_furniture:spruce_kitchen_cabinetry", facing="south", shape="default")
        s.por(x, z, "lantern", 1, hanging="false", waterlogged="false")
    for x, z in ((73, 9), (84, 9), (73, 17), (84, 17)):
        l(x, z, "south", "mesa+flower_pot")
    for x1, z1 in ((69, 13), (80, 13)):                          # tapete entre as fileiras
        for x in range(x1, x1 + 4):
            for z in (z1, z1 + 1):
                s.por(x, z, "gray_carpet")
    l(68, 6, "south", "armario armario armario - armario armario")
    l(79, 6, "south", "armario armario armario - armario armario")
    l(68, 29, "north", "armario armario - arquivo arquivo")
    l(80, 29, "north", "arquivo arquivo - armario armario")
    # Mesa de convivência, com cadeiras dos dois lados.
    l(69, 22, "south", "cadeira - cadeira")
    l(69, 23, "south", "mesa mesa+potted_fern mesa")
    l(69, 24, "north", "cadeira - cadeira")


def laboratorio(c):
    # Térreo do pavilhão central. Bancadas encostadas nos vidros, fora dos
    # eixos de entrada x=44..46 e de travessia z=26..28. Estufas intactas.
    l = Sala(c, 4).linha
    l(42, 25, "south", "arquivo mesa+papeis")
    l(49, 25, "south", "balcao+potted_fern pia gaveta")
    l(55, 25, "south", "banco banco mesa+potted_azalea_bush")
    l(42, 31, "south", "cartography_table mesa+livros")
    l(42, 38, "east", "arquivo lectern")
    # Refeitório. Café junto à janela e ilha de devolução das bandejas
    # separada da passagem entre o dormitório e a copa.
    l(80, 6, "south", "armario mesa+flower_pot pia gaveta")
    l(73, 16, "west", "bacia gaveta")
    l(79, 17, "north", "banco banco")
    l(79, 18, "north", "mesa mesa+potted_bamboo mesa")
    l(83, 19, "west", "arquivo bacia")
    l(72, 25, "south", "balcao+potted_brown_mushroom gaveta pia")
    # Registro de amostras, lavagem e aferição entre tanques. O corredor
    # da câmara de pressão segue aberto nas duas divisórias de vidro.
    l(72, 42, "north", "inox+papeis banco")
    l(72, 49, "north", "pia gaveta")
    l(79, 51, "south", "inox+chave inox+papeis arquivo")
    l(73, 54, "north", "banco lectern")
    l(72, 63, "north", "armario inox+luz")
    l(80, 63, "north", "bacia balcao+papeis gaveta")
    # Mezanino. Leitura, cartografia e catalogação. Deixar a passarela
    # e o desembarque da escada livres em toda a largura.
    l = Sala(c, 11).linha
    l(36, 19, "south", "bookshelf mesa+livros mesa+papeis")
    l(37, 20, "north", "cadeira")
    l(42, 20, "south", "cartography_table mesa+papeis")
    l(42, 21, "north", "cadeira")
    l(36, 24, "north", "banco banco mesa+potted_fern")
    l(42, 29, "north", "arquivo arquivo")
    l(50, 29, "north", "lectern mesa+livros")
    l(55, 29, "north", "mesa+papeis arquivo balcao+potted_bamboo")
    l(42, 31, "south", "gaveta")
