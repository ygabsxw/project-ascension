"""Fase 18: escrita compacta de quests e layout em árvore.

Tarefas em texto, separadas por ";":
  mod:item*4            posse do item (não consome)
  ?texto                confirmação manual do jogador
  D:dimensão|título     visita a uma dimensão
  S:estrutura|título    visita a uma estrutura
  K:entidade*3|título   abates
  A:avanço|título       avanço vanilla ou de mod
  B:bioma|título        visita a um bioma
  DOC:GEN-047|título    documento narrativo (livro com custom_data próprio)
  prefixo "~"           tarefa opcional

Recompensas em texto: "60;T:tabela;C:tabela;mod:item*4" (XP, sorteio, escolha e itens).
"""
from questbook_lib import (
    make_checkmark_task, make_component_task, make_dimension_task, make_item_reward, make_item_task,
    make_kill_task, make_simple_task, make_structure_task, make_table_reward, make_xp_reward, qlink, quest,
)

MANUAL = "[Confirmação manual] "


def _split(text: str) -> tuple[str, str | None]:
    head, _, title = text.partition("|")
    return head.strip(), title.strip() or None


def _amount(text: str) -> tuple[str, int]:
    head, _, count = text.partition("*")
    return head, int(count or 1)


def parse_tasks(key: str, text: str) -> list[dict]:
    tasks = []
    for n, raw in enumerate(filter(None, (part.strip() for part in text.split(";")))):
        optional = raw.startswith("~")
        raw = raw.lstrip("~")
        tkey = f"{key}_{n}"
        if raw.startswith("?"):
            task = make_checkmark_task(tkey, MANUAL + raw[1:].strip())
        else:
            kind, sep, rest = raw.partition(":")
            if kind in ("D", "S", "K", "A", "B", "DOC") and sep:
                body, title = _split(rest)
                if kind == "D":
                    task = make_dimension_task(tkey, body, title)
                elif kind == "S":
                    task = make_structure_task(tkey, body, title)
                elif kind == "K":
                    entity, count = _amount(body)
                    task = make_kill_task(tkey, entity, count, title)
                elif kind == "A":
                    task = make_simple_task(tkey, "advancement", body, title)
                elif kind == "B":
                    task = make_simple_task(tkey, "biome", body, title)
                else:
                    task = make_component_task(
                        tkey, "minecraft:written_book",
                        '{ "minecraft:custom_data": { ascension_doc: "' + body + '" } }',
                        title or f"Documento {body}")
            else:
                body, title = _split(raw)
                item, count = _amount(body)
                task = make_item_task(tkey, item, count, title)
        if optional:
            task["optional"] = True
        tasks.append(task)
    return tasks


def parse_rewards(key: str, text: str) -> list[dict]:
    rewards = []
    for n, raw in enumerate(filter(None, (part.strip() for part in text.split(";")))):
        if raw.isdigit():
            rewards.append(make_xp_reward(key, int(raw)))
        elif raw.startswith(("T:", "C:")):
            rewards.append(make_table_reward(f"{key}.{n}", raw[2:], "random" if raw[0] == "T" else "choice"))
        else:
            item, count = _amount(raw)
            rewards.append(make_item_reward(f"{key}.{n}", item, count))
    return rewards


def N(key, title, subtitle, text, tasks, deps="", rewards="60", **extra) -> dict:
    """Um nó de capítulo. ``deps`` lista chaves separadas por espaço; "|" no lugar do espaço = basta uma."""
    any_dep = "|" in deps
    keys = deps.replace("|", " ").split()
    paragraphs = [p.strip() for p in text.strip().split("\n") if p.strip()]
    return {"key": key, "title": title, "subtitle": subtitle, "desc": paragraphs, "tasks": tasks,
            "deps": keys, "any_dep": any_dep, "rewards": rewards, **extra}


def tree_positions(nodes: list[dict], dx: float = 2.0, dy: float = 1.5) -> dict[str, tuple[float, float]]:
    """Coluna = profundidade no grafo; linha = ramo. Cada ramo ocupa faixas próprias, sem linhas cruzando nós."""
    order = {n["key"]: i for i, n in enumerate(nodes)}
    depth: dict[str, int] = {}
    by_key = {n["key"]: n for n in nodes}

    def level(key: str) -> int:
        if key not in depth:
            inner = [d for d in by_key[key]["deps"] if d in by_key]
            depth[key] = 1 + max((level(d) for d in inner), default=-1)
        return depth[key]

    children: dict[str, list[str]] = {}
    roots = []
    for node in nodes:
        level(node["key"])
        inner = [d for d in node["deps"] if d in by_key]
        if inner:
            parent = max(inner, key=lambda d: (level(d), -order[d]))
            children.setdefault(parent, []).append(node["key"])
        else:
            roots.append(node["key"])
    height: dict[str, int] = {}

    def reach(key: str) -> int:
        height[key] = 1 + max((reach(c) for c in children.get(key, [])), default=0)
        return height[key]

    lane = 0
    rows: dict[str, float] = {}

    def place(key: str) -> float:
        nonlocal lane
        kids = children.get(key, [])
        if not kids:
            rows[key] = lane
            lane += 1
        else:
            # O ramo mais longo segue reto; os demais abrem para baixo.
            ys = [place(c) for c in sorted(kids, key=lambda c: (-height[c], order[c]))]
            rows[key] = ys[0]
        return rows[key]

    for root in roots:
        reach(root)
        place(root)
    return {k: (round(depth[k] * dx, 2), round(rows[k] * dy, 2)) for k in rows}


def crossings(chapter: dict) -> int:
    """Quantas linhas de dependência passam por cima de outra quest."""
    pos = {q["id"]: (q["x"], q["y"]) for q in chapter["quests"]}
    found = 0
    for q in chapter["quests"]:
        for d in q["deps"]:
            if d not in pos:
                continue
            (x1, y1), (x2, y2) = pos[d], pos[q["id"]]
            span = (x2 - x1) ** 2 + (y2 - y1) ** 2
            for other, (x0, y0) in pos.items():
                if other in (d, q["id"]) or not span:
                    continue
                t = ((x0 - x1) * (x2 - x1) + (y0 - y1) * (y2 - y1)) / span
                if 0.02 < t < 0.98 and abs((x2 - x1) * (y1 - y0) - (x1 - x0) * (y2 - y1)) / span ** 0.5 < 0.45:
                    found += 1
    return found


def relayout(chapter: dict, dx: float = 2.0, dy: float = 1.5) -> dict:
    """Recalcula as posições de um capítulo já montado, depois de mudar dependências. Não muda IDs."""
    ids = {q["id"]: q["key"] for q in chapter["quests"]}
    nodes = [{"key": q["key"], "deps": [ids[d] for d in q["deps"] if d in ids]} for q in chapter["quests"]]
    pos = tree_positions(nodes, dx, dy)
    for q in chapter["quests"]:
        q["x"], q["y"] = pos[q["key"]]
    # Quests com vários pais ainda podem cruzar outra quest: move uma por vez para a faixa livre que mais ajuda.
    best = crossings(chapter)
    lanes = [n * dy / 2 for n in range(-4, int(2 * max(y for _, y in pos.values()) / dy) + 5)]
    while best:
        options = []
        for q in chapter["quests"]:
            old = q["y"]
            for y in lanes:
                if any(o is not q and abs(o["x"] - q["x"]) < 0.1 and abs(o["y"] - y) < dy * 0.9 for o in chapter["quests"]):
                    continue
                q["y"] = round(y, 2)
                score = crossings(chapter)
                if score < best:
                    options.append((score, abs(y - old), q["key"], y))
            q["y"] = old
        if not options:
            break
        best, _, key, y = min(options)
        next(q for q in chapter["quests"] if q["key"] == key)["y"] = round(y, 2)
    bottom = max(q["y"] for q in chapter["quests"]) + dy * 1.4
    for i, link in enumerate(chapter.get("quest_links", [])):
        link["x"], link["y"] = i * dx, bottom
    return chapter


def tree_chapter(filename: str, title: str, subtitle: str, icon: str, nodes: list[dict],
                 dx: float = 2.0, dy: float = 1.5, links: list[str] | None = None, **chapter) -> dict:
    """Capítulo com layout em árvore. ``links`` lista chaves de quests de outros capítulos, mostradas embaixo."""
    pos = tree_positions(nodes, dx, dy)
    quests = []
    for i, n in enumerate(nodes):
        tasks = parse_tasks(n["key"], n["tasks"])
        first = next((t.get("item") for t in tasks if t["type"] == "item"), None)
        x, y = pos[n["key"]]
        root = not [d for d in n["deps"] if d in pos]
        q = quest(
            n["key"], x, y, n["title"], n["subtitle"], n["desc"], tasks,
            deps=n["deps"], rewards=parse_rewards(n["key"], n["rewards"]),
            icon=n.get("icon") or first or icon,
            shape=n.get("shape", "gear" if root else "circle"),
            size=n.get("size", 1.25 if root else 1.0),
            optional=n.get("optional", True),
        )
        for flag in ("any_dep", "hide_text_until_complete", "hide_until_deps_complete", "hide_details_until_startable"):
            if n.get(flag):
                q[flag] = True
        quests.append(q)
    bottom = max(y for _, y in pos.values()) + dy * 1.4
    quest_links = [qlink(f"{filename}.{target}", target, i * dx, bottom) for i, target in enumerate(links or [])]
    return {"filename": filename, "title": title, "subtitle": subtitle, "icon": icon,
            "quests": quests, "quest_links": quest_links, **chapter}
