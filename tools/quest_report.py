#!/usr/bin/env python3
"""Relatório de cobertura do livro de quests por capítulo, era e mod.

Uso: python3 tools/quest_report.py   (grava docs/phase18-quest-coverage.md)

Lê os SNBT publicados em pack/config/ftbquests. A era de uma quest é a maior era exigida pelos itens
travados das suas tarefas e das suas dependências; "livre" significa que nenhum item travado aparece.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import registry_index

FTBQ = ROOT / "pack/config/ftbquests/quests"
OUT = ROOT / "docs/phase18-quest-coverage.md"
ID = re.compile(r'"([a-z0-9_.-]+:[a-z0-9_./-]+)"')


def load_quests():
    groups = dict(re.findall(r'id: "([0-9A-F]{16})"\s+title: "((?:[^"\\]|\\.)*)"', (FTBQ / "chapter_groups.snbt").read_text(encoding="utf-8")))
    chapters, quests = [], {}
    for path in sorted((FTBQ / "chapters").glob("*.snbt")):
        text = path.read_text(encoding="utf-8")
        head, body = text.split("\tquests: [\n", 1)
        title = re.findall(r'^\ttitle: "((?:[^"\\]|\\.)*)"', text, re.M)[-1]
        chapter = {"file": path.name, "title": title, "group": groups.get(re.search(r'group: "(\w+)"', head)[1], "?"), "quests": []}
        for block in re.split(r"^\t\t\{\n", body, flags=re.M)[1:]:
            qid = re.search(r'^\t\t\tid: "(\w+)"', block, re.M)[1]
            deps = re.search(r"^\t\t\tdependencies: \[(.*?)\]", block, re.M | re.S)
            tasks = re.search(r"^\t\t\ttasks: \[\n(.*?)^\t\t\t\]", block, re.M | re.S)[1]
            quests[qid] = {
                "chapter": path.name, "deps": re.findall(r"\w{16}", deps[1]) if deps else [],
                "types": re.findall(r'^\t\t\t\t\ttype: "(\w+)"', tasks, re.M),
                "ids": set(ID.findall(tasks)), "optional": "\t\t\toptional: true" in block,
            }
            chapter["quests"].append(qid)
        chapters.append(chapter)
    return chapters, quests


def era_of(quests):
    spec = json.loads((ROOT / "pack/progression/eras.json").read_text(encoding="utf-8"))
    gate = {i: n for n, era in enumerate(spec["eras"], 1) for i in era["gated_items"]}
    memo = {}

    def era(qid):
        if qid not in memo:
            memo[qid] = 0
            q = quests[qid]
            memo[qid] = max([gate.get(i, 0) for i in q["ids"]] + [era(d) for d in q["deps"] if d in quests] + [0])
        return memo[qid]

    return {q: era(q) for q in quests}


def main():
    chapters, quests = load_quests()
    eras = era_of(quests)
    out = ["# Fase 18: cobertura do livro de quests", "",
           "Gerado por `tools/quest_report.py`. Não edite à mão.", ""]
    types = Counter(t for q in quests.values() for t in q["types"])
    manual = sum(all(t == "checkmark" for t in q["types"]) for q in quests.values())
    out += [f"**{len(chapters)} capítulos, {len(quests)} quests, {sum(types.values())} tarefas, "
            f"{sum(q['optional'] for q in quests.values())} opcionais, {manual} só com confirmação manual.**", "",
            "Tarefas por tipo: " + ", ".join(f"{k} {v}" for k, v in types.most_common()) + ".", "",
            "## Por era exigida", "", "| Era | Quests |", "|---|---:|"]
    names = ["livre", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
    count = Counter(eras.values())
    out += [f"| {names[n]} | {count[n]} |" for n in range(11)]
    out += ["", "## Por capítulo", "", "| Grupo | Capítulo | Arquivo | Quests | Manuais | Eras |", "|---|---|---|---:|---:|---|"]
    for c in sorted(chapters, key=lambda c: (c["group"], c["file"])):
        qs = [quests[q] for q in c["quests"]]
        found = sorted({eras[q] for q in c["quests"]})
        out.append(f"| {c['group']} | {c['title']} | `{c['file']}` | {len(qs)} | "
                   f"{sum(all(t == 'checkmark' for t in q['types']) for q in qs)} | {names[found[0]]} a {names[found[-1]]} |")

    registry = registry_index.load()
    if registry is None:
        print("SKIPPED (not verified): mod coverage needs the JARs (tools/registry_index.py)")
    else:
        catalog = {m["project_id"]: m for m in json.loads((ROOT / "pack/catalog.json").read_text(encoding="utf-8"))["mods"]}
        lock = json.loads((ROOT / "pack/lock.json").read_text(encoding="utf-8"))["mods"]
        per_ns = Counter(i.split(":")[0] for i in registry["items"])
        used = defaultdict(set)
        for qid, q in quests.items():
            for i in q["ids"]:
                used[i.split(":")[0]].add(qid)
        play, other = [], Counter()
        for mod in lock:
            entry = catalog.get(mod["project_id"], {})
            ns = entry.get("mod_id", "?")
            items = per_ns.get(ns, 0)
            if items >= 3:
                play.append((entry.get("name", ns), ns, items, len(used.get(ns, ()))))
            else:
                other["só cliente" if mod["sides"] == ["client"] else "só servidor" if mod["sides"] == ["server"] else "biblioteca, otimização ou mundo"] += 1
        out += ["", "## Por mod com itens próprios", "",
                "Conta as quests cujas tarefas pedem um item, estrutura, dimensão ou criatura do mod. Zero não é erro por si só: "
                "mods de decoração, compatibilidade e variações de blocos ficam nos guias gerais.", "",
                "| Mod | Namespace | Itens | Quests |", "|---|---|---:|---:|"]
        out += [f"| {n} | `{ns}` | {i} | {q} |" for n, ns, i, q in sorted(play, key=lambda r: (-r[3], r[0].lower()))]
        out += ["", "Sem itens próprios (sem tutorial): " + ", ".join(f"{v} {k}" for k, v in other.most_common()) + "."]
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(out[4])


if __name__ == "__main__":
    main()
