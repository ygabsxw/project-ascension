"""Compara ERROR/WARN/FATAL de dois latest.log (base x nova) e separa os que citam os nossos sistemas.

    python3 tests/integracao/comparar_logs.py base/latest.log nova/latest.log [--json saida.json]
"""
import argparse
import collections
import json
import re

CAB = re.compile(r"^\[[^\]]*\d\d:\d\d:\d\d[^\]]*\] \[([^/\]]*)/(\w+)\] \[([^\]]*)\]:? ?(.*)$")
TERMOS = ("ascension", "kubejs", "lootr", "ftbquests|ftb quests", "lithostitched")


def normalizar(texto):
    texto = re.sub(r"@[0-9a-f]{5,}\b", "@H", texto)
    texto = re.sub(r"\b[0-9a-f]{8}-[0-9a-f-]{27}\b", "UUID", texto)
    texto = re.sub(r"/root/t/srv-[a-z0-9\-]+", "SRV", texto)
    texto = re.sub(r"-?\d+(\.\d+)?", "N", texto)
    return texto


def ler(caminho):
    """(nivel, logger, primeira linha, texto completo com a pilha)"""
    saida, atual = [], None
    for linha in open(caminho, encoding="utf-8", errors="replace"):
        linha = linha.rstrip("\n")
        m = CAB.match(linha)
        if m:
            atual = None
            if m[2] in ("WARN", "ERROR", "FATAL"):
                atual = [m[2], m[3].split("/")[0], m[4], [linha]]
                saida.append(atual)
        elif atual:
            if not atual[2].strip():
                atual[2] = linha.strip()
            if len(atual[3]) < 60:
                atual[3].append(linha)
    return saida


def resumir(entradas):
    c, exemplo = collections.Counter(), {}
    for nivel, logger, msg, completo in entradas:
        chave = f"{nivel} [{logger}] {normalizar(msg)}"
        c[chave] += 1
        exemplo.setdefault(chave, "\n".join(completo))
    return c, exemplo


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base")
    ap.add_argument("nova")
    ap.add_argument("--json")
    a = ap.parse_args()
    b, n = ler(a.base), ler(a.nova)
    cb, _ = resumir(b)
    cn, ex = resumir(n)
    out = {"totais": {nome: dict(collections.Counter(e[0] for e in x)) for nome, x in (("base", b), ("nova", n))},
           "distintas": {"base": len(cb), "nova": len(cn)},
           "novas": [{"chave": k, "vezes_nova": v, "vezes_base": cb.get(k, 0), "exemplo": ex[k][:3000]}
                     for k, v in cn.items() if v > cb.get(k, 0)],
           "sumiram": [{"chave": k, "vezes_base": v, "vezes_nova": cn.get(k, 0)} for k, v in cb.items() if v > cn.get(k, 0)],
           "termos": {}}
    for t in TERMOS:
        r = re.compile(t, re.I)
        nb = [e for e in b if r.search("\n".join(e[3]))]
        nn = [e for e in n if r.search("\n".join(e[3]))]
        kb, _ = resumir(nb)
        kn, _ = resumir(nn)
        out["termos"][t.split("|")[0]] = {"base": len(nb), "nova": len(nn),
                                          "novas": sum(max(0, v - kb.get(k, 0)) for k, v in kn.items()),
                                          "base_por_nivel": dict(collections.Counter(e[0] for e in nb)),
                                          "nova_por_nivel": dict(collections.Counter(e[0] for e in nn))}
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: out[k] for k in ("totais", "distintas", "termos")}, ensure_ascii=False))
    print("novas:", len(out["novas"]), "sumiram:", len(out["sumiram"]))
    for e in out["novas"]:
        print(f"  +{e['vezes_nova'] - e['vezes_base']} {e['chave'][:260]}")


if __name__ == "__main__":
    main()
