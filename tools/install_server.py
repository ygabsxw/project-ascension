"""Instalador do ZIP de servidor. Executar após extrair o pacote inteiro."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from pack import check_artifact, check_catalog, download, local_folder, require, verify_file

ROOT = Path(__file__).resolve().parent.parent


def install(verify):
    lock = json.loads((ROOT / "server-lock.json").read_text(encoding="utf-8"))
    if "neovitae_sha256" in lock:
        check_catalog(ROOT, lock["neovitae_sha256"])
    platform = lock["platform"]
    loader = platform["neoforge"]
    installer = platform["installer"]
    mods = local_folder(ROOT / "mods")
    expected = {mod["filename"] for mod in lock["mods"]}
    extras = {p.name for p in mods.iterdir() if p.suffix.lower() == ".jar"} - expected
    require(not extras, f"Mods fora do lock: {sorted(extras)}")
    action = verify_file if verify else download
    require(len(expected) == len(lock["mods"]), "Mod duplicado")
    for mod in lock["mods"]:
        check_artifact(mod, ("sha1", "sha512"))
        require("server" in mod["sides"], f"Mod exclusivo de cliente: {mod['filename']}")
        action(mod, mods / mod["filename"])
    check_artifact(installer, ("sha1", "sha256"))
    jar = local_folder(ROOT / "downloads") / installer["filename"]
    action(installer, jar)
    print(f"{lock['version']}: {len(expected)} mods e instalador NeoForge {loader} verificados")
    if verify:
        return
    java = subprocess.run(["java", "-version"], capture_output=True, text=True, check=True)
    require(re.search(r'version "21[."]', java.stderr + java.stdout), "Use Java 21 no PATH")
    args = ROOT / "libraries/net/neoforged/neoforge" / loader
    files = [args / "unix_args.txt", args / "win_args.txt", ROOT / "run.sh", ROOT / "run.bat"]
    if not all(path.is_file() for path in files):
        subprocess.run(["java", "-jar", str(jar), "--installServer", "."], cwd=ROOT, check=True)
    require(all(path.is_file() for path in files), "Instalação incompleta do NeoForge")
    print("Leia SERVIDOR.md para configurar memória, EULA e acesso.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify", action="store_true", help="Conferir mods e instalador sem rede")
    try:
        install(cli.parse_args().verify)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Falha na instalação: {exc}")
