"""Shared layout and validation helpers for Phase 11 modular questbook chapters.

Guarantees:
- Deterministic positive signed-64-bit IDs via questbook_lib.quest().
- Automatic snake/column grid coordinates (dx=2.4, dy=1.8) with zero overlapping nodes.
- Consistent PT-BR didactic structure and honest [Checklist manual] labeling.
"""
from questbook_lib import (
    make_checkmark_task,
    make_dimension_task,
    make_item_task,
    make_structure_task,
    make_table_reward,
    make_xp_reward,
    quest,
)


def make_track_chapter(
    filename: str,
    title: str,
    subtitle: str,
    icon: str,
    steps: list[dict],
    cols: int = 6,
    dx: float = 2.4,
    dy: float = 1.9,
) -> dict:
    """Build a readable, non-overlapping snake-layout chapter from didactic step dicts.

    Each step dict supports:
      key (str, required), title (str), subtitle (str), desc (list[str]),
      item (str | list[tuple[str,int]] | None), dim (tuple[str,str] | None),
      struct (tuple[str,str] | None), check (str | None),
      xp (int), table (tuple[str,str] | None), icon (str | None),
      shape (str), size (float), optional (bool), deps (list[str] | None)
    If `deps` is omitted on step index > 0, it chains linearly to the previous step.
    """
    quests = []
    for i, s in enumerate(steps):
        row = i // cols
        col = i % cols
        if row % 2 == 1:
            col = (cols - 1) - col
        x = round(col * dx, 2)
        y = round(row * dy, 2)

        key = s["key"]
        tasks = []
        if s.get("item"):
            it = s["item"]
            if isinstance(it, str):
                tasks.append(make_item_task(f"{key}_{s.get('task_id') or 'i'}", it, 1))
            else:
                for j, (iid, cnt) in enumerate(it):
                    # first_id mantém o ID da tarefa única que existia antes da troca.
                    sid = s["first_id"] if j == 0 and s.get("first_id") else f"i{j}"
                    tasks.append(make_item_task(f"{key}_{sid}", iid, cnt))
        if s.get("dim"):
            dim_id, dim_title = s["dim"]
            tasks.append(make_dimension_task(f"{key}_{s.get('task_id') or 'd'}", dim_id, dim_title))
        if s.get("struct"):
            st_id, st_title = s["struct"]
            tasks.append(make_structure_task(f"{key}_{s.get('task_id') or 's'}", st_id, st_title))
        if s.get("check"):
            sid = "c" if len(tasks) else s.get("task_id") or "c"
            tasks.append(make_checkmark_task(f"{key}_{sid}", s["check"]))
        if not tasks:
            tasks.append(make_checkmark_task(f"{key}_c", s["title"]))

        rewards = [make_xp_reward(key, s.get("xp", 60))]
        if s.get("table"):
            tkey, tmode = s["table"]
            rewards.append(make_table_reward(key, tkey, tmode))

        deps = s.get("deps")
        if deps is None:
            deps = [steps[i - 1]["key"]] if i > 0 else []

        q_icon = s.get("icon")
        if not q_icon and s.get("item"):
            q_icon = s["item"] if isinstance(s["item"], str) else s["item"][0][0]
        if not q_icon:
            q_icon = icon

        quests.append(
            quest(
                key,
                x,
                y,
                s["title"],
                s["subtitle"],
                s["desc"],
                tasks,
                deps=deps,
                rewards=rewards,
                icon=q_icon,
                shape=s.get("shape", "gear" if i == 0 else "circle"),
                size=s.get("size", 1.15 if i == 0 else 1.0),
                optional=s.get("optional", False),
                min_required_dependencies=1 if s.get("any_dep") else 0,
            )
        )
    return {
        "filename": filename,
        "title": title,
        "subtitle": subtitle,
        "icon": icon,
        "quests": quests,
    }


def step(
    key: str,
    title: str,
    subtitle: str,
    what: str,
    how: str,
    tip: str,
    *,
    item=None,
    dim=None,
    struct=None,
    check=None,
    xp: int = 70,
    table=None,
    icon: str | None = None,
    shape: str = "circle",
    size: float = 1.0,
    optional: bool = True,
    deps=None,
    any_dep: bool = False,
    task_id: str | None = None,
    first_id: str | None = None,
) -> dict:
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "desc": [p for p in (what, how, tip) if p],
        "item": item,
        "dim": dim,
        "struct": struct,
        "check": check,
        "xp": xp,
        "table": table,
        "icon": icon,
        "shape": shape,
        "size": size,
        "optional": optional,
        "deps": deps,
        "any_dep": any_dep,
        "task_id": task_id,
        "first_id": first_id,
    }
