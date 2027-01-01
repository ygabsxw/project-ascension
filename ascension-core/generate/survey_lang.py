"""Messages for the hand-held Prospector. Item name/model belong to the core generator."""


def add(lang):
    lines = {
        "tooltip": (
            "Detecta minérios exóticos a até 16 blocos em chunks carregados. Recarga de 5 s.",
            "Detects exotic ore within 16 blocks in loaded chunks. 5 s cooldown.",
        ),
        "empty": ("Nenhum minério exótico detectado por perto.", "No nearby exotic ore detected."),
        "signal": ("Sinal de %1$s %2$s, %3$s.", "%1$s detected %2$s, %3$s."),
        "near": ("bem perto", "nearby"),
        "north": ("ao norte", "to the north"),
        "south": ("ao sul", "to the south"),
        "east": ("a leste", "to the east"),
        "west": ("a oeste", "to the west"),
        "above": ("%s blocos acima", "%s blocks above"),
        "below": ("%s blocos abaixo", "%s blocks below"),
        "level": ("até 2 blocos deste nível", "near this depth"),
    }
    for key, (pt, en) in lines.items():
        lang["pt_br"][f"item.ascensioncore.prospector.{key}"] = pt
        lang["en_us"][f"item.ascensioncore.prospector.{key}"] = en
