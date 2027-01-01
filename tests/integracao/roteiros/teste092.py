"""Roteiros do teste da 0.9.2 no servidor descartável (parte1, parada, acesso).

python3 tests/integracao/roteiros/teste092.py parte1 SERVIDOR SAIDA PERFIL
python3 tests/integracao/roteiros/teste092.py parada SERVIDOR SAIDA [x,z ...]
python3 tests/integracao/roteiros/teste092.py acesso SERVIDOR SAIDA [construção ...]
"""
import json, re, shutil, sys, time
from pathlib import Path
AQUI = Path(__file__).resolve()
sys.path.insert(0, str(AQUI.parents[1]))
from servidor import Servidor, configurar, compilar

SCRIPTS = ("08_ascension_ruas.js", "09_ascension_comodos.js")
CIDADES = [(5760, 4720), (-2160, 2480), (-2688, -2848), (1792, -3760), (4224, -1952), (2672, 3952),
           (5552, 4496), (-432, -2128), (-5248, -1504), (-3552, -3808)]
ERRO = re.compile(r"ascension_(ruas|comodos|bairros):|org\.mozilla|EcmaError|WrappedException|EvaluatorException|"
                  r"KubeJS.*(ERROR|Error)|Loaded \d+/\d+ KubeJS .* with [1-9]\d* errors|StackOverflow")


def erros(srv):
    linhas = [x for _, x in srv.historico]
    return sorted({x[-180:] for x in linhas if ERRO.search(x)}), [x[-90:] for x in linhas if re.search(r"KubeJS .* scripts", x)]


def carregar(srv, x, z, meio=6):
    cx, cz, t = x >> 4, z >> 4, time.time()
    for i in range(cx - meio, cx + meio):
        for j in range(cz - meio, cz + meio):
            srv.cmd(f"forceload add {i*16} {j*16}")
            srv.esperar(r"force loaded|No chunks were marked", 900)
    return time.time() - t


def subir(servidor, saida, nome, mundo):
    srv = Servidor(servidor, saida / f"{nome}.log")
    print(nome, "pronto em %.0f s" % srv.pronto()[0], flush=True)
    return srv


def casos_acesso(so):
    """As 42 de teste-acesso-2 (nas posições de lá) mais o campus de (-792,-792); `so` limita os nomes."""
    texto = (AQUI.parent / "acesso.py").read_text(encoding="utf-8").split('A = """')[1].split('"""')[0]
    fixos = {"mars_biosphere": (-840, -776), "mercury_solar_observatory": (280, 152), "outer_planets_sanctuary": (-280, -392),
             "glacio_cryo_outpost": (8, 344), "mars_colony_outpost": (136, 184), "p19_space_mercury_crawler": (440, 104),
             "p19_space_titan_extractor": (424, 408), "field_lab": (-792, -792)}
    casos = []
    for v in [x.split() for x in texto.splitlines()] + [["field_lab"]]:
        o = {"estrutura": "ascension:" + v[0]}
        pos = fixos.get(v[0]) or (v[1:] and (int(v[1]), int(v[2])))
        if pos:
            o.update(x=pos[0], z=pos[1])
        if so and "=" in " ".join(so):  # "nome=x,z": medir naquele início
            for item in so:
                n, xz = item.split("=")
                if n == v[0]:
                    casos.append(dict(estrutura=o["estrutura"], x=int(xz.split(",")[0]), z=int(xz.split(",")[1])))
        elif not so or v[0] in so:
            casos.append(o)
    return casos


def acesso(servidor, saida, so):
    """Buscas da ilha e da biosfera a partir da origem e depois /itest casos."""
    shutil.copyfile(compilar(servidor), servidor / "mods/integracao.jar")
    shutil.rmtree(servidor / "itest", ignore_errors=True)
    (servidor / "itest").mkdir()
    (servidor / "itest/casos.json").write_text(json.dumps(casos_acesso(so)))
    srv = subir(servidor, saida, "acesso", "t092_acesso")
    try:
        if not so:
            for dim, nome in (("minecraft:overworld", "genesis_island_complex"), ("ad_astra:mars", "mars_biosphere")):
                t = time.time()
                srv.cmd(f"execute in {dim} positioned 0 100 0 run locate structure ascension:{nome}")
                achou = srv.esperar(r"The nearest|Could not find", 1200)
                print(f"locate {nome}: {time.time() - t:.1f} s; {achou.split(']: ', 1)[-1]}", flush=True)
        srv.cmd("itest casos casos.json")
        srv.esperar("ITEST FIM casos|ITEST ERRO", 5 * 3600)
        print("erros:", erros(srv)[0])
        print("parada:", srv.parar(saida)["segundos"])
    finally:
        srv.matar()
        shutil.copyfile(servidor / "itest/casos.jsonl", saida / "casos.jsonl")
        (servidor / "mods/integracao.jar").unlink(missing_ok=True)


def main():
    acao, servidor, saida = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    saida.mkdir(parents=True, exist_ok=True)
    (servidor / "mods/medicao.jar").unlink(missing_ok=True)
    (servidor / "mods/integracao.jar").unlink(missing_ok=True)
    pasta = servidor / "kubejs/server_scripts"
    mundo = "t092_" + acao
    shutil.rmtree(servidor / mundo, ignore_errors=True)
    configurar(servidor, mundo)
    if acao == "acesso":
        acesso(servidor, saida, sys.argv[4:])
    elif acao == "parte1":
        orig = {n: (pasta / n).read_bytes() for n in SCRIPTS}
        try:
            for n in SCRIPTS:
                shutil.copyfile(Path(sys.argv[4]) / n, pasta / n)
            srv = subir(servidor, saida, "parte1", mundo)
            for x, z in CIDADES:
                print(f"cidade {x},{z}: {carregar(srv, x, z):.0f} s", flush=True)
                time.sleep(14)
                srv.cmd("forceload remove all")
                time.sleep(2)
            time.sleep(15)
            print("erros:", erros(srv))
            print("parada:", srv.parar(saida)["segundos"])
        finally:
            for n, b in orig.items():
                (pasta / n).write_bytes(b)
    elif acao == "parada":
        pontos = [tuple(map(int, p.split(","))) for p in sys.argv[4:]] or [(5760, 4720), (-2160, 2480), (-5024, -2128)]
        for k, (x, z) in enumerate(pontos):
            srv = subir(servidor, saida, f"parada{k}", mundo)
            t = time.time()
            srv.cmd(f"forceload add {x-112} {z-112} {x+111} {z+111}")
            srv.esperar(r"force loaded|No chunks were marked", 900)
            gerar = time.time() - t
            srv.cmd(f"execute positioned {x} 100 {z} run locate structure ascension:residential_suburb")
            achou = srv.esperar(r"nearest|Could not find", 120)[-70:]
            r = srv.parar(saida)
            print(f"parada {x},{z}: gerar {gerar:.1f} s; stop {r['segundos']} s; {achou}", flush=True)
            print("erros:", erros(srv))


main()
