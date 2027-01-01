"""Gera, confere e fotografa os modelos da fase 19.

    python tools/structures_p19/make.py p19_aether                 # gera + confere
    python tools/structures_p19/make.py p19_aether --shots         # + folha de fotos no visualizador
    python tools/structures_p19/make.py --front terra              # todos os módulos terra_*.py
    python tools/structures_p19/make.py --all

Escreve somente: structure/<slug>.nbt, template_pool/<slug>.json, loot_table/chests/<slug>.json,
schematics/ascension_<slug>.nbt e pack/structures/f19/<slug>.json. Nunca registra worldgen global.
"""
from __future__ import annotations

import argparse
import importlib
import json
import re
import os
from pathlib import Path
import subprocess
import sys
import time

if __name__ == "__main__" and not sys.flags.utf8_mode:
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv], env=dict(os.environ, PYTHONUTF8="1")))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
DATA = ROOT / "pack/kubejs/data/ascension"

from assentar import assentar  # noqa: E402
from nbt_lib import write_gzip_nbt  # noqa: E402
from structures_p12 import kit as k  # noqa: E402
from structures_p19 import base, check  # noqa: E402


# Uma grafia por categoria: o filtro do visualizador compara o texto exato.
CATEGORY = {
    "aviacao": "aviação", "ciencia": "ciência", "pesquisa": "ciência", "biologia": "ciência",
    "educacao": "educação", "mineracao": "mineração", "fabrica": "indústria", "industria": "indústria",
    "indústria naval": "indústria", "moradia": "habitação", "Costa": "costa", "Naufrágio": "naufrágio",
}


def category(name):
    return CATEGORY.get(name, name)


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def clean(c, slug):
    """Drop properties the block does not have; stop on unknown blocks or values."""
    known = base.states()
    dropped = set()
    for pos, (name, props, nbt) in list(c.blocks.items()):
        spec = known.get(name)
        if spec is None:
            raise KeyError(f"{slug}: bloco fora do índice {name} em {pos}")
        if props and any(a not in spec for a, _ in props):
            dropped |= {f"{name}[{a}]" for a, _ in props if a not in spec}
            c.blocks[pos] = (name, tuple(p for p in props if p[0] in spec), nbt)
        for a, v in c.blocks[pos][1]:
            if v not in spec[a]:
                raise ValueError(f"{slug}: {name}[{a}={v}] fora de {spec[a]} em {pos}")
    if dropped:
        print("      propriedades ignoradas:", ", ".join(sorted(dropped))[:300])


def pool_json(slug, elements, projection="rigid"):
    return dict(name="ascension:" + slug, fallback=base.EMPTY, elements=[
        dict(weight=w, element=dict(element_type="minecraft:single_pool_element", location="ascension:" + s,
                                    projection=projection,
                                    # Lotes das vilas: o marcador do talude precisa virar grama ou ar.
                                    processors="ascension:talude" if slug.startswith(("p19_city_rescue_hq_grupo_", "p19_city_sports_ground_grupo_"))
                                    and projection == "rigid"
                                    else base.EMPTY)) for s, w in elements])


APPLIANCE = re.compile(r"refurbished_furniture:(computer|\w+_(freezer|fridge|stove|microwave|kitchen_sink|electricity_generator))")


def with_appliances(equipment, counts):
    """Eletrodomésticos do modelo entram na ficha, até o teto de 64 unidades do catálogo."""
    out = set(equipment)
    total = sum(counts[b] for b in out)
    for b in sorted(b for b in counts if APPLIANCE.fullmatch(b) and b not in out):
        if total + counts[b] <= 64:
            out.add(b)
            total += counts[b]
    return sorted(out)


def export(spec):
    c = spec.build()
    plan = spec.kind == "schematic"
    if not getattr(c, "finished", False):
        k.finish(c)
    clean(c, spec.slug)
    k_corte = assentar(spec.slug, c)
    if spec.slug in ("p19_small_prospect_mine", "p19_small_prospect_mine_b", "p19_small_prospect_mine_c"):
        from structures_p19.terra_pequenas import acessos_lavra
        k_corte -= acessos_lavra(c)
    path = ROOT / f"pack/schematics/ascension_{spec.slug}.nbt" if plan else DATA / f"structure/{spec.slug}.nbt"
    write_gzip_nbt(path, c.to_nbt())
    if spec.kind == "natural" or spec.pool:
        save(DATA / f"worldgen/template_pool/{spec.slug}.json", pool_json(spec.slug, spec.pool or [(spec.slug, 1)], spec.meta.get("projection", "rigid")))
    for name, elements in spec.pools.items():
        save(DATA / f"worldgen/template_pool/{name}.json", pool_json(name, elements, "terrain_matching" if spec.meta.get("projection") == "terrain_matching" and name.endswith("_grupo_travessa") else "rigid"))
    for name, table in spec.loot.items():
        save(DATA / f"loot_table/chests/{name}.json", table)
    meta = dict(spec.meta)
    counts = c.material_counts()
    items = json.loads((base.OUT / "items.json").read_text(encoding="utf-8"))
    equipment = with_appliances(getattr(c, "equipment", set()) & counts.keys(), counts)
    decoration = meta.pop("decoration") or [b for b in counts if not b.startswith("minecraft:") and b not in equipment][:14]
    recoverable = [] if plan else [b for b in equipment if b not in getattr(c, "fixed", set()) and items.get(b) != "minecraft:air"]
    placement = meta.pop("placement")
    floors = meta.pop("floors")
    record = dict(id=spec.slug, title=meta.pop("title"), kind=spec.kind, category=category(meta.pop("category")),
                  function=meta.pop("function"), organization=meta.pop("organization"), era=meta.pop("era"),
                  dimension=meta.pop("dimension"), biomes=meta.pop("biomes"), equipment=equipment, decoration=decoration,
                  recoverable=recoverable,
                  recovery=meta.pop("recovery") or ("Construção com materiais próprios." if plan else
                                                    "Conferir a ferramenta no Jade, retirar vazio e testar a reinstalação."),
                  manual=meta.pop("manual"), compatibility=meta.pop("compatibility") or
                  ("Core · impressão e operação pendentes" if plan else "Core · sem alimentação"),
                  validation=meta.pop("validation"))
    if floors:
        record["floors"] = floors
    if k_corte and floors:
        record["floors"] = [[n, *(max(0, v - k_corte) for v in alturas)] for n, *alturas in floors]
    if spec.kind == "natural":
        if k_corte:
            placement = dict(placement, ground=placement["ground"] - k_corte, assentado=True)
        record["placement"] = placement
    record.update(meta)
    save(ROOT / f"pack/structures/f19/{spec.slug}.json", record)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("filters", nargs="*")
    ap.add_argument("--front", nargs="*", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--shots", action="store_true")
    ap.add_argument("--views", nargs="*", default=None)
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args()
    modules = sorted(p.stem for p in Path(__file__).parent.glob("*_*.py"))
    for name in modules:
        if a.front and not any(name.startswith(f) for f in a.front):
            continue
        try:
            importlib.import_module("structures_p19." + name)
        except Exception as exc:
            # A half-written module of another front must not stop this one.
            if a.front or a.all:
                raise
            print(f"módulo {name} não carregou: {type(exc).__name__}: {exc}")
    chosen = [s for s in base.SPECS.values() if a.all or a.front and not a.filters or any(f in s.slug for f in a.filters)]
    if not chosen:
        sys.exit("nenhum modelo corresponde ao filtro")
    done = []
    from structures_p19 import shots
    with shots.generation():
        for spec in chosen:
            t = time.time()
            export(spec)
            done.append(spec.slug)
            print(f"gerado {spec.slug} em {time.time() - t:.1f}s")
        failed = [] if a.no_check else check.run([s for s in done])[0]
    if a.shots:
        from structures_p19 import shots
        shots.sheets(done, a.views)
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
