"""Sondas de superfície na seed 19001918. Relevo salvo não é geração nova.

Sem argumentos lê o recorte numérico. Para refazer, passe os diretórios dos
mundos de teste na ordem documentada e --salvar ARQUIVO. Usa a leitura de
amostra_encostas, que prefere WG e recorre a mapas após decoração.
"""
import argparse
import csv
import json
from pathlib import Path
import sys

from teste_exclusao import candidato, ler, regra, S
from sorteio_bairro import vila_perto

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase19"))
from amostra_encostas import amostrar

SEED = 19001918
M, SUL, H, G = "metro_station_ruin", "residential_suburb", "abandoned_hospital", "p19_city_mangrove_clinic"
COLUNAS = list(S.rotacoes([(40, 0), (16, 16), (40, 24), (40, -24), (38, 4),
                           (26, 34), (34, 34), (-26, 34), (18, 4)]))
ARQ = Path(__file__).with_name("cotas_19001918.csv")


def amostra(alturas):
    def biomas(sid):
        return {b if isinstance(b, str) else b["id"] for b in ler("tags/worldgen/biome/has_structure",sid)["values"]}
    permitidos = biomas(M) & biomas(SUL) & biomas(H)
    for (x,z), (y,solo,bio) in sorted(alturas.items()):
        if x%16 or z%16 or not (-6400<=x<6400 and -6400<=z<6400) or bio not in permitidos:
            continue
        if all((x+i,z+j) in alturas for i,j in COLUNAS):
            yield [x,z,y,solo] + [alturas[x+i,z+j][0] for i,j in COLUNAS]


def salvar(arquivo, linhas):
    with arquivo.open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(["x","z","superficie","leito"]+[f"{x}/{z}" for x,z in COLUNAS])
        w.writerows(linhas)


def filtros(sid):
    return [r for r in regra(sid)["conditions"] if r["type"].endswith(":offset") and
            r["condition"]["type"].endswith(":height_filter")]


def passa(s, y, relevo, solo):
    x,dy,z = s["offset"]
    cond = s["condition"]
    h = solo if cond["heightmap"] == "OCEAN_FLOOR_WG" else relevo[x,z]
    if cond["range_type"] == "heightmap_relative":
        h = y+dy-h
    r = cond["permitted_range"]
    return r["min_inclusive"] <= h <= r["max_inclusive"]


def medir():
    from collections import Counter
    from subprocess import check_output
    with ARQ.open(encoding="utf8") as f:
        linhas = list(csv.reader(f))
    assert linhas[0][4:] == [f"{x}/{z}" for x,z in COLUNAS]
    for sid in (M,SUL,H):
        caminho = f"pack/kubejs/data/ascension/lithostitched/worldgen_modifier/{sid}.json"
        base = json.loads(check_output(["git","show","9c8df96:"+caminho],cwd=S.ROOT))
        antigas = base["spawn_condition"]["conditions"][-16:]
        novas = filtros(sid)
        pl = ler("worldgen/structure_set",sid)["placement"]
        veto, aprovadas, brutas = Counter(), 0, 0
        for linha in linhas[1:]:
            x,z,y,solo,*cotas = map(int,linha)
            alturas = dict(zip(COLUNAS,cotas,strict=True))
            cx,cz = x//16,z//16
            brutas += candidato(pl,cx,cz)==(cx,cz)
            vila = vila_perto(SEED,cx,cz,7,8)
            leito = sid == M and abs(y-solo)>2
            terreno = not all(passa(r,y,alturas,solo) for r in antigas)
            veto[vila,leito,terreno] += 1
            aprovadas += not vila and all(passa(r,y,alturas,solo) for r in novas)
        print(sid, len(linhas)-1, "pontos de relevo,", brutas, "sorteados. Vetos isolados (vila/leito/sondas)",
              veto[True,False,False],veto[False,True,False],veto[False,False,True],
              "aceitos",veto[False,False,False],"->",aprovadas)
        assert aprovadas >= veto[False,False,False]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mundos",nargs="*",type=Path)
    ap.add_argument("--salvar",type=Path)
    args = ap.parse_args()
    if args.mundos:
        if not args.salvar:
            ap.error("informe --salvar")
        locais = {(0,0)} | {(x%16,z%16) for x,z in COLUNAS}
        salvar(args.salvar,amostra(amostrar([p/"region" for p in args.mundos],sorted(locais))))
    else:
        medir()
