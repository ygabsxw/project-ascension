# Roteiro usado na rodada: espera os servidores já instalados em /root/t/srv-main e /root/t/srv-091.
import json, shutil, sys, pathlib
sys.path.insert(0, "/home/user/project-ascension/tests/integracao")
from servidor import Servidor, configurar, compilar
pasta = pathlib.Path("/root/t/srv-091")
shutil.copy(compilar(pasta), pasta / "mods/integracao.jar")
configurar(pasta, "w_amostras")
(pasta / "itest/diag.json").write_text(pathlib.Path("/root/t/diag.json").read_text())
(pasta / "itest/diag.jsonl").unlink(missing_ok=True)
s = Servidor(pasta, "/root/t/diag.log")
try:
    s.pronto(); s.cmd("itest diag diag.json"); s.esperar("ITEST FIM diag|ITEST ERRO", 3600, mostrar="ITEST"); s.parar("/root/t")
finally:
    s.matar()
    (pasta / "mods/integracao.jar").unlink(missing_ok=True)
print("FIM")
