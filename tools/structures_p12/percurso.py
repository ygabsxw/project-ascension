"""Percurso rígido até os baús: o que o jogador alcança a pé, com as portas como elas são no jogo.

    python tools/structures_p12/percurso.py                 # as 13 bases _f19 e todas as p19_ naturais
    python tools/structures_p12/percurso.py lunar p19_sea   # filtro
    python tools/structures_p12/percurso.py --todas         # todas as construções do manifesto

Mais rígido que walk_check: célula ausente abaixo do solo é terreno, o vácuo não é piso, queda de no máximo 12 blocos,
pulo sobre vão de um bloco e o baú conta só com linha de visão livre a até 4,5 blocos dos olhos. Ainda é um modelo: não prova o jogo.
Partida: beirada com céu aberto em terra; qualquer pouso externo em órbita; água livre em volta no fundo do mar.
Peças de encaixe entram montadas (sementes 1 a 3; vale o baú alcançado na montagem em que aparece).
"""
from __future__ import annotations

from collections import deque
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt  # noqa: E402
from structures_p12 import jigsaw_preview as preview, portas  # noqa: E402
from structures_p12 import vistoria  # noqa: E402

passable, climbable = lru_cache(None)(vistoria.passable), lru_cache(None)(vistoria.climbable)

DATA = ROOT / "pack/kubejs/data/ascension"
AIR, QUEDA = "minecraft:air", 12
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def montar(sid, seed):
    spec = json.loads((DATA / f"worldgen/structure/{sid}.json").read_text(encoding="utf-8"))
    r = preview.assemble("ascension:" + sid, seed, spec=spec)
    base = [min(b[i] for b in r["boxes"]) for i in range(3)]
    baus = {}
    for (loc, rot, _), box in zip(r["pieces"], r["boxes"]):
        n = read_gzip_nbt(DATA / f"structure/{loc.split(':')[1]}.nbt")
        sx, _, sz = n["size"]
        for b in n["blocks"]:
            dado = b.get("nbt", {})
            if "LootTable" in dado or "final_state" in dado:
                x, z = preview.rot_pos(b["pos"][0], b["pos"][2], sx, sz, rot)
                p = (box[0] + x - base[0], box[1] + b["pos"][1] - base[1], box[2] + z - base[2])
                if "LootTable" in dado:
                    baus[p] = (loc.split(":")[1], tuple(b["pos"]))
                else:  # o encaixe vira o bloco final; a montagem do visualizador deixa a célula vazia
                    r["blocks"].setdefault(p, (dado["final_state"].partition("[")[0], {}))
    altura = spec["start_height"].get("absolute", 0)
    flutua = "project_start_to_heightmap" not in spec
    solo = 0 if flutua else r_base(r, base) - altura
    return r["blocks"], r["size"], baus, dict(mar=spec.get("project_start_to_heightmap") == "OCEAN_FLOOR_WG", flutua=flutua, solo=solo)


def r_base(r, base):
    return r["boxes"][0][1] - base[1]


def alcance(cells, size, modo, livres):
    """(células em que dá para estar, alcançadas)."""
    sx, sy, sz = size
    solo = modo["solo"]
    vazio = "minecraft:water" if modo["mar"] else AIR

    def nome(p):
        v = cells.get(p)
        if v:
            return v[0]
        if not modo["flutua"] and p[1] < solo and not modo["mar"]:
            return "terreno"
        return vazio if p[1] >= 0 or modo["flutua"] else "terreno"

    livre = lambda p: passable(nome(p))  # noqa: E731
    fechadas = portas.fechadas(cells, livres)

    def pode(x, y, z):
        if not (livre((x, y, z)) and livre((x, y + 1, z))):
            return False
        aqui, chao = nome((x, y, z)), nome((x, y - 1, z))
        return (not passable(chao)) or climbable(aqui) or climbable(chao)

    fora = range(-1, sx + 1), range(-1, sy + 1), range(-1, sz + 1)
    spots = {(x, y, z) for x in fora[0] for z in fora[2] for y in range(0, sy + 1) if pode(x, y, z)}
    # Ar (ou água) ligado ao lado de fora sem passar por porta nenhuma.
    borda = deque()
    aberto = set()
    for x in fora[0]:
        for z in fora[2]:
            for y in fora[1]:
                if (x in (-1, sx) or z in (-1, sz) or y == sy) and livre((x, y, z)) and (modo["flutua"] or y >= solo or modo["mar"]):
                    aberto.add((x, y, z))
                    borda.append((x, y, z))
    if modo["flutua"] or modo["mar"]:
        while borda:
            p = borda.popleft()
            for d in portas.VIZINHOS:
                q = portas.soma(p, d)
                if q not in aberto and q[0] in fora[0] and q[1] in fora[1] and q[2] in fora[2] and livre(q) and "_door" not in nome(q):
                    aberto.add(q)
                    borda.append(q)
        seen = {p for p in spots if p in aberto}
    else:
        teto = {}
        for (x, y, z), v in cells.items():
            if not passable(v[0]):
                teto[(x, z)] = max(y, teto.get((x, z), -1))
        seen = {p for p in spots if p[1] >= max(solo - 3, 0) and (p[0] <= 0 or p[0] >= sx - 1 or p[2] <= 0 or p[2] >= sz - 1)
                and teto.get((p[0], p[2]), -1) < p[1]}
        # Colunas de fora do molde: o terreno natural liga toda a volta.
        seen |= {(x, solo, z) for x in fora[0] for z in fora[2] if x in (-1, sx) or z in (-1, sz)}
        spots |= seen
    seen = {p for p in seen if p not in fechadas}
    fila = deque(seen)
    while fila:
        p = x, y, z = fila.popleft()
        prox = []
        for dx, dz in N4:
            a, b = x + dx, z + dz
            if a not in fora[0] or b not in fora[2]:
                continue
            for q in ((a, y, b), (a, y + 1, b)):
                if q in spots and (q[1] == y or livre((x, y + 2, z))) and not portas.barra(fechadas, p, q):
                    prox.append(q)
            if livre((a, y, b)) and livre((a, y + 1, b)) and not portas.barra(fechadas, p, (a, y, b)):
                v = y
                while y - v < QUEDA and v > 0 and (a, v, b) not in spots and livre((a, v, b)):
                    v -= 1
                if (a, v, b) in spots:
                    prox.append((a, v, b))
            # Pulo em linha reta por cima de um vão de um bloco, no mesmo nível ou descendo até três.
            c, e = x + 2 * dx, z + 2 * dz
            if all(livre((x + i * dx, y + v, z + i * dz)) for i in (0, 1, 2) for v in (0, 1, 2)) \
                    and not portas.barra(fechadas, p, (a, y, b)) and not portas.barra(fechadas, (a, y, b), (c, y, e)):
                v = y
                while y - v < 3 and (c, v, e) not in spots and livre((c, v - 1, e)):
                    v -= 1
                if (c, v, e) in spots:
                    prox.append((c, v, e))
        for v in (y + 1, y - 1):
            if (x, v, z) in spots and (climbable(nome(p)) or climbable(nome((x, v, z)))):
                prox.append((x, v, z))
        for q in prox:
            if q not in seen:
                seen.add(q)
                fila.append(q)
    return seen, nome, fechadas


# Por estes dá para mirar o baú; vidro fino, grade e porta de ferro fechada param o clique.
VAZADO = ("chain", "fence", "slab", "carpet", "stairs", "chair", "stool", "table", "desk", "railing")


def enxerga(p, bau, nome, fechadas):
    ox, oy, oz = p[0] + .5, p[1] + 1.62, p[2] + .5
    for alvo in ((.5, .5, .5), (.5, .9, .5), (.05, .5, .5), (.95, .5, .5), (.5, .5, .05), (.5, .5, .95)):
        d = [b + a - o for b, a, o in zip(bau, alvo, (ox, oy, oz))]
        comp = sum(i * i for i in d) ** .5
        if comp > 4.5:
            continue
        for i in range(1, int(comp * 12)):
            c = tuple(int((o + v * i / (comp * 12)) // 1) for o, v in zip((ox, oy, oz), d))
            if c == bau:
                return True
            n = nome(c)
            if c in fechadas or (not passable(n) and not any(w in n for w in VAZADO)):
                break
        else:
            return True
    return False


def baus_sem_rota(cells, size, baus, modo, livres):
    seen, nome, fechadas = alcance(cells, size, modo, livres)
    fora = []
    for b in baus:
        perto = [(b[0] + i, b[1] + j, b[2] + k) for i in range(-4, 5) for j in range(-5, 4) for k in range(-4, 5)]
        if not any(p in seen and enxerga(p, b, nome, fechadas) for p in perto):
            fora.append(b)
    return fora


def uma(sid):
    """{(peça, posição): (abre com porta livre?, abre com a lista atual?)} somando as três sementes."""
    out, pool = {}, json.loads((DATA / f"worldgen/structure/{sid}.json").read_text(encoding="utf-8"))["start_pool"]
    unica = sorted({e["element"]["location"] for e in preview.load_pool(pool)["elements"]})
    vistos = set()
    for seed in range(1, 40):
        cells, size, baus, modo = montar(sid, seed)
        inicio = {v[0] for v in baus.values()} & {u.split(":")[1] for u in unica}
        if seed > 3 and inicio <= vistos:
            if {u.split(":")[1] for u in unica} <= vistos:
                break
            continue
        vistos |= {p[0] for p in baus.values()}
        if seed > 1 and all(v in out for v in baus.values()) and all(all(out[v]) for v in baus.values()):
            continue
        for i, livres in enumerate((portas.FERRO, None)):
            ruins = set(baus_sem_rota(cells, size, baus, modo, livres))
            for p, v in baus.items():
                out.setdefault(v, [False, False])
                out[v][i] |= p not in ruins
    return sid, out


def main():
    filtros = [a for a in sys.argv[1:] if not a.startswith("-")]
    bases = ["lunar_mining_colony", "venus_atmospheric_lab", "mercury_solar_observatory", "glacio_cryo_outpost", "mars_biosphere", "orbital_derelict"]
    sids = bases + sorted(p.stem for p in (DATA / "worldgen/structure").glob("p19_*.json"))
    if "--todas" in sys.argv:
        sids = sorted(p.stem for p in (DATA / "worldgen/structure").glob("*.json"))
    if filtros:
        sids = [s for s in sids if any(f in s for f in filtros)]
    total, ruim = [0, 0, 0], 0
    with ProcessPoolExecutor(min(5, os.cpu_count() or 1)) as ex:
        for sid, r in ex.map(uma, sids):
            por = {}
            for (peca, pos), (solto, real) in sorted(r.items()):
                d = por.setdefault(peca, [0, [], []])
                d[0] += 1
                if not solto:
                    d[2].append(pos)
                elif not real:
                    d[1].append(pos)
            for peca, (n, porta, outro) in por.items():
                total = [total[0] + n, total[1] + len(porta), total[2] + len(outro)]
                ruim += bool(porta or outro)
                if porta or outro:
                    print(f"{sid} | {peca} | {n} baús | só porta de ferro: {len(porta)} | outro motivo: {len(outro)} {outro or ''}")
    print(f"{len(sids)} construções, {total[0]} baús: {total[1]} fechados só por porta de ferro, {total[2]} por outro motivo")
    return bool(ruim)


if __name__ == "__main__":
    sys.exit(main())
