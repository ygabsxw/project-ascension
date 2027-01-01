# Teste de acesso: parte A (revisão do pack instalado) ou B (kubejs da terreno/field-lab), em /root/t/srv-091.
# Uso: python3 acesso.py a|b [construção ...]   (para b, troque antes o kubejs/ do servidor; nomes limitam os casos)
import json, pathlib, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from servidor import Servidor, configurar, compilar

A = """p19_city_steel_mill 1320 -5112
p19_terra_deep_dish 10648 10280
p19_terra_weather_station -3800 -1112
p19_small_water_works 3064 -904
automotive_factory 248 1416
p19_small_prospect_mine -1144 -1640
lunar_mining_colony 136 264
abandoned_data_center -1416 232
aeronautics_hangar -2584 648
genesis_island_complex 2920 -840
genesis_monorail_quarantine 2536 -584
genesis_research_paddock 2392 -568
genesis_visitor_center -1480 -2680
glacio_cryo_outpost
industrial_village 456 1032
mars_biosphere
mars_colony_outpost
medieval_hamlet 360 968
mercury_solar_observatory
oil_refinery_complex 1576 -2024
outer_planets_sanctuary
p19_genesis_safari_lodge 4568 -536
p19_genesis_valley_reserve 2088 184
p19_helios_thermal_plant 760 616
p19_helios_wind_ridge -1432 -3224
p19_industry_recycling_yard 6520 -5288
p19_link_industrial 88 -2440
p19_link_science -2296 -4856
p19_nexus_automation_foundry -2152 1112
p19_small_genesis_hide -1192 -2280
p19_small_radio_hut 12424 -1704
p19_small_ranger_post 40 -3032
p19_small_trail_shelter -8616 11480
p19_space_mercury_crawler
p19_space_titan_extractor
p19_survey_camp 1784 24
p19_terra_alpine_village -3832 -1592
p19_terra_roadside_stop 3704 1128
p19_terra_rural_airfield -424 -792
p19_terra_university -4728 2680
rail_depot -1496 280
terrestrial_launch_center -2568 440"""
B = ("2104 -472", "1064 -3432", "-792 -792", "1720 -216", "-2376 520", "1240 -2216")


def caso(linha):
    v = linha.split()
    o = {"estrutura": "ascension:" + v[0]}
    if len(v) == 3:
        o.update(x=int(v[1]), z=int(v[2]))
    return o


parte = sys.argv[1]
casos = [caso(x) for x in A.splitlines()] if parte == "a" else [caso("field_lab " + c) for c in B]
if sys.argv[2:]:
    casos = [c for c in casos if c["estrutura"].split(":")[1] in sys.argv[2:]]
pasta = pathlib.Path("/root/t/srv-091")
shutil.copy(compilar(pasta), pasta / "mods/integracao.jar")
shutil.rmtree(pasta / f"w_{parte}", ignore_errors=True)
shutil.rmtree(pasta / "itest", ignore_errors=True)
(pasta / "itest").mkdir()
(pasta / "itest/casos.json").write_text(json.dumps(casos))
configurar(pasta, f"w_{parte}")
s = Servidor(pasta, f"/root/t/{parte}.log")
try:
    print("done", s.pronto(), flush=True)
    s.cmd("itest casos casos.json")
    s.esperar("ITEST FIM casos|ITEST ERRO", 3 * 3600, mostrar=r"ITEST (caso|ERRO)")
    falhos = []
    for l in (pasta / "itest/casos.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(l)
        if any(x.startswith("acesso") for x in d.get("falhas", [])):
            falhos.append({k: d[k] for k in ("estrutura", "x", "z", "dimensao")})
    if falhos:
        (pasta / "itest/diag.json").write_text(json.dumps(falhos))
        s.cmd("itest diag diag.json")
        s.esperar("ITEST FIM diag|ITEST ERRO", 3600, mostrar=r"ITEST (caso|ERRO)")
        shutil.copy(pasta / "itest/diag.jsonl", f"/root/t/{parte}-diag.jsonl")
    print("parada", s.parar("/root/t"), flush=True)
finally:
    s.matar()
    shutil.copy(pasta / "itest/casos.jsonl", f"/root/t/{parte}.jsonl")
print("FIM")
