"""Confere a mobília no NBT publicado. Execute com o nome de uma construção ou sem argumentos.

A cobertura projeta a lista fixa de setores de devmine-c1-cenarios.json (6 x 4 x 6).
Não substitui uma nova amostragem pelo cliente. O percurso usa pés, cabeça e apoio,
sem quebra de blocos, parkour, voo ou construção. Vazios fora da peça são fechados.
"""
from collections import deque
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt
from structures_p12 import lab_terreno, mobilia

# y da faixa -> z -> origens x vazias na rodada C1. Inclui até o piso da guarita.
VAZIOS = {
    "industrial_bunker": {
        0: {6: [12, 18, 54, 66], 12: [6, 12, 18, 36, 60, 66], 18: [12, 36, 60],
            24: [12, 18, 24, 30, 36, 42, 54, 60], 30: [12, 42, 60], 36: [12, 18, 36, 54, 60],
            42: [6, 18, 24, 30, 36, 42, 48, 54], 48: [6, 12, 18, 54, 60, 66]},
        8: {6: [6, 12, 18, 54, 60, 66], 12: [36], 18: [12, 36, 60],
            24: [12, 18, 24, 30, 36, 42, 54, 60], 30: [12, 42, 60], 36: [12, 18, 36, 54, 66],
            42: [24, 30, 36, 42, 48, 54], 48: [12, 18, 60, 66]},
        16: {6: [6, 18], 12: [12, 18, 36], 18: [12, 36, 60], 24: [12, 18, 24, 30, 42, 54, 60],
             30: [12, 30, 36, 42, 60], 36: [36, 54, 60], 42: [24, 30, 36, 42, 48, 54, 60],
             48: [6, 12, 54, 60, 66]},
        24: {18: [30, 36, 42], 24: [30, 42], 30: [30, 36, 42], 36: [36], 42: [66], 48: [66]},
        28: {42: [66]},
    },
    "field_lab": {
        4: {6: [78], 12: [42, 72, 78], 18: [42, 78], 24: [42, 48, 54, 72], 30: [42], 36: [42],
            42: [72], 48: [72, 78], 54: [72], 60: [72, 78]},
        8: {18: [36, 42], 24: [36, 42, 48, 54, 60], 30: [42]},
    },
}
# Entrada externa, número de alvos no desenho original, total de setores interiores.
CASOS = {"industrial_bunker": ((39, 28, 37), 14, 181, mobilia.bunker),
         "field_lab": ((45, 4, 70), 14, 116, mobilia.laboratorio)}
LADOS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def percurso(mundo, entrada):
    def nome(x, y, z):
        return mundo.get((x, y, z), "")

    def livre(x, y, z):
        return nome(x, y, z).endswith((":air", "_button", "_door", "_wall_sign", "_wall_banner",
                                       ":rail", ":lever", ":ladder", ":cobweb", "_carpet", ":torch"))

    def cabe(x, y, z):
        base = nome(x, y - 1, z)
        if not livre(x, y, z) or not livre(x, y + 1, z):
            return False
        if ":ladder" in (nome(x, y, z) + base):
            return True
        # Não aprovar um percurso que só existe subindo nos móveis.
        return (base.startswith("minecraft:") and not livre(x, y - 1, z) and "potted_" not in base
                and not base.endswith(("_fence", "_wall", ":water", ":iron_bars", ":chain", "_pane", ":lantern",
                                       "_bed", ":chest", ":barrel", ":bookshelf", ":lectern", ":note_block",
                                       ":cauldron", ":composter", ":flower_pot", ":grindstone", ":loom",
                                       ":crafting_table", ":stonecutter", ":cartography_table")))

    assert cabe(*entrada)
    fila, vistos = deque([entrada]), {entrada}
    while fila:
        x, y, z = fila.popleft()
        passos = [(x + dx, y + dy, z + dz) for dx, dz in LADOS for dy in (-1, 0, 1)
                  if (dy < 1 or livre(x, y + 2, z)) and (dy >= 0 or livre(x + dx, y + 1, z + dz))]
        if ":ladder" in (nome(x, y, z) + nome(x, y - 1, z)):
            passos.extend([(x, y - 1, z), (x, y + 1, z)])
        for p in passos:
            if p not in vistos and cabe(*p):
                vistos.add(p)
                fila.append(p)
    return vistos


def blocos(sid):
    """(posição, estado, nbt) do desenho. O campus vem das peças, remontadas em terreno plano."""
    def ler(nome):
        return read_gzip_nbt(ROOT / f"pack/kubejs/data/ascension/structure/{nome}.nbt")

    if sid != "field_lab":
        n = ler(sid)
        return [(tuple(b["pos"]), n["palette"][b["state"]], b.get("nbt")) for b in n["blocks"]]
    pecas = lab_terreno.reunir(ler)
    # onde nenhuma peça escreve fica o mundo: chão na camada G e ar acima
    G = lab_terreno.G
    for x in range(91):
        for z in range(73):
            for y in range(G, G + 4):
                pecas.setdefault((x, y, z), ({"Name": "minecraft:grass_block" if y == G else "minecraft:air"}, None))
    n = ler(lab_terreno.arquivo(lab_terreno.RAIZ))          # o encaixe de centro fica na fundação
    centro = [(tuple(b["pos"]), n["palette"][b["state"]], b["nbt"]) for b in n["blocks"]
              if b.get("nbt", {}).get("name") == "ascension:centro"]
    for _, _, dados in centro:
        dados["final_state"] = "minecraft:structure_void"
    return [(p, estado, dados) for p, (estado, dados) in pecas.items()] + centro


def conferir(sid):
    entrada, total_baus, total, decorar = CASOS[sid]
    mundo, baus, portas, ancoras = {}, [], [], []
    for p, estado, dados in blocos(sid):
        nome = estado["Name"]
        if nome == "minecraft:jigsaw":
            if dados["name"] == "ascension:centro":
                ancoras.append(p)
            nome = dados["final_state"].split("[")[0]
            if nome == "minecraft:structure_void":
                continue
        if nome.endswith("_door") and estado["Properties"]["half"] == "lower":
            portas.append(p)
        if nome == "minecraft:chest":
            assert dados["LootTable"].startswith("ascension:chests/")
            baus.append(p)
        if sid == "industrial_bunker":
            assert nome != "minecraft:air", f"{p}: ar comum deixa nascer broto dentro"
        mundo[p] = "minecraft:air" if nome == "minecraft:cave_air" else nome
    assert (len(baus), len(portas), len(ancoras)) == (total_baus, 1, 1)
    if sid == "industrial_bunker":
        # A porta de ferro não abre por clique. Botões nas duas faces do batente.
        assert all(mundo[38, 29, z] == "minecraft:stone_button" for z in (33, 35))
    vistos = percurso(mundo, entrada)
    assert set(portas) <= vistos, set(portas) - vistos
    inacessiveis = [(x, y, z) for x, y, z in baus if mundo[x, y + 1, z] != "minecraft:air" or not any(
        (x + dx, y, z + dz) in vistos for dx, dz in LADOS)]
    assert not inacessiveis, inacessiveis
    barris = [p for p, nome in mundo.items() if nome == "minecraft:barrel"]
    fechados = [p for p in barris if not any((p[0] + dx, p[1], p[2] + dz) in vistos for dx, dz in LADOS)]
    assert not fechados, fechados
    if sid == "field_lab":                  # dormitório: toda cama com um lado livre e o eixo central aberto
        camas = [p for p, nome in mundo.items() if nome.endswith("_bed")]
        presas = [(x, y, z) for x, y, z in camas if not any((x + dx, y, z + dz) in vistos for dx, dz in LADOS)]
        assert len(camas) == 16 and not presas, (len(camas), presas)
        eixo = {(x, 11, z) for x in range(74, 79) for z in range(8, 29)} - vistos
        assert not eixo, sorted(eixo)
    class Conferencia:
        def __init__(self):
            self.blocks = dict.fromkeys(mundo, ("minecraft:air", (), None))
            self.pontos = set()

        def set(self, x, y, z, nome, props):
            assert mundo[x, y, z] == nome, (x, y, z, nome)
            self.blocks[x, y, z] = (nome, props, None)
            self.pontos.add((x, y, z))

    c = Conferencia()
    decorar(c)
    antigos = {(x, y, z) for y, linhas in VAZIOS[sid].items() for z, xs in linhas.items() for x in xs}
    # O índice C1 usa a altura dos pés. Objetos na bancada do mezanino
    # (Y=12) pertencem à mesa de Y=11, não a um andar novo acima dela.
    bases = {(x, y, z) for x, y, z in c.pontos if (x, y - 1, z) not in c.pontos}
    ocupados = {(x // 6 * 6, y // 4 * 4, z // 6 * 6) for x, y, z in bases}
    if sid == "field_lab":
        assert ocupados <= antigos, ocupados - antigos
    faltam = antigos - ocupados
    assert len(faltam) / total <= 0.15, sorted(faltam)
    print(f"{sid}: {len(c.pontos)} blocos, {len(antigos)} → {len(faltam)}/{total} setores sem mobília "
          f"({len(faltam)/total:.1%}, projeção C1), {len(baus)} baús, {len(barris)} barris e {len(portas)} porta acessíveis.")


if __name__ == "__main__":
    for nome in sys.argv[1:] or CASOS:
        conferir(nome)
