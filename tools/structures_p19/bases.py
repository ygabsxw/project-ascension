"""Forma própria das seis bases espaciais da fase 12 (lua, Vênus, Mercúrio, Glacio, Marte e órbita).

    python tools/structures_p19/bases.py lunar                 # gera a prévia em dist/bases e confere
    python tools/structures_p19/bases.py lunar --shots         # + folha de fotos no visualizador
    python tools/structures_p19/bases.py lunar --shots --views iso iso3 low cut3-7
    python tools/structures_p19/bases.py --pack                # confere os arquivos já gravados no pack

Os registros (ID, conjunto, salt, espaçamento, bioma, altura e loot) continuam em structures_p12/space.py.
Aqui só mudam os modelos do pool. Os NBT antigos ficam no pack: um mundo aberto pode ter uma construção
começada com eles. Quem grava no pack é tools/generate_structures.py --only <id>; este comando só escreve em dist.
"""
from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

if __name__ == "__main__" and not sys.flags.utf8_mode:
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv], env=dict(os.environ, PYTHONUTF8="1")))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from nbt_lib import nbt_string, read_gzip_nbt, write_gzip_nbt  # noqa: E402
from structures_p12 import kit as k  # noqa: E402
from structures_p19 import base  # noqa: E402

DIST = ROOT / "dist/bases/nbt"
PACK = ROOT / "pack/kubejs/data/ascension/structure"
MODULES = ("bases_lua", "bases_venus", "bases_mercurio", "bases_glacio", "bases_marte", "bases_orbita")
CENTRO = "ascension:centro"
FALLS = re.compile(r"(:|_)(sand|gravel|concrete_powder)$")  # areia da Lua, de Marte e de Vênus também cai

# Tudo aqui repete o que a construção já tinha: camada do piso (-start_y-1), loot e número de arcas por modelo.
# size é o teto; X fica fixo para o alcance medido por spacing.py continuar o mesmo, Z pode ser menor (ímpar).
LAND = dict(size=(59, 30, 59), orbit=False)
FAMILY = {
    "lunar_mining_colony": dict(LAND, ground=2, loot="p12_lunar_colony", chests=(3,)),
    "venus_atmospheric_lab": dict(LAND, ground=1, loot="p12_venus_lab", chests=(2,)),
    "mercury_solar_observatory": dict(LAND, ground=2, loot="p12_mercury_obs", chests=(2,)),
    "glacio_cryo_outpost": dict(LAND, ground=2, loot="p12_glacio_cryo", chests=(2,)),
    "mars_biosphere": dict(LAND, ground=2, loot="p12_martian_garden", chests=(2,)),
    "orbital_derelict": dict(size=(75, 31, 75), orbit=True, ground=10, loot="p12_orbital", chests=(3, 4)),
}
MODELS: dict[str, dict] = {}


def family(loc):
    return next(s for s in FAMILY if loc.startswith(s))


def template(loc, floors=()):
    """Modelo de pool. floors = [(nome, base, topo, corte)], só para as fotos."""
    assert "_f19" in loc and loc not in MODELS, loc

    def deco(fn):
        MODELS[loc] = dict(build=fn, floors=list(floors), sid=family(loc))
        return fn
    return deco


def load():
    for name in MODULES:
        if (Path(__file__).parent / f"{name}.py").is_file():
            try:
                importlib.import_module("structures_p19." + name)
            except Exception as exc:  # o módulo de outra frente pode estar pela metade
                print(f"módulo {name} não carregou: {type(exc).__name__}: {exc}")


def centre(c, orbit):
    """Encaixe central do espaçamento: volta a ser o bloco que substitui. Em órbita fica em Y=10, no chão em Y=0."""
    x, y, z = (c.sx - 1) // 2, 10 if orbit else 0, (c.sz - 1) // 2
    old = c.blocks.get((x, y, z))
    if not old or old[0] == k.AIR or old[2]:
        raise ValueError(f"o centro {(x, y, z)} precisa de um bloco comum")
    name, props, _ = old
    final = name + ("[" + ",".join(f"{a}={v}" for a, v in props) + "]" if props else "")
    c.set(x, y, z, "minecraft:jigsaw", {"orientation": "up_north"}, {a: nbt_string(v) for a, v in dict(
        id="minecraft:jigsaw", pool="minecraft:empty", name=CENTRO, target="minecraft:empty", final_state=final,
        joint="aligned").items()})


def build(loc):
    """Modelo pronto para o gerador: estados conferidos e encaixe central. A identidade entra depois."""
    from structures_p19 import make
    if loc not in MODELS:
        load()
    m = MODELS[loc]
    c = m["build"]()
    if not getattr(c, "finished", False):
        k.finish(c)
    make.clean(c, loc)
    centre(c, FAMILY[m["sid"]]["orbit"])
    c.phase19 = True  # o equipamento já foi posto à mão: tech_integration não acrescenta nada
    return c


def inspect(loc, path):
    """(erros, avisos, medidas) de um NBT. Junta os limites desta tarefa com a vistoria comum da fase 19."""
    import audit_structures as policy
    from f19 import catalog
    from structures_p19 import check
    fam = FAMILY[family(loc)]
    n = read_gzip_nbt(path)
    states = json.loads((base.OUT / "real/states.json").read_text(encoding="utf-8"))
    errors, counts, tables = [], Counter(), []
    (sx, sy, sz), top = n["size"], fam["size"]
    if sx != top[0] or sy > top[1] or sz > top[2] or sz % 2 == 0:
        errors.append(f"tamanho {n['size']}: X={top[0]}, Y até {top[1]}, Z ímpar até {top[2]}")
    for p in n["palette"]:
        name, props = p["Name"], p.get("Properties", {})
        if name not in states:
            errors.append(f"fora do registro do servidor: {name}")
            continue
        errors += [f"estado inválido {name}[{a}={v}]" for a, v in props.items() if v not in states[name].get(a, ())]
        if name.startswith("everycomp:"):
            errors.append(f"peça do Every Compat: {name}")
        if catalog.unsafe(name) or name in policy.LATE_GATED_ITEMS - policy.SPACE_ENGINES:
            errors.append(f"bloco proibido {name}")
    seen = {}
    centres = []
    for b in n["blocks"]:
        name, tag, pos = n["palette"][b["state"]]["Name"], b.get("nbt"), tuple(b["pos"])
        seen[pos] = name
        if name != k.AIR:
            counts[name] += 1
        if name == "minecraft:jigsaw":
            centres.append((pos, tag["name"]))
        elif tag and "LootTable" in tag:
            tables.append((pos, tag["LootTable"]))
        elif tag and not name.endswith(("_sign", "_banner")):
            errors.append(f"NBT em {name} {pos}")
    want = ((sx - 1) // 2, 10 if fam["orbit"] else 0, (sz - 1) // 2)
    if centres != [(want, CENTRO)]:
        errors.append(f"encaixe central {centres}, esperado {want}")
    if {t for _, t in tables} != {"ascension:chests/" + fam["loot"]} or len(tables) not in fam["chests"]:
        errors.append(f"loot {Counter(t for _, t in tables)}, esperado {fam['chests']} de {fam['loot']}")
    lid = lambda b: b in policy.LID_SAFE or b.endswith(("_carpet", "_slab", "_stairs", "_wall_sign"))  # noqa: E731
    errors += [f"tampa bloqueada {(x, y, z)}" for (x, y, z), _ in tables if not lid(seen.get((x, y + 1, z), k.AIR))]
    machines = sorted(b for b in counts if b.split(":")[0] in policy.RECOVERABLE_NAMESPACES and b in policy.POSITIVE_EMC_ITEMS)
    if machines:
        errors.append(f"recuperável com EMC: {machines}")
    model = dict(kind="natural", placement=dict(mode="orbit" if fam["orbit"] else "land"), equipment=[], nbt_file=path.relative_to(ROOT).as_posix())
    loose = [p for p, b in seen.items() if p[1] and FALLS.search(b) and check.passable(seen.get((p[0], p[1] - 1, p[2]), k.AIR))]
    if loose:
        errors.append(f"areia ou cascalho sem apoio ×{len(loose)}, ex. {sorted(loose)[:4]}")
    cells, size = check.load(model)
    more, warns, metrics = check.quality(model, cells, size)
    metrics.pop("equip")
    metrics["altura"] = max(y for (x, y, z), b in seen.items() if b != k.AIR) + 1
    return errors + more, warns, metrics


def report(locs, folder):
    failed = []
    for loc in locs:
        path = folder / f"{loc}.nbt"
        errors, warns, metrics = inspect(loc, path)
        failed += [loc] if errors else []
        print("ERRO " if errors else "OK   ", loc, "×".join(map(str, read_gzip_nbt(path)["size"])), json.dumps(metrics, ensure_ascii=False))
        for e in errors[:20]:
            print("      ERRO", e)
        for w in warns:
            print("      aviso", w)
    print(f"{len(locs) - len(failed)}/{len(locs)} aprovados")
    return failed


def photos(locs, views, folder):
    from structures_p19 import shots
    from visualizador import build as vis
    items = []
    for loc in locs:
        floors = MODELS[loc]["floors"]
        view = vis.item_from_nbt(folder / f"{loc}.nbt", loc, loc, "Bases")
        vis.describe(view, dict(id=MODELS[loc]["sid"]), "Bases")
        items.append((view, views or ["iso", "iso2"] + [f"cut{f[1]}-{f[3]}" for f in floors]))
    for dest in shots.photograph(items, locs[0][:40]):
        print("foto", dest.relative_to(ROOT))


def main():
    from structures_p12.identity_p18 import apply_identity
    from structures_p19 import shots
    ap = argparse.ArgumentParser()
    ap.add_argument("filters", nargs="*")
    ap.add_argument("--shots", action="store_true")
    ap.add_argument("--views", nargs="*")
    ap.add_argument("--pack", action="store_true")
    a = ap.parse_args()
    shots.low_priority()
    load()
    locs = [loc for loc in MODELS if not a.filters or any(f in loc for f in a.filters)]
    if not locs:
        sys.exit("nenhum modelo corresponde ao filtro")
    folder = PACK if a.pack else DIST
    if not a.pack:
        DIST.mkdir(parents=True, exist_ok=True)
        with shots.generation():
            for loc in locs:
                c = build(loc)
                apply_identity(MODELS[loc]["sid"], loc, c)
                write_gzip_nbt(folder / f"{loc}.nbt", c.to_nbt())
    failed = report(locs, folder)
    if a.shots:
        photos(locs, a.views, folder)
    sys.exit(bool(failed))


if __name__ == "__main__":
    # O módulo roda como script e é importado pelas frentes: uma cópia só, para o registro ser o mesmo.
    from structures_p19 import bases
    bases.main()
