# Complexo de pesquisa (`field_lab`): ajuste ao terreno

Branch `terreno/field-lab`. Fora da 0.9.1 até a geração ser conferida na nuvem. Segue o método da [usina](terreno-usina.md), que o Líder pediu em 31/12.

## O que muda

- O campus de 91×73, que abria uma caixa reta no morro, passa a nascer em nove peças ([gerador](../tools/structures_p12/lab_terreno.py)): núcleo (pavilhão central), ala leste presa pela passarela na mesma altura, duas estufas, jardim de entrada com o posto antigo, câmaras de ensaio e três faixas de rua que acompanham o chão.
- Fundação, talude de um bloco por passo, borda externa irregular, patamares e escadas no arrimo. `terrain_adaptation` passa de `beard_thin` para `none`, `size` de 1 para 8 e `start_height` de −4 para −23. O piso fica rente ao terreno (antes ficava um bloco abaixo).
- Frequência igual: 31/13 chunks, mesmo sal, mesmos biomas, sem filtro de relevo novo. O alcance medido continua 45 blocos, e nenhum outro registro de espaçamento muda.
- Uma árvore anda um bloco para não ficar partida entre duas alturas. As copas plantadas pelo campus são preservadas.
- O recorte falha se algum bloco acima do chão (baú, barril, cama, porta, mobília ou parede) ficar fora das peças.
- A entrada leva um caminho de pedra de cinco blocos (x 43–47) do posto antigo à borda sul, como chão fixo da peça. É a chegada a pé garantida.
- Cômodos com teto saem em `cave_air`, como no bunker; estufas, jardim e pátio ficam como estavam.
- O dormitório (andar de cima da ala leste, 16 camas) ganha divisórias baixas, mesas de apoio, armários, tapetes e uma mesa de convivência. O eixo central continua livre.

## Conferências locais, sem servidor

Relevo sintético e caminhada da borda até os alvos (`acessos` de `tools/previa_terreno.py`).

| Relevo | Portas | Baús e barris | Terreno removido antes → depois |
|---|---:|---:|---:|
| Plano | 1/1 | 31/31 | não medido |
| Rampa leve, quatro direções | 1/1 | 31/31 | 14.446 → 3.775 (0°), 14.778 → 2.389 (180°) |
| Encosta de um bloco a cada quatro | 1/1 | 31/31 | 29.485 → 7.372 |

Em doze relevos irregulares (seis, em duas orientações) e num terreno até 10 blocos mais baixo em volta, também 1/1 porta e 31/31 baús e barris.

A [rodada de integração](teste-integracao-resultado.md) (`claude/teste-integracao`, `9155e64`) achou 2 de 6 laboratórios sem acesso a pé, por um fosso que o `beard_thin` cava em volta da plataforma. Esta versão não usa `beard_thin`, e o talude só desce a partir do piso. Falta repetir os dois casos.

Simulação do caso (2104, −472): terreno plano na cota deduzida da porta. A peça única da 0.9.1 com o fosso de 3 blocos repete o relatório (0/1 porta, 0/31 baús e barris). Esta versão dá 1/1 e 31/31 nas quatro rotações, sem o fosso e também se ele existisse.

O "antes" usa uma aproximação do `beard_thin`. Na encosta, o maior degrau de terreno cai de 12 para 8 blocos: ainda há arrimo de pedra visível no lado baixo do núcleo, e as alturas das peças chegam a diferir 22 blocos.

`teste_mobilia.py` (remonta as peças em terreno plano), `audit_scenarios.py`, `audit_structures.py`, `audit_structure_progression.py --check-all`, `percurso.py field_lab --todas`, `spacing.py`, `teste_exclusao.py` e `teste_criterios_usina.py` passam. A usina sai byte a byte igual após a generalização do montador.

## Para a nuvem

```console
python3 tests/geracao/teste_geracao.py --eula --so ascension:field_lab --por-relevo-prioridade 10 --minutos 60
```

Repetir na seed 19001918 os casos (2104, −472) e (1064, −3432). Conferir as nove peças em cada início, ausência de fosso, baús e porta a pé, soterramento e a aparência em morro. Chunks já gerados não mudam.
