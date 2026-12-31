"""Monta em dist/ram o cliente, o servidor local descartável e a sonda. Rodar depois de `pack.py prepare both`.

Uso: python3 tests/desempenho/ram/preparar.py
"""
import hashlib
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

from medir import permitido

RAIZ = Path(__file__).resolve().parents[3]
DIST = RAIZ / "dist" / "ram"
LAUNCHER = DIST / "launcher"
MC = "1.21.1"
NEO = "21.1.269"


def baixa(url, destino, sha1=None):
    if destino.is_file() and (not sha1 or hashlib.sha1(destino.read_bytes()).hexdigest() == sha1):
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    for tentativa in range(5):
        try:
            with urlopen(url, timeout=60) as resposta:
                dados = resposta.read()
            assert not sha1 or hashlib.sha1(dados).hexdigest() == sha1, url
            destino.write_bytes(dados)
            return
        except OSError:
            if tentativa == 4:
                raise


def assets():
    manifesto = DIST / "manifesto.json"
    baixa("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json", manifesto)
    versao = next(v for v in json.loads(manifesto.read_text())["versions"] if v["id"] == MC)
    descritor = LAUNCHER / "versions" / MC / f"{MC}.json"
    baixa(versao["url"], descritor, versao["sha1"])
    dados = json.loads(descritor.read_text())
    # O instalador do NeoForge traz só as bibliotecas dele; as do jogo são do lançador.
    bibliotecas = [b["downloads"]["artifact"] for b in dados["libraries"] if permitido(b.get("rules"))]
    with ThreadPoolExecutor(16) as fila:
        list(fila.map(lambda a: baixa(a["url"], LAUNCHER / "libraries" / a["path"], a["sha1"]), bibliotecas))
    indice = dados["assetIndex"]
    caminho = LAUNCHER / "assets" / "indexes" / f"{indice['id']}.json"
    baixa(indice["url"], caminho, indice["sha1"])
    objetos = {o["hash"] for o in json.loads(caminho.read_text())["objects"].values()}
    with ThreadPoolExecutor(16) as fila:
        list(fila.map(lambda h: baixa(f"https://resources.download.minecraft.net/{h[:2]}/{h}",
                                      LAUNCHER / "assets" / "objects" / h[:2] / h, h), objetos))


def liga_mods(origem, destino):
    destino.mkdir(parents=True, exist_ok=True)
    for jar in origem.glob("*.jar"):
        if not (destino / jar.name).exists():
            (destino / jar.name).symlink_to(jar)


def principal():
    DIST.mkdir(parents=True, exist_ok=True)
    instalador = next((RAIZ / "dist/core/downloads").glob("*installer.jar"))
    LAUNCHER.mkdir(exist_ok=True)
    perfis = LAUNCHER / "launcher_profiles.json"
    if not perfis.exists():
        perfis.write_text('{"profiles":{}}')
    if not (LAUNCHER / "versions" / f"neoforge-{NEO}").is_dir():
        subprocess.run(["java", "-jar", str(instalador), "--installClient", str(LAUNCHER)], check=True,
                       cwd=DIST, stdout=subprocess.DEVNULL)
    assets()

    servidor = DIST / "servidor-base"
    if not (servidor / "libraries").is_dir():
        origem = RAIZ / "dist/core/server"
        shutil.copytree(origem, servidor, ignore=shutil.ignore_patterns("mods"), dirs_exist_ok=True)
        subprocess.run(["java", "-jar", str(instalador), "--installServer", str(servidor)], check=True,
                       cwd=DIST, stdout=subprocess.DEVNULL)
    liga_mods(RAIZ / "dist/core/server/mods", servidor / "mods")
    (servidor / "eula.txt").write_text("eula=true\n")  # teste local, autorizado pelo dono
    (servidor / "server.properties").write_text(
        "online-mode=false\nserver-ip=127.0.0.1\nserver-port=25565\nview-distance=6\nsimulation-distance=4\n"
        "max-tick-time=-1\nspawn-protection=0\nlevel-seed=ascension-ram\nenforce-secure-profile=false\n"
        "difficulty=peaceful\nspawn-monsters=false\n")

    cliente = DIST / "cliente-base"
    shutil.copytree(RAIZ / "dist/core/client", cliente, ignore=shutil.ignore_patterns("mods"), dirs_exist_ok=True)
    liga_mods(RAIZ / "dist/core/client/mods", cliente / "mods")
    jei = next((cliente / "mods").glob("jei-*.jar"))
    subprocess.run(["sh", str(RAIZ / "tests/desempenho/sonda/montar.sh"), str(LAUNCHER / "libraries"),
                    str(jei.resolve()), str(cliente / "mods/zz-sonda.jar")], check=True)
    opcoes = cliente / "options.txt"
    texto = opcoes.read_text()
    for linha in ("onboardAccessibility:false", "skipMultiplayerWarning:true", "tutorialStep:none",
                  "pauseOnLostFocus:false", "joinedFirstServer:true"):
        if linha.split(":")[0] + ":" not in texto:
            texto += linha + "\n"
    opcoes.write_text(texto)
    print("PRONTO")


if __name__ == "__main__":
    principal()
