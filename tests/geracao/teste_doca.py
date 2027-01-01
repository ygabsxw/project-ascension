"""Do interior à área de descarga, sem tratar o caminhão como passagem."""
from teste_suburbio import AIR, j, percurso


def conferir():
    t = j.load_template("ascension:shopping_arcade_a")
    v = {(x, y, z): AIR if b == "minecraft:cave_air" else b for x, y, z, b, _ in t["blocks"]}
    inicio, = [e["pos"] for e in t["jigsaws"] if e["name"].endswith("/entrada")]
    ida = percurso(v, inicio, apoio_real=True)
    for faixa, saida in (((11, 12, 13), 14), ((16, 17, 18), 17)):
        fora = (50, 15, saida)
        assert fora in ida
        volta = percurso(v, fora, apoio_real=True)
        assert inicio in volta
        for z in faixa:
            assert v[48, 17, z] == "minecraft:gray_concrete"
            for x in (47, 48, 49):
                assert v[x, 15, z] == v[x, 16, z] == AIR
                assert (x, 15, z) in ida and (x, 15, z) in volta
        for z in range(min(faixa), max(saida, max(faixa)) + 1):
            assert (49, 15, z) in ida and v[49, 15, z] == v[49, 16, z] == AIR
    print("Doca A: duas baias abertas, seis passagens com ida e volta e saída lateral livre.")


if __name__ == "__main__":
    conferir()
