"""Regressões sintéticas do relatório 01c3322. O adaptador JS usa Node, sem servidor."""
import json
import subprocess
from pathlib import Path


def arvore(j, sid, percurso, falhas, ar):
    t = j.load_template(sid + "_res_town_b")
    v = {(x, y, z): ar if n == "minecraft:cave_air" else n for x, y, z, n, _ in t["blocks"]}
    alvos = {(x, y, z): n for x, y, z, n, p in t["blocks"]
             if (x, y, z) in t["containers"] or n.endswith("_door") and p.get("half") == "lower"}
    # Única posição publicada, transformada da rotação de 180°. As demais
    # folhas são uma obstrução sintética da escada, não um dump do mundo.
    folhas = {p: "minecraft:spruce_leaves" for p, b in v.items() if b == ar and
              10 <= p[0] <= 13 and 15 <= p[1] <= 19 and p[2] == 2}
    assert len(folhas) == 10 and v[13, 19, 13] == ar
    assert all(v[15, y, 4] == "minecraft:ladder" for y in range(15, 25))
    entrada = (8, 15, 18)
    sim = dict(folhas)
    sim[13, 19, 13] = "minecraft:spruce_leaves"
    sim[10, 17, 2] = "minecraft:spruce_log"
    sim.update(v)
    assert sim == v  # vegetação antes do molde
    v.update(folhas)  # copa vizinha que chegasse depois
    assert len(alvos) == 24 and not list(falhas(v, percurso(v, entrada), alvos))
    sem = dict(v)
    for y in range(15, 25):
        sem[15, y, 4] = "minecraft:smooth_quartz" if y in (18, 22) else ar
    erros = list(falhas(sem, percurso(sem, entrada), alvos))
    # O pós-processamento pôs loot em seis barris. Um deles fica no andar isolado.
    assert len(erros) == 9 and sum(alvos[p].endswith("_door") for p in erros) == 7, erros
    assert sorted(alvos[p] for p in erros if p in t["containers"]) == ["minecraft:barrel", "minecraft:chest"]
    print("Copa na escada: 9 falhas sem a segunda subida, zero com ela.")


def encosta(j, sid, ar):
    nome = sid.split(":")[1] + ".json"
    spec = json.loads((j.DATA / "worldgen/structure" / nome).read_text())
    assert spec["step"] == "top_layer_modification"
    regra = json.loads((j.DATA / "lithostitched/worldgen_modifier" / nome).read_text())
    sondas = regra["spawn_condition"]["conditions"][-4:]
    x, z, u, w = -42, -5, -48, 5
    for _ in range(4):
        for a, b, aceita in ((44, 39, False), (-44, -39, False), (44, 2, True), (36, 36, True), (29, 15, True)):
            mapa = {(x, z): a, (u, w): b}

            def passa(s):
                dx, dy, dz = s["offset"]
                c = s["condition"]
                assert c["heightmap"] == "WORLD_SURFACE_WG" and c["range_type"] == "heightmap_relative"
                faixa = c["permitted_range"]
                return faixa["min_inclusive"] <= dy - mapa.get((dx, dz), 0) <= faixa["max_inclusive"]

            assert all(r["type"].endswith(":any_of") and any(map(passa, r["conditions"])) for r in sondas) == aceita
        x, z, u, w = -z, x, -w, u
    t = j.load_template(sid + "_vagas")
    piso = t["jigsaws"][0]["pos"][1] - 1
    blocos = {(x, y, z): n for x, y, z, n, _ in t["blocks"]}
    colunas = [(x, z) for (x, y, z), n in blocos.items() if y == piso and n == "minecraft:gray_concrete"][:38]
    assert len(colunas) == 38
    terra = {(x, y, z): "minecraft:dirt" for x, z in colunas for y in range(piso+2, piso+16)}
    for limite, esperado in ((12, 38), (16, 0)):
        mundo = dict(terra)
        mundo.update({p: n for p, n in blocos.items() if p[1] <= piso+limite})
        assert len({(x, z) for x, y, z in terra if mundo[x, y, z] == "minecraft:dirt"}) == esperado
    print("Sondas: 20 casos. Vagas com terra até +15: 38 → 0 colunas.")


def cortes(montar, vias, percurso, falhas, ar, cidade="residential_suburb"):
    for eixo, salto in ((0, 2), (1, -3), (0, 5), (1, 17), (0, 0)):
        def relevo(x, z):
            return 94 + (salto if (x, z)[eixo] >= 16 else 0)

        v, alvos, ruas, caixas, _, pecas = montar(3, relevo)
        pistas = [c for c, p in zip(caixas, pecas) if p[0] in vias]
        pisos, obstaculos = [], []
        for a, b, c, d in pistas:
            for x in range(a, c+1):
                for z in range(b, d+1):
                    y = relevo(x, z)-1
                    pisos.append([x, y, z, v.get((x, y, z), ar)])
                    obstaculos.extend([x, h, z] for h in range(y+1, y+5) if v.get((x, h, z), ar) != ar)
        inicio = (0, 94, 0)
        antes = set(ruas) - percurso(v, inicio)
        # Só no subúrbio o corte isola sempre; nas outras há volta pelos lotes.
        assert cidade != "residential_suburb" or bool(antes) == bool(salto), (eixo, salto, antes)
        mock = Path(__file__).with_name("ruas_mock.js")
        dados = json.dumps(dict(caixas=pistas, pisos=pisos, obstaculos=obstaculos, cidade=cidade))
        escadas = json.loads(subprocess.check_output(["node", str(mock)], input=dados, text=True))
        cruza = any((c, d)[eixo] < 16 <= (c, d, e, f)[eixo+2] for c, d, e, f in pistas)
        assert cidade != "residential_suburb" or cruza
        ativo = cidade == "residential_suburb"  # as outras seis esperam a nuvem
        assert bool(escadas) == bool(ativo and salto and cruza), (cidade, eixo, salto, len(escadas))
        sobe = "east" if eixo == 0 else "north" if salto < 0 else "south"
        for x, y, z, face in escadas:
            assert v.get((x, y, z), ar) == ar
            if face == "cheio":
                v[x, y, z] = "minecraft:andesite"
            elif face.startswith("degrau:"):
                assert abs(salto) <= 3 and face == "degrau:" + sobe, (salto, face)
                v[x, y, z] = "minecraft:andesite_stairs"
            else:
                assert face == ("west" if eixo == 0 else "south" if salto < 0 else "north")
                v[x, y, z] = "minecraft:ladder"
        maos = {(x, z) for x, y, z, face in escadas if face in ("west", "south", "north", "east")}
        assert len(maos) == len({(x >> 4, z >> 4) for x, z in maos}), (salto, maos)  # um ponto por trecho em cada chunk
        depois = percurso(v, inicio)
        assert not ativo or not set(ruas) - depois and not list(falhas(v, depois, alvos)), (salto, set(ruas) - depois)
        print(f"{cidade}: corte {salto:+} na divisa: {len(antes)} conexões perdidas → {len(set(ruas) - depois)}, "
              f"{len(escadas)} blocos postos, {len(maos)} escadas de mão.")
