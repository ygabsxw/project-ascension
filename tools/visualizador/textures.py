"""Resolve block textures from the local CurseForge installation."""
import base64
import json
from pathlib import Path
import re
from zipfile import ZipFile


def load_textures(block_ids):
    root = Path.home() / "Documents/curseforge/minecraft"
    vanilla = root / "Install/versions/1.21.1/1.21.1.jar"
    current = Path(__file__).resolve().parents[2] / "dist/0.9.0-core/client/mods"
    mods = current if current.is_dir() else root / "Instances/Project Ascension 0.8.0 Core/mods"
    assets = {}
    for jar in (vanilla, *sorted(mods.glob("*.jar"))):
        if jar.is_file():
            with ZipFile(jar) as archive:
                for name in archive.namelist():
                    if name.startswith("assets/"):
                        assets[name] = jar

    def read(path):
        if path in assets:
            with ZipFile(assets[path]) as archive:
                return archive.read(path)
        return None

    def asset(identifier, directory, extension, namespace):
        if ":" in identifier:
            namespace, identifier = identifier.split(":", 1)
        return f"assets/{namespace}/{directory}/{identifier}.{extension}"

    def model(identifier, namespace, depth=0):
        if depth == 16:
            return {}
        raw = read(asset(identifier, "models", "json", namespace))
        if not raw:
            return {}
        entry = json.loads(raw)
        parent = entry.get("parent")
        textures = model(parent, "minecraft", depth + 1) if parent else {}
        namespace = identifier.split(":")[0] if ":" in identifier else namespace
        for key, value in entry.get("textures", {}).items():
            textures[key] = value if ":" in value or value.startswith("#") else f"{namespace}:{value}"
        return textures

    faces, images = {}, {}
    for block in sorted(block_ids):
        namespace, name = block.split(":")
        raw = read(asset(block, "blockstates", "json", namespace))
        candidates = re.findall(r'"model"\s*:\s*"([^"]+)"', raw.decode()) if raw else []
        textures = model(candidates[0], namespace) if candidates else {}
        for face, keys in {
            "top": ("up", "top", "end", "all", "texture", "particle", "side"),
            "side": ("side", "all", "wall", "texture", "particle", "top"),
            "front": ("front", "south", "north"),
        }.items():
            values = [textures.get(key) for key in keys]
            if face != "front":
                values += [f"{namespace}:block/{name}", *textures.values()]
            for value in values:
                seen = set()
                while value and value.startswith("#") and value not in seen:
                    seen.add(value)
                    value = textures.get(value[1:])
                if not value or value.startswith("#"):
                    continue
                path = asset(value, "textures", "png", namespace)
                if path not in images:
                    png = read(path)
                    if not png:
                        continue
                    images[path] = "data:image/png;base64," + base64.b64encode(png).decode()
                faces.setdefault(block, {})[face] = path
                break
    return {"faces": faces, "images": images}
