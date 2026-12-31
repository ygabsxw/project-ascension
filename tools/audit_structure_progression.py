#!/usr/bin/env python3
"""Audita todos os NBT de estruturas naturais (e opcionalmente loot tables) contra as regras de progressão.

Falha (exit code 1) quando qualquer construção ativa contém:
  - bloco cuja etapa mínima (min_tier) excede a etapa de acesso da construção;
  - bloco de armazenamento/recurso acima do limite (max_count_per_structure);
  - block entity pré-carregada com itens, energia, fluido ou químicos.

As regras ficam separadas em tools/structure_progression_rules.json.

Uso:
    python tools/audit_structure_progression.py
    python tools/audit_structure_progression.py --check-loot
    python tools/audit_structure_progression.py --include-legacy
    python tools/audit_structure_progression.py --json dist/auditoria_progressao.json
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from nbt_lib import read_gzip_nbt
import registry_index

DATA = ROOT / "pack" / "kubejs" / "data" / "ascension"
STRUCT_DIR = DATA / "structure"
LOOT_DIR = DATA / "loot_table"
F19_DIR = ROOT / "pack" / "structures" / "f19"
FTBQ_CHAPTERS_DIR = ROOT / "pack" / "config" / "ftbquests" / "quests" / "chapters"
BASELINE_QUESTS = ROOT / "tools" / "baseline" / "quests_p17.json"
MANIFEST_PATH = ROOT / "pack" / "structures" / "manifest.json"
DEFAULT_RULES = ROOT / "tools" / "structure_progression_rules.json"

SAFE_BE_BLOCKS = {"minecraft:chest", "minecraft:barrel", "minecraft:trapped_chest", "minecraft:jigsaw"}
# "Barris" que são tanques de fluido, sem inventário. Todo outro bloco terminado em barrel precisa nascer com loot:
# os de outros mods (Alex's Caves) não recebem tabela e abriam vazios.
FLUID_BARRELS = {"immersiveengineering:wooden_barrel", "immersiveengineering:metal_barrel", "createdieselgenerators:oil_barrel"}

# Mapeia cada missão de item de recuperacao_tecnologica às estruturas reais onde a peça deve existir.
SALVAGE_QUEST_SOURCES: dict[str, list[str]] = {
    "2ADD84D511DF6802": ["industrial_bunker", "industrial_village", "automotive_factory"],
    "1C424548680C0783": ["hydroelectric_dam", "abandoned_nuclear_plant"],
    "7998F7AEADD58D7D": ["genesis_digsite_lab", "genesis_island_complex", "genesis_research_paddock"],
    "698483D856C3EBA4": ["abandoned_data_center"],
    "3293B8E6AC480C25": ["rail_depot", "metro_station_ruin", "genesis_monorail_quarantine"],
    "1F508A2B61824C48": ["abandoned_port", "cargo_shipwreck", "research_vessel_wreck", "coastal_lighthouse_drydock"],
}
FORBIDDEN_SALVAGE_PHRASES = (
    "Heavy Engineering Blocks",
    "Reinforced Turbine Casing",
    "DNA Processor",
    "Machine Casing",
    "ME Drive",
    "difusor de oxigênio",
    "guarda sonar",
    "tem sonar",
)


def validate_snbt_syntax(text: str) -> str | None:
    """Valida balanceamento básico de chaves, colchetes e aspas em SNBT."""
    stack: list[str] = []
    in_str = False
    esc = False
    pairs = {"}": "{", "]": "["}
    for lineno, line in enumerate(text.splitlines(), 1):
        for ch in line:
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch in "{[":
                stack.append(ch)
            elif ch in "}]":
                if not stack or stack[-1] != pairs[ch]:
                    return f"SNBT desbalanceado na linha {lineno}: '{ch}'"
                stack.pop()
        if in_str:
            return f"String SNBT não fechada na linha {lineno}"
    if stack:
        return f"SNBT incompleto no fim do arquivo: {stack}"
    return None


def _parse_nbt_worker(args: tuple[str, list[str]]):
    path_str, forbidden_be_keys = args
    nf = Path(path_str)
    stem = nf.stem
    nbt = read_gzip_nbt(nf)
    palette = nbt.get("palette", [])
    blocks = nbt.get("blocks", [])
    names = [p.get("Name", "") for p in palette]
    counts: collections.Counter[str] = collections.Counter()
    jigsaw_pools: set[str] = set()
    jigsaw_names: set[str] = set()
    loot_tables: set[str] = set()
    bad_bes: list[dict] = []
    empty_barrels: list[list[int]] = []
    barrel_total = 0
    barrel_with_loot = 0
    forbidden_set = set(forbidden_be_keys)

    for b in blocks:
        bname = names[b["state"]]
        bnbt = b.get("nbt")
        if bname == "minecraft:jigsaw" and bnbt:
            jname = bnbt.get("name")
            if jname:
                jigsaw_names.add(jname)
            pool = bnbt.get("pool")
            if pool and pool != "minecraft:empty":
                jigsaw_pools.add(pool)
            fs = bnbt.get("final_state", "")
            if fs and not fs.startswith("minecraft:air"):
                fs_block = fs.partition("[")[0]
                if fs_block not in ("minecraft:air", "minecraft:structure_void", "minecraft:cave_air"):
                    counts[fs_block] += 1
            continue
        if bname in ("minecraft:air", "minecraft:structure_void", "minecraft:cave_air"):
            continue
        counts[bname] += 1
        if bname.endswith("barrel") and bname not in FLUID_BARRELS:
            barrel_total += 1
            has_lt = bool(bnbt and bnbt.get("LootTable"))
            has_items = bool(bnbt and bnbt.get("Items"))
            if has_lt or has_items:
                barrel_with_loot += 1
            else:
                empty_barrels.append(list(b["pos"]))
        if bnbt:
            if "LootTable" in bnbt:
                loot_tables.add(bnbt["LootTable"])
            if bname not in SAFE_BE_BLOCKS and not bname.endswith(("_sign", "_banner")):
                hits = sorted(forbidden_set & set(bnbt.keys()))
                if hits:
                    bad_bes.append({"block": bname, "pos": b["pos"], "keys": hits})
    return stem, {
        "counts": dict(counts),
        "jigsaw_pools": sorted(jigsaw_pools),
        "jigsaw_names": sorted(jigsaw_names),
        "loot_tables": sorted(loot_tables),
        "bad_bes": bad_bes,
        "barrel_total": barrel_total,
        "barrel_with_loot": barrel_with_loot,
        "empty_barrels": empty_barrels,
    }


def classify_dimension(biomes: list[str], f19_dim: str | None) -> str:
    if f19_dim:
        direct = {
            "minecraft:overworld": "overworld",
            "minecraft:the_nether": "nether",
            "minecraft:the_end": "end",
            "aether:the_aether": "aether",
            "ad_astra:moon": "moon",
            "ad_astra:mars": "mars",
            "ad_astra:mercury": "mercury",
            "ad_astra:venus": "venus",
            "ad_astra:glacio": "glacio",
            "ad_astra:earth_orbit": "orbit",
            "ad_astra:moon_orbit": "orbit",
            "ad_astra:mars_orbit": "orbit",
            "ad_astra:venus_orbit": "orbit",
            "ad_astra:mercury_orbit": "orbit",
            "ad_astra:glacio_orbit": "orbit",
            "adastraplanets:phobos": "phobos",
            "adastraplanets:io": "io",
            "adastraplanets:europa": "europa",
            "adastraplanets:titan": "titan",
        }
        if f19_dim in direct:
            return direct[f19_dim]
        if f19_dim.startswith("adastraplanets:"):
            return "outer_planets"
    # Infer conservatively (lowest access tier if multiple biomes exist)
    dims = set()
    for b in biomes:
        if b == "ad_astra:orbit" or "orbit" in b:
            dims.add("orbit")
        elif b.startswith("ad_astra:lunar") or "moon" in b or b.startswith("rocketnautics:lunar"):
            dims.add("moon")
        elif b.startswith("ad_astra:martian") or "mars" in b:
            dims.add("mars")
        elif b.startswith("ad_astra:mercury"):
            dims.add("mercury")
        elif b.startswith("ad_astra:venus") or "venus" in b:
            dims.add("venus")
        elif b.startswith("ad_astra:glacio") or "glacio" in b:
            dims.add("glacio")
        elif b.startswith("adastraplanets:phobos"):
            dims.add("phobos")
        elif b.startswith("adastraplanets:io"):
            dims.add("io")
        elif b.startswith("adastraplanets:europa"):
            dims.add("europa")
        elif b.startswith("adastraplanets:titan"):
            dims.add("titan")
        elif b.startswith("adastraplanets:"):
            dims.add("outer_planets")
        elif b.startswith(("aether:", "the_aether:", "deep_aether:")):
            dims.add("aether")
        elif any(n in b for n in ("nether", "basalt_deltas", "crimson_forest", "warped_forest", "soul_sand_valley")):
            dims.add("nether")
        elif any(e in b for e in ("end_", "the_end")):
            dims.add("end")
        else:
            dims.add("overworld")
    return sorted(dims)[0] if len(dims) == 1 else ("overworld" if "overworld" in dims else sorted(dims)[0])


def load_worldgen_index():
    f19_meta = {}
    if F19_DIR.is_dir():
        for jf in sorted(F19_DIR.glob("*.json")):
            d = json.loads(jf.read_text(encoding="utf-8"))
            f19_meta[d["id"]] = d

    structures = {}
    for sf in sorted((DATA / "worldgen" / "structure").glob("*.json")):
        sid = sf.stem
        sdata = json.loads(sf.read_text(encoding="utf-8"))
        bref = sdata.get("biomes", "")
        biomes: list[str] = []
        if isinstance(bref, str) and bref.startswith("#ascension:"):
            tp = DATA / "tags" / "worldgen" / "biome" / f"{bref.split(':', 1)[1]}.json"
            if tp.is_file():
                for v in json.loads(tp.read_text(encoding="utf-8")).get("values", []):
                    biomes.append(v["id"] if isinstance(v, dict) else v)
        elif isinstance(bref, str):
            biomes.append(bref)
        elif isinstance(bref, list):
            biomes.extend(bref)
        dim_key = classify_dimension(biomes, f19_meta.get(sid, {}).get("dimension"))
        structures[sid] = {
            "start_pool": sdata.get("start_pool", ""),
            "start_jigsaw_name": sdata.get("start_jigsaw_name"),
            "biomes": sorted(set(biomes)),
            "dim_key": dim_key,
        }

    pools = {}
    pool_dir = DATA / "worldgen" / "template_pool"
    for pf in sorted(pool_dir.rglob("*.json")):
        pdata = json.loads(pf.read_text(encoding="utf-8"))
        locs = [el["element"]["location"] for el in pdata.get("elements", []) if el.get("element", {}).get("location")]
        rel = pf.relative_to(pool_dir).with_suffix("").as_posix()
        pools[f"ascension:{rel}"] = {"fallback": pdata.get("fallback", "minecraft:empty"), "locations": locs}

    legacy_map: dict[str, str] = {}
    if MANIFEST_PATH.is_file():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for w in manifest.get("worldgen_structures", []):
            sid = w["id"].split(":", 1)[1]
            for rel in w.get("legacy_templates", []):
                legacy_map[Path(rel).stem] = sid

    return structures, pools, legacy_map


def resolve_rule(block_id: str, rules: dict) -> dict | None:
    if block_id in rules.get("block_rules", {}):
        return rules["block_rules"][block_id]
    if block_id in rules.get("decorative_allowlist", []):
        return None
    ns = block_id.split(":", 1)[0]
    if ns in rules.get("namespace_defaults", {}):
        return rules["namespace_defaults"][ns]
    return None


def structure_cap_for(sid: str, rule: dict) -> int | None:
    caps = rule.get("allowed_structure_caps")
    if caps and sid in caps:
        return int(caps[sid])
    return None


def resolve_barrel_tables(stem: str, struct_ids: list[str], min_access: float, rules: dict) -> tuple[str, str]:
    """Retorna (full_table, overflow_table) para barris de um template/estrutura."""
    bcfg = rules.get("barrel_loot_rules", {})
    tier_tables = bcfg.get("tier_tables", {})
    overflow_cfg = bcfg.get("overflow_tables", {})
    default_ov = overflow_cfg.get("default", "ascension:barrels/scraps")
    space_ov = overflow_cfg.get("space", "ascension:barrels/space_scraps")

    if min_access >= 7.2:
        return tier_tables.get("space_deep", "ascension:barrels/space_deep"), space_ov
    if min_access >= 7.0:
        return tier_tables.get("space_t1", "ascension:barrels/space_t1"), space_ov
    if min_access >= 2.0:
        return tier_tables.get("frontier", "ascension:barrels/dimension_frontier"), default_ov

    overrides = bcfg.get("template_overrides", {})
    if stem in overrides:
        return overrides[stem], default_ov

    kw_groups = bcfg.get("overworld_theme_keywords", [])
    stem_low = stem.lower()
    for grp in kw_groups:
        if any(kw in stem_low for kw in grp.get("keywords", [])):
            return grp["table"], default_ov

    combined_sids = " ".join(s.lower() for s in struct_ids)
    for grp in kw_groups:
        if any(kw in combined_sids for kw in grp.get("keywords", [])):
            return grp["table"], default_ov

    return bcfg.get("overworld_default", "ascension:barrels/urban"), default_ov


def is_structure_allowed(sid: str, rule: dict) -> bool:
    allowed = rule.get("allowed_structures")
    if allowed and sid in allowed:
        return True
    prefixes = rule.get("allowed_structure_prefixes")
    if prefixes and any(sid.startswith(p) for p in prefixes):
        return True
    return False


def audit(
    rules_path: Path,
    include_legacy: bool = False,
    check_loot: bool = False,
    check_quests: bool = False,
    include_excluded: bool = False,
    workers: int = 1,
):
    rules = json.loads(rules_path.read_text(encoding="utf-8"))
    dim_tiers: dict[str, float] = rules["dimension_access_tier"]
    struct_overrides: dict[str, float] = rules.get("structure_access_overrides", {})
    excluded_cfg: dict[str, dict] = rules.get("temporary_excluded_structures", {})
    forbidden_be_keys: list[str] = rules.get("forbidden_block_entity_keys", [])

    structures, pools, legacy_map = load_worldgen_index()
    nbt_files = sorted(STRUCT_DIR.glob("*.nbt"))

    nbt_data = {}
    if workers > 1:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            for stem, info in ex.map(_parse_nbt_worker, [(str(p), forbidden_be_keys) for p in nbt_files]):
                nbt_data[stem] = info
    else:
        for p in nbt_files:
            stem, info = _parse_nbt_worker((str(p), forbidden_be_keys))
            nbt_data[stem] = info

    # Map each structure to its reachable NBTs
    struct_to_nbts: dict[str, list[str]] = {}
    active_nbts: set[str] = set()
    for sid, sinfo in structures.items():
        visited_pools: set[str] = set()
        queue = [sinfo["start_pool"]]
        reached: set[str] = set()
        while queue:
            pid = queue.pop(0)
            if not pid or pid == "minecraft:empty" or pid in visited_pools:
                continue
            visited_pools.add(pid)
            pinfo = pools.get(pid)
            if not pinfo:
                continue
            if pinfo["fallback"] and pinfo["fallback"] != "minecraft:empty":
                queue.append(pinfo["fallback"])
            for loc in pinfo["locations"]:
                stem = loc.split(":", 1)[1] if ":" in loc else loc
                if stem not in reached and stem in nbt_data:
                    reached.add(stem)
                    for tp in nbt_data[stem]["jigsaw_pools"]:
                        queue.append(tp)
        struct_to_nbts[sid] = sorted(reached)
        active_nbts.update(reached)

    legacy_only = sorted(set(legacy_map.keys()) - active_nbts)
    orphan_nbts = sorted(set(nbt_data.keys()) - active_nbts - set(legacy_map.keys()))

    block_violations: list[dict] = []
    be_violations: list[dict] = []
    jigsaw_anchor_issues: list[dict] = []
    empty_barrel_issues: list[dict] = []
    loot_violations: list[dict] = []
    loot_quality_issues: list[dict] = []
    quest_issues: list[dict] = []
    excluded_seen: list[dict] = []
    struct_present_blocks: dict[str, set[str]] = {}
    active_barrel_total = 0
    active_barrel_with_loot = 0

    # Verifica para TODAS as construções ativas se start_jigsaw_name existe em >=1 peça do start_pool
    for sid, sinfo in sorted(structures.items()):
        req_jigsaw = sinfo.get("start_jigsaw_name")
        if not req_jigsaw:
            continue
        spool = sinfo.get("start_pool", "")
        pinfo = pools.get(spool)
        start_stems = [
            (loc.split(":", 1)[1] if ":" in loc else loc)
            for loc in (pinfo["locations"] if pinfo else [])
        ]
        has_anchor = any(
            req_jigsaw in nbt_data.get(st, {}).get("jigsaw_names", [])
            for st in start_stems
        )
        if not has_anchor:
            jigsaw_anchor_issues.append({
                "structure": sid,
                "start_pool": spool,
                "start_jigsaw_name": req_jigsaw,
                "start_templates": start_stems,
            })

    reg = registry_index.load()
    known_items = (reg["items"] | reg["models"] | registry_index.pack_items()) if reg else None

    # Check active structures (aggregating block counts per structure across its templates)
    loot_to_structs: dict[str, set[str]] = collections.defaultdict(set)
    for sid, stems in sorted(struct_to_nbts.items()):
        dim_key = structures[sid]["dim_key"]
        access_tier = struct_overrides.get(sid, dim_tiers.get(dim_key, 1.0))
        struct_counts: collections.Counter[str] = collections.Counter()
        block_templates: dict[str, list[str]] = collections.defaultdict(list)
        for stem in stems:
            info = nbt_data[stem]
            for lt in info["loot_tables"]:
                loot_to_structs[lt].add(sid)
            for be in info["bad_bes"]:
                be_violations.append({"structure": sid, "nbt": stem, **be})
            for bname, cnt in info["counts"].items():
                struct_counts[bname] += cnt
                block_templates[bname].append(f"{stem}({cnt})")
        struct_present_blocks[sid] = set(struct_counts.keys())

        if not include_excluded and sid in excluded_cfg:
            excluded_seen.append({
                "structure": sid,
                "templates": stems,
                "reason": excluded_cfg[sid].get("reason", "Exceção temporária"),
            })
            continue

        for stem in stems:
            info = nbt_data[stem]
            active_barrel_total += info.get("barrel_total", 0)
            active_barrel_with_loot += info.get("barrel_with_loot", 0)
            eb = info.get("empty_barrels", [])
            if eb:
                empty_barrel_issues.append({
                    "structure": sid,
                    "nbt": stem,
                    "count": len(eb),
                    "sample_positions": eb[:5],
                })

        for bname, total_cnt in sorted(struct_counts.items()):
            rule = resolve_rule(bname, rules)
            if not rule or rule.get("action") == "MANTER":
                continue
            if is_structure_allowed(sid, rule):
                continue
            struct_cap = structure_cap_for(sid, rule)
            min_tier = float(rule.get("min_tier", 1.0))
            max_cnt = struct_cap if struct_cap is not None else rule.get("max_count_per_structure")
            tier_fail = False if struct_cap is not None else (min_tier > access_tier)
            count_fail = (max_cnt is not None) and (total_cnt > int(max_cnt))
            if tier_fail or count_fail:
                kind = "ETAPA" if tier_fail else "ESTOQUE"
                if tier_fail and count_fail:
                    kind = "ETAPA+ESTOQUE"
                block_violations.append({
                    "kind": kind,
                    "scope": "active",
                    "structure": sid,
                    "dimension": dim_key,
                    "access_tier": access_tier,
                    "block": bname,
                    "min_tier": min_tier,
                    "count": total_cnt,
                    "max_allowed": max_cnt,
                    "action": rule.get("action", "TROCAR"),
                    "substitute": rule.get("substitute"),
                    "doubt": bool(rule.get("doubt", False)),
                    "templates": block_templates[bname],
                    "reason": rule.get("reason", ""),
                })

    if include_legacy:
        for stem in legacy_only:
            sid = legacy_map[stem]
            dim_key = structures.get(sid, {}).get("dim_key", "overworld")
            access_tier = struct_overrides.get(sid, dim_tiers.get(dim_key, 1.0))
            info = nbt_data[stem]
            for be in info["bad_bes"]:
                be_violations.append({"structure": f"LEGACY:{sid}", "nbt": stem, **be})
            for bname, cnt in sorted(info["counts"].items()):
                rule = resolve_rule(bname, rules)
                if not rule or rule.get("action") == "MANTER":
                    continue
                min_tier = float(rule.get("min_tier", 1.0))
                max_cnt = rule.get("max_count_per_structure")
                if min_tier > access_tier or (max_cnt is not None and cnt > int(max_cnt)):
                    block_violations.append({
                        "kind": "LEGACY",
                        "scope": "legacy",
                        "structure": f"LEGACY:{sid}",
                        "dimension": dim_key,
                        "access_tier": access_tier,
                        "block": bname,
                        "min_tier": min_tier,
                        "count": cnt,
                        "max_allowed": max_cnt,
                        "action": rule.get("action", "TROCAR"),
                        "substitute": rule.get("substitute"),
                        "doubt": bool(rule.get("doubt", False)),
                        "templates": [f"{stem}({cnt})"],
                        "reason": rule.get("reason", ""),
                    })

    if check_loot:
        loot_rules = rules.get("loot_rules", {})
        existing_loot_ids: set[str] = set()
        for lf in sorted(LOOT_DIR.rglob("*.json")):
            rel = lf.relative_to(LOOT_DIR).with_suffix("").as_posix()
            lt_id = f"ascension:{rel}"
            existing_loot_ids.add(lt_id)
            sids = sorted(loot_to_structs.get(lt_id, set()))
            if not sids:
                continue
            min_access = min(
                struct_overrides.get(s, dim_tiers.get(structures[s]["dim_key"], 1.0))
                for s in sids
            )
            dims = sorted({structures[s]["dim_key"] for s in sids})
            try:
                data = json.loads(lf.read_text(encoding="utf-8"))
            except Exception as exc:
                loot_quality_issues.append({"loot_table": lt_id, "issue": f"JSON inválido: {exc}"})
                continue
            seen_items: set[str] = set()
            item_max_counts: dict[str, int] = {}
            pools_list = data.get("pools", [])
            if not pools_list:
                loot_quality_issues.append({"loot_table": lt_id, "issue": "Tabela sem pools"})

            def _entry_max_count(e: dict) -> int:
                mc = 1
                for fn in e.get("functions", []):
                    if fn.get("function") == "minecraft:set_count":
                        c = fn.get("count")
                        if isinstance(c, (int, float)):
                            mc = max(mc, int(c))
                        elif isinstance(c, dict):
                            mc = max(mc, int(c.get("max", c.get("min", 1))))
                return mc

            def walk(entries, out_set):
                for e in entries:
                    if e.get("type") == "minecraft:item" and e.get("name"):
                        nm = e["name"]
                        out_set.add(nm)
                        mc = _entry_max_count(e)
                        if mc > item_max_counts.get(nm, 0):
                            item_max_counts[nm] = mc
                    walk(e.get("children", []), out_set)

            for pi, pool in enumerate(pools_list):
                p_entries = pool.get("entries", [])
                if not p_entries:
                    loot_quality_issues.append({"loot_table": lt_id, "issue": f"Pool {pi} vazio"})
                    continue
                p_items: set[str] = set()
                walk(p_entries, p_items)
                if not p_items:
                    loot_quality_issues.append({"loot_table": lt_id, "issue": f"Pool {pi} sem nenhum item real"})
                seen_items.update(p_items)

            if len(seen_items) < 2:
                loot_quality_issues.append({"loot_table": lt_id, "issue": f"Tabela com poucos itens distintos ({len(seen_items)})"})

            for item in sorted(seen_items):
                if known_items is not None and item not in known_items:
                    loot_quality_issues.append({"loot_table": lt_id, "issue": f"Item inexistente no registro: {item}"})
                lrule = loot_rules.get(item)
                if not lrule:
                    continue
                req = float(lrule["min_tier"])
                if req > min_access:
                    cap = lrule.get("max_count_below_tier")
                    if cap is not None:
                        found_max = item_max_counts.get(item, 1)
                        if found_max > int(cap):
                            loot_violations.append({
                                "kind": "TETO_SUCATA",
                                "loot_table": lt_id,
                                "item": item,
                                "min_tier": req,
                                "min_access_tier": min_access,
                                "max_found": found_max,
                                "max_allowed": int(cap),
                                "dimensions": dims,
                                "structures": sids,
                                "proposal": lrule.get("proposal", ""),
                            })
                    else:
                        loot_violations.append({
                            "kind": "ETAPA",
                            "loot_table": lt_id,
                            "item": item,
                            "min_tier": req,
                            "min_access_tier": min_access,
                            "dimensions": dims,
                            "structures": sids,
                            "proposal": lrule.get("proposal", ""),
                        })

        for lt_id, sids_set in sorted(loot_to_structs.items()):
            if lt_id.startswith("ascension:") and lt_id not in existing_loot_ids:
                loot_quality_issues.append({
                    "loot_table": lt_id,
                    "issue": f"Tabela referenciada por {sorted(sids_set)} não existe em {LOOT_DIR}",
                })

    if check_quests:
        rec_path = FTBQ_CHAPTERS_DIR / "recuperacao_tecnologica.snbt"
        if not rec_path.is_file():
            quest_issues.append({"quest": "recuperacao_tecnologica", "issue": f"Arquivo ausente: {rec_path}"})
        else:
            txt = rec_path.read_text(encoding="utf-8")
            syn_err = validate_snbt_syntax(txt)
            if syn_err:
                quest_issues.append({"quest": "recuperacao_tecnologica", "issue": syn_err})
            for phrase in FORBIDDEN_SALVAGE_PHRASES:
                if phrase in txt:
                    quest_issues.append({"quest": "recuperacao_tecnologica", "issue": f"Texto ainda cita máquina removida: '{phrase}'"})

            # Check preserved IDs against quests_p17 baseline
            if BASELINE_QUESTS.is_file():
                base = json.loads(BASELINE_QUESTS.read_text(encoding="utf-8"))
                found_ids = set(re.findall(r'^\t+id:\s*"([A-F0-9]{16})"$', txt, re.M))
                for qid_expected in SALVAGE_QUEST_SOURCES:
                    if qid_expected not in found_ids:
                        quest_issues.append({"quest": qid_expected, "issue": "ID de missão de recuperacao_tecnologica ausente"})
                # Also verify all IDs from baseline that belong to this chapter are present (when chapter exists)
                expected_fixed = {
                    "4EB6F0D7D9B701D8", "25B62E2539C7E5F0", "2ADD84D511DF6802", "1C424548680C0783",
                    "7998F7AEADD58D7D", "32E073DAE2C9DC91", "698483D856C3EBA4", "3293B8E6AC480C25",
                    "1F508A2B61824C48", "303066B8BE5B9DFA",
                    "407A4AB902BDEEF8", "17D09B6C79954118", "62E88830F86295EB", "3F8F44D74A90B887",
                    "4DD57395665A4A8D", "2357DD2F3A14833C", "5711113AC3861019", "2A04376C1FE9ED8C",
                    "4E9C66204CD80807",
                }
                missing_ids = sorted(expected_fixed - found_ids)
                if missing_ids:
                    quest_issues.append({"quest": "recuperacao_tecnologica", "issue": f"IDs preservados ausentes: {missing_ids}"})

            # Parse quests inside recuperacao_tecnologica.snbt
            q_section = txt.split("\tquests: [\n", 1)[1] if "\tquests: [\n" in txt else ""
            for qc in re.split(r"(?:^|\n)\t\t\{\n", q_section)[1:]:
                m_id = re.search(r'(?:^|\n)\t\t\tid:\s*"([A-F0-9]{16})"', qc)
                if not m_id:
                    continue
                qid = m_id.group(1)
                for ref_item in re.findall(r'(?:icon|item):\s*\{[^}]*\bid:\s*"([a-z0-9_]+:[a-z0-9_/.-]+)"', qc):
                    if known_items is not None and ref_item not in known_items:
                        quest_issues.append({"quest": qid, "issue": f"Item inexistente no registro: {ref_item}"})
                tasks_sec = qc.split("\t\t\ttasks: [", 1)[-1]
                task_items = re.findall(r'item:\s*\{[^}]*\bid:\s*"([a-z0-9_]+:[a-z0-9_/.-]+)"', tasks_sec)
                if qid in SALVAGE_QUEST_SOURCES and task_items:
                    sources = SALVAGE_QUEST_SOURCES[qid]
                    for ti in task_items:
                        found_in = [s for s in sources if ti in struct_present_blocks.get(s, set())]
                        if not found_in:
                            quest_issues.append({
                                "quest": qid,
                                "issue": f"Item de tarefa '{ti}' não encontrado em nenhuma das estruturas de origem {sources}",
                            })

    return {
        "summary": {
            "total_nbt_files": len(nbt_files),
            "active_nbts": len(active_nbts),
            "legacy_only_nbts": len(legacy_only),
            "orphan_nbts": orphan_nbts,
            "worldgen_structures": len(structures),
            "excluded_structures": len(excluded_seen),
            "block_violations": len(block_violations),
            "unique_violating_blocks": len({v["block"] for v in block_violations}),
            "violating_structures": len({v["structure"] for v in block_violations}),
            "be_violations": len(be_violations),
            "jigsaw_anchor_issues": len(jigsaw_anchor_issues),
            "active_barrels_total": active_barrel_total,
            "active_barrels_with_loot": active_barrel_with_loot,
            "empty_barrels_count": sum(i["count"] for i in empty_barrel_issues),
            "empty_barrel_templates": len(empty_barrel_issues),
            "loot_violations": len(loot_violations),
            "loot_quality_issues": len(loot_quality_issues),
            "quest_issues": len(quest_issues),
            "registry_checked": known_items is not None,
        },
        "excluded_structures": excluded_seen,
        "block_violations": block_violations,
        "be_violations": be_violations,
        "jigsaw_anchor_issues": jigsaw_anchor_issues,
        "empty_barrel_issues": empty_barrel_issues,
        "loot_violations": loot_violations,
        "loot_quality_issues": loot_quality_issues,
        "quest_issues": quest_issues,
    }


def main():
    ap = argparse.ArgumentParser(description="Verifica blocos, loot e missões contra as regras de progressão.")
    ap.add_argument("--rules", type=Path, default=DEFAULT_RULES, help="Caminho do arquivo JSON de regras.")
    ap.add_argument("--include-legacy", action="store_true", help="Inclui os 13 NBT legados fora de pool ativo.")
    ap.add_argument("--include-excluded", action="store_true", help="Inclui estruturas marcadas em temporary_excluded_structures.")
    ap.add_argument("--check-loot", action="store_true", help="Verifica também tabelas de loot referenciadas.")
    ap.add_argument("--check-quests", action="store_true", help="Verifica recuperacao_tecnologica.snbt (SNBT, IDs e existência nas construções).")
    ap.add_argument("--check-all", action="store_true", help="Ativa --check-loot e --check-quests juntos.")
    ap.add_argument("--workers", type=int, default=1, help="Número de processos (padrão 1 para baixo uso de CPU).")
    ap.add_argument("--json", type=Path, default=None, help="Grava relatório completo em JSON.")
    args = ap.parse_args()

    check_loot = args.check_loot or args.check_all
    check_quests = args.check_quests or args.check_all

    report = audit(
        args.rules,
        include_legacy=args.include_legacy,
        check_loot=check_loot,
        check_quests=check_quests,
        include_excluded=args.include_excluded,
        workers=args.workers,
    )
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    s = report["summary"]

    print(
        f"Estruturas: {s['worldgen_structures']} (exceções temporárias={s['excluded_structures']}) | "
        f"NBTs lidos: {s['total_nbt_files']} (ativos={s['active_nbts']}, legados={s['legacy_only_nbts']}, órfãos={len(s['orphan_nbts'])})"
    )
    extra = ""
    if check_loot:
        extra += f" | Violações de loot: {s['loot_violations']} | Qualidade/registro loot: {s['loot_quality_issues']}"
    if check_quests:
        extra += f" | Problemas em missões: {s['quest_issues']}"
    if check_loot or check_quests:
        extra += f" | Registro validado: {'sim' if s['registry_checked'] else 'NÃO (cache ausente)'}"
    print(
        f"Violações de blocos: {s['block_violations']} ocorrências "
        f"({s['unique_violating_blocks']} blocos únicos em {s['violating_structures']} estruturas) | "
        f"BlockEntities com carga: {s['be_violations']} | "
        f"Âncoras jigsaw ausentes: {s['jigsaw_anchor_issues']} | "
        f"Barris ativos sem loot: {s['empty_barrels_count']} "
        f"({s['active_barrels_with_loot']}/{s['active_barrels_total']} preenchidos){extra}"
    )

    if report["excluded_structures"]:
        print("\n[EXCEÇÕES TEMPORÁRIAS — IGNORADAS ATÉ INTEGRAÇÃO]")
        for ex in report["excluded_structures"]:
            print(f"  - {ex['structure']} ({', '.join(ex['templates'])}): {ex['reason']}")

    if report["jigsaw_anchor_issues"]:
        print("\n[ÂNCORAS START_JIGSAW_NAME AUSENTES NO START_POOL]")
        for j in report["jigsaw_anchor_issues"]:
            print(
                f"  - {j['structure']}: pede start_jigsaw_name='{j['start_jigsaw_name']}' "
                f"em start_pool='{j['start_pool']}', mas nenhuma peça ({j['start_templates']}) tem esse jigsaw"
            )

    if report["empty_barrel_issues"]:
        print("\n[BARRIS ATIVOS SEM LOOT]")
        for eb in report["empty_barrel_issues"][:30]:
            print(f"  - {eb['structure']} ({eb['nbt']}): {eb['count']} barris vazios (ex: {eb['sample_positions'][:3]})")
        if len(report["empty_barrel_issues"]) > 30:
            print(f"  ... e mais {len(report['empty_barrel_issues']) - 30} peças.")

    if report["be_violations"]:
        print("\n[BLOCK ENTITIES COM DADOS PROIBIDOS]")
        for v in report["be_violations"]:
            print(f"  - {v['structure']} ({v['nbt']}) {v['block']} @ {v['pos']}: {v['keys']}")

    if report["block_violations"]:
        print("\n[BLOCOS ACIMA DA ETAPA OU DO LIMITE DE RECURSO]")
        by_struct = collections.defaultdict(list)
        for v in report["block_violations"]:
            by_struct[(v["structure"], v["dimension"], v["access_tier"])].append(v)
        for (sid, dim, acc), items in sorted(by_struct.items()):
            print(f"  {sid} ({dim}, acesso Era {acc:g}):")
            for v in items:
                sub = f" -> {v['substitute']}" if v["substitute"] else ""
                tag = " [DÚVIDA]" if v["doubt"] else ""
                print(
                    f"    - [{v['kind']}] {v['block']} x{v['count']} "
                    f"(req Era {v['min_tier']:g}) => {v['action']}{sub}{tag}"
                )

    if check_loot and report["loot_violations"]:
        print("\n[TABELAS DE LOOT ACIMA DA ETAPA]")
        by_item = collections.defaultdict(list)
        for v in report["loot_violations"]:
            by_item[(v["item"], v["min_tier"])].append(v)
        for (item, req), rows in sorted(by_item.items()):
            tables = [r["loot_table"] for r in rows]
            print(f"  - {item} (req Era {req:g}): {len(tables)} tabelas ({', '.join(tables[:5])}{'...' if len(tables) > 5 else ''})")

    if check_loot and report["loot_quality_issues"]:
        print("\n[PROBLEMAS DE QUALIDADE/REGISTRO EM TABELAS DE LOOT]")
        for q in report["loot_quality_issues"]:
            print(f"  - {q['loot_table']}: {q['issue']}")

    if check_quests and report["quest_issues"]:
        print("\n[PROBLEMAS EM MISSÕES (recuperacao_tecnologica)]")
        for q in report["quest_issues"]:
            print(f"  - {q['quest']}: {q['issue']}")

    has_fail = bool(
        report["block_violations"]
        or report["be_violations"]
        or report["jigsaw_anchor_issues"]
        or report["empty_barrel_issues"]
        or (check_loot and (report["loot_violations"] or report["loot_quality_issues"]))
        or (check_quests and report["quest_issues"])
    )
    sys.exit(1 if has_fail else 0)


if __name__ == "__main__":
    main()
