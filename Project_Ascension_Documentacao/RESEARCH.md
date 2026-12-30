# Pesquisa e descobertas científicas (Fase 18)

Situação: implementado nos arquivos-fonte e validado de forma estática. A execução dentro do Minecraft ainda está pendente.

## Como funciona

As descobertas são um arquivo opcional no livro de quests. Não há moeda de pesquisa, temporizador, segunda árvore obrigatória nem bloqueio de receita. O jogador entra pela área que quiser; as dependências só apontam para o conhecimento necessário e, quando há rotas alternativas, qualquer uma delas serve.

Cada descoberta traz o conceito, a aplicação no jogo, os mods envolvidos, uma atividade e um benefício ou uso prático.

| Arquivo | Capítulo | Quests |
|---|---|---:|
| `ciencia_engenharia` | Descobertas · Engenharia e Energia | 13 |
| `ciencia_materia_vida` | Descobertas · Matéria e Vida | 22 |
| `ciencia_computacao_nuclear` | Descobertas · Computação e Física Nuclear | 13 |
| `ciencia_espaco_fenomenos` | Descobertas · Voo, Espaço e Fenômenos | 17 |

Fonte: `tools/questbook_data/p18_science.py`. Chaves `p18sci_*`.

## Áreas e evidências

A coluna de eras é uma orientação de leitura, não um bloqueio. Entre parênteses está o tipo de prova de cada atividade.

| Área | Eras | Descobertas |
|---|---|---|
| Engenharia mecânica | I a III | Energia em Movimento (avanço); Medir Antes de Crescer (avanço + item); Velocidade sob Controle (avanço); Calor que Vira Trabalho (avanço); Movimento Programado (avanço + item) |
| Engenharia elétrica | III a V | Corrente Elétrica (avanço); Quanto Passa por Aqui? (item); Guardar para Depois (item); Projeto de Rede Elétrica (manual) |
| Automação | II a V | Processar com o Ar (avanço); Montagem em Sequência (avanço); A Fábrica que se Repõe (avanço) |
| Computação e robótica | IV a VI | O Primeiro Programa (item + manual); Ligar Computador e Máquina (item); Ler a Base em Números (manual); Inventário Total (manual); Estoque Mínimo (item + manual); Robô no Campo (item + manual); Sala de Controle (item + manual); Guardar e Imprimir (item) |
| Química | I a V | A Primeira Reação (avanço); Separar uma Mistura (manual); Quebrar a Água (item + manual); Fermentação (item); Cadeias Longas (item) |
| Materiais | III a VI | Semicondutores (item); Ferro com Medida de Carbono (avanço); Chapa para Esforço Pesado (item); Fundir em Escala (avanço); Metal que não Enferruja (item) |
| Física nuclear e partículas | VI a VII | Ouvir o Invisível (avanço); Tempo, Distância, Barreira (avanço + item); Do Minério ao Combustível (avanço); Duas Barreiras de Segurança (manual); Colidir para Aprender (item + manual) |
| Genética e paleontologia | II a VI | Escavar sem Quebrar (avanço); Floresta de Pedra (avanço); Código Verde (avanço); Jardim Pré-histórico (avanço); Esqueleto em Pé (avanço); Biblioteca Genética (item); O Gene da Abelha (item) |
| Biologia, agricultura e mar | I a V | Sementes que Dormiram (avanço); Clima numa Caixa (avanço); Registro de Campo (avanço + item); Coleta no Recife (avanço); Respirar Lá Embaixo (avanço) |
| Engenharia naval e aeronáutica | IV a VI | Ação e Reação (avanço); Mais Leve que o Ar (avanço); Voar por Instrumentos (item); O Peso da Água (manual) |
| Astronáutica, órbita e astronomia | VI a VIII | Caderno do Céu (item); Mover-se sem Chão (avanço); Medir uma Órbita (manual); Mundos Comparados (avanço); Outra Estrela (avanço) |
| Fenômenos dimensionais e mágicos | III a VIII | O Campo que Cerca Tudo (item); Outra Camada do Mundo (item); Estar em Dois Lugares (avanço); Par Emaranhado (item); Guardar um Lugar (avanço) |
| Tecnologia cósmica | VIII a X | Dobrar a Distância (avanço); Fora do Espaço Comum (avanço); Laboratório de Fronteira (manual) |

- **avanço**: usa um avanço nativo do mod, que em geral registra a ação ou o item obtido. Vale também para quem já o tinha antes de abrir o capítulo.
- **item**: detecta a posse do item. Não prova que a máquina funcionou.
- **manual**: o jogador confirma. É usado quando o pack não detecta a operação, como separar a rede elétrica em setores ou testar o alarme do reator.

## Benefícios

| Tipo | O que o jogador recebe |
|---|---|
| Schematics | Indicação de um arquivo `ascension_*` que já vem no pack. A quest não libera nada. |
| Programas Lua | Biblioteca em ROM, disponível em qualquer computador avançado ou comum. |
| Receitas alternativas | Cinco rotas opcionais, abertas a todos. |
| Recompensas | XP, blocos decorativos, insumos comuns e as tabelas já existentes no livro. |

Schematics novos citados: `ascension_chemistry_lab` e `ascension_power_substation`.

## Biblioteca Lua

Os programas ficam em `pack/kubejs/data/computercraft/lua/rom/programs/ascension/`. O arquivo `rom/autorun/ascension.lua` põe essa pasta no caminho do shell, então basta digitar o nome. Sem ele, o caminho completo também funciona: `/rom/programs/ascension/energia`. A ajuda abre com `help ascension`.

| Comando | Periférico | Função |
|---|---|---|
| `energia` | `energy_storage` | Carga total, saldo entre leituras e lista de baterias |
| `tanques` | `fluid_storage` | Quantidade por fluido |
| `inventario [texto]` | `inventory` | Soma dos itens, com filtro por nome |
| `estoque <item> <mínimo> [lado]` | `me_bridge` ou `rs_bridge` | Redstone ligada abaixo do mínimo |
| `reator [lado]` | `fissionReactorLogicAdapter` | Estado, alarme em redstone e SCRAM |
| `telemetria` | `sputnik` | Física, espaço profundo e bioma |
| `fazenda <comprimento> <largura>` | turtle com ferramenta | Colhe o que está maduro e replanta |
| `painel` | os três genéricos | Resumo em monitor |

Limites:

- Não usam HTTP, `pastebin`, `loadstring` nem código remoto.
- Sem o periférico, o programa explica o que falta e encerra.
- Os textos dos programas não têm acento, porque a fonte do CC: Tweaked não é UTF-8.
- `reator` é uma segunda proteção. O SCRAM por redstone do Logic Adapter continua necessário: um computador desligado ou em chunk descarregado não protege nada.
- Os programas atualizam só enquanto estão abertos. Nada roda em segundo plano no servidor.

## Receitas alternativas

Arquivo: `pack/kubejs/server_scripts/06_ascension_phase18_research.js`. As receitas originais continuam disponíveis.

| ID | Resultado | Entrada | Motivo |
|---|---|---|---|
| `ascension:p18_electron_tube_silicon` | 2 Electron Tubes | silício, 4 redstone, 2 placas de ferro, 2 painéis de vidro | Troca redstone por semicondutor |
| `ascension:p18_peripheral_casing_polymer` | 2 Peripheral Casings | 4 aços, 4 plásticos, 1 circuito básico | Rota de quem já tem polímero |
| `ascension:p18_storage_disc_batch` | 4 Storage Discs | 4 pepitas de ferro, 4 plásticos, 1 Basic Circuit | Facilita guardar sequências genéticas |
| `ascension:p18_sturdy_sheet_steel` | 1 Sturdy Sheet | pó de obsidiana e placa de aço, com calor | Troca lava por aço |
| `ascension:p18_polymer_resin_ethanol` | 1 Polymer Resin | areia e 250 mB de etanol, com calor | Rota vegetal, menos eficiente que as de biodiesel e nafta |

Nenhum resultado é item travado por era ou excluído do EMC. Nenhuma receita devolve os próprios ingredientes.

## Verificação

Feito fora do jogo:

- IDs de itens, avanços e dependências do módulo conferidos no índice dos JARs instalados.
- Sintaxe do KubeJS conferida com `node --check`.
- Programas Lua interpretados em Lua 5.1 e executados com periféricos simulados, incluindo o disparo do SCRAM e o caso sem periférico.

Pendente no jogo:

1. Digitar `help ascension` e `energia` num computador recém-colocado.
2. Ler uma bateria, um tanque e um inventário de mods diferentes pelo Wired Modem.
3. Rodar `estoque` com ME Bridge e com RS Bridge.
4. Testar `reator` em mundo de teste, com pouco refrigerante.
5. Rodar `fazenda` numa plantação pequena com baú atrás do início.
6. Abrir `telemetria` com um Sputnik em órbita.
7. Conferir as cinco receitas no JEI e produzir uma de cada.
8. Confirmar que os avanços já obtidos completam as quests num mundo existente.
