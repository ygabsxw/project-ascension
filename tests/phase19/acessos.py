"""Regressão local dos acessos de c0c4fc6, parte A. Não requer jogo, só numpy."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import previa_acesso as p


def conferir(slug, variante, esperado, queda=0, bloquear=None):
    _, ps, _ = p.montar(slug, variante, p.plano)
    (_, (w, _, d), _, _), = ps

    def relevo(x, z):
        return p.BASE_H if 0 <= x < w and 0 <= z < d else p.BASE_H - queda

    estrutura, pecas, chao = p.montar(slug, variante, relevo)
    area = (-p.MARGEM, -p.MARGEM, w + p.MARGEM, d + p.MARGEM)
    m, origem, hs = p.terreno(estrutura, pecas, chao, relevo, area, .05)
    mundo, alvos = p.mundo(m, origem, pecas)
    if bloquear:
        for x, z in bloquear:
            for y in range(p.BASE_H + 1, p.BASE_H + 14):
                mundo[x, y, z] = "minecraft:stone"
    ok, total = p.alcancados(alvos, p.andar(mundo, area, hs))
    print(slug, variante, queda, bloquear, sum(ok.values()), "/", sum(total.values()), flush=True)
    assert ok == total and sum(total.values()) == esperado, (slug, variante, ok, total)
    p.peca.cache_clear()


if __name__ == "__main__":
    for i, n in enumerate((4, 5, 5)):
        for altura in (0, 16, 40):
            conferir("p19_small_prospect_mine", i, n, queda=altura)
    for obstaculo in ([(17, 43), (18, 43)], [(7, 23), (7, 24)]):
        conferir("p19_space_mercury_crawler", 0, 11, bloquear=obstaculo)
    for nome, totais in (("automotive_factory", (74, 132)), ("mars_biosphere", (33, 34)),
                         ("mars_colony_outpost", (39,)), ("p19_terra_alpine_village", (51, 50)),
                         ("rail_depot", (54,))):
        for indice, esperado in enumerate(totais):
            conferir(nome, indice, esperado)
