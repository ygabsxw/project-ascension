"""Regressão dos dez pontos de 5d9fbe8. Moldes isolados, com piso plano à volta."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import previa_acesso as p
from structures_p12.percurso import fontes_do_delta

HUB = "genesis_ops_hub"
OFICINA = "genesis_wing_maintenance"
TORRE = "genesis_wing_herbivore"
OBS = "mercury_solar_observatory_f19a"
ANTIGO, NOVO = (20, 1, 31), (23, 1, 31)


def carregar(nome, rev):
    (w, h, d), dados = p.peca("ascension:" + nome, rev)
    blocos = {q: (n, pr, tag) for q, (n, pr), tag in dados}
    assert len(dados) == len(blocos)
    return (w, h, d), blocos


def verificar_tags(nome, antes, depois):
    def protegidos(blocos):
        return {q: (n, pr, tag) for q, (n, pr, tag) in blocos.items()
                if tag or n.endswith(("_door", "chest", "barrel", "jigsaw"))}

    esperado = protegidos(antes)
    if nome == OBS:
        esperado[NOVO] = esperado.pop(ANTIGO)
    if nome == TORRE:
        esperado[24, 11, 17] = esperado.pop((24, 10, 17))
    assert esperado == protegidos(depois), nome
    assert antes.keys() == depois.keys(), nome


def caminhada(nome, tamanho, blocos, obstruir=False):
    w, _, d = tamanho
    solo = 2 if nome in (OFICINA, TORRE) else 0
    v = {}
    alvos = []
    for q, (n, pr, tag) in blocos.items():
        if n == "minecraft:jigsaw":
            n = tag["final_state"].partition("[")[0]
        if n not in (*p.AR, "minecraft:structure_void"):
            v[q] = n
        if (n.endswith("_door") and pr.get("half") != "upper") or n.endswith(("chest", "barrel")):
            alvos.append((n, q))
    # Sensibilidade à colisão do único desembarque. Não atribuir ao jogo
    # as colisões deste cenário conservador.
    if obstruir:
        for q in ((24, 9, 17), (24, 10, 17)):
            if q in v:
                v[q] = "minecraft:stone"
    area = (-2, -2, w+2, d+2)
    for x in range(-2, w+2):
        for z in range(-2, d+2):
            if not (0 <= x < w and 0 <= z < d):
                v[x, solo, z] = "minecraft:stone"
    vistos = p.andar(v, area, np.full((w+4, d+4), solo+1))
    faltam = {q for n, q in alvos if not p.alcancados([(n, q)], vistos)[0][n]}
    return len(alvos), faltam, vistos


def conferir(nome, total, falhas):
    tam, antes = carregar(nome, "c1e8ef2")
    novo_tam, depois = carregar(nome, None)
    assert tam == novo_tam
    verificar_tags(nome, antes, depois)
    n, antigas, _ = caminhada(nome, tam, antes)
    m, atuais, vistos = caminhada(nome, tam, depois)
    print(nome, n-len(antigas), "/", n, "->", m-len(atuais), "/", m, flush=True)
    assert n == m == total and antigas == falhas and not atuais, (nome, antigas, atuais)
    if nome == TORRE:
        assert all(depois[24, y, 17][0] in p.AR for y in (9, 10))
        assert (24, 9, 17) in vistos and (24, 9, 18) in vistos
        obstrucoes = [caminhada(nome, tam, b, True)[1] for b in (antes, depois)]
        assert obstrucoes == [{(23, 9, 17)}, set()], obstrucoes
        print("Torre com colisão conservadora, antes e depois", obstrucoes)
    if nome == OBS:
        def fontes(b):
            # Incluir o piso e y=1, abaixo do recorte da prévia planetária.
            return fontes_do_delta({q: (n, pr) for q, (n, pr, _) in b.items()}, 0)

        assert ANTIGO in fontes(antes)
        assert {ANTIGO, NOVO}.isdisjoint(fontes(depois))
        assert (23, 1, 30) in vistos and depois[NOVO][2]["LootTable"] == antes[ANTIGO][2]["LootTable"]
    p.peca.cache_clear()


if __name__ == "__main__":
    conferir(HUB, 50, {(17, 3, z) for z in range(30, 33)})
    conferir(OFICINA, 18, {(11, 6, z) for z in range(13, 18)})
    conferir(TORRE, 2, set())
    conferir(OBS, 23, {ANTIGO})
