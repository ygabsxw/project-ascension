"""Extremos sintéticos inspirados em 25b9a91. Não reconstrói a seed."""
from teste_exclusao import regra, S
from teste_suburbio import RELEVOS


def passa(slug, terreno, agua=0):
    metro = slug == "metro_station_ruin"
    filtros = regra(slug)["conditions"][-(17 if metro else 16):]
    for c in filtros:
        x, y, z = c["offset"]
        cond = c["condition"]
        h = terreno(x, z)
        if cond["heightmap"] == "OCEAN_FLOOR_WG":
            assert metro and x == z == 0
            h -= agua
        limites = cond["permitted_range"]
        if not limites["min_inclusive"] <= terreno(0, 0)+y-h <= limites["max_inclusive"]:
            return False
    return True


for sid in S.ANTES:
    assert passa(sid, RELEVOS["plano"])
    if sid != "p19_city_mangrove_clinic":
        assert passa(sid, RELEVOS["inclinado"]), sid
        assert passa(sid, RELEVOS["acidentado"]), sid
    assert passa(sid, lambda x,z: 90 + round(x * (0.12 if "mangrove" in sid else 0.4)))
    for q in (-1,1):
        for eixo in (0,1):
            for altura in (-25,29):
                assert not passa(sid, lambda x,z: 90 + (altura if (x,z)[eixo]*q>=35 and
                                                         17<=abs((z,x)[eixo])<=32 else 0))
assert not passa("p19_city_mangrove_clinic", lambda x,z: 63 + (9 if x<-10 and z>10 else 0))
assert not passa("metro_station_ruin", RELEVOS["plano"], 3)
assert passa("metro_station_ruin", RELEVOS["plano"], 1)
print("7 bairros, 56 quebras laterais recusadas, controles de inclinação, mangue e lâmina do metrô conferidos.")
