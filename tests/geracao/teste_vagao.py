"""A boca do poço precisa de apoio nos dois sentidos, como em Medicao.fica."""
from teste_suburbio import AIR, j, percurso, falhas
from teste_exclusao import candidato, ler


def conferir():
    t = j.load_template("ascension:metro_station_ruin_a")
    v = {(x,y,z): AIR if b == "minecraft:cave_air" else b for x,y,z,b,_ in t["blocks"]}
    metas = {(x,y,z): b for x,y,z,b,p in t["blocks"]
             if (x,y,z) in t["containers"] or b.endswith("_door") and p.get("half") == "lower"}
    inicio, = [e["pos"] for e in t["jigsaws"] if e["name"].endswith("/entrada")]
    fundo = (58,3,8)
    assert v[58,23,7] == "minecraft:yellow_concrete"
    assert all(v[58,y,8] == "minecraft:ladder" for y in range(3,24))
    antigo = dict(v)
    antigo[58,23,7], antigo[58,23,8] = "minecraft:oak_leaves", AIR
    erros = list(falhas(antigo, percurso(antigo, inicio, apoio_real=True), metas))
    assert len(erros) == 9 and sum(metas[p].endswith("_door") for p in erros) == 8
    assert (60,3,8) in erros and inicio not in percurso(antigo, fundo, apoio_real=True)
    assert not list(falhas(v, percurso(v, inicio, apoio_real=True), metas))
    assert inicio in percurso(v, fundo, apoio_real=True)
    print("Estação A: 8 portas e um baú inacessíveis → 0. Retorno do vagão até a rua confirmado no molde.")


def grade():
    pl = ler("worldgen/structure_set","metro_station_ruin")["placement"]
    assert (pl["spacing"], pl["separation"], pl["exclusion_zone"]["chunk_count"]) == (49,22,7)
    for seed in (19001918,20261230):
        for passo in (52,49):
            pontos = {candidato(dict(pl,spacing=passo), x*passo,z*passo,seed)
                      for x in range(-10,11) for z in range(-10,11)}
            print(seed,passo,sum(-400 <= x < 400 and -400 <= z < 400 for x,z in pontos),
                  "candidatos brutos sem biomas, vizinhos ou relevo")


if __name__ == "__main__":
    conferir()
    grade()
