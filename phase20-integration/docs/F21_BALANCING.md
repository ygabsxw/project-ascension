# Do primeiro veio à segunda fábrica

A [revisão de crafts](F21_CRAFT_REVIEW.md) consolida o ajuste posterior da oficina, com dez alternativas e quatro substituições adicionais. Os custos internos da Estrela abaixo continuam válidos.

A meta é uma campanha de cerca de um mês em dupla, com a mesma infraestrutura compartilhável por até quatro pessoas. Ainda falta medir esse ritmo em partida. O critério da primeira semana de ensaio é identificar onde a equipe repete coleta sem aprender uma mecânica ou desbloquear uma aplicação. Medir separadamente busca, construção e espera de máquina.

## Por que viajar

O primeiro contato rende uma prova reutilizável, uma cadeia industrial e uma escolha de equipamento. [Expedições](F21_EXPEDITIONS.md) traz alturas, biomas, nave, consumíveis e volta. [Materiais](MATERIALS.csv) separa consumidores internos dos usos do overlay. Cada nova emissão custa uma ametista. A primeira exige a prova e o marco da equipe. Cultivar depois consome diamante, ametista, substrato local e FE. Manter os custos de refino favorece trazer minério em quantidade na primeira viagem.

| Família | Primeira aplicação sugerida | Razão para voltar ou automatizar |
|---|---|---|
| Ascêndio | Ligar com sucata de netherita para a Montadora | Rotores, fundações das ligas Abissal e do Vazio, mineração profunda |
| Abíssio | Picareta de salvamento e trabalho submerso | Domínio Industrial e Liga de Ascensão |
| Lunário | Sensor orbital com Aço Lunar | Aço para as linhas Solar e Interplanetária. Pressurização continua exigindo O₂ |
| Solarita | Equipamento de calor e célula térmica | Alimenta as linhas de energia e mobilidade |
| Crionita | Equipamento de frio e Liga Criogênica | Célula, Quântica, Biotecnologia e Time Wand |
| Vóidio | Alcance e reparo com FE | Ressonador, voo avançado, liga Quântica e domínios Arcano e Dimensional |
| Astrálio | Liga Astral e ferramentas inquebráveis | Ressonador, Liga de Ascensão e fusões avançadas |

Sem alterar frequência. Os 7 blocos de Vóidio em 121 chunks da amostra V3 incluem espaços entre ilhas. Medir minutos em terreno elegível. A rota até o primeiro foguete usa tecnologia terrestre, o primeiro traje é nativo e o primeiro Dragão dispensa Vóidio. A Lua física fornece minério, mas o marco da campanha consulta a Lua Ad Astra.

## Escolhas de equipamento e indústria

Preservados os atributos e os modelos V3. O [quadro por família](F21_GEAR.md) e as matrizes [por peça](F21_GEAR.csv) e [por módulo](MODULES.csv) explicam as opções. Exemplo de custo de oportunidade para um peitoral Ascensão com três pontos é escolher entre escudo máximo, impulso orbital e distribuição de energia. Alcance, frio e respiração mantêm valor antes da armadura final. Uma peça de Vazio ou Interplanetária recupera um ponto por segundo com 240 FE antes dos descontos. Astral e Ascensão saem inquebráveis. O módulo temporário conserva desgaste anterior. Carga transferida não recebe desconto. A recarga do escudo acompanha o jogador para impedir trocas gratuitas. O corte 5×5 cobra por bloco e não acumula com Radial ou Ultimine ativo.

A Refinaria separa produto e resíduo. A Montadora recompensa paralelismo e o Fabricador concentra síntese e cultivo. Medir lotes concluídos e saldo do estoque ao testar automação. A fase preserva a opção Create e a primeira montagem manual. Ver [layouts e operação](INDUSTRY.md) e [242 receitas](RECIPES.csv).

## Oito domínios

Cada domínio ocupa o Fabricador durante 200 ticks a 512 FE/t. São 819.200 FE ao todo. Em cada linha se escolhe uma rota. As alternativas usam o mesmo intermediário caro. O custo de automação e as preferências da equipe orientam a escolha.

| Domínio | Linha que precisa funcionar | Alternativa ou teste |
|---|---|---|
| Industrial | Rotor de precisão + Liga Abissal | Separar um rotor para a síntese sem desmontar a Montadora |
| Energia | Célula térmica + bloco de redstone | Glowstone substitui o bloco. Regular a saída de células |
| Espacial | Sensor orbital + Liga Interplanetária | Fazer sensores em lote após obter metais da Lua, Vênus e Glacio |
| Quântico | Liga Quântica + fragmento de eco | Cristal do End permite repetir sem saquear mais cidades |
| Arcano | Liga do Vazio + livro encantado | Suporte de poções, fragmento ancestral ou essência de conjuração do Ars Nouveau. O chefe é opcional |
| Biótico | Liga Criogênica + blocos de mel e musgo | Âmbar de Jurassic Reborn e frasco de vidro permitem aproveitar a expedição paleontológica |
| Dimensional | Liga do Vazio + olho do End | Reservar pérolas e pó de blaze após abrir o portal |
| Computação | Liga Quântica + processador de engenharia do AE2 | Processador avançado do Refined Storage. Uma rede basta |

## Custo da primeira Star

O [modelo](F21_STAR_COST.csv) expande os lotes gerados, reaproveita sobras e separa o investimento nas três máquinas. A coluna de cada estrela é incremental. Base sem estoque inicial, sem melhorias ou recuperação térmica, receitas padrão e uma máquina de cada tipo. A soma dos ticks dividida por 20 representa trabalho serial ideal. Não inclui viagens, combustível, progressão de era, energia de terceiros ou tempo de logística. As entradas externas ficam na fronteira do Core, inclusive o controlador. Os oito certificados reutilizáveis exigem oito ametistas na primeira emissão, contabilizadas à parte. [Grafo de ingredientes e alternativas](F21_STAR.csv).

| Situação inicial | Ressonador | Primeira em FE e segundos | Segunda em FE e segundos | Terceira em FE e segundos |
|---|---|---:|---:|---:|
| Fábrica pronta | Estrela do Nether | 3.052.800 / 303 | 2.635.520 / 231 | 2.624.000 / 220 |
| Fábrica pronta | Controlador industrial | 3.431.680 / 317 | 2.635.520 / 231 | 2.624.000 / 220 |
| Construir a fábrica | Estrela do Nether | 3.910.400 / 477 | 2.493.440 / 194 | 2.670.080 / 231 |
| Construir a fábrica | Controlador industrial | 4.289.280 / 491 | 2.493.440 / 194 | 2.670.080 / 231 |

Com a fábrica pronta, o primeiro lote padrão usa um bruto de cada família e um segundo Vóidio. A Liga de Ascensão rende quatro unidades. Reserve uma para a síntese dos oito domínios com a amostra de Ascensão, mais 1.228.800 FE a 2.048 FE/t, já incluídas na tabela. A variação seguinte vem de sobras discretas de ligas e componentes. A rota industrial permite dispensar a estrela do Nether gastando mais FE. Automatizar domínios em paralelo reduz a espera se a geração sustentar a demanda.

## Destino das oito insígnias

Uma Star permite um traje completo (4), multiferramenta (1), espada (1), Síntese (1) e reserva industrial (1). Cada ferramenta clássica também custa uma. Colecionar simultaneamente as cinco clássicas, as quatro peças, a multiferramenta e Síntese custa 11. A segunda Star para coleção ou outro jogador aproveita a infraestrutura da equipe. Duas armaduras completas também cabem na primeira Star se a dupla abrir mão das demais aplicações por enquanto.

Uma única insígnia no espaço de catalisador serve aos dois novos lotes. A carcaça em série adiciona um bloco de ferro à rota comum e entrega quatro em vez de duas. A bobina em série entrega quatro com os mesmos materiais da bancada. Cada processo gasta 245.760 FE em 12 segundos ideais. Um lote de carcaças alimenta quatro de bobinas, totalizando 16 bobinas por 1.228.800 FE. O desafio sugerido é montar o segundo Fabricador usando esses lotes e manter a linha anterior operando. Nenhuma dispensa da certificação inicial ou geração gratuita de ligas.

## Economia e combate

[Auditoria de economia](ECONOMY_AUDIT_F21.md) e [60 candidatos](F21_OP.csv) descrevem as três novas intervenções seletivas entre 14 substituições, a alternativa Infinity e 242 proteções de EMC e Replication. As rotas de fábrica de alto rendimento permanecem. [Combate](F21_BOSSES.md) especifica como comparar dez grupos de encontros. Sem alterar vida, dano ou IA, sem novos itens criativos. O bônus opcional de fragmentos fica separado do overlay principal.
