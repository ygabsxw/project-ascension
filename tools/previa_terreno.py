"""Prévia do encaixe no terreno: monta os NBT publicados sobre um relevo simulado.

Segue os encaixes jigsaw dos próprios arquivos e as alturas do jogo 1.21.1 (peça rígida pela
altura do chão no encaixe do pai, peça terrain_matching coluna a coluna). O relevo é sintético
e o beard_thin do "antes" é uma aproximação. Não substitui o teste em servidor.

    python tools/previa_terreno.py [--antes REV] [--saida PASTA]
"""
import argparse
import gzip
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from nbt_lib import _Reader
from structures_p12.terreno import FUNDO, ruido, vegetacao
from structures_p12.usina_terreno import CHAO_PECA, PARTES, PARTES_B, RAIZ, RAIZ_B

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "pack/kubejs/data/ascension"
NOME = "abandoned_nuclear_plant"
MARGEM = 24
BASE = 30                                  # menor altura desenhada
AR = ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void")


def ler(dados):
    r = _Reader(gzip.decompress(dados))
    tipo = r.read(1)[0]
    r.read_str()
    n = r.read_payload(tipo)
    paleta = [(p["Name"], p.get("Properties", {})) for p in n["palette"]]
    return n["size"], [(tuple(b["pos"]), paleta[b["state"]], b.get("nbt")) for b in n["blocks"]]


def peca(local, rev=None):
    caminho = f"pack/kubejs/data/ascension/structure/{local.split(':')[1]}.nbt"
    dados = subprocess.check_output(["git", "show", f"{rev}:{caminho}"], cwd=ROOT) if rev else (ROOT / caminho).read_bytes()
    return ler(dados)


# ---------------------------------------------------------------- relevo (altura = primeira célula livre)
def plano(x, z):
    return 70 + round(ruido(x, z, "plano", 16) * 1.6 - 0.8)


def inclinado(x, z):
    return round(72 + (x - 62) * 0.16 + (z - 54) * 0.09 + ruido(x, z, "morro", 24) * 9 - 4.5)


def encosta(x, z):
    return 94 + round((60 - x) * .25 + (54 - z) * .14 + 2.2 * math.sin(x / 14) * math.cos(z / 21))


def terreno_base(relevo, x1, z1, x2, z2):
    return {(x, z): relevo(x, z) for x in range(x1, x2) for z in range(z1, z2)}


# ---------------------------------------------------------------- montagem
def montar(relevo, variante="a"):
    """Devolve (blocos escritos, caixas, conferências) seguindo os encaixes publicados."""
    estrutura = json.loads((DATA / f"worldgen/structure/{NOME}.json").read_text(encoding="utf-8"))
    inicio = f"ascension:{NOME}_{variante}"
    tam, blocos = peca(inicio)
    raiz = next(p for p in PARTES + PARTES_B if p.nome == (RAIZ if variante == "a" else RAIZ_B))
    y0 = relevo(raiz.x1 + (tam[0] - 1) // 2, raiz.z1 + (tam[2] - 1) // 2) + estrutura["start_height"]["absolute"] - 1
    fila = [(inicio, (raiz.x1, y0, raiz.z1), False, 0)]   # origem no plano do projeto (x, z), altura do jogo
    feitas, caixas = [], []
    while fila:
        local, origem, chao, nivel = fila.pop(0)
        if nivel > estrutura["size"]:
            raise ValueError(f"{local}: além da profundidade {estrutura['size']} do jigsaw")
        tam, blocos = peca(local)
        ox, oy, oz = origem
        caixa = (ox, oy, oz, ox + tam[0] - 1, oy + tam[1] - 1, oz + tam[2] - 1)
        for outra in caixas:
            if caixa[0] <= outra[3] and outra[0] <= caixa[3] and caixa[2] <= outra[5] and outra[2] <= caixa[5]:
                raise ValueError(f"{local}: caixa cruza outra peça, o jogo não a colocaria")
        caixas.append(caixa)
        feitas.append((local, origem, chao, blocos))
        for (x, y, z), (nome, props), nbt in blocos:
            if nome != "minecraft:jigsaw" or nbt["pool"] == "minecraft:empty":
                continue
            frente = props["orientation"].split("_")[0]
            dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[frente]
            arquivo = DATA / f"worldgen/template_pool/{nbt['pool'].split(':')[1]}.json"
            elemento = json.loads(arquivo.read_text(encoding="utf-8"))["elements"][0]["element"]
            filho_chao = elemento["projection"] == "terrain_matching"
            _, filhos = peca(elemento["location"])
            (cx, cy, cz), = [p for p, (n, pr), t in filhos
                             if n == "minecraft:jigsaw" and t["name"] == nbt["target"]
                             and pr["orientation"].split("_")[0] == {"north": "south", "south": "north",
                                                                     "east": "west", "west": "east"}[frente]]
            mx, mz = ox + x, oz + z
            if not chao and not filho_chao:
                altura = oy + y - cy
            else:
                altura = relevo(mx, mz) - cy
            fila.append((elemento["location"], (mx + dx - cx, altura, mz + dz - cz), filho_chao, nivel + 1))
    meio = ((caixas[0][0] + caixas[0][3]) // 2, (caixas[0][2] + caixas[0][5]) // 2)
    limite = estrutura["max_distance_from_center"]
    for c in caixas:
        if max(meio[0] - c[0], c[3] - meio[0], meio[1] - c[2], c[5] - meio[1]) > limite:
            raise ValueError("peça além de max_distance_from_center")
    escritos = {}
    for local, (ox, oy, oz), chao, blocos in feitas:
        for (x, y, z), (nome, props), nbt in blocos:
            if nome == "minecraft:jigsaw":
                nome = nbt["final_state"].split("[")[0]
                if nome == "minecraft:structure_void":
                    continue
            altura = relevo(ox + x, oz + z) - 1 + y if chao else oy + y
            escritos[ox + x, altura, oz + z] = nome
    pisos = sorted({o[1] + CHAO_PECA for _, o, chao, _ in feitas if not chao})
    return escritos, caixas, pisos


def antes(relevo, rev):
    """Modelo anterior: peça única, start_height -3 e beard_thin aproximado."""
    tam, blocos = peca(f"ascension:{NOME}_a", rev)
    livre = relevo((tam[0] - 1) // 2, (tam[2] - 1) // 2)
    y0 = livre - 3 - 1
    piso = y0 + 1

    def com_beard(x, z):
        d = max(-x, x - tam[0] + 1, -z, z - tam[2] + 1, 0)
        if d >= 12:
            return relevo(x, z)
        return round(relevo(x, z) * (d / 12) + (piso + 1) * (1 - d / 12))

    escritos = {(x, y0 + y, z): nome for (x, y, z), (nome, _), _ in blocos}
    return escritos, [(0, y0, 0, tam[0] - 1, y0 + tam[1] - 1, tam[2] - 1)], com_beard


def mundo(relevo, escritos, area):
    """Junta relevo e estrutura. structure_void preserva o terreno; ar o remove."""
    v = {}
    for x in range(area[0], area[2]):
        for z in range(area[1], area[3]):
            h = relevo(x, z)
            for y in range(BASE, h):
                v[x, y, z] = "minecraft:grass_block" if y == h - 1 else "minecraft:dirt" if y > h - 4 else "minecraft:stone"
    for p, nome in escritos.items():
        if nome in AR:
            if nome != "minecraft:structure_void":
                v.pop(p, None)
        else:
            v[p] = nome
    return v


# ---------------------------------------------------------------- medidas
def bordas(natural, relevo, escritos, pisos_de):
    """Maior degrau visível no chão criado pela estrutura e terreno natural removido."""
    def visivel(q):
        return max(relevo(*q) - 1, pisos_de.get(q, -999))
    faces = []
    for (x, z), piso in pisos_de.items():
        if piso < relevo(x, z):                       # enterrado: o que se vê é o terreno
            continue
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            faces.append(max(0, piso - visivel(q)))
    faces.sort()
    removido = sum(n in ("minecraft:air", "minecraft:cave_air") and y < natural(x, z) for (x, y, z), n in escritos.items())
    if natural is not relevo:                         # corte feito pelo beard
        removido += sum(max(0, natural(x, z) - relevo(x, z)) for x in range(-24, 148) for z in range(-24, 132))
    return dict(parede_max=faces[-1] if faces else 0, parede_p99=faces[int(len(faces) * 0.99)] if faces else 0,
                faces_acima_de_2=sum(f > 2 for f in faces), terreno_removido=removido)


def pisos(escritos, teto):
    """Para cada coluna escrita, o topo do bloco sólido até a altura do piso da peça."""
    out = {}
    for (x, y, z), nome in escritos.items():
        limite = teto(x, z)
        if limite is not None and y <= limite and nome not in AR and nome != "minecraft:water" and not vegetacao(nome):
            out[x, z] = max(y, out.get((x, z), -999))
    return out


def enterrado(relevo, escritos, teto):
    """Quanto o terreno natural sobe contra o lado mais alto de um prédio, acima do piso dele."""
    return max((relevo(x, z) - 1 - y for (x, y, z), n in escritos.items()
                if y == teto(x, z) and n not in AR), default=0)


def portas_tapadas(escritos, v):
    """Portas escritas cujo primeiro passo, dos dois lados, não está livre."""
    tapadas = total = 0
    for (x, y, z), nome in escritos.items():
        if not nome.endswith("_door") or (x, y - 1, z) in escritos and escritos[x, y - 1, z] == nome:
            continue
        total += 1
        livres = sum((x + dx, y, z + dz) not in v and (x + dx, y + 1, z + dz) not in v
                     for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        tapadas += livres < 2
    return tapadas, total


PASSA = ("_door", "ladder", "sign", "banner", "torch", "carpet", ":rail", "button", "lever", "trapdoor", "water",
         "cobweb", "pressure_plate", "snow")


def acessos(v, relevo, area):
    """(portas, total, baús, total) a que um jogador chega andando desde a borda do terreno."""
    def passa(p):
        n = v.get(p)
        return n is None or vegetacao(n) and "leaves" not in n or any(k in n for k in PASSA)

    def fica(x, y, z):
        base = v.get((x, y - 1, z))
        return passa((x, y, z)) and passa((x, y + 1, z)) and (
            "ladder" in v.get((x, y, z), "") or "water" in v.get((x, y, z), "")
            or base is not None and not passa((x, y - 1, z)) and "fence" not in base and not base.endswith("_wall"))

    x1, z1, x2, z2 = area
    fila = [(x, relevo(x, z), z) for x in range(x1, x2) for z in range(z1, z2) if x in (x1, x2 - 1) or z in (z1, z2 - 1)]
    vistos = set(fila)
    while fila:
        x, y, z = fila.pop()
        passos = [(x + dx, y + dy, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) for dy in (1, 0, -1, -2, -3)
                  if dy < 1 or passa((x, y + 2, z))]
        passos += [(x, y + 1, z), (x, y - 1, z)] if "ladder" in v.get((x, y, z), "") + v.get((x, y - 1, z), "") else []
        for q in passos:
            if q not in vistos and x1 <= q[0] < x2 and z1 <= q[2] < z2 and fica(*q):
                vistos.add(q)
                fila.append(q)

    def perto(x, y, z):
        return any((x + dx, y + dy, z + dz) in vistos
                   for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) for dy in (-1, 0, 1))
    portas = [p for p, n in v.items() if n.endswith("_door") and v.get((p[0], p[1] - 1, p[2])) != n]
    baus = [p for p, n in v.items() if n.endswith(("chest", "barrel"))]
    return sum(perto(*p) for p in portas), len(portas), sum(perto(*p) for p in baus), len(baus)


# ---------------------------------------------------------------- desenho
CORES = [("water", (66, 142, 215)), ("asphalt", (58, 60, 64)), ("grass_block", (98, 138, 66)), ("coarse_dirt", (122, 92, 62)),
         ("dirt", (134, 96, 67)), ("gravel", (138, 132, 126)), ("mossy", (104, 122, 92)), ("cobblestone", (122, 122, 122)),
         ("andesite", (134, 136, 134)), ("moss", (94, 128, 60)), ("leaves", (64, 110, 50)), ("_log", (96, 72, 44)),
         ("white_concrete", (216, 218, 214)), ("light_gray", (160, 162, 158)), ("yellow", (226, 184, 62)),
         ("orange", (214, 112, 40)), ("red", (170, 66, 56)), ("blue", (60, 100, 172)), ("green", (74, 118, 70)),
         ("cyan", (36, 135, 142)), ("brick", (150, 92, 76)), ("glass", (170, 214, 226)), ("steel", (116, 126, 136)),
         ("sheetmetal", (126, 138, 146)), ("iron", (150, 156, 160)), ("pipe", (168, 128, 92)), ("scaffold", (150, 150, 140)),
         ("concrete", (146, 148, 146)), ("planks", (164, 128, 82)), ("stone", (116, 116, 118))]


def cor(nome, fator=1.0):
    nome = nome.split(":")[1]
    base = next((c for chave, c in CORES if chave in nome), (178, 170, 156))
    return tuple(max(0, min(255, int(c * fator))) for c in base)


def fonte(n):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    except OSError:
        return ImageFont.load_default()


def de_cima(v, area, s=4):
    im = Image.new("RGB", ((area[2] - area[0]) * s, (area[3] - area[1]) * s))
    d = ImageDraw.Draw(im)
    topo = {}
    for (x, y, z), nome in v.items():
        if area[0] <= x < area[2] and area[1] <= z < area[3] and (not vegetacao(nome)) and y > topo.get((x, z), (-999,))[0]:
            topo[x, z] = y, nome
    for (x, z), (y, nome) in topo.items():
        norte = topo.get((x, z - 1), (y,))[0]
        oeste = topo.get((x - 1, z), (y,))[0]
        luz = 1 + 0.10 * max(-3, min(3, (y - norte) + (y - oeste))) + (y - 70) * 0.006
        px, pz = (x - area[0]) * s, (z - area[1]) * s
        d.rectangle((px, pz, px + s - 1, pz + s - 1), fill=cor(nome, luz))
    return im


def de_lado(v, area, s=4, alto=BASE + 90):
    """Elevação vista do sul."""
    im = Image.new("RGB", ((area[2] - area[0]) * s, (alto - 52) * s), (172, 204, 232))
    d = ImageDraw.Draw(im)
    frente = {}
    for (x, y, z), nome in v.items():
        if area[0] <= x < area[2] and 52 <= y < alto and z > frente.get((x, y), (-999,))[0]:
            frente[x, y] = z, nome
    for (x, y), (z, nome) in frente.items():
        px, py = (x - area[0]) * s, (alto - 1 - y) * s
        d.rectangle((px, py, px + s - 1, py + s - 1), fill=cor(nome, 0.62 + 0.45 * (z - area[1]) / (area[3] - area[1])))
    return im


def isometrica(v, area, s=4, margem=0):
    largura, fundo = area[2] - area[0], area[3] - area[1]
    im = Image.new("RGB", ((largura + fundo) * s + 8 + 2 * margem, (largura + fundo) * s // 2 + 90 * s + 2 * margem), (172, 204, 232))
    d = ImageDraw.Draw(im)
    ox, oy = fundo * s + 4 + margem, 88 * s
    meia = s / 2
    visiveis = [(x + z + y, x, y, z, nome) for (x, y, z), nome in v.items()
                if area[0] <= x < area[2] and area[1] <= z < area[3] and y >= 58
                and ((x, y + 1, z) not in v or (x + 1, y, z) not in v or (x, y, z + 1) not in v)]
    for _, x, y, z, nome in sorted(visiveis):
        lx, lz, ly = x - area[0], z - area[1], y - 58
        px, py = ox + (lx - lz) * s, oy + (lx + lz) * meia - (ly - 12) * s
        if (x, y + 1, z) not in v:
            d.polygon([(px, py - s), (px + s, py - meia), (px, py), (px - s, py - meia)], fill=cor(nome, min(1.25, 1.0 + (y - 72) * 0.012)))
        if (x, y, z + 1) not in v:
            d.polygon([(px - s, py - meia), (px, py), (px, py + s), (px - s, py + meia)], fill=cor(nome, 0.72))
        if (x + 1, y, z) not in v:
            d.polygon([(px, py), (px + s, py - meia), (px + s, py + meia), (px, py + s)], fill=cor(nome, 0.55))
    return im


def painel(titulo, esquerda, direita, destino):
    w, h = esquerda.width, esquerda.height
    im = Image.new("RGB", (w * 2 + 36, h + 64), (16, 24, 34))
    d = ImageDraw.Draw(im)
    d.text((12, 8), titulo, font=fonte(20), fill=(238, 242, 246))
    d.text((12, 36), "ANTES", font=fonte(17), fill=(255, 128, 108))
    d.text((w + 24, 36), "DEPOIS", font=fonte(17), fill=(96, 220, 190))
    im.paste(esquerda, (12, 60))
    im.paste(direita, (w + 24, 60))
    im.save(destino)
    print(destino)


def previa_encosta(variante, saida):
    area = (-15, -18, 141, 129)
    escritos, caixas, alturas = montar(encosta, variante)
    v = mundo(encosta, escritos, area)
    destino = saida / f"usina-{variante}-encosta.png"
    desenho = isometrica(v, area, margem=44)
    d = ImageDraw.Draw(desenho)
    d.text((32, 24), f"Usina nuclear {variante.upper()}", font=fonte(25), fill=(25, 48, 68))
    d.text((32, 62), f"Encosta simulada  ·  {len(caixas)} peças  ·  {len(alturas)} cotas de piso",
           font=fonte(16), fill=(38, 67, 91))
    desenho.save(destino)
    print(destino, alturas, acessos(v, encosta, area))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--encosta", action="store_true", help="só A/B atuais em encosta sintética de cerca de 50 blocos")
    ap.add_argument("--antes", default="8592b8a")
    ap.add_argument("--saida", type=Path, default=ROOT.parents[1] / "project-ascension-temporario" / "imagens")
    args = ap.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    area = (-MARGEM, -MARGEM, 124 + MARGEM, 108 + MARGEM)
    if args.encosta:
        for variante in ("a", "b"):
            previa_encosta(variante, args.saida)
        return
    medidas = {}
    for rotulo, relevo in (("plano", plano), ("inclinado", inclinado)):
        velho, caixa, beard = antes(relevo, args.antes)
        novo, caixas, alturas = montar(relevo)
        mv = mundo(beard, velho, area)
        mn = mundo(relevo, novo, area)
        piso_velho = caixa[0][1] + 2
        # no depois, o piso de cada coluna é o da peça rígida que a contém; rua acompanha o chão
        rigidas = [c for c in caixas if c[4] - c[1] > 20]
        teto_novo = lambda x, z: next((c[1] + CHAO_PECA for c in rigidas if c[0] <= x <= c[3] and c[2] <= z <= c[5]), None)
        piso_novo = pisos(novo, teto_novo)
        medidas[rotulo] = dict(
            terreno_acima_do_piso_max=max(0, enterrado(relevo, novo, teto_novo)),
            pecas=len(caixas), alturas_do_piso=alturas,
            antes=bordas(relevo, beard, velho, pisos(velho, lambda x, z: piso_velho)),
            depois=bordas(relevo, relevo, novo, piso_novo),
            portas_com_menos_de_2_lados_livres_antes=portas_tapadas(velho, mv),
            portas_com_menos_de_2_lados_livres_depois=portas_tapadas(novo, mn),
            portas_e_baus_alcancaveis_antes=acessos(mv, beard, area),
            portas_e_baus_alcancaveis_depois=acessos(mn, relevo, area))
        for nome, desenho, legenda in (("cima", de_cima, "de cima"), ("lado", de_lado, "de lado"), ("3d", isometrica, "em 3D")):
            painel(f"Usina nuclear A, terreno {rotulo}, vista {legenda} (simulação)",
                   desenho(mv, area), desenho(mn, area), args.saida / f"usina_{rotulo}_{nome}.png")
    (args.saida / "usina_medidas.json").write_text(json.dumps(medidas, indent=1), encoding="utf-8")
    print(json.dumps(medidas))


if __name__ == "__main__":
    main()
