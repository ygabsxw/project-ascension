"""Amostra local de relevo em cópias de teste da mesma seed (somente leitura).

Uma origem por chunk. Os mapas salvos após as features são aproximações.
A contagem de nascimentos requer o sorteio do servidor em mundo novo.
"""
import argparse
import json
import subprocess
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from nbt_lib import _Reader
from f19.spacing import DATA, ROOT, read, SONDAS


def valor(paleta, i, bits):
    n = 64 // bits
    return (paleta[i // n] >> ((i % n) * bits)) & ((1 << bits) - 1)


def amostrar(pastas, pontos):
    # Ler cada coordenada uma vez, mesmo se várias cópias guardam o local.
    saida = {}
    for pasta in pastas:
        for arquivo in sorted(pasta.glob("*.mca")):
            if not arquivo.stat().st_size:
                continue
            _, rx, rz, _ = arquivo.name.split(".")
            with arquivo.open("rb") as f:
                for i, off in enumerate(struct.unpack(">1024I", f.read(4096))):
                    x, z = (int(rx)*32 + i%32)*16, (int(rz)*32 + i//32)*16
                    if not off or (x, z) in saida:
                        continue
                    f.seek((off >> 8)*4096)
                    n, codec = struct.unpack(">IB", f.read(5))
                    assert codec == 2
                    raw = zlib.decompress(f.read(n-1))
                    if b"\x0c\x00\x0bOCEAN_FLOOR" not in raw and b"\x0c\x00\x0eOCEAN_FLOOR_WG" not in raw:
                        continue
                    r = _Reader(raw)
                    assert r.read(1) == b"\x0a"
                    r.read_str()
                    v = r.read_payload(10)
                    if v["Status"].split(":")[-1] not in ("surface", "carvers", "features", "initialize_light", "light", "spawn", "full"):
                        continue
                    assert (x, z) == (v["xPos"]*16, v["zPos"]*16)
                    m = v["Heightmaps"]
                    suf = "_WG" if "OCEAN_FLOOR_WG" in m else ""
                    piso = m["OCEAN_FLOOR"+suf]
                    topo = m["WORLD_SURFACE_WG"] if suf else m["MOTION_BLOCKING_NO_LEAVES"]
                    assert len(piso) == len(topo) == 37
                    for a, b in pontos:
                        k = b*16+a
                        y = v["yPos"]*16+valor(topo, k, 9)
                        solo = v["yPos"]*16+valor(piso, k, 9)
                        sec = next((c for c in v["sections"] if c["Y"] == y//16), {})
                        bio = sec.get("biomes", {})
                        pal = bio.get("palette", ["?"])
                        j = (y%16//4)*16+(b//4)*4+a//4
                        bioma = pal[valor(bio["data"], j, (len(pal)-1).bit_length())] if len(pal)>1 else pal[0]
                        saida[x+a, z+b] = (y, solo, bioma)
    return saida


def adicionais(slug, rev=None):
    caminho = DATA / f"lithostitched/worldgen_modifier/{slug}.json"

    def condicoes(versao):
        ref = caminho.relative_to(ROOT).as_posix()
        obj = json.loads(subprocess.check_output(["git", "show", f"{versao}:{ref}"], cwd=ROOT)) if versao else read(caminho)
        assert obj["structures"] == "ascension:" + slug and obj["append"]
        assert obj["spawn_condition"]["type"] == "lithostitched:all_of"
        return obj["spawn_condition"]["conditions"]

    antes, depois = condicoes("c1e8ef2"), condicoes(rev)
    assert depois[:len(antes)] == antes
    return depois[len(antes):]


def aceita(sondas, altura, y=70):
    """Avalia apenas os predicados de relevo acrescentados ao JSON."""
    def passa(s):
        if s["type"] == "lithostitched:any_of":
            return any(passa(filho) for filho in s["conditions"])
        assert s["type"] == "lithostitched:offset"
        x, dy, z = s["offset"]
        c = s["condition"]
        assert c["heightmap"] == "OCEAN_FLOOR_WG" and c["range_type"] == "heightmap_relative"
        assert c["type"] == "lithostitched:height_filter"
        r = c["permitted_range"]
        return r["min_inclusive"] <= y+dy-altura(x, z) <= r["max_inclusive"]
    return all(passa(s) for s in sondas)


def relatorio(slug, alturas, sondas):
    biomas = read(DATA / f"tags/worldgen/biome/has_structure/{slug}.json")["values"]
    permitidos = {b if isinstance(b, str) else b["id"] for b in biomas}
    filtros = [adicionais(slug, rev) for rev in ("d5e71fc", None)]
    n, contagem = 0, [0, 0]
    for (x, z), (y, _, bioma) in alturas.items():
        if x%16 or z%16 or bioma not in permitidos:
            continue
        if not all((x+a,z+b) in alturas for a,b in sondas):
            continue
        n += 1
        for i, regras in enumerate(filtros):
            contagem[i] += aceita(regras, lambda a,b: alturas[x+a,z+b][1], y)
    if not n:
        raise ValueError(f"{slug}: sem origens no bioma com vizinhança completa")
    print(slug, "sem filtro", n, "d5e71fc", contagem[0], "atual", contagem[1],
          f"retenção {contagem[1]/n:.1%}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mundos", nargs="+", type=Path)
    args = ap.parse_args()
    for slug, sondas in SONDAS.items():
        sub = "region" if slug == "genesis_island_complex" else "dimensions/ad_astra/mars/region"
        offsets = {(a%16,b%16) for a,b in sondas} | {(0,0)}
        alturas = amostrar([m/sub for m in args.mundos], sorted(offsets))
        relatorio(slug, alturas, sondas)
