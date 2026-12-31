"""Prévia do plano de cidades: o hospital como centro de um bairro, com peças reais da cidade.

O traçado é montado à mão sobre chão plano. Serve para aprovar a ideia: não há encaixes novos,
geração no jogo nem adaptação ao relevo.

    python tools/previa_cidade.py [--saida PASTA]
"""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from previa_terreno import ROOT, de_cima, fonte, isometrica, mundo, peca

N, L, S, O = 0, 1, 2, 3      # quartos de volta no sentido horário
CHAO = 70
# (peça, x, z, giro). Ruas: giro pela direção em que seguem. Lotes: a porta vira para a rua.
RUAS = [
    ("city_st_mx_a", 80, 84, N), ("city_x_st", 80, 109, N), ("city_st_res_a", 80, 122, N),
    ("city_st_res_b", 80, 139, N), ("city_term_culdesac", 80, 156, N),
    ("city_st_mx_a", 55, 109, L), ("city_st_res_a", 38, 109, L), ("city_term_pocket", 27, 109, L),
    ("city_st_mx_a", 93, 109, O), ("city_x_st", 118, 109, N), ("city_st_res_b", 131, 109, O),
    ("city_term_culdesac", 148, 109, O),
    ("city_st_mx_a", 118, 84, N), ("city_st_res_a", 118, 67, N), ("city_term_pocket", 118, 56, S),
]
LOTES = [
    ("city_mx_shops_a", 57, 84, O), ("city_mx_parking", 93, 84, L),
    ("city_res_town_a", 61, 122, O), ("city_res_house_a", 61, 139, O),
    ("city_res_house_b", 99 - 6, 122, L), ("city_res_playground", 93, 139, L),
    ("city_res_house_a", 38, 90, N), ("city_res_house_b", 38, 122, S),
    ("city_res_apt_a", 131, 90, N), ("city_res_town_b", 131, 122, S),
    ("city_mx_police", 131, 59, L),
]
NUCLEO = ("abandoned_hospital_a", 56, 30, N)
ROTULOS = [(86, 27, "HOSPITAL (mesma construção, mesmo ID e missão)"), (46, 84, "casas"),
           (86, 172, "rua residencial com retorno"), (135, 47, "delegacia"), (34, 103, "fim de rua")]


def girar(tam, blocos, giro):
    sx, sy, sz = tam
    for _ in range(giro):
        blocos = [((sz - 1 - z, y, x), estado, nbt) for (x, y, z), estado, nbt in blocos]
        sx, sz = sz, sx
    return (sx, sy, sz), blocos


def montar():
    escritos, caixas = {}, []
    for nome, x0, z0, giro in [NUCLEO, *RUAS, *LOTES]:
        tam, blocos = girar(*peca(f"ascension:{nome}"), giro)
        caixa = (x0, z0, x0 + tam[0] - 1, z0 + tam[2] - 1)
        for outro, c in caixas:
            if caixa[0] <= c[2] and c[0] <= caixa[2] and caixa[1] <= c[3] and c[1] <= caixa[3]:
                raise ValueError(f"{nome} em {x0},{z0} cruza {outro}")
        caixas.append((nome, caixa))
        for (x, y, z), (bloco, _), extra in blocos:
            if bloco == "minecraft:jigsaw":
                bloco = extra["final_state"].split("[")[0]
                if bloco == "minecraft:structure_void":
                    continue
            escritos[x0 + x, CHAO - 1 + y, z0 + z] = bloco
    return escritos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=Path, default=ROOT.parents[1] / "project-ascension-temporario" / "imagens")
    args = ap.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    area = (14, 16, 174, 184)
    v = mundo(lambda x, z: CHAO, montar(), area)
    cima, tres = de_cima(v, area, 5), isometrica(v, area, 3)
    tres = tres.crop(ImageChops.difference(tres, Image.new("RGB", tres.size, tres.getpixel((0, 0)))).getbbox())  # tira o céu
    d = ImageDraw.Draw(cima)
    for x, z, texto in ROTULOS:
        px, pz = (x - area[0]) * 5, (z - area[1]) * 5
        largura = d.textlength(texto, font=fonte(15))
        px = max(4, min(cima.width - largura - 4, px - largura / 2))
        d.rectangle((px - 4, pz - 2, px + largura + 4, pz + 19), fill=(16, 24, 34))
        d.text((px, pz), texto, font=fonte(15), fill=(255, 214, 110))
    im = Image.new("RGB", (cima.width + tres.width + 36, max(cima.height, tres.height) + 64), (16, 24, 34))
    d = ImageDraw.Draw(im)
    d.text((12, 8), "Protótipo de traçado: bairro do hospital", font=fonte(22), fill=(238, 242, 246))
    d.text((12, 36), "Peças reais, montadas à mão em chão plano. Não é geração do jogo nem mostra o relevo.",
           font=fonte(16), fill=(255, 128, 108))
    im.paste(cima, (12, 60))
    im.paste(tres, (cima.width + 24, 60))
    destino = args.saida / "cidade_hospital_prototipo.png"
    im.save(destino)
    print(destino)


if __name__ == "__main__":
    main()
