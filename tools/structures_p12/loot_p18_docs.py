"""Fase 18: documentos da campanha nas arcas, conforme a sala.

``doc_pools(key)`` recebe o nome da tabela sem "chests/" e devolve os pools extras. Cada pool sorteia no máximo
um livro. Com Lootr, cada jogador sorteia o seu.
"""
from __future__ import annotations

from questbook_data.p18_documents import book_components, docs_for_table

DOCS_PER_POOL = 4
DOC_WEIGHT = 10
EMPTY_SHARE = 0.35


def doc_pools(key: str) -> list[dict]:
    ids = docs_for_table(key.removeprefix("chests/"))
    pools = []
    for start in range(0, len(ids), DOCS_PER_POOL):
        group = ids[start:start + DOCS_PER_POOL]
        entries = [{
            "type": "minecraft:item",
            "name": "minecraft:written_book",
            "weight": DOC_WEIGHT,
            "functions": [{"function": "minecraft:set_components", "components": book_components(i)}],
        } for i in group]
        empty = round(DOC_WEIGHT * len(group) * EMPTY_SHARE / (1 - EMPTY_SHARE))
        entries.append({"type": "minecraft:empty", "weight": empty})
        pools.append({"rolls": 1, "entries": entries})
    return pools
