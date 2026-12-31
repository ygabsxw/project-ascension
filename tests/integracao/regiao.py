"""Lê blocos de um mundo salvo (região Anvil), sem servidor. Usado para diagnosticar falhas."""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from nbt_lib import _Reader  # noqa: E402


class Mundo:
    def __init__(self, pasta):
        self.pasta, self.chunks = Path(pasta) / "region", {}

    def chunk(self, cx, cz):
        if (cx, cz) not in self.chunks:
            dados = (self.pasta / f"r.{cx >> 5}.{cz >> 5}.mca").read_bytes()
            i = 4 * ((cx & 31) + 32 * (cz & 31))
            inicio = int.from_bytes(dados[i:i + 3], "big") * 4096
            secoes = {}
            if inicio:
                n, tipo = struct.unpack(">IB", dados[inicio:inicio + 5])
                assert tipo == 2, tipo
                r = _Reader(zlib.decompress(dados[inicio + 5:inicio + 4 + n]))
                t = r.read(1)[0]
                r.read_str()
                for s in r.read_payload(t)["sections"]:
                    bs = s.get("block_states")
                    if bs:
                        secoes[s["Y"]] = ([p["Name"] for p in bs["palette"]], bs.get("data"))
            self.chunks[cx, cz] = secoes
        return self.chunks[cx, cz]

    def bloco(self, x, y, z):
        s = self.chunk(x >> 4, z >> 4).get(y >> 4)
        if not s:
            return "minecraft:air"
        paleta, dados = s
        if dados is None:
            return paleta[0]
        bits = max(4, (len(paleta) - 1).bit_length())
        por = 64 // bits
        i = (y & 15) * 256 + (z & 15) * 16 + (x & 15)
        return paleta[((dados[i // por] & 0xFFFFFFFFFFFFFFFF) >> (bits * (i % por))) & ((1 << bits) - 1)]
