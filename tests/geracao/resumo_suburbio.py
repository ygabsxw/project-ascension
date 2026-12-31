#!/usr/bin/env python3
"""Resume rodadas do subúrbio (--so ascension:residential_suburb) em tabelas Markdown.

    python3 tests/geracao/resumo_suburbio.py PASTA_DE_RESULTADOS [...]

Só lê catalogo.json e resultados.jsonl. Não decide aprovação.
"""
import collections
import json
import statistics
import sys
from pathlib import Path

ID = "ascension:residential_suburb"
RELEVOS = ("plano", "inclinado", "acidentado", "agua")


def ler(pasta, alvo=ID):
    pasta = Path(pasta)
    catalogo = json.loads((pasta / "catalogo.json").read_text(encoding="utf-8"))
    arquivo = pasta / "resultados.jsonl"
    casos = [json.loads(x) for x in arquivo.read_text(encoding="utf-8").splitlines()] if arquivo.exists() else []
    return catalogo, [c for c in casos if c["estrutura"] == alvo]


def curto(modelo):
    return modelo.rsplit("suburb_", 1)[-1].strip("]")


def pct(parte, todo):
    return f"{parte / todo:.1%}" if todo else "—"


def tabela(cabecalho, linhas):
    print("| " + " | ".join(cabecalho) + " |")
    print("|" + "---|" * len(cabecalho))
    for linha in linhas:
        print("| " + " | ".join(map(str, linha)) + " |")
    print()


def resumir(catalogo, casos):
    seed = catalogo["seed"]
    sorteios = catalogo["sorteios_alvos"][ID]
    print(f"### Seed {seed}: {len(sorteios)} bairros em {catalogo['chunks']} chunks, {len(casos)} medidos\n")
    if "sorteio_diferencas" in catalogo:
        d = catalogo["sorteio_diferencas"]
        print(f"Sorteio repetido em ordem inversa: {len(d)} diferenças" + (f": {d}" if d else ""))
    for campo, titulo in (("relevo", "caixa da própria construção"), ("relevo_janela", "janela de 121 × 121 no pivô")):
        conta = collections.Counter(s[campo] for s in sorteios)
        print(f"Relevo ({titulo}): " + ", ".join(f"{r} {conta[r]}" for r in RELEVOS))
    print("Peças por sorteio: " + ", ".join(f"{p} peças × {n}" for p, n in sorted(collections.Counter(s["pecas"] for s in sorteios).items())))
    print("Sorteios (pivô x, z; modelo; peças; relevo e desnível): "
          + "; ".join(f"({s['x']}, {s['z']}) {curto(s['modelo'])} {s['pecas']} {s['relevo']} {s['desnivel']}" for s in sorteios))
    print("Locate: " + "; ".join(f"de ({b['origem']}) {b['segundos']:.3f} s → {b.get('destino', 'nada')}"
                                 for b in catalogo["locate_alvos"][ID]))
    print()

    erros = [c for c in casos if "erro" in c]
    for c in erros:
        print(f"ERRO no caso ({c['x']}, {c['z']}): {c['erro']}" + (f"; sonda: {c['sonda']}" if "sonda" in c else ""))
    casos = [c for c in casos if "erro" not in c]
    novos = [c for c in casos if "totais" in c.get("bairro", {})]

    linhas = []
    for c in casos:
        b = c.get("bairro", {})
        x, z = (b["pivo"][0], b["pivo"][2]) if "pivo" in b else (c["x"] - 8, c["z"] - 8)
        fora = max(0.0, c["perto"]["alteradas"] / c["perto"]["colunas"] - c["longe"]["alteradas"] / c["longe"]["colunas"])
        r = c["borda_retangulo"]
        linhas.append((f"{x}, {z}", curto(c["modelo"]), f"{c['relevo']} {c['desnivel']}", len(c["pecas"]),
                       f"{fora:.1%}", pct(r["acima_de_2"], r["colunas"]), f"{r['max']} / {c['borda_pecas']['max']}",
                       len(c["cruzamentos"])))
    print("Terreno e cruzamentos\n")
    tabela(("pivô x, z", "modelo", "relevo", "peças", "fora alterado", "contorno >2", "degrau máx. contorno / peças",
            "cruzamentos"), linhas)

    if novos:
        linhas = []
        for c in novos:
            b = c["bairro"]
            t = b["totais"]
            lotes = b["lotes"]
            def alc(tipo, modo):
                return t.get(f"{tipo}_{modo}", 0)
            linhas.append((f"{b['pivo'][0]}, {b['pivo'][2]}",
                           f"{alc('portas', 'pe')}/{t.get('portas', 0)} ({alc('portas', 'ruas')} · {alc('portas', 'queda')})",
                           f"{alc('baus', 'pe')}/{t.get('baus', 0)} ({alc('baus', 'ruas')} · {alc('baus', 'queda')})",
                           t.get("baus_tampados", 0), c["colunas_soterradas"],
                           f"{sum(l.get('ligado_pe', False) for l in lotes)}/{len(lotes)}",
                           f"{sum(l.get('ligado_ruas', False) for l in lotes)}/{len(lotes)}",
                           max((abs(l.get("degrau", 0)) for l in lotes), default=0), len(b["lotes_ausentes"]),
                           f"{sum(l.get('arvore_sob_teto', 0) for l in lotes)}/{sum(l.get('agua_sob_teto', 0) for l in lotes)}"
                           f"/{sum(l.get('terra_sob_teto', 0) for l in lotes)}"))
        print("Acesso a partir do asfalto no pivô: a pé ida e volta (só por cima das peças · aceitando queda de 3)\n")
        tabela(("pivô x, z", "portas", "baús/barris", "baús tampados", "colunas soterradas", "lotes ligados",
                "ligados sem sair das peças", "maior degrau rua→lote", "encaixes sem lote",
                "árvore/água/terra sob teto (blocos)"), linhas)

        linhas = []
        for c in novos:
            b = c["bairro"]
            r = b["ruas"]
            linhas.append((f"{b['pivo'][0]}, {b['pivo'][2]}", r["colunas"], r["com_chao"], pct(r["alcancaveis_pe"], r["com_chao"]),
                           f"{r['missao_completa']} ({pct(r['missao_completa'], r['com_chao'])})", r["na_agua"],
                           f"{sum(l.get('missao_na_entrada', False) for l in b['lotes'])}/{len(b['lotes'])}",
                           "; ".join(f"({p[0]}, {p[1]}, {p[2]})" for p in r["sem_missao_exemplos"][:3])))
        print("Ruas e missão (colunas)\n")
        tabela(("pivô x, z", "colunas de rua", "com chão", "alcançáveis do pivô", "completam a missão", "na água",
                "entradas de lote que completam", "exemplos sem missão (x, y, z)"), linhas)

    print("Custo\n")
    tabela(("pivô x, z", "montagem do jigsaw (ms)", "gerar os chunks da área (s)", "chunks", "só escrever as peças (ms)",
            "entidades de bloco (molde)", "entidades de bloco (caixas)"),
           [(f"{c['x'] - 8}, {c['z'] - 8}", f"{c.get('ms_montagem', 0):.0f}", f"{c['ms_geracao'] / 1000:.1f}",
             c["chunks_gerados"], f"{c['ms_colocacao']:.0f}" if "ms_colocacao" in c else c.get("erro_colocacao", "—"),
             c.get("bairro", {}).get("entidades_molde", "—"), c["entidades_caixas"]) for c in casos])
    if casos:
        med = lambda f: statistics.median(f(c) for c in casos)
        print(f"Medianas: montagem {med(lambda c: c['ms_montagem']):.0f} ms; geração {med(lambda c: c['ms_geracao']) / 1000:.1f} s; "
              f"{med(lambda c: c['ms_geracao'] / c['chunks_gerados']):.0f} ms por chunk; "
              f"escrita {med(lambda c: c.get('ms_colocacao', 0)):.0f} ms; entidades de bloco nas caixas {med(lambda c: c['entidades_caixas']):.0f}.\n")

    detalhes = []
    for c in novos:
        b = c["bairro"]
        onde = f"({b['pivo'][0]}, {b['pivo'][2]})"
        for f in b["lotes_ausentes"]:
            detalhes.append(f"{onde}: sem lote no encaixe `{f['pool']}` em x={f['x']} z={f['z']}")
        for l in b["lotes"]:
            if not l.get("ligado_pe") or not l.get("ligado_ruas"):
                e = l["entrada"]
                detalhes.append(f"{onde}: `{l['peca']}` entrada ({e[0]}, {e[1]}, {e[2]}), rua y={l.get('y_rua')}, degrau {l.get('degrau')}; "
                                f"a pé {l.get('ligado_pe')}, só peças {l.get('ligado_ruas')}, com queda {l.get('ligado_queda')}")
            if l.get("soterradas"):
                detalhes.append(f"{onde}: `{l['peca']}` {l['soterradas']} de {l['colunas_piso']} colunas soterradas, ex. {tuple(l['soterrada_em'])}")
            if l.get("degrau") is not None and abs(l["degrau"]) > 1:
                detalhes.append(f"{onde}: `{l['peca']}` degrau {l['degrau']} entre a rua (y={l['y_rua']}) e a entrada "
                                f"{tuple(l['entrada'])}; ligado a pé {l.get('ligado_pe')}")
            if "invasao_em" in l:
                detalhes.append(f"{onde}: `{l['peca']}` sob teto: árvore {l['arvore_sob_teto']}, água {l['agua_sob_teto']}, "
                                f"terra {l['terra_sob_teto']} (árvore em ar do molde {l.get('arvore_no_ar_do_molde', '?')}), ex. {tuple(l['invasao_em'])}")
        por_peca = collections.defaultdict(list)
        for item in b["sem_acesso"]:
            peca, tipo, xyz = item.split(" ", 2)
            por_peca[peca, tipo].append(xyz)
        for (peca, tipo), lista in por_peca.items():
            detalhes.append(f"{onde}: `{peca}` {len(lista)} {tipo} sem acesso a pé, ex. ({lista[0]})")
        detalhes += [f"{onde}: {t}" for t in b["substituidos"]]
        quebras = b.get("quebras_na_rua", [])
        # Só quando algum lote não se liga pelas ruas: senão os pares são postes, não interrupção.
        if quebras and not all(l.get("ligado_ruas") for l in b["lotes"]):
            passo = max(1, len(quebras) // 6)
            detalhes.append(f"{onde}: rua interrompida em {len(quebras)} pares de colunas, ex. " + "; ".join(
                f"{tuple(a)} → {tuple(z)}" for a, z in quebras[::passo][:6]))
    for c in casos:
        if c["cruzamentos"]:
            detalhes.append(f"({c['x'] - 8}, {c['z'] - 8}) cruza com: " + ", ".join(c["cruzamentos"]))
            detalhes += [f"  {d}" for d in c.get("cruzamentos_detalhe", [])[:6]]
    print("Ocorrências\n")
    print("\n".join(f"- {d}" for d in detalhes) if detalhes else "- nenhuma")
    print()


if __name__ == "__main__":
    for pasta in sys.argv[1:]:
        resumir(*ler(pasta))
