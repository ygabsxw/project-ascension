"""Veredito de um bairro para dois diretórios de teste_geracao.py.

    python validar_suburbio.py PASTA1 PASTA2
    python validar_suburbio.py --id ascension:abandoned_hospital PASTA1 PASTA2

Só o subúrbio tem meta fixa de frequência (24). Nos outros, comparar o total
impresso com o da mesma rodada em 6d82e8d.
"""
import sys
from resumo_suburbio import ID, ler


def validar(rodadas, alvo=ID):
    erros, total, seeds = [], 0, set()
    for catalogo, casos in rodadas:
        seed = int(catalogo["seed"])
        seeds.add(seed)
        if catalogo["chunks"] != 640000 or catalogo.get("sorteio_diferencas") != []:
            erros.append(f"{seed}: área ou repetição do sorteio inválida")
        sorteios = catalogo["sorteios_alvos"][alvo]
        previstos = {(p["x"], p["z"]) for p in sorteios}
        total += len(previstos)
        medidos = set()
        for c in casos:
            b = c.get("bairro", {})
            if "erro" in c or "totais" not in b:
                erros.append(f"{seed}: caso incompleto em {c.get('x')}, {c.get('z')}")
                continue
            # O campo bairro.pivo pode ser o ponto caminhável vizinho ao
            # encaixe. Para identificar o sorteio, usar o canto do chunk.
            x, z = c["x"] - 8, c["z"] - 8
            medidos.add((x, z))
            t = b["totais"]
            problemas = []
            for k in ("portas", "baus"):
                if not t.get(k) or t.get(k+"_pe", 0) != t[k]:
                    problemas.append(k)
            if t.get("baus_tampados") or c["colunas_soterradas"] > 20:
                problemas.append("baú tampado ou soterramento")
            if not b["lotes"] or b["lotes_ausentes"] or any(not (l.get("ligado_ruas") and l.get("ligado_pe")
                    and l.get("missao_na_entrada")) for l in b["lotes"]):
                problemas.append("lote ausente, sem acesso pela rua ou sem missão")
            if any(l.get("arvore_sob_teto", 0) for l in b["lotes"]):
                problemas.append("vegetação sob teto")
            borda = c["borda_retangulo"]
            fora = c["perto"]["alteradas"]/c["perto"]["colunas"] - c["longe"]["alteradas"]/c["longe"]["colunas"]
            if fora > .05 or borda["acima_de_2"]/borda["colunas"] > .05:
                problemas.append("fora ou contorno")
            if problemas:
                erros.append(f"{seed} ({x}, {z}): {', '.join(problemas)}")
        print(f"{seed}: {len(previstos)} sorteios, {len(medidos)} medidos")
        if medidos != previstos or len(casos) != len(previstos) or len(previstos) != len(sorteios):
            erros.append(f"{seed}: pivôs ausentes, extras ou repetidos {medidos ^ previstos}")
    if seeds != {19001918, 20261230} or len(rodadas) != 2:
        erros.append("exigir as duas seeds de referência, uma vez cada")
    print(f"{alvo}: {total} sorteios nas duas seeds")
    if alvo == ID and total < 24:
        erros.append(f"frequência {total} < 24")
    return erros


if __name__ == "__main__":
    args, alvo = sys.argv[1:], ID
    if args[:1] == ["--id"]:
        alvo, args = args[1], args[2:]
    falhas = validar([ler(p, alvo) for p in args], alvo)
    print("REPROVADO OU INCOMPLETO" if falhas else "APROVADO", *falhas, sep="\n")
    sys.exit(bool(falhas))
