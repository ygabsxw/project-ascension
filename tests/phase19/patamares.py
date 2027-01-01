"""Compara o máximo externo em cada par variante/relevo. Python + numpy, Node e histórico Git."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import previa_acesso as p
import previa_paredes as m
from f19.patamares import ALVOS, retangulos
from structures_p12.jigsaw_preview import assemble


def simular(geo, colunas, grade, centro):
    x, z, pares, ys = grade
    a, b, w, d, _ = geo[0]
    # O jogo põe ascension:centro no canto do chunk. O perfil depende da divisa.
    dx, dz = centro
    dados = dict(script=str(ROOT / "pack/kubejs/server_scripts/09_ascension_patamares.js"),
                 x0=int(x.min())-dx, z0=int(z.min())-dz, sx=x.shape[0], sz=x.shape[1],
                 cx=a+(w-1)//2-dx, cz=b+(d-1)//2-dz,
                 boxes=retangulos({(u-dx, v-dz) for u, v in colunas}), terrenos=[(y-70).flatten().tolist() for y in ys])
    saida = json.loads(subprocess.check_output(["node", str(Path(__file__).with_suffix(".js"))],
                                             input=json.dumps(dados).encode()))
    return [(alt, [(u+dx, v+dz, l, r) for u, v, l, r in esc]) for alt, esc in saida]


def montar(slug, variante):
    if variante == "ilha21":
        t = assemble("ascension:" + slug, 1)
        assert len(t["boxes"]) == 21
        centro = t["centro"]
        geo = [(x, z, u-x+1, v-z+1, True) for x, y, z, u, _, v in t["boxes"]]
        x0, y0, z0 = [min(b[k] for b in t["boxes"]) for k in range(3)]
        blocos = {(x+x0, y+y0, z+z0): b for (x, y, z), b in t["blocks"].items()}
    else:
        _, ps, _ = p.montar(slug, variante, p.plano)
        geo = [(x, z, t[0], t[2], r) for (x, _, z), t, r, _ in ps]
        centro, = [(x, z) for (x, y, z), _, tag in ps[0][3] if tag and tag.get("name") == "ascension:centro"]
        blocos = {}
        for (a, b, c), _, _, bs in ps:
            for (x, y, z), (n, pr), tag in bs:
                if n == "minecraft:jigsaw":
                    n = tag["final_state"].split("[")[0]
                blocos[x+a, y+b-69, z+c] = n, pr
    return geo, blocos, centro


def medir(slug, variante):
    geo, blocos, centro = montar(slug, variante)
    colunas = {(x, z) for x, y, z in blocos}
    grade = m.amostras(geo)
    x, z, pares, ys = grade
    area = (int(x.min()), int(z.min()), int(x.max()+1), int(z.max()+1))
    base = {pos: n for pos, (n, pr) in blocos.items() if n not in p.AR}
    # Integracao.java exclui só a metade "upper". Os rolos da garagem têm
    # part=top e nenhum half, mas também precisam de uma posição de acesso.
    ts = [(n, q) for q, (n, pr) in blocos.items()
          if (n.endswith("_door") and pr.get("half") != "upper") or n.endswith(("chest", "barrel"))]
    antes = p._json(f"{p.DATA}/worldgen/structure/{slug}.json", "7b7886a")
    livres = np.ones(x.shape, dtype=bool)
    for u, w in colunas:
        livres[u-area[0], w-area[1]] = False
    old = m.medir((geo, 70+antes["start_height"]["absolute"], antes["terrain_adaptation"]), grade, livres)
    atual = m.medir((geo, 70, "beard_thin"), grade, livres)
    for i, ((a, ac, aa), (b, bc, ab), natural, (alt, esc)) in enumerate(zip(old, atual, ys, simular(geo, colunas, grade, centro), strict=True)):
        final = np.array(alt).reshape(x.shape)
        novos = np.concatenate([(np.abs(final-np.roll(final, -1, axis=k))
                                 - np.abs(natural-np.roll(natural, -1, axis=k)))[sel] for k, sel in pares])
        v = base.copy()
        for (j, k), h in np.ndenumerate(final):
            u, w = j+area[0], k+area[1]
            if (u, w) not in colunas:
                v[u, int(h), w] = "minecraft:grass_block"
        for u, w, l, r in esc:
            for yy in range(l+1, r+1):
                v[u, yy, w] = "minecraft:ladder"
        ok, total = p.alcancados(ts, p.andar(v, area, final+1))
        delta = np.abs(final-(natural-70))
        yield (i, a, b, int(novos.max(initial=0)), ac, bc, int((novos >= 3).sum()),
               sum(ok.values()), sum(total.values()), len(colunas), int((delta > 0).sum()), int(delta.sum()), aa, ab)


if __name__ == "__main__":
    # A única pilha movida mantém todos os estados e tags, inclusive o loot.
    molde = "ascension:abandoned_data_center_a"
    tam, original = p.peca(molde, "c1e8ef2")
    novo_tam, novo = p.peca(molde, None)
    assert tam == novo_tam
    assert sorted(q for q, _, _ in original) == sorted(q for q, _, _ in novo)
    assert [(e, t) for _, e, t in original] == [(e, t) for _, e, t in novo]
    falhas = []
    print("local variante relevo main acesso novo arestas_main arestas_acesso arestas_novo ok total planta entorno blocos entorno_main entorno_acesso")
    for slug in sys.argv[1:] or ALVOS:
        caminho = f"{p.DATA}/worldgen/structure/{slug}.json"
        anterior = p._json(caminho, "c1e8ef2")
        assert anterior["terrain_adaptation"] == "beard_thin"
        assert p._json(caminho, None) == dict(anterior, terrain_adaptation="none")
        variantes = list(range(len(p.elementos("ascension:"+slug, None))))
        if slug == "genesis_island_complex":
            variantes.append("ilha21")
        for variante in variantes:
            for linha in medir(slug, variante):
                print(slug, variante, *linha, flush=True)
                if linha[3] > linha[1] or linha[7] < linha[8]:
                    falhas.append((slug, variante, linha))
            p.peca.cache_clear()
    assert not falhas, falhas
