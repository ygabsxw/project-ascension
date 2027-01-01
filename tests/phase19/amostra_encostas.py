"""Amostra local de relevo em cópias de teste da mesma seed (somente leitura).

Uma origem por chunk. Os mapas salvos após as features são aproximações.
A contagem de nascimentos requer o sorteio do servidor em mundo novo.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from nbt_lib import _Reader
from f19.spacing import DATA, read, SONDAS, QUEDA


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


def relatorio(slug, alturas, sondas):
    biomas = read(DATA / f"tags/worldgen/biome/has_structure/{slug}.json")["values"]
    permitidos = {b if isinstance(b, str) else b["id"] for b in biomas}
    elegiveis = []
    for (x, z), (y, _, bioma) in alturas.items():
        if x%16 or z%16 or not all((x+a,z+b) in alturas for a,b in sondas):
            continue
        if bioma in permitidos:
            deltas = [y-alturas[x+a,z+b][1] for a,b in sondas]
            elegiveis.append((min(deltas), max(deltas)))
    print(slug, len(elegiveis), "origens no bioma com vizinhança completa")
    for limite in (8, 10, 12, 16, 20):
        passou = sum(lo >= -16 and hi <= limite for lo, hi in elegiveis)
        print("queda", limite, "aceitas", passou, "*" if limite == QUEDA[slug] else "")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mundos", nargs="+", type=Path)
    args = ap.parse_args()
    for slug, sondas in SONDAS.items():
        sub = "region" if slug == "genesis_island_complex" else "dimensions/ad_astra/mars/region"
        offsets = {(a%16,b%16) for a,b in sondas} | {(0,0)}
        alturas = amostrar([m/sub for m in args.mundos], sorted(offsets))
        relatorio(slug, alturas, sondas)
