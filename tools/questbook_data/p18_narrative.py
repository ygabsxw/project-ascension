"""Fase 18: campanha opcional "O legado perdido".

Cada investigação aceita mais de uma entrada: o documento achado em uma arca ou a visita já feita no Atlas.
"|" nas dependências quer dizer "basta uma". Nenhuma quest da campanha principal depende daqui.
"""
from questbook_data.p18_common import N, tree_chapter


def _archive() -> dict:
    nodes = [
        N("p18nar_a00", "O legado perdido", "Quem viveu aqui antes", """
Cidades vazias, laboratórios em silêncio e máquinas desligadas. Os documentos espalhados por aí contam o que houve.
A história é opcional e pode ser lida em qualquer ordem. Nada da campanha principal depende dela.
Comece por qualquer investigação ao lado. Os códigos, como GEN-012, ligam livros, quests e terminais.""",
          "?Entendi que a campanha é opcional e pode ser lida fora de ordem.", rewards="30"),
        N("p18nar_a01", "Seguir uma pista", "Do código ao lugar", """
Os documentos citam lugares pelo nome usado na Explorer's Compass, como abandoned_data_center. Abra a bússola, digite parte do nome e escolha.
A busca só enxerga a dimensão em que você está. Pista da Lua se procura na Lua.
Se a distância for grande demais, siga outra pista: toda investigação tem mais de uma entrada.""",
          "explorerscompass:explorerscompass", "p18nar_a00", "40;T:kit_exploracao"),
        N("p18nar_a02", "Livros nas arcas", "Cada jogador sorteia o seu", """
Arcas de arquivo, controle e direção têm mais chance de guardar documentos. Com o Lootr, cada jogador abre a própria versão da arca.
Um mesmo documento aparece em pelo menos dois lugares diferentes. Não achou aqui? Tente outro da mesma organização.
Leve um baú para casa: a coleção fica melhor junta.""",
          "?Abri uma arca de arquivo ou sala de controle em uma instalação.", "p18nar_a01", "40"),
        N("p18nar_a03", "Terminal local", "O comando legado", """
Coloque um computador do CC: Tweaked, clique nele e digite legado. O programa já vem no pacote e não usa rede.
Digite legado arquivo GEN-012 para ler um documento pelo código. Assim ninguém fica preso por um livro perdido.
A parte de telemetria avisa na tela o que é simulação da história e o que é dado real do seu computador.""",
          "computercraft:computer_normal;?Abri o programa legado em um computador.", "p18nar_a00", "50;computercraft:disk*2"),
        N("p18nar_a04", "Segunda via", "Livro e pena no cortador de pedra", """
A primeira pista de cada organização pode ser copiada: ponha um livro com pena no cortador de pedra e escolha o título.
As outras pistas continuam no mundo e no terminal. A cópia existe para você sempre ter por onde começar.
A cópia conta nas quests do mesmo jeito que o original.""",
          "minecraft:writable_book;minecraft:stonecutter", "p18nar_a00", "40"),
        N("p18nar_a05", "Sala de arquivo", "Guarde o que encontrar", """
Monte um canto de leitura: atril para o livro da vez e estantes entalhadas para o resto. A estante entalhada aceita livros escritos.
Um comparador ao lado da estante lê o último espaço usado. Dá para acender uma luz quando um livro sai do lugar.
Em equipe, deixe a sala aberta aos aliados no FTB Chunks.""",
          "minecraft:lectern;minecraft:chiseled_bookshelf*2", "p18nar_a02|p18nar_a04", "50;T:pacote_decoracao"),
        N("p18nar_a06", "Oito organizações", "Quem é quem", """
IND: Industries, fábricas e trens. HEL: Helios, energia. ABY: Abyssal, fundo do mar. GEN: Genesis, genética.
ATL: Atlas, aviação e espaço. NEX: Nexus, redes. AET: Aether, magia e história. ASC: Directorate, coordenação.
As três primeiras letras do código dizem quem escreveu. Quem escreveu sabia só a sua parte.""",
          "?Sei reconhecer a organização pelo código do documento.", "p18nar_a00", "30"),
        N("p18nar_i99", "Só pelo terminal", "Outra entrada · Industries", """
Não achou os livros? Leia no computador, nesta ordem: IND-004, IND-009, IND-023, IND-038 e IND-061. O comando é legado arquivo seguido do código.
O texto é o mesmo dos livros. O que muda é o passeio: as fábricas e a mina têm peças que ainda servem.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_a03", "40"),
        N("p18nar_i01", "Aviso aos turnos", "Industries · IND-004", """
Um aviso colado no quadro de turnos de uma fábrica. Pede para esvaziar as máquinas e deixar tudo no lugar.
Procure em fábricas, vilas operárias, estações de carga e complexos de pesquisa. Também dá para copiar.
Repare nas máquinas que você já recuperou: alguma tinha material dentro?""",
          "DOC:IND-004|Aviso aos turnos", "p18nar_a06", "50;T:pecas_engenharia"),
        N("p18nar_i02", "Carga sem nota", "Industries · IND-009", """
Um registro de rota de trem com um detalhe fora do comum. O papel costuma estar em cabines, depósitos e no porto.
O texto também ensina onde pôr os sinais: entre os trechos, para um trem parado não travar a estação.
O destino da carga é a próxima pergunta. Compare com o que a Helios escreveu.""",
          "DOC:IND-009|Rota de carga 9", "p18nar_i01|p11st_03", "50"),
        N("p18nar_i03", "Rendimento acima do teto", "Industries · IND-023", """
O turno da refinaria achou um número que não devia existir e recebeu ordem de não anotar outra vez.
Está em salas de controle de refinarias e plataformas de petróleo. A nota sobre saída cheia vale para a sua torre também.
Guarde este código. Outra organização fez a mesma conta por outro caminho.""",
          "DOC:IND-023|Relatório da refinaria", "p18nar_i01|p12_oil_refinery_complex|p11st_06", "60"),
        N("p18nar_i04", "Frente 7", "Industries · IND-038", """
Um chefe de frente descreve um veio estranho no fundo da mina e quem comprou tudo que saiu dali.
As minas profundas ficam em serras e picos rochosos. Leve luz, comida e um caminho de volta marcado.
Draconium natural aparece no End e, em menor quantidade, perto do fundo do mundo e no Nether.""",
          "DOC:IND-038|Mina profunda, frente 7", "p18nar_i01|p12_deep_mining_shaft", "60"),
        N("p18nar_i05", "Bilhete no quadro de luz", "Industries · IND-061", """
O último bilhete da Industries é curto e guarda uma palavra. Anote a palavra e o código.
Está em complexos subterrâneos, na mina e na fábrica de automóveis. O terminal também abre o texto.
Cada organização tem um documento com o número 061. Junte os sete antes de tentar a frase.""",
          "DOC:IND-061|Bilhete no quadro de luz", "p18nar_i02|p18nar_i03|p18nar_i04|p18nar_i99", "80;T:pecas_engenharia",
          hide_until_deps_complete=True),
    ]
    return tree_chapter("legado_arquivo", "O Legado · Arquivo e Industries", "Como investigar, terminais e a primeira organização",
                        "minecraft:writable_book", nodes, links=["wd_telemetry", "p16sr_00"])


def _genesis() -> dict:
    nodes = [
        N("p18nar_g00", "Por onde começar", "Investigação Genesis", """
A Genesis criava dinossauros e escrevia muito bem. Os parques estão vazios, mas as fichas continuam nas gavetas.
Há três entradas: o guia do visitante, o caderno de campo ou uma visita a qualquer parque do Atlas.
Leve armas ou, melhor, um bom muro. Alguns moradores ficaram.""",
          "?Escolhi por onde começar a investigação Genesis.", rewards="30"),
        N("p18nar_g99", "Fichas digitalizadas", "Outra entrada · Genesis", """
Quem não encontra selva por perto lê no computador: GEN-012, GEN-019, GEN-028, GEN-047, ABY-029, GEN-053, GEN-058 e GEN-061.
Depois de ler, visite pelo menos um parque quando der. Portões e recintos contam uma parte que o papel não conta.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_g00", "40"),
        N("p18nar_g01", "Guia do visitante", "GEN-012", """
Um folheto alegre com o caminho da rocha ao ovo em uma linha: limpar, extrair, sequenciar, sintetizar e incubar.
Aparece em portarias, escolas, shoppings e no centro de visitantes. É uma das pistas que podem ser copiadas.
O folheto cita o laboratório aberto ao público. Vá ver o que sobrou dele.""",
          "DOC:GEN-012|Guia do visitante", "p18nar_g00", "50"),
        N("p18nar_g02", "Caderno de campo", "GEN-019", """
Anotações da vala 4, com dicas de quem escavava todo dia e uma observação que ninguém explicou.
Procure nas mesas de registro dos complexos de escavação, em deserto, savana e planície.
Compare a posição dos ossos com o que as fichas do parque dizem sobre os animais vivos.""",
          "DOC:GEN-019|Caderno de campo, vala 4", "p18nar_g00|gen_asc_digsite|p11st_08", "50"),
        N("p18nar_g03", "Animais que param", "GEN-028", """
A clínica anotou um comportamento que se repete nos dias de carga alta na usina.
Está nas salas de veterinária, na guarita e nos recintos grandes. O fim da ficha ajuda no seu parque: quase toda fuga é porta aberta.
Se já tem um recinto, veja se há folga entre a cerca interna e a passarela.""",
          "DOC:GEN-028|Ficha: recinto dos grandes", "p18nar_g01|p11st_09|p12_genesis_visitor_center", "60"),
        N("p18nar_g04", "Relatório 047", "GEN-047", """
O documento mais citado da Genesis. Liga três organizações no mesmo dia e menciona uma diferença de minutos.
Fica em salas de genética, operações e quarentena. Anote o número de minutos: ele abre o trecho final dos gravadores.
Siga depois para o fundo do mar ou para o relé orbital. As duas pontas contam a mesma história.""",
          "DOC:GEN-047|Relatório 047", "p18nar_g02|p18nar_g03|p12_genesis_island_complex", "80"),
        N("p18nar_g05", "As doze amostras", "ABY-029", """
O almoxarife do laboratório submarino registrou a chegada das amostras e o motivo verdadeiro do envio.
O recibo está nas arcas de biologia e arquivo da base abissal, e uma cópia ficou na lagoa da Genesis.
Quem não mergulha encontra a cópia na lagoa, em praias e pântanos.""",
          "DOC:ABY-029|Transferência GEN/ABY", "p18nar_g04|p12_genesis_aquatic_lagoon", "70"),
        N("p18nar_g06", "Quarentena de quê?", "GEN-053", """
As placas dizem quarentena. O papel da guarda diz outra coisa.
Procure no monotrilho, no atol de mar quente e no posto do hospital. Há sempre um vigia que escreve demais.
A resposta muda o jeito de olhar para os alimentadores automáticos vazios.""",
          "DOC:GEN-053|Quarentena: motivo", "p18nar_g04|p12_genesis_monorail_quarantine|p12_genesis_predator_isles", "70"),
        N("p18nar_g07", "Marcas na cerca", "Leitura do lugar", """
Volte a um recinto com calma e olhe portões, trincos e o lado para onde cada porta abriu.
Uma cerca rompida e uma cerca aberta deixam sinais diferentes. As fichas da Genesis falam das duas.
Tire uma foto com a câmera do Exposure, se quiser guardar a prova na sala de arquivo.""",
          "?Examinei os portões de um recinto abandonado.;~exposure:photograph|Fotografia da cerca", "p18nar_g03|p18nar_g06", "50"),
        N("p18nar_g08", "Chaves dos recintos", "GEN-058", """
A tratadora deixou por escrito o que fez com as chaves. É a versão dela contra todas as outras.
Está na guarita, na sala de rádio do parque, no viveiro e no centro de operações da ilha.
O último parágrafo é um conselho de obra: portão largo, água dentro e comida longe da cerca.""",
          "DOC:GEN-058|Chaves dos recintos", "p18nar_g06|p18nar_g07|p18nar_g99", "80;T:suprimentos_culinaria", hide_until_deps_complete=True),
        N("p18nar_g09", "Etiqueta de incubadora", "GEN-061", """
Uma etiqueta colada onde devia haver um ovo, com a palavra da Genesis.
Procure em laboratórios de genética, no preparo de fósseis e na clínica. Anote a palavra junto com as outras.
O bilhete diz onde está a seguinte. A ordem final é outra pista, guardada pela Nexus.""",
          "DOC:GEN-061|Etiqueta de incubadora", "p18nar_g05|p18nar_g08|p18nar_g99", "80", hide_until_deps_complete=True),
        N("p18nar_g10", "Projeto: parque que não depende de você", "Aplicação da investigação", """
Use o que leu: alimentador com estoque para dias, água no recinto e uma área onde o animal coma sem máquina.
Deixe duas portas em sequência na passarela. Se uma ficar aberta, a outra segura.
Os planos de recinto da pasta schematics servem de base. Abra na Schematic Table do Create.""",
          "?Construí um recinto que funciona alguns dias sem ninguém por perto.", "p18nar_g08", "100;T:pacote_decoracao;C:suprimentos_culinaria"),
    ]
    return tree_chapter("legado_genesis", "O Legado · Genesis", "Parques, laboratórios e um relatório que não fecha",
                        "minecraft:bone", nodes, links=["gen_fossils", "p11gd_00"])


def _atlas() -> dict:
    nodes = [
        N("p18nar_t00", "Pistas em terra firme", "Investigação Atlas", """
A Atlas tinha foguetes, estações e colônias. Quase tudo começa em terra, no centro de lançamento e nos aeroportos.
Você pode avançar bastante antes de ter foguete. As pistas da Lua, de Marte e da órbita têm cópia em terra ou no terminal.
Quem já voa pode entrar pela Lua ou por Marte.""",
          "?Escolhi por onde começar a investigação Atlas.", rewards="30"),
        N("p18nar_t99", "Rádio e fita", "Outra entrada · Atlas", """
Ainda sem foguete? O computador guarda ATL-019, ATL-027, ATL-035, ATL-042, ATL-048, ATL-055 e ATL-061.
Ler daqui não substitui a viagem, mas mostra quais lugares valem o combustível: abrigo lunar primeiro, Marte depois.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_t00", "40"),
        N("p18nar_t01", "Lista antes do voo", "ATL-019", """
Quatro itens ditos em voz alta antes de cada partida. Vale para o foguete do Ad Astra e para a sua nave.
Está em torres de controle, hangares, oficinas de aeroporto e no centro de lançamento. Pode ser copiada.
Booster sólido não desliga depois de aceso. Teste a primeira montagem sem passageiros.""",
          "DOC:ATL-019|Lista antes do voo", "p18nar_t00", "50;T:suprimentos_espaco"),
        N("p18nar_t02", "Contagem de assentos", "ATL-027", """
O controlador contou as naves três vezes. O resultado é o mesmo nas três.
Procure no centro de lançamento, na torre do aeroporto e no centro de dados.
Guarde os números. Um documento de bordo mostra quem os recebeu.""",
          "DOC:ATL-027|Contagem de assentos", "p18nar_t01|p12_terrestrial_launch_center|p11st_04", "60"),
        N("p18nar_t03", "Seis horas sem Terra", "ATL-035", """
O diário do relé orbital descreve um dia em que o rádio parou e a janela não.
O original está na órbita, e uma cópia ficou no centro de lançamento. Compare os minutos com o relatório 047 da Genesis.
O texto traz um aviso útil: o Sputnik mantém a região carregada. Recolha o seu quando terminar.""",
          "DOC:ATL-035|Relé: diário de turno", "p18nar_t02|p18nar_g04|p12_orbital_derelict", "80"),
        N("p18nar_t04", "Gravador da nave 3", "ATL-042", """
A transcrição de uma descida na Lua. A nave acidentada fica nas planícies lunares e a cópia, no centro de lançamento.
O texto cita um abrigo próximo. Na Lua, procure por lunar_emergency_bunker na bússola.
Leve oxigênio para a volta, não só para a ida.""",
          "DOC:ATL-042|Caixa-preta da nave 3", "p18nar_t02|sp_asc_structures|p11st_10", "80"),
        N("p18nar_t05", "Ouvir a caixa-preta", "Terminal: legado caixapreta", """
Digite legado caixapreta ATL-042 em qualquer computador. O gravador toca a descida trecho por trecho.
O fim está fora de tempo e pede um número de minutos. O número aparece em dois documentos de organizações diferentes.
Há mais dois gravadores no terminal. Use o código do documento que fala de cada um.""",
          "?Ouvi o trecho final de pelo menos um gravador.", "p18nar_t03|p18nar_t04|p18nar_t99", "70;computercraft:disk*2"),
        N("p18nar_t06", "Rotina do abrigo", "ATL-048", """
Uma comandante escreve do abrigo lunar para não perder a conta dos dias.
Está no abrigo, na colônia lunar e em arcas de comunicação de Marte. O terminal guarda uma cópia.
O conselho sobre portas é real: o distribuidor de oxigênio precisa de sala fechada.""",
          "DOC:ATL-048|Abrigo lunar: rotina", "p18nar_t04|p12_lunar_mining_colony|p17l_09", "90"),
        N("p18nar_t07", "Carta sem envelope", "ATL-055", """
Marte escreveu dois anos depois de todos. É o documento mais recente que alguém já encontrou.
Procure nos alojamentos e na estufa da base marciana ou na biosfera. Sem foguete, leia no terminal.
Se for até lá, plante antes de colher. A carta pede.""",
          "DOC:ATL-055|Marte: carta sem envelope", "p18nar_t06|p11st_11|p12_mars_biosphere", "90"),
        N("p18nar_t08", "Fita do último contato", "ATL-061", """
A última conversa entre a Terra e a Lua, contada por quem estava no microfone.
Procure na torre do aeroporto, no centro de lançamento e no cofre do abrigo lunar.
A palavra da Atlas é a menor das sete. Não a deixe de fora da frase.""",
          "DOC:ATL-061|Fita do último contato", "p18nar_t05|p18nar_t06|p18nar_t07|p18nar_t99", "80", hide_until_deps_complete=True),
        N("p18nar_t09", "Projeto: abrigo para quem chegar", "Aplicação da investigação", """
Deixe na Lua uma sala fechada, com duas portas, distribuidor de oxigênio, comida e um livro com instruções.
Marque o lugar com luz e registre uma Waystone. Uma nave em pane precisa ver o abrigo de longe.
Assine o livro. Alguém pode ler isso daqui a muito tempo.""",
          "?Montei e abasteci um abrigo de emergência fora da Terra.", "p18nar_t06", "120;T:suprimentos_espaco;C:suprimentos_espaco"),
    ]
    return tree_chapter("legado_atlas", "O Legado · Atlas", "Torres, gravadores e gente longe de casa",
                        "minecraft:spyglass", nodes, links=["sp_infra", "p17f_00"])


def _helios() -> dict:
    nodes = [
        N("p18nar_h00", "Contas de energia", "Investigação Helios", """
A Helios abastecia tudo. Seus engenheiros deixaram procedimentos bons e uma dúvida sem resposta.
Entre pela usina, pela barragem ou por qualquer documento de sala de controle.
Os reatores abandonados estão incompletos e sem combustível. Mesmo assim, leia antes de remontar.""",
          "?Escolhi por onde começar a investigação Helios.", rewards="30"),
        N("p18nar_h99", "Arquivo da subestação", "Outra entrada · Helios", """
Sem usina ou rio no caminho, abra no computador: HEL-011, HEL-017, HEL-026, HEL-033, HEL-044 e HEL-061.
Anote os números enquanto lê. A graça desta investigação é comparar medidas de gente que não se conhecia.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_h00", "40"),
        N("p18nar_h01", "Procedimento de partida", "HEL-011", """
Um roteiro de partida que serve para o seu reator de fissão do Mekanism: queima baixa, água sobrando e SCRAM testado.
Está em salas de controle de usinas, subestações e barragens. Pode ser copiado.
O rejeito é o detalhe que mais derruba reator. Planeje os barris antes do primeiro combustível.""",
          "DOC:HEL-011|Procedimento de partida", "p18nar_h00", "50"),
        N("p18nar_h02", "Medir antes de tocar", "Segurança radiológica", """
Leve um contador Geiger e um dosímetro às ruínas nucleares e, principalmente, à sua usina.
O Geiger mede o lugar. O dosímetro mede quanto você já recebeu. Com traje completo, a dose cai muito.
A usina abandonada é cenário: não vaza. A sua pode vazar.""",
          "mekanism:geiger_counter;mekanism:dosimeter", "p18nar_h01|p12_abandoned_nuclear_plant", "60"),
        N("p18nar_h03", "Memorando 17", "HEL-017", """
Um engenheiro refez a conta oito vezes e ainda assim achou energia demais.
Procure na administração da usina, no centro de dados e no despacho do complexo subterrâneo.
A refinaria da Industries registrou a mesma estranheza. Duas medidas independentes valem mais que uma.""",
          "DOC:HEL-017|Memorando 17", "p18nar_h01|p18nar_i03|p16sr_02", "70"),
        N("p18nar_h04", "Turno da noite", "HEL-026", """
O operador da barragem viu uma turbina girar sem água. E ouviu alguma coisa.
A barragem fica em rios. A pista também aparece no complexo de pesquisa de superfície.
Guarde a palavra que os visitantes usaram. O fundo do mar tem a outra metade.""",
          "DOC:HEL-026|Barragem: turno da noite", "p18nar_h01|p12_hydroelectric_dam", "60"),
        N("p18nar_h05", "Conversor D", "HEL-033", """
A ficha técnica de uma máquina que funcionava bem demais, com uma nota de rodapé que ninguém quis ler.
Está no núcleo da usina, na sala de energia do complexo subterrâneo e no observatório de Mercúrio.
O aviso vale para o Draconic Reactor: o campo de contenção consome energia. Sem ele, não há segunda chance.""",
          "DOC:HEL-033|Conversor D: ficha técnica", "p18nar_h03|p18nar_i04", "80"),
        N("p18nar_h06", "Duas contas, um número", "Compare os registros", """
Ponha lado a lado o relatório da refinaria, o memorando 17 e a medição da base abissal.
Repare nas datas e em qual número sobe quando o outro desce. As três equipes nunca se falaram.
No terminal, a telemetria histórica mostra os mesmos valores em tabela. Ela avisa que é simulação.""",
          "?Comparei os registros de duas organizações.", "p18nar_h03|p18nar_h04", "60"),
        N("p18nar_h07", "Ordem de desligamento", "HEL-044", """
Um reator por dia, do mais novo para o mais velho. A ordem foi assinada por quem tinha sido afastado.
Está na administração e na oficina da usina, na subestação da cidade e na barragem.
Use a mesma lógica em casa: antes de sair por muito tempo, pare primeiro o que não para sozinho.""",
          "DOC:HEL-044|Ordem de desligamento", "p18nar_h05|p18nar_h06|p18nar_h99", "80", hide_until_deps_complete=True),
        N("p18nar_h08", "Etiqueta do último disjuntor", "HEL-061", """
Uma etiqueta amarrada na última alavanca, com a palavra da Helios.
Procure em salas de controle da usina e da barragem, nas turbinas do complexo subterrâneo e no cofre da cidade.
A etiqueta aponta para a organização seguinte.""",
          "DOC:HEL-061|Etiqueta do último disjuntor", "p18nar_h07|p18nar_h99", "80", hide_until_deps_complete=True),
        N("p18nar_h09", "Projeto: desligar com segurança", "Aplicação da investigação", """
Instale na sua usina um corte geral que uma pessoa cansada consiga usar: uma alavanca, um lugar, um aviso ao lado.
No Mekanism, o adaptador lógico recebe o sinal. Em Extreme Reactors, a porta de redstone faz o papel.
Teste com carga e confira se a base continua de pé com a reserva.""",
          "minecraft:lever;?Testei o corte geral da minha usina com a reserva ligada.", "p18nar_h01 p18nar_h02", "100;T:pecas_engenharia"),
    ]
    return tree_chapter("legado_helios", "O Legado · Helios", "Usinas, barragens e uma conta que não fecha",
                        "minecraft:redstone_lamp", nodes, links=["en_ie_dynamo", "p11mn_00"])


def _nexus() -> dict:
    nodes = [
        N("p18nar_n00", "Quem guardou tudo", "Investigação Nexus", """
A Nexus ligou todas as instalações em uma rede. A rede caiu, mas cada terminal ficou com a sua cópia.
Esta investigação pode ser feita quase toda na base, com um computador do CC: Tweaked.
Para o original, vá ao centro de dados, em planícies, savanas e desertos.""",
          "?Escolhi por onde começar a investigação Nexus.", rewards="30"),
        N("p18nar_n99", "Tudo sem sair da base", "Outra entrada · Nexus", """
Os documentos da Nexus abrem pelo código: NEX-007, NEX-016, NEX-024, NEX-032, NEX-045 e NEX-061.
O programa lembra quais códigos aquele computador já abriu e mostra a contagem por organização.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_n00", "40"),
        N("p18nar_n01", "Guia do técnico", "NEX-007", """
Um resumo de rede sem fio que continua correto: quanto mais alto o modem, maior o alcance.
Está em escritórios, escolas, salas de rádio e no centro de dados. Pode ser copiado.
O guia cita o comando legado. Digite em qualquer computador.""",
          "DOC:NEX-007|Rede: guia do técnico", "p18nar_n00", "50"),
        N("p18nar_n02", "Dar nome às máquinas", "Primeiro passo da rede", """
No terminal, digite label set arquivo. O nome aparece no item e o computador guarda os arquivos quando é retirado.
Sem nome e sem energia não há problema: o CC não gasta FE. Sem nome, porém, você confunde um computador com outro.
Dois computadores com modem já conversam por rednet. Abra o modem com rednet.open e o lado dele.""",
          "computercraft:wireless_modem_normal*2;?Dei nome a um computador com label set.", "p18nar_n01", "60"),
        N("p18nar_n03", "Pedido de compra", "NEX-016", """
A criadora de ARCA explica o que o sistema faz. Decepciona quem esperava uma máquina pensante.
Procure no centro de dados, em escritórios e na administração da cidade.
O requisito extra no meio do texto é a parte que importa.""",
          "DOC:NEX-016|ARCA: pedido de compra", "p18nar_n01|p12_abandoned_data_center|p16sr_05", "60"),
        N("p18nar_n04", "Previsão 24", "NEX-024", """
Uma saída automática de estoque com um item que ninguém vende.
Está no centro de dados, no cofre da cidade, no arquivo do complexo subterrâneo e no relé orbital.
A fonte do dado é uma base submarina. A Abyssal tem o outro lado desta linha.""",
          "DOC:NEX-024|Previsão 24", "p18nar_n03|p18nar_b03", "80"),
        N("p18nar_n05", "Últimos dias em números", "Terminal: legado telemetria", """
A primeira tela é simulação narrativa: catorze dias de usinas, estoques e um som. Não mede nada do seu mundo.
A segunda é real: número do computador, hora do mundo, espaço livre e periféricos ligados.
Compare a queda das usinas com a ordem de desligamento da Helios.""",
          "?Li a telemetria histórica e os dados reais do computador.", "p18nar_n03|p18nar_a03", "60"),
        N("p18nar_n06", "Terminais da colônia", "NEX-032", """
Uma instrução de campo pede que nenhuma unidade dependa da central. É por isso que o comando ainda funciona.
Está na colônia lunar, em Marte, no centro de dados e no complexo de pesquisa.
A última linha fala de uma frase. Ainda não é a hora dela.""",
          "DOC:NEX-032|Terminais da colônia", "p18nar_n04|p18nar_n05", "60"),
        N("p18nar_n07", "Teste de sincronia", "NEX-045", """
O papel que dá a ordem das sete casas. Sem ele, a frase vira um quebra-cabeça de tentativa e erro.
Procure no centro de dados, no despacho e no arquivo do complexo subterrâneo.
Anote a ordem na sala de arquivo, ao lado das palavras.""",
          "DOC:NEX-045|Teste de sincronia", "p18nar_n04|p18nar_n06|p18nar_n99", "80", hide_until_deps_complete=True),
        N("p18nar_n08", "Comentário no código", "NEX-061", """
Três linhas de comentário e a palavra da Nexus. Quem programa reconhece o tom.
Está no centro de dados, em escritórios, no despacho subterrâneo e na administração da cidade.
A palavra seguinte está longe de qualquer fio.""",
          "DOC:NEX-061|Comentário no código", "p18nar_n07|p18nar_n99", "80", hide_until_deps_complete=True),
        N("p18nar_n09", "Projeto: painel de recados", "Aplicação da investigação", """
Ligue um monitor a um computador e mostre recados da equipe. Os comandos são peripheral.find("monitor") e monitor.write.
Salve o programa como startup.lua para ele abrir sozinho depois de reiniciar.
Quem jogar depois de você agradece uma lista do que está ligado e de como desligar.""",
          "computercraft:monitor_normal*4;?Meu painel mostra um recado depois de reiniciar.", "p18nar_n02", "90;computercraft:disk*2"),
    ]
    return tree_chapter("legado_nexus", "O Legado · Nexus", "Terminais, previsões e a ordem das casas",
                        "computercraft:computer_normal", nodes, links=["log_cc", "p17s_02"])


def _deep_and_old() -> dict:
    nodes = [
        N("p18nar_b00", "Fundo do mar", "Investigação Abyssal", """
A Abyssal media o oceano e levou o trabalho até o último dia. As bases ficam em oceano profundo.
Comece pelo porto ou pelo farol, que não exigem mergulho. Muitas cópias subiram com os navios.
Para descer, veja o capítulo de submarinos: a pressão e o ar decidem quanto tempo você tem.""",
          "?Escolhi por onde começar a investigação Abyssal.", rewards="30"),
        N("p18nar_b99", "Cópias secas", "Outra entrada · Abyssal", """
Sem equipamento de mergulho, leia no computador: ABY-008, ABY-015, ABY-022, ABY-029, ABY-034 e ABY-061.
Para ouvir o submarino, use legado caixapreta ABY-034. O número que falta no fim aparece em GEN-047.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_b00", "40"),
        N("p18nar_b01", "Manual do mergulhador", "ABY-008", """
Como descer, subir e voltar, em meia página. A válvula de lastro precisa tocar o mar para funcionar.
Está no porto, no farol, na plataforma de petróleo e na base abissal. Pode ser copiado.
Oxigênio de mergulho e oxigênio de foguete não se misturam. Leve o equipamento certo.""",
          "DOC:ABY-008|Manual do mergulhador", "p18nar_b00", "50"),
        N("p18nar_b02", "Motor parado", "ABY-015", """
O capitão mandou desligar o motor para ouvir melhor. Anotou o que ouviu e a data da volta.
Procure em navios naufragados, no porto e no farol. Um naufrágio raso já resolve.
O turno da noite da barragem descreve algo parecido, longe do mar.""",
          "DOC:ABY-015|Diário de bordo, navio 2", "p18nar_b01|p11st_05|p12_research_vessel_wreck|p12_cargo_shipwreck", "60"),
        N("p18nar_b03", "Medições de ABYSS-03", "ABY-022", """
A oceanógrafa deu nome ao fenômeno e descobriu com o que ele combina. Pediu um dia de silêncio e não ganhou.
Está no sonar e no arquivo da base abissal, em arquivos submersos e no submarino acidentado.
A direção que ela anotou leva ao templo da próxima investigação.""",
          "DOC:ABY-022|ABYSS-03: medições", "p18nar_b02|oc_asc_station|p11st_07|p18nar_g05", "80"),
        N("p18nar_b04", "Submarino 7", "ABY-034", """
A tripulação recebeu ordem de voltar e respondeu com um pedido. O casco encalhado tem explicação.
Está no próprio submarino, nas arcas de resgate da base e no navio de pesquisa.
O terminal guarda o gravador: legado caixapreta ABY-034.""",
          "DOC:ABY-034|Submarino 7: último registro", "p18nar_b03|p12_crashed_submarine", "80"),
        N("p18nar_b05", "Placa do medidor", "ABY-061", """
Uma placa fixada no aparelho, com a palavra da Abyssal e uma frase de alívio.
Procure no sonar da base, no submarino, em arquivos submersos e no farol.
A placa aponta para quem cuidou dos animais.""",
          "DOC:ABY-061|Placa do medidor", "p18nar_b03|p18nar_b04|p18nar_b99", "80", hide_until_deps_complete=True),
        N("p18nar_b06", "Projeto: posto de escuta", "Aplicação da investigação", """
Monte uma sala de observação no fundo, com vidro, luz fraca e um sonar do Deep Seas.
O sonar pode ficar no piso, no teto ou na parede. Junto de um Onboard Computer, ele abre páginas novas.
Uma entrada com duas portas evita alagar a sala inteira a cada visita.""",
          "?Construí um posto submerso seco, com luz e um ponto de observação.", "p18nar_b01", "100;T:pacote_decoracao"),
        N("p18nar_e00", "Selos e canções", "Investigação Aether", """
O Aether Institute estudava magia, dimensões e os que vieram antes. Escrevia pouco e perguntava muito.
A entrada mais fácil é a vila medieval, em florestas e taigas. A outra é o distrito submerso.
Nenhuma escola de magia é obrigatória aqui. Qualquer uma ajuda a entender as cartas.""",
          "?Escolhi por onde começar a investigação Aether.", rewards="30"),
        N("p18nar_e99", "Textos copiados à mão", "Outra entrada · Aether", """
O instituto não gostava de fios, mas deixou cópias: AET-003, AET-010, AET-018, AET-026, AET-037 e AET-061.
No computador os desenhos dos selos não aparecem, só a tradução. Para ver o lugar, a vila medieval é a visita mais curta.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_e00", "40"),
        N("p18nar_e01", "Cartilha de ritos simples", "AET-003", """
Regras de ritual para iniciantes. A última frase de cada parágrafo vale mais do que a primeira.
Está na vila medieval, em hortas, sótãos e escolas. Pode ser copiada.
Compare a ideia de fechar o que se abre com as contas da Helios.""",
          "DOC:AET-003|Cartilha de ritos simples", "p18nar_e00", "50;T:suprimentos_magia"),
        N("p18nar_e02", "O templo que respondeu", "AET-010", """
O registro mais antigo do instituto conta por que ele existe: um pulso de sonar voltou diferente.
Está nos templos e arquivos submersos, no navio de pesquisa e na vila medieval.
Se for ao distrito, suba: as salas altas guardam ar.""",
          "DOC:AET-010|O templo que respondeu", "p18nar_e01|p12_submerged_atlantis_district|p18nar_b03", "70"),
        N("p18nar_e03", "O jardim das camadas", "AET-026", """
Uma explicação sobre dimensões que cabe em um pano dobrado.
Procure na vila medieval, nos jardins submersos e no laboratório de óptica. O texto propõe um passeio.
Se já foi à Floresta do Crepúsculo ou ao Aether, você fez a parte prática.""",
          "DOC:AET-026|O jardim das camadas", "p18nar_e01|bs_twilight|bs_aether", "70"),
        N("p18nar_e04", "Tradução dos selos", "AET-018", """
O tradutor corrigiu um erro de décadas: a figura não é o que todos diziam.
Está nos templos e santuários submersos, na vila medieval e em arquivos de pesquisa.
Leia duas vezes o trecho das mãos. Ele volta em outro lugar, muito longe daqui.""",
          "DOC:AET-018|Tradução dos selos, parte 1", "p18nar_e02|p18nar_e03|p12_medieval_hamlet", "80"),
        N("p18nar_e05", "Os mesmos selos, outro mundo", "AET-037", """
A expedição conjunta com a Atlas chegou a um santuário em uma lua de gelo e reconheceu o desenho.
O original está nas luas externas. Há cópias no centro de lançamento e na vila medieval.
Não precisa viajar até lá para seguir a história. A viagem é só para quem quer ver.""",
          "DOC:AET-037|Santuário externo", "p18nar_e04|p12_outer_planets_sanctuary", "80"),
        N("p18nar_e06", "Folha dobrada em quatro", "AET-061", """
A última folha do tradutor, com a palavra que fecha a frase e o comando do terminal.
Procure na vila medieval, em templos submersos e no santuário externo.
Com as sete palavras na ordem certa, siga para o capítulo da convergência.""",
          "DOC:AET-061|Folha dobrada em quatro", "p18nar_e04|p18nar_e05|p18nar_e99", "80", hide_until_deps_complete=True),
        N("p18nar_e07", "Projeto: círculo de estudo", "Aplicação da investigação", """
Reserve um espaço ao ar livre para rituais, com piso marcado e distância das máquinas.
Occultism pede giz e espaço em volta da tigela. Ars Nouveau pede pedestais livres ao redor do aparato.
Uma estante com os livros de cada escola deixa claro o que cada círculo faz.""",
          "minecraft:bookshelf*4;?Montei um círculo de rituais separado das máquinas.", "p18nar_e01", "90;C:suprimentos_magia"),
    ]
    return tree_chapter("legado_abismo_e_selos", "O Legado · Abyssal e Aether", "Um som no fundo do mar e desenhos muito antigos",
                        "minecraft:heart_of_the_sea", nodes, links=["sea_diving_gear", "mg_occultism"])


def _convergence() -> dict:
    fragments = ("p18nar_i05", "p18nar_h08", "p18nar_b05", "p18nar_g09", "p18nar_t08", "p18nar_n08", "p18nar_e06")
    nodes = [
        N("p18nar_d00", "Uma mesa, sete casas", "Investigação Directorate", """
A Directorate coordenava as sete organizações e quase não aparece nos papéis delas.
Pode começar aqui ou deixar para o fim. As cartas fazem mais sentido depois de duas ou três investigações.
Complexo subterrâneo, centro de dados e prédios públicos são os melhores lugares.""",
          "?Escolhi por onde começar a investigação Directorate.", rewards="30"),
        N("p18nar_d99", "Papéis da coordenação", "Outra entrada · Directorate", """
As cartas também abrem pelo código: ASC-001, ASC-013, ASC-020, ASC-027, ASC-034 e ASC-040.
Falta uma carta nessa lista. Ela não tem código, e o terminal só a mostra a quem trouxer a frase.""",
          "?Li no terminal os documentos desta investigação.", "p18nar_d00", "40"),
        N("p18nar_d01", "Carta de abertura", "ASC-001", """
A diretora abre o projeto com um objetivo fácil de repetir e um pedido difícil de cumprir.
Está no complexo subterrâneo, no centro de dados, na administração da cidade e em arquivos de pesquisa. Pode ser copiada.
Compare o objetivo desta carta com o do comunicado, nove anos depois.""",
          "DOC:ASC-001|Carta de abertura", "p18nar_d00", "50"),
        N("p18nar_d02", "Incidente 3", "ASC-013", """
Um resumo de nove linhas sobre um teste no End que deixou marca.
Está nas salas de segurança e arquivo do complexo subterrâneo, no centro de dados e no cofre da cidade.
Se pretende enfrentar o Chaos Guardian do Draconic Evolution, leia antes o que dizem dos cristais.""",
          "DOC:ASC-013|Incidente 3: resumo", "p18nar_d01|p11st_02", "80"),
        N("p18nar_d03", "Reunião sem ata", "ASC-020", """
A ata de uma reunião que não teve ata. Quatro pessoas de outras investigações aparecem na mesma sala.
Procure no complexo subterrâneo, no centro de dados e na administração da cidade.
Quem você já leu até aqui? Volte aos códigos delas.""",
          "DOC:ASC-020|Ata da reunião sem ata", "p18nar_d02|p18nar_n04|p18nar_h05|p18nar_d99", "80", hide_until_deps_complete=True),
        N("p18nar_d04", "Comunicado geral", "ASC-027", """
O papel mais comum das cidades: estava em toda parede. Mesmo assim, poucos o guardaram.
Está em praças, casas, hospitais, estações de metrô e bilheterias. É a pista mais fácil da Directorate.
Depois de ler, olhe de novo para uma casa abandonada. Repare no que ficou arrumado.""",
          "DOC:ASC-027|Comunicado geral", "p18nar_d00|p12_abandoned_modern_city|p12_residential_suburb", "60"),
        N("p18nar_d05", "O oitavo traço", "ASC-034", """
Sete assinaturas conhecidas e um traço que ninguém explica.
Está no arquivo e na segurança do complexo subterrâneo e no centro de dados. O abrigo lunar guarda outra cópia.
Os nomes são de pessoas que você já leu, se passou pelas outras investigações.""",
          "DOC:ASC-034|Lista das oito assinaturas", "p18nar_d03|p18nar_d04|p18nar_d99", "80", hide_until_deps_complete=True),
        N("p18nar_d06", "Para quem abrir a porta", "ASC-040", """
Uma carta sem destinatário conhecido. Talvez seja você.
Está no arquivo subterrâneo, no centro de dados, no cofre e no terraço da cidade.
Ela explica onde está o texto que falta e o que você precisa para abri-lo.""",
          "DOC:ASC-040|Para quem abrir a porta", "p18nar_d04|p18nar_d05|p18nar_d99", "80", hide_until_deps_complete=True),
        N("p18nar_d07", "Sete palavras", "Junte os fragmentos", """
Reúna a palavra de cada organização. Os documentos 061 estão nas investigações, e todos abrem no terminal pelo código.
Faltou uma? O programa diz quantas palavras estão no lugar certo. Dá para seguir com o que você tem.
A ordem é a das fundações, no documento NEX-045. Não precisa de acento.""",
          "?Anotei as palavras que encontrei e a ordem das casas.", "|".join(fragments + ("p18nar_d06", "p18nar_a03")), "100"),
        N("p18nar_d08", "A frase", "Terminal: legado convergencia", """
Digite legado convergencia e escreva a frase. Se estiver certa, o terminal abre um texto que não existe em papel.
Leia com calma. É a única parte da história que só o terminal guarda.
Em equipe, leiam juntos: cada um pode trazer as palavras das investigações que fez.""",
          "?Abri a carta sem número com a frase das sete casas.", "p18nar_d07", "150", shape="gear", size=1.5,
          hide_until_deps_complete=True),
        N("p18nar_d09", "O que ficou em aberto", "Sem resposta certa", """
A carta resolve o principal e deixa perguntas. De quem é o oitavo traço? Quem desenhou os primeiros selos?
Escreva a sua versão em um livro e assine. A sala de arquivo tem espaço para mais um.
Nenhum documento confirma ou nega as teorias. O silêncio é de propósito.""",
          "minecraft:writable_book;?Escrevi a minha versão e guardei no arquivo.", "p18nar_d08", "60", hide_until_deps_complete=True),
        N("p18nar_d10", "Câmara da Convergência", "Sete púlpitos e um núcleo", """
O plano ascension_convergence_chamber está na pasta schematics. Abra na Schematic Table e confira a área livre.
Ponha um fragmento em cada púlpito, na ordem das casas. No centro, escolha o que representa a sua civilização.
É uma construção, não uma máquina: nada acontece no mundo ao terminar.""",
          "minecraft:lectern*7;?Construí a câmara e pus um livro em cada púlpito.", "p18nar_d08", "200;T:pacote_decoracao;C:pacote_decoracao",
          hide_until_deps_complete=True),
        N("p18nar_d11", "Uma luz deste lado", "Final complementar", """
Termine a câmara com o Núcleo da Ascensão no centro, em moldura ou vitrine. Ele não é gasto.
Se ainda não chegou à Era X, volte depois. A história já está completa sem ele.
Convide quem jogou com você. Foi para isso que arrumaram a casa.""",
          "?Expus o Núcleo da Ascensão no centro da câmara.", "p18nar_d10 era_10", "250", shape="gear", size=1.5,
          hide_until_deps_complete=True),
        N("p18nar_d12", "Quem vier depois", "O seu próprio documento", """
Deixe um livro para o próximo morador: como ligar a energia, onde fica a comida e o que nunca se deve abrir.
Use o mesmo formato das organizações: código, data, autor e uma informação que ajude de verdade.
Em servidor, ponha o livro em um atril na entrada da base.""",
          "minecraft:written_book;?Deixei um documento meu em um lugar público.", "p18nar_d06|p18nar_d08", "80"),
    ]
    return tree_chapter("legado_convergencia", "O Legado · Directorate e Convergência", "Onde as pistas se encontram",
                        "minecraft:amethyst_shard", nodes)


def build() -> list[dict]:
    return [_archive(), _genesis(), _atlas(), _helios(), _nexus(), _deep_and_old(), _convergence()]
