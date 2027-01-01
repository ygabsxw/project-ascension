"""Compara inícios reais dos dois pilotos nos quadrados de spacing.py.

    python tests/phase19/retencao_encostas.py CONTROLE PILOTO [19001918 ...]

Somente leitura. O ponto mais próximo na área medida não substitui /locate.
"""
import argparse
import json
import math
from pathlib import Path

ALVOS = {"genesis_island_complex": "minecraft:overworld", "mars_biosphere": "ad_astra:mars"}


def ler(pasta, seed, slug):
    chave = "quadrado " + ALVOS[slug]
    dados = json.loads((pasta / f"{seed}.json").read_text(encoding="utf8"))[chave]
    if dados["erros"]:
        raise ValueError(f"{pasta} {seed} {chave}: erros de geração")
    pontos = {(16*x, 16*z) for nome, x, z, _ in dados["starts"] if nome == "ascension:"+slug}
    return dados["chunks"], pontos


def perto(pontos):
    if not pontos:
        return "ausente"
    x, z = min(pontos, key=lambda p: (math.hypot(*p), p))
    return f"({x},{z}) a {math.hypot(x,z):.0f} blocos"


def comparar(controle, piloto, seeds):
    if len(set(seeds)) != len(seeds):
        raise ValueError("Seed repetida")
    ok = True
    for slug in ALVOS:
        antes = depois = 0
        for seed in seeds:
            n, a = ler(controle, seed, slug)
            m, b = ler(piloto, seed, slug)
            if n != m or not n:
                raise ValueError(f"{slug} {seed}: áreas diferentes ou vazias")
            print(slug, seed, len(a), "->", len(b), "mantidos", len(a & b),
                  "novos", len(b-a), "mais perto de 0,0", perto(a), "->", perto(b))
            antes += len(a)
            depois += len(a & b)
            # A grade e o sorteio não mudaram. Investigar qualquer troca de posição.
            if b-a or (a and not b):
                ok = False
        if not antes:
            print(slug, "sem controle, aumentar a área ou incluir mais seeds")
            ok = False
        else:
            print(slug, "retenção dos mesmos inícios", f"{depois}/{antes}", f"{depois/antes:.1%}")
            ok &= 5*depois >= 3*antes
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("controle", type=Path)
    ap.add_argument("piloto", type=Path)
    ap.add_argument("seeds", nargs="*", type=int, default=[19001918])
    args = ap.parse_args()
    raise SystemExit(0 if comparar(args.controle, args.piloto, args.seeds) else 1)
