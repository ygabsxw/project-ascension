aprovado
FINAL

# Teste final de liberação 0.9.1 (`7b7886a`)

Uma ressalva: no segundo reinício do mundo antigo, 3 baús de loot fechados viraram baús do Lootr (item 2).

Ambiente: Linux, 4 CPU, 15 GB, Java 21.0.13, NeoForge 21.1.269, `-Xms2G -Xmx8G`, seed 19001918, servidor descartável em `127.0.0.1`, EULA autorizada pelo dono para teste. Roteiros de `tests/integracao`, adaptados fora do repositório. `pack/`, `tools/` e construções não mudaram.

## 1. Servidor: passou

Pacote montado com `tools/pack.py build` e instalado com `tools/install_server.py`.

| | Resultado |
|---|---|
| Mods | 336 |
| `Done` | 171,9 s de relógio (63,6 s informados pelo servidor) |
| KubeJS | startup 2/2 e servidor 8/8, 0 erros e 0 avisos |
| Missões | 1.336 (16 grupos, 121 capítulos); 76.132 receitas |
| Linhas ERROR / WARN | 394 / 1.366, as mesmas contagens do relatório de `c8d083b` |

Nenhum ERROR novo. A comparação foi contra um arranque da main `c135a3a` feito nesta rodada (394 ERROR), porque o log de `c8d083b` não está no repositório. A única linha "nova" é um WARN do `crittersandcompanions` que só muda o sufixo do nome do método.

## 2. Mundo antigo: passou, com ressalva

Mundo criado na `c135a3a` com `field_lab`, `industrial_bunker`, `medieval_hamlet`, `industrial_village`, a colônia lunar, um baú e um barril com itens, um baú com tabela de loot e blocos de mods. Atualizado pelo [guia](atualizacao-0.9.1.md); `install_server.py --verify` aceitou os 336 mods.

| Comparação com o mundo na main | 1ª abertura | 2º reinício |
|---|---|---|
| Chunks com os mesmos blocos | 269/269 | 266/269 |
| Chunks com as mesmas entidades de bloco (1.077) | 269/269 | 266/269 |
| Inícios de estrutura (17) | iguais | iguais |

Nos 3 chunks diferentes, um `minecraft:chest` em cada virou `lootr:lootr_chest` na mesma posição e com a mesma tabela: o baú colocado à mão (`field_radio`), um `field_pressure` e um `p12_industrial_village`. Nenhuma outra diferença de bloco. É a conversão que o Lootr faz em baú com loot ainda não aberto, e o Lootr já estava na main. Não foi testado se os mesmos 3 baús mudam ao reiniciar sem atualizar.

- Nenhum aviso de bloco, item ou entidade ausente. Na 1ª abertura há o aviso esperado de `ssrd` e dos mods do Xaero `-> MISSING`.
- `tools/backup.py save` recusou o mundo com outro nome (`Mundo world ausente`) e passou numa cópia com `level-name=world`. A restauração não foi testada.

## 3. Parada após 512 chunks novos: fechou nas 3

Só os 336 mods. `forceload` de 2 × 256 chunks no Overworld, em área nunca gerada, `forceload remove all` e `stop` em seguida.

| Rodada | x = z (blocos) | Geração | `stop` até o processo sair | `Saving worlds` até salvo |
|---|---|---|---|---|
| 1 | 16000 | 120,1 s | **10,0 s** | 7,8 s |
| 2 | 32000 | 107,9 s | **7,0 s** | 6,0 s |
| 3 | 48000 | 95,1 s | **7,6 s** | 5,7 s |

Nenhuma precisou ser morta nem de `jstack`.

## 4. `tests/geracao/Medicao.java`: compila

`javac` saiu com 0 contra o servidor `7b7886a` (só a nota de API obsoleta). O teste de geração não foi rodado.

## O que não foi medido

- Cliente, entrada de jogador, abrir baús como jogador, inventário, pontos de mapa e máquinas em funcionamento.
- Parada depois de gerar ou carregar Lua e órbita nesta revisão: o problema conhecido de salvamento após a Lua **não foi retestado**. Também não com jogadores conectados.
- Teste de geração (usina, aviário, subúrbio), construções novas, acesso, loot de barris e as construções do espaço.
- Memória, TPS e outras seeds.
- Mundo antigo grande: só 269 chunks em 6 regiões (Overworld e Lua).
- Voltar para a versão anterior.
