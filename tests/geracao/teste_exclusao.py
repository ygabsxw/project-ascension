"""Regressão sem servidor. Opcional: --amostra PASTA de tests/phase19/spacing.py."""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from f19 import spacing as S


def ler(pasta, nome):
    return S.read(S.DATA / pasta / (nome + ".json"))


def regra(nome):
    return ler("lithostitched/worldgen_modifier", nome)["spawn_condition"]


def dentro(n, intervalo):
    return intervalo["min_inclusive"] <= n <= intervalo["max_inclusive"]


def aceita(cond, x, z, y, piso):
    tipo = cond["type"].split(":")[1]
    if tipo == "height_filter":
        assert cond["heightmap"] == "OCEAN_FLOOR_WG"
        h = piso(x, z)
        return dentro(h if cond["range_type"] == "absolute" else y - h, cond["permitted_range"])
    if tipo == "all_of":
        return all(aceita(c, x, z, y, piso) for c in cond["conditions"])
    if tipo == "offset":
        dx, dy, dz = cond["offset"]
        return aceita(cond["condition"], x + dx, z + dz, y + dy, piso)
    if tipo == "not":
        return not aceita(cond["condition"], x, z, y, piso)
    assert tipo == "grid"
    r = cond["radius"]
    pontos = range(-r, r + 1, cond["distance_between_points"])
    return dentro(sum(aceita(cond["condition"], x + i, z + j, y, piso)
                      for i in pontos for j in pontos), cond["allowed_count"])


def candidato(pl, x, z, seed=19001918):
    """Primeiros dois nextInt do random_spread linear/LegacyRandomSource."""
    passo = pl["spacing"]
    a, b = x // passo, z // passo
    seed += a * 341873128712 + b * 132897987541 + pl["salt"]
    mask = (1 << 48) - 1
    estado = (seed ^ 0x5deece66d) & mask
    limite = passo - pl["separation"]

    def inteiro():
        nonlocal estado
        while True:
            estado = (estado * 0x5deece66d + 11) & mask
            bits = estado >> 17
            if limite & (limite - 1) == 0:
                return (limite * bits) >> 31
            if bits - bits % limite + limite - 1 < 1 << 31:
                return bits % limite

    return a * passo + inteiro(), b * passo + inteiro()


def frequencia():
    pl = ler("worldgen/structure_set", S.USINA)["placement"]
    for seed in (19001918, 20261230):
        def grade(p):
            s = p["spacing"]
            return {candidato(p, i * s, j * s, seed)
                    for i in range(-405 // s, 405 // s + 1) for j in range(-405 // s, 405 // s + 1)}

        vilas = grade(S.VILAS)
        for p in (dict(pl, spacing=46, separation=20), pl):
            pontos = [(x, z) for x, z in grade(p) if -400 <= x < 400 and -400 <= z < 400]
            livres = sum(all(max(abs(x - u), abs(z - v)) > 5 for u, v in vilas) for x, z in pontos)
            print(seed, p["spacing"], len(pontos), "candidatos,", livres, "fora das zonas de vila.")


def usina():
    spec = ler("worldgen/structure", S.USINA)
    pl = ler("worldgen/structure_set", S.USINA)["placement"]
    assert pl["salt"] == 120201 and pl["exclusion_zone"] == {"other_set": "minecraft:villages", "chunk_count": 5}
    assert ler("worldgen/density_function/espaco", S.USINA) == S.sorteio_de(pl)
    assert (pl["spacing"], pl["separation"]) == (79, 35)
    filtros = regra(S.USINA)["conditions"]
    assert filtros[0]["type"] == "lithostitched:offset"
    alturas = S.read(S.TABELA)["alcance"][S.USINA][1]
    y = 90 + spec["start_height"]["absolute"] + alturas[0]

    def ok(piso, stub=y):
        return all(aceita(c, 0, 0, stub, piso) for c in filtros[1:])

    assert ok(lambda x, z: 90)
    assert ok(lambda x, z: 90 + round(25 * x / 64))  # 50 blocos de ponta a ponta
    assert ok(lambda x, z: 90 + round(25 * z / 64))
    assert ok(lambda x, z: 88)  # lâmina rasa
    assert not ok(lambda x, z: 85)
    assert not ok(lambda x, z: 90 if x == z == 0 else 136)
    assert not ok(lambda x, z: 90 if x == z == 0 else 47)
    print("Usina: sete relevos sintéticos, referência vertical e sorteio conferidos.")


def raios():
    # Lê a malha realmente publicada. O filtro rápido usa diagonal, a busca final é quadrada.
    membros = {t for grupo in S.PROTECAO.values() for t in grupo} | set(S.CEDEM_AS_GRANDES) | {S.TORRE}
    matriz = {}
    for path in (S.DATA / "tags/worldgen/structure/cede_lugar").glob("*.json"):
        ids = {e["id"] for e in S.read(path)["values"]} & membros
        if not ids:
            continue
        cond = regra(path.stem)
        if S.GELO in ids:
            assert ids == {S.GELO}
            guarda, cond = cond["conditions"]
            assert guarda["type"] == "lithostitched:not"
            assert guarda["condition"]["biomes"] == "#ascension:espaco/fim"
            assert "#minecraft:is_end" in ler("tags/worldgen/biome/espaco", "fim")["values"]
        assert cond["type"] == "lithostitched:not"
        vizinhas = {}
        for ramo in cond["condition"]["conditions"]:
            limite, grade = ramo["conditions"]
            nome = limite["density_function"].split("/")[-1]
            r = grade["radius"] // 16 + int(grade["distance_between_points"] == 32)
            assert limite["max_inclusive"] >= math.sqrt(2) * r
            vizinhas[nome] = r
        for t in ids:
            assert t not in matriz
            matriz[t] = vizinhas
    assert set(matriz) == membros
    as_grandes = {t: matriz.pop(t) for t in S.CEDEM_AS_GRANDES}
    alcance = S.read(S.TABELA)["alcance"]
    for vizinhas in as_grandes.values():
        assert S.USINA in vizinhas and all(alcance[k][0] >= S.GRANDE for k in vizinhas)
    rodada3(as_grandes)
    assert matriz.pop(S.TORRE) == {"industrial_bunker": 5}
    # Seed 19001918: coluna inicial do aviário (chunk 201,0), covil e cemitério adjacentes.
    aviario = ler("worldgen/structure_set", "genesis_aviary_dome")["placement"]
    assert candidato(aviario, 201, 0) == (201, 0)
    for pl in (dict(spacing=15, separation=6, salt=3747893), dict(spacing=28, separation=14, salt=44712661)):
        assert candidato(pl, 201, 0) == (200, 1)
    for n in ("lightning_dragon_roost", "fire_dragon_roost", "ice_dragon_roost", "graveyard"):
        r = matriz["iceandfire:" + n]["genesis_aviary_dome"]
        assert r >= (5 if n.endswith("roost") else 4)
    print(f"Exclusões: {len(matriz)} IDs adicionais, variantes do covil, cemitério e guarda do End conferidos.")
    return matriz


def hospital():
    """25b9a91. Verifica o sorteio e as condições emitidas, sem simular o bioma real."""
    h = S.HOSPITAL
    pl = ler("worldgen/structure_set", h)["placement"]
    assert ler("worldgen/structure", h)["max_distance_from_center"] == S.CAMPUS
    for x, z in ((-24, 26), (-53, -262)):
        assert candidato(pl, x, z, 20261230) == (x, z)
    antigo = dict(spacing=55, separation=23, salt=120206)
    assert candidato(antigo, -24, 22, 20261230) == (-24, 22)
    pixie, = [p.stem for p in (S.DATA / "tags/worldgen/structure/cede_lugar").glob("*.json")
              if S.PIXIE in {v["id"] for v in S.read(p)["values"]}]

    def busca(origem, alvo):
        veto = regra(origem)
        if veto["type"].endswith(":all_of"):
            veto = veto["conditions"][0]["condition"]
        bloco, = [b for b in veto["condition"]["conditions"]
                  if b["conditions"][0]["density_function"] == "ascension:espaco/" + alvo]
        fora = bloco["conditions"][1]
        dentro = fora["condition"]["conditions"][1]
        return fora["radius"] // 16 + 1, dentro["condition"]

    for nome, r in (("abandoned_data_center", 7), (pixie, 8)):
        raio, teste = busca(nome, h)
        assert raio == r and raio >= abs(26 - 22)
        assert teste == dict(type=S.CHAO + "sample_density",
                             density_function="ascension:espaco/" + h, max_inclusive=.01)
    raio, teste = busca(h, "ocean_trench")
    amostra = teste["conditions"][-1]
    assert raio == 15 and amostra["offset"] == [0, -80, 0]
    assert amostra["condition"]["condition"]["biomes"] == "#ascension:cavernas/ocean_trench"
    assert 64 + amostra["offset"][1] == -16
    print("Hospital: dois pivôs reproduzidos. Reservas de 7 e 8 chunks e fenda a Y -16 no litoral.")


def rodada3(as_grandes):
    """docs/teste-geracao-resultado-3.md: as duas usinas em que uma estrutura alheia nasceu em cima."""
    pl = ler("worldgen/structure_set", S.USINA)["placement"]
    for (x, z), alheia, (x0, z0, x1, z1) in (
            ((5656, 3112), "ars_additions:nexus_tower", (5616, 3101, 5634, 3120)),
            ((-1992, 4440), "unusual_prehistory:plains_fossil", (-1985, 4387, -1977, 4394))):
        cx, cz = x // 16, z // 16
        assert candidato(pl, cx, cz, 20261230) == (cx, cz)
        longe = max(abs(x0 // 16 - cx), abs(x1 // 16 - cx), abs(z0 // 16 - cz), abs(z1 // 16 - cz))
        assert as_grandes[alheia][S.USINA] >= longe
    n = len(next(iter(as_grandes.values())))
    print(f"Rodada 3: {len(as_grandes)} IDs cedem a {n} construções grandes; os dois casos da usina caem dentro do raio.")


def amostra(pasta, matriz):
    """Projeção geométrica. Mantém os inícios antigos, sem simular biomas ou ressorteio."""
    conjuntos = S.read(pasta / "conjuntos.json")
    assert not matriz.keys() - conjuntos["estruturas"].keys()
    for grupo in conjuntos["conjuntos"].values():
        ids = {i["structure"] for i in grupo["structures"]}
        if ids & matriz.keys():
            assert ids <= matriz.keys(), ids
    total, bloqueados = Counter(), Counter()
    pares = excluidos = 0
    for arq in sorted(pasta.glob("[0-9]*.json")):
        d = S.read(arq)
        area = d["lista minecraft:overworld"]["starts"]
        nossas = {(n[10:], x, z) for n, x, z, _ in area + d["quadrado minecraft:overworld"]["starts"]
                  if n.startswith("ascension:")}
        for n, x, z, pecas in area:
            if n.startswith("ascension:"):
                continue
            grupos = ["terceiros"]
            if n in matriz:
                grupos.append("adicionais")
            if n.startswith("iceandfire:"):
                grupos.append("iceandfire")
            if n.endswith("_dragon_roost"):
                grupos.append("covis")
            if n == "iceandfire:graveyard" or n.startswith("repurposed_structures:mineshaft_") and n in matriz:
                grupos.append("cemitérios" if n.endswith("graveyard") else "minas")
            total.update(grupos)
            veto = n in matriz and any(max(abs(x - u), abs(z - v)) <= matriz[n].get(k, -1) for k, u, v in nossas)
            if veto:
                bloqueados.update(grupos)
            if n in matriz:
                for id_, u, v, caixas in area:
                    if not id_.startswith("ascension:") or max(abs(x - u), abs(z - v)) > 32:
                        continue
                    if any(all(a[i] <= b[i+3] and a[i+3] >= b[i] for i in range(3)) for a in pecas for b in caixas):
                        pares += 1
                        excluidos += int(veto)
    print("Pares 3D entre as peças da lista e os IDs adicionais:", pares, "->", pares - excluidos)
    for g, n in total.items():
        print(f"{g}: {n} -> {n - bloqueados[g]} ({-bloqueados[g] / n:.1%})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--amostra", type=Path)
    args = ap.parse_args()
    usina()
    frequencia()
    m = raios()
    hospital()
    if args.amostra:
        amostra(args.amostra, m)
