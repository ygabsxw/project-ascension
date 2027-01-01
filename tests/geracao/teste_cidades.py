"""Teste leve das peças geradas. Uso: python tests/geracao/teste_cidades.py abandoned_hospital [--previas]."""
import json
import sys
from teste_suburbio import ROOT, RELEVOS, j, percurso, falhas, montar, talude, unitario
from structures_p12.cidades import BAIRROS
from structures_p12.talude import RAIO_OBRA
from cortes_suburbio import cortes


def imagens(slug, v, caso, seed):
    from previa_terreno import isometrica, fonte
    from PIL import ImageDraw
    destino = ROOT.parents[1] / "project-ascension-temporario" / "imagens"
    area = (-59, -59, 60, 60)
    terra = {}
    cortes = {}
    for (x, y, z), b in v.items():
        if b == "minecraft:air":
            cortes[x, z] = min(cortes.get((x, z), 999), y)
    for x in range(-59, 60):
        for z in range(-59, 60):
            h = RELEVOS[caso](x, z)
            base = min(h-4, cortes.get((x+1, z), h), cortes.get((x, z+1), h))
            for y in range(58 if x == 59 or z == 59 else base, h):
                terra[x, y, z] = "minecraft:grass_block" if y == h-1 else "minecraft:dirt"
            if slug == "p19_city_mangrove_clinic" and caso == "plano":
                terra[x, h-1, z] = "minecraft:water"
    for p, b in v.items():
        if b == "minecraft:air":
            terra.pop(p, None)
        else:
            terra[p] = b
    im = isometrica(terra, area, s=6, margem=24)
    d = ImageDraw.Draw(im)
    nome = "plano" if caso == "plano" else "encosta"
    d.text((35, 30), TITULOS[slug], font=fonte(30), fill=(23, 45, 65))
    d.text((35, 78), f"Relevo simulado  ·  {nome}  ·  sorteio {seed}", font=fonte(18), fill=(34, 67, 88))
    im.save(destino / f"{slug}-{nome}.png")


TITULOS = {"p19_city_mangrove_clinic": "Passarelas do mangue", "p19_city_sports_ground": "Praça de Esportes do Vale", "p19_city_rescue_hq": "Quartel Alvorada", "metro_station_ruin": "Largo da estação", "shopping_arcade": "Galeria comercial", "abandoned_hospital": "Hospital Regional"}


def testar(slug):
    sid = "ascension:" + slug
    spec = json.loads((j.DATA / f"worldgen/structure/{slug}.json").read_text(encoding="utf8"))
    assert spec["terrain_adaptation"] == "none" and spec["start_jigsaw_name"] == "ascension:centro"
    pools = [j.load_pool(sid)] + [j.load_pool(sid + "/" + p.stem)
                                  for p in (j.DATA / "worldgen/template_pool" / slug).glob("*.json")]
    pools.extend(j.load_pool("ascension:" + p.stem)
                 for p in (j.DATA / "worldgen/template_pool").glob(slug + "_grupo_*.json"))
    modelos = {e["element"]["location"]: e["element"]["projection"] for a in pools for e in a["elements"]}
    vias = {k for k, v in modelos.items() if v == "terrain_matching"}
    vistos, conjuntos, custos = set(), set(), []
    for seed in range(100):
        m = j.assemble(sid, seed, blocks_too=False)
        pecas = tuple(sorted(p[0] for p in m["pieces"] if not talude(p[0])))
        if pecas in conjuntos:
            continue
        conjuntos.add(pecas)
        vistos.update(pecas)
        custo = tuple(map(sum, zip(*(unitario("" if k == sid else k.removeprefix(sid + "_"), sid) for k in pecas))))
        custos.append(custo)
        for caso, relevo in RELEVOS.items():
            v, alvos, ruas, caixas, _, _ = montar(seed, relevo, sid, vias, (11,), RAIO_OBRA[slug])
            dentro = {(x, z) for a, b, c, d in caixas for x in range(a, c+1) for z in range(b, d+1)}
            fora = {(x, z) for x, y, z in v} - dentro
            assert not fora, fora
            inicio = (0, relevo(0, 0), 0)
            livres = percurso(v, inicio)
            assert not list(falhas(v, livres, alvos)) and set(ruas) <= livres, (seed, caso, "sem chão externo")
            if "--previas" in sys.argv and len(conjuntos) == 1 and caso != "acidentado":
                imagens(slug, v, caso, seed)
            # Colunas esparsas (palafitas, túneis) deixam o terreno fora das
            # células escritas. Não contar como ar uma encosta que permaneceu.
            for x, z in dentro:
                h = relevo(x, z)
                for y in range(67, h):
                    v.setdefault((x, y, z), "minecraft:stone")
            passos = percurso(v, inicio)
            erros = list(falhas(v, passos, alvos))
            if erros:
                for (loc, r, nivel), box in zip(m["pieces"], m["boxes"]):
                    cx, cz = m["centro"]
                    p = j.Piece(loc, r, (box[0]-cx, 0, box[2]-cz), nivel)
                    for x, y, z, b, props in j.load_template(loc)["blocks"]:
                        X, _, Z = p.world(x, y, z)
                        if (X, Z) in {(i, k) for i, _, k in erros} and (b.endswith("_door") or b.endswith((":barrel", ":chest"))):
                            print(loc, x, y, z, b)
            assert not erros and set(ruas) <= passos, (seed, caso, erros, set(ruas)-passos)
            portas = sum(b.endswith("_door") for b in alvos.values())
            baus = sum(b == "minecraft:chest" for b in alvos.values())
            print(slug, seed, caso, portas, baus, len(alvos)-portas-baus, custo, "fora", len(fora))
        if len(conjuntos) == 2*len(pools[0]["elements"]):
            break
    assert vistos == set(modelos) and len(conjuntos) == 2*len(pools[0]["elements"]), set(modelos)-vistos
    print("custo", [(min(c), max(c)) for c in zip(*custos)])
    # As escadas das ruas, pelo script real, em degraus nas divisas de chunk.
    cortes(lambda seed, relevo: montar(seed, relevo, sid, vias, (11,), RAIO_OBRA[slug]),
           vias, percurso, falhas, "minecraft:air", slug)


if __name__ == "__main__":
    for cidade in [k for k in sys.argv[1:] if not k.startswith("--")] or BAIRROS:
        testar(cidade)
