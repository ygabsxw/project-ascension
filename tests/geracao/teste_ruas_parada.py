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
import re
import shutil
import statistics
import subprocess
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import teste_geracao as tg

SCRIPT = "kubejs/server_scripts/08_ascension_ruas.js"


def trechos(log):
    """Trechos com desnível que o script viu, e os pares que se continuam dos dois lados de uma divisa de chunk."""
    linhas, lances = {}, 0
    for linha in log.splitlines():
        if "RUAS_S " in linha:
            lado, ini, fim, posta, x, y, z, alto = linha.split("RUAS_S ", 1)[1].split()[:8]
            linhas.setdefault(lado, set()).add((int(ini), int(fim), int(posta), int(x), int(y), int(z), int(alto)))
        elif "RUAS_T " in linha:
            lances += int(linha.split("RUAS_T ", 1)[1].split()[6])
    todos = [t for v in linhas.values() for t in v]
    duplas = [[t[3], t[4], t[5]] for v in linhas.values() for t in v for u in v
              if t[2] and u[2] and u[0] == t[1] + 1 and u[0] % 16 == 0]
    return {"lances_de_degrau": lances, "trechos_para_escada_de_mao": len(todos), "com_escada": sum(t[2] for t in todos),
            "sem_escada": [[t[3], t[4], t[5], t[6], t[1] - t[0] + 1] for t in todos if not t[2]][:40],
            "sem_escada_total": sum(not t[2] for t in todos), "divisa_com_duas": len(duplas), "divisa_exemplos": duplas[:6]}


def instrumentar(texto):
    def troca(a, b):
        nonlocal texto
        assert texto.count(a) == 1, a
        texto = texto.replace(a, b)

    # O filtro de classes do KubeJS barra java.lang.System; Instant dá microssegundos.
    troca("let ruaFalhou = false", "let ruaFalhou = false\nconst ruaInstante = Java.loadClass('java.time.Instant')\n"
          "const ruaMicros = () => { const t = ruaInstante.now(); return t.getEpochSecond() * 1000000 + t.getNano() / 1000 }\n"
          "let ruaNulos = 0, ruaVizinhos = 0, ruaPosta = 0, ruaLances = 0, ruaTrechos = []")
    for sinal in ("-", "+"):
        troca(f"ruaDeMao(chunk, pontos[meio{sinal}d])) break",
              f"ruaDeMao(chunk, pontos[meio{sinal}d])) {{ ruaPosta = 1; break }}")
    troca("      ini = i\n", "      ruaTrechos.push([linha, pontos[ini].pos, pontos[i-1].pos, ruaPosta, pontos[ini].a.x, "
          "pontos[ini].a.y, pontos[ini].a.z, pontos[ini].b.y - pontos[ini].a.y].join(' '))\n      ruaPosta = 0\n      ini = i\n")
    troca("&& ruaLance(chunk, colunas, Number(chave), passo, b.y-a.y, lado)) continue",
          "&& ruaLance(chunk, colunas, Number(chave), passo, b.y-a.y, lado)) { ruaLances++; continue }")
    troca("if (!origem) continue", "if (!origem) { ruaNulos++; continue }")
    troca("if (!parte) continue", "if (!parte) { ruaVizinhos++; continue }")
    # Nomes próprios: o Rhino recusa repetir "const refs" que o script já usa.
    troca("    ruaCarregar(event)\n", """    if (!event.isNewChunk() || event.getLevel().isClientSide()) return
    let medRefs = event.getChunk().getAllReferences()
    let medTipo = medRefs.isEmpty() ? 'vazio' : 'outra'
    let medReg = event.getLevel().registryAccess().registryOrThrow(ruaRegistro), medIt = medRefs.keySet().iterator()
    while (medIt.hasNext()) if (String(medReg.getKey(medIt.next())) === 'ascension:residential_suburb') medTipo = 'bairro'
    ruaNulos = 0
    ruaVizinhos = 0
    ruaLances = 0
    ruaTrechos = []
    let medT0 = ruaMicros()
    ruaCarregar(event)
    let medUs = Math.round(ruaMicros() - medT0)
    let medPos = event.getChunk().getPos()
    console.info('RUAS_T ' + medTipo + ' ' + medUs + ' ' + ruaNulos + ' ' + ruaVizinhos + ' ' + medPos.x + ' ' + medPos.z + ' ' + ruaLances)
    for (let medI = 0; medI < ruaTrechos.length; medI++) console.info('RUAS_S ' + ruaTrechos[medI])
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
        # O sorteio pode mudar entre inicializações: só usar bairros que este mundo tem.
        presentes = []
        for x, z in pivos:
            s.comando(f"execute positioned {x} 64 {z} run locate structure ascension:residential_suburb")
            m = re.search(r"\[(-?\d+), ~, (-?\d+)\]", s.esperar("The nearest ascension:residential_suburb", 900))
            if m and (int(m[1]), int(m[2])) == (x, z):
                presentes.append((x, z))
        resultado["catalogo_presentes"] = [len(presentes), len(pivos)]
        resultado["catalogo_ausentes"] = [p for p in pivos if p not in presentes]
        pivos = presentes
        cargas = []
        for i, (x, z) in enumerate(pivos[:4]):
            centro = i % 2 == 1
            if centro:
                s.comando(f"forceload add {x} {z}")
                s.esperar("Marked ", 900)
            inicio = time.time()
            s.comando(area(x, z))
            s.esperar("Marked ", 900)
            cargas.append({"pivo": [x, z], "ordem": "centro primeiro" if centro else "de um canto",
                           "segundos": round(time.time() - inicio, 1)})
            s.comando("forceload remove all")
        for x, z in ((12000, 12000), (-12000, 12000)):
            s.comando(area(x, z))
            s.esperar("Marked ", 900)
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
            time.sleep(5)
            inicio = time.time()
            s.comando(area(*pivo))
            s.esperar("Marked ", 900)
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
    resultado["trechos"] = trechos((a.saida / "tempo.log").read_text(encoding="utf-8"))
    for carga in resultado.get("cargas", []):
        px, pz = carga["pivo"]
        perto = [x for x in amostras.get("bairro", []) if abs(x[3] * 16 - px) <= 96 and abs(x[4] * 16 - pz) <= 96]
        carga["chunks_bairro"], carga["inicio_nulo"] = len(perto), sum(x[1] > 0 for x in perto)
    resultado["linhas_ascension_ruas"] = [l for l in textos.splitlines() if "ascension_ruas" in l
                                          and "Loaded " not in l][:10]
    resultado["erros_do_script"] = [l for l in textos.splitlines() if "08_ascension_ruas" in l and "/ERROR]" in l][:5]
    (a.saida / "ruas_parada.json").write_text(json.dumps(resultado, indent=1), encoding="utf-8")
    print(json.dumps(resultado, indent=1))


if __name__ == "__main__":
    main()
