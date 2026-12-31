# Roteiro usado na rodada: espera os servidores já instalados em /root/t/srv-main e /root/t/srv-091.
"""Itens 6 e 7: cinco paradas logo após gerar Lua e órbita, e rearranque do mesmo mundo."""
import json, shutil, sys, time, pathlib, re
sys.path.insert(0, "/home/user/project-ascension/tests/integracao")
from servidor import Servidor, configurar
pasta = pathlib.Path("/root/t/srv-091")
(pasta / "mods/integracao.jar").unlink(missing_ok=True)  # parada medida só com os 336 mods
shutil.rmtree(pasta / "w_parada", ignore_errors=True)
configurar(pasta, "w_parada")
res = []
def ligar(nome):
    s = Servidor(pasta, f"/root/t/{nome}.log")
    total, _ = s.pronto()
    time.sleep(20)
    return s, round(total, 1)
def salvar():
    json.dump(res, open("/root/t/fase67.json", "w"), indent=1)
s, t = ligar("parada-0")
res.append({"rodada": "base (só cria o mundo)", "done_s": t, "parada": s.parar("/root/t")}); salvar()
DIMS = ("ad_astra:moon", "ad_astra:earth_orbit")
for i in range(1, 6):
    s, t = ligar(f"parada-{i}")
    try:
        x = 16000 * i
        g = time.time(); marcados = []
        for d in DIMS:
            s.cmd(f"execute in {d} run forceload add {x} {x} {x + 255} {x + 255}")
            marcados.append(s.esperar(r"Marked \d+ chunks|No chunks were marked|forceload|Incorrect|Unknown", 1800))
        geracao = time.time() - g
        for d in DIMS:
            s.cmd(f"execute in {d} run forceload remove all")
        p = s.parar("/root/t")
        res.append({"rodada": i, "x_z": x, "done_s": t, "geracao_s": round(geracao, 1), "marcados": [m[-160:] for m in marcados], "parada": p}); salvar()
        print(res[-1], flush=True)
    finally:
        s.matar()
# item 7: mesmo mundo de novo, relendo do disco o que as cinco rodadas geraram
s, t = ligar("rearranque")
try:
    g = time.time(); marcados = []
    for i in range(1, 6):
        x = 16000 * i
        for d in DIMS:
            s.cmd(f"execute in {d} run forceload add {x} {x} {x + 255} {x + 255}")
            marcados.append(s.esperar(r"Marked \d+ chunks|No chunks were marked|Incorrect|Unknown", 1800)[-160:])
    leitura = time.time() - g
    for d in DIMS:
        s.cmd(f"execute in {d} run forceload remove all")
    time.sleep(10)
    res.append({"rodada": "rearranque", "done_s": t, "releitura_s": round(leitura, 1), "marcados": marcados, "parada": s.parar("/root/t")}); salvar()
finally:
    s.matar()
s, t = ligar("rearranque-2")
res.append({"rodada": "rearranque-2", "done_s": t, "parada": s.parar("/root/t")}); salvar()
print("FIM", flush=True)
