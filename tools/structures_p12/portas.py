"""Portas que não abrem na mão, para os testes de percurso.

Conferido no bytecode dos JARs do lock (BlockSetType de cada bloco, 30/12/2026):

- tipo ferro: `minecraft:iron_door`, as cinco `mcwdoors:metal_*`, `mcwdoors:jail_door`, `jurassicreborn:security_door`
  e `reinforced_door`; `createdeco:locked_*` usa o tipo ouro, que também só responde a redstone;
- abrem na mão apesar do metal: `createdeco:*_door` sem `locked_` (tipo próprio, canOpenByHand verdadeiro), as
  corrediças do Create, TFMG e Steam 'n' Rails (SlidingDoorBlock alterna no clique) e `mcwdoors:garage_*`.

Uma porta de FERRO fechada é parede, salvo com acionador do lado de quem chega ou se o ID estiver em
pack/kubejs/config/ascension_portas.json ({"abrem_na_mao": [...]}), a lista que o script de KubeJS também lê.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

LISTA = Path(__file__).resolve().parents[2] / "pack/kubejs/config/ascension_portas.json"
FERRO = {"minecraft:iron_door", "mcwdoors:jail_door", "jurassicreborn:security_door", "jurassicreborn:reinforced_door",
         "securitycraft:iron_door_reinforced", "copycats:copycat_iron_door", "framedblocks:framed_iron_door",
         *(f"mcwdoors:metal_{t}door" for t in ("", "warning_", "hospital_", "reinforced_", "windowed_")),
         *(f"createdeco:locked_{t}_door" for t in ("andesite", "brass", "copper", "industrial_iron", "zinc"))}
LADO = dict(north=(0, 0, -1), south=(0, 0, 1), west=(-1, 0, 0), east=(1, 0, 0), up=(0, 1, 0), down=(0, -1, 0))
VIZINHOS = tuple(LADO.values())


def liberadas() -> set[str]:
    """Sem o arquivo, nenhuma. ASCENSION_PORTAS=caminho testa uma lista ainda fora do pack."""
    lista = Path(os.environ.get("ASCENSION_PORTAS") or LISTA)
    return set(json.loads(lista.read_text(encoding="utf-8"))["abrem_na_mao"]) if lista.is_file() else set()


def soma(a, b, sinal=1):
    return tuple(i + sinal * j for i, j in zip(a, b))


def acionador(name, props):
    """Vetor até o bloco em que o acionador se apoia, ou None se não for acionador de jogador."""
    curto = name.split(":")[-1]
    if curto.endswith("_pressure_plate"):
        return LADO["down"]
    if curto == "lever" or curto.endswith("_button"):
        face = props.get("face", "wall")
        return LADO[dict(floor="down", ceiling="up").get(face)] if face != "wall" else soma((0, 0, 0), LADO[props.get("facing", "north")], -1)
    return None


def fechadas(cells, livres=None):
    """{célula de porta de ferro fechada: lados de onde dá para acioná-la}. cells = {(x, y, z): (nome, props, ...)}."""
    livres = liberadas() if livres is None else livres
    portas = {p: v for p, v in cells.items() if v[0] in FERRO and v[0] not in livres and dict(v[1] or {}).get("open") != "true"}
    if not portas:
        return {}
    alimenta = {}
    for p, v in cells.items():
        apoio = acionador(v[0], dict(v[1] or {}))
        if apoio:
            bloco = soma(p, apoio)
            for alvo in [soma(p, d) for d in VIZINHOS] + [soma(bloco, d) for d in VIZINHOS]:
                alimenta.setdefault(alvo, []).append(p)
    out = {}
    for p, v in portas.items():
        props = dict(v[1] or {})
        outra = soma(p, LADO["down" if props.get("half") == "upper" else "up"])
        eixo, lados = LADO[props.get("facing", "north")], set()
        for a in alimenta.get(p, []) + alimenta.get(outra, []):
            s = sum(i * j for i, j in zip(soma(a, p, -1), eixo))
            lados |= {eixo, soma((0, 0, 0), eixo, -1)} if s == 0 else {eixo if s > 0 else soma((0, 0, 0), eixo, -1)}
        out[p] = lados
    return out


def barra(portas, de, para):
    """O passo de `de` para `para` (pés) bate em porta de ferro que não se aciona daquele lado?"""
    for h in (0, 1):
        p = (para[0], para[1] + h, para[2])
        if p in portas and (de[0], de[2]) != (para[0], para[2]) and (de[0] - para[0], 0, de[2] - para[2]) not in portas[p]:
            return True
    return False
