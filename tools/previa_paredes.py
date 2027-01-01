"""Compara paredes fora das peças, com o mesmo terreno sintético nas duas revisões.

    python tools/previa_paredes.py 7b7886a d86262d
    python tools/previa_paredes.py 7b7886a HEAD p19_small_prospect_mine
"""
import argparse

import numpy as np

from assentar import CORTES
from previa_acesso import elementos, montar, peca, plano, contribuicao


def caixas(slug, variante, rev):
    spec, ps, chao = montar(slug, variante, plano, rev)
    geo = [(x, z, t[0], t[2], rigida) for (x, _, z), t, rigida, _ in ps]
    peca.cache_clear()
    return geo, chao, spec["terrain_adaptation"]


def amostras(geo):
    # Não há contribuição do beard fora do raio 12. Guardamos também a faixa de controle.
    xs = np.arange(min(a for a, *_ in geo) - 18, max(a + w for a, _, w, _, _ in geo) + 18)
    zs = np.arange(min(z for _, z, *_ in geo) - 18, max(z + d for _, z, _, d, _ in geo) + 18)
    x, z = np.meshgrid(xs, zs, indexing="ij")
    dist = np.full_like(x, 999)
    for ox, oz, w, d, _ in geo:
        dist = np.minimum(dist, np.maximum.reduce([ox - x, x - ox - w + 1, oz - z, z - oz - d + 1]))
    # Pares de colunas externas como em Integracao.java, LONGE = 16.
    pares = []
    for eixo in (0, 1):
        sel = (dist > 0) & (dist <= 16) & (np.roll(dist, -1, axis=eixo) > 0)
        pares.append((eixo, sel))
    _, _, w, d, _ = geo[0]
    a, b = x - (w - 1) // 2, z - (d - 1) // 2
    relevos = [0 * x, 0.12 * a, -0.12 * a, 0.12 * b, -0.12 * b,
               .65 * a, -.65 * a, .65 * b, -.65 * b,
               8 * np.sin(a / 7) * np.cos(b / 8), -0.8 * np.hypot(a, b)]
    return x, z, pares, [plano(0, 0) + np.rint(r).astype(int) for r in relevos]


def medir(caso, grade, livres=None):
    geo, chao, modo = caso
    x, z, pares, relevos = grade
    # Só estas 24 camadas mudam. Fora delas, a altura continua sendo a natural.
    j = np.arange(-12, 12)
    faixa = np.zeros((*x.shape, len(j)))
    if modo == "beard_thin":
        for ox, oz, w, d, rigida in geo:
            if rigida:
                dx = np.maximum(0, np.maximum(ox - x, x - ox - w + 1))
                dz = np.maximum(0, np.maximum(oz - z, z - oz - d + 1))
                faixa += contribuicao(dx[..., None], dz[..., None], j)
    else:
        assert modo == "none", modo
    for natural in relevos:
        densidade = (natural[..., None] - .5 - (chao + j)) * .05
        solido = np.where(densidade > 0, densidade, densidade / 4) + faixa > 0
        topo = chao + 12 - np.argmax(solido[..., ::-1], axis=2)
        topo = np.where(solido.any(axis=2), topo, np.minimum(natural, chao - 12))
        topo = np.where(natural > chao + 12, natural, topo)
        degraus = []
        for eixo, sel in pares:
            def diferenca(h):
                return np.abs(h - np.roll(h, -1, axis=eixo))[sel]
            degraus.append(diferenca(topo) - diferenca(natural))
        novos = np.concatenate(degraus)
        resultado = int(novos.max(initial=0)), int(np.count_nonzero(novos >= 3))
        if livres is not None:
            resultado += (int(np.count_nonzero((topo != natural) & livres)),)
        yield resultado


def comparar(slug, antes, depois):
    pool = "ascension:" + slug
    assert elementos(pool, antes) == elementos(pool, depois)
    # O beard não representa as alterações tardias do listener.
    from f19.patamares import ALVOS
    if slug in ALVOS and any(caixas(slug, 0, rev)[2] == "none" for rev in (antes, depois)):
        raise SystemExit(f"{slug}: use tests/phase19/patamares.py para incluir o ajuste pós-geração")
    resultados = []
    for v in range(len(elementos(pool, antes))):
        a, b = (caixas(slug, v, rev) for rev in (antes, depois))
        assert a[0] == b[0], (slug, "implantação diferente")
        grade = amostras(a[0])
        resultados.extend(zip(medir(a, grade), medir(b, grade)))
    print(slug, len(resultados), *(max(r[i][0] for r in resultados) for i in range(2)),
          *(sum(r[i][1] for r in resultados) for i in range(2)),
          sum(b[0] > a[0] for a, b in resultados), sum(b[1] > a[1] for a, b in resultados), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("antes")
    ap.add_argument("depois")
    ap.add_argument("slugs", nargs="*")
    args = ap.parse_args()
    print("estrutura pares max_antes max_depois arestas_antes arestas_depois pior_max pior_arestas")
    for s in args.slugs or sorted(CORTES):
        comparar(s, args.antes, args.depois)
