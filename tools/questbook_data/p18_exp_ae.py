"""Fase 18: aprofundamento de AE2, Refined Storage, logística, computação e das três artes da ascensão.

Continua os guias da Fase 11 sem repetir o que eles já pedem. Números citados saem das receitas e dos guias dos JARs do lock.
"""
from questbook_data.p18_common import N, tree_chapter


def _ae2() -> list[dict]:
    return [
        N("p18ae_ae00", "O que a sua rede precisa agora?", "Um problema de cada vez",
          """Sua rede liga, guarda e mostra tudo num terminal. Daqui em diante, cada melhoria resolve um incômodo diferente. Não existe ordem certa.
          Falta matéria-prima? Vá ao jardim de certus. A tela pisca quando você guarda muita coisa? Reforce a energia. Um pedido trava os outros? Monte outra CPU. Vive longe da base? Siga o ramo sem fio.
          Anote o incômodo de hoje e siga só o ramo dele.""",
          "?Escolhi qual problema da minha rede resolver primeiro.", "p11ae2_04", "30", icon="ae2:terminal"),

        # Matéria-prima
        N("p18ae_ae01", "Jardim de certus", "Cristal crescendo enquanto você trabalha",
          """O bloco brotante só cresce nas faces livres. O Growth Accelerator encostado nele acelera muito, e cada um a mais soma. Ele recebe energia por cima ou por baixo.
          Existem quatro qualidades de bloco brotante. Só o impecável não se desgasta. Os outros pioram a cada broto, até virar bloco comum. Para recuperar, jogue o bloco na água com certus carregado.
          Colha apenas o cacho maduro. Um quebrador automático que não distingue o tamanho estraga a colheita e devolve pó.""",
          "ae2:growth_accelerator*2;ae2:quartz_cluster", "p18ae_ae00 p11ae2_01", "60;T:pecas_engenharia"),
        N("p18ae_ae02", "A semente que infecta fluix", "Cristais entro, a base do ExtendedAE",
          """Use uma Entro Seed num bloco de fluix. Ele vira um bloco brotante de entro e passa a soltar cristais como o de certus. Diferente do certus, este sempre se gasta: cada bloco rende uma leva limitada.
          A semente mistura areia, pó de pérola do End, redstone, glowstone e pó de Sky Stone, e rende duas por vez.
          Depois do primeiro cristal, há um atalho: pó de entro e um fluix jogados juntos na água viram outro cristal.""",
          "extendedae:entro_seed*2;extendedae:entro_crystal*8", "p18ae_ae01", "70;ae2:fluix_block*2"),
        N("p18ae_ae03", "Fábrica de circuitos", "Um fatiador no lugar da fila de prensas",
          """O Circuit Slicer trabalha bem mais rápido que um Inscriber e grava os circuitos sem trocar de molde. Ele é feito no Crystal Assembler e consome os moldes na fabricação.
          Por isso, faça antes uma cópia de cada molde: no Inscriber, molde e bloco de ferro dão um molde igual.
          Depois do fatiador, só falta juntar circuito, silício e redstone. O Crystal Assembler faz essa parte em lotes de quatro.""",
          "extendedae:machine_frame*2;extendedae:circuit_cutter", "p18ae_ae02 p11ae2_10", "80;T:pecas_engenharia"),
        N("p18ae_ae04", "Sky Steel na lava", "O metal das células gigantes",
          """Jogue na lava um certus carregado, um ferro e uma Sky Stone. Saem dois lingotes de Sky Steel. Os itens não queimam, porque a receita acontece ali dentro.
          O MEGA também usa um processador próprio, o de acumulação. Ele segue a mesma regra dos outros: circuito impresso, silício e, no meio, pó de fluix em vez de redstone.
          Faça a lava num buraco de um bloco. Fica fácil recolher e nada se espalha.""",
          "megacells:sky_steel_ingot*8;megacells:accumulation_processor*4", "p18ae_ae01 p11ae2_03", "80;minecraft:lava_bucket"),

        # Energia
        N("p18ae_ae05", "A tela que apaga por um segundo", "Reserva para os picos",
          """Mover itens gasta energia na hora. Quando você despeja um inventário inteiro na rede, o gasto sobe de repente. Se não houver reserva, tudo pisca, mesmo com gerador de sobra.
          O controlador guarda 8 mil AE. Uma célula de energia comum guarda 200 mil, e a densa guarda 1,6 milhão. Basta encostá-la em qualquer cabo da rede.
          A célula densa leva oito comuns e um processador de cálculo. Uma já resolve a maioria das bases.""",
          "ae2:dense_energy_cell", "p18ae_ae00", "60;ae2:certus_quartz_crystal*8"),

        # Armazenamento
        N("p18ae_ae06", "Uma célula para cada coisa", "Partição, filtro e prioridade",
          """Ponha a célula na bancada de células e marque os itens que ela aceita. O que não estiver na lista vai para outra. Minério numa, comida em outra: nada mais se mistura.
          Uma célula tem 63 vagas de tipo, mas usar todas corta a capacidade pela metade. Células grandes rendem melhor com poucos tipos em grande quantidade.
          A célula de visão usa a mesma bancada, mas filtra a tela. Coloque-a no terminal e ele mostra só o que você marcou.""",
          "ae2:cell_workbench;ae2:view_cell;?Separei uma célula para um grupo de itens.", "p18ae_ae00", "60;ae2:item_cell_housing*2"),
        N("p18ae_ae07", "Pedregulho sem fim", "Uma célula para um item só",
          """A Bulk Cell guarda um único tipo de item, sem limite prático. É o lugar do pedregulho da pedreira, da areia ou do ferro da fundição.
          Marque o item na bancada antes de usar. Sem partição, ela não aceita nada. Dê a ela prioridade maior que a das outras células, ou o pedregulho continua indo para o lugar errado.
          Ela não pode ser desmontada depois. Decida com calma o item.""",
          "megacells:bulk_item_cell", "p18ae_ae06 p18ae_ae04", "90"),
        N("p18ae_ae08", "Lixo que vira singularidade", "O condensador de matéria",
          """O condensador apaga o que entra e transforma a sobra em bola de matéria ou em singularidade. É o destino certo para o excesso da fazenda de mobs.
          Ponha dentro dele um componente de armazenamento, que serve de medidor. Uma bola de matéria consome 256 itens. Uma singularidade consome 256 mil e só cabe no componente de 64k ou maior.
          Alimente o condensador com um barramento de exportação filtrado, marcado só com o que sobra. Sem filtro, ele apaga o que você queria guardar.""",
          "ae2:condenser;ae2:cell_component_64k;ae2:singularity", "p18ae_ae06", "100;T:pecas_engenharia"),

        # Regras e sub-redes
        N("p18ae_ae09", "Uma rede dentro da outra", "Sub-rede com fibra de quartzo",
          """Barramentos ligados à rede principal gastam canais e enxergam tudo. Uma sub-rede separa isso: um punhado de aparelhos com cabo de outra cor, que faz uma tarefa só.
          A fibra de quartzo passa energia de uma rede para outra sem juntar as duas. Assim, a sub-rede funciona sem controlador, até 8 aparelhos, e não ocupa canais da principal.
          Exemplo útil: importar de vinte fornalhas numa sub-rede e devolver tudo por uma única Interface.""",
          "ae2:quartz_fiber*3;ae2:interface;?Montei uma sub-rede que faz uma única tarefa.", "p11ae2_06", "80"),
        N("p18ae_ae10", "Pare no número certo", "Emissor de nível",
          """O emissor de nível olha a quantidade de um item na rede e solta redstone quando ela passa ou cai do valor escolhido. Ele não gasta canal.
          Use para desligar a pedreira quando houver pedra demais, ou para acender um alarme quando a comida acabar. O sinal sai para o bloco em que ele está preso.
          Com uma placa de fabricação, ele muda de função e avisa quando a rede está fabricando aquele item.""",
          "ae2:level_emitter;ae2:redstone_card", "p11ae2_06", "70;minecraft:redstone*16"),
        N("p18ae_ae11", "Estoque na boca da máquina", "Exportar e, se faltar, fabricar",
          """O barramento de exportação empurra um item para a máquina enquanto houver estoque. Com a placa de fabricação, ele pede à rede o que faltou, sem você abrir o terminal.
          Placas de velocidade aumentam a quantidade por vez. A placa de redstone deixa você ligar e desligar o fluxo com uma alavanca.
          Cuidado com receitas em círculo: se a máquina gasta ferro para fazer ferro melhor, ela pode esvaziar o estoque. Combine com um emissor de nível.""",
          "ae2:crafting_card;ae2:speed_card*2", "p18ae_ae10 p11ae2_08", "80"),

        # Sem fio
        N("p18ae_ae12", "Terminal no bolso", "Ponto de acesso e alcance",
          """O ponto de acesso cria uma área em que o terminal sem fio funciona. Amplificadores dentro dele aumentam o raio e o gasto de energia.
          Para vincular o terminal, abra o ponto de acesso e coloque o aparelho no espaço de ligação. Quando a carga acabar, use o Charger.
          Um ponto alto e central cobre mais que três escondidos no porão.""",
          "ae2:wireless_access_point;ae2:wireless_booster*4;ae2:wireless_crafting_terminal", "p18ae_ae00", "80;T:pecas_engenharia"),
        N("p18ae_ae13", "Ímã direto para a rede", "Placa magnética no terminal",
          """A placa magnética faz o terminal puxar os itens do chão em volta, num raio de 16 blocos no ajuste padrão. Eles podem ir para a sua mochila ou direto para as células.
          Filtre o que não quer guardar. Terra e semente entram na rede tão rápido quanto diamante.
          Dentro do terminal universal, a mesma placa vale para todos os modos.""",
          "ae2wtlib:magnet_card", "p18ae_ae12 p11ae2_11", "80"),
        N("p18ae_ae14", "Sua base em qualquer dimensão", "Ponte quântica no terminal",
          """Exploda uma singularidade junto com pó de pérola do End. Surge um par de singularidades entrelaçadas. As duas metades só funcionam uma com a outra: guarde o par junto e não misture com outro.
          Uma metade fica na ponte quântica da base. A outra vai para o terminal, com a placa de ponte. A partir daí ele abre da Lua ou do Nether.
          A base precisa estar carregada. Se ninguém está perto, proteja e mantenha carregado o chunk da ponte.""",
          "ae2:quantum_entangled_singularity*2;ae2wtlib:quantum_bridge_card", "p18ae_ae08 p18ae_ae13", "120;T:suprimentos_espaco"),
        N("p18ae_ae15", "Dois pontos, nenhum cabo", "Conector sem fio do ExtendedAE",
          """Um par de conectores liga dois pontos da rede como se houvesse um cabo denso entre eles. Serve para atravessar um rio ou uma praça sem estragar a vista.
          Use a ferramenta do mod: clique em um conector, depois no outro. Cada um só tem um par, e os dois precisam estar na mesma dimensão.
          O gasto cresce com a distância. Placas de energia diminuem esse custo.""",
          "extendedae:wireless_connect*2;extendedae:wireless_tool", "p18ae_ae03 p11ae2_05", "90"),

        # Fabricação
        N("p18ae_ae16", "A segunda CPU", "Dois pedidos ao mesmo tempo",
          """Cada CPU cuida de um pedido. Se uma encomenda enorme ocupa a única que existe, ninguém fabrica mais nada. Construa outra, menor, longe da primeira para que não se encostem.
          Coprocessadores fazem a CPU despachar mais passos por vez. Só ajudam se houver máquinas livres para recebê-los.
          Na tela da CPU dá para reservá-la: só pedidos seus, só da automação ou de qualquer um.""",
          "ae2:crafting_accelerator*2;ae2:16k_crafting_storage;?Tenho duas CPUs separadas na mesma rede.", "p11ae2_08", "80;T:pecas_engenharia"),
        N("p18ae_ae17", "Padrões em lote", "Pare de gravar receita por receita",
          """O Pattern Modifier multiplica ou divide todos os padrões que você põe dentro dele. Uma receita de 1 vira uma de 64, e a rede manda um lote grande em vez de 64 viagens.
          Ele também apaga padrões usados e copia um padrão para vários vazios. Isso economiza muito vidro e tempo.
          Não multiplique além do que a máquina aguenta receber de uma vez. Lote maior que o espaço de entrada trava o provedor.""",
          "extendedae:pattern_modifier;ae2:blank_pattern*16", "p11ae2_08", "70"),
        N("p18ae_ae18", "Cada item pela porta certa", "Provedor avançado",
          """Algumas máquinas querem um ingrediente em cada face. O provedor avançado permite escolher por qual lado cada item do padrão entra, sem canos extras.
          Grave o padrão como sempre e abra-o no codificador avançado. Lá você clica no ingrediente e aponta a face da máquina.
          Só vale para padrões de processamento. Para receitas de bancada, o Molecular Assembler comum continua melhor.""",
          "advanced_ae:adv_pattern_provider;advanced_ae:adv_pattern_encoder", "p11ae2_10 p11ae2_13", "90"),
        N("p18ae_ae19", "Matriz de montagem", "Uma parede que fabrica",
          """A Assembler Matrix é uma caixa cheia, de 3 a 7 blocos por lado. Molduras nas arestas, parede ou vidro nas faces e núcleos por dentro. Não pode sobrar buraco.
          O núcleo de padrões guarda 36 receitas. O de fabricação faz 8 trabalhos juntos. O de velocidade acelera, até cinco. É preciso ao menos um dos dois primeiros.
          Ela substitui uma sala inteira de montadores. A caixa de 3×3×3 só tem lugar para um núcleo, então a menor que funciona mede 3×3×4.""",
          "extendedae:assembler_matrix_frame*24;extendedae:assembler_matrix_pattern;extendedae:assembler_matrix_crafter", "p18ae_ae17 p18ae_ae03", "130;T:pecas_engenharia"),
        N("p18ae_ae20", "Computador quântico", "Pedidos sem fila",
          """O núcleo quântico é uma CPU completa num bloco: 256 milhões de armazenamento de fabricação e 8 coprocessadores. Ele aceita vários pedidos ao mesmo tempo, enquanto couberem.
          Para crescer, monte uma estrutura de até 7×7×7 com ele dentro. Um entrelaçador multiplica o espaço por quatro, e um multiprocessador faz o mesmo com os coprocessadores. Só cabe um de cada.
          O núcleo pede singularidades normais e estilhaçadas. Deixe o condensador trabalhando antes.""",
          "advanced_ae:shattered_singularity*2;advanced_ae:quantum_core", "p18ae_ae08 p18ae_ae16 p11ae2_10", "160;T:pecas_engenharia", shape="diamond", size=1.2),

        # Espaço
        N("p18ae_ae21", "Uma sala dentro de um disco", "Armazenamento espacial",
          """Pilares espaciais marcam as arestas de uma caixa. Ligue uma porta espacial com uma célula própria, dê um pulso de redstone e tudo dentro da caixa troca de lugar com o conteúdo da célula.
          O interior mínimo é de um bloco, dentro de uma moldura de 3×3×3. A troca gasta muita energia de uma vez: tenha células densas. O tamanho usado na primeira vez fica gravado na célula.
          Quem estiver dentro vai junto. É também o único jeito de mudar de lugar um bloco brotante impecável.""",
          "ae2:spatial_io_port;ae2:spatial_pylon*8;ae2:spatial_storage_cell_2;~A:ae2:main/spatial_explorer|Viagem para dentro da célula", "p18ae_ae05 p11ae2_05", "130;C:kit_exploracao"),
        N("p18ae_ae22", "A rede que não dorme", "Âncora espacial",
          """Chunks sem jogador param. Com eles param as máquinas, os barramentos e a ponte quântica. A âncora mantém carregados os chunks por onde a rede passa.
          Ela só alcança a própria dimensão. Uma estação em outro planeta precisa da sua. O gasto cresce com o número de chunks, por isso prefira redes compactas.
          Em servidor, combine com quem administra. Muitas áreas carregadas pesam para todos.""",
          "ae2:spatial_anchor", "p18ae_ae21", "110"),
    ]


def _rs2() -> list[dict]:
    return [
        N("p18ae_rs00", "O que falta na sua rede?", "Ramos curtos, sem fila",
          """A rede do Refined Storage cresce encaixando aparelhos. Cada um faz uma coisa simples, e quase todos aceitam melhorias. Este capítulo mostra os que o guia básico deixou de fora.
          Quer automatizar a entrada e a saída? Comece por interface e detector. Joga em grupo? Vá para a segurança. Viaja muito? Siga o ramo sem fio.""",
          "?Escolhi o próximo aparelho da minha rede.", "p11rs_02", "30", icon="refinedstorage:grid"),

        N("p18ae_rs01", "Disco maior sem jogar o velho fora", "As peças se somam",
          """Três peças de armazenamento de um tamanho, com processador, viram uma peça do tamanho seguinte. Ou seja, os discos pequenos do começo viram parte dos grandes.
          Um disco vazio pode ser desmontado: agache e clique com ele na mão para recuperar a peça e a carcaça. Se ele tiver itens dentro, nada acontece.
          Passe o conteúdo para outro disco com a interface de disco e só depois desmonte.""",
          "refinedstorage:16k_storage_disk", "p18ae_rs00", "60;T:pecas_engenharia"),
        N("p18ae_rs02", "Esvaziar e encher discos", "Interface de disco",
          """Coloque um disco na interface, escolha o sentido e ela passa tudo para a rede, ou da rede para o disco. Os discos prontos mudam para o outro lado da tela.
          Serve para mover sua coleção para um disco maior e para abastecer um disco que vai viajar numa grade portátil.
          Filtre antes de encher. Sem filtro, o disco de viagem leva o estoque inteiro, começando pelo que você não precisa.""",
          "refinedstorage:disk_interface", "p18ae_rs01", "70"),
        N("p18ae_rs03", "Quantidade certa na máquina", "Interface e regulador",
          """A interface junta num bloco o que entra e o que sai. De um lado ela recebe itens e manda para a rede. Do outro, mantém o que você marcou, na quantidade marcada.
          A melhoria reguladora ensina um exportador a parar. Ela diz quantos itens devem existir no destino, e ele só completa o que falta.
          Funciona bem com reatores, geradores e colônias: 16 de combustível sempre prontos, nunca mil.""",
          "refinedstorage:interface;refinedstorage:regulator_upgrade", "p18ae_rs00", "70;T:pecas_engenharia"),
        N("p18ae_rs04", "A rede avisa por redstone", "Detector",
          """O detector compara o estoque de um item com um número e liga um sinal: abaixo, igual ou acima. Uma lâmpada já vira alarme de falta de comida.
          Ligue o sinal na fazenda ou na pedreira para ela parar quando houver o bastante. Isso poupa energia, disco e desempenho.
          Quase todos os aparelhos da rede têm um modo de redstone na própria tela. Assim, um detector desliga um importador distante.""",
          "refinedstorage:detector;~A:refinedstorage:detecting|Detector em uso", "p18ae_rs03", "70;minecraft:redstone_lamp*2"),
        N("p18ae_rs05", "Quebrar e colocar pela rede", "Destruidor e construtor",
          """O destruidor quebra o bloco à frente e guarda o resultado na rede. O construtor faz o contrário e também pode soltar o item no chão. Um diante do outro formam um gerador de pedra que se guarda sozinho.
          O destruidor aceita melhorias de Fortuna e Toque Suave, então serve para minério e para cristais.
          Defina o filtro do construtor antes de ligar. Ele coloca o que encontrar, até um bloco caro.""",
          "refinedstorage:constructor;refinedstorage:destructor", "p18ae_rs03", "80"),
        N("p18ae_rs06", "Um interruptor para meia rede", "Relé",
          """O relé divide a rede em duas partes e decide se elas conversam. Desligado, tudo que está depois dele apaga: um jeito simples de parar a fábrica à noite sem mexer no resto.
          No modo avançado, ele deixa passar só o que você permitir: energia, armazenamento ou fabricação. Uma sala de visitas pode ter luz e grade sem ver o seu estoque.
          O relé tem uma direção. A frente dele aponta para a parte controlada.""",
          "refinedstorage:relay;~A:refinedstorage:conditional_connecting|Trecho da rede controlado por relé", "p18ae_rs04", "80"),
        N("p18ae_rs07", "Copiar ajustes, ver de longe", "Cartão de configuração e monitor",
          """Ajustar dez exportadores iguais cansa. O cartão de configuração copia filtros, prioridade e modo de um aparelho e cola nos outros do mesmo tipo.
          O monitor de armazenamento mostra na parede a quantidade de um item. Clique nele para guardar ou retirar, como numa gaveta, mas com o estoque inteiro por trás.
          Uma fileira de monitores com os seus dez itens mais usados evita abrir a grade.""",
          "refinedstorage:configuration_card;refinedstorage:storage_monitor*2", "p18ae_rs00", "60"),

        N("p18ae_rs08", "Fabricar só quando pedirem", "Melhoria de autocrafting",
          """Com esta melhoria, um exportador que não acha o item pede a fabricação. O mesmo vale para a interface e para o construtor.
          O estoque mínimo nasce daí: ponha uma interface marcada com 64 vidros, a melhoria dentro, e a rede repõe sempre que alguém gasta.
          Precisa existir um padrão para o item. Sem ele, o aparelho espera calado.""",
          "refinedstorage:autocrafting_upgrade*2;~A:refinedstorage:autocrafting_on_demand|Fabricação sob demanda", "p18ae_rs03 p11rs_04", "80;T:pecas_engenharia"),
        N("p18ae_rs09", "Autocrafters em fila", "Mais padrões para a mesma máquina",
          """Um autocrafter guarda poucos padrões. Aponte outro para as costas dele e os dois passam a usar a mesma máquina. Dá para encadear vários.
          Só o primeiro da fila toca na máquina. Os demais entregam os pedidos por meio dele. Dê um nome a cada um para achá-los no gerente.
          Misturar receitas de máquinas diferentes na mesma fila manda ingrediente para o lugar errado. Uma fila, uma máquina.""",
          "refinedstorage:autocrafter*3;refinedstorage:pattern*8", "p11rs_04", "80"),

        N("p18ae_rs10", "Quem pode mexer no quê", "Gerente de segurança",
          """Assim que você liga o gerente de segurança, a rede fica fechada para todos que não têm cartão. Prepare o seu cartão antes de ligar o bloco.
          Cada cartão pertence a um jogador e tem permissões separadas: retirar, guardar, abrir, fabricar e construir. O cartão reserva vale para quem não tem nenhum.
          Num servidor, dê ao cartão reserva só a permissão de guardar. Visitantes contribuem e não levam.""",
          "refinedstorage:security_card;refinedstorage:fallback_security_card;refinedstorage:security_manager", "p18ae_rs00", "90"),

        N("p18ae_rs11", "Sinal até o portão", "Transmissor e alcance",
          """O transmissor cria a área em que a grade sem fio funciona. Cada melhoria de alcance aumenta o raio e o consumo.
          Vários transmissores na mesma rede somam cobertura. Um no topo da base e outro na fazenda valem mais que um só cheio de melhorias.
          O sinal não atravessa dimensões. Para isso existe outro aparelho.""",
          "refinedstorage:wireless_transmitter;refinedstorage:range_upgrade*2", "p18ae_rs00 p11rs_05", "80;T:pecas_engenharia"),
        N("p18ae_rs12", "Uma base em dois mundos", "Transmissor e receptor de rede",
          """Clique com o cartão de rede no receptor da base distante e coloque o cartão no transmissor da principal. As duas passam a ser a mesma rede, até em planetas diferentes.
          Os aparelhos usam netherita e pérola do End. Não há limite de distância, mas os dois lados precisam estar carregados e a energia sai da sua rede.
          Na estação orbital, isso evita levar um segundo estoque de peças.""",
          "refinedstorage:network_transmitter;refinedstorage:network_receiver;refinedstorage:network_card;~A:refinedstorage:no_cables_required|Rede ligada sem cabos", "p18ae_rs11", "120;T:suprimentos_espaco"),
        N("p18ae_rs13", "Um baú de disco para viagem", "Grade portátil",
          """A grade portátil é uma grade com espaço para um disco. Ela não depende da rede nem de sinal: o estoque viaja com você. Também pode ser colocada no chão e usada como baú.
          Leve um disco com comida, tochas e blocos na ida. Na volta, ele traz o saque, e a interface de disco descarrega tudo em segundos.
          Ela tem bateria. Carregue antes de sair, porque sem energia o disco não abre.""",
          "refinedstorage:portable_grid;~A:refinedstorage:portable_storage|Grade portátil em uso", "p18ae_rs02", "80;C:kit_exploracao"),

        N("p18ae_rs14", "Importador de elite", "Cable Tiers: mais vazão no mesmo bloco",
          """Quando um importador não dá conta da pedreira, o Cable Tiers oferece versões maiores. A de elite usa quatro importadores comuns, quatro blocos de ferro e um processador avançado.
          Depois dela vêm a ultra, com blocos de diamante, e a mega. Construtores, destruidores, interfaces e autocrafters também têm as suas.
          Troque só o ponto que engasga. Trocar todos gasta energia sem ganho.""",
          "cabletiers:elite_importer", "p18ae_rs03", "90"),
        N("p18ae_rs15", "Químicos em disco", "Mekanism dentro da rede",
          """Um disco próprio guarda oxigênio, hidrogênio, ácido e as pastas de minério do Mekanism. A carcaça pode ser montada com ósmio.
          Exportador e importador movem químicos como movem itens. Marque o químico no filtro clicando com um tanque cheio.
          Com ele, um padrão de máquina pode pedir gás junto com lingotes, e a linha de processamento de minério cabe em menos canos.""",
          "refinedstorage_mekanism_integration:64b_chemical_storage_disk", "p11rs_03", "80"),
    ]


def _logistics() -> list[dict]:
    return [
        N("p18ae_lg00", "Quando o básico engasga", "Descubra onde a fila começa",
          """Antes de trocar o sistema inteiro, siga um item do começo ao fim e veja onde ele para. Quase sempre há um único ponto lento: a saída da pedreira, a entrada de uma fornalha, um baú cheio.
          As quests daqui consertam pontos assim. Todas partem de algo que você já conhece no guia básico de logística.""",
          "?Encontrei o ponto mais lento da minha base.", "p11lg_00", "30", icon="minecraft:hopper"),
        N("p18ae_lg01", "Gavetas que não travam", "Extensão e descarte",
          """Uma gaveta cheia para a linha inteira. A melhoria de descarte apaga o excesso daquele item e deixa o resto andar. Use em pedregulho e semente, nunca em algo que faça falta.
          A extensão do controlador é outra porta para a mesma parede de gavetas. Encoste canos e barramentos nela em vez de amontoar tudo no controlador.
          Dá para ligar um item à gaveta antes de ele acabar: trave a gaveta e ela guarda a vaga vazia.""",
          "functionalstorage:void_upgrade*2;functionalstorage:controller_extension", "p18ae_lg00 p11u_08", "60;T:pecas_engenharia"),
        N("p18ae_lg02", "Armário de equipamentos", "Um lugar para o que não empilha",
          """Espadas, armaduras, livros encantados e poções ocupam uma vaga cada. Na rede digital, isso gasta tipos. No baú, gasta espaço. O armário foi feito só para itens que não empilham.
          Ele usa um lingote de netherita e gavetas comuns. Ligue ao controlador e ele aparece junto com o resto.
          Coloque-o na saída da fazenda de mobs, com um filtro, e proteja as suas células do lixo encantado.""",
          "functionalstorage:armory_cabinet", "p18ae_lg01", "80"),
        N("p18ae_lg03", "Um roteador, dez baús", "Distribuidor e velocidade",
          """O módulo distribuidor é um Sender que aceita vários destinos. Grave cada baú com agachar e clicar. Depois escolha se ele reparte por igual, vai ao mais próximo ou enche um de cada vez.
          As melhorias ficam ao lado dos módulos e valem para o roteador inteiro. A de pilha move mais por vez, a de velocidade encurta a espera.
          O modo econômico faz o roteador dormir quando não há nada a fazer. Ligue em todos.""",
          "modularrouters:distributor_module;modularrouters:stack_upgrade*2;modularrouters:speed_upgrade*2", "p18ae_lg00 p11lg_04", "70"),
        N("p18ae_lg04", "Um módulo com regra própria", "Aumentos e filtros",
          """Melhoria vale para o roteador. Aumento vale para um módulo só. Assim, um deles pode mover uma pilha e o vizinho, um item por vez.
          O aumento regulador mantém uma quantidade no destino. O de redstone faz o módulo obedecer a um sinal. Todos partem do mesmo núcleo, que rende quatro.
          Filtros por etiqueta ou por mod cabem no espaço de filtro do módulo e resolvem listas longas com uma linha.""",
          "modularrouters:augment_core*4;modularrouters:regulator_augment;modularrouters:tag_filter", "p18ae_lg03", "70"),
        N("p18ae_lg05", "Um programa que não esvazia o baú", "SFM com limites e filtros",
          """Mover tudo é fácil. O próximo passo é dizer quanto e o quê. No SFM, um número antes do item limita a quantidade, e RETAIN deixa um mínimo para trás na origem ou no destino.
          Escreva um programa que abasteça a fornalha com ferro, sem deixar o baú abaixo de 64. Ctrl+I no editor mostra o que cada bloco etiquetado contém.
          IF permite condições, como só rodar quando o destino tiver pouco estoque. Nomeie o programa: isso ajuda quando houver dez discos.""",
          "?Meu programa do SFM move um item e mantém um mínimo no baú.", "p18ae_lg00 p11lg_06", "80;T:pecas_engenharia", icon="sfm:disk"),
        N("p18ae_lg06", "XNet sem fio", "Uma antena no telhado",
          """O roteador sem fio publica canais do XNet para outra rede sem passar cabo. Cada lado precisa de um roteador comum, ligado por cabo de roteamento, e de um roteador sem fio.
          Em cima do roteador sem fio vai a base, e sobre a base, uma ou duas antenas. O prato no lugar das antenas dá o maior alcance de todos. Sem antena, nada funciona.
          Dê ao canal um nome claro. É pelo nome que o outro lado o encontra.""",
          "xnet:wireless_router;xnet:antenna_base;xnet:antenna", "p18ae_lg00 p11lg_02", "90"),
        N("p18ae_lg07", "O posto que cuida de si", "Projeto: uma sala automática de ponta a ponta",
          """Junte o que aprendeu numa sala só: entrada de material, uma máquina, saída, descarte do excesso e parada automática quando houver o bastante.
          Deixe rodar por uma hora de jogo e volte. Se nada travou, a sala está pronta. Se travou, você já sabe procurar o ponto lento.
          Escreva numa placa o que a sala faz e onde fica o interruptor. O você do mês que vem agradece.""",
          "?Uma sala da base funcionou sozinha por uma hora, sem travar.", "p18ae_lg01|p18ae_lg03|p18ae_lg05|p18ae_lg06", "120;C:pacote_decoracao", icon="minecraft:observer", shape="diamond"),
    ]


def _computing() -> list[dict]:
    return [
        N("p18ae_cp00", "Computador para quem nunca programou", "Do primeiro comando ao primeiro programa",
          """Abra o computador e digite help. Depois, edit teste abre um editor. Escreva uma linha com print e uma frase entre aspas, salve com Ctrl e digite teste para rodar.
          Um programa é uma lista de ordens lida de cima para baixo. Se ele travar, segure Ctrl+T para interromper. Nada na base quebra por causa de um erro de digitação.
          O capítulo de ciência traz programas prontos do pack. Leia um deles por dentro: é o melhor exemplo.""",
          "?Escrevi e rodei meu primeiro programa.", "p11cp_00", "40", icon="computercraft:computer_normal"),
        N("p18ae_cp01", "Ligar tudo por código", "Relé de redstone",
          """O computador solta redstone só pelos próprios lados. O relé de redstone, ligado pela rede de modems, leva mais seis lados para qualquer canto da base.
          Com ele, um único computador abre portas, liga bombas e para máquinas em salas diferentes. Cada relé recebe um nome na rede, e o programa usa esse nome.
          Anote os nomes numa placa ao lado de cada relé antes de escrever o programa.""",
          "computercraft:redstone_relay*2;computercraft:wired_modem_full", "p18ae_cp00", "60;minecraft:redstone*16"),
        N("p18ae_cp02", "A tela no bolso", "Computador portátil com rádio",
          """O computador de bolso roda os mesmos programas. Combine-o na bancada com um modem sem fio e ele conversa com a base por rádio.
          Exemplo simples: a base envia a carga da bateria a cada dez segundos, e o portátil mostra. Outro: um menu no bolso que manda a porta abrir.
          Mensagem de rádio pode ser ouvida por qualquer um. Não envie senhas por ela.""",
          "computercraft:pocket_computer_advanced", "p18ae_cp01", "70"),
        N("p18ae_cp03", "Mochila sob controle", "Gerente de inventário",
          """O gerente de inventário mexe no inventário do jogador dono do cartão de memória que está dentro dele. Um programa pode tirar o saque da mochila e completar comida e flechas quando você pisa numa placa.
          Clique com o cartão na mão para gravá-lo como seu e guarde o bloco num lugar protegido. Quem tiver o cartão mexe na sua mochila.
          Comece só guardando itens de uma lista curta.""",
          "advancedperipherals:inventory_manager;advancedperipherals:memory_card", "p18ae_cp00 p11cp_01", "70;T:pecas_engenharia"),
        N("p18ae_cp04", "A base sabe quem chegou", "Detector de jogadores",
          """O detector informa ao computador quem está por perto. Isso permite acender luzes na chegada, tocar um aviso ou fechar o laboratório quando não há ninguém.
          Junte com o relé de redstone: se há alguém no raio, liga; se não, espera um minuto e desliga. É um programa de dez linhas.
          Avise os colegas de servidor. Um sensor na porta de casa é útil, um sensor espionando os outros não é.""",
          "advancedperipherals:player_detector", "p18ae_cp01 p11cp_01", "70"),
        N("p18ae_cp05", "Centro de dados", "Vinte e cinco simulações numa sala",
          """O Data Center roda até 25 modelos ao mesmo tempo e junta os drops num só lugar. Só aceita modelos no nível Self Aware: treine antes.
          É uma casca oca de 7×7×7, com chão de obsidiana e paredes de vidro preto. Portas próprias levam energia, matrizes e saída. O bloco central custa uma estrela do Nether e dois fragmentos de eco.
          Comece com poucos modelos, os que você mais gasta. Uma sala cheia precisa de muita energia e de lugar para guardar tudo.""",
          "hostilenetworks:data_center;hostilenetworks:data_center_io_port*2", "p11cp_07", "130;T:pecas_engenharia"),
        N("p18ae_cp06", "Turtle com um trabalho", "Um robô que volta para casa",
          """Escreva um programa em que a turtle cave um túnel de 16 blocos, guarde o que achou e volte ao ponto de partida. Antes de andar, confira o combustível, porque sem ele o robô fica preso no caminho.
          Trate os imprevistos: cascalho cai depois de cavado, e um animal pode bloquear a passagem. Repita a ordem de cavar até a frente ficar livre.
          Quando o básico funcionar, faça-a plantar ou construir um muro. A lógica é a mesma.""",
          "?Minha turtle completou uma tarefa e voltou sozinha ao início.", "p18ae_cp00", "90;C:kit_exploracao", icon="computercraft:turtle_normal"),
    ]


def _projecte() -> list[dict]:
    return [
        N("p18ae_pe00", "Alquimia além da mesa", "Ferramentas, anéis e muita luz",
          """O guia básico mostrou a troca de materiais. Aqui ficam os objetos: talismã que conserta, tocha que afasta mobs, anéis que voam e fazem chover.
          Quase todos usam matéria escura, que é da Era VII. Os primeiros três saem antes, com pó de covalência e uma pedra filosofal.""",
          "?Vi o que posso fazer antes e depois da matéria escura.", "p11pe_00", "30", icon="projecte:philosophers_stone"),
        N("p18ae_pe01", "Três pós, um conserto", "Covalência e talismã",
          """O pó de covalência vem em três qualidades. O baixo leva carvão vegetal e oito pedregulhos, o médio leva ferro e redstone, o alto leva diamante e carvão. Cada receita rende 40.
          Na bancada, o pó conserta ferramentas. Mas o melhor uso é o talismã: guarde-o no inventário e ele recupera a durabilidade de tudo, aos poucos.
          Ele também funciona no pedestal, consertando o equipamento de quem estiver por perto.""",
          "projecte:high_covalence_dust*8;projecte:repair_talisman", "p18ae_pe00", "60;minecraft:diamond"),
        N("p18ae_pe02", "Vara que avalia pedra", "Mineração com faro",
          """A vara de adivinhação lê os blocos à frente e diz o valor médio de EMC. Uma média alta numa parede de pedra quer dizer que há algo melhor escondido.
          A primeira lê perto. A segunda, feita com oito pós médios em volta da primeira, também lê mais fundo. Troque o alcance com a tecla de modo.
          Lembre que só materiais comuns têm valor neste pack. A vara não enxerga minério de outros mods.""",
          "projecte:divining_rod_2", "p18ae_pe01", "60;C:kit_exploracao"),
        N("p18ae_pe03", "Tocha que empurra", "Um quintal sem visitas",
          """A tocha de interdição afasta mobs hostis e projéteis que chegam perto. Ela não mata: só empurra. Ponha nas portas, no jardim e ao redor de máquinas delicadas.
          Leva uma pedra filosofal, mas ela volta para a sua mão depois da receita. O resto é diamante, glowstone e tochas de redstone.
          Não coloque perto da fazenda de mobs. Os mobs nunca chegarão ao fundo.""",
          "projecte:interdiction_torch*2", "p18ae_pe00", "60"),
        N("p18ae_pe04", "Fornalha escura", "Fundir em segundos",
          """A fornalha de matéria escura funde muito mais rápido que a comum e às vezes devolve um item a mais quando o ingrediente é minério. São oito blocos de matéria escura em volta de uma fornalha.
          Ela aceita Klein Star como combustível. Uma estrela carregada pelos coletores mantém a fundição acesa sem carvão.
          A versão vermelha é ainda melhor e parte desta. Não venda a escura.""",
          "projecte:dm_furnace", "p11pe_04", "100;T:pecas_engenharia"),
        N("p18ae_pe05", "Ferramentas que não gastam", "Picareta de matéria escura",
          """Ferramentas de matéria escura não têm durabilidade. A picareta usa três matérias e dois diamantes, e tem cargas: cada carga deixa a escavação mais rápida.
          As teclas do mod, nos Controles, mudam a carga e o modo. Nos modos de área, ela abre um túnel de três blocos por golpe.
          Depois, ela vira a base da picareta vermelha.""",
          "projecte:dm_pick", "p11pe_04", "90"),
        N("p18ae_pe06", "Voar com um anel", "Vento e pena",
          """O anel do lobo veloz permite voar. Ele usa quatro matérias escuras, quatro penas e uma faixa de ferro. Voar gasta EMC: tenha combustível alquímico ou uma Klein Star na mochila.
          O modo de proteção afasta mobs enquanto você voa. Quando o combustível acaba, o voo acaba, então olhe a reserva antes de sair por cima do vazio.
          A faixa de ferro serve de base para quase todos os anéis do mod. Faça algumas de uma vez.""",
          "projecte:iron_band*2;projecte:swiftwolf_rending_gale", "p11pe_04", "120;C:kit_exploracao"),
        N("p18ae_pe07", "Horta de deusa", "O anel que planta e colhe",
          """O anel da deusa da colheita faz as plantas em volta crescerem mais rápido. Ligado, ele também colhe o que está maduro.
          No pedestal de matéria escura, ele trabalha sozinho e cuida de tudo em volta. É a fazenda mais simples do fim de jogo: terra, água e um anel parado no meio.
          Clique no pedestal com a mão vazia para ativar. As partículas mostram que está ligado.""",
          "projecte:harvest_goddess_band;?Deixei o anel ativo num pedestal ao lado da plantação.", "p11pe_04", "100;minecraft:bone_meal*32"),
        N("p18ae_pe08", "Água e lava sem balde", "Dois amuletos",
          """O amuleto da maré é um balde de água que não acaba, e usar é de graça. O amuleto vulcânico faz o mesmo com lava, mas cada uso gasta EMC.
          Os dois enchem tanques e caldeirões com um clique. Num pedestal, o da maré chama a chuva e o vulcânico faz o tempo abrir.
          A lava infinita abastece geradores. Compare o custo em EMC com o de uma bomba no Nether.""",
          "projecte:evertide_amulet;projecte:volcanite_amulet", "p11pe_04", "90"),
        N("p18ae_pe09", "Mochila que se arruma", "Densidade eterna e buraco negro",
          """A gema da densidade eterna junta os blocos comuns do seu inventário e os condensa em materiais mais valiosos, como ferro, ouro ou diamante. Você escolhe o alvo e a lista do que ela pode gastar.
          A faixa do buraco negro puxa itens do chão. Juntas, elas transformam uma escavação em lingotes sem parar o trabalho.
          Configure a lista antes de ligar. Sem ela, a gema pode consumir os blocos da sua construção.""",
          "projecte:gem_of_eternal_density;projecte:black_hole_band", "p18ae_pe06", "100"),
        N("p18ae_pe10", "Mais luz, mais EMC", "Coletores e relés do segundo nível",
          """O coletor do segundo nível é o primeiro com uma matéria escura e glowstone em volta. Ele rende bem mais no mesmo espaço. O relé do segundo nível acompanha a vazão.
          Arranjo clássico: relé no centro, coletores encostados nele, condensador ou estrela no fim. O bônus do relé vale para cada coletor vizinho.
          Um bloco luminoso em cima de cada coletor mantém a produção à noite.""",
          "projecte:collector_mk2*2;projecte:relay_mk2;projecte:klein_star_zwei", "p11pe_03 p11pe_04", "110;minecraft:glowstone*8"),
        N("p18ae_pe11", "Condensador que lota", "Segundo nível: entrada e saída separadas",
          """No primeiro condensador, o que entra e o que sai dividem o mesmo espaço. O segundo separa os dois: uma metade para o que será gasto, outra para o que ficou pronto.
          Ele usa quatro blocos de matéria vermelha, quatro de matéria escura e o condensador antigo, que é gasto. Esvazie-o antes.
          Marque como alvo um material de valor baixo que a sua obra consome muito. É o melhor uso para vidro e tijolo.""",
          "projecte:condenser_mk2", "p18ae_pe10", "130;T:pecas_engenharia"),
        N("p18ae_pe12", "Armadura de gema", "O fim da estrada alquímica",
          """Cada peça parte da armadura vermelha, que parte da escura. O peitoral leva também o amuleto vulcânico, uma pedra do corpo e uma Klein Star Omega. A Omega são 1.024 estrelas do primeiro nível.
          Vestida, ela protege muito e dá visão noturna, passo alto e outros confortos, ligados por tecla. As habilidades de ataque estão desligadas neste pack.
          É um projeto longo, e nenhum objetivo principal depende dele.""",
          "projecte:gem_chestplate", "p18ae_pe11 p18ae_pe08", "200;C:pacote_decoracao", shape="diamond", size=1.2),
    ]


def _draconic() -> list[dict]:
    return [
        N("p18ae_de00", "O que fazer com o primeiro draconium", "Utilidades antes do poder",
          """A armadura Wyvern é da Era VIII. Antes dela, o mesmo minério já rende teleporte, ímã, geradores e uma rede de energia por cristal.
          Faça uma viagem ao End e volte com duas pilhas de minério. A Fortuna ajuda. Depois escolha uma destas utilidades, a que mais fizer falta.""",
          "?Tenho draconium guardado e escolhi a primeira utilidade.", "de_draconium", "30", icon="draconicevolution:draconium_ingot"),
        N("p18ae_de01", "Um lugar gravado", "Dislocator simples",
          """Agache e clique para gravar onde você está. Depois, um clique leva você de volta. O simples guarda um só lugar e se desgasta, então grave a sua casa.
          Leva pó de blaze, pó de draconium e um olho do End. É barato o bastante para cada jogador ter o seu.
          O pedestal do mod transforma o dislocator num ponto fixo: pise e viaje. Bom para a entrada de uma vila.""",
          "draconicevolution:dislocator;draconicevolution:dislocator_pedestal", "p18ae_de00", "70;C:kit_exploracao"),
        N("p18ae_de02", "Agenda de viagens", "Dislocator avançado",
          """O avançado guarda uma lista de lugares, com nome, e viaja entre dimensões. As pérolas do End são o combustível: carregue várias na tela dele.
          Ele é feito por fusão, com o simples no centro. Serve de primeira receita real para o seu altar.
          A tela também tem o modo de salto curto, para atravessar paredes e vãos.""",
          "draconicevolution:advanced_dislocator", "p18ae_de01 p11eg_01", "90;minecraft:ender_pearl*8"),
        N("p18ae_de03", "Portal na parede", "Receptáculo e obsidiana infundida",
          """Monte uma moldura de obsidiana infundida e ponha o receptáculo numa das bordas. Um dislocator dentro dele abre um portal para o lugar gravado.
          Com um par de dislocators ligados, dois portais se conectam um ao outro. É a melhor porta entre a base e uma estação, porque visitantes também passam.
          A moldura aceita formatos variados, desde que feche. Teste com um item barato antes de deixar visitantes usarem.""",
          "draconicevolution:infused_obsidian*10;draconicevolution:dislocator_receptacle", "p18ae_de01", "90;T:pecas_engenharia"),
        N("p18ae_de04", "Ímã de longo alcance", "Itens vêm até você",
          """O Item Dislocator puxa os itens do chão enquanto está ligado na mochila. Clique com ele na mão para ligar e desligar.
          Para proteger uma fazenda, coloque um inibidor de deslocamento: itens a até 5 blocos dele não são puxados.
          Desligue antes de entrar na área de outro jogador. Ímã ligado causa briga em servidor.""",
          "draconicevolution:magnet", "p18ae_de01", "60"),
        N("p18ae_de05", "Combustível em quatro marchas", "Gerador draconiano",
          """Este gerador queima carvão e troca de modo. No econômico, o mesmo carvão rende muito mais energia, só que devagar. No modo turbo, é o contrário.
          Use o econômico para manter a base e o turbo para carregar uma fusão. A troca é na tela, sem redstone.
          Ele é feito com tijolos do Nether, ferro, uma fornalha e dois núcleos. Dá para ter vários.""",
          "draconicevolution:generator", "p18ae_de00", "60;minecraft:coal*32"),
        N("p18ae_de06", "Energia por cristais", "Rede de luz sem fio",
          """O cristal de entrada e saída encosta na máquina. O de repasse leva a energia adiante. O sem fio entrega a várias máquinas à vista. O Crystal Binder liga um ao outro com dois cliques.
          Agache e clique num cristal de entrada para inverter o sentido. As linhas de luz mostram o caminho e a direção.
          Eles não atravessam dimensões. Dentro de uma sala, ficam bonitos e poupam cabos.""",
          "draconicevolution:basic_io_crystal*2;draconicevolution:basic_relay_crystal;draconicevolution:crystal_binder", "p18ae_de00", "80;T:pecas_engenharia"),
        N("p18ae_de07", "Moedor de mobs", "Drops e experiência num bloco",
          """O Grinder mata os mobs da área à sua frente. A tela mostra o alcance no mundo e tem botões para recolher itens num baú vizinho e guardar a experiência dentro da máquina.
          Leva uma espada de diamante, crânios, draconium e um núcleo de energia. Ligado a um spawner, vira a fazenda mais compacta do mod.
          Uma alavanca resolve o excesso. Sem baú livre, os itens ficam no chão e pesam no servidor.""",
          "draconicevolution:grinder", "p18ae_de06", "80"),
        N("p18ae_de08", "Encantamento de volta ao livro", "Desencantador",
          """O Disenchanter tira encantamentos de um item e os passa para livros, um por vez, ao custo de experiência. O item continua inteiro.
          É o destino do saque de masmorra: em vez de jogar fora uma bota ruim com um bom encantamento, guarde só o livro.
          Estantes ao lado deixam a biblioteca à mão. Monte junto da mesa de encantar.""",
          "draconicevolution:disenchanter", "p18ae_de00", "70;minecraft:book*8"),
        N("p18ae_de09", "Baú que funde", "Baú de draconium",
          """O baú de draconium tem espaço de sobra, uma fornalha interna e uma bancada na mesma tela. Esvazie antes de quebrar o bloco.
          A alimentação automática funde o que você filtrar. No modo fixo, ela deixa um item na fornalha para lembrar qual é o filtro.
          Ponha um funil no topo e a mina inteira chega cru e sai em lingotes.""",
          "draconicevolution:draconium_chest", "p11eg_01", "90"),
        N("p18ae_de10", "Injetores de segundo nível", "A porta da Era VIII",
          """A receita Wyvern pede injetores Wyvern, e o injetor Wyvern é feito com injetores básicos. Suba um por um: a fusão usa o básico como peça central e um núcleo Wyvern por injetor.
          O núcleo leva uma estrela do Nether, então o total depende de quantos você quer. Conte os ingredientes da próxima receita e faça só esse número.
          Os injetores antigos continuam servindo para receitas simples.""",
          "draconicevolution:wyvern_crafting_injector*4", "e78_wyvern p11eg_01", "120;T:pecas_engenharia"),
        N("p18ae_de11", "Módulos: monte a sua peça", "Uma grade dentro da armadura",
          """Equipamento do mod vem com uma grade vazia. Cada módulo ocupa alguns quadrados e dá um efeito: energia, velocidade, área, escudo. A peça sozinha faz pouco. Os módulos fazem o trabalho.
          Todos partem do núcleo de módulo. O de energia é o primeiro, porque sem carga nada mais funciona.
          Abra a grade pela tecla de módulos do mod, com o item no inventário. Trocar é livre e não gasta nada.""",
          "draconicevolution:module_core*4;draconicevolution:item_draconium_energy", "e78_wyvern", "80"),
        N("p18ae_de12", "Peitoral Wyvern", "Escudo antes de tudo",
          """O peitoral vai no lugar da armadura comum. Escudo é o motivo de usá-lo: ele absorve o dano antes da sua vida e recarrega com energia.
          São dois tipos de módulo juntos. O de controle liga o escudo e leva um coração de dragão. O de capacidade define quanto ele aguenta. Sem o controle, a capacidade não faz nada.
          Escudo zerado demora para voltar. Recuar por alguns segundos salva mais que um segundo peitoral.""",
          "draconicevolution:wyvern_chestpiece;draconicevolution:item_wyvern_shield_control;draconicevolution:item_wyvern_shield_capacity*2", "p18ae_de10 p18ae_de11", "150;C:kit_exploracao"),
        N("p18ae_de13", "Voar e não morrer", "Dois módulos de sobrevivência",
          """O módulo de voo leva um élitro e um foguete. O de imortalidade leva um totem e, ao contrário dele, recarrega depois de salvar você.
          Encaixe os dois na mesma grade com o escudo. Se faltar espaço, tire velocidade e pulo primeiro.
          Teste a queda num lugar seguro. O voo gasta energia, e o peitoral sem carga é só um enfeite.""",
          "draconicevolution:item_wyvern_flight;draconicevolution:item_wyvern_undying", "p18ae_de12", "110"),
        N("p18ae_de14", "Recarregar tudo de uma vez", "Transfusor de energia",
          """O transfusor tem quatro lugares para itens com bateria. Encha uma armadura inteira enquanto você come, ou use o modo inverso para descarregar capacitores na rede.
          A entrada pode ser dividida por igual ou em fila, da esquerda para a direita. A fila é melhor quando você tem pressa de um item só.
          Um capacitor cheio na mochila recarrega o equipamento em campo.""",
          "draconicevolution:energy_transfuser;draconicevolution:wyvern_capacitor", "p18ae_de12", "100;T:pecas_engenharia"),
        N("p18ae_de15", "Injetores despertos", "O último degrau antes do Caos",
          """Cada injetor desperto parte de um Wyvern e gasta um bloco de draconium desperto e núcleos. É a peça mais cara antes do Guardian, e a armadura Draconic depende dela.
          Junte primeiro os corações: cada leva de quatro blocos despertos gasta um. Planeje quantos dragões ainda faltam.
          Energia também conta. Uma receita desperta pede muito mais que uma Wyvern, então encha o núcleo de energia antes.""",
          "draconicevolution:awakened_crafting_injector*4", "p18ae_de10 p11eg_04", "160;minecraft:end_crystal*4"),
        N("p18ae_de16", "Ilha do Caos", "O guardião do fim do End",
          """A cada 10.000 blocos no End existe uma ilha com um cristal enorme e um guardião. Vá equipado: escudo cheio, voo, totem e um arco forte. Marque a coordenada com antecedência.
          Primeiro caem os cristais que curam o guardião. Só depois ele sente os golpes. Lute no alto e longe da ilha, para ter espaço de fuga.
          Ao quebrar o cristal central, corra. Ele explode, e a explosão alcança longe. Os fragmentos esperam por você.""",
          "K:draconicevolution:draconic_guardian*1|Derrote o Chaos Guardian;draconicevolution:chaos_shard", "p18ae_de13 p18ae_de15", "250;C:kit_exploracao", shape="diamond", size=1.3),
    ]


def _avaritia() -> list[dict]:
    return [
        N("p18ae_av00", "Um mod feito para o excesso", "O que vale a pena de verdade",
          """O Re:Avaritia existe para gastar o que sobra de uma base enorme. A rota principal usa só parte dele, com atalhos do pack. O resto é coleção: ferramentas exageradas, comidas absurdas e bancadas em escada.
          Siga por gosto. O caminho original das bancadas não é exigido em lugar nenhum da campanha.""",
          "?Sei quais partes deste mod são coleção.", "p11eg_00", "30", icon="avaritia:compressed_crafting_table"),
        N("p18ae_av01", "A bancada de sculk", "Nove vezes nove",
          """Nove bancadas viram uma comprimida, e nove dessas viram a dupla. São 81 bancadas: uma floresta pequena.
          Com fragmentos de eco, sculk e um catalisador em volta, a dupla vira a bancada de sculk, também de 3×3. Ela faz as primeiras receitas próprias do mod.
          Tudo de sculk vem das cidades antigas. Vá em silêncio e leve lã para abafar os passos.""",
          "avaritia:double_compressed_crafting_table;avaritia:sculk_crafting_table", "p18ae_av00", "80;C:kit_exploracao"),
        N("p18ae_av02", "A bancada do Nether", "Grade de 5×5",
          """Feita na bancada de sculk com crânios de esqueleto Wither, uma âncora de renascimento, netherita e uma estrela do Nether. Ela abre receitas de 5×5.
          Vale guardar crânios desde cedo. O encantamento de Saque aumenta a chance, e a fazenda do Wither pede os mesmos.
          É nela que nasce o cubo de blaze, usado nas ferramentas de fogo.""",
          "avaritia:nether_crafting_table", "p18ae_av01", "90"),
        N("p18ae_av03", "A bancada do End", "Grade de 7×7",
          """Esta pede três molduras de portal do End, que não se quebram na mão. O próprio mod tem uma receita para fabricá-las na bancada do Nether, com cristais do End, blocos de esmeralda e matriz de cristal.
          O restante é comum do End: cristais, púrpura, sopro do dragão e um baú do Ender. Colha o sopro com garrafas vazias durante a luta.
          Com 49 espaços, ela já faz as ferramentas de cristal.""",
          "avaritia:end_crafting_table", "p18ae_av02 p18ae_av04", "100"),
        N("p18ae_av04", "Treliça e matriz", "Diamante levado a sério",
          """Oito diamantes em volta de um fragmento de netherita formam uma treliça. Seis treliças e três estrelas do Nether dão um lingote de matriz de cristal.
          O pack oferece uma leva maior: oito matrizes com blocos de diamante, calorita, draconium e uma única estrela. Quase sempre é a melhor conta.
          A matriz é da Era VIII. A treliça pode ser adiantada antes.""",
          "avaritia:diamond_lattice*4;avaritia:crystal_matrix_ingot*8", "p18ae_av00", "110;T:pecas_engenharia"),
        N("p18ae_av05", "Um baú que não acaba", "Engrenagem de nêutron e baú comprimido",
          """Quatro lingotes de nêutron e uma matriz fazem uma engrenagem. Oito baús em volta dela formam o baú comprimido, com muito mais espaço que um baú duplo no lugar de um bloco.
          Use onde cabem poucos blocos, como dentro de um veículo ou de uma sala compacta.
          Mais tarde, ele é a base do baú infinito.""",
          "avaritia:neutron_gear;avaritia:compressed_chest", "p11eg_05 p18ae_av04", "120"),
        N("p18ae_av06", "Carvão refinado", "Uma pepita e oito carvões",
          """Oito carvões em volta de uma pepita de nêutron, numa grade de 5×5, dão um carvão refinado. Ele queima por muito mais tempo que o comum.
          É também o caminho curto para o combustível estelar, que junta blocos desse carvão e uma singularidade eterna.
          Compare antes: uma pepita de nêutron vale mais em outra receita se você ainda não tem a bancada extrema.""",
          "avaritia:refined_coal", "p11eg_05 p18ae_av02", "80"),
        N("p18ae_av07", "Picareta que derrete", "Ferramentas de blaze",
          """A picareta de blaze funde o que quebra: o minério já cai em lingote. O machado queima a floresta e deixa carvão vegetal. A espada corta crânios de esqueletos e os escurece.
          Todas usam cubos de blaze, feitos de varas, pó, bolas de fogo e detritos antigos.
          São fortes e divertidas, mas não substituem o equipamento do Draconic em combate sério.""",
          "avaritia:blaze_cube*4;avaritia:blaze_pickaxe", "p18ae_av02", "100"),
        N("p18ae_av08", "Picareta de cristal", "Quebra até a rocha-mãe",
          """A picareta de cristal quebra rocha-mãe e molduras de portal do End. Ela também alterna entre Fortuna III e Toque Suave: a mesma ferramenta serve para minério e para bloco bonito.
          Ela gasta blocos de matriz e de nêutron. É cara, então faça depois de garantir o catalisador.
          Cuidado com o fundo do mundo: um buraco na rocha-mãe leva ao vazio.""",
          "avaritia:crystal_pickaxe", "p18ae_av03 p18ae_av05", "130"),
        N("p18ae_av09", "Compressor de nêutron", "Milhares de itens num ponto",
          """O compressor esmaga uma quantidade enorme de um só material até formar uma singularidade. O JEI mostra quanto cada metal pede. Trave a receita para que nada estranho entre.
          Alimente por cano direto do armazenamento. À mão, ninguém termina.
          Neste pack, o catalisador do infinito não precisa de singularidades. Faça o compressor pelo projeto, não por obrigação.""",
          "avaritia:neutron_compressor;A:avaritia:main/singularity|Primeira singularidade", "p18ae_av05 p11eg_06", "160;T:pecas_engenharia"),
        N("p18ae_av10", "Jantar cósmico", "Uma almôndega de tudo",
          """As almôndegas cósmicas juntam todas as carnes e peixes do jogo, ovos e uma pepita de nêutron. O ensopado supremo faz o mesmo com frutas, legumes e cogumelos.
          São as comidas mais completas do pack. O difícil não é o nêutron: é lembrar do peixe tropical e da batata venenosa.
          Boa desculpa para usar a fazenda, o aquário e a cozinha no mesmo dia.""",
          "avaritia:cosmic_meatballs;avaritia:ultimate_stew", "p11eg_06", "120;T:suprimentos_culinaria"),
        N("p18ae_av11", "A pérola mais pesada", "Endest Pearl",
          """Pérolas, pedra do End, lingotes de nêutron e uma estrela formam a Endest Pearl. Atirada, ela abre um buraco negro que puxa e destrói o que está perto. Nunca use dentro de casa.
          Ela é ingrediente dos coletores densos, do núcleo de aprimoramento e dos anéis. Faça duas: uma para testar bem longe, outra para guardar.""",
          "avaritia:endest_pearl", "p11eg_06 p18ae_av05", "120"),
        N("p18ae_av12", "Picareta do infinito", "O bloco não resiste",
          """Depois do Núcleo da Ascensão, uma leva de Infinity rende oito lingotes e devolve o Núcleo. Isso muda a conta de todas as ferramentas.
          A picareta tem um modo martelo que abre uma cratera a cada golpe e guarda o resultado num aglomerado de matéria. Abra o aglomerado em casa, perto de um armazém vazio.
          Há filtro para proteger blocos na área. Configure antes de cavar perto da base.""",
          "avaritia:infinity_ingot*8;avaritia:infinity_pickaxe", "av_infinity", "200"),
        N("p18ae_av13", "Uma dimensão no dedo", "Anéis de nêutron e do infinito",
          """O anel de nêutron guarda um cubo de 16 blocos e o recoloca em outro lugar. Marque a base com um clique, confira a prévia e solte. Dá para mudar uma casa inteira.
          O anel do infinito vai além: cria uma dimensão só sua, com regras de estruturas e mobs, e uma lista de quem pode entrar.
          Apagar essa dimensão é definitivo. Tire tudo de lá antes.""",
          "avaritia:neutron_ring;avaritia:infinity_ring", "p18ae_av11 av_infinity", "250;C:pacote_decoracao", shape="diamond", size=1.2),
    ]


def build() -> list[dict]:
    return [
        tree_chapter("guia_ae2_avancado", "AE2 Avançado: Estoque, Automação e Quântica",
                     "Jardim de certus, sub-redes, CPUs, matriz de montagem, acesso remoto e espaço", "ae2:singularity", _ae2()),
        tree_chapter("guia_rs2_avancado", "Refined Storage 2 Avançado",
                     "Regulação, redstone, segurança, redes à distância, discos especiais e vazão", "refinedstorage:network_transmitter", _rs2()),
        tree_chapter("guia_logistica_avancada", "Logística: Consertando Gargalos",
                     "Gavetas, roteadores, programas do SFM e XNet sem fio", "modularrouters:distributor_module", _logistics()),
        tree_chapter("guia_computacao_aplicada", "Computação Aplicada",
                     "Primeiro programa, relés, rádio, sensores, turtles e centro de dados", "computercraft:pocket_computer_advanced", _computing()),
        tree_chapter("guia_ascensao_projecte", "Alquimia Avançada (ProjectE)",
                     "Talismã, anéis, amuletos, coletores, condensador e armadura de gema", "projecte:swiftwolf_rending_gale", _projecte()),
        tree_chapter("guia_ascensao_draconic", "Draconic: do Minério ao Caos",
                     "Teleporte, cristais, módulos, injetores e o Chaos Guardian", "draconicevolution:chaos_shard", _draconic()),
        tree_chapter("guia_ascensao_avaritia", "Re:Avaritia: a Coleção do Excesso",
                     "Bancadas em escada, cristal, nêutron, comidas cósmicas e anéis", "avaritia:infinity_catalyst", _avaritia()),
    ]
