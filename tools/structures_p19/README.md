# Fase 19 · construtores de conteúdo

Regras de quem escreve peças em `tools/structures_p19/`. O formato, os limites e a posse de arquivos
vêm do [contrato](../../Project_Ascension_Documentacao/FASE19_CONTRACT.md); em conflito, vale o contrato.

## Ambiente (Windows)

```
PY=/c/Users/cauev/OpenBot/Shared/project-ascension-fase19/venv/Scripts/python.exe
$PY tools/structures_p19/registry.py find tfmg pipe      # IDs e propriedades reais
$PY tools/structures_p19/registry.py show create:shaft
$PY tools/structures_p19/make.py p19_meu_slug --shots    # gera, confere e fotografa
$PY tools/structures_p19/shots.py p19_meu_slug --views iso3 low cut5-9
```

`dist/p19` guarda índice, fotos e prévias, fora do Git. O índice vem dos JARs do lock, do relatório oficial
do 1.21.1 e dos NBT já aceitos pelo servidor. `evidence.json` separa `servidor`, `vanilla` e `jar`.
Todo ID `jar` continua a confirmar no registro do servidor.

| Arquivo | Uso |
|---|---|
| `base.py` | `@natural`, `@piece`, `@plan`, `place`, `table`, `canvas`, `st`, `eq`, `chest`, geometria (`disc`, `cylinder`, `dome`, `line`, `truss`, `flight`, `walkway`), terreno (`ground`, `snow`, `rubble`, `noise`) e um estilo por organização (`ORGS`) |
| `structures_p12/kit.py` | `Building`, telhados, janelas, paisagem, veículos de cena, `weather`, `finish` |
| `structures_p12/interiors.py` | `Room` + `furnish`, `plan_corridor`, `place_room_loot` |
| `make.py`, `check.py`, `shots.py` | gerar, validar e fotografar |

## Modelo de construtor

```python
from structures_p19.base import *          # traz k (kit), S, st, eq, ...
from structures_p19 import base as b

@natural("p19_exemplo", title="Posto de medição", category="ciência", function="Medição de campo",
         era=4, organization="Aether Institute", biomes=["minecraft:taiga"],
         placement=place("land", ground=3, spacing=48, depth=1, radius=40),
         floors=[("Térreo", 3, 7, 5)],
         loot={"p19_exemplo": table((2, [("paper", 3), "ink_sac"]), (1, ["create:andesite_alloy"]))},
         manual=["Ligar o computador depois de recuperar o monitor."])
def exemplo():
    c = canvas(25, 16, 25)
    ground(c, 3, "minecraft:grass_block", seed=11)
    ...
    eq(c, 9, 4, 9, "computercraft:computer_normal", facing="south")
    chest(c, 12, 4, 12, "p19_exemplo", "west")
    return c                                # make.py roda finish(), limpa propriedades e grava
```

## Limites

* `eq()` para máquina e equipamento: no máximo 64 por peça, nunca com energia, fluido ou inventário.
  Repetição decorativa (chapas, dutos, cercas) usa `k.put` com `st(...)`.
* Natural: até 16 baús/barris, NBT só em baú, barril e jigsaw. Sem itens de Era VI ou mais, sem ProjectE,
  Draconic, Avaritia, Flux, Replication, criativos, spawners, chunk loaders, SecurityCraft e multiblocos prontos.
* Loot simples: 1–4 pools, 1–5 rolls inteiros, entradas `item` + `weight`, sem marcos nem máquinas avançadas.
* Raio ≤ 116, até 64 peças, até 250 mil blocos por composição. Preferir peças de 20 a 70 blocos.
* `spacing`: ≥ 32, ≥ 48 com lado ≥ 64, ≥ 72 na Era VII+, em órbita e em peças raras.
* Planta: sem loot, jigsaw ou NBT, `manual` obrigatório com insumos, orientação, energia, partida e limitações.
  Marcador de cor + coordenada + ID real quando o bloco for multiparte ou dinâmico.
* Nunca escrever em `worldgen/structure`, `structure_set`, `tags/worldgen`, `manifest.json`, `tools/f19`,
  `tools/structures_p12` ou `tools/visualizador`.

## Qualidade exigida

1. Volume composto. Nada de caixa única: corpos de alturas diferentes, recuos, torre, anexos, pátio.
2. Fachada com profundidade: pilares, recuo de janela, beiral, cornija, tubulação, marquise.
3. Terreno com `ground()` de contorno irregular; sem tabuleiro retangular de grama ou pedra.
4. Interior com função legível em cada sala, porta, luz, móveis e corredor livre de 2 de altura.
5. Equipamento onde um operador usaria: frente livre, linha de processo coerente, tubos que chegam a algo.
6. História em pelo menos três pontos visíveis, sem depender de texto.
7. Variante muda planta, volume ou programa. Troca de cor não conta como modelo novo.
8. Paletas diferentes entre vizinhos da mesma família. Usar os mods do pacote, não só vanilla.
9. Olhar as fotos: duas isométricas e um corte por andar. Corrigir antes de seguir.

`validation` fica `visual` só depois de olhar as fotos e corrigir. `colocado` e `operado` exigem o jogo.

## História (NARRATIVE.md, fase 18)

As instalações foram **esvaziadas e arrumadas**, não atacadas: máquina desligada, estoque guardado, porta
destrancada. O desgaste vem do tempo e do clima. Pistas mostram rotina interrompida e partida organizada.
Nenhum modelo, título ou ficha revela o motivo. Sem sangue, corpo, batalha ou explosão de reator.
Placas e estandartes com texto não entram pelo contrato; a identidade da fase 18 é aplicada na integração.
