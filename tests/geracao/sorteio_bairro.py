"""Projeção da frequência do subúrbio sobre os pivôs medidos na nuvem.

Reproduz o random_spread do jogo (WorldgenRandom.setLargeFeatureWithSalt e
nextInt LINEAR) e a exclusion_zone das vilas, que só olha o sorteio da vila,
sem bioma (ChunkGeneratorStructureState.hasStructureChunkInRange, em quadrado).

Bioma, cessão e terreno não são calculáveis fora do servidor. Por isso a
projeção parte dos 30 bairros que nasceram na grade antiga 48/20 (mesma salt):
com a mesma grade os candidatos são os mesmos, e só se perde quem tem vila
sorteada dentro da nova zona. É cálculo, não medição.

Uso: python tests/geracao/sorteio_bairro.py
"""
import sys
import json
from pathlib import Path

M = (1 << 48) - 1
SALT = 120102
VILAS = (34, 8, 10387312)
# Pivôs dos anexos de docs/teste-suburbio-resultado.md (claude/teste-suburbio, 01c3322).
ANTIGA = {  # grade 48/20, zona 5
    19001918: [(-5040, 2528), (-2720, -656), (-2688, -2848), (-2160, 2480), (-1984, 4736), (-1328, -3776),
               (-1200, 3104), (-1200, 4128), (-752, -4352), (-608, 1792), (48, -5728), (1200, -1888),
               (1792, -3760), (5696, 416), (5760, 4720), (5808, 2464), (6176, 1152)],
    20261230: [(-6048, 4848), (-5936, 3120), (-4256, 5472), (-3824, -3760), (-3792, -576), (-3536, 5568),
               (-2976, 3280), (-1280, 5712), (-528, 960), (144, -2112), (960, 3936), (3376, 48), (5632, 784)],
}
PILOTO = {  # grade 58/24, zona 8 (c7868e3)
    19001918: [(-4160, 3248), (-2432, 5056), (352, -5408), (1392, 1072), (1408, -3664), (2064, -1760),
               (2240, 3888), (2832, -5488), (3776, 1088), (3792, 5584), (3904, -6352)],
    20261230: [(-3584, 5568), (2016, 480), (2016, -6288), (-752, 960), (2000, 3008)],
}


def _i64(v):
    v &= (1 << 64) - 1
    return v - (1 << 64) if v >> 63 else v


class JavaRandom:
    def __init__(self, seed):
        self.s = (seed ^ 0x5DEECE66D) & M

    def next(self, bits):
        self.s = (self.s * 0x5DEECE66D + 0xB) & M
        r = self.s >> (48 - bits)
        return r - (1 << bits) if r >> (bits - 1) and bits == 32 else r

    def next_int(self, n):
        if n & (n - 1) == 0:
            return (n * self.next(31)) >> 31
        while True:
            b = self.next(31)
            v = b % n
            if b - v + (n - 1) < (1 << 31):
                return v


def candidato(seed, cx, cz, spacing, separation, salt):
    """Chunk sorteado na célula que contém (cx, cz)."""
    i, j = cx // spacing, cz // spacing
    r = JavaRandom(_i64(i * 341873128712 + j * 132897987541 + seed + salt))
    k = spacing - separation
    return i * spacing + r.next_int(k), j * spacing + r.next_int(k)


def e_candidato(seed, cx, cz, spacing, separation, salt):
    return candidato(seed, cx, cz, spacing, separation, salt) == (cx, cz)


def vila_perto(seed, cx, cz, zona, raio=0):
    busca = max(zona, int(raio))
    s, e, salt = VILAS
    # Um candidato por célula: basta olhar as células que tocam o quadrado.
    for ci in range((cx - busca) // s, (cx + busca) // s + 1):
        for cj in range((cz - busca) // s, (cz + busca) // s + 1):
            vx, vz = candidato(seed, ci * s, cj * s, s, e, salt)
            if max(abs(vx-cx), abs(vz-cz)) <= zona or (vx-cx)**2 + (vz-cz)**2 < raio**2:
                return True
    return False


def conferir():
    """Os 46 pivôs medidos precisam ser candidatos da própria grade e respeitar a própria zona."""
    for dados, (sp, se, zona) in ((ANTIGA, (48, 20, 5)), (PILOTO, (58, 24, 8))):
        for seed, pivos in dados.items():
            for x, z in pivos:
                assert x % 16 == 0 and z % 16 == 0
                c = (x // 16, z // 16)
                assert e_candidato(seed, *c, sp, se, SALT), (seed, x, z, sp)
                assert not vila_perto(seed, *c, zona), (seed, x, z, zona)


def projecao(zona, raio=0):
    vivos = {}
    for seed, pivos in ANTIGA.items():
        vivos[seed] = [p for p in pivos if not vila_perto(seed, p[0] // 16, p[1] // 16, zona, raio)]
    return vivos


def sobra_das_vilas(spacing, separation, salt):
    """Sem pivôs medidos: fração dos candidatos que passa da zona 5 para o quadrado 7 com raio > 8."""
    antes = depois = 0
    for seed in ANTIGA:
        for i in range(-40, 40):
            for j in range(-40, 40):
                c = candidato(seed, i * spacing, j * spacing, spacing, separation, salt)
                if not vila_perto(seed, *c, 5):
                    antes += 1
                    depois += not vila_perto(seed, *c, 7, 8.01)
    return depois / antes


def publicados():
    data = Path(__file__).resolve().parents[2] / "pack/kubejs/data/ascension"
    nome = "residential_suburb.json"
    grade = json.loads((data / "worldgen/structure_set" / nome).read_text())["placement"]
    assert (grade["spacing"], grade["separation"], grade["salt"]) == (48, 20, SALT)
    zona = grade["exclusion_zone"]
    assert zona["other_set"] == "minecraft:villages"
    filtros = json.loads((data / "lithostitched/worldgen_modifier" / nome).read_text())["spawn_condition"]
    limite, = [c["min_inclusive"] for c in filtros["conditions"] if c.get("density_function") == "ascension:espaco/vilas"]
    assert limite == 8.01 and zona["chunk_count"] == 7
    return projecao(zona["chunk_count"], limite)


def main():
    conferir()
    print('Sorteio reproduzido: 30 pivôs antigos na grade 48/20 e 16 do piloto na 58/24, todos fora da própria zona.')
    for zona in (5, 6, 7, 8):
        v = projecao(zona)
        print(f'grade 48/20, zona {zona}: ' + ', '.join(f'{s} {len(p)}' for s, p in v.items()) + f' = {sum(map(len, v.values()))}')
    vivos = publicados()
    assert [len(p) for p in vivos.values()] == [17, 10]
    n = sum(map(len, vivos.values()))
    print(f"Grade publicada, quadrado 7 e raio > 8: {n}/30 antes de bioma, cessões e encosta.")
    print(f"Se a perda do paredão for 1/16 como na hipótese do piloto: {n*15/16:.2f}. Margem até 24: {n-24}.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
