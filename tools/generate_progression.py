#!/usr/bin/env python3
"""Deterministic progression generator:
Reads pack/progression/eras.json and generates:
1. pack/kubejs/data/ascension/chapters/stages/era_2.json .. era_10.json (Chapters 1.8)
2. pack/config/ProjectE/custom_emc.json (ProjectE PE1.1.0)
3. pack/kubejs/data/neoforge/loot_modifiers/global_loot_modifiers.json + loot modifiers + bonus chest loot tables
4. pack/config/ftbquests/quests/{data.snbt,chapter_groups.snbt,chapters/era_progression_mvp.snbt}
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "pack"
KUBEJS_DATA = PACK / "kubejs" / "data"
FTBQ = PACK / "config" / "ftbquests" / "quests"


def fid(semantic_key: str) -> str:
    """Deterministic positive signed-64-bit 16-hex uppercase ID for FTB Quests (first nibble in 1..7)."""
    h = hashlib.sha256(f"ascension.ftbq.{semantic_key}".encode("utf-8")).hexdigest()[:16].upper()
    first = str((int(h[0], 16) % 7) + 1)
    return first + h[1:]


def snbt_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def snbt_text(s: str) -> str:
    """Texto visível: o FTB Quests lê & como código de cor, então o & literal sai escapado."""
    return snbt_str(s.replace("&", "\\&"))


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def generate_chapters(spec):
    stages_dir = KUBEJS_DATA / "ascension" / "chapters" / "stages"
    stages_dir.mkdir(parents=True, exist_ok=True)
    # Anti-frustration defaults per PROGRESSION.md:
    # - Player may pick up/store early loot (preventPickup=false, dropFromInventory=false)
    # - Player can see upcoming requirements in JEI (hideInJei=false)
    # - Server enforces craft and early use restrictions (preventCraft/preventStationCraft/preventUse=true)
    base_restrictions = {
        "preventPickup": False,
        "dropFromInventory": False,
        "preventCraft": True,
        "preventStationCraft": True,
        "preventUse": True,
        "preventTransfer": False,
        "preventTravel": False,
        "hideInJei": False,
    }
    count = 0
    for era in spec["eras"]:
        if not era["gated_items"]:
            continue
        stage_name = era["id"]
        obj = {
            "restrictions": base_restrictions,
            "items": era["gated_items"],
        }
        write_json(stages_dir / f"{stage_name}.json", obj)
        count += 1
    print(f"Generated {count} Chapters 1.8 stage files in {stages_dir.relative_to(ROOT)}")


def generate_projecte_emc(spec):
    # Remove any old pe_custom_conversions file (PE1.1.0 uses custom_emc.json for emc=0 exclusions)
    old_conv = KUBEJS_DATA / "ascension" / "pe_custom_conversions" / "ascension_emc_policy.json"
    if old_conv.exists():
        old_conv.unlink()
    if old_conv.parent.is_dir() and not any(old_conv.parent.iterdir()):
        old_conv.parent.rmdir()

    emc_path = PACK / "config" / "ProjectE" / "custom_emc.json"
    entries = [
        {"id": item_id, "emc": 0}
        for item_id in spec["emc_exclusions"]
    ]
    values = spec["emc_values"]
    if set(values).intersection(spec["emc_exclusions"]) or any(v <= 0 for v in values.values()):
        raise ValueError("Política de EMC contraditória")
    entries.extend({"id": key, "emc": value} for key, value in values.items())
    policy = {
        "comment": "Project Ascension — Fase 7. Apenas materiais comuns e combustíveis têm EMC positivo.",
        "entries": entries,
    }
    write_json(emc_path, policy)
    print(f"Generated ProjectE custom_emc.json ({len(entries)} entries) at {emc_path.relative_to(ROOT)}")


def generate_loot_integration():
    # Additive NeoForge Global Loot Modifiers (neoforge:add_table) — never overwrite upstream loot tables!
    glm_specs = [
        (
            "ocean_exploration_loot",
            "ascension:chests/ocean_bonus",
            [
                "betteroceanmonuments:chests/upper_side_chamber",
                "dungeons_arise_seven_seas:chests/corsair_corvette/corsair_corvette_treasure",
                "dungeons_arise_seven_seas:chests/corsair_corvette/corsair_corvette_normal",
                "underwater_village:chests/underwatervillage_loot_common",
            ],
            {
                "type": "minecraft:chest",
                "pools": [
                    {
                        "rolls": 1,
                        "entries": [
                            {"type": "minecraft:item", "name": "ascension:abyssal_catalyst", "weight": 35},
                            {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 20},
                            {"type": "minecraft:empty", "weight": 45},
                        ],
                    }
                ],
            },
        ),
        (
            "moon_exploration_loot",
            "ascension:chests/moon_bonus",
            [
                "ad_astra:chests/dungeon/moon/dungeon_chest",
                "ad_astra:chests/dungeon/moon/large_dungeon_chest",
                "ad_astra:chests/village/moon/blacksmith",
            ],
            {
                "type": "minecraft:chest",
                "pools": [
                    {
                        "rolls": 1,
                        "entries": [
                            {"type": "minecraft:item", "name": "ascension:lunar_sample", "weight": 45},
                            {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 25},
                            {"type": "minecraft:empty", "weight": 30},
                        ],
                    }
                ],
            },
        ),
        (
            "mars_exploration_loot",
            "ascension:chests/mars_bonus",
            [
                "ad_astra:chests/temple/mars/temple",
            ],
            {
                "type": "minecraft:chest",
                "pools": [
                    {
                        "rolls": 1,
                        "entries": [
                            {"type": "minecraft:item", "name": "ascension:martian_sample", "weight": 55},
                            {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 25},
                            {"type": "minecraft:empty", "weight": 20},
                        ],
                    }
                ],
            },
        ),
        (
            "ancient_ruins_loot",
            "ascension:chests/ruins_bonus",
            [
                "dungeons_arise:chests/abandoned_temple/abandoned_temple_top",
                "dungeons_arise:chests/aviary/aviary_treasure",
                "adastraplanets:chests/abandoned_camp/callisto",
                "jurassicreborn:structure/geneticist_house",
                "jurassicreborn:structure/visitor_centre/control_room",
            ],
            {
                "type": "minecraft:chest",
                "pools": [
                    {
                        "rolls": 1,
                        "entries": [
                            {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 35},
                            {"type": "minecraft:empty", "weight": 65},
                        ],
                    }
                ],
            },
        ),
    ]

    write_json(
        KUBEJS_DATA / "neoforge" / "loot_modifiers" / "global_loot_modifiers.json",
        {"replace": False, "entries": [f"ascension:{name}" for name, _, _, _ in glm_specs]},
    )

    for name, table_id, target_tables, loot_table in glm_specs:
        modifier = {
            "type": "neoforge:add_table",
            "conditions": [
                {
                    "condition": "minecraft:any_of",
                    "terms": [
                        {"condition": "neoforge:loot_table_id", "loot_table_id": lt}
                        for lt in target_tables
                    ],
                }
            ],
            "table": table_id,
        }
        write_json(KUBEJS_DATA / "ascension" / "loot_modifiers" / f"{name}.json", modifier)
        table_rel = table_id.split(":", 1)[1]
        write_json(KUBEJS_DATA / "ascension" / "loot_table" / f"{table_rel}.json", loot_table)

    print(f"Generated {len(glm_specs)} additive NeoForge loot modifiers + bonus chest loot tables")


def render_task(t):
    lines = ["\t\t\t\t{"]
    lines.append(f'\t\t\t\t\tid: "{t["id"]}"')
    if t["type"] == "item":
        lines.append("\t\t\t\t\titem: { count: 1, id: " + snbt_str(t["item"]) + " }")
        if t.get("count", 1) > 1:
            lines.append(f'\t\t\t\t\tcount: {t["count"]}L')
    elif t["type"] == "dimension":
        lines.append(f'\t\t\t\t\tdimension: {snbt_str(t["dimension"])}')
    lines.append(f'\t\t\t\t\ttype: "{t["type"]}"')
    lines.append("\t\t\t\t}")
    return "\n".join(lines)


def render_reward(r):
    lines = ["\t\t\t\t{"]
    if r.get("auto"):
        lines.append(f'\t\t\t\t\tauto: "{r["auto"]}"')
    lines.append(f'\t\t\t\t\tid: "{r["id"]}"')
    if r["type"] == "gamestage":
        lines.append(f'\t\t\t\t\tstage: {snbt_str(r["stage"])}')
        lines.append("\t\t\t\t\tteam_reward: true")
    elif r["type"] == "command":
        lines.append(f'\t\t\t\t\tcommand: {snbt_str(r["command"])}')
        lines.append("\t\t\t\t\televate_perms: true")
        lines.append("\t\t\t\t\tsilent: true")
        lines.append("\t\t\t\t\tteam_reward: true")
    elif r["type"] == "item":
        lines.append(f'\t\t\t\t\titem: {{ count: {r.get("count", 1)}, id: {snbt_str(r["item"])} }}')
        if r.get("team_reward"):
            lines.append("\t\t\t\t\tteam_reward: true")
    elif r["type"] == "xp":
        lines.append(f'\t\t\t\t\txp: {r["xp"]}')
    lines.append(f'\t\t\t\t\ttype: "{r["type"]}"')
    lines.append("\t\t\t\t}")
    return "\n".join(lines)


def generate_ftb_quests(spec):
    FTBQ.mkdir(parents=True, exist_ok=True)
    (FTBQ / "chapters").mkdir(parents=True, exist_ok=True)

    grp_id = fid("group.main_campaign")
    ch_id = fid("chapter.era_progression_mvp")

    # 1. data.snbt
    data_snbt = """{
\tdefault_autoclaim_rewards: "disabled"
\tdefault_consume_items: false
\tdefault_quest_disable_jei: false
\tdefault_quest_shape: "circle"
\tdefault_reward_team: false
\tdetection_delay: 20
\tdisable_gui: false
\tdrop_book_on_death: false
\tdrop_loot_crates: false
\temergency_items_cooldown: 300
\tfallback_locale: "en_us"
\tgrid_scale: 0.5d
\tlock_message: ""
\tloot_crate_no_drop: {
\t\tboss: 0
\t\tmonster: 600
\t\tpassive: 4000
\t}
\tpause_game: false
\tprogression_mode: "linear"
\tshow_lock_icons: true
\tverify_on_load: true
\tversion: 13
}
"""
    (FTBQ / "data.snbt").write_text(data_snbt, encoding="utf-8", newline="\n")

    # 2. chapter_groups.snbt
    groups_snbt = f"""{{
\tchapter_groups: [
\t\t{{
\t\t\tid: "{grp_id}"
\t\t\ttitle: "Campanha Principal — Dez Eras"
\t\t}}
\t]
}}
"""
    (FTBQ / "chapter_groups.snbt").write_text(groups_snbt, encoding="utf-8", newline="\n")

    # 3. Build 20 MVP quests: 10 Era Milestones + 10 key alternative-route / subtrack quests
    def qid(k):
        return fid(f"quest.{k}")

    quests = [
        # --- ERA I ---
        {
            "key": "era_1",
            "x": 0.0, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era I — Pedra: Primeiras Ferramentas",
            "subtitle": "Começo rápido sem grind primitivo",
            "desc": [
                "Bem-vindo ao Project Ascension! Sobreviva à primeira noite, organize sua equipe no FTB Teams e crie sua primeira Picareta de Ferro (Iron Pickaxe).",
                "Decoração, mochilas (Sophisticated Backpacks), FTB Ultimine e exploração básica ficam liberados desde o início.",
                "Ao concluir este marco, toda a sua equipe desbloqueia a Era II (estágio ascension:era_2)."
            ],
            "deps": [],
            "tasks": [{"id": fid("t.era_1"), "type": "item", "item": "minecraft:iron_pickaxe"}],
            "rewards": [
                {"id": fid("r.era_1.stage"), "type": "gamestage", "stage": "ascension:era_2", "auto": "invisible"},
                {"id": fid("r.era_1.xp"), "type": "xp", "xp": 100},
                {"id": fid("r.era_1.item"), "type": "item", "item": "minecraft:torch", "count": 16},
            ],
        },
        # --- ERA II + 2 Alternative Routes ---
        {
            "key": "era_2_route_create",
            "x": 2.0, "y": -1.5, "shape": "rsquare", "optional": True,
            "title": "Rota A (Era II): Metalurgia Create",
            "subtitle": "Caminho cinético (Andesite Alloy e Brass Casing)",
            "desc": [
                "Produza revestimento de latão (Create Brass Casing) para fabricar o Conjunto Mecânico pela rota Create.",
                "Pesquise 'ascension:mechanical_assembly' no JEI para ver ambas as rotas."
            ],
            "deps": [qid("era_1")],
            "tasks": [{"id": fid("t.era_2_a"), "type": "item", "item": "create:brass_casing"}],
            "rewards": [{"id": fid("r.era_2_a.xp"), "type": "xp", "xp": 75}],
        },
        {
            "key": "era_2_route_industrial",
            "x": 2.0, "y": 1.5, "shape": "rsquare", "optional": True,
            "title": "Rota B (Era II): Metalurgia Industrial",
            "subtitle": "Caminho IE/MI (Aço, Bronze e Component Iron)",
            "desc": [
                "Prefere engenharia pesada? Construa um Componente Mecânico de Ferro (Immersive Engineering Iron Mechanical Component) para fabricar o Conjunto Mecânico sem exigir Create."
            ],
            "deps": [qid("era_1")],
            "tasks": [{"id": fid("t.era_2_b"), "type": "item", "item": "immersiveengineering:component_iron"}],
            "rewards": [{"id": fid("r.era_2_b.xp"), "type": "xp", "xp": 75}],
        },
        {
            "key": "era_2",
            "x": 3.5, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era II — Metais: Conjunto Mecânico",
            "subtitle": "Marco mecânico (aceita Rota A ou Rota B)",
            "desc": [
                "Fabrique um Conjunto Mecânico (ascension:mechanical_assembly) escolhendo a rota Create OU a rota Industrial (IE/MI).",
                "Desbloqueia a Era III (ascension:era_3) para toda a equipe."
            ],
            "deps": [qid("era_1")],
            "tasks": [{"id": fid("t.era_2"), "type": "item", "item": "ascension:mechanical_assembly"}],
            "rewards": [
                {"id": fid("r.era_2.stage"), "type": "gamestage", "stage": "ascension:era_3", "auto": "invisible"},
                {"id": fid("r.era_2.xp"), "type": "xp", "xp": 150},
            ],
        },
        # --- ERA III + 2 Alternative Routes ---
        {
            "key": "era_3_route_create",
            "x": 5.5, "y": -1.5, "shape": "rsquare", "optional": True,
            "title": "Rota A (Era III): Alternador Create",
            "subtitle": "Converta força cinética (SU) em energia elétrica (FE)",
            "desc": [
                "Use Create Crafts & Additions para montar um Alternador (createaddition:alternator) acionado por roda d'água ou motor."
            ],
            "deps": [qid("era_2")],
            "tasks": [{"id": fid("t.era_3_a"), "type": "item", "item": "createaddition:alternator"}],
            "rewards": [{"id": fid("r.era_3_a.xp"), "type": "xp", "xp": 100}],
        },
        {
            "key": "era_3_route_ie",
            "x": 5.5, "y": 1.5, "shape": "rsquare", "optional": True,
            "title": "Rota B (Era III): Dínamo Industrial",
            "subtitle": "Geração elétrica via Immersive Engineering / Powah",
            "desc": [
                "Construa um Dínamo Cinético (immersiveengineering:dynamo) e bobinas de baixa tensão para gerar FE diretamente."
            ],
            "deps": [qid("era_2")],
            "tasks": [{"id": fid("t.era_3_b"), "type": "item", "item": "immersiveengineering:dynamo"}],
            "rewards": [{"id": fid("r.era_3_b.xp"), "type": "xp", "xp": 100}],
        },
        {
            "key": "era_3",
            "x": 7.0, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era III — Mecânica: Núcleo Elétrico",
            "subtitle": "Marco elétrico — abre energia FE e Alquimia inicial",
            "desc": [
                "Fabrique o Núcleo Elétrico (ascension:electrical_core) usando Create Crafts & Additions OU Immersive Engineering/Powah.",
                "Desbloqueia a Era IV (ascension:era_4), incluindo a Pedra Filosofal do ProjectE."
            ],
            "deps": [qid("era_2")],
            "tasks": [{"id": fid("t.era_3"), "type": "item", "item": "ascension:electrical_core"}],
            "rewards": [
                {"id": fid("r.era_3.stage"), "type": "gamestage", "stage": "ascension:era_4", "auto": "invisible"},
                {"id": fid("r.era_3.xp"), "type": "xp", "xp": 200},
            ],
        },
        # --- ERA IV + Alquimia Subtrack ---
        {
            "key": "era_4_alchemy",
            "x": 9.0, "y": 1.75, "shape": "diamond", "optional": True,
            "title": "Alquimia Balanceada: Pedra Filosofal",
            "subtitle": "ProjectE integrado à Era Elétrica",
            "desc": [
                "Com a Era IV liberada, crie a Pedra Filosofal (projecte:philosophers_stone) usando o Núcleo Elétrico.",
                "Materiais comuns possuem EMC; marcos de era, metais espaciais e itens endgame ficam sem EMC para preservar a engenharia."
            ],
            "deps": [qid("era_3")],
            "tasks": [{"id": fid("t.era_4_pe"), "type": "item", "item": "projecte:philosophers_stone"}],
            "rewards": [{"id": fid("r.era_4_pe.xp"), "type": "xp", "xp": 150}],
        },
        {
            "key": "era_4",
            "x": 10.0, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era IV — Elétrica: Processador Digital",
            "subtitle": "Rotas Mekanism, Modern Industrialization ou Oritech",
            "desc": [
                "Escolha sua plataforma industrial favorita — Mekanism, Modern Industrialization ou Oritech + Ender IO — para construir o Processador Digital (ascension:digital_processor).",
                "Dica: Chips de Telemetria Antigos encontrados em ruínas oferecem uma receita alternativa acelerada.",
                "Desbloqueia a Era V (ascension:era_5) e a Mesa de Transmutação."
            ],
            "deps": [qid("era_3")],
            "tasks": [{"id": fid("t.era_4"), "type": "item", "item": "ascension:digital_processor"}],
            "rewards": [
                {"id": fid("r.era_4.stage"), "type": "gamestage", "stage": "ascension:era_5", "auto": "invisible"},
                {"id": fid("r.era_4.xp"), "type": "xp", "xp": 250},
            ],
        },
        # --- ERA V + AE2 / RS Routes ---
        {
            "key": "era_5_route_ae2",
            "x": 12.0, "y": -1.5, "shape": "rsquare", "optional": True,
            "title": "Rota A (Era V): Rede ME (AE2)",
            "subtitle": "Armazenamento digital e autocrafting por canais",
            "desc": [
                "Monte um Controlador ME (ae2:controller) e processadores de engenharia para avançar pela rota Applied Energistics 2."
            ],
            "deps": [qid("era_4")],
            "tasks": [{"id": fid("t.era_5_a"), "type": "item", "item": "ae2:controller"}],
            "rewards": [{"id": fid("r.era_5_a.xp"), "type": "xp", "xp": 150}],
        },
        {
            "key": "era_5_route_rs",
            "x": 12.0, "y": 1.5, "shape": "rsquare", "optional": True,
            "title": "Rota B (Era V): Refined Storage",
            "subtitle": "Armazenamento digital direto sem canais",
            "desc": [
                "Prefere logística simplificada? Construa um Controlador RS (refinedstorage:controller) e processadores avançados."
            ],
            "deps": [qid("era_4")],
            "tasks": [{"id": fid("t.era_5_b"), "type": "item", "item": "refinedstorage:controller"}],
            "rewards": [{"id": fid("r.era_5_b.xp"), "type": "xp", "xp": 150}],
        },
        {
            "key": "era_5",
            "x": 13.5, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era V — Digital: Controlador Industrial",
            "subtitle": "Logística automatizada (AE2 ou RS)",
            "desc": [
                "Fabrique o Controlador Industrial (ascension:industrial_controller) integrando seu sistema AE2 ou Refined Storage.",
                "Desbloqueia a Era VI (ascension:era_6), reatores, Bancada NASA e o primeiro foguete."
            ],
            "deps": [qid("era_4")],
            "tasks": [{"id": fid("t.era_5"), "type": "item", "item": "ascension:industrial_controller"}],
            "rewards": [
                {"id": fid("r.era_5.stage"), "type": "gamestage", "stage": "ascension:era_6", "auto": "invisible"},
                {"id": fid("r.era_5.xp"), "type": "xp", "xp": 300},
            ],
        },
        # --- ERA VI + Ocean Subtrack + First Rocket ---
        {
            "key": "ocean_pressure_alloy",
            "x": 15.5, "y": 2.0, "shape": "diamond", "optional": True,
            "title": "Exploração Oceânica: Liga de Pressão",
            "subtitle": "Monumentos, Seven Seas, Underwater Village ou rota marítima",
            "desc": [
                "Recupere um Catalisador Abissal (ascension:abyssal_catalyst) em baús oceânicos ou fabrique-o usando equipamentos do Create Deep Seas e Coração do Mar.",
                "Combine-o em Liga de Pressão (ascension:pressure_alloy) para equipamentos abissais e o marco final."
            ],
            "deps": [qid("era_5")],
            "tasks": [{"id": fid("t.ocean"), "type": "item", "item": "ascension:pressure_alloy"}],
            "rewards": [{"id": fid("r.ocean.xp"), "type": "xp", "xp": 250}],
        },
        {
            "key": "era_6",
            "x": 16.5, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era VI — Nuclear: Controlador Aeroespacial",
            "subtitle": "100% na Terra — abre a corrida espacial sem exigir megareator",
            "desc": [
                "Produza o Controlador Aeroespacial (ascension:aerospace_controller) via Mekanism Fissão OU Extreme Reactors + Powah + PneumaticCraft.",
                "Todos os insumos existem na Terra! Em seguida, use-o na Bancada NASA (ad_astra:nasa_workbench) para construir o Foguete Tier 1.",
                "Desbloqueia a Era VII (ascension:era_7) para toda a equipe."
            ],
            "deps": [qid("era_5")],
            "tasks": [{"id": fid("t.era_6"), "type": "item", "item": "ascension:aerospace_controller"}],
            "rewards": [
                {"id": fid("r.era_6.stage"), "type": "gamestage", "stage": "ascension:era_7", "auto": "invisible"},
                {"id": fid("r.era_6.xp"), "type": "xp", "xp": 400},
            ],
        },
        {
            "key": "era_6_first_rocket",
            "x": 18.0, "y": -1.5, "shape": "rsquare",
            "title": "Primeiro Foguete (Tier 1)",
            "subtitle": "Prepare combustível, oxigênio, traje e plataforma de lançamento",
            "desc": [
                "Construa a Bancada NASA (ad_astra:nasa_workbench) e o Foguete Tier 1 (ad_astra:tier_1_rocket). Leve Plataforma de Lançamento (Launch Pad) e combustível reserva para garantir retorno seguro da Lua!"
            ],
            "deps": [qid("era_6")],
            "tasks": [
                {"id": fid("t.rocket.wb"), "type": "item", "item": "ad_astra:nasa_workbench"},
                {"id": fid("t.rocket.t1"), "type": "item", "item": "ad_astra:tier_1_rocket"},
            ],
            "rewards": [
                {"id": fid("r.rocket.xp"), "type": "xp", "xp": 300},
                {"id": fid("r.rocket.pad"), "type": "item", "item": "ad_astra:launch_pad", "count": 1},
            ],
        },
        # --- ERA VII ---
        {
            "key": "era_7_moon_landing",
            "x": 19.5, "y": -1.5, "shape": "rsquare",
            "title": "Pouso Lunar",
            "subtitle": "Alcance a superfície da Lua (ad_astra:moon)",
            "desc": [
                "Decole com seu Foguete Tier 1 e pouse na Lua! Colete Desh e Pedra Lunar (ou saqueie dungeons lunares) para montar sua Amostra Lunar."
            ],
            "deps": [qid("era_6_first_rocket")],
            "tasks": [{"id": fid("t.moon_dim"), "type": "dimension", "dimension": "ad_astra:moon"}],
            "rewards": [{"id": fid("r.moon_dim.xp"), "type": "xp", "xp": 350}],
        },
        {
            "key": "era_7",
            "x": 20.0, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era VII — Espacial: Farol Orbital",
            "subtitle": "Traga amostra da Lua ou de Marte e libere automação",
            "desc": [
                "Monte o Farol Orbital (ascension:orbital_beacon) com Amostra Lunar (Desh) OU Amostra Marciana (Ostrum).",
                "A partir de agora, sua Amostra Lunar/Marciana permite automatizar Desh e Ostrum em base terrestre sem repetir viagens manuais!",
                "Desbloqueia a Era VIII (ascension:era_8), Wyvern Core e foguetes interplanetários."
            ],
            "deps": [qid("era_6")],
            "tasks": [{"id": fid("t.era_7"), "type": "item", "item": "ascension:orbital_beacon"}],
            "rewards": [
                {"id": fid("r.era_7.stage"), "type": "gamestage", "stage": "ascension:era_8", "auto": "invisible"},
                {"id": fid("r.era_7.xp"), "type": "xp", "xp": 500},
            ],
        },
        # --- ERA VIII ---
        {
            "key": "era_8",
            "x": 23.0, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era VIII — Interplanetária: Núcleo Quântico",
            "subtitle": "Calorite, Draconic Wyvern e circuitos avançados",
            "desc": [
                "Combine Calorite, Núcleo Wyvern (draconicevolution:wyvern_core), Farol Orbital e circuitos de ponta (Mekanism Ultimate OU Modern Industrialization Digital) no Núcleo Quântico (ascension:quantum_core).",
                "Desbloqueia a Era IX (ascension:era_9), núcleos Awakened/Chaotic e planetas externos."
            ],
            "deps": [qid("era_7")],
            "tasks": [{"id": fid("t.era_8"), "type": "item", "item": "ascension:quantum_core"}],
            "rewards": [
                {"id": fid("r.era_8.stage"), "type": "gamestage", "stage": "ascension:era_9", "auto": "invisible"},
                {"id": fid("r.era_8.xp"), "type": "xp", "xp": 750},
            ],
        },
        # --- ERA IX ---
        {
            "key": "era_9",
            "x": 26.0, "y": 0.0, "shape": "hexagon", "size": 1.25,
            "title": "Era IX — Cósmica: Matriz Cósmica",
            "subtitle": "Antimatéria ou Oritech + Draconic Awakened + Red Matter",
            "desc": [
                "Integre Draconic Awakened Core, Red Matter e Núcleo Quântico com Antimatéria (Mekanism) OU Compensador de Heisenberg (Oritech) para forjar a Matriz Cósmica (ascension:cosmic_matrix).",
                "Desbloqueia a Era X (ascension:era_10) — o ápice da campanha."
            ],
            "deps": [qid("era_8")],
            "tasks": [{"id": fid("t.era_9"), "type": "item", "item": "ascension:cosmic_matrix"}],
            "rewards": [
                {"id": fid("r.era_9.stage"), "type": "gamestage", "stage": "ascension:era_10", "auto": "invisible"},
                {"id": fid("r.era_9.xp"), "type": "xp", "xp": 1000},
            ],
        },
        # --- ERA X ---
        {
            "key": "era_10",
            "x": 29.0, "y": 0.0, "shape": "gear", "size": 1.5,
            "title": "Era X — Ascensão: Núcleo de Ascensão",
            "subtitle": "Objetivo final original do Project Ascension",
            "desc": [
                "Forje o Núcleo de Ascensão (ascension:ascension_core) unindo sua infraestrutura cósmica, oceânica e espacial — pela rota Draconic Chaotic + Crystal Matrix OU pela rota Re:Avaritia Infinity.",
                "Concluir este marco encerra a campanha principal sem exigir completar todas as trilhas opcionais!"
            ],
            "deps": [qid("era_9")],
            "tasks": [{"id": fid("t.era_10"), "type": "item", "item": "ascension:ascension_core"}],
            "rewards": [
                {"id": fid("r.era_10.xp"), "type": "xp", "xp": 2500},
            ],
        },
    ]

    q_blocks = []
    for q in quests:
        extra_rewards = []
        for r in q["rewards"]:
            if r["type"] == "gamestage":
                extra_rewards.append({
                    "id": fid(f"r.{q['key']}.chapters"),
                    "type": "command",
                    "command": f"/chapters add @s {r['stage']}",
                    "auto": "invisible",
                })
        q["rewards"] = q["rewards"] + extra_rewards
        lines = ["\t\t{"]
        if q["deps"]:
            deps_str = ", ".join(f'"{d}"' for d in q["deps"])
            lines.append(f"\t\t\tdependencies: [{deps_str}]")
        lines.append("\t\t\tdescription: [")
        for dl in q["desc"]:
            lines.append(f"\t\t\t\t{snbt_text(dl)}")
        lines.append("\t\t\t]")
        lines.append(f'\t\t\tid: "{qid(q["key"])}"')
        if q.get("optional"):
            lines.append("\t\t\toptional: true")
        lines.append("\t\t\trewards: [")
        for r in q["rewards"]:
            lines.append(render_reward(r))
        lines.append("\t\t\t]")
        lines.append(f'\t\t\tshape: "{q["shape"]}"')
        if q.get("size"):
            lines.append(f'\t\t\tsize: {q["size"]}d')
        lines.append(f'\t\t\tsubtitle: {snbt_text(q["subtitle"])}')
        lines.append("\t\t\ttasks: [")
        for t in q["tasks"]:
            lines.append(render_task(t))
        lines.append("\t\t\t]")
        lines.append(f'\t\t\ttitle: {snbt_text(q["title"])}')
        lines.append(f'\t\t\tx: {q["x"]}d')
        lines.append(f'\t\t\ty: {q["y"]}d')
        lines.append("\t\t}")
        q_blocks.append("\n".join(lines))

    chapter_snbt = (
        "{\n"
        '\tdefault_hide_dependency_lines: false\n'
        '\tdefault_quest_shape: "rsquare"\n'
        '\tfilename: "era_progression_mvp"\n'
        f'\tgroup: "{grp_id}"\n'
        '\ticon: { id: "ascension:ascension_core" }\n'
        f'\tid: "{ch_id}"\n'
        '\torder_index: 0\n'
        '\tquest_links: [ ]\n'
        '\tquests: [\n'
        + "\n".join(q_blocks)
        + "\n\t]\n"
        '\tsubtitle: ["Da Era da Pedra ao Núcleo de Ascensão — marcos compartilhados por equipe"]\n'
        '\ttitle: "Progressão das Dez Eras (MVP)"\n'
        "}\n"
    )
    (FTBQ / "chapters" / "era_progression_mvp.snbt").write_text(chapter_snbt, encoding="utf-8", newline="\n")
    print(f"Generated FTB Quests MVP ({len(quests)} quests) in {FTBQ.relative_to(ROOT)}")


def main():
    spec = json.loads((PACK / "progression" / "eras.json").read_text(encoding="utf-8"))
    generate_chapters(spec)
    generate_projecte_emc(spec)
    generate_loot_integration()
    # Phase 5 expanded PT-BR quest book (preserves all Phase 4 deterministic milestone IDs)
    from generate_questbook import generate_questbook
    generate_questbook()


if __name__ == "__main__":
    main()
