# Cidades de verdade: plano para aprovação

Só o subúrbio entrou no piloto, descrito no fim deste documento. A tabela original projeta as sete cidades juntas. Prévia do traçado original em `project-ascension-temporario/imagens/cidade_hospital_prototipo.png` (`python tools/previa_cidade.py`, peças reais montadas à mão em chão plano).

## Correção do piloto em 31/12/2026

A previsão original de 100,5% foi refutada pelo servidor em `01c3322`. A grade 58/24 entregou 16 dos 30 bairros de referência. O reteste volta a 48/20, com zona quadrada de sete chunks e distância radial acima de oito. No cálculo sobre as duas seeds, 27 dos 30 pivôs antigos passam pela proteção das vilas. A meta é pelo menos 24 no servidor. Os valores a seguir descrevem o plano e o piloto anteriores. Resultados, riscos e comandos atuais em [cidades-validacao.md](cidades-validacao.md#reteste-do-subúrbio).

## Ideia

Cada construção urbana continua sendo a mesma construção, com o mesmo ID, e vira o **centro de uma cidade menor**: ruas e lotes da Cidade Moderna crescem em volta dela. A metrópole fica como está.

Não proponho mudar esses prédios para dentro da metrópole: a missão e o `/locate` procuram pelo ID da construção, e um prédio dentro da cidade deixaria de ser essa construção.

## Quem muda

| Construção | Vira | Raio | Missão | Espaçamento do sorteio (chunks) |
|---|---|---|---|---|
| residential_suburb | bairro residencial | 84 | sim | 48 → 59 |
| abandoned_hospital | bairro do hospital | 84 | sim | 53 → 69 |
| shopping_arcade | centro comercial | 84 | sim | 52 → 60 |
| metro_station_ruin | largo da estação | 68 | sim | 52 → 56 |
| p19_city_rescue_hq | vila de poucas quadras na floresta | 68 | não | 62 → 62 |
| p19_city_sports_ground | vila em volta do campo | 68 | não | 91 → 86 |
| p19_city_mangrove_clinic | palafitas no mangue (pede passarelas novas) | 68 | não | 47 → 47 |

**Continuam isoladas:** centro de dados, fábrica de automóveis e siderúrgica (indústria fora da cidade, só ganham um trecho de acesso); universidade (já é um campus); vila operária e vila medieval (já são vilas); viaduto e estação ferroviária; fazendas, minas, postos, laboratórios, bases, faróis e usinas.

## Quantidade de lugares para explorar

Pelo cálculo do próprio `tools/f19/spacing.py`, a quantidade por área de cada uma das sete fica entre 97% e 101% da atual, a das demais construções de superfície nossas entre 96% e 100% ou mais, e o total em 100%. O espaçamento muda para compensar o que passa a disputar lugar. É cálculo, não contagem no jogo, e não inclui o efeito sobre as construções de outros mods, que cedem mais lugar quando as nossas crescem.

## Ruas

- Ruas acompanham o relevo (`terrain_matching`) e terminam em retorno ou pracinha, peças que já existem.
- Cada lote tem fundação própria e não há aplainamento, como no piloto da usina. Por isso o estilo do terreno precisa ser aprovado antes.
- Sem galerias de esgoto nas cidades menores.
- Tamanho variável: o sorteio escolhe quantos trechos e quais lotes.

## Missões

IDs das construções e das missões não mudam, então o progresso salvo continua. A missão deve passar a completar ao chegar à cidade, não só ao prédio central: ainda não conferi no código do FTB Quests qual área ele usa. Só terreno novo recebe cidades; o que já foi gerado fica igual.

## Riscos

- **Loot:** cada lote traz os baús da Cidade Moderna, e haverá mais deles no mundo. Sugiro lotes com loot mais fraco nas cidades menores.
- **Relevo forte:** o jigsaw deixa de fora as peças que não cabem, e a cidade pode sair pequena. Lotes vizinhos em alturas diferentes pedem escadas ou muros.
- **Desempenho:** o tempo de geração não foi medido. Medir com o [teste de geração](teste-geracao.md) antes de liberar.

## Ordem

1. Só o subúrbio, jogável, para o Cauê aprovar.
2. Hospital, centro comercial e estação.
3. Vilas da floresta e do campo.
4. Palafitas.

**Para decidir:** o modelo "cidade em volta, mesmo ID", o loot dos lotes e manter a indústria isolada.

## Piloto do subúrbio em 31/12/2026

A branch `dev3/cidade-suburbio` parte de `6d82e8d`. O ID continua `ascension:residential_suburb`. O encaixe `ascension:centro` fica na avenida, diante do cenário central. Os três sorteios de abertura conservam os pesos de enchente, quarentena e incêndio. O bote foi para a pracinha alagada, o posto de triagem fica do outro lado da avenida e a casa do morro abre para a rua pela entrada da garagem. O gerador está em `tools/structures_p12/suburbio.py`.

A avenida e as travessas usam `terrain_matching`. Os lotes rígidos ligam direto na calçada, com cortina de pedra de até 14 blocos e escadas de serviço. A área escrita alcança 60 blocos do pivô e o espaçamento reserva 64. Usar o traçado menor que o esboço de 84 permite manter os três cenários e uma malha contínua sem aumentar a prioridade sobre a usina. Asfalto e cascalho se desfazem nas pontas. A cidade não tem esgoto nem nivelamento global.

A alameda tem quatro lotes laterais e a outra travessa tem dois ou quatro. Outros cinco se voltam para a avenida. A mercearia tem toldo e balcão, o estacionamento tem duas vagas ocupadas, e a praça tem bancos e árvores. As cópias dos quatro modelos residenciais da metrópole, do parque e do baldio só mudam no bairro. Houve correções nas duas portas dos fundos, no jardim de entrada e na varanda, além de portas de madeira no lugar das metálicas para dispensar redstone. A despensa dos anexos sorteia uma ou duas vezes entre pão, maçã, papel, graveto e linha. Não recebe os bônus da fase 16. Na variante A, onde o gerador podia omitir o sótão, o baú já existente do andar superior recebe a reserva. B mantém o sótão e C mantém o cofre.

### Verificações locais

- `python tests/geracao/teste_suburbio.py` monta os NBT com rotações e pools reais, sorteio Python e alturas sintéticas. O percurso parte do asfalto no pivô, com dois blocos de passagem, passo de até um bloco e escadas. Confere as entradas de rua, a célula de cada porta e um vizinho do recipiente, além da tampa livre nos baús. Nas oito montagens por relevo (plano, inclinado e acidentado), 645/645 portas, 107/107 baús e 26/26 barris com tabela por relevo. Nenhum molde escreveu fora das caixas. Isso mede a escrita direta, sem árvores, fluidos ou outras estruturas do mundo.
- `python tools/audit_scenarios.py residential_suburb`, `python tools/audit_structures.py --shard 13/1000` (índice desta revisão) e `python tests/geracao/teste_exclusao.py` passaram. Sem bloco acima da etapa nas regras de `fe2f80d`. O piloto mantém as grades anteriores das demais estruturas, inclusive o aviário. Os nomes de grupos de exclusão dependem dos raios, por isso os arquivos de terceiros foram reagrupados. O raio de proteção do bairro contra os três covis é de seis chunks e contra o cemitério, cinco.
- A grade do bairro passou de 48/20 a 58/24, mesmo salt 120102. Ao aumentar a zona de vilas de 5 para 8, o modelo de `tools/f19/spacing.py` projeta 100,5% da frequência anterior pela razão dos espaçamentos ao quadrado, corrigida por exp(0,634 − 0,130) e pela área livre de vilas. As outras grades não mudaram, mas há mais espaço reservado para o bairro e a maior perda estimada de uma vizinha é 4,6%. Em 800 × 800 chunks, nas seeds 19001918 e 20261230, restaram 147 e 151 candidatos após excluir vilas, ante 248 e 239. São candidatos antes de testar os biomas e as demais exclusões. A contagem de bairros reais continua pendente.

### Custo por bairro

| Medida | Antes, três variantes | Piloto, 384 combinações sem contar rotações |
|---|---:|---:|
| Peças em uma ocorrência | 1 | 15 ou 17 |
| Entradas de bloco, inclusive ar | 42.592–66.528 | 99.123–121.564 |
| Blocos sem ar após substituir os jigsaws | 13.782–18.812 | 39.460–49.129 |
| Entidades com NBT explícito, sem jigsaws | 3–5 | 14–19 |
| Posições de entidades de bloco vanilla identificadas pelo ID | 9–36 | 28–96 |

As duas últimas linhas se sobrepõem. Há barris e metades de cama que criam entidades sem dados explícitos. Somente o servidor pode confirmar o total carregado com os blocos de mods, o tempo de geração e o impacto dos barris após aplicar a etapa de loot do Dev 5. Medir também o percurso, a borda, a frequência e o acionamento da missão em chunks novos antes de estender o modelo.
