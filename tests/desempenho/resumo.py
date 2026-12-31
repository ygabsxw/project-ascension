"""Resume um latest.log do cliente: tempo do JEI por plugin, evento de modelos e marcas da sonda.

Uso: python3 tests/desempenho/resumo.py latest.log [outro.log ...]
"""
import re
import sys

UNIDADE = {"ns": 1e-9, "μs": 1e-6, "ms": 1e-3, "milliseconds": 1e-3, "microseconds": 1e-6,
           "nanoseconds": 1e-9, "s": 1, "seconds": 1, "min": 60, "minutes": 60}
TEMPO = re.compile(r"([\w /:.-]+?) took ([\d.]+) (\S+?)\.?(?:, breakdown.*)?$")
SONDA = re.compile(r"\[SONDA\] (\w+) t=([\d.,]+)s valor=([\d.,-]+)")


def le(caminho):
    tempos, sonda = {}, []
    with open(caminho, encoding="utf-8", errors="replace") as arquivo:
        for linha in arquivo:
            marca = SONDA.search(linha)
            if marca:
                sonda.append(marca.groups())
            texto = linha.rstrip().split("]: ", 1)[-1]
            medida = TEMPO.match(texto)
            if medida and medida[3] in UNIDADE and re.match(r"Regist|Starting|Sending|Building|Posting", texto):
                tempos.setdefault(medida[1], float(medida[2]) * UNIDADE[medida[3]])
            modelo = re.match(r"\s{4}(\w+): ([\d.]+) (s|ms)$", texto)
            if modelo:
                tempos.setdefault("modelos " + modelo[1], float(modelo[2]) * UNIDADE[modelo[3]])
    return tempos, sonda


def principal(caminhos):
    lidos = [le(c) for c in caminhos]
    nomes = sorted({n for t, _ in lidos for n in t}, key=lambda n: -max(t.get(n, 0) for t, _ in lidos))
    for nome in nomes:
        valores = [t.get(nome) for t, _ in lidos]
        if max(v or 0 for v in valores) >= 0.9:
            print(" ".join("      -" if v is None else f"{v:7.2f}" for v in valores), nome)
    for caminho, (_, sonda) in zip(caminhos, lidos):
        print("\n" + caminho)
        for nome, tempo, valor in sonda:
            print(f"  {tempo:>7} s  {nome} {valor}")


if __name__ == "__main__":
    principal(sys.argv[1:])
