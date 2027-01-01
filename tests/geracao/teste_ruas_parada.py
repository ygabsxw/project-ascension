#!/usr/bin/env python3
"""Tempo do script de ruas por chunk novo e demora do stop logo depois de gerar um bairro.

    python3 tests/geracao/teste_ruas_parada.py --base PASTA_DIR --catalogo catalogo.json --saida PASTA

Reutiliza o servidor descartável que o teste_geracao.py instalou em PASTA_DIR/servidor, sem o mod
de medição, com mundo novo. Só a CÓPIA do script no servidor descartável é instrumentada (sessão de
tempo); a sessão de parada usa o script original. O pack do repositório não é tocado.
"""
import argparse
import json
import os
import queue
import shutil
import statistics
import subprocess
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import teste_geracao as tg

SCRIPT = "kubejs/server_scripts/08_ascension_ruas.js"


def instrumentar(texto):
    def troca(a, b):
        nonlocal texto
        assert texto.count(a) == 1, a
        texto = texto.replace(a, b)

    troca("let ruaFalhou = false", "let ruaFalhou = false\nconst ruaSistema = Java.loadClass('java.lang.System')\n"
          "let ruaNulos = 0, ruaVizinhos = 0")
    troca("if (!origem) continue", "if (!origem) { ruaNulos++; continue }")
    troca("if (!parte) continue", "if (!parte) { ruaVizinhos++; continue }")
    troca("    ruaCarregar(event)\n", """    if (!event.isNewChunk() || event.getLevel().isClientSide()) return
    const refs = event.getChunk().getAllReferences()
    let tipo = refs.isEmpty() ? 'vazio' : 'outra'
    const reg = event.getLevel().registryAccess().registryOrThrow(ruaRegistro), it = refs.keySet().iterator()
    while (it.hasNext()) if (String(reg.getKey(it.next())) === 'ascension:residential_suburb') tipo = 'bairro'
    ruaNulos = 0
    ruaVizinhos = 0
    const t0 = ruaSistema.nanoTime()
    ruaCarregar(event)
    const us = Math.round((ruaSistema.nanoTime() - t0) / 1000)
    const p = event.getChunk().getPos()
    console.info('RUAS_T ' + tipo + ' ' + us + ' ' + ruaNulos + ' ' + ruaVizinhos + ' ' + p.x + ' ' + p.z)
""")
    return texto


class Servidor:
    def __init__(self, pasta, java, env, log):
        loader = json.loads((pasta / "server-lock.json").read_text(encoding="utf-8"))["platform"]["neoforge"]
        cmd = [java, "@user_jvm_args.txt", f"@libraries/net/neoforged/neoforge/{loader}/unix_args.txt", "nogui"]
        self.p = subprocess.Popen(cmd, cwd=pasta, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, start_new_session=True)
        self.linhas, self.log = queue.Queue(), log.open("a", encoding="utf-8")
        threading.Thread(target=self._ler, daemon=True).start()

    def _ler(self):
        for bruta in self.p.stdout:
            linha = bruta.decode("utf-8", "replace").rstrip()
            self.log.write(linha + "\n")
            self.linhas.put(linha)
        self.linhas.put(None)

    def esperar(self, trecho, limite):
        fim = time.time() + limite
        while time.time() < fim:
            try:
                linha = self.linhas.get(timeout=2)
            except queue.Empty:
                continue
            if linha is None:
                raise RuntimeError(f"o servidor fechou esperando {trecho!r}")
            if trecho in linha:
                return linha
        raise RuntimeError(f"{limite} s sem {trecho!r}")

    def comando(self, texto):
        self.p.stdin.write((texto + "\n").encode())
        self.p.stdin.flush()

    def parar(self, limite=600):
        """Segundos do envio do stop até o processo fechar; None se precisou matar."""
        inicio = time.time()
        self.comando("stop")
        try:
            self.p.wait(limite)
            return round(time.time() - inicio, 1)
        except subprocess.TimeoutExpired:
            with open(self.log.name + ".jstack", "w") as f:
                subprocess.run(["jstack", str(self.p.pid)], stdout=f, timeout=60)
            return None
        finally:
            tg.matar(self.p)


def area(x, z, raio=80):
    return f"forceload add {x - raio} {z - raio} {x + raio} {z + raio}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--catalogo", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--memoria", default="7G")
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    servidor = a.base / "servidor"
    (servidor / "mods/medicao.jar").unlink(missing_ok=True)
    env, java, _ = tg.ambiente(None)
    catalogo = json.loads(a.catalogo.read_text(encoding="utf-8"))
    pivos = [(s["x"], s["z"]) for s in catalogo["sorteios_alvos"]["ascension:residential_suburb"]]
    original = (servidor / SCRIPT).read_text(encoding="utf-8")
    shutil.rmtree(servidor / "mundo_teste", ignore_errors=True)
    shutil.rmtree(servidor / "medicao", ignore_errors=True)
    tg.configurar(servidor, SimpleNamespace(seed=catalogo["seed"], memoria=a.memoria, quadrado=400, minutos=1,
                                            por_relevo=1, por_relevo_prioridade=1, usinas=False, so="",
                                            terceiros=False))
    resultado = {"tempo": {}, "parada": []}

    # Sessão 1: script instrumentado. Dois bairros por ordem de carga e uma área sem bairro.
    (servidor / SCRIPT).write_text(instrumentar(original), encoding="utf-8")
    try:
        s = Servidor(servidor, java, env, a.saida / "tempo.log")
        s.esperar("Done (", 1800)
        cargas = []
        for i, (x, z) in enumerate(pivos[:4]):
            centro = i % 2 == 1
            if centro:
                s.comando(f"forceload add {x} {z}")
                s.esperar("force loaded", 900)
            inicio = time.time()
            s.comando(area(x, z))
            s.esperar("force loaded", 900)
            cargas.append({"pivo": [x, z], "ordem": "centro primeiro" if centro else "de um canto",
                           "segundos": round(time.time() - inicio, 1)})
            s.comando("forceload remove all")
        for x, z in ((12000, 12000), (-12000, 12000)):
            s.comando(area(x, z))
            s.esperar("force loaded", 900)
            s.comando("forceload remove all")
        resultado["cargas"] = cargas
        resultado["stop_sessao_tempo"] = s.parar()
    finally:
        (servidor / SCRIPT).write_text(original, encoding="utf-8")

    # Sessão 2: script original. Um stop sem bairro (controle) e três logo depois de gerar um bairro novo.
    for i, pivo in enumerate([None] + pivos[4:7]):
        s = Servidor(servidor, java, env, a.saida / f"parada{i}.log")
        s.esperar("Done (", 1800)
        time.sleep(30)  # deixa o carregamento inicial assentar
        item = {"pivo": pivo}
        if pivo:
            s.comando("forceload remove all")
            inicio = time.time()
            s.comando(area(*pivo))
            s.esperar("force loaded", 900)
            item["geracao_s"] = round(time.time() - inicio, 1)
        item["stop_s"] = s.parar()
        resultado["parada"].append(item)
        print(item, flush=True)

    textos = "".join((a.saida / n).read_text(encoding="utf-8") for n in os.listdir(a.saida) if n.endswith(".log"))
    amostras = {}
    for linha in (a.saida / "tempo.log").read_text(encoding="utf-8").splitlines():
        if "RUAS_T " in linha:
            tipo, us, nulos, vizinhos, x, z = linha.split("RUAS_T ", 1)[1].split()[:6]
            amostras.setdefault(tipo, []).append((int(us), int(nulos), int(vizinhos), int(x), int(z)))
    for tipo, v in amostras.items():
        us = sorted(x[0] for x in v)
        resultado["tempo"][tipo] = {"chunks": len(v), "mediana_us": statistics.median(us),
                                    "media_us": round(statistics.mean(us)), "p95_us": us[int((len(us) - 1) * .95)],
                                    "max_us": us[-1], "com_inicio_nulo": sum(x[1] > 0 for x in v),
                                    "vizinhos_nulos": sum(x[2] for x in v)}
    for carga in resultado.get("cargas", []):
        px, pz = carga["pivo"]
        perto = [x for x in amostras.get("bairro", []) if abs(x[3] * 16 - px) <= 96 and abs(x[4] * 16 - pz) <= 96]
        carga["chunks_bairro"], carga["inicio_nulo"] = len(perto), sum(x[1] > 0 for x in perto)
    resultado["linhas_ascension_ruas"] = [l for l in textos.splitlines() if "ascension_ruas" in l][:10]
    (a.saida / "ruas_parada.json").write_text(json.dumps(resultado, indent=1), encoding="utf-8")
    print(json.dumps(resultado, indent=1))


if __name__ == "__main__":
    main()
