"""Folhas de fotos do visualizador para vistoria (Chrome oculto, um por vez no PC).

    python tools/structures_p19/shots.py p19_aether               # duas vistas + um corte por andar
    python tools/structures_p19/shots.py p19_aether --views iso low cut7 cut12 slice
    python tools/structures_p19/shots.py --legacy                 # vistoria do acervo anterior

Resultado: dist/p19/shots/<id>.jpg. Vistas: iso, iso2, iso3, iso4, top, low, cutN (planta com tudo
acima de N removido) e cutA-B (só as camadas A a B). Usa o mesmo HTML de tools/visualizador.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time

if __name__ == "__main__" and not sys.flags.utf8_mode:
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv], env=dict(os.environ, PYTHONUTF8="1")))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
OUT = ROOT / "dist/p19"
SHOTS = OUT / "shots"
VIEWS = {"iso": "a=-0.7&t=0.55", "iso2": "a=2.45&t=0.55", "iso3": "a=0.85&t=0.5", "iso4": "a=-2.3&t=0.5",
         "top": "a=0&t=1", "low": "a=-0.5&t=0.25"}


def low_priority():
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


# mekanism.api.text.EnumColor, read from the JAR: the game tints these white textures.
PLASTIC = dict(black="#404040", blue="#366bd0", green="#59c15f", cyan="#00f3d0", dark_red="#c9071f", purple="#a460d9",
               orange="#ffa160", light_gray="#cfcfcf", gray="#7a7a7a", light_blue="#559eff", lime="#75ff89", aqua="#30fff9",
               red="#ff383c", magenta="#d55ecb", yellow="#ffdd4f", white="#ffffff", brown="#a17649", pink="#ffbcc4")


def tint_plastic(html):
    """Only in this disposable copy of the page; the shared template stays untouched."""
    page = html.read_text(encoding="utf-8")
    mark = "if(/grass_block/.test(s))tint='#79c05a';"
    if mark not in page:
        return print("aviso: gancho de cor mudou no visualizador, plástico sai branco")
    rule = f"{{const q=/^mekanismadditions:(\\w+?)_(?:slick_|reinforced_|glow_)?plastic/.exec(s);if(q)tint=({json.dumps(PLASTIC)})[q[1]]||null;}}"
    html.write_text(page.replace(mark, mark + rule), encoding="utf-8")


def free_gb():
    """Physical memory available on Windows; elsewhere assume there is enough."""
    if os.name != "nt":
        return 99.0
    import ctypes

    class Status(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (n, ctypes.c_ulonglong) for n in ("total", "avail", "page", "page_free", "virtual", "virtual_free", "extended")]
    m = Status(length=ctypes.sizeof(Status))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.avail / 2 ** 30


def wait_memory(floor=5.0, limit=600):
    start = time.time()
    while free_gb() < floor:
        if time.time() - start > limit:
            sys.exit(f"menos de {floor} GB livres, tarefa adiada")
        time.sleep(5)


def game_running():
    """The test client (javaw) or the test server (java) is open on this PC."""
    if os.name != "nt":
        return False
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq java*", "/NH"], capture_output=True, text=True, errors="replace").stdout
    return "java" in out.lower()


@contextlib.contextmanager
def generation():
    """While the game is open, one make.py at a time and only with 5 GB free."""
    if not game_running():
        yield
        return
    with heavy("make", pausable=False):
        yield


@contextlib.contextmanager
def heavy(name="chrome", pausable=True):
    """Machine-wide turn: only one heavy process of this phase runs at a time."""
    OUT.mkdir(parents=True, exist_ok=True)
    if pausable and (OUT / "PAUSA").exists():
        sys.exit("dist/p19/PAUSA existe: servidor de teste no ar, fotos adiadas")
    fh = open(OUT / "heavy.lock", "a+")
    if os.name == "nt":
        import msvcrt
        start = time.time()
        while True:
            try:
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.time() - start > 900:
                    raise TimeoutError("outra tarefa pesada não liberou a vez")
                time.sleep(1)
    wait_memory()
    try:
        yield
    finally:
        if os.name == "nt":
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        fh.close()


def cached_textures(ids):
    """Texture lookup opens every JAR; keep the answers in dist between runs."""
    from visualizador import textures
    path = OUT / "textures.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"faces": {}, "images": {}, "known": []}
    missing = set(ids) - set(data["known"])
    if missing:
        new = textures.load_textures(missing)
        data["faces"].update(new["faces"])
        data["images"].update(new["images"])
        data["known"] = sorted(set(data["known"]) | missing)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(data), encoding="utf-8")
        os.replace(tmp, path)
    faces = {b: data["faces"][b] for b in ids if b in data["faces"]}
    used = {p for f in faces.values() for p in f.values()}
    return {"faces": faces, "images": {p: data["images"][p] for p in used}}


def entries(slugs):
    """Visualizer items for F19 records; natural sets with several pieces are also assembled."""
    from f19 import catalog
    from structures_p12 import jigsaw_preview as preview
    from visualizador import build as vis
    out = []
    for slug in slugs:
        row = json.loads((catalog.RECORDS / f"{slug}.json").read_text(encoding="utf-8"))
        plan = row["kind"] == "schematic"
        path = ROOT / f"pack/schematics/ascension_{slug}.nbt" if plan else catalog.DATA / f"structure/{slug}.nbt"
        view = vis.item_from_nbt(path, slug, row["title"], row["kind"])
        vis.describe(view, row, row["category"])
        out.append((view, row))
        if row["kind"] == "natural":
            row = dict(row, size=view["size"])
            spec = catalog.registration(row)[catalog.DATA / f"worldgen/structure/{slug}.json"]
            preview._cache.clear()
            r = preview.assemble("ascension:" + slug, 1, spec=spec)
            if len(r["pieces"]) > 1:
                whole = vis.item_from_blocks(r["blocks"], r["size"], slug + "__montagem", row["title"], "Montagem")
                vis.describe(whole, dict(row, floors=[]), row["category"])
                out.append((whole, dict(row, floors=[])))
    return out


def params(view):
    if view.startswith("cut"):
        lo, _, hi = view[3:].partition("-")
        return f"a=-0.3&t=0.92&z=1.25&h={hi or lo}" + (f"&lo={lo}" if hi else "")
    return VIEWS[view]


def photograph(items, name, size=(1000, 720), cols=2):
    """items = [(visualizer item, [views])]; writes one contact sheet per item."""
    from PIL import Image, ImageDraw
    from playwright.sync_api import sync_playwright
    from visualizador import build as vis
    low_priority()
    vis.load_textures = cached_textures
    html = OUT / f"view_{name}_{os.getpid()}.html"
    with contextlib.redirect_stdout(io.StringIO()):
        vis.write([i for i, _ in items], html)
        tint_plastic(html)
    SHOTS.mkdir(parents=True, exist_ok=True)
    written = []
    try:
        with heavy(), sync_playwright() as pw:
            browser = pw.chromium.launch(channel="chrome", headless=True, args=["--disable-gpu", "--renderer-process-limit=1"])
            page = browser.new_page(viewport=dict(width=size[0], height=size[1]))
            page.goto(html.as_uri() + f"#shot&id={items[0][0]['id']}&a=0")
            page.wait_for_function("Object.values(images).every(i=>i.complete)", timeout=60000)
            for item, views in items:
                frames = []
                for v in views:
                    page.evaluate("h=>{location.hash=h;applyHash()}", f"shot&id={item['id']}&{params(v)}")
                    page.wait_for_timeout(60)
                    frames.append((v, Image.open(io.BytesIO(page.screenshot())).convert("RGB")))
                n = min(cols, len(frames))
                rows = -(-len(frames) // n)
                sheet = Image.new("RGB", (size[0] * n, size[1] * rows), "white")
                for i, (v, im) in enumerate(frames):
                    ImageDraw.Draw(im).text((10, 8), f"{item['id']} · {v}", fill=(200, 30, 30))
                    sheet.paste(im, (size[0] * (i % n), size[1] * (i // n)))
                dest = SHOTS / f"{item['id'].replace(':', '_')}.jpg"
                sheet.save(dest, quality=84)
                written.append(dest)
            browser.close()
    finally:
        html.unlink(missing_ok=True)
    return written


def sheets(slugs, views=None):
    items = []
    for view, row in entries(slugs):
        chosen = views or ["iso", "iso2"] + [f"cut{f[1]}-{f[3]}" for f in row.get("floors", [])]
        items.append((view, chosen))
    for dest in photograph(items, slugs[0][:24]):
        print("foto", dest.relative_to(ROOT))


def legacy(group):
    """One low-resolution board with the published models, for the 19.1 survey."""
    from PIL import Image
    from visualizador import build as vis
    models = [i for i in vis.collect(pieces=False) if i["category"].startswith("Projeto") == (group == "plantas")]
    models = [i for i in models if "p19_" not in i["id"] or "p19_link_" in i["id"]]
    paths = photograph([(i, ["iso"]) for i in models], group, size=(480, 360), cols=1)
    n = 6
    for page in range(0, len(paths), 24):
        part = paths[page:page + 24]
        board = Image.new("RGB", (480 * n, 360 * -(-len(part) // n)), "white")
        for i, p in enumerate(part):
            board.paste(Image.open(p), (480 * (i % n), 360 * (i // n)))
        board.save(OUT / f"acervo_{group}_{page // 24}.jpg", quality=80)
        print(OUT / f"acervo_{group}_{page // 24}.jpg")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("filters", nargs="*")
    ap.add_argument("--views", nargs="*")
    ap.add_argument("--legacy", choices=("mundo", "plantas"))
    a = ap.parse_args()
    if a.legacy:
        legacy(a.legacy)
    else:
        slugs = [p.stem for p in sorted((ROOT / "pack/structures/f19").glob("p19_*.json")) if any(f in p.stem for f in a.filters)]
        sheets(slugs, a.views)
