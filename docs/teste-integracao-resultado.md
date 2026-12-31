inconclusivo
PARCIAL — itens 1 e 2 medidos; 3 a 8 em andamento

# Teste de integração 0.9.1 (`c8d083b` contra a main `c135a3a`)

Linux, 4 CPU, 15 GB, Java 21.0.13, NeoForge 21.1.269, `-Xms2G -Xmx8G`, seed 19001918, servidor descartável em `127.0.0.1`, EULA autorizada pelo dono para teste. Usina nuclear e subúrbio ficam fora (outra sessão).

## 1. O servidor sobe

Sim. Um arranque limpo de cada revisão, em mundo novo, sem mod de medição.

| | main `c135a3a` | 0.9.1 `c8d083b` |
|---|---|---|
| Mods (conferidos pelo `install_server.py --verify`) | 339 | 336 |
| Tempo até `Done`, relógio | 185,2 s | 176,7 s |
| Tempo que o próprio servidor informa no `Done` | 71,4 s | 69,0 s |
| RSS 90 s após o `Done` (pico igual) | 7.079 MB | 7.971 MB |
| Heap usado após GC forçado | 2.672 MB | 2.672 MB |
| Metaspace | 807 MB | 805 MB |
| `stop` até o processo sair (sem jogador) | 1,8 s | 1,8 s |
| Linhas WARN / ERROR no `latest.log` | 1.371 / 394 | 1.366 / 394 |

O RSS é uma amostra por revisão com heap de 2 a 8 GB. O G1 decide quanto reservar, e o heap vivo é o mesmo. Não dá para afirmar que a 0.9.1 gasta mais.

**ERROR e WARN novos: nenhum de verdade.** A comparação (`tests/integracao/comparar_logs.py`, por mensagem sem números) aponta 2 linhas "novas", e as duas têm par na main com outro texto variável:

- `mixin`: o aviso `maxShiftBy` do `crittersandcompanions` muda só o sufixo gerado do nome do método.
- `biolith`: `Feature order cycle found` cita `bloomingnature:cypress_fields` na 0.9.1 e `bloomingnature:aspen_forest` na main, uma linha em cada.

Sumiram 7: os 4 avisos de `refmap` do Xaero, a correção de `config/ssrd-common.toml` e os pares das duas linhas acima.

| Termo citado (linha ou pilha) | main | 0.9.1 | novos |
|---|---|---|---|
| `ascension` | 0 | 0 | 0 |
| `kubejs` | 386 (385 WARN, 1 ERROR) | 386 (385 WARN, 1 ERROR) | 0 |
| `lootr` | 1 WARN | 1 WARN | 0 |
| `ftbquests` | 0 | 0 | 0 |
| `lithostitched` | 0 | 0 | 0 |

Já existentes nas duas: o ERROR do KubeJS é `Couldn't load tag jurassicreborn:blueprint_variants`; o WARN que cita `loot` é uma opção ausente do Lightman's Currency; 291 ERROR de loot tables e 60 de receitas de mods ausentes.

## 2. KubeJS, receitas e missões

| | main | 0.9.1 |
|---|---|---|
| Scripts de startup | 2/2, 0 erros, 0 avisos | 2/2, 0 erros, 0 avisos |
| Scripts de servidor | 8/8, 0 erros, 0 avisos | 8/8, 0 erros, 0 avisos |
| Receitas carregadas | 76.132 | 76.132 |
| Receitas lidas pelo KubeJS (ignoradas) | 75.206 (4.668) | 75.206 (4.668) |
| KubeJS: adicionadas / removidas / modificadas / falhas | 70 / 17 / 14 / 0 | 70 / 17 / 14 / 0 |
| FTB Quests: grupos / capítulos / missões / recompensas | 16 / 121 / 1.336 / 7 | 16 / 121 / 1.336 / 7 |

Os WARN do KubeJS (`Failed to parse recipe ... Falling back to vanilla`) são receitas de outros mods e têm a mesma contagem nas duas. Não foi conferido em jogo se cada missão ajustada se completa.

## 3 a 8

Em andamento.
