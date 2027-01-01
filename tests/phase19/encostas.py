"""Controle do piloto de encostas. O filtro só recebe alturas anteriores às features."""
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import previa_acesso as p
import previa_paredes as m
from f19.spacing import SONDAS, QUEDA
from structures_p12.jigsaw_preview import assemble


def regras(slug):
    caminho = f"{p.DATA}/lithostitched/worldgen_modifier/{slug}.json"
    def condicoes(rev):
        return p._json(caminho, rev)["spawn_condition"]["conditions"]
    antigas, novas = condicoes("c1e8ef2"), condicoes(None)
    assert novas[:len(antigas)] == antigas
    extras = novas[len(antigas):]
    assert len(extras) == len(set(SONDAS[slug]))
    for regra, (x, z) in zip(extras, SONDAS[slug], strict=True):
        assert regra["type"] == "lithostitched:offset" and regra["offset"] == [x, 0, z]
        assert (-z, x) in SONDAS[slug]
        c = regra["condition"]
        assert c["type"] == "lithostitched:height_filter" and c["range_type"] == "heightmap_relative"
        assert c["heightmap"] == "OCEAN_FLOOR_WG"
        assert c["permitted_range"] == {"min_inclusive": -16, "max_inclusive": QUEDA[slug]}
    return extras


def aceita(sondas, altura, y=70):
    for s in sondas:
        x, _, z = s["offset"]
        r = s["condition"]["permitted_range"]
        if not r["min_inclusive"] <= y-altura(x, z) <= r["max_inclusive"]:
            return False
    return True


def bordas(slug, sondas):
    # Um único ponto ruim deve impedir o início, nunca produzir meia intervenção.
    for ponto in SONDAS[slug]:
        for d, ok in ((-17, False), (-16, True), (QUEDA[slug], True), (QUEDA[slug]+1, False)):
            assert aceita(sondas, lambda x, z: 70-d if (x,z) == ponto else 70) == ok
    # Cavidades aproximadas dos dois mapas de 472b3d5, em coordenadas relativas.
    a, b = (-43, -23) if slug == "genesis_island_complex" else (-19, -35)
    assert not aceita(sondas, lambda x,z: 30 if abs(x-a)<=4 and abs(z-b)<=4 else 70)
    # Controle negativo. Uma cavidade estreita entre sondas ainda passa.
    assert aceita(sondas, lambda x,z: 30 if (x,z) == (7,7) else 70)


def comparar(slug, v, sondas):
    if v == "ilha21":
        caixas = assemble("ascension:"+slug, 1)["boxes"]
        assert len(caixas) == 21
        geo = [(x,z,u-x+1,w-z+1,True) for x,y,z,u,_,w in caixas]
    else:
        geo = m.caixas(slug, v, None)[0]
        assert geo == m.caixas(slug, v, "7b7886a")[0]
    grade = m.amostras(geo)
    xs, zs = np.array(SONDAS[slug]).T
    terreno = m.perfis(xs, zs)
    def medir(rev):
        spec = p._json(f"{p.DATA}/worldgen/structure/{slug}.json", rev)
        return m.medir((geo, 70+spec["start_height"]["absolute"], spec["terrain_adaptation"]), grade)
    pares = []
    for i, (hs, a, b) in enumerate(zip(terreno, medir("7b7886a"), medir(None), strict=True)):
        get = dict(zip(SONDAS[slug], hs))
        if aceita(sondas, lambda x,z: get[x,z]):
            pares.append((i, a[0], b[0]))
            assert b[0] <= a[0], (slug, v, pares)
    assert pares and len(pares) < len(terreno)
    print(slug, v, "aceitos (perfil, máximo anterior, atual)", pares, flush=True)
    if v != "ilha21":
        # O montador de percurso usa o primeiro encaixe compatível por ala.
        x, z = grade[:2]
        cx, cz = (geo[0][2]-1)//2, (geo[0][3]-1)//2
        x0, z0 = int(x.min())-p.MARGEM, int(z.min())-p.MARGEM
        xx, zz = np.mgrid[x0:x.max()+p.MARGEM, z0:z.max()+p.MARGEM]
        perfis = m.perfis(xx-cx, zz-cz)
        soma = 0
        for i, _, _ in pares:
            alt = perfis[i]
            def relevo(a, b):
                return int(alt[a-x0, b-z0])
            ok, total = p.medir(slug, v, relevo)[0][1]
            assert ok == total and total > 0, (slug, v, i, ok, total)
            soma += total
        print("Alvos alcançados", soma, flush=True)
    p.peca.cache_clear()


if __name__ == "__main__":
    assert set(SONDAS) == {"genesis_island_complex","mars_biosphere"}
    # A leitura de alturas não substitui um teste real de custo e de reentrância.
    subprocess.run(["git","diff","--exit-code","--stat","c1e8ef2","--","pack/kubejs/server_scripts",
                    "pack/kubejs/startup_scripts",f"{p.DATA}/worldgen/structure",f"{p.DATA}/worldgen/structure_set"],
                   cwd=p.ROOT, check=True)
    assert not (p.ROOT/"pack/kubejs/server_scripts/09_ascension_patamares.js").exists()
    for slug in SONDAS:
        sondas = regras(slug)
        bordas(slug, sondas)
        for v in range(len(p.elementos("ascension:"+slug, None))):
            comparar(slug, v, sondas)
        if slug == "genesis_island_complex":
            comparar(slug, "ilha21", sondas)
