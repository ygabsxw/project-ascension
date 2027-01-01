"""Extremos sintéticos inspirados em 25b9a91. Não reconstrói a seed."""
from teste_exclusao import S
from amostra_092 import M, H, SUL, G, candidato, filtros, ler, passa as avaliar
from teste_suburbio import RELEVOS


def passa(slug, terreno, agua=0):
    for c in filtros(slug):
        x, _, z = c["offset"]
        if not avaliar(c, terreno(0,0), {(x,z):terreno(x,z)}, terreno(0,0)-agua):
            return False
    return True


def pivo(sid, x, z, esperado=True):
    pl = ler("worldgen/structure_set",sid)["placement"]
    assert (candidato(pl,x//16,z//16)==(x//16,z//16)) == esperado


# 25b9a91 e 23cdea3. A grade 49 mudou os candidatos, não atribuir
# a saída das três estações enterradas a uma sonda que nem foi avaliada.
for x,z in [(-1584,-3168),(-480,-3840),(-4528,4192)]:
    pivo(M,x,z,False)
    pl = dict(ler("worldgen/structure_set", M)["placement"],spacing=52)
    assert candidato(pl,x//16,z//16)==(x//16,z//16)
pivo(M,-1408,4176)
pivo(SUL,-3696,1184)
pivo(H,-1584,1872)
pivo(G,-5248,-1504)
# Cotas observadas no pé das peças, usadas como aproximação da soleira.
# O relatório não traz WORLD_SURFACE_WG das colunas de ligação.
for sid, a, b, y in [(M,38,4,40),(SUL,26,34,39),(SUL,34,34,36),(H,18,4,33)]:
    for i,j in S.rotacoes([(a,b)]):
        assert not passa(sid, lambda x,z: y if (x,z)==(i,j) else 64), (sid,i,j)
        assert passa(sid, lambda x,z: 52 if (x,z)==(i,j) else 64)
assert passa(M, lambda x,z: 64 + (16 if (x,z)==(16,16) else 0))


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
