"""Identidade das organizações nas estruturas naturais (fase 18.4).

Só ocupa ar (ou água) encostado em parede cheia, perto das arcas: nenhuma parede, máquina ou arca muda.
Placas dizem o nome da sala e a regra da casa; estandartes trazem o símbolo. Nada aqui conta o final da história.
Aether não usa placas (NARRATIVE.md, seção 1): só o círculo traçado no estandarte.
"""
import json

from nbt_lib import (StructureCanvas, nbt_byte, nbt_compound, nbt_list, nbt_string,
                     TAG_COMPOUND, TAG_STRING)
from structures_p12.kit import full_block

MAX_SIGNS, MAX_BANNERS = 8, 4
OPEN = ("minecraft:air", "minecraft:cave_air", "minecraft:water")
BEHIND = {"north": (0, 1), "south": (0, -1), "east": (-1, 0), "west": (1, 0)}
TURN = ("north", "east", "south", "west")

# madeira da placa, cor do texto, cor do estandarte, desenho, regras da casa (duas linhas de até 15 letras)
STYLE = {
    "IND": ("spruce", "yellow", "yellow",
            [("flower", "black"), ("stripe_bottom", "black"), ("stripe_top", "black")],
            [("Faixa amarela:", "máquina ligada"), ("Esvazie a linha", "antes de sair"), ("Turno 3", "sem carga"),
             ("Destranque a", "porta ao sair")]),
    "HEL": ("birch", "black", "white",
            [("circle", "orange"), ("stripe_middle", "gray"), ("border", "orange")],
            [("Laranja: calor", "Ciano: água"), ("Limite de carga", "não ultrapasse"), ("Leia o medidor", "duas vezes"),
             ("Na dúvida,", "desligue")]),
    "ABY": ("warped", "white", "blue",
            [("triangles_bottom", "light_blue"), ("flow", "cyan"), ("triangles_top", "black")],
            [("Volta: siga a", "lanterna do mar"), ("Confira o ar", "antes da porta"), ("Feche a", "escotilha"),
             ("Ninguém desce", "sem dupla")]),
    "GEN": ("jungle", "white", "green",
            [("circle", "white"), ("triangle_bottom", "lime"), ("border", "orange")],
            [("Seta verde:", "saída"), ("Porte grande:", "dois portões"), ("Alimente antes", "de abrir"),
             ("Conte o rebanho", "na troca")]),
    "ATL": ("birch", "blue", "white",
            [("stripe_center", "light_blue"), ("triangle_bottom", "blue"), ("curly_border", "gray")],
            [("Listra branca:", "pista livre"), ("Luz azul:", "eclusa"), ("Lista de carga", "assine aqui"),
             ("Traje primeiro,", "porta depois")]),
    "NEX": ("dark_oak", "yellow", "gray",
            [("rhombus", "yellow"), ("circle", "gray"), ("border", "light_gray")],
            [("Cabo e setor:", "mesma cor"), ("Não desligue", "o gabinete"), ("Cópia feita?", "Anote a hora"),
             ("Porta fria:", "feche sempre")]),
    "AET": (None, None, "white",
            [("circle", "cyan"), ("curly_border", "light_gray")], []),
    "ASC": ("dark_oak", "white", "black",
            [("half_vertical_right", "gray"), ("stripe_left", "cyan"), ("stripe_bottom", "orange")],
            [("Faixa ciano:", "saída"), ("Faixa laranja:", "energia"), ("Faixa amarela:", "carga"),
             ("Dois nomes por", "chave")]),
}
SHORT = {"IND": "ASCENSION IND.", "HEL": "HELIOS", "ABY": "ABYSSAL", "GEN": "GENESIS", "ATL": "ATLAS",
         "NEX": "NEXUS", "ASC": "DIRETORIA"}

OWNER = {
    "IND": "automotive_factory industrial_village rail_depot oil_refinery_complex ocean_platform deep_mining_shaft",
    "HEL": "abandoned_nuclear_plant hydroelectric_dam mercury_solar_observatory",
    "ABY": "abyssal_research_station crashed_submarine research_vessel_wreck cargo_shipwreck "
           "coastal_lighthouse_drydock abandoned_port",
    "GEN": "genesis_visitor_center genesis_research_paddock genesis_digsite_lab genesis_island_complex "
           "genesis_aquatic_lagoon genesis_aviary_dome genesis_predator_isles genesis_monorail_quarantine",
    "ATL": "terrestrial_launch_center aeronautics_hangar orbital_relay_satellite lunar_crashed_probe "
           "lunar_mining_colony mars_colony_outpost mars_biosphere orbital_derelict orbital_shipyard_berth",
    "NEX": "abandoned_data_center",
    "AET": "medieval_hamlet submerged_atlantis_district outer_planets_sanctuary",
    "ASC": "industrial_bunker lunar_emergency_bunker deep_space_observatory",
}
ORG_OF = {sid: org for org, sids in OWNER.items() for sid in sids.split()}

# palavra na tabela de loot -> nome da sala (até 15 letras)
ROOMS = [
    ("archive", "Arquivo"), ("records", "Arquivo"), ("manifest", "Arquivo"), ("control", "Controle"),
    ("command", "Comando"), ("dispatch", "Despacho"), ("office", "Escritório"), ("admin", "Escritório"),
    ("biology", "Biologia"), ("geology", "Geologia"), ("rocks", "Geologia"), ("survey", "Topografia"),
    ("sonar", "Sonar"), ("radio", "Rádio"), ("comms", "Rádio"), ("tower", "Torre"), ("signals", "Rádio"),
    ("diving", "Mergulho"), ("cryo", "Criogenia"), ("cooling", "Resfriamento"), ("pumps", "Bombas"),
    ("turbines", "Turbinas"), ("power", "Energia"), ("fuel", "Combustível"), ("propulsion", "Propulsão"),
    ("genetics", "Genética"), ("quarantine", "Quarentena"), ("aviary", "Aviário"), ("lagoon", "Aquático"),
    ("fossil", "Fósseis"), ("vet", "Veterinária"), ("medic", "Enfermaria"), ("visitor", "Recepção"),
    ("entry", "Recepção"), ("guard", "Guarda"), ("security", "Guarda"), ("armory", "Guarda"),
    ("crew", "Alojamento"), ("berth", "Alojamento"), ("mess", "Refeitório"), ("food", "Refeitório"),
    ("canteen", "Refeitório"), ("galley", "Refeitório"), ("dining", "Refeitório"), ("rations", "Mantimentos"),
    ("supplies", "Mantimentos"), ("stores", "Mantimentos"), ("harvest", "Estufa"), ("seeds", "Estufa"),
    ("garden", "Estufa"), ("crops", "Estufa"), ("botany", "Botânica"), ("lab", "Laboratório"),
    ("cargo", "Carga"), ("freight", "Carga"), ("luggage", "Bagagem"), ("packing", "Embalagem"),
    ("customs", "Alfândega"), ("workshop", "Oficina"), ("tools", "Ferramentas"), ("service", "Manutenção"),
    ("engineering", "Engenharia"), ("parts", "Peças"), ("salvage", "Peças"), ("drill", "Perfuração"),
    ("driver", "Cabine"), ("hoist", "Guincho"), ("flight", "Heliponto"), ("launch", "Lançamento"),
    ("press", "Prensas"), ("data_center", "Servidores"), ("factory", "Montagem"), ("core", "Setor interno"),
    ("vault", "Reserva"), ("tickets", "Bilheteria"), ("passenger", "Embarque"), ("hangar", "Hangar"),
]


def room_name(table: str) -> str:
    key = table.split("/")[-1]
    return next((label for word, label in ROOMS if word in key), "Setor")


def _sign_nbt(lines, color):
    def side(texts):
        return nbt_compound({
            "messages": nbt_list(TAG_STRING, [nbt_string(json.dumps(t, ensure_ascii=False)) for t in texts]),
            "color": nbt_string(color), "has_glowing_text": nbt_byte(0),
        })
    return {"id": nbt_string("minecraft:sign"), "is_waxed": nbt_byte(1),
            "front_text": side(lines), "back_text": side([""] * 4)}


def _banner_nbt(patterns):
    return {"id": nbt_string("minecraft:banner"), "patterns": nbt_list(TAG_COMPOUND, [
        nbt_compound({"pattern": nbt_string(f"minecraft:{p}"), "color": nbt_string(c)}) for p, c in patterns])}


def _name(canvas, pos):
    entry = canvas.blocks.get(pos)
    return entry[0] if entry else None


def _wall_spot(canvas, pos, facing):
    """Ar explícito com parede cheia atrás e passagem livre na frente."""
    x, y, z = pos
    dx, dz = BEHIND[facing]
    back, front = _name(canvas, (x + dx, y, z + dz)), _name(canvas, (x - dx, y, z - dz))
    return _name(canvas, pos) in OPEN and back is not None and full_block(back) and front in OPEN


def _near(chest, facing, reach):
    """Posições perto da arca, da mais próxima para a mais distante, em ordem estável."""
    x, y, z = chest
    faces = [facing] + [f for f in TURN if f != facing]
    cells = [(abs(a) + abs(b) + abs(h - 1), faces.index(f), h, a, b, f)
             for a in range(-reach, reach + 1) for b in range(-reach, reach + 1) for h in (1, 2) for f in faces]
    for _, _, h, a, b, f in sorted(cells):
        yield (x + a, y + h, z + b), f


def apply_identity(sid: str, loc: str, canvas: StructureCanvas) -> tuple[int, int]:
    """Coloca placas e estandartes. Devolve quantos de cada."""
    org = ORG_OF.get(sid)
    if not org:
        return 0, 0
    wood, ink, cloth, patterns, rules = STYLE[org]
    chests = []
    for pos, (block, props, nbt) in sorted(canvas.blocks.items()):
        if block == "minecraft:chest" and nbt and "LootTable" in nbt:
            chests.append((pos, dict(props).get("facing", "north"), nbt["LootTable"].value))
    signs = banners = 0
    used: list[tuple[int, int, int]] = []
    seen_rooms = set()
    # Preserva as placas e os estandartes publicados quando as máquinas saem da frente.
    reserved = {"aeronautics_hangar": (44, 4, 4), "industrial_village_b": (5, 10, 11),
                "research_vessel_wreck_a": (56, 14, 10)}.get(loc)

    def free(pos, gap):
        return all(abs(pos[0] - u[0]) + abs(pos[1] - u[1]) + abs(pos[2] - u[2]) > gap for u in used)

    def wet(pos):
        return {"waterlogged": "true" if _name(canvas, pos) == "minecraft:water" else "false"}

    for index, (chest, facing, table) in enumerate(chests):
        room = room_name(table)
        if wood and signs < MAX_SIGNS and (room, chest[1]) not in seen_rooms:
            for pos, face in _near(chest, facing, 3):
                if pos != reserved and _wall_spot(canvas, pos, face) and free(pos, 1):
                    rule = rules[(index + sum(map(ord, loc))) % len(rules)]
                    canvas.set(*pos, f"minecraft:{wood}_wall_sign", {"facing": face, **wet(pos)},
                               _sign_nbt([SHORT[org], room, *rule], ink))
                    used.append(pos)
                    seen_rooms.add((room, chest[1]))
                    signs += 1
                    break
        if banners < MAX_BANNERS and banners * 2 <= index:
            for pos, face in _near(chest, facing, 4):
                below = (pos[0], pos[1] - 1, pos[2])
                # estandarte não aceita água: só em ar, com o bloco de baixo livre para o pano
                if (pos != reserved and pos[1] == chest[1] + 2 and _name(canvas, pos) in OPEN[:2] and _name(canvas, below) in OPEN[:2]
                        and _wall_spot(canvas, pos, face) and free(pos, 1) and free(below, 0)):
                    canvas.set(*pos, f"minecraft:{cloth}_wall_banner", {"facing": face}, _banner_nbt(patterns))
                    used += [pos, below]
                    banners += 1
                    break
    return signs, banners
