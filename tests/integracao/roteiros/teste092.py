"""Roteiros do teste da 0.9.2 no servidor descartável (parte1, parada).

python3 tests/integracao/roteiros/teste092.py parte1 SERVIDOR SAIDA PERFIL
python3 tests/integracao/roteiros/teste092.py parada SERVIDOR SAIDA
"""
import json, re, shutil, sys, time
from pathlib import Path
AQUI = Path(__file__).resolve()
sys.path.insert(0, str(AQUI.parents[1]))
from servidor import Servidor, configurar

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


def main():
    acao, servidor, saida = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    saida.mkdir(parents=True, exist_ok=True)
    (servidor / "mods/medicao.jar").unlink(missing_ok=True)
    (servidor / "mods/integracao.jar").unlink(missing_ok=True)
    pasta = servidor / "kubejs/server_scripts"
    mundo = "t092_" + acao
    shutil.rmtree(servidor / mundo, ignore_errors=True)
    configurar(servidor, mundo)
    if acao == "parte1":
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
