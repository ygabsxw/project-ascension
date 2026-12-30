"""Cobertura da fase 19 contra as metas do FASE_19.md. Conta só o que está no Git.

uso: coverage.py [ref]   (padrão HEAD)  ->  tabela Markdown no terminal
"""
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REF = sys.argv[1] if len(sys.argv) > 1 else "HEAD"

# (nome, meta, plantas antigas, regra das plantas novas)
PLANS = [
    ("Casas e edifícios", "15–25", "airport_terminal apartment_block manor_mansion modern_house park_visitor_center "
     "starter_house train_station public_park farm_barn greenhouse underwater_habitat aquarium", r"home_|city_|link_gallery"),
    ("Fábricas e galpões", "15–20", "airship_hangar large_hangar logistics_warehouse modular_factory oil_refinery oil_well "
     "port_warehouse tank_farm workshop_hall fuel_rail_terminal coastal_dock submarine_drydock", r"fab_"),
    ("Veículos terrestres", "10–15", "vehicle_offroad_truck", r"vehicle_(box_truck|bus|crane_truck|dump_truck|mobile_lab|"
     r"pickup|safari_jeep|scout_car|tanker_truck)"),
    ("Aviões e helicópteros", "10–15", "vehicle_freight_airship vehicle_prop_plane", r"vehicle_(biplane|bush_plane|cargo_plane|"
     r"heavy_helicopter|scout_airship|seaplane|utility_helicopter|vtol_transport)"),
    ("Navios e submarinos", "10–15", "oil_tanker vehicle_cargo_boat vehicle_exploration_submarine vehicle_rescue_catamaran",
     r"vehicle_(container_ship|fishing_trawler|research_ship|sailboat|tugboat|cargo_submarine|micro_submersible)"),
    ("Trens e vagões", "10–15", "vehicle_ore_wagon", r"vehicle_(\w+_locomotive|\w+_wagon|metro_unit|passenger_car|shunter|sleeper_car|railcar|snowplow)"),
    ("Genesis", "10–15", "carnivore_paddock geodesic_aviary herbivore_paddock", r"genesis_"),
    ("Foguetes e naves", "10–20", "space_cargo_ship space_explorer_rocket space_mining_vessel space_passenger_shuttle "
     "space_starter_rocket space_probe_sputnik space_comm_satellite", r"space_plan_(heavy_lifter|crew_shuttle|lander|mining_tug|"
     r"orbital_freighter|weather_satellite|launch_pad)"),
    ("Estações espaciais", "10–15", "lunar_dome_colony orbital_station_module space_module_docking space_module_habitat "
     "space_module_power space_module_research space_orbital_station", r"space_plan_(station_|orbital_shipyard|planet_base)"),
    ("Energia", "10–15", "power_substation scenic_reactor_hall", r"plan_(battery|diesel|fusion|geothermal|hydro|nuclear|solar|steam|wind)"),
    ("Laboratórios", "5–10", "chemistry_lab convergence_chamber electronics_lab research_lab", r"lab_|plan_data_center"),
    ("Vias, pista e cais (sem meta)", "—", "arch_bridge", r"link_(ramp|viaduct)|plan_(airfield|container)"),
]


def files(path):
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", REF, path], cwd=ROOT, capture_output=True, text=True,
                         encoding="utf-8", check=True).stdout
    return out.split()


def record(path):
    raw = subprocess.run(["git", "show", f"{REF}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout
    return json.loads(raw)


def main():
    schem = {pathlib.PurePosixPath(f).stem.removeprefix("ascension_") for f in files("pack/schematics") if f.endswith(".nbt")}
    old = {s for s in schem if not s.startswith("p19_")}
    new = schem - old
    recs = [record(f) for f in files("pack/structures/f19")]
    registered = {pathlib.PurePosixPath(f).stem for f in files("pack/kubejs/data/ascension/worldgen/structure")
                  if "/structure/" in f}
    natural = registered | {r["id"] for r in recs if r["kind"] == "natural"}
    templates = [f for f in files("pack/kubejs/data/ascension/structure") if f.endswith(".nbt")]
    print("| Categoria | Meta | Antes | Fase 19 | Total | Situação |\n|---|---:|---:|---:|---:|---|")
    seen = set()
    for name, goal, legacy, rule in PLANS:
        a = {s for s in legacy.split() if s in old}
        if lost := set(legacy.split()) - old:
            sys.exit(f"planta antiga inexistente: {lost}")
        b = {s for s in new if re.match("p19_(" + rule + ")" + ("$" if rule.startswith("vehicle") else ""), s)}
        if dup := (a | b) & seen:
            sys.exit(f"contada duas vezes: {dup}")
        seen |= a | b
        n = len(a) + len(b)
        low = int(goal.split("–")[0]) if goal[0].isdigit() else 0
        state = "—" if not low else "na faixa" if n >= low else f"faltam {low - n}"
        print(f"| {name} | {goal} | {len(a)} | {len(b)} | {n} | {state} |")
    if rest := schem - seen:
        sys.exit(f"plantas sem categoria: {sorted(rest)}")
    for name, goal, n, extra in [
        ("Tipos naturais", "80–120", len(natural), f"{len(registered)} registrados, {len(natural - registered)} aguardam registro"),
        ("Templates naturais", "300–500", len(templates), "arquivos NBT de mundo"),
        ("Plantas", "115–180", len(schem), f"{len(old)} antigas, {len(new)} da fase 19"),
    ]:
        low = int(goal.split("–")[0])
        print(f"| **{name}** | {goal} | | | {n} | {'na faixa' if n >= low else f'faltam {low - n}'} ({extra}) |")


if __name__ == "__main__":
    main()
