"""Liga um servidor já instalado, espera linhas, manda comandos e mede a parada. Usado pelo teste de integração."""
import os
import queue
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EXTRAS = ("-Xms2G", "-Xmx8G")
MOD_TOML = """modLoader="javafml"
loaderVersion="[1,)"
license="CC0-1.0"
[[mods]]
modId="integracao"
version="1"
"""


def compilar(servidor):
    """Compila Integracao.java contra o próprio servidor e grava mods/integracao.jar."""
    libs = [p.as_posix() for p in (Path(servidor) / "libraries").rglob("*.jar")
            if not re.search(r"-(extra|slim|unpacked)\.jar$|server-1\.21\.1\.jar$", p.name)]
    with tempfile.TemporaryDirectory() as d:
        classes, args = Path(d, "c"), Path(d, "args.txt")
        args.write_text('-proc:none -nowarn -encoding UTF-8 -d "%s" -cp "%s" "%s"' % (
            classes.as_posix(), os.pathsep.join(libs), (AQUI / "Integracao.java").as_posix()), encoding="utf-8")
        subprocess.run(["javac", "@" + str(args)], cwd=d, check=True, timeout=300)
        jar = Path(d, "integracao.jar")
        with zipfile.ZipFile(jar, "w") as z:
            z.writestr("META-INF/neoforge.mods.toml", MOD_TOML)
            for c in classes.rglob("*.class"):
                z.write(c, c.relative_to(classes).as_posix())
        shutil.copyfile(jar, Path(d).parent / "integracao.jar")
        return Path(d).parent / "integracao.jar"


def configurar(pasta, mundo, seed=19001918, extras=()):
    pasta = Path(pasta)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    arquivo = pasta / "server.properties"
    props = dict(x.split("=", 1) for x in arquivo.read_text(encoding="utf-8").splitlines() if "=" in x and not x.startswith("#"))
    props.update({"level-seed": str(seed), "level-name": mundo, "server-ip": "127.0.0.1", "server-port": str(porta),
                  "online-mode": "false", "max-tick-time": "-1", "white-list": "false", "enforce-whitelist": "false"})
    arquivo.write_text("".join(f"{k}={v}\n" for k, v in props.items()), encoding="utf-8")
    (pasta / "eula.txt").write_text("eula=true\n", encoding="utf-8")  # autorizado pelo dono para teste
    (pasta / "user_jvm_args.txt").write_text("\n".join(EXTRAS + tuple(extras)) + "\n", encoding="utf-8")


class Servidor:
    def __init__(self, pasta, log):
        self.pasta, self.log = Path(pasta), Path(log)
        loader = "21.1.269"
        cmd = ["java", "@user_jvm_args.txt", f"@libraries/net/neoforged/neoforge/{loader}/unix_args.txt", "nogui"]
        self.t0 = time.time()
        self.p = subprocess.Popen(cmd, cwd=self.pasta, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, start_new_session=True)
        self.linhas = queue.Queue()
        self.historico = []
        threading.Thread(target=self._ler, daemon=True).start()

    def _ler(self):
        with self.log.open("w", encoding="utf-8") as f:
            for bruta in self.p.stdout:
                linha = bruta.decode("utf-8", "replace").rstrip()
                f.write(linha + "\n")
                f.flush()
                self.historico.append((time.time(), linha))
                self.linhas.put(linha)
        self.linhas.put(None)

    def esperar(self, padrao, limite, mostrar=None):
        fim = time.time() + limite
        while time.time() < fim:
            try:
                linha = self.linhas.get(timeout=2)
            except queue.Empty:
                continue
            if linha is None:
                raise RuntimeError(f"servidor fechou esperando {padrao!r}; ver {self.log}")
            if mostrar and re.search(mostrar, linha):
                print("   ", linha[-200:], flush=True)
            if re.search(padrao, linha):
                return linha
        raise TimeoutError(f"{padrao!r} não apareceu em {limite} s; ver {self.log}")

    def cmd(self, texto):
        self.p.stdin.write((texto + "\n").encode())
        self.p.stdin.flush()

    def pronto(self, limite=1800):
        linha = self.esperar(r'Done \([0-9.]+s\)! For help', limite)
        return time.time() - self.t0, float(re.search(r"Done \(([0-9.]+)s\)", linha)[1])

    def memoria(self):
        st = Path(f"/proc/{self.p.pid}/status").read_text()
        kb = {k: int(re.search(k + r":\s+(\d+)", st)[1]) for k in ("VmRSS", "VmHWM")}
        subprocess.run(["jcmd", str(self.p.pid), "GC.run"], capture_output=True, timeout=120)
        time.sleep(3)
        info = subprocess.run(["jcmd", str(self.p.pid), "GC.heap_info"], capture_output=True, text=True, timeout=120).stdout
        usado = re.search(r"garbage-first heap\s+total (?:reserved \d+K, )?(?:committed )?(\d+)K, used (\d+)K", info)
        meta = re.search(r"Metaspace\s+used (\d+)K", info)
        return {"rss_mb": kb["VmRSS"] // 1024, "pico_rss_mb": kb["VmHWM"] // 1024,
                "heap_usado_apos_gc_mb": int(usado[2]) // 1024 if usado else None,
                "metaspace_mb": int(meta[1]) // 1024 if meta else None}

    def parar(self, pasta_stacks=None, limite=900):
        """Manda stop e devolve os tempos. Se passar de 60 s em Saving worlds, tira 3 jstack."""
        inicio = time.time()
        n = len(self.historico)
        self.cmd("stop")
        stacks = []
        while self.p.poll() is None:
            time.sleep(0.2)
            salvando = next((t for t, x in self.historico[n:] if "Saving worlds" in x), None)
            if pasta_stacks and salvando and time.time() - salvando > 60 + 15 * len(stacks) and len(stacks) < 3:
                destino = Path(pasta_stacks) / f"{self.log.stem}-jstack{len(stacks) + 1}.txt"
                r = subprocess.run(["jstack", str(self.p.pid)], capture_output=True, text=True, timeout=120)
                destino.write_text(r.stdout + r.stderr, encoding="utf-8")
                stacks.append(destino.name)
            if time.time() - inicio > limite:
                self.matar()
                return {"segundos": None, "morto_apos_s": limite, "jstacks": stacks}
        fim = time.time()
        time.sleep(0.5)
        marcas = self.historico[n:]
        salvando = next((t for t, x in marcas if "Saving worlds" in x), None)
        salvo = next((t for t, x in reversed(marcas) if re.search(r"All dimensions are saved|ThreadedAnvilChunkStorage: All", x)), None)
        return {"segundos": round(fim - inicio, 1), "codigo": self.p.returncode,
                "de_saving_worlds_ate_salvo_s": round(salvo - salvando, 1) if salvando and salvo else None,
                "de_saving_worlds_ate_sair_s": round(fim - salvando, 1) if salvando else None, "jstacks": stacks}

    def matar(self):
        if self.p.poll() is None:
            os.killpg(self.p.pid, 9)
            self.p.wait(60)
