# Roteiro usado na rodada: espera os servidores já instalados em /root/t/srv-main e /root/t/srv-091.
import json, shutil, sys, time
sys.path.insert(0, "/home/user/project-ascension/tests/integracao")
from servidor import Servidor, configurar
res = {}
for v in sys.argv[1:]:
    pasta = f"/root/t/srv-{v}"
    shutil.rmtree(pasta + "/boot_world", ignore_errors=True)
    configurar(pasta, "boot_world")
    s = Servidor(pasta, f"/root/t/{v}-boot.log")
    try:
        total, interno = s.pronto()
        time.sleep(90)
        mem = s.memoria()
        s.cmd("kubejs errors server"); time.sleep(5)
        s.cmd("list"); time.sleep(5)
        parada = s.parar("/root/t")
        res = {"done_parede_s": round(total, 1), "done_servidor_s": interno, "memoria": mem, "parada": parada}
    finally:
        s.matar()
    for f in ("logs/latest.log", "logs/debug.log", "logs/kubejs/server.log", "logs/kubejs/startup.log"):
        try: shutil.copy(f"{pasta}/{f}", f"/root/t/{v}-{f.split('/')[-1] if 'kubejs' not in f else 'kubejs-' + f.split('/')[-1]}")
        except FileNotFoundError: pass
    json.dump(res, open(f"/root/t/{v}-boot.json", "w"), indent=1)
    print(v, res, flush=True)
