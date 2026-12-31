"""Uma rodada: sobe o servidor local, abre o cliente e grava uma linha em resultados.csv. Linux, como root.

"Processo" é RSS + swap (MiB). Cliente e servidor juntos passam do limite da sessão, então no plano "jogo"
há paginação: a memória vale, os tempos e as pausas não. O plano "menu" roda sem servidor.

Uso: python3 tests/desempenho/ram/medir.py NOME [--xmx 9216] [--jvm "-XX:..."] [--extra origem=destino]
     [--plano jogo|menu] [--nmt] [--lwjgl] [--aquecer]
--extra copia um arquivo para a instância antes da rodada (script KubeJS, config).
"""
import argparse
import csv
import json
import os
import re
import shutil
import signal
import subprocess
import threading
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
DIST = RAIZ / "dist" / "ram"
LAUNCHER = DIST / "launcher"
NEO = "21.1.269"
NOME_JOGADOR = "Sonda"
CSV = AQUI / "resultados.csv"
SAIDA = DIST / "rodadas"

PLANOS = {
    "jogo": "dorme:30,proc:menu,conectar,mundo,dorme:60,proc:mundo,marca:jogando_inicio,dorme:150,"
            "marca:jogando_fim,dorme:90,proc:parado,memoria,sair",
    # Só para conferir a imagem: pinturas e blocos animados antes e depois de recarregar e trocar o mipmap.
    "prova": "conectar,mundo,dorme:30,foto,dorme:5,recarga,dorme:30,foto,dorme:5,mipmap:2,dorme:150,foto,dorme:10,sair",
    "prova_mipmap": "conectar,mundo,dorme:30,mipmap:2,dorme:420,foto,dorme:10,sair",
    "menu": "dorme:30,proc:menu,recarga,dorme:30,proc:recarga,dorme:90,proc:parado,memoria,sair",
}
FASES = ("carga", "entrada", "jogando")
CAMPOS = ["nome", "xmx", "jvm", "extra", "plano", "ok", "menu_s", "entrada_s",
          "menu_rss", "menu_reservado", "mundo_rss", "mundo_reservado", "mundo_usado",
          "parado_rss", "parado_reservado", "pico_rss", "vivo", "pos_gc_rss", "pos_gc_reservado",
          "menu_swap", "mundo_swap", "parado_swap", "recarga_rss", "recarga_reservado", "recarga_s", "movimentos",
          *[f"{f}_{m}" for f in FASES for m in ("max_ms", "soma_ms", "n")], "stalls"]


def permitido(regras):
    if not regras:
        return True
    resposta = False
    for regra in regras:
        if "features" in regra:
            continue
        sistema = regra.get("os", {})
        if sistema.get("name", "linux") == "linux" and "arch" not in sistema:
            resposta = regra["action"] == "allow"
    return resposta


def comando_cliente(pasta, jvm):
    versoes = [json.loads((LAUNCHER / "versions" / v / f"{v}.json").read_text()) for v in ("1.21.1", f"neoforge-{NEO}")]
    bibliotecas = {}
    for versao in versoes:
        for lib in versao["libraries"]:
            if not permitido(lib.get("rules")):
                continue
            partes = lib["name"].split(":")
            chave = (partes[0], partes[1], partes[3] if len(partes) > 3 else "")
            bibliotecas[chave] = str(LAUNCHER / "libraries" / lib["downloads"]["artifact"]["path"])
    natives = DIST / "natives"
    natives.mkdir(exist_ok=True)
    valores = {
        "natives_directory": str(natives), "launcher_name": "sonda", "launcher_version": "1",
        "classpath": ":".join(bibliotecas.values()), "library_directory": str(LAUNCHER / "libraries"),
        "classpath_separator": ":", "version_name": f"neoforge-{NEO}", "auth_player_name": NOME_JOGADOR,
        "game_directory": str(pasta), "assets_root": str(LAUNCHER / "assets"),
        "assets_index_name": versoes[0]["assetIndex"]["id"], "auth_uuid": "00000000000000000000000000000001",
        "auth_access_token": "0", "clientid": "0", "auth_xuid": "0", "user_type": "legacy", "version_type": "release",
    }

    def argumentos(tipo):
        for versao in versoes:
            for item in versao["arguments"].get(tipo, []):
                if isinstance(item, str):
                    yield re.sub(r"\$\{(\w+)\}", lambda m: valores[m[1]], item)
                elif permitido(item["rules"]) and tipo == "jvm":
                    valor = item["value"]
                    for v in [valor] if isinstance(valor, str) else valor:
                        yield re.sub(r"\$\{(\w+)\}", lambda m: valores[m[1]], v)

    return ["java", *jvm, *argumentos("jvm"), versoes[1]["mainClass"], *argumentos("game")]


class Processo:
    """Java em segundo plano, com a saída guardada e observada."""

    def __init__(self, comando, pasta, log, ambiente, preexec=None):
        self.linhas = []
        self.novas = threading.Condition()
        self.p = subprocess.Popen(comando, cwd=pasta, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, env=ambiente, preexec_fn=preexec, start_new_session=False)
        self.log = open(log, "wb")
        threading.Thread(target=self._le, daemon=True).start()

    def _le(self):
        for bruta in self.p.stdout:
            self.log.write(bruta)
            self.log.flush()
            with self.novas:
                self.linhas.append(bruta.decode("utf-8", "replace").rstrip())
                self.novas.notify_all()

    def espera(self, padrao, limite, desde=0):
        fim = time.time() + limite
        visto = desde
        while time.time() < fim:
            with self.novas:
                for i in range(visto, len(self.linhas)):
                    achou = re.search(padrao, self.linhas[i])
                    if achou:
                        return achou, i
                visto = len(self.linhas)
                if self.p.poll() is not None:
                    break
                self.novas.wait(2)
        return None, visto

    def diz(self, texto):
        self.p.stdin.write((texto + "\n").encode())
        self.p.stdin.flush()

    def mata(self):
        if self.p.poll() is None:
            self.p.kill()
        self.p.wait()


def ambiente_java():
    env = dict(os.environ)
    env.pop("JAVA_TOOL_OPTIONS", None)  # proxy da nuvem; o jogo só fala com 127.0.0.1
    return env


def prepara_memoria():
    """Swap de 8 GB e um cgroup para cada lado, dentro do limite que a sessão já tem."""
    troca = DIST / "swap"
    if str(troca) not in Path("/proc/swaps").read_text():
        if not troca.exists():
            subprocess.run(["fallocate", "-l", "8G", str(troca)], check=True)
            troca.chmod(0o600)
            subprocess.run(["mkswap", str(troca)], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["swapon", str(troca)], check=True)
    atual = next(l.split(":", 2)[2] for l in Path("/proc/self/cgroup").read_text().splitlines()
                 if l.split(":")[1] == "memory")
    grupos = {}
    for lado, valor in (("cliente", "60"), ("servidor", "60")):
        grupo = Path("/sys/fs/cgroup/memory") / atual.strip("/") / f"ram_{lado}"
        grupo.mkdir(exist_ok=True)
        (grupo / "memory.swappiness").write_text(valor)
        grupos[lado] = grupo
    return grupos


def entra(grupo):
    return lambda: (grupo / "cgroup.procs").write_text(str(os.getpid()))


def memoria_de(pid):
    try:
        texto = Path(f"/proc/{pid}/status").read_text()
        return sum(int(re.search(rf"{c}:\s+(\d+)", texto)[1]) for c in ("VmRSS", "VmSwap")) / 1024
    except (OSError, TypeError):
        return 0


def prepara_tela():
    if subprocess.run(["pgrep", "-f", "Xvfb :99"], capture_output=True).returncode:
        subprocess.Popen(["Xvfb", ":99", "-screen", "0", "1280x720x24", "-nolisten", "tcp"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(2)


def categorias_smaps(pid):
    soma = {}
    nome = ""
    for linha in Path(f"/proc/{pid}/smaps").read_text().splitlines():
        if re.match(r"[0-9a-f]+-[0-9a-f]+ ", linha):
            partes = linha.split(None, 5)
            nome = partes[5] if len(partes) > 5 else ""
        elif linha.startswith("Rss:"):
            kb = int(linha.split()[1])
            if not nome or nome.startswith("[anon"):
                chave = "anonimo"
            elif nome == "[heap]":
                chave = "malloc [heap]"
            elif re.search(r"gallium|libGL|libEGL|LLVM|mesa|drm", nome):
                chave = "bibliotecas de vídeo por software"
            elif nome.endswith(".jar"):
                chave = "jars mapeados"
            elif ".so" in nome:
                chave = "outras bibliotecas"
            else:
                chave = "outros arquivos"
            soma[chave] = soma.get(chave, 0) + kb
    return {k: round(v / 1024) for k, v in sorted(soma.items(), key=lambda i: -i[1])}


def pausas(caminho, janelas, ignorar):
    dados = {f: [] for f in janelas}
    stalls = 0
    for linha in Path(caminho).read_text(errors="replace").splitlines():
        if "Allocation Stall" in linha and linha.endswith("ms"):
            stalls += 1
        achou = re.match(r"\[([\d.,]+)s\]\[(?:gc|gc,phases)\s*\].*\bPause\b.*?([\d.]+)ms$", linha)
        if not achou:
            continue
        t = float(achou[1].replace(",", "."))
        if ignorar[0] - 0.5 <= t <= ignorar[1] + 0.5:
            continue
        for fase, (a, b) in janelas.items():
            if a <= t <= b:
                dados[fase].append(float(achou[2]))
    resultado = {"stalls": stalls}
    for fase, v in dados.items():
        resultado.update({f"{fase}_max_ms": round(max(v, default=0)), f"{fase}_soma_ms": round(sum(v)),
                          f"{fase}_n": len(v)})
    return resultado


def servidor_sobe(pasta_saida, aquecer, grupo):
    servidor = DIST / "servidor-base"
    mundo = servidor / "world"
    if not aquecer:
        shutil.rmtree(mundo, ignore_errors=True)
        shutil.copytree(DIST / "mundo-base", mundo)
    comando = ["java", "-Xms512m", "-Xmx3072m", "-Dneoforge.readTimeout=180",
               f"@libraries/net/neoforged/neoforge/{NEO}/unix_args.txt", "nogui"]
    proc = Processo(comando, servidor, pasta_saida / "servidor.log", ambiente_java(), entra(grupo))
    if not proc.espera(r"Done \(", 900)[0]:
        proc.mata()
        raise SystemExit("servidor não abriu; veja " + str(pasta_saida / "servidor.log"))
    time.sleep(45)
    return proc


def passeio(servidor, segundos):
    """Mesmo trajeto em toda rodada: um quadrado a 8 blocos por segundo, a partir da origem."""
    lado = segundos // 4
    x = z = 0
    for i in range(segundos):
        direcao = min(i // lado, 3)
        x += (8, 0, -8, 0)[direcao]
        z += (0, 8, 0, -8)[direcao]
        servidor.diz(f"tp {NOME_JOGADOR} {x} 120 {z} {(-90, 0, 90, 180)[direcao]} 20")
        time.sleep(1)


def principal():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("nome")
    cli.add_argument("--xmx", type=int, default=9216)
    cli.add_argument("--jvm", default="")
    cli.add_argument("--extra", action="append", default=[])
    cli.add_argument("--plano", choices=PLANOS, default="jogo")
    cli.add_argument("--nmt", action="store_true")
    cli.add_argument("--lwjgl", action="store_true")
    cli.add_argument("--aquecer", action="store_true")
    a = cli.parse_args()

    grupos = prepara_memoria()
    prepara_tela()
    saida = SAIDA / f"{a.nome}-{time.strftime('%H%M%S')}"
    saida.mkdir(parents=True)
    base = DIST / "cliente-base"
    pasta = base if a.aquecer else DIST / "run-cliente"
    if not a.aquecer:
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(base, pasta, symlinks=True)
    for item in a.extra:
        origem, destino = item.split("=", 1)
        (pasta / destino).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RAIZ / origem, pasta / destino)

    plano = PLANOS[a.plano]
    if a.lwjgl:
        plano = plano.replace("proc:menu,", "proc:menu,alocacoes,").replace("proc:mundo,", "proc:mundo,alocacoes,")
    if a.nmt:
        plano = plano.replace("proc:menu,", "proc:menu,dorme:10,proc:antes,fecha_pinturas,dorme:5,proc:depois,")
    jvm = [f"-Xmx{a.xmx}m", "-Xms256m", *a.jvm.split(),
           f"-Xlog:gc*,safepoint:file={saida / 'gc.log'}:uptime,tags:filecount=0",
           f"-Dsonda.plano={plano}", "-Dneoforge.readTimeout=600"]
    if a.nmt:
        jvm.append("-XX:NativeMemoryTracking=summary")
    if a.lwjgl:
        jvm.append("-Dorg.lwjgl.util.DebugAllocator=true")

    linha = {"nome": a.nome, "xmx": a.xmx, "jvm": a.jvm, "extra": " ".join(a.extra), "plano": a.plano, "ok": 0}
    servidor = servidor_sobe(saida, a.aquecer, grupos["servidor"]) if a.plano != "menu" else None
    env = ambiente_java() | {"DISPLAY": ":99", "LIBGL_ALWAYS_SOFTWARE": "1"}
    cliente = Processo(comando_cliente(pasta, jvm), pasta, saida / "cliente.log", env,
                       preexec=entra(grupos["cliente"]))
    pico = [0]

    def amostra():
        while cliente.p.poll() is None:
            pico[0] = max(pico[0], memoria_de(cliente.p.pid))
            time.sleep(3)

    threading.Thread(target=amostra, daemon=True).start()
    marcas = {}
    try:
        indice = 0
        fim = time.time() + 2700
        entrou = False
        while time.time() < fim:
            achou, indice = cliente.espera(r"\[SONDA\] (\w+) t=([\d.,]+)s valor=(-?[\d.,]+)", fim - time.time(), indice)
            if not achou:
                break
            indice += 1
            nome, t, valor = achou[1], float(achou[2].replace(",", ".")), float(achou[3].replace(",", "."))
            marcas[nome] = (t, valor)
            if nome == "desconectado":
                break
            if nome == "primeiro_tick_no_mundo" and servidor and not entrou:
                entrou = True
                comandos = [f"gamemode spectator {NOME_JOGADOR}", f"tp {NOME_JOGADOR} 0 120 0 -90 20",
                            "gamerule doDaylightCycle false", "gamerule doWeatherCycle false",
                            "time set 6000", "weather clear"]
                if a.plano.startswith("prova"):
                    comandos += (AQUI / "prova.txt").read_text().splitlines()
                for c in comandos:
                    servidor.diz(c)
            if nome == "jogando_inicio":
                threading.Thread(target=passeio, args=(servidor, 144), daemon=True).start()
            fase = nome.split("_heap_reservado")[0]
            if nome.endswith("_heap_reservado_mib") and (a.nmt or a.lwjgl) and fase in ("menu", "mundo"):
                (saida / f"smaps-{fase}.json").write_text(json.dumps(categorias_smaps(cliente.p.pid), ensure_ascii=False))
                if a.nmt:
                    jcmd = ["jcmd", str(cliente.p.pid)]
                    r = subprocess.run([*jcmd, "VM.native_memory", "summary", "scale=MB"], capture_output=True, text=True)
                    (saida / f"nmt-{fase}.txt").write_text(r.stdout + r.stderr)
                    antes = Path(f"/proc/{cliente.p.pid}/status").read_text()
                    r = subprocess.run([*jcmd, "System.trim_native_heap"], capture_output=True, text=True)
                    (saida / f"trim-{fase}.txt").write_text(
                        r.stdout + r.stderr + re.search(r"VmRSS.*", antes)[0] + "\n" +
                        re.search(r"VmRSS.*", Path(f"/proc/{cliente.p.pid}/status").read_text())[0] + "\n")
            if nome == "alocacoes_mib":
                destino = saida / ("lwjgl-menu.txt" if "lwjgl-menu.txt" not in os.listdir(saida) else "lwjgl-mundo.txt")
                shutil.copyfile(pasta / "sonda-lwjgl.txt", destino)
            if nome == "saindo":
                linha["ok"] = 1
                break
        try:
            cliente.p.wait(180)
        except subprocess.TimeoutExpired:
            pass
    finally:
        cliente.mata()
        if servidor:
            servidor.diz("save-all flush")
            servidor.diz("stop")
            try:
                servidor.p.wait(300)
            except subprocess.TimeoutExpired:
                pass
            servidor.mata()

    def v(nome):
        return round(marcas[nome][1]) if nome in marcas else ""

    def t(nome):
        return marcas.get(nome, (0, 0))[0]

    def total(fase):
        rss = v(f"{fase}_VmRSS_mib")
        return rss + v(f"{fase}_VmSwap_mib") if rss != "" else ""

    linha.update(
        menu_s=t("menu") or "", entrada_s=round(t("mundo_estavel") - t("conectando"), 1) if "mundo_estavel" in marcas else "",
        menu_rss=total("menu"), menu_reservado=v("menu_heap_reservado_mib"), menu_swap=v("menu_VmSwap_mib"),
        mundo_rss=total("mundo"), mundo_reservado=v("mundo_heap_reservado_mib"), mundo_usado=v("mundo_heap_usado_mib"),
        mundo_swap=v("mundo_VmSwap_mib"), parado_rss=total("parado"),
        parado_reservado=v("parado_heap_reservado_mib"), parado_swap=v("parado_VmSwap_mib"),
        pico_rss=round(pico[0]), vivo=v("heap_vivo_mib"), pos_gc_rss=total("pos_gc"),
        pos_gc_reservado=v("heap_reservado_pos_gc_mib"), recarga_rss=total("recarga"),
        recarga_reservado=v("recarga_heap_reservado_mib"), recarga_s=v("recarga_s"),
        movimentos=(saida / "servidor.log").read_text(errors="replace").count("Teleported ") if servidor else "")
    if (saida / "gc.log").is_file():
        janelas = {"carga": (0, t("menu") or 1e9)}
        if "mundo_estavel" in marcas:
            janelas["entrada"] = (t("conectando"), t("mundo_estavel"))
        if "jogando_fim" in marcas:
            janelas["jogando"] = (t("jogando_inicio"), t("jogando_fim"))
        linha.update(pausas(saida / "gc.log", janelas, (t("gc_sonda_inicio") or -9, t("gc_sonda_fim") or -9)))
    (saida / "marcas.json").write_text(json.dumps(marcas))

    if a.plano.startswith("prova"):
        shutil.copytree(pasta / "screenshots", saida / "fotos", dirs_exist_ok=True)
    elif a.aquecer:
        if linha["ok"]:
            shutil.rmtree(DIST / "mundo-base", ignore_errors=True)
            shutil.copytree(DIST / "servidor-base" / "world", DIST / "mundo-base")
    else:
        novo = not CSV.exists()
        with open(CSV, "a", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, CAMPOS, restval="", lineterminator="\n")
            if novo:
                escritor.writeheader()
            escritor.writerow(linha)
    print(json.dumps({k: v for k, v in linha.items() if v != ""}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    principal()
