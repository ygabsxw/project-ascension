#!/usr/bin/env python3
"""Aplica automaticamente as trocas de itens acima da etapa nas tabelas de loot ativas.

Passo pós-gerador determinístico e idempotente (segunda execução não altera nenhum arquivo):
  - mapeia todas as tabelas de loot referenciadas por estruturas naturais ativas
    (incluindo refinaria orbital e demais estruturas de worldgen);
  - calcula a etapa mínima de acesso (min_access) de cada tabela;
  - substitui qualquer entrada de pool cujo item em loot_rules tenha min_tier > min_access
    por um substituto temático da etapa (definido em tools/structure_progression_rules.json),
    evitando duplicatas no mesmo pool, preservando pesos/funções e impedindo pools vazios;
  - valida JSON resultante e existência de todos os itens no registro local (quando presente).

Uso:
    python tools/apply_loot_progression.py
    python tools/apply_loot_progression.py --dry-run
    python tools/apply_loot_progression.py --json dist/apply_loot.json
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from audit_structure_progression import (
    DEFAULT_RULES,
    LOOT_DIR,
    STRUCT_DIR,
    _parse_nbt_worker,
    load_worldgen_index,
)
import registry_index


def access_band(min_access: float) -> str:
    if min_access < 2.0:
        return "era1"
    if min_access < 7.0:
        return "era2"
    if min_access < 7.2:
        return "space_t1"
    return "space_t2"


def collect_active_loot_access(rules: dict) -> dict[str, tuple[float, list[str], list[str]]]:
    """Retorna {loot_table_id: (min_access_tier, sorted_dims, sorted_struct_ids)}."""
    dim_tiers: dict[str, float] = rules["dimension_access_tier"]
    struct_overrides: dict[str, float] = rules.get("structure_access_overrides", {})
    forbidden_be_keys: list[str] = rules.get("forbidden_block_entity_keys", [])

    structures, pools, _ = load_worldgen_index()
    nbt_data = {}
    for nf in sorted(STRUCT_DIR.glob("*.nbt")):
        stem, info = _parse_nbt_worker((str(nf), forbidden_be_keys))
        nbt_data[stem] = info

    loot_to_structs: dict[str, set[str]] = collections.defaultdict(set)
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
        for stem in reached:
            for lt in nbt_data[stem]["loot_tables"]:
                loot_to_structs[lt].add(sid)

    out: dict[str, tuple[float, list[str], list[str]]] = {}
    for lt_id, sids_set in sorted(loot_to_structs.items()):
        sids = sorted(sids_set)
        min_access = min(
            struct_overrides.get(s, dim_tiers.get(structures[s]["dim_key"], 1.0))
            for s in sids
        )
        dims = sorted({structures[s]["dim_key"] for s in sids})
        out[lt_id] = (min_access, dims, sids)
    return out


def _normalize_candidate(cand) -> tuple[str, list[int] | None]:
    if isinstance(cand, str):
        return cand, None
    return cand["item"], cand.get("count")


def _candidate_list_for(item: str, band: str, rules: dict) -> list[tuple[str, list[int] | None]]:
    lrule = rules["loot_rules"].get(item, {})
    rep_map = lrule.get("replacements", {})
    raw = list(rep_map.get(band, []))
    # Fall back gracefully to lower/general bands
    if band == "era2":
        raw.extend(rep_map.get("era1", []))
    elif band == "space_t2":
        raw.extend(rep_map.get("space_t1", []))
    fallbacks = rules.get("loot_tier_fallbacks", {})
    raw.extend(fallbacks.get(band, []))
    if band != "era1":
        raw.extend(fallbacks.get("era1", []))
    seen = set()
    out = []
    for entry in raw:
        nm, cnt = _normalize_candidate(entry)
        if nm not in seen:
            seen.add(nm)
            out.append((nm, cnt))
    return out


def _needs_replacement(item: str, min_access: float, loot_rules: dict) -> bool:
    lrule = loot_rules.get(item)
    if not lrule:
        return False
    return float(lrule["min_tier"]) > min_access and lrule.get("max_count_below_tier") is None


def _is_candidate_allowed(item: str, min_access: float, loot_rules: dict) -> bool:
    lrule = loot_rules.get(item)
    return not lrule or float(lrule["min_tier"]) <= min_access


def _clamp_entry_count(entry: dict, cap: int) -> bool:
    """Limita set_count de uma entrada ao teto `cap` sem alterar o peso (weight)."""
    changed = False
    for fn in entry.get("functions", []):
        if fn.get("function") != "minecraft:set_count":
            continue
        cnt = fn.get("count")
        if isinstance(cnt, (int, float)):
            if int(cnt) > cap:
                fn["count"] = int(cap)
                changed = True
        elif isinstance(cnt, dict):
            lo = int(cnt.get("min", 1))
            hi = int(cnt.get("max", lo))
            if hi > cap:
                new_hi = int(cap)
                new_lo = min(lo, max(1, new_hi - 1))
                if "type" in cnt:
                    cnt["min"] = new_lo
                    cnt["max"] = new_hi
                elif new_lo == new_hi:
                    fn["count"] = new_lo
                else:
                    cnt["min"] = new_lo
                    cnt["max"] = new_hi
                changed = True
            elif lo > cap:
                cnt["min"] = int(cap)
                changed = True
    return changed


def _has_set_count(entry: dict) -> bool:
    return any(fn.get("function") == "minecraft:set_count" for fn in entry.get("functions", []))


def _with_count(entry: dict, count_range: list[int] | None) -> dict:
    if not count_range or _has_set_count(entry):
        return entry
    lo, hi = int(count_range[0]), int(count_range[1])
    if lo == 1 and hi == 1:
        return entry
    fn = {
        "function": "minecraft:set_count",
        "count": lo if lo == hi else {"min": lo, "max": hi},
    }
    entry.setdefault("functions", []).append(fn)
    return entry


def apply_loot_progression(rules_path: Path, dry_run: bool = False) -> dict:
    rules = json.loads(rules_path.read_text(encoding="utf-8"))
    loot_rules: dict[str, dict] = rules.get("loot_rules", {})
    active_tables = collect_active_loot_access(rules)

    reg = registry_index.load()
    known_items = (reg["items"] | reg["models"] | registry_index.pack_items()) if reg else None

    tables_changed = 0
    entries_changed = 0
    entries_capped = 0
    pairs_changed: set[tuple[str, str]] = set()
    pairs_capped: set[tuple[str, str]] = set()
    unique_removed: set[str] = set()
    unique_capped: set[str] = set()
    replacements_counter: collections.Counter[tuple[str, str]] = collections.Counter()
    table_summaries: dict[str, dict] = {}

    for lf in sorted(LOOT_DIR.rglob("*.json")):
        rel = lf.relative_to(LOOT_DIR).with_suffix("").as_posix()
        lt_id = f"ascension:{rel}"
        if lt_id not in active_tables:
            continue
        min_access, dims, sids = active_tables[lt_id]
        band = access_band(min_access)
        data = json.loads(lf.read_text(encoding="utf-8"))
        new_data = copy.deepcopy(data)

        table_changed = False
        table_removed: list[str] = []
        table_added: list[str] = []
        table_capped: list[str] = []

        for pool in new_data.get("pools", []):
            entries = pool.get("entries", [])
            # Collect valid item names already kept in this pool
            kept_names: set[str] = set()
            for e in entries:
                if e.get("type") == "minecraft:item" and e.get("name"):
                    if not _needs_replacement(e["name"], min_access, loot_rules):
                        kept_names.add(e["name"])

            new_entries: list[dict] = []
            entry_by_name: dict[str, dict] = {}
            for e in entries:
                if e.get("type") == "minecraft:item" and e.get("name"):
                    nm = e["name"]
                    if _needs_replacement(nm, min_access, loot_rules):
                        # Pick first allowed candidate not already in this pool
                        cands = [
                            (cn, cc)
                            for cn, cc in _candidate_list_for(nm, band, rules)
                            if _is_candidate_allowed(cn, min_access, loot_rules)
                            and (known_items is None or cn in known_items)
                        ]
                        if not cands:
                            raise ValueError(f"Sem substituto válido para {nm} (band={band}, table={lt_id})")
                        chosen = None
                        for cn, cc in cands:
                            if cn not in kept_names:
                                chosen = (cn, cc)
                                break
                        table_changed = True
                        entries_changed += 1
                        pairs_changed.add((lt_id, nm))
                        unique_removed.add(nm)
                        table_removed.append(nm)
                        if chosen is not None:
                            cn, cc = chosen
                            kept_names.add(cn)
                            repl = copy.deepcopy(e)
                            repl["name"] = cn
                            _with_count(repl, cc)
                            new_entries.append(repl)
                            entry_by_name[cn] = repl
                            replacements_counter[(nm, cn)] += 1
                            table_added.append(cn)
                        else:
                            # All candidates already present in this pool: merge weight into first candidate
                            cn, _ = cands[0]
                            w = int(e.get("weight", 1))
                            target = entry_by_name.get(cn)
                            if target is not None:
                                target["weight"] = int(target.get("weight", 1)) + w
                            else:
                                # Target appears later in entries; attach to first matching entry after loop
                                repl = copy.deepcopy(e)
                                repl["name"] = cn
                                new_entries.append(repl)
                            replacements_counter[(nm, cn)] += 1
                            table_added.append(cn)
                        continue
                    # Item kept: check if it has a scrap count cap below its tier
                    lrule = loot_rules.get(nm)
                    if lrule and lrule.get("max_count_below_tier") is not None and float(lrule["min_tier"]) > min_access:
                        if _clamp_entry_count(e, int(lrule["max_count_below_tier"])):
                            table_changed = True
                            entries_capped += 1
                            pairs_capped.add((lt_id, nm))
                            unique_capped.add(nm)
                            table_capped.append(nm)
                new_entries.append(e)
                if e.get("type") == "minecraft:item" and e.get("name") and e["name"] not in entry_by_name:
                    entry_by_name[e["name"]] = e

            # Deduplicate if fallback merged with an entry that appeared later in the pool
            dedup_entries: list[dict] = []
            seen_item_entry: dict[str, dict] = {}
            for e in new_entries:
                if e.get("type") == "minecraft:item" and e.get("name") and not any(
                    fn.get("function") == "minecraft:set_components" for fn in e.get("functions", [])
                ):
                    nm = e["name"]
                    if nm in seen_item_entry:
                        seen_item_entry[nm]["weight"] = int(seen_item_entry[nm].get("weight", 1)) + int(e.get("weight", 1))
                        continue
                    seen_item_entry[nm] = e
                dedup_entries.append(e)

            # Guarantee non-empty pool with at least 1 real item
            has_real_item = any(e.get("type") == "minecraft:item" and e.get("name") for e in dedup_entries)
            if not has_real_item:
                raise RuntimeError(f"Pool sem item real após substituição em {lt_id}")
            pool["entries"] = dedup_entries

        if table_changed:
            tables_changed += 1
            table_summaries[lt_id] = {
                "min_access": min_access,
                "dims": dims,
                "structures": sids,
                "removed": sorted(set(table_removed)),
                "added": sorted(set(table_added)),
                "capped": sorted(set(table_capped)),
            }
            if not dry_run:
                lf.write_text(json.dumps(new_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    return {
        "dry_run": dry_run,
        "registry_checked": known_items is not None,
        "active_tables_scanned": len(active_tables),
        "tables_changed": tables_changed,
        "pairs_changed": len(pairs_changed),
        "entries_changed": entries_changed,
        "unique_items_removed": len(unique_removed),
        "pairs_capped": len(pairs_capped),
        "entries_capped": entries_capped,
        "unique_items_capped": len(unique_capped),
        "replacements": [
            {"from": a, "to": b, "count": c}
            for (a, b), c in sorted(replacements_counter.items(), key=lambda kv: (-kv[1], kv[0]))
        ],
        "tables": table_summaries,
    }


def main():
    ap = argparse.ArgumentParser(description="Aplica substituições de loot por etapa definidas em structure_progression_rules.json.")
    ap.add_argument("--rules", type=Path, default=DEFAULT_RULES, help="Caminho do arquivo JSON de regras.")
    ap.add_argument("--dry-run", action="store_true", help="Apenas simula sem gravar arquivos.")
    ap.add_argument("--json", type=Path, default=None, help="Salva o resumo em JSON.")
    args = ap.parse_args()

    res = apply_loot_progression(args.rules, dry_run=args.dry_run)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    mode = "[DRY-RUN] " if args.dry_run else ""
    print(
        f"{mode}Tabelas ativas lidas: {res['active_tables_scanned']} | "
        f"Tabelas alteradas: {res['tables_changed']} | "
        f"Pares trocados: {res['pairs_changed']} ({res['entries_changed']} entradas, {res['unique_items_removed']} itens) | "
        f"Pares limitados (teto): {res['pairs_capped']} ({res['entries_capped']} entradas, {res['unique_items_capped']} itens) | "
        f"Registro validado: {'sim' if res['registry_checked'] else 'NÃO (cache ausente)'}"
    )


if __name__ == "__main__":
    main()
