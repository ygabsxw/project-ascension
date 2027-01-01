"""Aplica um perfil gráfico do Project Ascension com o jogo fechado."""
import argparse
import difflib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import tomllib
from typing import NamedTuple


class Video(NamedTuple):
    render: int
    fps: int
    mipmap: int
    sodium_threads: int
    dh_radius: int
    dh_threads: int


PROFILES = {
    "mac-apple-silicon": {
        "performance": Video(6, 60, 2, 2, 48, 2),
        "balanced": Video(8, 60, 2, 2, 64, 2),
        "quality": Video(10, 60, 3, 2, 80, 2),
    },
    "windows-gtx1650super": {
        "performance": Video(6, 60, 2, 2, 48, 2),
        "balanced": Video(8, 60, 3, 2, 64, 2),
        "quality": Video(10, 60, 4, 2, 64, 2),
    },
    "windows-rtx4070-laptop": {
        "performance": Video(8, 60, 3, 3, 64, 2),
        "balanced": Video(10, 90, 4, 3, 80, 2),
        "quality": Video(12, 90, 4, 4, 96, 2),
    },
    "windows-rtx5060": {
        "performance": Video(8, 60, 3, 3, 64, 2),
        "balanced": Video(12, 120, 4, 4, 96, 2),
        "quality": Video(14, 120, 4, 4, 112, 3),
    },
}
MAKEUP = "MakeUp-UltraFast-9.6c.zip"
REIMAGINED = "ComplementaryReimagined_r5.10.1.zip"
UNBOUND = "ComplementaryUnbound_r5.10.1.zip"
SODIUM = "config/sodium-options.json"
DH = "config/DistantHorizons.toml"
IRIS = "config/iris.properties"
PARTICULAR = "config/particular-common.toml"
LEAVES = {"general.enabledEffects": {"fallingLeaves": "false"}}


def shader_for(machine, level):
    if machine == "mac-apple-silicon":
        if level == "quality":
            return REIMAGINED, "Low"
        return MAKEUP, "Shadowless Low" if level == "performance" else "Shadowless Medium"
    if level == "performance":
        return MAKEUP, "Shadowless Low"
    if machine == "windows-gtx1650super":
        return (MAKEUP, "Low") if level == "balanced" else (REIMAGINED, "Low")
    if level == "balanced":
        return REIMAGINED, "Medium"
    return UNBOUND, "Medium" if machine == "windows-rtx4070-laptop" else "High"


def local_file(instance, relative):
    path = instance / relative
    if path.resolve() != path or (path.exists() and not path.is_file()):
        raise ValueError(f"Arquivo redirecionado ou inválido: {relative}")
    return path


def patch_lines(original, separator, changes):
    newline = "\r\n" if "\r\n" in original else "\n"
    remaining = set(changes)
    lines = []
    for line in original.splitlines(keepends=True):
        content = line.rstrip("\r\n")
        key = content.partition(separator)[0]
        if separator in content and key in changes:
            line = f"{key}{separator}{changes[key]}{line[len(content):]}"
            remaining.discard(key)
        lines.append(line)
    updated = "".join(lines)
    for key in changes:
        if key in remaining:
            if updated and not updated.endswith(("\r", "\n")):
                updated += newline
            updated += f"{key}{separator}{changes[key]}{newline}"
    return updated


def patch_toml(original, changes, source):
    """Substitui campos escalares já gerados e preserva os demais bytes."""
    data = tomllib.loads(original)
    lines = original.splitlines(keepends=True)
    for table, fields in changes.items():
        section = data
        for key in table.split("."):
            section = section.get(key, {}) if isinstance(section, dict) else {}
        if not isinstance(section, dict) or fields.keys() - section.keys():
            raise ValueError(f"Configuração incompatível em {source}: {table}")

        current_table = ""
        updated = set()
        for index, line in enumerate(lines):
            header = re.match(r"^\s*\[([^\]]+)\]\s*(?:#.*)?$", line)
            if header:
                current_table = header[1]
            field = re.match(r"^([ \t]*)(\w+)([ \t]*=[ \t]*)([^#\r\n]*?)([ \t]*(?:#[^\r\n]*)?)(\r?\n)?$", line)
            if current_table != table or not field or field[2] not in fields:
                continue
            indent, name, equals, _, suffix, newline = field.groups()
            lines[index] = f"{indent}{name}{equals}{fields[name]}{suffix}{newline or ''}"
            updated.add(name)
        if updated != set(fields):
            raise ValueError(f"Formato de tabela incompatível em {source}: {table}")

    patched = "".join(lines)
    tomllib.loads(patched)
    return patched


def build_plan(instance, machine, level, stage_shader):
    mods = instance / "mods"
    if not mods.is_dir():
        raise ValueError("Indique a pasta da instância que contém mods/ e options.txt.")
    video = PROFILES[machine][level]
    plan = {}

    def read(relative):
        return local_file(instance, relative).read_bytes().decode("utf-8")

    def add(relative, original, updated):
        if original != updated:
            plan[relative] = (original, updated)

    original = read("options.txt")
    if not re.search(r"^version:3955\r?$", original, re.MULTILINE):
        raise ValueError("O options.txt precisa ser do Minecraft 1.21.1.")
    performance = level == "performance"
    options = {
        "renderDistance": str(video.render),
        "maxFps": str(video.fps),
        "mipmapLevels": str(video.mipmap),
        "entityDistanceScaling": "0.85" if performance else "1.0",
        "biomeBlendRadius": "1" if performance else "2",
        "particles": "1" if performance else "0",
    }
    add("options.txt", original, patch_lines(original, ":", options))

    original = read(SODIUM)
    sodium = json.loads(original)
    section = sodium.get("performance", {}) if isinstance(sodium, dict) else None
    if not isinstance(section, dict):
        raise ValueError("Formato do Sodium incompatível.")
    if section.get("chunk_builder_threads") != video.sodium_threads:
        sodium.setdefault("performance", {})["chunk_builder_threads"] = video.sodium_threads
        add(SODIUM, original, json.dumps(sodium, ensure_ascii=False, indent=2) + "\n")

    if any(mods.glob("DistantHorizons-3.5.0-*.jar")):
        original = read(DH)
        if tomllib.loads(original).get("_version") != 6:
            raise ValueError("Versão da configuração do Distant Horizons incompatível.")
        dh_options = {
            "common.worldGenerator": {"generatorPlan": '"DISABLED"'},
            "common.multiThreading": {"numberOfThreads": str(video.dh_threads)},
            "client.advanced.graphics.quality": {
                "lodChunkRenderDistanceRadius": str(video.dh_radius),
                "maxHorizontalResolution": '"FOUR_BLOCKS"' if performance else '"TWO_BLOCKS"',
            },
            "client.advanced.graphics.genericRendering": {"enableGenericRendering": "false"},
        }
        add(DH, original, patch_toml(original, dh_options, DH))

    if (
        (mods / "fallingleaves-1.21.1-2.6.0.jar").is_file()
        and (mods / "particular-1.21.1-NeoForge-1.6.3.jar").is_file()
        and local_file(instance, PARTICULAR).exists()
    ):
        original = read(PARTICULAR)
        add(PARTICULAR, original, patch_toml(original, LEAVES, PARTICULAR))

    if stage_shader:
        shader, _ = shader_for(machine, level)
        if not any(mods.glob("iris-neoforge-*.jar")):
            raise ValueError("A preparação do shader exige o Iris de core ou visual.")
        if not local_file(instance, f"shaderpacks/{shader}").is_file():
            raise ValueError(f"Pacote de shader ausente: {shader}")
        original = read(IRIS)
        add(IRIS, original, patch_lines(original, "=", {
            "enableShaders": "false",
            "shaderPack": shader,
        }))
    return plan


def apply_plan(instance, plan):
    backup = Path(tempfile.mkdtemp(prefix="backup-ajustes-", dir=instance))
    for name in plan:
        path = local_file(instance, name)
        if path.read_bytes() != plan[name][0].encode("utf-8"):
            raise ValueError(f"Arquivo mudou durante a operação: {name}")
        saved = backup / name
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, saved)

    print(f"Cópia das configurações originais em {backup}")
    for name, (_, updated) in plan.items():
        path = local_file(instance, name)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(updated.encode("utf-8"))
            shutil.copymode(path, temporary)
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instancia", type=Path, help="pasta com mods/ e options.txt")
    parser.add_argument("maquina", choices=PROFILES)
    parser.add_argument("perfil", choices=("performance", "balanced", "quality"))
    parser.add_argument("--preparar-shader", action="store_true",
                        help="seleciona o shader indicado e mantém o Iris desligado")
    parser.add_argument("--aplicar", action="store_true", help="grava após criar um backup")
    args = parser.parse_args()

    instance = args.instancia.resolve()
    try:
        plan = build_plan(instance, args.maquina, args.perfil, args.preparar_shader)
        for path, (before, after) in plan.items():
            for line in difflib.unified_diff(before.splitlines(), after.splitlines(),
                                             fromfile=path, tofile=path, n=0, lineterm=""):
                print(line)
        if args.aplicar and plan:
            apply_plan(instance, plan)
        elif not plan:
            print("Os ajustes deste perfil já estão aplicados.")
        else:
            print("Prévia. Use --aplicar com o jogo fechado para salvar os ajustes.")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Os ajustes não foram concluídos. {exc}\n")

    shader, preset = shader_for(args.maquina, args.perfil)
    print(f"Shader opcional: {shader} · nível {preset}. Se disponível, selecione o nível no Iris.")


if __name__ == "__main__":
    main()
