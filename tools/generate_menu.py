"""Gera o menu inicial e as telas de carregamento do FancyMenu 3.11.2 (só cliente).

Uso: python tools/generate_menu.py [--check]

As posições partem da arte aprovada em 1920x1080 divididas por 2. O layout usa essa base
960x540 com escala automática, e as texturas (exportadas em 2x) ficam 1:1 em 1080p.
Os nomes dos campos foram lidos no código do FancyMenu 3.11.2.
As texturas em assets/ascension são fontes versionadas; este gerador escreve só os textos.
"""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "pack" / "client-overrides" / "common" / "config" / "fancymenu"
ASSETS = CONFIG / "assets" / "ascension"
PREFIX = "[source:local]/config/fancymenu/assets/ascension/"

SERVER = "enx-cirion-83.enx.host:10064"
BASE_WIDTH, BASE_HEIGHT = 960, 540
SCREENS = "net.minecraft.client.gui.screens."

# Dica em duas linhas: %n% é a quebra lida pelo elemento de texto do FancyMenu.
TIPS = (
    ("No JEI, aponte para um item: R mostra a receita,", "U mostra onde ele é usado."),
    ("Segure a tecla do Ultimine (crase, por padrão)", "para quebrar um veio ou árvore de uma vez."),
    ("Desbloqueou uma Era?", "Ela vale para toda a sua equipe do FTB Teams."),
    ("Cada equipe protege até 150 chunks", "e mantém até 12 sempre carregados."),
    ("No Create, mais RPM gasta mais SU.", "Passou da capacidade, a rede para."),
    ("De engrenagem pequena para grande,", "o RPM cai pela metade."),
    ("No AE2, o cabo normal leva 8 canais.", "O cabo denso leva 32."),
    ("PneumaticCraft: pressão acima do limite explode.", "Use o Safety Tube Module."),
    ("Traje espacial não protege no fundo do mar:", "Deep Seas e Ad Astra têm ar separado."),
    ("Melhorar a mochila mantém tudo dentro:", "cobre, ferro, ouro, diamante e netherite."),
)
TIP_SOURCE = ('{"placeholder":"randomtext","values":{"path":'
              '"/config/fancymenu/assets/ascension/dicas.txt","interval":"20"}}')
PROGRESS = '{"placeholder":"world_load_progress"}'

# Retângulos (x, y, largura, altura) na base 960x540.
LOGO_MENU = (124, 84, 300, 92)
LOGO_LOADING = (315, 75, 330, 101)
JOIN = (125, 205, 270, 46)
MENU_BUTTONS = (
    ("mc_titlescreen_singleplayer_button", "um_jogador", (125, 262, 270, 34)),
    ("mc_titlescreen_multiplayer_button", "multijogador", (125, 302, 270, 34)),
    ("mc_titlescreen_options_button", "opcoes", (125, 342, 132, 34)),
    ("titlescreen_mods_button", "mods", (263, 342, 132, 34)),
    ("mc_titlescreen_quit_button", "sair", (125, 390, 270, 30)),
)
# Fora do desenho aprovado. Idioma e acessibilidade continuam em Opções.
MENU_HIDDEN = (
    "minecraft_logo_widget",
    "minecraft_splash_widget",
    "minecraft_realms_notification_icons_widget",
    "mc_titlescreen_realms_button",
    "mc_titlescreen_language_button",
    "mc_titlescreen_accessibility_button",
)
BAR = (240, 399, 480, 17)
PLATE = (240, 424, 480, 50)
TIP = (297, 433, 421, 36)
STATUS = (240, 377, 300, 18)
PERCENT = (640, 377, 80, 45)
CONNECT_STATUS = (330, 380, 300, 14)


def block(kind, properties):
    rows = "".join(f"  {key} = {value}\n" for key, value in properties)
    return f"{kind} {{\n{rows}}}\n"


def placement(rect):
    x, y, width, height = rect
    return [
        ("anchor_point", "mid-centered"),
        ("sticky_anchor", "false"),
        ("x", x - BASE_WIDTH // 2),
        ("y", y - BASE_HEIGHT // 2),
        ("width", width),
        ("height", height),
    ]


def element(kind, identifier, rect, properties=()):
    return block("element", [("element_type", kind), ("instance_identifier", identifier),
                             *properties, *placement(rect)])


def image(identifier, name, rect):
    return element("image", identifier, rect, [("source", PREFIX + name)])


def text(identifier, source, rect):
    return element("text_v2", identifier, rect, [
        ("source", source),
        ("source_mode", "direct"),
        ("interactable", "false"),
        ("auto_line_wrapping", "true"),
        ("scale", "1.5"),
        ("markdown_look", "classic"),
        ("markdown_style_text_color", "#F7F2E6FF"),
        ("markdown_style_text_shadow", "true"),
        ("markdown_style_padding", "0"),
    ])


def vanilla(identifier, rect=None, properties=()):
    """Botão ou texto do próprio jogo: movido, se houver retângulo, ou escondido."""
    base = [("element_type", "vanilla_button"), ("instance_identifier", identifier)]
    if rect is None:
        base += [("is_hidden", "true"), ("anchor_point", "vanilla")]
    else:
        base += [("is_hidden", "false"), *properties, *placement(rect)]
    return block("vanilla_button", base)


def textured(name):
    # O texto já vem desenhado na textura aprovada; o rótulo do jogo fica vazio.
    return [("backgroundnormal", f"{PREFIX}{name}_normal.png"),
            ("backgroundhovered", f"{PREFIX}{name}_hover.png"),
            ("label", "§r")]


def layout(screen, elements):
    head = [
        "type = fancymenu_layout\n",
        block("layout-meta", [
            ("identifier", screen),
            ("render_custom_elements_behind_vanilla", "false"),
            ("is_enabled", "true"),
            ("widget_identifier_revision", "2"),
            ("layout_index", "0"),
        ]),
        block("customization", [("action", "setscale"), ("scale", "1.0")]),
        block("customization", [("action", "autoscale"), ("basewidth", BASE_WIDTH),
                                ("baseheight", BASE_HEIGHT)]),
        block("customization", [("action", "backgroundoptions"), ("keepaspectratio", "true")]),
        block("menu_background", [
            ("instance_identifier", f"pa_fundo_{screen}"),
            ("background_type", "image"),
            ("image_path", PREFIX + "fundo.jpg"),
        ]),
    ]
    return "\n".join(head + elements)


def title_screen():
    join = element("custom_button", "pa_entrar", JOIN, [
        ("button_element_executable_block_identifier", "pa_entrar_bloco"),
        ("[executable_block:pa_entrar_bloco][type:generic]", "[executables:pa_entrar_acao;]"),
        ("[executable_action_instance:pa_entrar_acao][action_type:joinserver]", SERVER),
        *textured("entrar"),
    ])
    elements = [image("pa_logo", "logo.png", LOGO_MENU), join]
    elements += [vanilla(identifier, rect, textured(name)) for identifier, name, rect in MENU_BUTTONS]
    elements += [vanilla(identifier) for identifier in MENU_HIDDEN]
    return layout("title_screen", elements)


def loading_common():
    return [
        image("pa_logo", "logo.png", LOGO_LOADING),
        image("pa_placa", "placa_dica.png", PLATE),
        text("pa_dica", TIP_SOURCE, TIP),
    ]


def level_loading_screen():
    bar = element("progress_bar", "pa_barra", BAR, [
        ("progress_source", PROGRESS),
        ("value_mode", "percentage"),
        ("direction", "right"),
        ("background_texture", PREFIX + "barra_fundo.png"),
        ("bar_texture", PREFIX + "barra_cheia.png"),
        ("smooth_filling_animation", "false"),
    ])
    return layout("level_loading_screen", loading_common() + [
        bar,
        text("pa_status", "Carregando o mundo...", STATUS),
        text("pa_porcentagem", f"|||%n%{PROGRESS}%%n%|||", PERCENT),
        vanilla("chunks"),
        vanilla("percentage"),
    ])


def receiving_level_screen():
    return layout("receiving_level_screen", loading_common() + [
        text("pa_status", "Carregando o terreno...", STATUS),
        vanilla("downloading_terrain"),
    ])


def connect_screen():
    # O jogo não informa porcentagem ao conectar: sem barra e sem número.
    return layout("connect_screen", loading_common() + [
        vanilla("status", CONNECT_STATUS),
    ])


def outputs():
    files = {
        "customization/ascension_menu.txt": title_screen(),
        "customization/ascension_carregando_mundo.txt": level_loading_screen(),
        "customization/ascension_carregando_terreno.txt": receiving_level_screen(),
        "customization/ascension_conectando.txt": connect_screen(),
        "customization/ascension_mensagem.txt": layout("generic_dirt_message_screen", loading_common()),
        "customization/ascension_progresso.txt": layout("progress_screen", loading_common()),
        "assets/ascension/dicas.txt": "".join(f"{first}%n%{second}\n" for first, second in TIPS),
    }
    screens = ("TitleScreen", "LevelLoadingScreen", "ReceivingLevelScreen", "ConnectScreen",
               "GenericMessageScreen", "ProgressScreen")
    files["customizablemenus.txt"] = "type = customizablemenus\n\n" + "\n".join(
        block(SCREENS + name, []) for name in screens)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="falha se algum arquivo estiver desatualizado")
    check = parser.parse_args().check
    stale = []
    for name, content in outputs().items():
        path, data = CONFIG / name, content.encode("utf-8")
        if path.is_file() and path.read_bytes() == data:
            continue
        stale.append(name)
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if check and stale:
        sys.exit("Desatualizado: " + ", ".join(stale))
    print(f"{len(outputs())} arquivos; {len(stale)} {'desatualizados' if check else 'escritos'}")


if __name__ == "__main__":
    main()
