# Cidades de verdade: plano para aprovação

Nada foi implementado. Prévia do traçado: `project-ascension-temporario/imagens/cidade_hospital_prototipo.png` (`python tools/previa_cidade.py`, peças reais montadas à mão em chão plano).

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
