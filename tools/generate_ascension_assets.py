#!/usr/bin/env python3
"""Generate original 16x16 pixel-art PNG textures and item models for ascension:* items."""
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "pack" / "kubejs" / "assets" / "ascension"
TEX_DIR = ASSETS / "textures" / "item"
MOD_DIR = ASSETS / "models" / "item"
TEX_DIR.mkdir(parents=True, exist_ok=True)
MOD_DIR.mkdir(parents=True, exist_ok=True)


def write_png_16(path, grid, palette):
    rows = []
    for y in range(16):
        row = bytearray([0])  # filter type 0
        for x in range(16):
            r, g, b, a = palette[grid[y][x]]
            row.extend((r, g, b, a))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def make_core_grid(pattern):
    return [list(line) for line in pattern]


# 4 reusable geometric motifs with distinct original palettes per item
GEAR_PATTERN = [
    "................",
    "......oooo......",
    ".....o1111o.....",
    "...oo112211oo...",
    "..o1122oo2211o..",
    ".o112o3333o211o.",
    ".o12o334433o21o.",
    ".o12o344443o21o.",
    ".o12o344443o21o.",
    ".o12o334433o21o.",
    ".o112o3333o211o.",
    "..o1122oo2211o..",
    "...oo112211oo...",
    ".....o1111o.....",
    "......oooo......",
    "................",
]

CHIP_PATTERN = [
    "................",
    "....o.o..o.o....",
    "...oooooooooo...",
    "..o1111111111o..",
    ".oo1222222221oo.",
    "..o1233333321o..",
    ".oo1234444321oo.",
    "..o1234444321o..",
    "..o1234444321o..",
    ".oo1234444321oo.",
    "..o1233333321o..",
    ".oo1222222221oo.",
    "..o1111111111o..",
    "...oooooooooo...",
    "....o.o..o.o....",
    "................",
]

VIAL_PATTERN = [
    "................",
    "......oooo......",
    ".....o1111o.....",
    "......o22o......",
    "......o22o......",
    ".....o2332o.....",
    "....o233332o....",
    "...o23444432o...",
    "...o23444432o...",
    "...o23344332o...",
    "...o23333332o...",
    "....o233332o....",
    ".....o2222o.....",
    "......oooo......",
    "................",
    "................",
]

STAR_PATTERN = [
    "................",
    ".......oo.......",
    "......o33o......",
    ".....o3443o.....",
    "....o234432o....",
    "..oo22344322oo..",
    ".o122344443221o.",
    ".o123444444321o.",
    ".o123444444321o.",
    ".o122344443221o.",
    "..oo22344322oo..",
    "....o234432o....",
    ".....o3443o.....",
    "......o33o......",
    ".......oo.......",
    "................",
]

ITEMS = {
    "mechanical_assembly": (GEAR_PATTERN, {".": (0,0,0,0), "o": (45,35,28,255), "1": (165,120,65,255), "2": (212,168,94,255), "3": (130,136,144,255), "4": (210,218,226,255)}),
    "electrical_core":     (GEAR_PATTERN, {".": (0,0,0,0), "o": (30,38,48,255), "1": (184,104,54,255), "2": (235,148,72,255), "3": (64,180,235,255), "4": (180,242,255,255)}),
    "digital_processor":   (CHIP_PATTERN, {".": (0,0,0,0), "o": (26,42,36,255), "1": (44,116,86,255), "2": (68,166,120,255), "3": (232,190,70,255), "4": (130,248,210,255)}),
    "industrial_controller": (CHIP_PATTERN, {".": (0,0,0,0), "o": (28,32,46,255), "1": (74,92,138,255), "2": (118,144,204,255), "3": (168,96,240,255), "4": (222,190,255,255)}),
    "aerospace_controller": (CHIP_PATTERN, {".": (0,0,0,0), "o": (36,36,44,255), "1": (146,154,168,255), "2": (204,212,224,255), "3": (235,96,52,255), "4": (255,212,120,255)}),
    "lunar_sample":        (VIAL_PATTERN, {".": (0,0,0,0), "o": (40,44,54,255), "1": (140,148,164,255), "2": (195,210,224,255), "3": (210,168,94,255), "4": (250,226,156,255)}),
    "martian_sample":      (VIAL_PATTERN, {".": (0,0,0,0), "o": (48,30,28,255), "1": (150,90,74,255), "2": (214,194,186,255), "3": (196,74,56,255), "4": (248,140,104,255)}),
    "orbital_beacon":      (STAR_PATTERN, {".": (0,0,0,0), "o": (28,36,52,255), "1": (106,132,172,255), "2": (156,192,232,255), "3": (72,216,244,255), "4": (220,252,255,255)}),
    "quantum_core":        (STAR_PATTERN, {".": (0,0,0,0), "o": (36,20,52,255), "1": (112,56,174,255), "2": (166,94,234,255), "3": (244,126,214,255), "4": (255,222,252,255)}),
    "cosmic_matrix":       (STAR_PATTERN, {".": (0,0,0,0), "o": (26,18,40,255), "1": (190,46,68,255), "2": (244,116,62,255), "3": (255,204,76,255), "4": (255,250,210,255)}),
    "ascension_core":      (STAR_PATTERN, {".": (0,0,0,0), "o": (24,24,44,255), "1": (68,184,236,255), "2": (164,126,255,255), "3": (255,214,96,255), "4": (255,255,255,255)}),
    "abyssal_catalyst":    (VIAL_PATTERN, {".": (0,0,0,0), "o": (16,38,48,255), "1": (44,118,136,255), "2": (110,194,210,255), "3": (34,178,162,255), "4": (152,252,238,255)}),
    "pressure_alloy":      (GEAR_PATTERN, {".": (0,0,0,0), "o": (24,34,42,255), "1": (62,92,110,255), "2": (104,148,170,255), "3": (52,188,182,255), "4": (178,244,240,255)}),
    "ancient_telemetry_chip": (CHIP_PATTERN, {".": (0,0,0,0), "o": (46,38,26,255), "1": (132,108,68,255), "2": (186,156,98,255), "3": (76,204,196,255), "4": (194,252,244,255)}),
}

for item_id, (pat, pal) in ITEMS.items():
    write_png_16(TEX_DIR / f"{item_id}.png", make_core_grid(pat), pal)
    model = {
        "parent": "minecraft:item/generated",
        "textures": {"layer0": f"ascension:item/{item_id}"},
    }
    (MOD_DIR / f"{item_id}.json").write_text(
        __import__("json").dumps(model, indent=2) + "\n", encoding="utf-8"
    )

print(f"Generated {len(ITEMS)} original 16x16 PNG textures and item models in {ASSETS.relative_to(ROOT)}")
