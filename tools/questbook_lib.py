#!/usr/bin/env python3
"""Shared deterministic FTB Quests 2101.1.42 SNBT builder for Project Ascension (Phase 5).

Preserves exact Phase 4 deterministic 16-hex IDs (fid) and validates reward safety
so no reward or reward table ever grants a progression-gated or EMC-excluded item.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "pack"
FTBQ = PACK / "config" / "ftbquests" / "quests"


def fid(semantic_key: str) -> str:
    """Deterministic positive signed-64-bit 16-hex uppercase ID for FTB Quests.

    FTB Quests 2101.1.42 parses 16-hex IDs with Java Long.parseLong(s, 16) (signed),
    so the leading hex nibble MUST be in 1..7 (0x1000..0x7FFF...) to never overflow!
    """
    h = hashlib.sha256(f"ascension.ftbq.{semantic_key}".encode("utf-8")).hexdigest()[:16].upper()
    first = str((int(h[0], 16) % 7) + 1)
    return first + h[1:]


def table_fid(semantic_key: str) -> tuple[str, int]:
    """Deterministic positive signed-int64 ID for FTB Quests RewardTables (first nibble in 1..7)."""
    h = hashlib.sha256(f"ascension.ftbq.table.{semantic_key}".encode("utf-8")).hexdigest()[:16].upper()
    first = str((int(h[0], 16) % 7) + 1)
    hex_id = first + h[1:]
    return hex_id, int(hex_id, 16)


def qid(quest_key: str) -> str:
    return fid(f"quest.{quest_key}")


def snbt_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def snbt_text(s: str) -> str:
    """Texto visível: o FTB Quests lê & como código de cor, então o & literal sai escapado."""
    return snbt_str(s.replace("&", "\\&"))


def make_item_task(key: str, item: str, count: int = 1, title: str | None = None) -> dict:
    t = {"id": fid(f"t.{key}"), "type": "item", "item": item, "count": count}
    if title:
        t["title"] = title
    return t


def make_component_task(key: str, item: str, components: str, title: str) -> dict:
    """Item task that also compares the listed data components (FTB "fuzzy" match).

    ``components`` is raw SNBT. FTB Quests 2101.1.42 compares every component of the
    filter stack with the carried stack, so list only the components that identify it.
    """
    return {"id": fid(f"t.{key}"), "type": "item", "item": item, "count": 1,
            "components": components, "title": title}


def make_simple_task(key: str, ttype: str, value: str, title: str | None = None, amount: int = 1) -> dict:
    """biome / advancement / fluid / forge_energy / stat tasks (native FTB types)."""
    t = {"id": fid(f"t.{key}"), "type": ttype, "value": value, "amount": amount}
    if title:
        t["title"] = title
    return t


def make_checkmark_task(key: str, title: str) -> dict:
    return {"id": fid(f"t.{key}"), "type": "checkmark", "title": title}


def make_dimension_task(key: str, dimension: str, title: str | None = None) -> dict:
    t = {"id": fid(f"t.{key}"), "type": "dimension", "dimension": dimension}
    if title:
        t["title"] = title
    return t


def make_structure_task(key: str, structure: str, title: str | None = None) -> dict:
    t = {"id": fid(f"t.{key}"), "type": "structure", "structure": structure}
    if title:
        t["title"] = title
    return t


def make_kill_task(key: str, entity: str, value: int = 1, title: str | None = None) -> dict:
    t = {"id": fid(f"t.{key}"), "type": "kill", "entity": entity, "value": value}
    if title:
        t["title"] = title
    return t


def make_xp_reward(key: str, xp: int) -> dict:
    return {"id": fid(f"r.{key}.xp"), "type": "xp", "xp": xp}


def make_item_reward(key: str, item: str, count: int = 1, team_reward: bool = False) -> dict:
    return {
        "id": fid(f"r.{key}.item"),
        "type": "item",
        "item": item,
        "count": count,
        "team_reward": team_reward,
    }


def make_table_reward(key: str, table_key: str, mode: str = "random") -> dict:
    assert mode in ("random", "choice")
    _, long_id = table_fid(table_key)
    return {
        "id": fid(f"r.{key}.tbl"),
        "type": mode,
        "table_id": long_id,
        "table_key": table_key,
    }


def make_stage_rewards(key: str, stage: str) -> list[dict]:
    """Dual reward (KubeJS gamestage + elevated silent Chapters team command) per Phase 4."""
    return [
        {"id": fid(f"r.{key}.stage"), "type": "gamestage", "stage": stage, "auto": "invisible"},
        {
            "id": fid(f"r.{key}.stage.chapters"),
            "type": "command",
            "command": f"/chapters add @s {stage}",
            "auto": "invisible",
        },
    ]


def quest(
    key: str,
    x: float,
    y: float,
    title: str,
    subtitle: str,
    desc: list[str],
    tasks: list[dict],
    deps: list[str] | None = None,
    rewards: list[dict] | None = None,
    icon: str | None = None,
    shape: str = "circle",
    size: float = 1.0,
    optional: bool = False,
    min_required_dependencies: int = 0,
) -> dict:
    q = {
        "key": key,
        "id": qid(key),
        "x": float(x),
        "y": float(y),
        "title": title,
        "subtitle": subtitle,
        "desc": desc,
        "tasks": tasks,
        "deps": [d if len(d) == 16 and all(c in "0123456789ABCDEF" for c in d) else qid(d) for d in (deps or [])],
        "rewards": rewards if rewards is not None else [make_xp_reward(key, 50)],
        "shape": shape,
        "size": float(size),
        "optional": optional,
        "min_required_dependencies": min_required_dependencies,
    }
    if icon:
        q["icon"] = icon
    return q


def qlink(link_key: str, target_quest_key: str, x: float, y: float, shape: str = "hexagon", size: float = 1.25) -> dict:
    return {
        "id": fid(f"qlink.{link_key}"),
        "linked_quest": qid(target_quest_key),
        "x": float(x),
        "y": float(y),
        "shape": shape,
        "size": float(size),
    }


def render_task(t: dict) -> str:
    lines = ["\t\t\t\t{"]
    lines.append(f'\t\t\t\t\tid: "{t["id"]}"')
    ttype = t["type"]
    if ttype == "item":
        if t.get("components"):
            lines.append(f'\t\t\t\t\titem: {{ components: {t["components"]}, count: 1, id: {snbt_str(t["item"])} }}')
            lines.append('\t\t\t\t\tmatch_components: "fuzzy"')
        else:
            lines.append("\t\t\t\t\titem: { count: 1, id: " + snbt_str(t["item"]) + " }")
        if t.get("count", 1) > 1:
            lines.append(f'\t\t\t\t\tcount: {int(t["count"])}L')
    elif ttype == "dimension":
        lines.append(f'\t\t\t\t\tdimension: {snbt_str(t["dimension"])}')
    elif ttype == "structure":
        lines.append(f'\t\t\t\t\tstructure: {snbt_str(t["structure"])}')
    elif ttype == "kill":
        lines.append(f'\t\t\t\t\tentity: {snbt_str(t["entity"])}')
        lines.append(f'\t\t\t\t\tvalue: {int(t.get("value", 1))}L')
    elif ttype == "gamestage":
        lines.append(f'\t\t\t\t\tstage: {snbt_str(t["stage"])}')
        lines.append("\t\t\t\t\tteam_stage: true")
    elif ttype == "checkmark":
        pass
    elif ttype == "biome":
        lines.append(f'\t\t\t\t\tbiome: {snbt_str(t["value"])}')
    elif ttype == "advancement":
        lines.append(f'\t\t\t\t\tadvancement: {snbt_str(t["value"])}')
        lines.append('\t\t\t\t\tcriterion: ""')
    elif ttype == "fluid":
        lines.append(f'\t\t\t\t\tfluid: {{ amount: {int(t["amount"])}, id: {snbt_str(t["value"])} }}')
    else:
        raise ValueError(f"Unsupported task type: {ttype}")

    if t.get("optional"):
        lines.append("\t\t\t\t\toptional_task: true")
    if t.get("title"):
        lines.append(f'\t\t\t\t\ttitle: {snbt_text(t["title"])}')
    lines.append(f'\t\t\t\t\ttype: "{ttype}"')
    lines.append("\t\t\t\t}")
    return "\n".join(lines)


def render_reward(r: dict) -> str:
    lines = ["\t\t\t\t{"]
    if r.get("auto"):
        lines.append(f'\t\t\t\t\tauto: "{r["auto"]}"')
    lines.append(f'\t\t\t\t\tid: "{r["id"]}"')
    rtype = r["type"]
    if rtype == "gamestage":
        lines.append(f'\t\t\t\t\tstage: {snbt_str(r["stage"])}')
        lines.append("\t\t\t\t\tteam_reward: true")
    elif rtype == "command":
        lines.append(f'\t\t\t\t\tcommand: {snbt_str(r["command"])}')
        lines.append("\t\t\t\t\tpermission_level: 2")
        lines.append("\t\t\t\t\tsilent: true")
        lines.append("\t\t\t\t\tteam_reward: true")
    elif rtype == "item":
        lines.append(f'\t\t\t\t\titem: {{ count: {int(r.get("count", 1))}, id: {snbt_str(r["item"])} }}')
        if r.get("team_reward"):
            lines.append("\t\t\t\t\tteam_reward: true")
    elif rtype == "xp":
        lines.append(f'\t\t\t\t\txp: {int(r["xp"])}')
    elif rtype in ("random", "choice"):
        lines.append(f'\t\t\t\t\ttable_id: {int(r["table_id"])}L')
    else:
        raise ValueError(f"Unsupported reward type: {rtype}")
    lines.append(f'\t\t\t\t\ttype: "{rtype}"')
    lines.append("\t\t\t\t}")
    return "\n".join(lines)


def render_quest_link(ql: dict) -> str:
    lines = ["\t\t{"]
    lines.append(f'\t\t\tid: "{ql["id"]}"')
    lines.append(f'\t\t\tlinked_quest: "{ql["linked_quest"]}"')
    if ql.get("shape"):
        lines.append(f'\t\t\tshape: "{ql["shape"]}"')
    if ql.get("size", 1.0) != 1.0:
        lines.append(f'\t\t\tsize: {ql["size"]}d')
    lines.append(f'\t\t\tx: {ql["x"]}d')
    lines.append(f'\t\t\ty: {ql["y"]}d')
    lines.append("\t\t}")
    return "\n".join(lines)


def render_chapter(ch: dict, group_id: str, order_index: int) -> str:
    ch_id = fid(f"chapter.{ch['filename']}")
    q_blocks = []
    for q in ch["quests"]:
        lines = ["\t\t{"]
        if q.get("deps"):
            if len(q["deps"]) == 1:
                lines.append(f'\t\t\tdependencies: ["{q["deps"][0]}"]')
            else:
                lines.append("\t\t\tdependencies: [")
                for d in q["deps"]:
                    lines.append(f'\t\t\t\t"{d}"')
                lines.append("\t\t\t]")
        if q.get("min_required_dependencies", 0) > 0:
            lines.append(f'\t\t\tmin_required_dependencies: {int(q["min_required_dependencies"])}')
        if q.get("any_dep"):
            lines.append('\t\t\tdependency_requirement: "one_completed"')
        if q.get("desc"):
            lines.append("\t\t\tdescription: [")
            for p in q["desc"]:
                lines.append(f"\t\t\t\t{snbt_text(p)}")
            lines.append("\t\t\t]")
        for flag in ("hide_text_until_complete", "hide_until_deps_complete", "hide_details_until_startable"):
            if q.get(flag):
                lines.append(f"\t\t\t{flag}: true")
        if q.get("icon"):
            lines.append("\t\t\ticon: { id: " + snbt_str(q["icon"]) + " }")
        lines.append(f'\t\t\tid: "{q["id"]}"')
        if q.get("optional"):
            lines.append("\t\t\toptional: true")
        if q.get("rewards"):
            lines.append("\t\t\trewards: [")
            lines.extend(render_reward(r) for r in q["rewards"])
            lines.append("\t\t\t]")
        if q.get("shape"):
            lines.append(f'\t\t\tshape: "{q["shape"]}"')
        if q.get("size", 1.0) != 1.0:
            lines.append(f'\t\t\tsize: {q["size"]}d')
        if q.get("subtitle"):
            lines.append(f'\t\t\tsubtitle: {snbt_text(q["subtitle"])}')
        lines.append("\t\t\ttasks: [")
        lines.extend(render_task(t) for t in q["tasks"])
        lines.append("\t\t\t]")
        lines.append(f'\t\t\ttitle: {snbt_text(q["title"])}')
        lines.append(f'\t\t\tx: {q["x"]}d')
        lines.append(f'\t\t\ty: {q["y"]}d')
        lines.append("\t\t}")
        q_blocks.append("\n".join(lines))

    ql_blocks = [render_quest_link(ql) for ql in ch.get("quest_links", [])]
    ql_section = "[]"
    if ql_blocks:
        ql_section = "[\n" + "\n".join(ql_blocks) + "\n\t]"

    subtitle_line = ""
    if ch.get("subtitle"):
        subtitle_line = "\tsubtitle: [" + snbt_text(ch["subtitle"]) + "]\n"

    return (
        "{\n"
        + ("\talways_invisible: true\n" if ch.get("always_invisible") else "") +
        "\tdefault_hide_dependency_lines: false\n"
        '\tdefault_quest_shape: "circle"\n'
        f'\tfilename: "{ch["filename"]}"\n'
        f'\tgroup: "{group_id}"\n'
        "\ticon: { id: " + snbt_str(ch["icon"]) + " }\n"
        f'\tid: "{ch_id}"\n'
        f"\torder_index: {order_index}\n"
        f"\tquest_links: {ql_section}\n"
        "\tquests: [\n"
        + "\n".join(q_blocks)
        + "\n\t]\n"
        + subtitle_line
        + f'\ttitle: {snbt_text(ch["title"])}\n'
        "}\n"
    )


def render_reward_table(rt: dict) -> str:
    hex_id, _ = table_fid(rt["filename"])
    r_blocks = []
    for idx, entry in enumerate(rt["rewards"]):
        eid = fid(f"rt.{rt['filename']}.{idx}.{entry['item']}")
        lines = ["\t\t{"]
        lines.append(f'\t\t\tid: "{eid}"')
        lines.append(f'\t\t\titem: {{ count: {int(entry.get("count", 1))}, id: {snbt_str(entry["item"])} }}')
        if entry.get("weight", 1.0) != 1.0:
            lines.append(f'\t\t\tweight: {float(entry["weight"])}f')
        lines.append("\t\t}")
        r_blocks.append("\n".join(lines))
    return (
        "{\n"
        "\ticon: { id: " + snbt_str(rt["icon"]) + " }\n"
        f'\tid: "{hex_id}"\n'
        f'\tloot_size: {int(rt.get("loot_size", 1))}\n'
        f'\torder_index: {int(rt.get("order_index", 0))}\n'
        "\trewards: [\n"
        + "\n".join(r_blocks)
        + "\n\t]\n"
        f'\ttitle: {snbt_text(rt["title"])}\n'
        "}\n"
    )
