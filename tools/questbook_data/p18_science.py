"""Fase 18.2: descobertas científicas.

A maioria das atividades usa avanços nativos dos mods: eles registram a ação (gerar torque, ligar um fio,
formar um multibloco) e valem também para quem já fez aquilo antes de abrir o capítulo.
Os benefícios são opcionais: schematics e programas Lua já vêm no pack, e as receitas alternativas de
06_ascension_phase18_research.js ficam livres para todos.
"""
from questbook_data.p18_common import N, tree_chapter


def _engenharia():
    return tree_chapter("ciencia_engenharia", "Descobertas · Engenharia e Energia",
                        "Mecânica, eletricidade e automação", "create:stressometer", [
        N("p18sci_00", "Arquivo de Descobertas", "Como usar estes capítulos", """
Cada descoberta liga uma ideia de ciência a algo que você faz no jogo. Quase todas se completam sozinhas, inclusive com o que você já fez antes de chegar aqui.
Nada deste arquivo libera máquina, minério ou era. O ganho é prático: schematics para copiar, programas Lua para usar e receitas alternativas para escolher.
Comece pela área que interessa hoje. Mecânica e química combinam com o início; órbita e dobra só fazem sentido bem depois.""",
          "?Li como o arquivo funciona", rewards="30;minecraft:writable_book"),
        N("p18sci_m1", "Energia em Movimento", "Torque com água", """
Uma roda-d'água transforma água corrente em rotação. No Create, rotação tem duas medidas: velocidade, em RPM, e capacidade de esforço, em SU.
Coloque a roda onde a água empurre as pás e ligue um eixo. A direção da água define o sentido do giro. Se nada girar, confira se a água corre em vez de ficar parada.
Benefício: o schematic ascension_workshop_hall tem espaço livre para eixos, correias e a primeira linha.""",
          "A:create:water_wheel|Gere torque com uma roda-d'água", "p18sci_00", "60;create:shaft*8"),
        N("p18sci_m3", "Medir Antes de Crescer", "RPM e esforço", """
Medir evita a parada mais comum do Create: a rede pede mais esforço do que a fonte entrega e tudo trava ao mesmo tempo.
Ponha um Stressometer e um Speedometer na mesma linha de eixos e olhe com os óculos do engenheiro. O primeiro mostra o esforço usado e o disponível; o segundo, a velocidade.
Se travar, tire a última máquina que entrou. Aumentar a velocidade também aumenta o esforço pedido por cada máquina.""",
          "A:create:stressometer|Leia o esforço com os óculos;create:speedometer", "p18sci_m1", "60;T:pecas_engenharia"),
        N("p18sci_m4", "Velocidade sob Controle", "Transmissão ajustável", """
Máquinas diferentes pedem velocidades diferentes. Engrenagens dobram ou reduzem pela metade; o Rotation Speed Controller escolhe o valor exato.
Encaixe uma engrenagem grande em cima dele, na horizontal, e ajuste o número na lateral. A mudança vale para tudo o que vier depois da engrenagem.
Use para acelerar só a prensa ou o triturador, sem pagar esforço extra na fábrica inteira.""",
          "A:create:speed_controller|Ajuste uma rede com o controlador", "p18sci_m3", "80;create:large_cogwheel*2"),
        N("p18sci_m5", "Calor que Vira Trabalho", "Motor a vapor", """
O motor a vapor usa três coisas ao mesmo tempo: água entrando, calor embaixo e tamanho de caldeira. A que faltar primeiro limita o nível.
Encoste o motor num tanque com água corrente e queimadores acesos embaixo. Olhe a caldeira com os óculos para ver qual das três está segurando o resultado.
É o passo natural quando rodas e moinhos já não bastam para trituradores e serras grandes.""",
          "A:create:steam_engine|Gere torque com vapor", "p18sci_m3", "100;minecraft:coal*32"),
        N("p18sci_m6", "Movimento Programado", "Sequências sem computador", """
O Sequenced Gearshift executa uma lista de instruções a cada pulso de redstone: girar um ângulo, mover um pistão por certa distância, esperar e repetir.
Com ele dá para abrir um portão, mover uma mesa de trabalho e voltar ao ponto exato. Se a peça parar fora do lugar, confira se nada mudou a velocidade no meio da sequência.
Quando a lógica pedir condições e contas, passe para a área de computação.""",
          "create:sequenced_gearshift;~A:create:clockwork_bearing|Monte uma estrutura em Clockwork Bearing", "p18sci_m4", "80;minecraft:redstone*24"),
        N("p18sci_a1", "Processar com o Ar", "O mesmo ventilador, quatro usos", """
O Encased Fan muda de função conforme o bloco que fica no fluxo de ar: água lava, fogo defuma, lava derrete e fogo das almas transforma.
Deixe os itens no chão, numa correia ou num depósito dentro do fluxo. O alcance cresce com a velocidade.
É a forma mais barata de fazer várias coisas ao mesmo tempo. Uma esteira longa na frente de um ventilador rende mais do que várias fornalhas.""",
          "A:create:fan_processing|Processe um material com ventilador", "p18sci_m1", "60;create:andesite_alloy*8"),
        N("p18sci_a2", "Montagem em Sequência", "Precisão por repetição", """
Peças complexas saem de uma linha que repete os mesmos passos. O Precision Mechanism passa várias voltas entre Deployers, até ficar pronto.
Coloque os Deployers na ordem da receita sobre a mesma correia e faça o item voltar ao início. O resultado às vezes é sucata: separe a sobra com um filtro.
Benefício: ascension_modular_factory traz um galpão com baias repetidas, bom para esse tipo de linha.""",
          "A:create:precision_mechanism|Monte um Precision Mechanism", "p18sci_m4", "100;C:pecas_engenharia"),
        N("p18sci_a3", "A Fábrica que se Repõe", "Produção por demanda", """
Produzir sem parar enche baús. O Factory Gauge inverte a lógica: ele olha o estoque e só pede mais quando a quantidade cai abaixo do que você marcou.
Ligue o medidor à rede de Stock Links, diga qual item vigiar e quais ingredientes enviar. Os pacotes saem sozinhos quando falta.
Comece com um item simples. Se nada for pedido, confira se o endereço do pacote é igual ao da máquina que recebe.""",
          "A:create:factory_gauge|Dispare um pedido automático", "p18sci_a2", "120;create:cardboard*16"),
        N("p18sci_e1", "Corrente Elétrica", "Do gerador ao fio", """
Energia elétrica anda por fios e só vai até onde há ligação. No Immersive Engineering, cada fio tem alcance, perda e um limite de carga.
Prenda um conector no gerador, outro na máquina e ligue os dois com o rolo de fio. Baixa tensão serve para perto; longas distâncias pedem tensão maior e transformador.
Fio com carga acima do limite queima. Fio exposto na altura da cabeça dá choque: passe por cima do caminho.""",
          "A:immersiveengineering:main/connect_wire|Ligue um fio entre dois conectores", "p18sci_00", "60;minecraft:copper_ingot*16"),
        N("p18sci_e2", "Quanto Passa por Aqui?", "Medir FE", """
Gerar 100 e gastar 120 parece funcionar até a bateria acabar. Medir o fluxo mostra o problema antes do apagão.
O Energy Meter entra no meio do cabo e mostra quanto passa. O multímetro do engenheiro lê conectores e baterias na mão.
Meça a linha principal com tudo ligado. Se o consumo passar da geração, corte máquinas ociosas ou some outra fonte.""",
          "energymeter:meter;~immersiveengineering:voltmeter", "p18sci_e1", "80;minecraft:redstone_torch*8"),
        N("p18sci_e3", "Guardar para Depois", "Matriz de indução", """
Fonte solar, eólica ou de turbina varia. Um banco grande de energia absorve a sobra e segura a base quando a fonte cai.
A matriz do Mekanism separa duas funções: as células definem quanto cabe e os provedores definem a vazão. A carcaça fecha a caixa e a porta liga os cabos.
Só carga, sem provedor suficiente, vira gargalo. Monte pequena e cresça trocando o interior.""",
          "mekanism:basic_induction_cell;mekanism:basic_induction_provider;mekanism:induction_port*2", "p18sci_e2 p11mk_02", "120;minecraft:lapis_lazuli*16"),
        N("p18sci_e4", "Projeto de Rede Elétrica", "Separar para proteger", """
Uma rede bem feita separa geração, armazenamento e consumo. Assim uma falha na oficina não derruba o suporte de vida nem o reator.
Dê uma chave para cada setor e deixe os essenciais por último no corte. Um cabo só para tudo é simples, mas não deixa isolar um defeito.
Benefício: ascension_power_substation traz pátio, barramento e baias livres. Escolha você os cabos e transformadores.""",
          "?Separei minha rede em pelo menos dois setores com corte próprio", "p18sci_e2", "100;C:pacote_decoracao"),
    ], links=["cr_waterwheel", "p11cr_15", "p11ip_02", "p11en_00"])


def _materia_vida():
    return tree_chapter("ciencia_materia_vida", "Descobertas · Matéria e Vida",
                        "Química, materiais, genética, agricultura e mar", "minecraft:brewing_stand", [
        N("p18sci_q1", "A Primeira Reação", "Misturar com método", """
Uma reação junta ingredientes na ordem certa e com a condição certa. O suporte de poções ensina isso cedo: base, fungo e só depois o ingrediente que dá o efeito.
Anote o que entra e o que sai. A mesma ideia vale para tanques, bacias e reatores químicos, que só trocam o frasco por fluido.
Benefício: ascension_chemistry_lab traz bancadas com bacias, tanque e tubo de serviço para uma linha pequena.""",
          "A:minecraft:nether/brew_potion|Prepare uma poção", rewards="60;minecraft:glass_bottle*8"),
        N("p18sci_q2", "Separar uma Mistura", "Destilação", """
Destilar é separar líquidos pelo ponto de fervura. O petróleo entra como uma mistura e sai em frações: as leves por cima, as pesadas embaixo.
Diesel Generators, TFMG, PneumaticCraft, Modern Industrialization e Oritech fazem isso com máquinas e rendimentos diferentes. Basta conhecer uma delas.
Dê destino a todas as saídas. Uma fração sem tanque livre pode parar a torre inteira.""",
          "?Operei uma destilação com destino para todas as saídas", "p11ca_03|p11ip_06|p11m2_02|p11or_03", "100;minecraft:bucket*2"),
        N("p18sci_q3", "Quebrar a Água", "Eletrólise", """
A eletricidade separa a água em hidrogênio e oxigênio. No Mekanism, o Electrolytic Separator faz isso e entrega cada gás por um lado.
O hidrogênio move geradores e reações; o oxigênio entra no processamento de minério. Guarde cada um no próprio tanque químico.
Se um dos tanques encher, a máquina para. Marque o gás que sobra para descarte no próprio separador.""",
          "mekanism:basic_chemical_tank*2;?Produzi hidrogênio e oxigênio ao mesmo tempo", "p11mk_05", "100;mekanism:basic_pressurized_tube*8"),
        N("p18sci_q4", "Fermentação", "Energia que veio da planta", """
Micro-organismos transformam açúcar em álcool. No Diesel Generators, uma bacia com tampa e farinha de osso converte açúcar, maçã ou batata em etanol.
O etanol move motores e entra no biodiesel do Immersive Engineering. É uma rota sem petróleo, com horta no lugar de poço.
Se a bacia não começar, confira a tampa e o espaço para o líquido. Para volume maior, use o Bulk Fermenter.""",
          "createdieselgenerators:ethanol_bucket", "p18sci_q1", "80;minecraft:bone_meal*16"),
        N("p18sci_q5", "Cadeias Longas", "Polímeros", """
Plástico é uma cadeia repetida de moléculas pequenas. A resina é o meio do caminho: derretida no forno, vira chapa.
Benefício: o pack aceita etanol de planta com areia numa bacia aquecida para fazer Polymer Resin. As rotas de biodiesel e nafta do Oritech rendem mais por balde e continuam iguais.
Para tirar mais chapas de cada resina, processe na centrífuga com água em vez do forno.""",
          "oritech:polymer_resin*4", "p18sci_q4", "100;T:pecas_engenharia"),
        N("p18sci_q6", "Semicondutores", "Controlar elétrons", """
O silício conduz só quando mandado. Por isso ele aparece em processadores, sensores e painéis de quase todos os mods de tecnologia.
Benefício: com silício, vidro, redstone e placa de ferro você monta dois Electron Tubes. A rota do quartzo rosa continua válida e gasta mais redstone.
O silício vem do pó de quartzo certus no forno; outros mods têm rotas próprias, e as receitas aceitam qualquer um deles.""",
          "ae2:silicon*8;create:electron_tube*4", "p18sci_q1", "80;minecraft:quartz*12"),
        N("p18sci_t1", "Ferro com Medida de Carbono", "Aço", """
Aço é ferro com um pouco de carbono. Ele aguenta mais que o ferro e abre a porta para quase toda a indústria pesada.
Alto-forno, forno elétrico e fundição fazem o mesmo lingote por caminhos diferentes. Escolha pelo combustível que sobra na sua base.
O pack unifica os lingotes de aço: o de um mod serve na receita do outro.""",
          "A:immersiveengineering:main/make_steel|Produza um lingote de aço", rewards="60;minecraft:coal*16"),
        N("p18sci_t2", "Chapa para Esforço Pesado", "Resistência", """
A Sturdy Sheet junta a dureza da obsidiana com um processo que não a deixa rachar. Ela vira Train Casing, tanque portátil e peça de propulsor.
Benefício: uma placa de aço e pó de obsidiana numa bacia aquecida, sob a prensa, fazem uma chapa. A montagem com lava continua e não gasta aço.
Use a nova rota quando o aço já sobra e a lava é o gargalo. A atividade pede um Small Fueling Tank, que leva essa chapa.""",
          "create_sa:small_fueling_tank", "p18sci_t1 p11tr_00", "80;minecraft:obsidian*8"),
        N("p18sci_t3", "Fundir em Escala", "Forno a arco", """
O forno a arco usa eletricidade e eletrodos de grafite para derreter metal com aditivos. Faz aço rápido e ligas que o alto-forno não alcança.
Monte o multibloco, instale os três eletrodos e leve energia suficiente às entradas. Os eletrodos gastam: tenha reserva.
A escória que sobra também tem uso. Separe a saída em vez de jogar fora.""",
          "A:immersiveengineering:multiblocks/mb_arcfurnace|Monte o forno a arco", "p18sci_t1", "120;C:pecas_engenharia"),
        N("p18sci_t5", "Metal que não Enferruja", "Aço inoxidável", """
Cromo, níquel e manganês protegem o ferro da corrosão. A mistura entra como pó e sai do forno elétrico como aço inoxidável.
Trave os espaços da máquina com os pós corretos; um pó errado ocupa o lugar e para a linha.
O material abre a química avançada do Modern Industrialization: tubos, tambores e peças que lidam com ácido.""",
          "modern_industrialization:stainless_steel_ingot*8", "p18sci_t1 p11m2_01", "120;T:pecas_engenharia"),
        N("p18sci_g1", "Escavar sem Quebrar", "Paleontologia de campo", """
Um fóssil arrancado às pressas perde informação. O gesso segura a rocha inteira até o laboratório.
Aplique Plaster and Bandage no bloco de fóssil e só depois minere. O bloco encapado vai para a Cleaning Station.
Trabalhe com luz e marque onde achou cada peça: camadas próximas costumam repetir o mesmo período.""",
          "A:jurassicreborn:jurassicreborn/encased_fossil|Retire um fóssil protegido por gesso", rewards="60;minecraft:brush"),
        N("p18sci_g3", "Floresta de Pedra", "Paleobotânica", """
Plantas também viram fóssil. Elas contam o clima da época e o que os herbívoros comiam.
Os fósseis de planta seguem o mesmo laboratório dos animais: limpeza, moagem e extração, com resultado botânico no fim.
São um bom começo: uma planta não precisa de cerca nem foge do recinto.""",
          "A:jurassicreborn:jurassicreborn/plant_fossils|Minere um fóssil de planta", "p18sci_g1", "60;minecraft:fern*4"),
        N("p18sci_g4", "Código Verde", "DNA de plantas", """
O DNA guarda instruções em pedaços. Tecido mole de planta passa pelo extrator e sai como um frasco com parte do código.
Amostras repetidas completam o que falta. Guarde os frascos por espécie para não misturar leituras.
Quem já montou a linha para animais usa as mesmas máquinas aqui.""",
          "A:jurassicreborn:jurassicreborn/plant_dna|Extraia DNA de planta", "p18sci_g3", "80;minecraft:glass_bottle*8"),
        N("p18sci_g5", "Jardim Pré-histórico", "Cultura de tecido", """
Um calo é um grupo de células que ainda pode virar qualquer parte da planta. A partir dele, a espécie volta ao solo.
Plante em área protegida e use como paisagem e alimento do recinto de herbívoros.
Benefício: ascension_greenhouse e ascension_herbivore_paddock combinam bem com esse jardim.""",
          "A:jurassicreborn:jurassicreborn/plant_callus|Obtenha um calo de planta", "p18sci_g4", "100;minecraft:moss_block*16"),
        N("p18sci_g6", "Esqueleto em Pé", "Do osso ao museu", """
Montar o esqueleto mostra tamanho e postura sem precisar do animal vivo. É ciência que dá para visitar.
A mesa de montagem junta os ossos da mesma espécie. Separe os fósseis por espécie antes de começar.
Benefício: ascension_park_visitor_center já traz um salão alto para a exposição.""",
          "A:jurassicreborn:jurassicreborn/skeleton_assembly|Obtenha a mesa de montagem de esqueletos", "p18sci_g1", "100;C:pacote_decoracao"),
        N("p18sci_g7", "Biblioteca Genética", "Guardar o código", """
DNA degrada; o arquivo não. Discos guardam o sequenciamento e deixam repetir a síntese sem procurar outro fóssil.
Benefício: com chapas de plástico, um Basic Circuit rende quatro Storage Discs. A receita original de um disco por circuito continua.
Dê nome a cada disco na bigorna. Um arquivo sem etiqueta atrasa mais do que ajuda.""",
          "jurassicreborn:storage_disc*4", "gen_sequencer|p11gd_05", "100;minecraft:name_tag"),
        N("p18sci_b2", "O Gene da Abelha", "Características herdadas", """
No Productive Bees, cada abelha tem produtividade, temperamento e resistência à chuva. Essas características podem ser colhidas como amostras.
O Gene Indexer guarda e organiza as amostras de um jeito fácil de consultar. Junte várias da mesma característica para chegar à pureza desejada.
Comece pela resistência à chuva: a colmeia deixa de parar quando o tempo fecha.""",
          "productivebees:gene_indexer", "fm_bees_start|p11bc_01", "100;minecraft:honey_bottle*4"),
        N("p18sci_b3", "Sementes que Dormiram", "Plantas antigas", """
O Sniffer fareja sementes que sumiram do mundo. Um ovo sai de areia suspeita nas ruínas de oceano quente.
Choque o ovo, de preferência sobre musgo, e deixe o animal andar em terra ou grama. Ele cava e solta a semente.
Plante e replique. Duas espécies antigas já dão cor diferente a qualquer jardim.""",
          "A:minecraft:husbandry/plant_any_sniffer_seed|Plante uma semente do Sniffer", "p18sci_00", "100;minecraft:pink_petals*16"),
        N("p18sci_b4", "Clima numa Caixa", "Estufa controlada", """
A Garden Cloche isola a planta do clima e da estação. Ela recebe água, solo e energia e repete a colheita sozinha.
Troque o solo conforme a cultura: chorus pede End Stone. Fertilizante acelera, mas não é obrigatório.
Com as estações ligadas no pack, é a forma mais estável de colher no inverno.""",
          "A:immersiveengineering:main/chorus_cloche|Colha chorus numa Garden Cloche", "p11ip_02", "120;C:suprimentos_culinaria"),
        N("p18sci_b5", "Registro de Campo", "Fotografia científica", """
Desenho engana, foto registra. Uma imagem com data e lugar vale mais que a lembrança de onde o animal estava.
Coloque filme na câmera, ajuste a luz e exponha um quadro. Revele no Lightroom e monte um álbum por bioma.
A foto também serve para combinar obra ou mostrar o recinto ao resto da equipe.""",
          "A:exposure:adventure/exposure|Exponha um quadro de filme;exposure:lightroom", "p18sci_00", "80;minecraft:item_frame*4"),
        N("p18sci_s1", "Coleta no Recife", "Biologia marinha", """
O recife mostra a saúde do mar. Uma amostra pequena, tirada com cuidado, ensina mais do que uma rede cheia.
Capture um axolote com balde de água e ofereça alface-do-mar a um dugongo para ganhar um molusco. Os dois métodos deixam o ambiente inteiro.
Monte um tanque com o que coletou. O schematic ascension_aquarium já prevê água, vidro e passarela.""",
          "A:hybrid_aquatic:get_clam|Receba um molusco de um dugongo;~A:minecraft:husbandry/axolotl_in_a_bucket|Leve um axolote no balde", rewards="60;minecraft:sea_lantern*4"),
        N("p18sci_s2", "Respirar Lá Embaixo", "Ar comprimido", """
Ar comprimido ocupa pouco espaço e dura mais. O Copper Backtank do Create se enche com rotação e alimenta o capacete de mergulho.
Vista os dois e entre na água: o mostrador indica o ar que resta. Volte antes de chegar ao fim.
Isso cobre mergulho raso. Em grande profundidade a pressão exige o traje do Deep Seas.""",
          "A:create:diving_suit|Mergulhe com capacete e tanque de ar", "p18sci_s1", "80;minecraft:dried_kelp*16"),
    ], links=["p11ca_03", "p11m2_01", "gen_fossils", "fm_bees_start"])


def _computacao():
    return tree_chapter("ciencia_computacao_nuclear", "Descobertas · Computação e Física Nuclear",
                        "Lua, robótica, radiação e partículas", "computercraft:computer_normal", [
        N("p18sci_c1", "O Primeiro Programa", "Biblioteca científica", """
Computador faz o que está escrito, na ordem em que está escrito. No CC: Tweaked, a linguagem é Lua e tudo roda dentro do jogo, sem internet.
O pack traz uma biblioteca pronta. Abra um computador e digite: help ascension. A lista mostra cada programa e como usar.
Os programas são só leitura. Para mudar um, copie: copy /rom/programs/ascension/energia.lua minha.lua, e depois edit minha.lua.""",
          "computercraft:computer_normal;?Abri a ajuda com help ascension", rewards="60;minecraft:redstone*16"),
        N("p18sci_c2", "Ligar Computador e Máquina", "Rede com fio", """
Um computador lê o bloco encostado nele. Para alcançar o resto da sala, use Wired Modem em cada máquina e Networking Cable entre eles.
Clique em cada modem até a luz acender: o nome do periférico aparece no chat. Sem o clique, o programa não enxerga a máquina.
Um modem inteiro em forma de bloco também serve e liga as faces ao redor.""",
          "computercraft:wired_modem*2;computercraft:cable*8", "p18sci_c1", "60;minecraft:stone*32"),
        N("p18sci_c3", "Ler a Base em Números", "energia e tanques", """
Dado bom responde a uma pergunta. O programa energia responde se a bateria está enchendo ou esvaziando; tanques diz qual fluido está acabando.
Ligue uma bateria e um tanque por modem e digite o nome do programa. Com um monitor na rede, a tela vai para ele. Q encerra.
O saldo de energia é a diferença entre duas leituras. Ele não mostra quanto o gerador produz.""",
          "?Li uma bateria ou um tanque com os programas da biblioteca", "p18sci_c2", "80;T:pecas_engenharia"),
        N("p18sci_c4", "Inventário Total", "Somar baús", """
Procurar em dez baús é trabalho de computador. O programa inventario soma tudo o que estiver ligado e mostra do maior para o menor.
Escreva parte do nome em inglês para filtrar, por exemplo: inventario iron. Ele aceita baú, barril, gaveta e cofre que apareçam como inventário.
Se um baú faltar na conta, o modem dele está apagado ou não encosta no bloco.""",
          "?Somei o conteúdo de dois ou mais inventários", "p18sci_c2", "60;minecraft:barrel*4"),
        N("p18sci_c5", "Estoque Mínimo", "Decisão automática", """
Um limite e uma ação já formam um controle automático. O programa estoque lê a rede digital e liga redstone quando o item fica abaixo do mínimo.
Use ME Bridge no AE2 ou RS Bridge no Refined Storage. Exemplo: estoque minecraft:iron_ingot 256 back. O sinal pode ligar uma máquina ou um exportador.
Se a rede não responder, o sinal desliga. É melhor parar do que produzir sem controle.""",
          "~advancedperipherals:me_bridge;~advancedperipherals:rs_bridge;?Controlei uma máquina pelo nível de estoque", "p18sci_c4", "120;minecraft:comparator*4"),
        N("p18sci_c6", "Robô no Campo", "Turtle fazendeira", """
Uma turtle é um computador que anda, cava e coloca blocos. O programa fazenda colhe só o que está maduro e replanta.
Equipe uma ferramenta, dê carvão com refuel all e deixe mudas nas quatro primeiras vagas. Comece num canto, um bloco acima da plantação. Exemplo: fazenda 9 9.
A largura cresce para a direita. Um baú atrás do ponto de partida recebe a colheita.""",
          "computercraft:turtle_normal;?A turtle colheu e replantou uma área", "p18sci_c1", "100;C:suprimentos_culinaria"),
        N("p18sci_c7", "Sala de Controle", "Painel da base", """
Um painel útil mostra poucas coisas, grandes e no lugar por onde você passa. O programa painel resume energia, fluidos e itens.
Junte monitores num retângulo e ligue à mesma rede com fio. Para iniciar sozinho, crie um arquivo startup.lua com: shell.run("painel").
Benefício: ascension_electronics_lab traz uma sala pronta para monitores e bastidores.""",
          "computercraft:monitor_normal*6;?Deixei um painel ligado na base", "p18sci_c3", "100;C:pacote_decoracao"),
        N("p18sci_c9", "Guardar e Imprimir", "Documentar o código", """
Programa sem cópia some junto com o computador quebrado. Um disquete leva o arquivo de uma máquina para outra.
Com um Disk Drive ao lado, use: copy minha.lua disk/minha.lua. A impressora passa texto para o papel com tinta e folhas.
Benefício: com chapas de plástico e um circuito básico você monta duas Peripheral Casings. A receita de ferro e redstone continua.""",
          "computercraft:disk;computercraft:disk_drive;computercraft:printer", "p18sci_c4", "80;minecraft:paper*16"),
        N("p18sci_n1", "Ouvir o Invisível", "Radiação ambiente", """
Radiação não se vê: mede-se. O Geiger Counter mostra o nível do lugar onde você está.
Meça antes de construir, para conhecer o valor normal, e repita depois que o reator ligar. Uma diferença mostra o vazamento antes do dano.
Deixe um contador na porta da sala do reator. O hábito vale mais do que a armadura.""",
          "A:mekanism:environmental_radiation|Meça o ambiente com o Geiger Counter", rewards="80;minecraft:yellow_concrete*16"),
        N("p18sci_n2", "Tempo, Distância, Barreira", "Proteção radiológica", """
Três coisas reduzem a dose: ficar menos tempo, ficar mais longe e colocar barreira. A roupa Hazmat cobre a terceira.
Vista o conjunto completo; faltando uma peça, a proteção cai. O Dosimeter mostra quanto você já acumulou.
Guarde um traje fora da área de risco. Dentro da sala contaminada ele não ajuda.""",
          "A:mekanism:radiation_prevention|Tenha o traje Hazmat;mekanism:dosimeter", "p18sci_n1", "120;minecraft:milk_bucket"),
        N("p18sci_n3", "Do Minério ao Combustível", "Ciclo do urânio", """
Minério de urânio não acende reator. Ele é concentrado, vira gás e só então passa pela centrífuga isotópica.
O Yellow Cake é o primeiro produto do ciclo. O óxido de urânio reage depois com ácido fluorídrico e segue para a centrífuga.
Não ligue o reator só porque o tanque encheu. Prepare antes o refrigerante, o destino do resíduo e o desligamento.""",
          "A:mekanism:yellow_cake|Produza Yellow Cake", "p18sci_n2", "150;minecraft:lime_dye*8"),
        N("p18sci_n4", "Duas Barreiras de Segurança", "Alarme por computador", """
Uma proteção pode falhar; duas independentes raramente falham juntas. O SCRAM por redstone é a primeira. O programa reator é a segunda.
Ligue o Logic Adapter do reator por modem e digite reator. Ele avisa com pouco refrigerante, resíduo quase cheio ou dano, e manda desligar.
O alarme sai por redstone em back, ou no lado que você escrever. Benefício: ascension_scenic_reactor_hall serve de casa para o conjunto.""",
          "?Testei o alarme do reator antes da operação normal", "p11mn_02 p18sci_c2 p18sci_n1", "200;C:pecas_engenharia"),
        N("p18sci_n5", "Colidir para Aprender", "Acelerador de partículas", """
O acelerador do Oritech empurra um item por um anel até ele bater em outro. A velocidade da batida decide o que sai.
Monte o caminho com anéis e motores, sempre dentro do alcance entre eles. Curvas fechadas pedem velocidade baixa; retas longas aceleram.
Comece com um trajeto pequeno e itens comuns. Partícula rápida demais numa curva escapa e perde o material.""",
          "oritech:accelerator_ring*12;oritech:accelerator_motor*2;?Provoquei uma colisão no acelerador", "p11or_07", "200;T:suprimentos_magia"),
    ], links=["log_cc", "p11cp_01", "p11mn_00", "p17s_04"])


def _espaco():
    return tree_chapter("ciencia_espaco_fenomenos", "Descobertas · Voo, Espaço e Fenômenos",
                        "Mar, ar, órbita, dimensões e tecnologia cósmica", "minecraft:spyglass", [
        N("p18sci_v1", "Ação e Reação", "Empuxo", """
A hélice empurra o ar para trás e o ar empurra a hélice para a frente. Todo veículo que voa ou navega depende dessa troca.
Prenda uma hélice a um eixo com rotação e observe o vento que ela produz. Mais velocidade dá mais empuxo e pede mais esforço.
Teste no chão, com a estrutura presa. Descubra o sentido antes de subir.""",
          "A:aeronautics:for_every_action|Gere empuxo com uma hélice", rewards="80;create:shaft*8"),
        N("p18sci_v2", "Mais Leve que o Ar", "Flutuação", """
Ar quente é menos denso e sobe. Um envelope fechado cheio dele levanta a estrutura presa embaixo.
Feche todas as falhas do envelope antes de acender o queimador. Regule o calor para subir devagar e pairar.
Benefício: ascension_airship_hangar cabe a montagem, e ascension_vehicle_freight_airship mostra um casco possível.""",
          "A:aeronautics:head_in_the_clouds|Encha um envelope com ar quente", "p18sci_v1", "100;minecraft:string*16"),
        N("p18sci_v3", "Voar por Instrumentos", "Altitude e rumo", """
De noite ou na nuvem, o olho engana. O Altitude Sensor transforma altura em sinal de redstone; a Navigation Table mantém o rumo.
Use o sensor para cortar potência numa altura máxima e a mesa para voltar à pista. Teste cada um separado.
Benefício: ascension_vehicle_prop_plane traz um casco com lugar para o painel.""",
          "simulated:altitude_sensor;simulated:navigation_table", "p18sci_v1", "120;minecraft:compass"),
        N("p18sci_v4", "O Peso da Água", "Pressão submarina", """
Cada metro de descida soma água em cima do casco. O submarino aguenta até certa profundidade; depois, amassa.
Compare o barômetro em duas profundidades e anote. Suba pelo lastro, não pela hélice: assim você volta mesmo sem energia.
Benefício: ascension_vehicle_exploration_submarine e ascension_submarine_drydock formam casco e oficina.""",
          "?Comparei a pressão em duas profundidades e voltei", "sea_oxygen_sonar|p11ds_03", "150;T:kit_exploracao"),
        N("p18sci_o1", "Caderno do Céu", "Astronomia de solo", """
A Lua muda de fase, e o jogo responde a isso: criaturas, rituais e alguns mods olham o céu antes de agir.
O Environment Detector informa hora, clima e fase da Lua a um computador. A luneta mostra o resto.
Anote uma semana e você passa a prever a noite de lua cheia. Um telhado aberto já serve de observatório.""",
          "minecraft:spyglass;advancedperipherals:environment_detector", rewards="80;minecraft:amethyst_shard*8"),
        N("p18sci_o2", "Mover-se sem Chão", "Microgravidade", """
Sem chão não há atrito para parar. Em órbita, qualquer empurrão continua até outro empurrão contrário.
A Zip Gun solta gás e leva você no sentido oposto. Dê toques curtos e comece a frear antes de chegar.
Leve oxigênio de sobra e um ponto de retorno. Treine perto da estação, nunca solto.""",
          "A:ad_astra:zip_gun|Mova-se com a Zip Gun", "p11si_01|p17l_07|sp_moon", "150;C:suprimentos_espaco"),
        N("p18sci_o3", "Medir uma Órbita", "Telemetria do Sputnik", """
Órbita é queda que nunca encontra o chão: a velocidade de lado compensa a gravidade. O Sputnik mede posição, velocidade e, em espaço profundo, os dados da órbita.
Encoste um computador nele e digite telemetria. As páginas se alternam sozinhas e mostram só números reais do mod.
O Sputnik mantém o chunk carregado. Use um por estação, não um por ideia.""",
          "?Li a telemetria de um Sputnik", "p17s_00", "150;minecraft:map*4"),
        N("p18sci_o4", "Mundos Comparados", "Ciência planetária", """
Mesmo sistema, destinos diferentes: Vênus prende calor sob nuvens ácidas; Mercúrio quase não tem ar e recebe luz direta.
Visite os dois com o traje certo e compare gravidade, clima e minério. Leve painéis solares para Mercúrio.
Benefício: ascension_space_module_research serve de laboratório para guardar as amostras.""",
          "A:ad_astra:venus|Pouse em Vênus;A:ad_astra:mercury|Pouse em Mercúrio", "sp_mars|p11si_04", "250;C:suprimentos_espaco"),
        N("p18sci_o5", "Outra Estrela", "Escala interestelar", """
Trocar de planeta é longe. Trocar de estrela é outra ordem de grandeza: por isso o quarto foguete pede material de todos os anteriores.
Glacio fica fora do Sistema Solar. Leve calor, oxigênio e combustível para voltar, porque nada ali repõe rápido.
Quem prefere naves pode chegar por dobra. As duas rotas contam.""",
          "A:ad_astra:interstellar|Chegue a outro sistema", "p18sci_o4", "300;minecraft:blue_ice*8"),
        N("p18sci_d1", "O Campo que Cerca Tudo", "Aura natural", """
Magia também aceita medição. A Nature's Aura trata o ambiente como uma reserva que enche com plantas e esvazia com uso.
O Environmental Eye mostra o nível ao redor. Leia antes e depois de um ritual para ver o custo real.
Se a área ficar fraca, pare e replante. O gasto sem reposição vira problema para o bioma.""",
          "naturesaura:eye", rewards="80;C:suprimentos_magia"),
        N("p18sci_d3", "Outra Camada do Mundo", "Percepção", """
Há blocos que existem e você não vê. O Otherworld do Occultism divide o mesmo espaço, e só um sentido preparado percebe.
Os óculos deixam ver sem depender do efeito temporário. Procure folhas, pedra e minério que mudam de aparência.
Volte a um lugar conhecido e olhe de novo. A diferença costuma estar perto da base.""",
          "occultism:otherworld_goggles", "p18sci_d1", "150;minecraft:candle*8"),
        N("p18sci_d5", "Estar em Dois Lugares", "Teletransporte", """
O Teleporter do Mekanism liga dois quadros pela mesma frequência. A energia gasta cresce com a distância.
Monte o quadro, defina a frequência nos dois lados e mantenha carga suficiente. Se a porta abrir só de um lado, falta energia no outro.
Entre dimensões o custo sobe. Teste com a bateria cheia antes de depender dele para voltar.""",
          "A:mekanism:teleporter|Viaje por um Teleporter", "p11mk_05", "150;minecraft:ender_pearl*4"),
        N("p18sci_d6", "Par Emaranhado", "Ponte quântica", """
O AE2 usa um par de singularidades para tratar dois pontos distantes como um só. A rede passa inteira, em qualquer dimensão.
Monte um anel de oito blocos com a câmara no centro, dos dois lados, e ponha uma metade do par em cada um. Os dois anéis precisam de energia.
Bom para levar o armazenamento até a estação ou à colônia sem repetir discos.""",
          "ae2:quantum_ring*16;ae2:quantum_link*2", "p18sci_d5 p11ae2_05", "250;T:pecas_engenharia"),
        N("p18sci_d7", "Guardar um Lugar", "Armazenamento espacial", """
Se itens cabem numa célula, um lugar também cabe. O Spatial IO recorta um volume cercado por pilares e guarda numa célula.
Comece com uma sala vazia e pequena. Tire de dentro o que não pode parar: reatores, contraptions e animais.
O recorte volta exatamente como saiu. Isso facilita mudar uma oficina inteira de endereço.""",
          "A:ae2:main/spatial_explorer|Entre num espaço armazenado", "p18sci_d6", "300;minecraft:end_rod*8"),
        N("p18sci_k1", "Dobrar a Distância", "Primeiro salto", """
A dobra não corre mais: ela aproxima o destino. O Warp Drive do Cosmowarp pertence à Era VIII e só funciona com a nave preparada.
Defina o destino no cartão, confira a massa e a energia e salte com a cabine fechada. Faça o primeiro teste curto, sem carga valiosa.
Uma cópia do cartão na base evita perder o caminho de volta.""",
          "A:cosmowarp:first_jump|Faça um salto de dobra", "p17e_09", "400;C:suprimentos_espaco"),
        N("p18sci_k2", "Fora do Espaço Comum", "Hiperespaço", """
O Hyper Drive, da Era IX, leva a nave por um espaço próprio em vez de saltar de um ponto a outro.
A travessia toma tempo real: leve oxigênio, comida e uma nave sem vazamento. Não desmonte nada no trajeto.
Use para rotas longas e carga grande. Para o dia a dia, um portal ou teletransporte custa menos.""",
          "A:cosmowarp:hyperspace|Entre no hiperespaço", "p18sci_k1 p17e_10", "500;minecraft:end_stone*32"),
        N("p18sci_k4", "Laboratório de Fronteira", "Projeto científico especial", """
Ciência continua quando outra pessoa consegue repetir. Reúna num só lugar o que você descobriu: amostras, fotos, discos, painéis e registros.
Benefício: ascension_research_lab e ascension_space_orbital_station servem de base em terra ou em órbita. Misture os dois se quiser.
Deixe uma mesa livre. O próximo experimento costuma aparecer antes de o prédio ficar pronto.""",
          "?Montei um laboratório que reúne descobertas de pelo menos três áreas", "p18sci_k1|p18sci_d7|p18sci_o5", "500;C:pacote_decoracao", size=1.5),
    ], links=["aero_intro", "p17f_00", "p17e_06", "mg_occultism"])


def build() -> list[dict]:
    return [_engenharia(), _materia_vida(), _computacao(), _espaco()]
