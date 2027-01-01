#!/usr/bin/env python3
"""Valida, exporta e prepara o núcleo fixado do Project Ascension."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
from tempfile import NamedTemporaryFile
from urllib.parse import quote
from urllib.request import Request, urlopen
from zipfile import ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "pack"
DIST = ROOT / "dist"
DISTANT_HORIZONS = "uCdwusMi"
IRIS = "YL57xq9U"
IRIS_FLW = "ndHYMY2K"
PROFILES = {
    "core": {DISTANT_HORIZONS},
    "visual": set(),
    "fallback": {DISTANT_HORIZONS, IRIS, IRIS_FLW},
}
SHADERS = "shaderpacks"
FOLDERS = {"mods": ".jar", SHADERS: ".zip"}
EXPERIMENTAL_PROFILE = "cosmonautics"
EXPERIMENTAL_MODS = {
    "uXXizFIs", "aC3cM3Vq", "CwZ8q37q", "lhGA9TYQ", "oWaK0Q19", "mva5q4qZ",
    "LNytGWDc", "u6dRKJwZ", "umyGl7zF", "7tEfOcA7", "sk9knFPE", "T9PomCSv",
    "AANobbMI", "ftb-chunks-neoforge", "ftb-library-neoforge",
    "ftb-quests-neoforge", "ftb-teams-neoforge", "ftb-ultimine-neoforge",
    "ftb-xmod-compat-neoforge",
}
SIDES = ("client", "server")


def require(condition, message):
    if not condition:
        raise ValueError(message)


MATERIALS = "config/neovitae/materials.json"


def catalog_hash(path):
    data = json.loads(path.read_bytes())
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def check_catalog(root, expected):
    path = root / MATERIALS
    require(path.resolve() == path and path.is_file() and catalog_hash(path) == expected,
            f"Catálogo Neo Vitae divergente em {path}. Preserve o original e o save. "
            "Use uma cópia nova para o multiplayer e reconcilie os itens antes de migrar.")


def describe(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def folder_of(artifact):
    return artifact.get("folder", "mods")


def check_artifact(artifact, algorithms):
    folder = folder_of(artifact)
    require(folder in FOLDERS, f"Pasta desconhecida: {folder}")
    require(
        re.fullmatch(r"[a-zA-Z0-9_.+\- ()\[\]']+", artifact["filename"])
        and artifact["filename"].endswith(FOLDERS[folder])
        and ".." not in artifact["filename"]
        and not artifact["filename"].startswith("."),
        f"Nome de arquivo inválido em {folder}: {artifact['filename']}",
    )
    require(type(artifact["size"]) is int and artifact["size"] > 0, "Tamanho inválido")
    require(set(artifact["hashes"]) == set(algorithms), "Algoritmos de hash incorretos")
    for algorithm in algorithms:
        length = hashlib.new(algorithm).digest_size * 2
        require(
            re.fullmatch(rf"[0-9a-f]{{{length}}}", artifact["hashes"][algorithm]),
            f"Hash {algorithm} inválido: {artifact['filename']}",
        )


def load_lock():
    lock = json.loads((PACK / "lock.json").read_text(encoding="utf-8"))
    catalog = json.loads((PACK / "catalog.json").read_text(encoding="utf-8"))
    require(lock["schema"] == catalog["schema"] == 1, "Esquema desconhecido")
    platform = lock["platform"]
    loader = platform["neoforge"]
    require(
        platform["minecraft"] == "1.21.1" and platform["loader"] == "neoforge"
        and re.fullmatch(r"21\.1\.\d+", loader) and platform["java_major"] == 21,
        "Plataforma fora do alvo do projeto",
    )
    installer = platform["installer"]
    check_artifact(installer, ("sha1", "sha256"))
    installer_name = f"neoforge-{loader}-installer.jar"
    maven = "https://maven.neoforged.net/releases/net/neoforged/neoforge"
    require(
        installer["filename"] == installer_name
        and installer["url"] == f"{maven}/{loader}/{installer_name}",
        "Instalador não corresponde à versão oficial do NeoForge",
    )

    entries = {entry["project_id"]: entry for entry in catalog["mods"]}
    mods = {mod["project_id"]: mod for mod in lock["mods"]}
    require(len(entries) == len(catalog["mods"]), "Projeto duplicado no catálogo")
    require(len(mods) == len(lock["mods"]), "Projeto duplicado no lock")
    require(
        set(mods) == {key for key, entry in entries.items() if entry["status"] == "resolved"},
        "Catálogo e lock divergem",
    )
    filenames = {mod["filename"].casefold() for mod in mods.values()}
    require(len(filenames) == len(mods), "Nome de JAR duplicado")

    for project, mod in mods.items():
        check_artifact(mod, ("sha1", "sha512"))
        provider = entries[project]["provider"]
        version = mod["version_id"]
        if provider == "ftb-maven":
            require(re.fullmatch(r"ftb-[a-z-]+-neoforge", project), "Projeto FTB inválido")
            require(re.fullmatch(r"[0-9.]+", version) and mod["version"] == version, "Versão FTB inválida")
            require(mod["file_id"] == f"dev.ftb.mods:{project}:{version}", "Coordenada FTB inválida")
            require(mod["filename"] == f"{project}-{version}.jar", "JAR FTB inválido")
            base = f"https://maven.ftb.dev/releases/dev/ftb/mods/{project}/{version}/"
        elif provider == "curseforge":
            require(re.fullmatch(r"\d+", project), f"Projeto CurseForge inválido: {project}")
            require(re.fullmatch(r"\d+", mod["file_id"]), f"Arquivo CurseForge inválido: {project}")
            fid = mod["file_id"]
            base = f"https://mediafilez.forgecdn.net/files/{fid[:-3]}/{int(fid[-3:])}/"
        elif provider == "github":
            require(
                re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", project),
                f"Repositório GitHub inválido: {project}",
            )
            require(bool(version), f"Tag GitHub inválida: {project}")
            base = f"https://github.com/{project}/releases/download/{quote(version)}/"
        else:
            require(provider == "modrinth", f"Fonte desconhecida: {project}")
            for identifier in (project, version, mod["file_id"]):
                require(re.fullmatch(r"[a-zA-Z0-9]{8}", identifier), f"ID inválido: {identifier}")
            base = f"https://cdn.modrinth.com/data/{project}/versions/{version}/"
        require(mod["url"] == base + quote(mod["filename"]), f"URL inválida: {project}")
        sides = set(mod["sides"])
        require(sides and sides <= set(SIDES), f"Lados incorretos: {project}")
        require(folder_of(mod) == "mods" or (provider == "modrinth" and sides == {"client"}),
                f"Pacote de shader deve vir do Modrinth e ficar só no cliente: {project}")
        override_reason = mod.get("side_override_reason")
        for side in SIDES:
            upstream = mod["upstream_environment"][side]
            require(
                upstream in ("required", "optional", "unsupported", "unknown"),
                f"Lado inválido: {project}",
            )
            if upstream == "unknown":
                require(
                    isinstance(override_reason, str) and bool(override_reason.strip()),
                    f"Justificativa ausente para ambiente unknown: {project}/{side}",
                )
            elif upstream == "required":
                require(side in sides, f"Lado contraria metadados do projeto: {project}/{side}")
            elif upstream == "unsupported" and side in sides:
                require(
                    side == "client" and "server" in sides
                    and isinstance(override_reason, str) and bool(override_reason.strip()),
                    f"Lado contraria metadados do projeto: {project}/{side}",
                )
    return lock


def check_minimum(target, constraint):
    # Os manifestos FTB fixados usam limites inferiores inclusivos.
    minimum = re.fullmatch(r"\[(\d+(?:\.\d+)*),\)", constraint)
    installed = re.match(r"\d+(?:\.\d+)*", target["version"])
    require(minimum and installed, f"Faixa ou versão desconhecida: {constraint}")
    require(
        tuple(map(int, installed[0].split("."))) >= tuple(map(int, minimum[1].split("."))),
        f"{target['filename']} não satisfaz {constraint}",
    )


def select_profile(lock, profile):
    if profile == EXPERIMENTAL_PROFILE:
        mods = {mod["project_id"]: mod for mod in lock["mods"]
                if mod["project_id"] in EXPERIMENTAL_MODS}
        require(set(mods) == EXPERIMENTAL_MODS, "Base do sandbox incompleta")
        cosmo = json.loads((PACK / "experimental/cosmonautics.json").read_text(encoding="utf-8"))
        check_artifact(cosmo, ("sha1", "sha512"))
        expected = f"https://cdn.modrinth.com/data/micg1iTH/versions/ra9FEsE4/{quote(cosmo['filename'])}"
        require(cosmo["project_id"] == "micg1iTH" and cosmo["version_id"] == "ra9FEsE4"
                and cosmo["url"] == expected and set(cosmo["sides"]) == set(SIDES),
                "Artefato do sandbox divergente")
        mods[cosmo["project_id"]] = cosmo
    else:
        mods = {mod["project_id"]: mod for mod in lock["mods"]
                if mod["project_id"] not in PROFILES[profile]}
        if IRIS not in mods:
            mods = {project: mod for project, mod in mods.items() if folder_of(mod) != SHADERS}
    for project, mod in mods.items():
        for dependency in mod["dependencies"]:
            kind = dependency["dependency_type"]
            target = mods.get(dependency["project_id"])
            if kind == "optional" and not target:
                continue
            if kind not in ("required", "optional"):
                continue
            sides = set(dependency.get("sides", mod["sides"]))
            require(
                target and (kind == "optional" or sides <= set(target["sides"]))
                and dependency["version_id"] in (None, target["version_id"]),
                f"Dependência ausente ou divergente: {project}",
            )
            if dependency.get("version_range"):
                check_minimum(target, dependency["version_range"])
    version = lock["version"].removesuffix("-core")
    return {**lock, "version": f"{version}-{profile}", "name": f"{lock['name']} ({profile})",
            "mods": list(mods.values())}


def iter_tree(base_dir):
    if not base_dir.is_dir():
        return
    for path in sorted(base_dir.rglob("*")):
        if path.is_file() and path.name != ".DS_Store":
            yield path, path.relative_to(base_dir)


def configs(profile):
    for path, rel in iter_tree(PACK / "config"):
        yield path, rel


def overrides(profile, side):
    if profile == EXPERIMENTAL_PROFILE:
        yield from iter_tree(PACK / "experimental" / profile / "common")
        yield from iter_tree(PACK / "experimental" / profile / side)
        return
    for source, rel in configs(profile):
        yield source, Path("config") / rel
    for source, rel in iter_tree(PACK / "kubejs"):
        if side == "server" and rel.parts[0] == "client_scripts":
            continue
        yield source, Path("kubejs") / rel
    if side == "client":
        for source, rel in iter_tree(PACK / "schematics"):
            yield source, Path("schematics") / rel
        yield from iter_tree(PACK / "client-overrides" / "common")
        yield from iter_tree(PACK / "client-overrides" / profile)
    else:
        yield from iter_tree(PACK / "server-overrides")


def local_folder(folder):
    require(folder.resolve() == folder, f"Pasta local redirecionada: {folder}")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def verify_file(artifact, path):
    require(path.is_file() and not path.is_symlink(), f"Arquivo ausente ou redirecionado: {path}")
    require(path.stat().st_size == artifact["size"], f"Tamanho divergente: {path.name}")
    for algorithm, expected in artifact["hashes"].items():
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, algorithm).hexdigest()
        require(actual == expected, f"Hash {algorithm} divergente: {path.name}")


def download(artifact, path):
    if path.exists() or path.is_symlink():
        verify_file(artifact, path)
        return
    request = Request(artifact["url"], headers={"User-Agent": "Project-Ascension/0.9.1 (local pack)"})
    stream = NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False)
    temporary = Path(stream.name)
    try:
        with stream, urlopen(request, timeout=30) as response:
            shutil.copyfileobj(response, stream)
        verify_file(artifact, temporary)
        try:
            path.hardlink_to(temporary)
        except FileExistsError:
            verify_file(artifact, path)
    finally:
        temporary.unlink(missing_ok=True)


def files_for(lock, side):
    return [mod for mod in lock["mods"] if side in mod["sides"]]


def describe_count(files):
    shaders = sum(folder_of(mod) == SHADERS for mod in files)
    return f"{len(files) - shaders} mods" + (f" e {shaders} pacotes de shader" if shaders else "")


def inspect_instance(lock, side, prepare, profile, versioned=False):
    local = DIST / (lock["version"] if versioned else profile)
    mods_dir = local_folder(local / side / "mods")
    mods = files_for(lock, side)
    # O jogador pode ter outros shaders; só os JARs de mod são conferidos contra intrusos.
    for folder in {folder_of(mod) for mod in mods}:
        local_folder(local / side / folder)
    expected = {mod["filename"] for mod in mods}
    extras = sorted(
        path.name for path in mods_dir.iterdir()
        if path.suffix.lower() == ".jar" and path.name not in expected
    )
    require(not extras, f"JARs fora do lock em {mods_dir}: {', '.join(extras)}")
    for mod in mods:
        path = local / side / folder_of(mod) / mod["filename"]
        if prepare:
            cached = DIST / profile / side / folder_of(mod) / mod["filename"]
            if versioned and not path.exists() and cached.is_file():
                verify_file(mod, cached)
                with cached.open("rb") as source, path.open("xb") as target:
                    shutil.copyfileobj(source, target)
            download(mod, path)
        else:
            verify_file(mod, path)
    if profile in PROFILES and (mods_dir.parent / MATERIALS).exists():
        check_catalog(mods_dir.parent, catalog_hash(PACK / MATERIALS))
    for source, rel in overrides(profile, side):
        destination = mods_dir.parent / rel
        require(destination.resolve() == destination, f"Arquivo redirecionado: {destination}")
        if prepare and not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(source.read_bytes())
        require(destination.is_file(), f"Arquivo ausente: {destination}")
        # O KubeJS completa os arquivos de kubejs/config ao abrir o jogo; o texto muda, a escolha do pack fica.
        if rel.parts[0] in ("kubejs", "schematics") and rel.parts[:2] != ("kubejs", "config"):
            require(destination.read_bytes() == source.read_bytes(), f"Arquivo desatualizado: {rel}")
    if side == "server":
        installer = lock["platform"]["installer"]
        path = local_folder(local / "downloads") / installer["filename"]
        if prepare:
            download(installer, path)
        else:
            verify_file(installer, path)
    print(f"{side}: {describe_count(mods)} validados em {mods_dir.parent.relative_to(ROOT)}")


def zip_entry(name):
    # Keep the same origin and permissions in ZIP headers on Windows and Unix.
    entry = ZipInfo(name)
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    return entry


def build(lock, profile):
    local_folder(DIST)
    platform = lock["platform"]
    index = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": lock["version"],
        "name": lock["name"],
        "summary": lock.get("summary", "Fase 2 — tech e mundo básico."),
        "dependencies": {"minecraft": platform["minecraft"], "neoforge": platform["neoforge"]},
        "files": [
            {
                "path": f"{folder_of(mod)}/{mod['filename']}",
                "hashes": mod["hashes"],
                "env": {
                    side: "required" if side in mod["sides"] else "unsupported" for side in SIDES
                },
                "downloads": [mod["url"]],
                "fileSize": mod["size"],
            }
            for mod in lock["mods"]
        ],
    }
    archive = DIST / f"project-ascension-{lock['version']}.mrpack"
    server_lock = DIST / f"server-lock-{profile}.json"
    server = DIST / f"project-ascension-{lock['version']}-server.zip"
    checksums = DIST / f"SHA256-{profile}.txt"
    for path in (archive, server_lock, server, checksums):
        require(not path.is_symlink(), f"Saída redirecionada: {path}")
    with ZipFile(archive, "w") as bundle:
        bundle.writestr(zip_entry("modrinth.index.json"), describe(index))
        for source, rel in overrides(profile, "client"):
            bundle.writestr(zip_entry(f"overrides/{rel.as_posix()}"), source.read_bytes())
        props = (PACK / "experimental" / profile / "server/server.properties"
                 if profile == EXPERIMENTAL_PROFILE else PACK / "server-overrides/server.properties")
        bundle.writestr(zip_entry("server-overrides/server.properties"), props.read_bytes())
    server_data = {**lock, "mods": files_for(lock, "server")}
    if profile in PROFILES:
        server_data["neovitae_sha256"] = catalog_hash(PACK / MATERIALS)
    server_lock.write_bytes(describe(server_data).encode())
    with ZipFile(server, "w") as bundle:
        bundle.writestr(zip_entry("server-lock.json"), server_lock.read_bytes())
        for source, rel in overrides(profile, "server"):
            bundle.writestr(zip_entry(rel.as_posix()), source.read_bytes())
        for name in ("tools/install_server.py", "tools/pack.py", "tools/backup.py",
                     "SERVIDOR.md", "CHANGELOG.md"):
            bundle.writestr(zip_entry(name), (ROOT / name).read_bytes())
    lines = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}"
             for path in (archive, server, server_lock)]
    checksums.write_bytes(("\n".join(lines) + "\n").encode())
    print(f"Exportados {archive.name}, {server.name}, {server_lock.name} e {checksums.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=(*PROFILES, EXPERIMENTAL_PROFILE), default="core")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="Valida catálogo e lock sem rede")
    commands.add_parser("build", help="Gera cliente, servidor, lock e checksums sem rede")
    for command, help_text in (
        ("prepare", "Prepara uma instância isolada a partir do lock"),
        ("verify", "Confere os arquivos de uma instância sem rede"),
    ):
        subparser = commands.add_parser(command, help=help_text)
        subparser.add_argument("side", choices=SIDES + ("both",))
        subparser.add_argument("--versioned", action="store_true",
                               help="Usa dist/<versão>-<perfil> para preservar instâncias anteriores")
    args = parser.parse_args()

    try:
        lock = select_profile(load_lock(), args.profile)
        if args.command == "check":
            print(f"Catálogo e lock válidos ({describe_count(lock['mods'])})")
        elif args.command == "build":
            build(lock, args.profile)
        else:
            for side in SIDES if args.side == "both" else (args.side,):
                inspect_instance(lock, side, prepare=args.command == "prepare",
                                 profile=args.profile, versioned=args.versioned)
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"Erro: {error}\n")


if __name__ == "__main__":
    main()
