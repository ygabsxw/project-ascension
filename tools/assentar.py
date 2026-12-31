"""Assenta a construção no terreno: corta o aterro que fica sob o piso do molde.

O beard_thin usa a base do molde (minY + 1) como nível do chão, não o piso. Com o piso vários
blocos acima da base, o jogo cava o terreno em volta até a base e abre um fosso. Cortadas as
camadas de aterro, a base passa a ser o piso e a construção nasce com start_height 0: piso no
nível do terreno (ou um degrau acima, quando há água ou poço raso logo abaixo dele).

Entra aqui só o que tem, abaixo do corte, terra, pedra ou fundação maciça escondida sob o piso.
"""
from __future__ import annotations

from nbt_lib import nbt_string

# construção: camadas cortadas da base do molde (vale para todas as variantes do pool inicial)
CORTES = {
    # Fases 6 a 17
    "abandoned_data_center": 2, "aeronautics_hangar": 2, "automotive_factory": 2, "genesis_island_complex": 2,
    "genesis_monorail_quarantine": 2, "genesis_research_paddock": 2, "genesis_visitor_center": 1,
    "glacio_cryo_outpost": 2, "industrial_village": 2, "lunar_mining_colony": 2, "mars_biosphere": 2,
    "mars_colony_outpost": 3, "medieval_hamlet": 2, "mercury_solar_observatory": 2, "oil_refinery_complex": 2,
    "outer_planets_sanctuary": 2, "rail_depot": 2, "terrestrial_launch_center": 2,
    # Fase 19
    "p19_city_steel_mill": 5, "p19_genesis_safari_lodge": 2,
    "p19_genesis_valley_reserve": 4, "p19_helios_thermal_plant": 4, "p19_helios_wind_ridge": 5,
    "p19_industry_recycling_yard": 3, "p19_link_industrial": 4, "p19_link_science": 4,
    "p19_nexus_automation_foundry": 4, "p19_small_genesis_hide": 3, "p19_small_prospect_mine": 3,
    "p19_small_radio_hut": 2, "p19_small_ranger_post": 2, "p19_small_trail_shelter": 2,
    "p19_small_water_works": 1, "p19_space_mercury_crawler": 4, "p19_space_titan_extractor": 5,
    "p19_survey_camp": 2, "p19_terra_alpine_village": 6, "p19_terra_deep_dish": 6,
    "p19_terra_roadside_stop": 4, "p19_terra_rural_airfield": 4, "p19_terra_university": 4,
    "p19_terra_weather_station": 4,
}
CENTRO = "ascension:centro"
NUNCA = ("_door", "chest", "barrel", ":jigsaw", "water", "lava")
SEM_ENCAIXE = ("minecraft:jigsaw", "minecraft:air", "minecraft:cave_air", "minecraft:water", "minecraft:lava")


def corte(nome):
    """Camadas cortadas de um molde; as variantes _b e _c seguem a construção."""
    if nome in CORTES:
        return CORTES[nome]
    return CORTES.get(nome[:-2], 0) if nome.endswith(("_b", "_c")) else 0


def _e_centro(v):
    return bool(v[2]) and getattr(v[2].get("name"), "value", None) == CENTRO


def _coluna_central(canvas):
    """A coluna que o f19/spacing.py escolheria no molde inteiro. Mantê-la preserva alcance e espaçamento."""
    cx, cz = (canvas.sx - 1) / 2, (canvas.sz - 1) / 2
    notas = []
    for (x, y, z), (bloco, props, nbt) in canvas.blocks.items():
        d = max(abs(x - cx), abs(z - cz))
        if d <= 4 and not nbt and bloco not in SEM_ENCAIXE:
            notas.append(((d > 1, not bloco.startswith("minecraft:"), bool(props), d, y, x, z), (x, z)))
    return min(notas)[1] if notas else None


def assentar(nome, canvas):
    """Corta o canvas pronto e devolve quantas camadas saíram. É o último passo antes de gravar.

    O encaixe central vai para a nova base: a altura dele não muda onde a peça nasce.
    """
    k = corte(nome)
    if not k:
        return 0
    centros = [p for p, v in canvas.blocks.items() if _e_centro(v)]
    perdidos = [(p, v[0]) for p, v in canvas.blocks.items()
                if p[1] < k and p not in centros and (v[2] or any(n in v[0] for n in NUNCA))]
    if perdidos:
        raise ValueError(f"{nome}: o corte de {k} camadas perderia {perdidos[:4]}")
    if centros:
        (x, y, z), = centros
        bloco, props, nbt = canvas.blocks[x, y, z]
        if y >= k:
            centros = []
    else:
        coluna = _coluna_central(canvas)
        if coluna:
            (x, z), centros = coluna, [None]
            bloco, props = "minecraft:jigsaw", (("orientation", "up_north"),)
            nbt = {a: nbt_string(v) for a, v in dict(id="minecraft:jigsaw", pool="minecraft:empty", name=CENTRO,
                                                     target="minecraft:empty", final_state="", joint="aligned").items()}
    novos = {(a, b - k, c): v for (a, b, c), v in canvas.blocks.items() if b >= k}
    if centros:
        velho = novos.get((x, 0, z))
        if velho and velho[2]:
            raise ValueError(f"{nome}: o encaixe central cairia sobre {velho[0]} em {(x, 0, z)}")
        final = "minecraft:structure_void" if velho is None else velho[0] + (
            "[" + ",".join(f"{a}={b}" for a, b in velho[1]) + "]" if velho[1] else "")
        novos[x, 0, z] = bloco, props, {**nbt, "final_state": nbt_string(final)}
    canvas.blocks = novos
    canvas.sy -= k
    return k
