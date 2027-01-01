#!/usr/bin/env python3
"""Lê os mundos salvos pelo teste092b.py (rodadas com e sem 08/09) e conta, por ponto de cidade:
escritas, tronco/folha nos cômodos cobertos, desníveis da rua sem ligação e diferenças entre os mundos.

python3 tests/integracao/analisar092b.py SERVIDOR/t092b_com SERVIDOR/t092b_sem pontos.json com.log
"""
import json, re, struct, sys, zlib
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import _Reader  # noqa: E402

COMODOS = re.compile(r"^ascension:(residential_suburb|abandoned_hospital|shopping_arcade|metro_station_ruin|"
                     r"p19_city_(rescue_hq|sports_ground|mangrove_clinic))$")
MASCARAS = json.loads((ROOT / "pack/kubejs/config/ascension_comodos.json").read_text(encoding="utf-8"))
AR = ("minecraft:air", "minecraft:cave_air")
LADOS = ((1, 0, "west", "east"), (-1, 0, "east", "west"), (0, 1, "north", "south"), (0, -1, "south", "north"))


def mapa_ruas():
    """Mesmas faixas e rotações do 08_ascension_ruas.js."""
    mapa = {}

    def ponto(x, z):
        for _ in range(4):
            mapa.setdefault((x >> 4, z >> 4), set()).add((x & 15, z & 15))
            x, z = -z, x

    for x in range(-51, 53):
        ponto(x, -2)
    for z in range(-5, 6):
        ponto(0, z)
        if z <= -2:
            ponto(-42, z); ponto(42, z)
        if z >= -2:
            ponto(-48, z); ponto(48, z)
    for x in (-30, 30):
        for z in range(-2, 53):
            ponto(x, z)
        for i in range(-4, 5):
            ponto(x + i, 34); ponto(x + i, 51)
    return mapa


RUAS = mapa_ruas()


def nome(estado):
    return estado.split("[")[0]


class Mundo:
    def __init__(self, pasta):
        self.pasta, self.regioes, self.chunks, self.secoes = Path(pasta), {}, {}, {}

    def chunk(self, cx, cz):
        if (cx, cz) not in self.chunks:
            self.chunks[cx, cz] = self._ler(cx, cz)
        return self.chunks[cx, cz]

    def _ler(self, cx, cz):
        r = (cx >> 5, cz >> 5)
        if r not in self.regioes:
            arquivo = self.pasta / "region" / f"r.{r[0]}.{r[1]}.mca"
            self.regioes[r] = arquivo.read_bytes() if arquivo.exists() else b""
        dados = self.regioes[r]
        i = 4 * ((cx & 31) + 32 * (cz & 31))
        if len(dados) < 8192:
            return None
        inicio = int.from_bytes(dados[i:i + 3], "big") * 4096
        if not inicio:
            return None
        tam = int.from_bytes(dados[inicio:inicio + 4], "big")
        assert dados[inicio + 4] == 2, dados[inicio + 4]
        leitor = _Reader(zlib.decompress(dados[inicio + 5:inicio + 4 + tam]))
        leitor.read(1); leitor.read_str()
        return leitor.read_payload(10)

    def cheio(self, cx, cz):
        c = self.chunk(cx, cz)
        return c if c and c["Status"] == "minecraft:full" else None

    def secao(self, cx, sy, cz):
        chave = (cx, sy, cz)
        if chave not in self.secoes:
            self.secoes[chave] = None
            for s in self.chunk(cx, cz)["sections"]:
                if s["Y"] == sy and "block_states" in s:
                    b = s["block_states"]
                    paleta = []
                    for p in b["palette"]:
                        props = p.get("Properties")
                        paleta.append(p["Name"] + ("[" + ",".join(f"{k}={v}" for k, v in sorted(props.items())) + "]" if props else ""))
                    if len(paleta) == 1:
                        self.secoes[chave] = paleta * 4096
                    else:
                        bits = max(4, (len(paleta) - 1).bit_length())
                        por, mascara = 64 // bits, (1 << bits) - 1
                        vals = []
                        for longo in b["data"]:
                            longo &= (1 << 64) - 1
                            vals.extend(paleta[(longo >> (bits * k)) & mascara] for k in range(por))
                        self.secoes[chave] = vals[:4096]
        return self.secoes[chave]

    def bloco(self, x, y, z):
        s = self.secao(x >> 4, y >> 4, z >> 4)
        return s[(y & 15) * 256 + (z & 15) * 16 + (x & 15)] if s else "minecraft:air"

    def topo(self, x, z):
        c = self.cheio(x >> 4, z >> 4)
        if not c:
            return None
        i = (z & 15) * 16 + (x & 15)
        v = (c["Heightmaps"]["MOTION_BLOCKING_NO_LEAVES"][i // 7] >> (9 * (i % 7))) & 511
        return v + c["yPos"] * 16 - 1


def referencias(mundo, cx, cz, filtro):
    c = mundo.chunk(cx, cz)
    for tipo, lista in c["structures"]["References"].items():
        if filtro(tipo):
            for v in lista:
                v &= (1 << 64) - 1
                ox, oz = [(n - (1 << 32) if n >= 1 << 31 else n) for n in (v & 0xFFFFFFFF, v >> 32)]
                yield tipo, ox, oz


def cobertos(mundo, cx, cz):
    """Posições do mundo (neste chunk) que a máscara marca como ar coberto, com a peça."""
    saida = {}
    for tipo, ox, oz in referencias(mundo, cx, cz, COMODOS.match):
        origem = mundo.chunk(ox, oz)
        inicio = origem and origem["structures"]["starts"].get(tipo)
        for p in (inicio or {}).get("Children", []):
            b = p["BB"]
            if b[0] > cx * 16 + 15 or b[3] < cx * 16 or b[2] > cz * 16 + 15 or b[5] < cz * 16:
                continue
            m = re.search(r"ascension:([a-z0-9_]+)", json.dumps(p.get("pool_element", {}).get("location", "")))
            mascara = m and MASCARAS.get(m[1])
            if not mascara:
                continue
            a = {"NONE": 1, "CLOCKWISE_180": -1}.get(p["rotation"], 0)
            bb = {"CLOCKWISE_90": 1, "COUNTERCLOCKWISE_90": -1}.get(p["rotation"], 0)
            for texto in mascara.values():
                for k in range(0, len(texto), 8):
                    dy, v, u0, u1 = (int(texto[k + j:k + j + 2], 16) for j in (0, 2, 4, 6))
                    for u in range(u0, u1 + 1):
                        x, z = p["PosX"] + a * u - bb * v, p["PosZ"] + bb * u + a * v
                        if x >> 4 == cx and z >> 4 == cz:
                            saida[x, p["PosY"] + dy, z] = m[1]
    return saida


def guia(mundo, x, z, escritos):
    y = mundo.topo(x, z)
    if y is None:
        return None
    while (x, y, z) in escritos or nome(mundo.bloco(x, y, z)) in AR:
        y -= 1
    return y if nome(mundo.bloco(x, y, z)) == "minecraft:polished_tuff" else None


def degraus(mundo, area, escritos):
    """Desníveis de 2 a 18 entre colunas vizinhas da guia, nas faixas que o 08 percorre."""
    pares, baixas, acima18, guias = {}, {}, 0, 0
    for cx, cz in area:
        for _, ox, oz in referencias(mundo, cx, cz, "ascension:residential_suburb".__eq__):
            for px, pz in RUAS.get((cx - ox, cz - oz), ()):
                x, z = cx * 16 + px, cz * 16 + pz
                y = guia(mundo, x, z, escritos)
                if y is None:
                    continue
                guias += 1
                for dx, dz, face, sobe in LADOS:
                    by = guia(mundo, x + dx, z + dz, escritos)
                    if by is None or by - y < 2:
                        continue
                    if by - y > 18:
                        acima18 += 1
                        continue
                    mao = all(nome(mundo.bloco(x, k, z)) == "minecraft:ladder" and f"facing={face}" in mundo.bloco(x, k, z)
                              for k in range(y + 1, by + 1))
                    lance = by - y <= 3 and "andesite_stairs" in mundo.bloco(x, by, z) and f"facing={sobe}" in mundo.bloco(x, by, z)
                    pares[x, y, z, x + dx, by, z + dz] = mao or lance
                    baixas[x, y, z] = baixas.get((x, y, z), False) or mao or lance
    return {"guias": guias, "pares": len(pares), "pares_sem": sum(not v for v in pares.values()),
            "baixas": len(baixas), "baixas_sem": sum(not v for v in baixas.values()), "acima18": acima18,
            "exemplos_sem": [list(k) for k, v in baixas.items() if not v][:12]}


def analisar(args):
    com_pasta, sem_pasta, (tipo, px, pz), escritas, vegetais = args
    com, sem = Mundo(com_pasta), Mundo(sem_pasta)
    area = [(i, j) for i in range((px >> 4) - 6, (px >> 4) + 6) for j in range((pz >> 4) - 6, (pz >> 4) + 6)]
    assert all(com.cheio(*c) and sem.cheio(*c) for c in area), (tipo, px, pz)
    aqui = {p: e for p, e in escritas.items() if (p[0] >> 4, p[2] >> 4) in set(area)}
    r = {"tipo": tipo, "x": px, "z": pz,
         "cidades": sorted({t.split(":")[1] for c in area for t, _, _ in referencias(com, *c, COMODOS.match)})}
    r["escritos_08"] = dict(Counter(nome(n) for n, _ in aqui.values() if nome(n) != "minecraft:cave_air"))
    r["escritos_09"] = sum(nome(n) == "minecraft:cave_air" for n, _ in aqui.values())
    fora = [(p, n, a) for p, (n, a) in aqui.items()
            if not (nome(n) == "minecraft:cave_air" and nome(a) in vegetais
                    or nome(n) in ("minecraft:ladder", "minecraft:andesite_stairs", "minecraft:andesite") and nome(a) in AR)]
    r["escritas_fora_do_previsto"] = [[p, n, a] for p, n, a in fora][:10]
    r["escritas_nao_persistidas"] = [[p, n, com.bloco(*p)] for p, (n, _) in aqui.items() if nome(com.bloco(*p)) != nome(n)][:10]
    # árvores nos cômodos
    salas = {}
    for c in area:
        salas.update(cobertos(com, *c))
    r["celulas_cobertas"] = len(salas)
    r["arvore_sala_com"] = [[*p, nome(com.bloco(*p)), salas[p], com.bloco(*p)] for p in salas if nome(com.bloco(*p)) in vegetais]
    r["arvore_sala_sem"] = sum(nome(sem.bloco(*p)) in vegetais for p in salas)
    r["ruas_com"] = degraus(com, area, aqui)
    r["ruas_sem"] = degraus(sem, area, {})
    # diferenças entre os mundos fora das posições escritas
    dif, exemplos = Counter(), []
    for cx, cz in area:
        brutas = [{s["Y"]: s.get("block_states") for s in m.chunk(cx, cz)["sections"]} for m in (com, sem)]
        for sy in sorted(set(brutas[0]) | set(brutas[1])):
            if brutas[0].get(sy) == brutas[1].get(sy):
                continue
            a, b = com.secao(cx, sy, cz), sem.secao(cx, sy, cz)
            if not a or not b:
                continue
            for i, (u, v) in enumerate(zip(a, b)):
                if u != v:
                    p = (cx * 16 + (i & 15), sy * 16 + (i >> 8), cz * 16 + ((i >> 4) & 15))
                    if p not in aqui:
                        dif[nome(v) + " > " + nome(u)] += 1
                        if len(exemplos) < 5:
                            exemplos.append([*p, v, u])
    r["diferencas_fora"] = sum(dif.values())
    r["diferencas_tipos"] = dict(dif.most_common(12))
    r["diferencas_exemplos"] = exemplos
    return r


def main():
    com, sem, pontos, log = sys.argv[1:5]
    escritas, vegetais = {}, set()
    for linha in Path(log).read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(r"MED_ESCRITA (-?\d+) (-?\d+) (-?\d+) (.+) ANTES (.+)$", linha)
        if m:
            p = tuple(map(int, m.groups()[:3]))
            n, a = (re.sub(r"^Block\{([^}]*)\}", r"\1", s) for s in m.groups()[3:])
            escritas[p] = (n, escritas.get(p, (None, a))[1])
        if "MED_VEGETAIS " in linha:
            vegetais = {x[2:] for x in linha.split("MED_VEGETAIS ")[1].split()}
    assert vegetais
    with Pool(4) as pool:
        res = pool.map(analisar, [(com, sem, p, escritas, vegetais) for p in json.loads(Path(pontos).read_text())], 1)
    print("escritas no log:", len(escritas))
    for r in res:
        print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
