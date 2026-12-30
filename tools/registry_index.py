#!/usr/bin/env python3
"""Índice local de registros, lido dos JARs do lock (dist/0.9.0-core/client/mods) e do cliente vanilla.

Uso: python3 tools/registry_index.py   (cerca de 30 s; grava dist/p18/registry.json)

Os JARs ficam fora do Git. Sem eles, os auditores avisam SKIPPED em vez de dizer que conferiram os IDs.
Um item conta como existente quando tem nome no idioma ("item.*" ou "block.*") ou modelo de item.
Isso comprova que o mod traz o conteúdo; só o jogo aberto comprova o registro em runtime.
"""
import io
import json
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "dist/p18/registry.json"
MODS = ROOT / "dist/0.9.0-core/client/mods"
VANILLA = ROOT / "dist/vanilla/1.21.1.jar"
PATTERNS = {
    "biomes": re.compile(r"^data/([^/]+)/worldgen/biome/(.+)\.json$"),
    "structures": re.compile(r"^data/([^/]+)/worldgen/structure/(.+)\.json$"),
    "dimensions": re.compile(r"^data/([^/]+)/dimension/(.+)\.json$"),
    "advancements": re.compile(r"^data/([^/]+)/advancement/(.+)\.json$"),
    "models": re.compile(r"^assets/([^/]+)/models/item/(.+)\.json$"),
}
LANG = re.compile(r"^assets/([^/]+)/lang/en_us\.json$")


def scan(archive, out, depth=0):
    for name in archive.namelist():
        if name.endswith(".jar") and name.startswith("META-INF/jarjar/") and depth < 2:
            try:
                scan(ZipFile(io.BytesIO(archive.read(name))), out, depth + 1)
            except BadZipFile:
                pass
            continue
        for kind, pattern in PATTERNS.items():
            match = pattern.match(name)
            if match:
                out[kind].add(f"{match[1]}:{match[2]}")
        if LANG.match(name):
            try:
                data = json.loads(archive.read(name).decode("utf-8-sig"), strict=False)
            except ValueError:
                continue
            for key in data:
                parts = key.split(".")
                if len(parts) == 3 and parts[0] in ("item", "block", "entity", "fluid", "fluid_type"):
                    kind = {"entity": "entities", "fluid": "fluids", "fluid_type": "fluids"}.get(parts[0], "items")
                    out[kind].add(f"{parts[1]}:{parts[2]}")


def build():
    out = {k: set() for k in (*PATTERNS, "items", "entities", "fluids")}
    for jar in [VANILLA, *sorted(MODS.glob("*.jar"))]:
        if jar.is_file():
            with ZipFile(jar) as archive:
                scan(archive, out)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps({k: sorted(v) for k, v in out.items()}, separators=(",", ":")), encoding="utf-8", newline="\n")
    return out


def pack_items():
    """Itens próprios, registrados pelos scripts KubeJS de startup."""
    scripts = (ROOT / "pack/kubejs/startup_scripts").glob("*.js")
    return {i for f in scripts for i in re.findall(r'"(ascension:[a-z0-9_]+)"', f.read_text(encoding="utf-8"))}


# Têm modelo e nome no JAR, mas o mod não registra o item: sem a classe, receita e drop falham ao carregar.
# Conferido nas classes dos JARs e nas 30 falhas do servidor (PROJECT_AUDIT.md, achados 1 e 3).
UNREGISTERED = {
    "jurassicreborn:bug_crate", "jurassicreborn:cultivator_bottom", "jurassicreborn:cultivator_top",
    *(f"cataclysm_spellbooks:{name}" for name in (
        "burning_knowledge_fragment burning_manuscript frozen_knowledge_fragment frozen_tablet strange_disc disc_driver "
        "technomancy_rune engineers_power_glove excel_upgrade_cooldown excel_upgrade_mana excel_upgrade_resistence "
        "mechanical_scrap mechanical_weapon_parts mechanical_brace murasama_blade gauntlet_of_power gauntlet_of_gattling "
        "the_berserker the_combuster the_nightstalker").split()),
}
# Registro real exportado pelo servidor de teste (FASE19_CONTRACT.md). Quando existe, vale mais que o índice.
RUNTIME = ROOT / "dist/p19/registry.json"


def load():
    """Devolve conjuntos por tipo, ou None quando os JARs não estão disponíveis."""
    if CACHE.is_file():
        out = {k: set(v) for k, v in json.loads(CACHE.read_text(encoding="utf-8")).items()}
    elif VANILLA.is_file() and any(MODS.glob("*.jar")):
        out = build()
    else:
        return None
    runtime = json.loads(RUNTIME.read_text(encoding="utf-8")).get("minecraft:item") if RUNTIME.is_file() else None
    for kind in ("items", "models"):
        out[kind] -= UNREGISTERED
        if runtime:
            out[kind] &= set(runtime)
    return out


if __name__ == "__main__":
    print({k: len(v) for k, v in build().items()})
