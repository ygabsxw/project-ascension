"""Resolve block textures from the local CurseForge installation."""
from functools import lru_cache
from io import BytesIO
import base64
import json
from pathlib import Path
import re
from zipfile import ZipFile


def load_textures(block_ids):
    root = Path.home() / "Documents/curseforge/minecraft"
    vanilla = root / "Install/versions/1.21.1/1.21.1.jar"
    current = Path(__file__).resolve().parents[2] / "dist/0.9.1-core/client/mods"
    core = Path(__file__).resolve().parents[2] / "dist/p17/final/client/mods"
    mods = core if core.is_dir() else current if current.is_dir() else root / "Instances/Project Ascension 0.8.0 Core/mods"
    assets = {}
    namespaces = {b.partition(":")[0] for b in block_ids}

    def index(archive,source):
        for name in archive.namelist():
            if name.startswith("assets/") and name.split("/")[1] in namespaces:
                assets[name] = source
            elif isinstance(source,Path) and name.startswith("META-INF/jarjar/") and name.endswith(".jar"):
                with ZipFile(BytesIO(archive.read(name))) as inner:
                    index(inner,(source,name))

    for jar in (vanilla, *sorted(mods.glob("*.jar"))):
        if jar.is_file():
            with ZipFile(jar) as archive:
                index(archive,jar)

    @lru_cache(maxsize=8)
    def opened(jar):
        if isinstance(jar,tuple):
            return ZipFile(BytesIO(opened(jar[0]).read(jar[1])))
        return ZipFile(jar)

    @lru_cache(maxsize=4096)
    def read(path):
        if path in assets:
            return opened(assets[path]).read(path)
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

    # Custom loaders and block entity renderers have no ordinary model JSON.
    # Use their own local surfaces as an approximation, never bundled assets.
    special = {
        "ae2:drive": "drive/drive_front",
        "ae2:quartz_glass": "glass/quartz_glass_a",
        "aeronautics:andesite_propeller": "propeller",
        "aeronautics:white_envelope": "envelope_block/envelope_white",
        "offroad:wheel_mount": "suspension_0",
        "simulated:docking_connector": "dock",
        "simulated:altitude_sensor": "altitude_sensor/altitude_sensor_base_unpowered",
        "minecraft:cauldron": "cauldron_side",
        "minecraft:water_cauldron": "cauldron_side",
    }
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
            prefix=f"{namespace}:block/"
            if face != "front":
                values += [prefix+name,*textures.values(),prefix+name+"/"+name,prefix+name+"_"+face,
                           prefix+name+"_sides",prefix+name+"/"+face,prefix+name+"/right"]
                if block in special:
                    values.append(prefix+special[block])
            if namespace=="immersiveengineering":
                surface="up_none" if face=="top" else "side"
                if name in ("metal_barrel","wooden_barrel"):
                    values.append(prefix+name.split("_")[0]+"_device/barrel_"+surface)
                if name.startswith("capacitor_"):
                    values.append(prefix+"metal_device/"+name+"_"+("up" if face=="top" else "side")+"_none")
            if namespace=="modern_industrialization" and "_" in name:
                metal,kind=name.split("_",1)
                if face!="front" and metal in ("steel","bronze"):
                    values.append(prefix+"casings/bricked_"+metal)
                values.append(prefix+"machines/"+kind+"/overlay_front")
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
    opened.cache_clear()
    return {"faces": faces, "images": images}
