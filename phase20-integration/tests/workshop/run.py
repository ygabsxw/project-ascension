"""Build and run the JEI, Powah and AE2 probe on a marked local client copy."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("profile", type=Path)
parser.add_argument("--install", type=Path, required=True, help="Installed Minecraft launcher libraries and assets")
parser.add_argument("--java", required=True)
parser.add_argument("--world", default="crafts")
parser.add_argument("--heap", default="6656M")
parser.add_argument("--build-only", action="store_true", help="Compile a probe for a disposable dedicated server")
args = parser.parse_args()
profile = args.profile.resolve(strict=True)
install = args.install.resolve(strict=True)
world = profile / "saves" / args.world
if (not (profile / "F21_DISPOSABLE").is_file() or not (world / "level.dat").is_file()
        or not world.resolve().is_relative_to(profile / "saves") or profile.is_relative_to(install)):
    parser.error("Use uma cópia marcada F21_DISPOSABLE com o mundo indicado dentro de saves/.")

mc_version, neo_version = "1.21.1", "neoforge-21.1.269"
libraries = install / "libraries"
source = Path(__file__).resolve().parent


def metadata(version):
    return json.loads((install / "versions" / version / f"{version}.json").read_text())


mc, neo = metadata(mc_version), metadata(neo_version)


def allowed(rules):
    active = not rules
    for rule in rules or ():
        os_rule = rule.get("os", {})
        if os_rule.get("name", "osx") == "osx" and os_rule.get("arch", "arm64") in ("arm64", "aarch64"):
            active = rule["action"] == "allow"
    return active


classpath = []
for lib in mc["libraries"] + neo["libraries"]:
    artifact = lib.get("downloads", {}).get("artifact", {}).get("path")
    if artifact and allowed(lib.get("rules", [])) and (libraries / artifact).is_file():
        classpath.append(libraries / artifact)
classpath = list(dict.fromkeys(classpath))
client = list(libraries.glob("net/minecraft/client/1.21.1-*/*-srg.jar"))
patched = list(libraries.glob("net/neoforged/neoforge/21.1.269/*-client.jar"))
if len(client) != 1 or len(patched) != 1:
    parser.error("Bibliotecas MCP/NeoForge da versão do pacote ausentes ou duplicadas.")
mods = profile / "mods"
dependencies = [next(mods.glob(prefix + "*.jar")) for prefix in (
    "ascension-core-", "appliedenergistics2-", "chapters-", "jei-1.21.1-", "Powah-",
)]

with TemporaryDirectory(dir=profile) as tmp:
    classes = Path(tmp)
    universal = libraries / "net/neoforged/neoforge/21.1.269/neoforge-21.1.269-universal.jar"
    compile_path = [*classpath, universal, *patched, *client, *dependencies]
    compiled = subprocess.run(["javac", "--release", "21", "-proc:none", "-encoding", "UTF-8",
                              "-classpath", os.pathsep.join(map(str, compile_path)), "-d", str(classes),
                              *map(str, sorted(source.glob("*.java")))])
    if compiled.returncode:
        raise SystemExit(compiled.returncode)
    with ZipFile(mods / "workshop-probe.jar", "w") as jar:
        for path in classes.rglob("*.class"):
            jar.write(path, path.relative_to(classes))
        jar.write(source / "META-INF/neoforge.mods.toml", "META-INF/neoforge.mods.toml")

if args.build_only:
    raise SystemExit(0)

natives = install / "natives" / neo_version
if not natives.is_dir():
    natives = install / "natives" / mc_version


def resolve(arg):
    return (arg.replace("${library_directory}", str(libraries))
            .replace("${classpath_separator}", os.pathsep)
            .replace("${version_name}", neo_version)
            .replace("${natives_directory}", str(natives)))


command = [
    args.java, "-XstartOnFirstThread", "-XX:+UseStringDeduplication", "-Xms2G", f"-Xmx{args.heap}",
    f"-Djava.library.path={natives}", f"-Dascension.workshop.world={args.world}", *map(resolve, neo["arguments"]["jvm"]),
    "-cp", os.pathsep.join(map(str, classpath)), neo["mainClass"],
    "--username", "WorkshopQA", "--uuid", "e9fd50f4-a3f3-48e8-936e-d289da2be0cb",
    "--accessToken", "0", "--userType", "msa", "--version", neo_version, "--versionType", "release",
    "--assetsDir", str(install / "assets"), "--assetIndex", mc["assets"], "--gameDir", str(profile),
    "--width", "1060", "--height", "680",
    *neo["arguments"]["game"],
]
with (profile / "workshop.log").open("w") as log:
    launched = subprocess.run(command, cwd=profile, stdout=log, stderr=subprocess.STDOUT, timeout=900)

if launched.returncode or "WORKSHOP COMPLETE OK" not in (profile / "workshop.log").read_text(errors="replace"):
    raise SystemExit("Ensaio incompleto. Consulte workshop.log.")
