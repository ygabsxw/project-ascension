"""Fase 18: documentos da campanha "O legado perdido".

Fonte única dos livros encontrados no mundo, dos textos do terminal Lua e das cópias de pistas iniciais.
Cada livro leva custom_data { ascension_doc: "ID" }, conferido pelas tarefas DOC:ID.

Rode ``python3 tools/questbook_data/p18_documents.py`` depois de mudar um texto. Ele regrava:
- pack/kubejs/data/computercraft/lua/rom/modules/main/legado/dados.lua
- pack/kubejs/data/ascension/recipe/p18_doc_*.json
"""
from __future__ import annotations

import json
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
LUA_DATA = ROOT / "pack/kubejs/data/computercraft/lua/rom/modules/main/legado/dados.lua"
RECIPES = ROOT / "pack/kubejs/data/ascension/recipe"

ORGS = {
    "IND": "Ascension Industries",
    "HEL": "Helios Energy",
    "ABY": "Abyssal Research",
    "GEN": "Genesis Corporation",
    "ATL": "Atlas Aerospace",
    "NEX": "Nexus Technologies",
    "AET": "Aether Institute",
    "ASC": "Ascension Directorate",
}

# Palavra de cada organização, na ordem de fundação (LORE.md, seção 7).
FRAGMENTS = {"IND": "NINGUEM", "HEL": "CAIU", "ABY": "TODOS", "GEN": "SEGURAM", "ATL": "A", "NEX": "MESMA", "AET": "LINHA"}

# Uma pista inicial por organização: também pode ser copiada no cortador de pedra a partir de livro e pena.
ENTRY_DOCS = ("IND-004", "HEL-011", "ABY-008", "GEN-012", "ATL-019", "NEX-007", "AET-003", "ASC-001")

DOCS: dict[str, dict] = {}


def D(doc_id: str, title: str, author: str, date: str, pages: str, tables: str) -> None:
    """``pages`` separa páginas por linha em branco; ``tables`` lista tabelas de loot sem "chests/"."""
    DOCS[doc_id] = {
        "id": doc_id, "org": doc_id[:3], "title": title, "author": author, "date": date,
        "pages": [" ".join(p.split()).replace(" [0", "\n[0") for p in pages.strip().split("\n\n")],
        "tables": tables.split(),
    }


# --------------------------------------------------------------------------- Ascension Industries
D("IND-004", "Aviso aos turnos", "Caio Brandt", "Dia 188, Ano 61", """
Todas as máquinas devem ser esvaziadas antes do fim do turno. Sem material dentro, sem carga, sem combustível. Quem abrir isto depois não pode se machucar.

Não levem as peças. Deixem tudo no lugar e as portas destrancadas. As plantas das linhas ficam no arquivo do complexo subterrâneo.

Para achar o complexo: na Explorer's Compass, procure por industrial_bunker. Ele fica sob planícies e savanas.
""", "p12_auto_factory p12_industrial_village structure_field_lab field_archive p12_city_admin rail_freight")
D("IND-009", "Rota de carga 9", "Setor de Trens", "Dia 40, Ano 60", """
Refinaria, depósito ferroviário, porto. Três composições por dia. O sinal fica entre os trechos, nunca dentro da estação, senão a fila trava a entrada.

Desde ontem a carga 9 leva caixas de Helios sem nota. Peso de metal, frio ao toque. O destino é o centro de lançamento, não a usina.
""", "rail_freight rail_driver structure_rail_depot port_manifest p12_metro_staff")
D("IND-023", "Relatório da refinaria", "Operação da Torre 2", "Dia 95, Ano 61", """
Rendimento da torre acima do teto pela quarta semana. Revisamos medidores, válvulas e tanques. Está tudo certo. A torre rende mais do que recebe calor para render.

Anotei e mandei para a sede. Responderam: não registrar outra vez.

Lembrete ao turno: se uma saída enche, a torre inteira para. Mantenham espaço livre no tanque de cada produto, inclusive no do gás.
""", "p12_refinery_control p12_oil_refinery p12_refinery_lab rig_control structure_ocean_platform")
D("IND-038", "Mina profunda, frente 7", "Chefe de Frente", "Dia 12, Ano 49", """
O veio roxo aparece sem rocha em volta, como se tivesse sido posto ali. As brocas param a um palmo dele. Não é dureza. Elas perdem força.

Helios comprou tudo. Pagam dez vezes o preço do ouro e pedem segredo.

Para outra frente como esta, procure deep_mining_shaft em serras e picos rochosos.
""", "p12_deep_mine p12_mine_office p12_mine_workshop structure_industrial_bunker")
D("IND-061", "Bilhete no quadro de luz", "C. B.", "Dia 199, Ano 61", """
Esvaziei a última linha eu mesmo. Trinta anos ouvindo este galpão e nunca tinha ouvido o silêncio dele.

Pediram a cada casa uma palavra. A nossa é a primeira, porque fomos os primeiros.

NINGUEM

Quem juntar as sete, siga a ordem em que nascemos. O terminal aceita a frase sem acento.
""", "bunker_archive bunker_power p12_auto_office p12_mine_core p12_industrial_village")

# --------------------------------------------------------------------------- Helios Energy
D("HEL-011", "Procedimento de partida", "Segurança da Usina", "Dia 3, Ano 58", """
Comece com queima mínima. Suba devagar e só com resfriamento sobrando. O SCRAM automático fica no adaptador lógico, ligado a um sinal de redstone. Teste antes de carregar combustível.

Tanque de rejeito cheio derruba o reator tão rápido quanto falta de água. Barris de rejeito reduzem o volume com o tempo.

Cópia da sala de controle: usina, abandoned_nuclear_plant, em planícies, savanas e desertos.
""", "p12_nuclear_control p12_nuclear_scenic p12_city_substation p12_hydro_control bunker_turbines")
D("HEL-017", "Memorando 17", "Tomás Arruda", "Dia 77, Ano 59", """
Refiz a conta oito vezes. O reator entrega 3% além do que o combustível contém. O conversor novo entrega 40%.

Não existe energia sobrando. Se ela aparece aqui, falta em outro lugar. Peço que alguém procure esse lugar antes de ligarmos o próximo.

Resposta da chefia, à mão: "Bom trabalho. Não circule."
""", "p12_nuclear_admin p12_nuclear_control p12_nuclear_core p12_data_center bunker_dispatch")
D("HEL-026", "Barragem: turno da noite", "Operador 3", "Dia 142, Ano 60", """
Turbina 2 girou sozinha por quatro minutos com a comporta fechada. O gerador registrou carga. Desliguei e desci para olhar. Água parada, eixo quente.

O pessoal do Aether esteve aqui e só fez uma pergunta: se alguém ouviu um som grave. Ouvi. Achei que era o eixo.

A barragem aparece na bússola como hydroelectric_dam, sempre em rios.
""", "p12_hydro_dam p12_hydro_control p12_hydro_core structure_field_lab")
D("HEL-033", "Conversor D: ficha técnica", "Laboratório de Fusão", "Dia 210, Ano 59", """
Núcleo dracônico em gaiola de contenção. A contenção gasta energia para existir. Se o campo cai abaixo do mínimo, não há desligamento: desligue antes.

Arruda insiste que o cristal não gera nada, só deixa passar. A frase entrou na ficha como nota de rodapé.

Nunca opere sozinho e nunca perto de moradia.
""", "p12_nuclear_core p12_nuclear_hazmat bunker_power structure_industrial_bunker p12_mercury_obs")
D("HEL-044", "Ordem de desligamento", "Tomás Arruda", "Dia 192, Ano 61", """
Os reatores param do mais novo para o mais velho. Fusão, conversores, fissão, barragem. Um por dia. O carvão fica por último, porque é honesto.

Esvaziem o combustível e guardem separado da carcaça. Quem quiser religar terá de montar de novo, com calma, lendo o manual.

Voltei ao trabalho por isto. Não por eles terem razão, mas por terem perguntado.
""", "p12_nuclear_admin p12_nuclear_workshop p12_city_substation p12_hydro_core bunker_cooling")
D("HEL-061", "Etiqueta do último disjuntor", "T. A.", "Dia 199, Ano 61", """
A segunda casa entrega a segunda palavra. Escolhi a que mais nos acusaram de ter feito.

CAIU

A anterior está com a Industries, no complexo subterrâneo. A seguinte está com quem trabalha embaixo d'água.
""", "p12_nuclear_control p12_nuclear_scenic p12_hydro_control bunker_turbines p12_city_vault")

# --------------------------------------------------------------------------- Abyssal Research
D("ABY-008", "Manual do mergulhador", "Escola de Mergulho", "Dia 60, Ano 55", """
A válvula de lastro tem de tocar o mar. Bomba puxando dela enche os tanques e o submarino desce. Bomba invertida esvazia e ele sobe. Volte com metade do ar.

Oxigênio de mergulho não serve no espaço e o de foguete não serve aqui. São equipamentos diferentes.

As bases ficam em oceano profundo. Na bússola: abyssal_research_station. Comece pelo porto, abandoned_port, que é mais fácil.
""", "port_fisher port_captain structure_abyssal_station p12_lighthouse_drydock rig_diving abyss_diving")
D("ABY-015", "Diário de bordo, navio 2", "Capitão Teles", "Dia 88, Ano 59", """
Paramos o motor para ouvir. Ela tinha razão. É um som só, contínuo, e vem de baixo em qualquer lugar onde se pare.

A Dra. Quental anotou a altura do som e pediu que voltássemos em um mês, ao mesmo ponto. Voltamos. Estava mais grave.

Destino seguinte: ABYSS-03.
""", "p12_research_vessel p12_cargo_shipwreck port_captain p12_lighthouse_drydock")
D("ABY-022", "ABYSS-03: medições", "Nadia Quental", "Dia 131, Ano 59", """
Chamo de Nota. Não é animal, nem placa, nem máquina: medi com tudo desligado. Ela baixa junto com a potência total das usinas de Helios. Um dia de atraso, sempre.

Pedi a Helios um único dia sem gerar. Negado.

O sonar mostra o templo três quilômetros a oeste vibrando na mesma altura. Pedi ajuda ao Aether Institute.
""", "abyss_sonar abyss_archive p12_atlantis_archive p12_crashed_submarine")
D("ABY-029", "Transferência GEN/ABY", "Almoxarifado ABYSS-03", "Dia 20, Ano 60", """
Recebido de Genesis: doze amostras seladas, setor aquático. Motivo declarado: ruído baixo no fundo do mar ajuda a incubação.

Motivo real, segundo Nadia: os animais dormem quando a Nota toca. As pessoas, não.

As cópias dos ensaios estão na lagoa, genesis_aquatic_lagoon, em praias e pântanos.
""", "abyss_biology abyss_archive p12_genesis_lagoon structure_abyssal_station")
D("ABY-034", "Submarino 7: último registro", "Tripulação S-7", "Dia 197, Ano 61", """
A ordem era voltar no dia 190. Pedimos mais uma semana para manter o aparelho no fundo. Se ele parar, ninguém vai saber a hora certa.

O casco está bem. Encalhamos de propósito, ao lado da estação, para o cabo não arrebentar.

Quem entrar: o ar da câmara dura mais com a escotilha interna fechada.
""", "p12_crashed_submarine abyss_salvage abyss_engineering p12_research_vessel")
D("ABY-061", "Placa do medidor", "N. Q.", "Dia 199, Ano 61", """
A Nota parou de descer hoje. Pela primeira vez em dois anos, ficou parada. Chorei em cima do gráfico.

Nossa palavra é a terceira.

TODOS

A quarta está com quem cuidou dos animais.
""", "abyss_sonar structure_abyssal_station p12_crashed_submarine p12_atlantis_archive p12_lighthouse_drydock")

# --------------------------------------------------------------------------- Genesis Corporation
D("GEN-012", "Guia do visitante", "Genesis Corporation", "Ano 57", """
Bem-vindo! Antes de entrar: o vidro é duplo, o alimentador é automático e o animal ouve melhor do que você.

Da rocha ao ovo: limpar o fóssil, extrair, sequenciar, sintetizar, incubar. O laboratório aberto fica no centro de visitantes.

Perdeu o ônibus? Procure genesis_visitor_center na bússola, em selvas, savanas e manguezais.
""", "p12_genesis_visitor park_entry p12_city_school p12_mall_cache structure_genesis_paddock port_customs")
D("GEN-019", "Caderno de campo, vala 4", "Rosa Pimenta", "Dia 33, Ano 56", """
O âmbar melhor está na camada clara, junto da argila. Escove antes de lavar. Guarde as peças quebradas para o triturador de fósseis.

Achamos ossos de três animais juntos, sem sinal de luta. Deitados na mesma direção, a cabeça virada para o mar.

Outra vala boa: genesis_digsite_lab, em deserto, savana e planície.
""", "dig_records dig_prep structure_genesis_lab dig_neck dig_horn p12_genesis_fossil")
D("GEN-028", "Ficha: recinto dos grandes", "Clínica Veterinária", "Dia 101, Ano 60", """
Doze animais. Apetite normal. Nos dias em que a usina sobe a carga, todos param e olham para o chão. Dura cerca de um minuto.

Alimentador cheio e cerca com folga interna resolvem quase toda fuga. As outras fugas são portas abertas por gente.
""", "park_giants park_vet p12_genesis_vet park_guard structure_genesis_paddock")
D("GEN-047", "Relatório 047", "Elias Monforte", "Dia 18, Ano 60", """
Transferimos as amostras aquáticas para ABYSS-03. No mesmo dia perdemos o contato com a estação de Atlas que fazia o relé. O contato voltou em seis horas. Os relógios de lá estavam onze minutos atrasados.

Meus animais não mudam perto do conversor. As pessoas mudam: o sangue de quem trabalha com ele tem uma marca que não sei ler.

Levei o achado à Directorate. Pediram a lista de quem não tem a marca. Só os animais.
""", "p12_genesis_genetics p12_genesis_ops dig_records p12_genesis_lagoon p12_genesis_quarantine")
D("GEN-053", "Quarentena: motivo", "Guarda do Atol", "Dia 60, Ano 61", """
Ninguém está doente. A quarentena é para manter visitantes longe enquanto treinamos os animais a comer sem alimentador.

O Dr. Monforte disse que um dia os alimentadores vão parar. Não disse quando.

O atol fica em mar quente: genesis_predator_isles.
""", "p12_genesis_quarantine p12_genesis_armory p12_genesis_workshop p12_quarantine_checkpoint")
D("GEN-058", "Chaves dos recintos", "Rosa Pimenta", "Dia 200, Ano 61", """
Abri todos. Um por um, com a chave, do menor para o maior. Se um dia disserem que a contenção falhou, guardem este papel.

Os pequenos correram. Os grandes esperaram, como se eu precisasse mandar.

Se você vai criar os seus: portão largo, água dentro, comida longe da cerca.
""", "park_guard park_radio p12_genesis_aviary p12_genesis_ops structure_genesis_paddock")
D("GEN-061", "Etiqueta de incubadora", "E. M.", "Dia 199, Ano 61", """
A incubadora está limpa e vazia. Pus um bilhete no lugar do ovo.

Nossa palavra é a quarta. Escolhi pensando nas mãos da Rosa no portão.

SEGURAM

A quinta está com quem voa.
""", "p12_genesis_genetics structure_genesis_lab dig_prep p12_genesis_visitor park_vet")

# --------------------------------------------------------------------------- Atlas Aerospace
D("ATL-019", "Lista antes do voo", "Controle de Missão", "Ano 58", """
Combustível, oxigênio, comida, volta. Nesta ordem, em voz alta. Leve o material de outra plataforma no próprio foguete.

Booster sólido não desliga depois de aceso. Ele é peso e pressa, não controle.

Treinamento no centro de lançamento: terrestrial_launch_center, em deserto, savana e planície.
""", "p12_launch_center airport_tower structure_aeronautics_hangar airport_workshop p12_city_school")
D("ATL-027", "Contagem de assentos", "Davi Reis", "Dia 125, Ano 61", """
Contei três vezes. Fora da Terra há 412 pessoas. Naves prontas até o dia 200: 9. Assentos: 171.

Mandei para cima com um pedido: que contem a eles antes de contar a nós.

Resposta: aguardar.
""", "p12_launch_center airport_tower p12_data_center structure_aeronautics_hangar")
D("ATL-035", "Relé: diário de turno", "Estação de Relé", "Dia 18, Ano 60", """
Seis horas sem Terra. Do nosso lado passaram seis horas e onze minutos. Conferi com três relógios.

Não foi pane. A Terra sumiu do rádio e continuou na janela.

A sonda Sputnik mantém a região carregada enquanto estiver lá. Recolha a sua quando não precisar mais.
""", "p17_orbital_comms p17_orbital_comms_vault p12_orbital p12_launch_center lunar_recorder")
D("ATL-042", "Caixa-preta da nave 3", "Gravador de voo", "Dia 171, Ano 61", """
[02:10] Tripulação informada. Silêncio de quatro minutos.
[02:14] Comandante Sobral: "Então a gente pousa e organiza."
[02:15] Copiloto: "Sem protesto?"
[02:15] Sobral: "Protesto sim. Depois do pouso."

A nave caiu? Não. Desceu em pane, com todos vivos. O abrigo fica perto: lunar_emergency_bunker, em qualquer região da Lua.
""", "lunar_recorder lunar_command structure_lunar_probe p17_lunar_bunker_common p12_launch_center")
D("ATL-048", "Abrigo lunar: rotina", "Yara Sobral", "Dia 230, Ano 61", """
Trinta dias de rádio vazio. O distribuidor de oxigênio só segura o ar em sala fechada; duas portas, sempre uma fechada.

Dividimos a comida por dois anos. Marte responde às terças. Vênus parou.

Escrevo para não perder a conta. E porque alguém vai chegar, um dia, e vai querer saber se fomos bem. Fomos.
""", "p17_lunar_bunker_common p17_lunar_bunker_vault p12_lunar_colony lunar_rations mars_comms")
D("ATL-055", "Marte: carta sem envelope", "Colônia Marciana", "Ano 63", """
A horta pegou. Nasceu a primeira criança daqui. Ela não ouve o som que os velhos dizem ouvir.

Quando a estufa ficar pronta, vamos parar de contar os dias da Terra e começar os nossos.

Para quem vier: a biosfera, mars_biosphere, ainda deve ter sementes. Plante antes de colher.
""", "mars_crew mars_seeds structure_mars_outpost mars_comms p12_martian_garden")
D("ATL-061", "Fita do último contato", "Davi Reis", "Dia 200, Ano 61", """
Fiquei no microfone até o fim. A Yara contou uma piada ruim. Foi a última coisa que ouvi dela, e eu ri.

A quinta palavra é a menor de todas. Sem ela a frase não fecha.

A

A sexta está com quem ligou as sete casas.
""", "p12_launch_center airport_tower p17_lunar_bunker_vault lunar_recorder structure_aeronautics_hangar")

# --------------------------------------------------------------------------- Nexus Technologies
D("NEX-007", "Rede: guia do técnico", "Nexus Technologies", "Ano 54", """
Modem sem fio alcança mais quanto mais alto estiver. Quatro computadores com posição conhecida bastam para o GPS local. Dê nome às máquinas antes de precisar delas.

Os terminais públicos respondem ao comando legado. Funcionam em qualquer computador novo.

O arquivo central fica no centro de dados: abandoned_data_center.
""", "p12_data_center p12_auto_office p12_city_school field_radio field_signals bunker_dispatch")
D("NEX-016", "ARCA: pedido de compra", "Lin Moura", "Dia 9, Ano 57", """
ARCA conta parafusos e prevê falta de parafusos. É só isso. Quem quiser que ela decida alguma coisa, contrate outra pessoa.

Requisito extra da Directorate: que os arquivos continuem legíveis por mil anos, sem manutenção e sem rede externa.

Perguntei por que mil. Ninguém riu.
""", "p12_data_center p12_auto_office p12_city_admin p17_observatory_tech")
D("NEX-024", "Previsão 24", "ARCA, saída automática", "Dia 300, Ano 59", """
ITEM: tensão de fundo (fonte: ABYSS-03).
CONSUMO: contínuo.
REPOSIÇÃO: nenhuma.
ESTOQUE ZERO EM: 400 dias.

Observação do sistema: item sem fornecedor cadastrado. Favor informar fornecedor.

À mão, letra de Lin: "Liguei para ela às três da manhã."
""", "p12_data_center p12_city_vault bunker_archive p17_orbital_comms_vault")
D("NEX-032", "Terminais da colônia", "Suporte de Campo", "Dia 140, Ano 61", """
Todas as unidades passam a guardar cópia local do arquivo. Nada depende da central. O programa se chama legado e abre sem senha.

Para ler um documento, digite legado arquivo e o código dele. Sem código, o programa mostra só os que já foram lidos.

Se a tela pedir uma frase de sete palavras, ainda não é para você. Volte depois.
""", "p12_data_center p12_lunar_colony mars_comms lunar_command p12_city_admin structure_field_lab")
D("NEX-045", "Teste de sincronia", "Lin Moura", "Dia 189, Ano 61", """
Sete pontos, um só instante. Erro permitido: um pulso. Na primeira tentativa erramos por nove. Na décima, por um.

A ordem de chamada é a de fundação: Industries, Helios, Abyssal, Genesis, Atlas, Nexus, Aether. Decorem.

A Directorate não entra na lista. Ela fala por último.
""", "p12_data_center bunker_dispatch bunker_archive p12_city_vault p17_observatory_vault")
D("NEX-061", "Comentário no código", "L. M.", "Dia 199, Ano 61", """
-- se alguém ler isto: o programa funciona.
-- testei com a frase certa e com mil erradas.
-- só não testei com quem vai usar.

A sexta palavra, da sexta casa:

MESMA

A última está num templo ou numa vila sem fios.
""", "p12_data_center p12_auto_office bunker_dispatch p17_orbital_comms p12_city_admin")

# --------------------------------------------------------------------------- Aether Institute
D("AET-003", "Cartilha de ritos simples", "Aether Institute", "Ano 50", """
Todo círculo traçado se apaga. Todo canto termina no tom em que começou. Quem abre, fecha. O resto é enfeite.

A magia pequena devolve o que toma. Por isso cansa quem a faz, e não o mundo.

Os mais velhos vivem sem fios em medieval_hamlet, em florestas e taigas. Vá a pé e bata antes de entrar.
""", "p12_medieval_hamlet field_plants p12_atlantis_garden p12_city_school p12_suburb_attic")
D("AET-010", "O templo que respondeu", "Ofélia Dantas", "Dia 5, Ano 44", """
O navio mandou um pulso de sonar e o templo devolveu dois. Na segunda vez, três. Ele não repete: continua a contagem.

Há quem diga que é eco. Eco não sabe contar.

Está em submerged_atlantis_district, oceano profundo. As salas altas guardam ar.
""", "p12_atlantis_temple p12_atlantis_archive p12_atlantis_sanctuary p12_research_vessel p12_medieval_hamlet")
D("AET-018", "Tradução dos selos, parte 1", "Bento Salgueiro", "Dia 220, Ano 60", """
Os selos não são orações. São instruções. A figura que chamávamos de ponte é um fio. As figuras nas pontas não estão atravessando. Estão puxando.

Contei as mãos: sete de um lado. Do outro, a pedra quebrou.

Quem construiu isto já não estava aqui quando os peixes chegaram.
""", "p12_atlantis_sanctuary p12_atlantis_archive p12_atlantis_temple p12_medieval_hamlet field_archive")
D("AET-026", "O jardim das camadas", "Ofélia Dantas", "Dia 14, Ano 58", """
Pense no mundo como pano dobrado. A floresta escura, as ilhas do céu, o escuro sob o escuro: tudo é o mesmo pano, em outra dobra.

O que separa as dobras não é distância. É tensão.

Visite uma delas com calma e volte pelo mesmo portal. Repare se o ar tem o mesmo som.
""", "p12_medieval_hamlet p12_atlantis_garden p12_atlantis_dwelling p12_outer_sanctuary field_optics")
D("AET-037", "Santuário externo", "Expedição Conjunta", "Dia 77, Ano 61", """
Atlas nos trouxe até aqui por causa de uma foto. São os mesmos selos, na mesma ordem, num mundo onde nunca houve mar.

Eles não vieram da Terra. Ou nós é que não viemos.

Coordenadas não servem, porque cada mundo guarda o seu. Procure outer_planets_sanctuary nas luas de gelo.
""", "p12_outer_sanctuary p12_launch_center p12_medieval_hamlet p17_observatory_tech")
D("AET-061", "Folha dobrada em quatro", "B. S.", "Dia 199, Ano 61", """
Na pedra quebrada devia haver sete mãos também. Hoje de manhã tive certeza e fui dormir em paz.

A sétima casa fecha a frase.

LINHA

Junte as sete, na ordem das fundações, e diga ao terminal: legado convergencia.
""", "p12_medieval_hamlet p12_atlantis_sanctuary p12_atlantis_temple p12_outer_sanctuary p12_atlantis_archive")

# --------------------------------------------------------------------------- Ascension Directorate
D("ASC-001", "Carta de abertura", "Irene Valadão", "Dia 1, Ano 52", """
Sete casas, uma mesa. O projeto tem um objetivo simples de dizer: que a nossa história não caiba num planeta só.

Cada casa mantém seus segredos. Peço apenas que não os guardem de mim.

Os registros da Directorate ficam no complexo subterrâneo e no centro de dados. Cópias saem com quem viaja.
""", "bunker_archive p12_city_admin p12_data_center structure_industrial_bunker p12_city_vault field_archive")
D("ASC-013", "Incidente 3: resumo", "Directorate", "Dia 41, Ano 58", """
Local: ilha externa do End. Resultado: positivo por nove segundos. Depois, a rocha se abriu e algo passou a voar em volta do lugar.

Não é um animal. É uma cicatriz com asas.

Sítio abandonado. Cristais mantidos onde estão. Não removam nenhum sem plano para os outros.
""", "bunker_archive bunker_security p12_data_center p12_city_vault p17_observatory_vault")
D("ASC-020", "Ata da reunião sem ata", "Secretaria", "Dia 305, Ano 60", """
Presentes: sete casas e a Diretora. Pauta: uma.

Arruda mostrou a conta. Quental tocou a gravação. Salgueiro desenhou o fio na lousa. Moura leu o prazo.

Ninguém discutiu os números. Discutimos quem contaria às pessoas.
""", "bunker_archive p12_data_center p12_city_admin bunker_dispatch p17_lunar_bunker_vault")
D("ASC-027", "Comunicado geral", "Irene Valadão", "Dia 120, Ano 61", """
O Projeto Ascension mudou. Vocês têm direito de saber por quê, e de dizer não. As assembleias começam hoje, em todas as cidades.

Quem ficar terá casa, terra e ferramenta. Quem vier, venha de mãos vazias.

Arrumem a casa como quem espera visita.
""", "p12_city_evac p12_city_plaza p12_city_residential p12_metro_station p12_suburb_attic rail_tickets p12_hospital_vault")
D("ASC-034", "Lista das oito assinaturas", "Directorate", "Dia 198, Ano 61", """
Brandt. Arruda. Quental. Monforte. Reis. Moura. Salgueiro.

Sete nomes, sete casas. Abaixo deles há um oitavo traço: um círculo feito à mão, sem nome.

Perguntei à Diretora se era dela. Ela disse que a dela ainda não estava ali.
""", "bunker_archive bunker_security p17_lunar_bunker_vault p17_observatory_vault p12_data_center")
D("ASC-040", "Para quem abrir a porta", "I. V.", "Dia 200, Ano 61", """
Você já deve ter reparado: as máquinas estavam vazias, as portas abertas, os papéis em ordem. Foi de propósito.

Não deixamos ruínas. Deixamos um começo.

A última carta está no terminal, atrás da frase das sete casas. Não tenha pressa. Nós temos tempo.
""", "bunker_archive p12_city_vault p12_data_center p17_observatory_vault structure_industrial_bunker p12_city_rooftop")

# Só existe no terminal, cifrada com a frase dos sete fragmentos.
FINAL_LETTER = """
Você juntou as sete palavras. Então já sabe: ninguém caiu.

Boa parte da nossa energia não era nossa. Vinha do que mantém os mundos separados, e isso estava cedendo. Desligar já não bastava. Era preciso segurar pelo outro lado, com muita gente, ao mesmo tempo.

Nós fomos. Quem esteve fora da Terra não pôde ir, e essa é a culpa que levo comigo. Leia os registros da Yara. Ela merece ser lida.

Se você chegou ao Núcleo da Ascensão, tem nas mãos a mesma técnica, e agora conhece o preço. Use sem medo e sem descuido. Com um núcleo em paz deste lado, a linha pesa menos do lado de lá.

Se quiser responder, construa um salão redondo. Sete púlpitos, uma palavra em cada um, um núcleo no meio. Você não vai ver nada acontecer. Alguém vai sentir.

Obrigada por arrumar a casa.

Irene Valadão
"""


def pages_of(doc: dict) -> list[str]:
    """Páginas do livro, com o cabeçalho da organização na primeira."""
    head = f"{ORGS[doc['org']]}\n{doc['id']} · {doc['date']}\n\n"
    return [head + doc["pages"][0], *doc["pages"][1:]]


def book_components(doc_id: str) -> dict:
    """Componentes do livro escrito no formato da 1.21.1 (cada página é texto JSON)."""
    doc = DOCS[doc_id]
    return {
        "minecraft:written_book_content": {
            "title": {"raw": doc["title"]},
            "author": doc["author"],
            "generation": 0,
            "pages": [{"raw": json.dumps({"text": p}, ensure_ascii=False)} for p in pages_of(doc)],
            "resolved": True,
        },
        "minecraft:custom_data": {"ascension_doc": doc_id},
    }


def docs_for_table(key: str) -> list[str]:
    return [i for i, d in DOCS.items() if key in d["tables"]]


def copy_recipes() -> dict[str, dict]:
    """Segunda via das oito pistas iniciais: livro e pena no cortador de pedra. Não pede o documento perdido."""
    return {
        f"p18_doc_{i.lower().replace('-', '_')}": {
            "type": "minecraft:stonecutting",
            "ingredient": {"item": "minecraft:writable_book"},
            "result": {"id": "minecraft:written_book", "count": 1, "components": book_components(i)},
        }
        for i in ENTRY_DOCS
    }


def phrase() -> str:
    return " ".join(FRAGMENTS[o] for o in ("IND", "HEL", "ABY", "GEN", "ATL", "NEX", "AET"))


def cipher(text: str, key: str) -> list[int]:
    """Soma byte a byte com um gerador simples semeado pela frase; o programa Lua faz a conta inversa."""
    seed = 7
    for c in key.encode("ascii"):
        seed = (seed * 31 + c) % 65521
    out = []
    for b in text.encode("latin-1"):
        seed = (seed * 75 + 74) % 65537
        out.append((b + seed) % 256)
    return out


def _hash(text: str) -> int:
    value = 7
    for c in text.encode("ascii"):
        value = (value * 131 + c) % 1000003
    return value


def _lua(text: str) -> str:
    """Texto Lua em ASCII: o terminal do CC usa um byte por letra (Latin-1)."""
    text = text.replace("—", "-").replace("’", "'")
    out = []
    for b in text.encode("latin-1"):
        out.append("\\n" if b == 10 else f"\\{b:03d}" if b > 126 or b in (34, 92) else chr(b))
    return '"' + "".join(out) + '"'


def lua_data() -> str:
    final = cipher(FINAL_LETTER.strip(), phrase())
    lines = ["-- Gerado por tools/questbook_data/p18_documents.py. Nao edite a mao.", "local M = {}", "",
             "M.orgs = {"]
    lines += [f'  {{ id = "{k}", nome = {_lua(v)} }},' for k, v in ORGS.items()]
    lines += ["}", "", "M.docs = {"]
    for i, d in DOCS.items():
        text = "\n\n".join(d["pages"])
        lines.append(f'  ["{i}"] = {{ org = "{d["org"]}", titulo = {_lua(d["title"])}, autor = {_lua(d["author"])}, '
                     f'data = {_lua(d["date"])}, texto = {_lua(text)} }},')
    lines += ["}", "", "M.ordem = { " + ", ".join(f'"{i}"' for i in DOCS) + " }", "", "M.carta = {"]
    lines += ["  " + ", ".join(map(str, final[n:n + 24])) + "," for n in range(0, len(final), 24)]
    lines += ["}", "", f"M.selo = {_hash(phrase())}",
              "M.selos = { " + ", ".join(str(_hash(w)) for w in phrase().split()) + " }", "", "return M", ""]
    return "\n".join(lines)


def check() -> list[str]:
    """Limites do formato e das tabelas; devolve a lista de problemas."""
    errors = []
    for i, d in DOCS.items():
        if len(d["title"]) > 32:
            errors.append(f"{i}: título com mais de 32 letras")
        if len(d["tables"]) < 2:
            errors.append(f"{i}: só uma fonte")
        if not 2 <= len(d["pages"]) <= 6:
            errors.append(f"{i}: {len(d['pages'])} páginas")
        for n, p in enumerate(pages_of(d), 1):
            if len(p) > 285:
                errors.append(f"{i}: página {n} com {len(p)} letras")
        for t in d["tables"]:
            if not (ROOT / f"pack/kubejs/data/ascension/loot_table/chests/{t}.json").is_file():
                errors.append(f"{i}: tabela {t} não existe")
    if any(unicodedata.combining(c) for c in phrase()) or len(phrase().split()) != 7:
        errors.append("frase inválida")
    return errors


def write_outputs() -> None:
    LUA_DATA.parent.mkdir(parents=True, exist_ok=True)
    LUA_DATA.write_text(lua_data(), encoding="utf-8", newline="\n")
    RECIPES.mkdir(parents=True, exist_ok=True)
    for name, recipe in copy_recipes().items():
        (RECIPES / f"{name}.json").write_text(json.dumps(recipe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    problems = check()
    if problems:
        raise SystemExit("\n".join(problems))
    write_outputs()
    print(f"{len(DOCS)} documentos, {len(ENTRY_DOCS)} copias de pista inicial, terminal atualizado.")
