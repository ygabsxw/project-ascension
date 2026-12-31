"""Projeção do espaçamento. Não é uma amostra de mundos nem substitui o servidor."""
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from f19 import spacing as s
from sorteio_bairro import ANTIGA, publicados, sobra_das_vilas


def zona(t, k):
    # As três vilas da F19 já tinham a zona de oito chunks.
    if k.startswith("p19_"):
        z = s.read(s.DATA / f"worldgen/structure_set/{k}.json")["placement"].get("exclusion_zone", {})
    else:
        z = t["antigas"][k]["placement"].get("exclusion_zone", {})
    return z.get("chunk_count", 0)


def livre(t, k):
    return 1 - math.pi * zona(t, k)**2 / s.VILAS["spacing"]**2


def taxa(t, k):
    v = t["final"][k]
    return livre(t, k) * math.exp(-v["perda"]) / v["spacing"]**2


def externo(t, k, v):
    """Área do sorteio que um mod cede a k se estiver sempre em bioma compatível."""
    alc = v["alcance"][s.nivel(t, k)]
    if not alc or "minecraft:overworld" not in v["dims"]:
        return 0
    r = (t["alcance"][k][0] + alc + 1) // 16
    if v.get("vilas") and r <= zona(t, k):
        return 0
    return livre(t, k) * (2*max(1, r)+1)**2 / t["final"][k]["spacing"]**2


def comparar(ref="6d82e8d"):
    antes = json.loads(subprocess.check_output(["git", "show", ref + ":pack/structures/spacing.json"], cwd=ROOT))
    depois = s.read(s.TABELA)
    assert antes["final"].keys() == depois["final"].keys()
    razoes = {k: taxa(depois, k)/taxa(antes, k) for k in antes["final"]}
    bairro = "residential_suburb"
    # A ordem de preferência superestimou o ganho do bairro. Substituir só
    # a previsão dele pela recontagem dos pivôs quando a base for a de 48/20.
    if ref == "6d82e8d":
        print("Subúrbio, modelo de área invalidado pelo piloto:", f"{razoes[bairro]:.2%}")
        razoes[bairro] = sum(map(len, publicados().values())) / sum(map(len, ANTIGA.values()))
        # Sem pivôs medidos: só a perda para as vilas, na grade da base.
        for k in s.GRADE_DA_BASE[1:]:
            p = json.loads((s.DATA / f"worldgen/structure_set/{k}.json").read_text())["placement"]
            razoes[k] = sobra_das_vilas(p["spacing"], p["separation"], p["salt"])
    for k in s.ANTES:
        print(k, antes["final"][k]["spacing"], depois["final"][k]["spacing"], f"{razoes[k]:.2%}")
    total = sum(taxa(antes, k)*razoes[k] for k in s.ANTES) / sum(taxa(antes, k) for k in s.ANTES)
    demais = sorted((v, k) for k, v in razoes.items() if k not in s.ANTES)
    print("sete", f"{total:.2%}", "demais", len(demais), demais[0], demais[-1])
    fora = s.GRADE_DA_BASE
    assert min(v for k, v in razoes.items() if k not in fora) >= .95
    assert max(razoes[k] for k in s.ANTES if k not in fora) <= 1.05
    if ref == "6d82e8d":
        assert razoes[bairro] * 30 >= 24
    # Diagnóstico pessimista por bioma homogêneo. Não há distribuição de biomas
    # de terceiros na tabela. Não atribuir a eles as razões calculadas acima.
    biomas = {}
    for k in s.ANTES:
        tag = s.read(s.DATA / f"tags/worldgen/biome/has_structure/{k}.json")
        for b in tag["values"]:
            biomas.setdefault(b if isinstance(b, str) else b["id"], []).append(k)
    riscos = []
    for mod, v in s.protegidos(depois).items():
        if mod.startswith(s.MINA):
            continue  # galerias usam altura especial
        for b, ks in biomas.items():
            delta = sum(externo(depois, k, v) - externo(antes, k, v) for k in ks)
            riscos.append((math.exp(-delta), mod, b))
    print("Terceiros, cenário homogêneo só com as sete, menor razão", min(riscos))
    assert min(riscos)[0] >= .95


if __name__ == "__main__":
    comparar(*sys.argv[1:])
