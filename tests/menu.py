"""Checagens offline do menu e das telas de carregamento. Rodar: python tests/menu.py."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import generate_menu as menu
import pack


def main():
    everything = menu.all_outputs()
    for name, content in everything.items():
        assert (menu.PACK / name).read_bytes() == content.encode(), f"Rode tools/generate_menu.py: {name}"
    files = menu.outputs()
    for name, content in files.items():
        assert content.count("{\n") == content.count("\n}"), f"Bloco aberto: {name}"
    for name in menu.PRELOAD:
        assert (menu.ASSETS / name).is_file() and menu.PREFIX + name in menu.options(), name
    script = menu.menu_script()
    assert all(name in script for name in menu.MOD_BUTTONS)
    # Um erro no evento de desenho derruba o jogo.
    assert "try {" in script and "catch" in script

    used = set(re.findall(re.escape(menu.PREFIX) + r"([\w.]+)", "".join(files.values())))
    shipped = {p.name for p in menu.ASSETS.iterdir()} - {"dicas.txt", "LICENCAS.txt"}
    assert used == shipped, f"Textura sem uso ou em falta: {sorted(used ^ shipped)}"

    assert len(menu.TIPS) == 10 and len(files["assets/ascension/dicas.txt"].splitlines()) == 10
    title = files["customization/ascension_menu.txt"]
    assert f"[action_type:joinserver] = {menu.SERVER}" in title
    # Copyright e versão do Minecraft ficam como o jogo desenha.
    for kept in ("title_screen_copyright_button", "minecraft_branding_widget"):
        assert kept not in title
    # Barra e número só onde o jogo tem progresso real.
    for name, content in files.items():
        has_progress = "world_load_progress" in content
        assert has_progress == (name == "customization/ascension_carregando_mundo.txt"), name

    lock = pack.load_lock()
    for profile in pack.PROFILES:
        def shipped_paths(side):
            return {rel.as_posix() for _, rel in pack.overrides(profile, side)}
        wanted = {name.removeprefix("client-overrides/common/") for name in everything}
        assert wanted <= shipped_paths("client"), profile
        assert not wanted & shipped_paths("server"), profile
        assert not any("fancymenu" in path for path in shipped_paths("server")), profile
        assert any(m["project_id"] == "Wq5SjeWM" and m["sides"] == ["client"]
                   for m in pack.select_profile(lock, profile)["mods"]), profile
    print("menu: ok")


if __name__ == "__main__":
    main()
