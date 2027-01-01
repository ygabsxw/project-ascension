"""Simulação dos NBT, com cortes e vegetação sintética. Requer Node para executar o JS real."""
import itertools
import json
import math
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from structures_p12 import jigsaw_preview as j
from structures_p12.talude import MARCA, MARCA_AR, NOME as TALUDE, RAIO, SAIDA, pecas as pecas_talude
from structures_p12.terreno import AIR, DIRS, vegetacao

SID = "ascension:residential_suburb"
PASSA = ("_door", ":ladder", "_carpet", "_sign", "_banner", "_torch", ":torch", "_button", "_pressure_plate")
RELEVOS = {
    "plano": lambda x, z: 94,
    "inclinado": lambda x, z: round(94 - .25*x - .14*z + 2.2*math.sin(x/14)*math.cos(z/21)),
    "acidentado": lambda x, z: round(94 - .19*x - .08*z + 5*math.sin(x/12)*math.cos(z/14) + 3*math.cos(z/7)),
}


def percurso(v, inicio, *, apoio_real=False):
    def livre(p):
        b = v.get(p, AIR)
        return (b == AIR or b.endswith(PASSA) or vegetacao(b) and "leaves" not in b
                or b in ("minecraft:snow", "supplementaries:ash", "minecraft:cobweb"))

    def cabe(x, y, z):
        if not livre((x, y, z)) or not livre((x, y + 1, z)):
            return False
        # Medicao.fica exige os pés na escada. O espaço acima não é piso.
        if v.get((x, y, z)) == "minecraft:ladder" or (not apoio_real and v.get((x, y - 1, z)) == "minecraft:ladder"):
            return True
        base = v.get((x, y - 1, z), AIR)
        return (not livre((x, y - 1, z)) and base.startswith(("minecraft:", "mcwpaths:", "immersiveengineering:clinker"))
                and not base.endswith(("_fence", "_wall", "_pane", "_bed", "_trapdoor", ":water", ":chest",
                                       ":barrel", ":chain", ":flower_pot", ":iron_bars", ":lantern", ":composter"))
                and "potted_" not in base)

    assert cabe(*inicio), inicio
    fila, vistos = deque([inicio]), {inicio}
    while fila:
        x, y, z = fila.popleft()
        passos = [(x + dx, y + dy, z + dz) for dx, dz in DIRS.values() for dy in (-1, 0, 1)
                  if (dy < 1 or livre((x, y + 2, z))) and (dy >= 0 or livre((x + dx, y + 1, z + dz)))]
        if "minecraft:ladder" in (v.get((x, y, z)), v.get((x, y - 1, z))):
            passos.extend(((x, y - 1, z), (x, y + 1, z)))
        for p in passos:
            if p not in vistos and cabe(*p):
                vistos.add(p)
                fila.append(p)
    return vistos


def falhas(v, vistos, alvos):
    for (x, y, z), nome in alvos.items():
        if nome.endswith("_door"):
            ok = (x, y, z) in vistos
        else:
            ok = any((x + dx, y, z + dz) in vistos for dx, dz in DIRS.values())
            if nome == "minecraft:barrel":
                # A lateral à altura dos olhos também abre. Na terceira fileira
                # exigir a face livre acima da cabeça. A tampa abre sob os pés.
                ok |= (x, y+1, z) in vistos or any(
                    (x+dx, y-1, z+dz) in vistos or
                    ((x+dx, y-2, z+dz) in vistos and v.get((x+dx, y, z+dz), AIR) == AIR)
                    for dx, dz in DIRS.values())
            if nome == "minecraft:chest":
                ok &= v.get((x, y + 1, z), AIR) == AIR
        if not ok:
            yield x, y, z



def talude(loc):
    return loc.startswith("ascension:talude_")


def montar(seed, relevo, sid=SID, vias=None, quantidade=(15, 17), raio=60):
    """Usa pools e rotações do montador do pack. Recalcula o Y pelo encaixe do pai."""
    m = j.assemble(sid, seed, blocks_too=False)
    # Talude que não cabe é desistido; lote ou rua faltando continua sendo erro.
    soltos = [d for d in m["dangling"] if d[2] != TALUDE]
    assert not soltos, soltos
    cx, cz = m["centro"]
    predios = [p for p in m["pieces"] if not talude(p[0])]
    assert len(predios) in quantidade, predios
    v, alvos, ruas, caixas = {}, {}, [], []
    custos = [0, 0, 0, 0]  # entradas, jigsaws, sólidos finais e NBT explícito após os encaixes
    casas = []
    cotas = {}  # encaixe de talude do lote (x, z) -> altura no mundo
    for (loc, r, nivel), caixa in zip(m["pieces"], m["boxes"]):
        t = j.load_template(loc)
        p = j.Piece(loc, r, (caixa[0] - cx, 0, caixa[2] - cz), nivel)
        x1, _, z1, x2, _, z2 = p.box
        # raio vale para ruas e lotes; o talude vai até o raio de encaixe.
        assert max(map(abs, (x1, x2, z1, z2))) <= (RAIO if talude(loc) else raio)
        assert all(x2 < a or x1 > c or z2 < b or z1 > d for a, b, c, d in caixas)
        caixas.append((x1, z1, x2, z2))
        if "_res_house_" in loc or "_res_town_" in loc:
            for local, a, b, c, d in casas:
                # Casas do mesmo modelo precisam de pelo menos uma rua de distância.
                assert local != loc or max(a-x2, x1-c, b-z2, z1-d) > 8
            casas.append((loc, x1, z1, x2, z2))
        encaixes = list(p.jigsaws())
        if talude(loc):
            ent, = [e for e in encaixes if e["name"] == TALUDE]
            x, y, z = ent["wpos"]
            dx, _, dz = j.VEC[ent["wfront"]]
            base = cotas[x + dx, z + dz] - y
        elif nivel:
            ent, = [e for e in encaixes if e["name"] == sid + "/entrada"]
            x, y, z = ent["wpos"]
            dx, _, dz = j.VEC[ent["wfront"]]
            base = relevo(x + dx, z + dz) - y
            ruas.append((x + dx, base + y, z + dz))
        else:
            assert t["centro"] and (loc.startswith(sid + "_avenida_") or loc == sid)
            base = 0
        via = loc in (VIAS if vias is None else vias)
        if not via:
            for e in encaixes:
                if e["name"] == SAIDA:
                    x, y, z = e["wpos"]
                    cotas[x, z] = base + y
        if loc in {SID + "_" + a for a in "abc"}:
            assert t["loot"] & {"ascension:chests/p12_suburb_attic", "ascension:chests/p12_suburb_vault"}
        elif not via and not talude(loc) and loc not in {sid + "_a", sid + "_b"}:
            assert t["loot"] <= {"ascension:chests/p19_city_despensa" if sid.startswith("ascension:p19_") else "ascension:chests/p12_suburb_despensa"}
        if not talude(loc):  # o corte é só ar e marcador; o custo dele é contado à parte
            custos[0] += len(t["blocks"]) + len(encaixes)
            nj = len(encaixes) + int(bool(t["centro"]))
            custos[1] += nj
            custos[3] += t["tagged"] - nj
        for x, y, z, nome, props in t["blocks"] + [(*e["pos"], e["final"].split("[")[0], {}) for e in t["jigsaws"]]:
            X, _, Z = p.world(x, y, z)
            Y = relevo(X, Z) - 1 + y if via else base + y
            if nome == "minecraft:structure_void":
                continue
            # O pós-processador contra brotos preserva ar nos cômodos fechados.
            if nome == "minecraft:cave_air":
                nome = AIR
            if nome == MARCA:  # o processor: grama só onde havia terreno nessa altura
                nome = "minecraft:grass_block" if Y < relevo(X, Z) else AIR
            if nome == MARCA_AR:
                nome = AIR
            v[X, Y, Z] = nome
            if nome != AIR and not talude(loc):
                custos[2] += 1
            if (nome.endswith("_door") and props.get("half") == "lower" or nome == "minecraft:chest"
                    or (x, y, z) in t["containers"]):
                alvos[X, Y, Z] = nome
    return v, alvos, ruas, caixas, custos, m["pieces"]


VIAS = {e["element"]["location"] for grupo in ("", "/travessa", "/alameda")
        for e in j.load_pool(SID + grupo)["elements"] if e["element"]["projection"] == "terrain_matching"}


def conferir(seed, caso):
    relevo = RELEVOS[caso]
    v, alvos, ruas, caixas, custos, pecas = montar(seed, relevo)
    # Sem beard, nada fora das caixas pode ser tocado pelo molde. Sombra, líquidos
    # e features posteriores dependem do servidor. As ruas precisam bastar por si.
    spec = json.loads((j.DATA / "worldgen/structure/residential_suburb.json").read_text(encoding="utf8"))
    assert spec["terrain_adaptation"] == "none" and spec["start_jigsaw_name"] == "ascension:centro"
    dentro = {(x, z) for a, b, c, d in caixas for x in range(a, c+1) for z in range(b, d+1)}
    fora = {(x, z) for x, y, z in v} - dentro
    assert not fora, fora
    vistos = percurso(v, (0, relevo(0, 0), 0))
    erros = list(falhas(v, vistos, alvos))
    assert not erros and set(ruas) <= vistos, (seed, caso, erros, set(ruas) - vistos)
    portas = sum(n.endswith("_door") for n in alvos.values())
    baus = sum(n == "minecraft:chest" for n in alvos.values())
    pecas = [p for p in pecas if not talude(p[0])]
    print(seed, caso, pecas[0][0][-1], len(pecas), "peças,", portas, "portas,", baus,
          "baús,", len(alvos)-portas-baus, "barris com tabela,", custos, "fora", len(fora))
    return pecas


def unitario(nome, sid=SID):
    t = j.load_template(sid + "_" + nome if nome else sid)
    n = len(t["jigsaws"]) + int(bool(t["centro"]))
    blocos = [b[3] for b in t["blocks"]] + [e["final"].split("[")[0] for e in t["jigsaws"]]
    return (len(blocos), sum(b not in (AIR, "minecraft:cave_air", "minecraft:structure_void") for b in blocos),
            t["tagged"] - n, sum(b.startswith("minecraft:") and b.endswith(
                (":chest", ":barrel", "_bed", "_banner", "_sign", ":decorated_pot", ":furnace", ":campfire",
                 ":lectern", ":smoker", ":blast_furnace", ":jukebox", ":bell", ":hopper", ":brewing_stand",
                 ":beehive", ":soul_campfire", ":chiseled_bookshelf", ":dropper", ":dispenser",
                 ":suspicious_gravel", ":suspicious_sand")) for b in blocos))

def custo(modelos):
    """Soma as combinações possíveis sem montar 384 mundos. Encaixes viram ar ou piso."""
    tabela = {k.removeprefix(SID + "_"): unitario(k.removeprefix(SID + "_"))
              for k in modelos}
    amostras = []
    for centro, leste in itertools.product("abc", ("curta", "longa")):
        fixos = ["avenida_" + centro, centro, "alameda", leste, "vagas", "mercearia", "lot_vacant", "praca",
                 dict(a="lago", b="posto", c="res_playground")[centro]]
        if leste == "longa":
            fixos.extend(["res_playground", "lot_vacant"])
        for escolhas in itertools.product("ab", repeat=6):
            casas = ["res_house_" + i for i in escolhas[:3]] + ["res_town_" + i for i in escolhas[3:]]
            amostras.append(tuple(map(sum, zip(*(tabela[k] for k in fixos + casas)))))
    print(len(amostras), "combinações. Entradas, não ar, NBT sem jigsaw, entidades vanilla identificadas",
          [(min(c), max(c)) for c in zip(*amostras)])


if __name__ == "__main__":
    modelos = set()
    for seed in (0, 1, 2, 3, 4, 7, 8, 10):
        for caso in RELEVOS:
            modelos.update(p[0] for p in conferir(seed, caso))
    assert {SID + "_avenida_" + v for v in "abc"} <= modelos
    assert len(modelos) == 20, modelos
    custo(modelos)
    # Peça solta passa do raio da grade: só marcador, nunca ar ou bloco sem condição.
    for sorteio, opcoes in pecas_talude():
        for nome, _, _ in opcoes:
            escritos = {b[3] for b in j.load_template("ascension:" + nome)["blocks"]}
            assert escritos <= {MARCA, MARCA_AR}, (nome, escritos)
    from cortes_suburbio import arvore, encosta, cortes
    arvore(j, SID, percurso, falhas, AIR)
    encosta(j, SID, AIR)
    cortes(montar, VIAS, percurso, falhas, AIR)
