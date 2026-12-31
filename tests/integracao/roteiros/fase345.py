# Roteiro usado na rodada: espera os servidores já instalados em /root/t/srv-main e /root/t/srv-091.
import json, shutil, sys, time, glob, pathlib, collections
sys.path.insert(0, "/home/user/project-ascension/tests/integracao")
sys.path.insert(0, "/home/user/project-ascension/tools")
from servidor import Servidor, configurar, compilar
from nbt_lib import read_gzip_nbt
pasta = pathlib.Path("/root/t/srv-091")
jar = compilar(pasta)
shutil.copy(jar, pasta / "mods/integracao.jar")
shutil.rmtree(pasta / "w_amostras", ignore_errors=True); shutil.rmtree(pasta / "itest", ignore_errors=True)
configurar(pasta, "w_amostras")
(pasta / "itest").mkdir()
tabelas = set(); modb = set()
for f in (pasta / "kubejs/data/ascension/structure").glob("*.nbt"):
    n = read_gzip_nbt(f); names = [p["Name"] for p in n["palette"]]
    for b in n["blocks"]:
        nm = names[b["state"]]
        if nm.endswith("barrel"):
            lt = (b.get("nbt") or {}).get("LootTable")
            if lt: tabelas.add(lt)
            if nm != "minecraft:barrel": modb.add(nm)
tabelas |= {"ascension:barrels/" + p.stem for p in (pasta / "kubejs/data/ascension/loot_table/barrels").glob("*.json")}
(pasta / "itest/tabelas.json").write_text(json.dumps(sorted(tabelas)))
(pasta / "itest/blocos.json").write_text(json.dumps(sorted(modb | {"minecraft:barrel"})))
(pasta / "itest/amostras.json").write_text(json.dumps({"quadrado": 400, "porRelevoPrimeiro": 2,
    "primeiro": ["ascension:industrial_bunker", "ascension:field_lab"],
    "excluir": ["ascension:abandoned_nuclear_plant", "ascension:residential_suburb"]}))
(pasta / "itest/espaco.json").write_text(json.dumps({"estruturas": ["ascension:" + x for x in (
    "asteroid_mining_rig deep_space_observatory orbital_derelict orbital_fuel_refinery orbital_relay_satellite "
    "orbital_shipyard_berth p19_space_orbit_debris p19_space_orbit_ring p19_space_orbit_solar_array "
    "lunar_crashed_probe lunar_emergency_bunker lunar_mining_colony p19_space_lunar_heritage p19_space_lunar_farside").split()]}))
s = Servidor(pasta, "/root/t/fase345.log")
try:
    print("done", s.pronto(), flush=True)
    for cmd, fim, lim in (("itest loot 500 tabelas.json", "ITEST FIM loot", 900), ("itest blocos blocos.json", "ITEST FIM blocos", 300),
                          ("itest amostras amostras.json", "ITEST FIM amostras", 6 * 3600), ("itest espaco espaco.json", "ITEST FIM espaco", 3600)):
        print(time.strftime("%T"), cmd, flush=True)
        s.cmd(cmd)
        s.esperar(fim + "|ITEST ERRO", lim, mostrar=r"ITEST (catalogo|caso|sorteando|ERRO)")
    print("mem", s.memoria(), flush=True)
    print("parada", s.parar("/root/t"), flush=True)
finally:
    s.matar()
