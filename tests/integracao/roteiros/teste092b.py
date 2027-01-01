"""Teste 0.9.2b no servidor descartável.

python3 tests/integracao/roteiros/teste092b.py locate SERVIDOR SAIDA
python3 tests/integracao/roteiros/teste092b.py com|sem|tempo SERVIDOR SAIDA PONTOS.json [PERFIL]

com: pack entregue + zz_medir.js. sem: 08 e 09 retirados + zz_medir.js. tempo: 08 e 09 instrumentados.
"""
import json, re, shutil, sys, time
from pathlib import Path
AQUI = Path(__file__).resolve()
sys.path.insert(0, str(AQUI.parents[1]))
from servidor import Servidor, configurar

SCRIPTS = ("08_ascension_ruas.js", "09_ascension_comodos.js")
TIPOS = ("residential_suburb", "abandoned_hospital", "shopping_arcade", "metro_station_ruin",
         "p19_city_rescue_hq", "p19_city_sports_ground", "p19_city_mangrove_clinic")
ORIGENS = ((0, 0), (4000, 4000), (-4000, 4000), (4000, -4000), (-4000, -4000))
ERRO = re.compile(r"ascension_(ruas|comodos|bairros):|org\.mozilla|EcmaError|WrappedException|EvaluatorException|"
                  r"KubeJS.*(ERROR|Error)|/(ERROR|WARN)\].*\.js|Loaded \d+/\d+ KubeJS .* with [1-9]\d* errors|StackOverflow")


def main():
    acao, servidor, saida = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    saida.mkdir(parents=True, exist_ok=True)
    for n in ("medicao", "integracao"):
        (servidor / f"mods/{n}.jar").unlink(missing_ok=True)
    pasta = servidor / "kubejs/server_scripts"
    orig = {n: (pasta / n).read_bytes() for n in SCRIPTS}
    inicio = servidor / "kubejs/startup_scripts/zz_medir_inicio.js"
    mundo = "t092b_" + acao
    shutil.rmtree(servidor / mundo, ignore_errors=True)
    configurar(servidor, mundo)
    try:
        if acao == "sem":
            for n in SCRIPTS:
                (pasta / n).unlink()
        if acao == "tempo":
            for n in SCRIPTS:
                shutil.copyfile(Path(sys.argv[5]) / n, pasta / n)
        elif acao in ("com", "sem"):
            shutil.copyfile(AQUI.parents[1] / "zz_medir.js", pasta / "zz_medir.js")
            shutil.copyfile(AQUI.parents[1] / "zz_medir_inicio.js", inicio)
        srv = Servidor(servidor, saida / f"{acao}.log")
        print("pronto em %.0f s" % srv.pronto()[0], flush=True)
        if acao == "locate":
            achados = {}
            for t in TIPOS:
                for ox, oz in ORIGENS:
                    srv.cmd(f"execute positioned {ox} 100 {oz} run locate structure ascension:{t}")
                    linha = srv.esperar(r"nearest ascension:|Could not find", 600)
                    m = re.search(r"at \[(-?\d+), ~, (-?\d+)\]", linha)
                    if m:
                        achados.setdefault(t, []).append([int(m[1]), int(m[2])])
                print(t, achados.get(t), flush=True)
            (saida / "locate.json").write_text(json.dumps(achados), encoding="utf-8")
        else:
            for regra in ("randomTickSpeed 0", "doFireTick false", "doMobSpawning false"):
                srv.cmd("gamerule " + regra)
            for tipo, x, z in json.loads(Path(sys.argv[4]).read_text(encoding="utf-8")):
                t = time.time()
                cx, cz = x >> 4, z >> 4
                for i in range(cx - 6, cx + 6):
                    for j in range(cz - 6, cz + 6):
                        srv.cmd(f"forceload add {i*16} {j*16}")
                        srv.esperar(r"force loaded|No chunks were marked", 900)
                print(f"{tipo} {x},{z}: {time.time() - t:.0f} s", flush=True)
                time.sleep(14)
                srv.cmd("forceload remove all")
                time.sleep(2)
            time.sleep(15)
        erros = sorted({x[-250:] for _, x in srv.historico if ERRO.search(x)})
        print("erros:", len(erros), *erros[:25], sep="\n")
        print(*[x[-100:] for _, x in srv.historico if re.search(r"KubeJS .* scripts", x)], sep="\n")
        print("parada:", srv.parar(saida)["segundos"])
    finally:
        for n, b in orig.items():
            (pasta / n).write_bytes(b)
        (pasta / "zz_medir.js").unlink(missing_ok=True)
        inicio.unlink(missing_ok=True)


main()
