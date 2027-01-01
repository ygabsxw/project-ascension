#!/usr/bin/env python3
"""Chegada a pé: monta os NBT sobre um relevo sintético com o beard_thin do jogo 1.21.1.

O ajuste de terreno segue o Beardifier (contribuição, kernel e nível do chão em minY + 1 da peça
inicial). O relevo é sintético e a densidade é linear por partes perto da superfície: não substitui o
teste em servidor. Precisa de numpy; as prévias, também de Pillow.

    python tools/previa_acesso.py SLUG... [--antes REV] [--densidade 0.05] [--json ARQUIVO]
    python tools/previa_acesso.py SLUG... --antes REV --previa PASTA [--relevo plano|inclinado|acidentado]
"""
import argparse
import gzip
import json
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

from nbt_lib import _Reader
from structures_p12.terreno import ruido, vegetacao

ROOT = Path(__file__).resolve().parents[1]
DATA = "pack/kubejs/data/ascension"
AR = ("minecraft:air", "minecraft:cave_air")
MARGEM = 24
BASE_H = 70
DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
OPOSTO = {"north": "south", "south": "north", "east": "west", "west": "east"}


# ---------------------------------------------------------------- relevo (altura = primeira célula livre)
def plano(x, z):
    return BASE_H


def rampa(dx, dz):
    def f(x, z):
        return BASE_H + round((x - 40) * dx + (z - 40) * dz + ruido(x, z, "rampa", 16) * 2 - 1)
    return f


def morros(semente):
    def f(x, z):
        return BASE_H + round(ruido(x, z, semente, 24) * 10 - 5 + ruido(x, z, semente + "f", 8) * 3 - 1.5)
    return f


RELEVOS = {
    "plano": [plano],
    "inclinado": [rampa(.12, 0), rampa(-.12, 0), rampa(0, .12), rampa(0, -.12)],
    "acidentado": [morros("a"), morros("b"), morros("c"), morros("d")],
}


# ---------------------------------------------------------------- arquivos
def _bytes(caminho, rev):
    if rev:
        return subprocess.check_output(["git", "show", f"{rev}:{caminho}"], cwd=ROOT)
    return (ROOT / caminho).read_bytes()


@lru_cache(maxsize=None)
def _json(caminho, rev):
    return json.loads(_bytes(caminho, rev))


@lru_cache(maxsize=None)
def peca(local, rev):
    dados = _bytes(f"{DATA}/structure/{local.split(':')[1]}.nbt", rev)
    r = _Reader(gzip.decompress(dados))
    tipo = r.read(1)[0]
    r.read_str()
    n = r.read_payload(tipo)
    paleta = [(p["Name"], p.get("Properties", {})) for p in n["palette"]]
    return n["size"], [(tuple(b["pos"]), paleta[b["state"]], b.get("nbt")) for b in n["blocks"]]


def elementos(pool, rev):
    return [e["element"] for e in _json(f"{DATA}/worldgen/template_pool/{pool.split(':')[1]}.json", rev)["elements"]]


def montar(slug, variante, relevo, rev=None):
    """Peças colocadas como no jogo: [(origem, tamanho, rígida, blocos)] e a altura do chão do beard."""
    estrutura = _json(f"{DATA}/worldgen/structure/{slug}.json", rev)
    inicio = elementos(estrutura["start_pool"], rev)[variante]["location"]
    tam, blocos = peca(inicio, rev)
    y0 = relevo((tam[0] - 1) // 2, (tam[2] - 1) // 2) + estrutura["start_height"]["absolute"] - 1
    pecas = [((0, y0, 0), tam, True, blocos)]
    caixas = [(0, y0, 0, tam[0] - 1, y0 + tam[1] - 1, tam[2] - 1)]
    fila = [(pecas[0], 0)]
    while fila:
        ((ox, oy, oz), _, rigida, blocos), nivel = fila.pop(0)
        for (x, y, z), (nome, props), nbt in blocos:
            if nome != "minecraft:jigsaw" or str(nbt["pool"]) == "minecraft:empty" or nivel >= estrutura["size"]:
                continue
            frente = props["orientation"].split("_")[0]
            if frente not in DIRS:
                continue
            dx, dz = DIRS[frente]
            elemento = elementos(str(nbt["pool"]), rev)[0]
            filho_rigido = elemento.get("projection") != "terrain_matching"
            tf, filhos = peca(elemento["location"], rev)
            alvo = [p for p, (n, pr), t in filhos if n == "minecraft:jigsaw" and str(t["name"]) == str(nbt["target"])
                    and pr["orientation"].split("_")[0] == OPOSTO[frente]]
            if not alvo:
                continue
            cx, cy, cz = alvo[0]
            mx, mz = ox + x, oz + z
            altura = oy + y - cy if rigida and filho_rigido else relevo(mx, mz) - cy
            origem = (mx + dx - cx, altura, mz + dz - cz)
            caixa = (*origem, origem[0] + tf[0] - 1, origem[1] + tf[1] - 1, origem[2] + tf[2] - 1)
            if any(all(caixa[i] <= c[i + 3] and c[i] <= caixa[i + 3] for i in range(3)) for c in caixas):
                continue
            caixas.append(caixa)
            nova = (origem, tf, filho_rigido, filhos)
            pecas.append(nova)
            fila.append((nova, nivel + 1))
    return estrutura, pecas, y0 + 1


# ---------------------------------------------------------------- terreno com beard_thin
def _inv_sqrt(v):
    return 1.0 / np.sqrt(v)


def contribuicao(dx, dz, j):
    """Densidade adicionada pelo beard_thin a uma coluna, relativa ao piso."""
    d0 = j + 0.5
    quad = dx * dx + d0 * d0 + dz * dz
    valor = -d0 * _inv_sqrt(quad / 2) / 2 * np.exp(-quad / 16.0)
    dentro = (dx < 12) & (dz < 12) & (j >= -12) & (j < 12)
    return np.where(dentro, valor * 0.8, 0)


def terreno(estrutura, pecas, chao, relevo, area, densidade):
    """Máscara sólida [x, y, z] do relevo somado ao beard_thin das peças rígidas."""
    x1, z1, x2, z2 = area
    hs = np.array([[relevo(x, z) for z in range(z1, z2)] for x in range(x1, x2)])
    y1, y2 = min(int(hs.min()), chao) - 16, max(int(hs.max()), chao) + 40
    xs, ys, zs = np.arange(x1, x2), np.arange(y1, y2), np.arange(z1, z2)
    # sloped_cheese do Overworld: abaixo da superfície a densidade cresce 4 vezes mais rápido que
    # decresce acima (quarter_negative), depois de * 0.64 e squeeze.
    d = (hs[:, None, :] - 0.5 - ys[None, :, None]) * densidade
    d = np.where(d > 0, d, d / 4)
    if estrutura.get("terrain_adaptation") == "beard_thin":
        for (ox, _, oz), tam, rigida, _ in pecas:
            if not rigida:
                continue
            dx = np.maximum(0, np.maximum(ox - xs, xs - (ox + tam[0] - 1)))[:, None, None]
            dz = np.maximum(0, np.maximum(oz - zs, zs - (oz + tam[2] - 1)))[None, None, :]
            j = (ys - chao)[None, :, None]
            d = d + contribuicao(dx, dz, j)
    return d > 0, (x1, y1, z1), hs


# ---------------------------------------------------------------- mundo
def mundo(solido, origem, pecas):
    """{(x, y, z): nome}. O terreno vem primeiro; ar do molde apaga e structure_void preserva."""
    x1, y1, z1 = origem
    v = {}
    topo = solido.shape[1] - 1 - np.argmax(solido[:, ::-1, :], axis=1)
    for i in range(solido.shape[0]):
        for k in range(solido.shape[2]):
            for j in np.flatnonzero(solido[i, :, k]):
                t = topo[i, k]
                v[x1 + i, y1 + int(j), z1 + k] = ("minecraft:grass_block" if j == t else
                                                  "minecraft:dirt" if j > t - 4 else "minecraft:stone")
    alvos = []
    for (ox, oy, oz), _, _, blocos in pecas:
        for (x, y, z), (nome, props), nbt in blocos:
            p = (ox + x, oy + y, oz + z)
            if nome == "minecraft:jigsaw":
                nome = str(nbt["final_state"]).split("[")[0]
            if nome == "minecraft:structure_void":
                continue
            if nome in AR:
                v.pop(p, None)
                continue
            v[p] = nome
            # Integracao.java conta também os rolos de garagem sem propriedade half.
            if nome.endswith("_door") and props.get("half") != "upper":
                alvos.append(("portas", p))
            elif nome.endswith("chest"):
                alvos.append(("baus", p))
            elif nome.endswith("barrel"):
                alvos.append(("barris", p))
    return v, alvos


PASSA = ("_door", "fence_gate", "ladder", "sign", "banner", "torch", "carpet", "button", "lever", "trapdoor",
         "water", "cobweb", "pressure_plate", "scaffolding_standard")


@lru_cache(maxsize=None)
def _passa(nome):
    if nome == "minecraft:snow" or nome.endswith(":rail") or nome.endswith("_rail"):
        return True
    if vegetacao(nome) and "leaves" not in nome:
        return True
    return any(k in nome for k in PASSA[:-1])


def andar(v, area, hs, degrau=1):
    """Células alcançadas a pé a partir da borda da área, subindo no máximo `degrau` por passo."""
    x1, z1, x2, z2 = area

    def passa(p):
        n = v.get(p)
        return n is None or _passa(n)

    def fica(x, y, z):
        if not (passa((x, y, z)) and passa((x, y + 1, z))):
            return False
        aqui = v.get((x, y, z), "")
        if "ladder" in aqui or "water" in aqui:
            return True
        base = v.get((x, y - 1, z))
        return base is not None and not _passa(base) and not base.endswith(("_fence", "_wall"))

    fila = []
    for x in range(x1, x2):
        for z in range(z1, z2):
            if x in (x1, x2 - 1) or z in (z1, z2 - 1):
                y = int(hs[x - x1, z - z1])
                while (x, y, z) in v and not _passa(v[x, y, z]):
                    y += 1
                fila.append((x, y, z))
    vistos = set(fila)
    while fila:
        x, y, z = fila.pop()
        passos = []
        for dx, dz in DIRS.values():
            for dy in (*range(1, degrau + 1), 0, -1, -2, -3):
                if dy >= 1 and not all(passa((x, y + 1 + i, z)) for i in range(1, dy + 1)):
                    continue
                passos.append((x + dx, y + dy, z + dz))
        if "ladder" in v.get((x, y, z), "") + v.get((x, y - 1, z), ""):
            passos += [(x, y + 1, z), (x, y - 1, z)]
        for q in passos:
            if q not in vistos and x1 <= q[0] < x2 and z1 <= q[2] < z2 and fica(*q):
                vistos.add(q)
                fila.append(q)
    return vistos


def alcancados(alvos, vistos):
    total, ok = {}, {}
    for tipo, (x, y, z) in alvos:
        total[tipo] = total.get(tipo, 0) + 1
        perto = any((x + dx, y + dy, z + dz) in vistos
                    for dx, dz in ((0, 0), *DIRS.values()) for dy in (-1, 0, 1))
        ok[tipo] = ok.get(tipo, 0) + perto
    return ok, total


def medir(slug, variante, relevo, rev=None, densidade=0.05, degraus=(1,)):
    estrutura, pecas, chao = montar(slug, variante, relevo, rev)
    xs = [c for (ox, _, _), t, _, _ in pecas for c in (ox, ox + t[0])]
    zs = [c for (_, _, oz), t, _, _ in pecas for c in (oz, oz + t[2])]
    area = (min(xs) - MARGEM, min(zs) - MARGEM, max(xs) + MARGEM, max(zs) + MARGEM)
    solido, origem, hs = terreno(estrutura, pecas, chao, relevo, area, densidade)
    v, alvos = mundo(solido, origem, pecas)
    res = {}
    for n in degraus:
        ok, total = alcancados(alvos, andar(v, area, hs, n))
        res[n] = (sum(ok.values()), sum(total.values()))
    return res, v, area


def resumo(slug, rev=None, densidade=0.05, degraus=(1,), relevos=RELEVOS):
    """{relevo: (alvos a pé no pior caso, total, menor degrau que abre tudo em todos os casos)}."""
    estrutura = _json(f"{DATA}/worldgen/structure/{slug}.json", rev)
    variantes = range(len(elementos(estrutura["start_pool"], rev)))
    out = {}
    for nome, lista in relevos.items():
        pior, total_pior, degrau = 1.0, "", 0
        for variante in variantes:
            for relevo in lista:
                res, _, _ = medir(slug, variante, relevo, rev, densidade, (1,))
                ok, total = res[1]
                if total and ok / total <= pior:
                    pior, total_pior = ok / total, f"{ok}/{total}"
                n = 1
                while ok < total and n < 6:
                    n += 1
                    ok = medir(slug, variante, relevo, rev, densidade, (n,))[0][n][0]
                degrau = max(degrau, n if ok == total else 99)
        out[nome] = (total_pior, degrau)
    return out


def previa(slug, rev, relevo, rotulo, destino):
    """Antes e depois lado a lado, em 3D, com quantos alvos se alcançam a pé."""
    from previa_terreno import fonte, isometrica, painel
    from PIL import ImageDraw
    lados = []
    for revisao in (rev, None):
        res, v, area = medir(slug, 0, relevo, revisao, degraus=(1,))
        im = isometrica(v, area, s=4)
        ImageDraw.Draw(im).text((10, 8), "a pé: %d de %d" % res[1], font=fonte(18), fill=(20, 40, 60))
        lados.append(im)
    painel(f"{slug}, {rotulo} (simulação, degrau máximo 1)", *lados, destino)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--antes", help="revisão git para comparar")
    ap.add_argument("--densidade", type=float, default=0.05)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--previa", type=Path, help="pasta das imagens antes e depois (exige --antes)")
    ap.add_argument("--relevo", choices=RELEVOS, default="plano", help="relevo usado na prévia")
    args = ap.parse_args()
    if args.previa:
        args.previa.mkdir(parents=True, exist_ok=True)
        for slug in args.slugs:
            previa(slug, args.antes, RELEVOS[args.relevo][0], f"terreno {args.relevo}", args.previa / f"{slug}.png")
        return
    todos = {}
    for slug in args.slugs:
        linha = {}
        for rotulo, rev in ([("antes", args.antes)] if args.antes else []) + [("depois", None)]:
            linha[rotulo] = resumo(slug, rev, args.densidade)
            texto = "  ".join(f"{r}: {a} (degrau {d if d < 99 else '>6'})" for r, (a, d) in linha[rotulo].items())
            print(f"{slug:34s} {rotulo:6s} {texto}", flush=True)
        todos[slug] = linha
    if args.json:
        args.json.write_text(json.dumps(todos, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
