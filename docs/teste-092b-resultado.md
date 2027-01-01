reprovado
FINAL

# Teste 0.9.2b no servidor (revisão 9c8df96), seed 19001918

Servidor descartável em instalação limpa (`pack.py build`, NeoForge 21.1.269, Java 21, 4 CPU, Linux), EULA autorizada pelo dono. Medidores trazidos de `claude/teste-092`; `perfil_bairros.py` mantido o desta branch (sem `--corrigir`). `pack/`, `tools/` e construções não mudaram.

## 1. Scripts no jogo — aprovado

02, 08 e 09 rodaram sem erro de Rhino nem linha `ascension_ruas:`/`ascension_comodos:` (pack entregue, sem correção). 08 escreveu **11** blocos, 09 **26**. Registro: envoltório de `global.ascensionEditorBairro` (`tests/integracao/zz_medir_inicio.js`). 10 pontos (12×12 chunks cada), 6 tipos:

| Ponto (x,z) | Tipo | 08 | 09 |
|---|---|---:|---:|
| -2160,2480 | subúrbio | 0 | 16 |
| 2672,3952 | subúrbio | 0 | 0 |
| 5760,4720 | subúrbio | 0 | 0 |
| 1792,-3760 | subúrbio | 11 (5 escadas de mão, 4 degraus, 2 andesitos) | 0 |
| 5552,4496 | hospital | 0 | 1 |
| -1584,1872 | hospital | 0 | 9 |
| -432,-2128 | galeria | 0 | 0 |
| 896,-2176 | metrô | 0 | 0 |
| -3552,-3808 | resgate | 0 | 0 |
| -7248,-496 | clínica do mangue | 0 | 0 |

O `locate` também indicou (-5024,-2128) e (3520,11984, campo esportivo), mas não nasceu cidade ali; troquei os dois.

## 2. Tempo por chamada — aprovado

Cópias instrumentadas do `perfil_bairros.py` (sem `--corrigir`), os 10 pontos chunk a chunk por `forceload`, em ms:

| Chamada | n | mediana | p95 | máximo | >50 ms |
|---|---:|---:|---:|---:|---:|
| 08 carga | 240 | 0,19 | 0,46 | 2,6 | 0 |
| 08 tick | 680 | 0,69 | 1,74 | 31,2 | 0 |
| 09 carga | 708 | 0,08 | 0,23 | 6,3 | 0 |
| 09 tick | 584 | 1,24 | 2,26 | 22,1 | 0 |

Reentrada: 0. Chunk carregado de dentro das chamadas: 0. Fila expirada sem trabalhar: 0 nos dois. Fila cheia: 0. Pela metade: 87 no `08` (esperando vizinho; inclui bordas da área carregada), 0 no `09`. O `08` viu vizinho indisponível 14 004 vezes (conta cada nova tentativa; não carrega).

## 3. Árvores e ruas, com e sem 08/09 — reprovado (3 desníveis seguem sem ligação)

- Tronco/folha em cômodo coberto (53 372 posições da máscara): **26 sem os scripts, 0 com eles**.
- Desníveis de 2 a 18 entre colunas vizinhas da rua do subúrbio: **7 sem ligação sem os scripts, 3 com eles** (4 ligados; dos 7, 1 é do subúrbio 2672,3952 e 6 do 1792,-3760). Falhas:
  - (2661,72,3954) → (2660,76,3954): ar em y 73–75 sob a pista de cima; a escada não tem apoio. Causa: vão atrás do desnível.
  - (1744,65,-3759) → (1744,69,-3760): ar em (1744,67,-3760); mesma causa.
  - (1744,66,-3758) → (1743,68,-3758): apoio e ar corretos, mas nada escrito. Causa provável, não confirmada: o vizinho fica no chunk ao lado (divisa x=1744) e não estava pronto nos 160 ticks.
- Nada além do previsto foi escrito: 26 `oak_leaves` → `cave_air`, 11 `air` → degrau/andesito/escada; 0 outras, e as 37 continuavam no mundo salvo. Nenhum tronco precisou sair.
- A comparação bloco a bloco entre as duas rodadas **não serve** para isso: o gerador muda minério, grama e copas entre rodadas (milhares de diferenças por ponto).

## 4. Parada logo após gerar cidade nova — aprovado

Pack sem instrumentação, `forceload` de 14×14 chunks em bairro novo e `stop` (um servidor por parada), do comando ao processo sair:

| Subúrbio | gerar | stop |
|---|---:|---:|
| 1792,-3760 | 67,6 s | **3,6 s** |
| 5760,4720 | 70,3 s | **4,6 s** |
| -2160,2480 | 54,2 s | **5,8 s** |

Nenhuma travou e não houve erro de script.

## 5. Fluidos do Cosmonautics — aprovado

Nenhum id das linhas 9 a 30 de `04_ascension_phase17_space.js` ficou de fora (8/8 combustíveis, 3/3 oxidantes; os 11 fluidos existem no registro). O `for (const ... of ...)` percorreu a lista certo no Rhino (sonda `a,b,c`).
- `rocketnautics:rocket_fuel` (37): ad_astra:{cryo_fuel,fuel,hydrogen}; createdieselgenerators:{diesel,flowing_diesel,flowing_gasoline,gasoline}; mekanism:{flowing_hydrogen,hydrogen}; minecraft:lava; modern_industrialization:{boosted_diesel,diesel,hydrogen,naphtha}; oritech:{still_diesel,still_fuel,still_naphtha}; pneumaticcraft:{diesel,gasoline,kerosene,lpg}; tfmg:{diesel,flowing_diesel,flowing_gasoline,flowing_hydrogen,flowing_kerosene,flowing_lpg,flowing_napalm,flowing_naphtha,gasoline,hydrogen,kerosene,lpg,napalm,naphtha}
- `rocketnautics:oxidizer` (6): ad_astra:oxygen, mekanism:oxygen, minecraft:water, modern_industrialization:oxygen, tfmg:{air,flowing_air}

## Não medido e medidores
Cliente e caminhada nos degraus/escadas; rota alternativa em volta dos 3 desníveis; campo esportivo (não nasceu nos pontos testados); tempos com jogador voando (a carga foi por `forceload`); luz, mapas de altura e colisão do Sable (não refeitos aqui); a causa do desnível de (1744,66,-3758). Nas rodadas de geração, `randomTickSpeed`, fogo e mobs ficaram desligados.
Medidores novos, só em `tests/integracao`: `roteiros/teste092b.py`, `analisar092b.py`, `zz_medir.js`, `zz_medir_inicio.js`. Resultado geral reprovado pelo item 3; itens 1, 2, 4 e 5 aprovados.
