"""Backup offline da instância dedicada. Restauração sempre em pasta nova."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path, PurePosixPath
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

DATA = ("world", "config", "defaultconfigs", "kubejs", "server.properties",
        "whitelist.json", "ops.json", "banned-ips.json", "banned-players.json",
        "user_jvm_args.txt", "server-lock.json")


@contextmanager
def offline(world):
    # O Minecraft mantém um bloqueio de escrita enquanto o mundo está aberto.
    with (world / "session.lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.lockf(stream, fcntl.LOCK_EX | fcntl.LOCK_NB, 0, 0, os.SEEK_SET)
        yield


def save(root, archive):
    if not (root / "world/level.dat").is_file():
        raise ValueError("Mundo world ausente")
    props = (root / "server.properties").read_text(encoding="latin1")
    if "level-name=world" not in props.splitlines():
        raise ValueError("Use apenas com level-name=world")
    if archive.is_relative_to(root):
        raise ValueError("Salve fora da instância")
    with offline(root / "world"), ZipFile(archive, "x", ZIP_DEFLATED) as out:
        for name in DATA:
            base = root / name
            if base.is_symlink():
                raise ValueError(f"Link não suportado: {base}")
            for path in sorted(base.rglob("*")) if base.is_dir() else [base]:
                if path.is_symlink():
                    raise ValueError(f"Link não suportado: {path}")
                if (path.is_file() or path.is_dir()) and path.name not in ("session.lock", ".DS_Store"):
                    out.write(path, path.relative_to(root))
    with ZipFile(archive) as check:
        if check.testzip():
            raise ValueError("Backup corrompido")


def restore(root, archive):
    with ZipFile(archive) as src:
        src.getinfo("world/level.dat")
        src.getinfo("server.properties")
        for name in src.namelist():
            path = PurePosixPath(name)
            if (not path.parts or path.parts[0] not in DATA or ".." in path.parts
                    or ":" in name or "\\" in name or name.rstrip("/") != path.as_posix()):
                raise ValueError(f"Caminho inválido: {name}")
        root.mkdir()
        for name in src.namelist():
            dest = root / name
            if name.endswith("/"):
                dest.mkdir(parents=True, exist_ok=True)
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            with src.open(name) as source, dest.open("xb") as target:
                shutil.copyfileobj(source, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["save", "restore"])
    parser.add_argument("instance", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        (save if args.action == "save" else restore)(args.instance.resolve(), args.archive.resolve())
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Falha. Confira se o servidor está parado e o destino é novo. {exc}\n")
    print("OK", args.action, args.instance, args.archive)
