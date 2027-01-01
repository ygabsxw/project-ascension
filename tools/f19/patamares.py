"""Gera as plantas de contato dos patamares sem mudar as caixas jigsaw ou o sorteio.

Rodar após os geradores de moldes e spacing.py. Sem --write, somente confere.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt

KUBE = ROOT / "pack/kubejs"
DATA = KUBE / "data/ascension"
CONFIG = KUBE / "config/ascension_patamares.json"
ALVOS = (
    "genesis_island_complex", "p19_helios_wind_ridge", "mars_biosphere", "p19_terra_deep_dish",
    "glacio_cryo_outpost", "p19_genesis_valley_reserve", "p19_small_radio_hut", "p19_city_steel_mill",
    "p19_terra_roadside_stop", "p19_helios_thermal_plant", "industrial_village", "p19_industry_recycling_yard",
    "terrestrial_launch_center", "abandoned_data_center", "p19_link_industrial", "p19_survey_camp",
)


def retangulos(colunas):
    """Agrupa faixas iguais em linhas consecutivas. Nenhuma coluna vazia vira parte do lote."""
    saida, anteriores = [], {}
    for z in range(min(z for x, z in colunas), max(z for x, z in colunas) + 1):
        xs = sorted(x for x, k in colunas if k == z)
        trechos = []
        for x in xs:
            if trechos and trechos[-1][1] + 1 == x:
                trechos[-1][1] = x
            else:
                trechos.append([x, x])
        atuais = {}
        for a, b in trechos:
            r = anteriores.get((a, b))
            if r is None:
                r = [a, z, b, z]
                saida.append(r)
            r[3] = z
            atuais[a, b] = r
        anteriores = atuais
    return saida


def gerar():
    plantas = {}
    fila = ["ascension:" + s for s in ALVOS]
    vistos = set()
    while fila:
        ref = fila.pop()
        if ref == "minecraft:empty" or ref in vistos:
            continue
        vistos.add(ref)
        assert ref.startswith("ascension:"), ref
        pool = json.loads((DATA / f"worldgen/template_pool/{ref[10:]}.json").read_text(encoding="utf8"))
        fila.append(pool["fallback"])
        for escolha in pool["elements"]:
            el = escolha["element"]
            loc = el["location"]
            assert el["projection"] == "rigid" and loc.startswith("ascension:"), loc
            if loc in plantas:
                continue
            n = read_gzip_nbt(DATA / f"structure/{loc[10:]}.nbt")
            # Inclui ar explícito. Não entrar em salas ou galerias abertas pelo autor.
            pontos = {(b["pos"][0], b["pos"][2]) for b in n["blocks"]}
            fila.extend(b["nbt"]["pool"] for b in n["blocks"] if "pool" in b.get("nbt", {}))
            plantas[loc] = retangulos(pontos)
    return {"alvos": {"ascension:" + s: True for s in ALVOS}, "plantas": plantas}


def main(write):
    from f19.spacing import read, save
    cfg = gerar()
    for slug in ALVOS:
        path = DATA / f"worldgen/structure/{slug}.json"
        spec = read(path)
        assert spec["start_height"] == {"absolute": 0} and spec["terrain_adaptation"] in ("none", "beard_thin")
        if write:
            spec["terrain_adaptation"] = "none"
            save(path, spec)
        assert spec["terrain_adaptation"] == "none", slug
    if write:
        CONFIG.write_text(json.dumps(cfg, separators=(",", ":")) + "\n", encoding="utf8", newline="\n")
    assert read(CONFIG) == cfg
    print(len(ALVOS), "estruturas,", len(cfg["plantas"]), "moldes")


if __name__ == "__main__":
    main("--write" in sys.argv)
