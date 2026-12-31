"""Groups 1 & 2: Guia & Primeiros Passos + Campanha Principal (Mapa das 10 Eras + Guias das Eras I–X)."""
from questbook_lib import (
    fid,
    make_checkmark_task,
    make_dimension_task,
    make_item_reward,
    make_item_task,
    make_stage_rewards,
    make_table_reward,
    make_xp_reward,
    qid,
    qlink,
    quest,
)


def build_group_01_intro() -> list[dict]:
    ch1 = {
        "filename": "01_boas_vindas_ftb",
        "title": "Bem-vindo, FTB & Sobrevivência",
        "subtitle": "Controles essenciais, equipe, claims, JEI e mochilas",
        "icon": "minecraft:compass",
        "quests": [
            quest(
                "intro_welcome", 0, 0,
                "Bem-vindo ao Project Ascension",
                "Da Era da Pedra a uma civilização cósmica",
                [
                    "Bem-vindo! O Project Ascension vai da picareta de ferro ao Núcleo da Ascensão em dez eras. Cada era pede um componente, e quase sempre há mais de um jeito de fabricá-lo.",
                    "Os capítulos de Campanha mostram o caminho. Os demais ensinam um assunto por vez: Create, energia, magia, espaço, fazenda, construção. Entre e saia deles quando quiser.",
                    "Decoração, mochilas, FTB Ultimine e exploração básica estão livres desde o começo. Nenhum capítulo opcional trava a campanha.",
                    "Próximo passo: confira sua equipe e aprenda as teclas do JEI, que respondem à maior parte das dúvidas de receita.",
                ],
                [make_checkmark_task("intro_welcome", "Entendi como funciona o Project Ascension")],
                rewards=[make_xp_reward("intro_welcome", 50), make_item_reward("intro_welcome", "minecraft:bread", 8)],
                icon="ascension:ascension_core", shape="octagon", size=1.35,
            ),
            quest(
                "intro_ftb_teams", 2, -1.5,
                "FTB Teams · Progresso em Equipe ou Solo",
                "Marcos, estágios e quests compartilhados no servidor",
                [
                    "Configurar sua equipe (ou jogar solo com a mesma progressão).",
                    "Por quê: no Project Ascension, desbloquear uma Era vale para toda a equipe do FTB Teams via Chapters. Mesmo jogando sozinho, você já possui uma equipe pessoal.",
                    "Passos: abra o inventário e clique no ícone do FTB Teams no canto superior esquerdo (ou use /ftbteams party create) para criar grupo e convidar amigos. O progresso sobrevive a mortes, reconexões e reinícios do servidor.",
                    "Dica: se alguém entrar na sua equipe depois, os estágios desbloqueados pelo grupo sincronizam automaticamente no servidor."
                ],
                [make_checkmark_task("intro_ftb_teams", "Conferi o menu do FTB Teams")],
                deps=["intro_welcome"],
                rewards=[make_xp_reward("intro_ftb_teams", 50)],
                icon="minecraft:player_head", shape="rsquare",
            ),
            quest(
                "intro_ftb_chunks", 4, -1.5,
                "FTB Chunks · Mapa, Claims e Force-Load",
                "Proteja sua base e mantenha máquinas críticas ativas",
                [
                    "Entender proteção de terreno (Claims) e carregamento forçado (Force-Load).",
                    "Passos: clique no ícone de mapa do FTB Chunks no inventário. Clique com o botão esquerdo para reivindicar (claim) um chunk (até 150 por equipe) e Shift + clique esquerdo em um chunk reivindicado para mantê-lo carregado (até 12 chunks por equipe).",
                    "Diagnóstico: evite deixar dezenas de máquinas ociosas em chunks forçados para preservar o TPS do servidor. Em veículos do Create Aeronautics, a integração com AeroClaims protege sublevels dentro dos seus claims.",
                    "Próximo passo: domine o FTB Ultimine para agilizar sua mineração inicial."
                ],
                [make_checkmark_task("intro_ftb_chunks", "Entendi Claims e Force-Load no FTB Chunks")],
                deps=["intro_ftb_teams"],
                rewards=[make_xp_reward("intro_ftb_chunks", 50), make_item_reward("intro_ftb_chunks", "minecraft:torch", 16)],
                icon="minecraft:filled_map", shape="rsquare",
            ),
            quest(
                "intro_ftb_ultimine", 2, 0,
                "FTB Ultimine · Mineração em Veia",
                "Quebre veios inteiros de minério ou árvores de uma vez",
                [
                    "O FTB Ultimine quebra um grupo de blocos iguais de uma só vez: um veio de minério, uma árvore ou um túnel.",
                    "Segure a tecla do Ultimine, por padrão o acento grave, enquanto minera. Com Shift e a roda do mouse você troca o formato. A tecla pode ser mudada em Controles.",
                    "Cada bloco gasta durabilidade e fome. Veja o contorno antes de quebrar: perto da base, ele pode incluir paredes do mesmo material.",
                    "Próximo passo: uma mochila, para caber tudo isso.",
                ],
                [make_checkmark_task("intro_ftb_ultimine", "Verifiquei a tecla do FTB Ultimine em Controles")],
                deps=["intro_welcome"],
                rewards=[make_xp_reward("intro_ftb_ultimine", 50), make_item_reward("intro_ftb_ultimine", "minecraft:cooked_beef", 6)],
                icon="minecraft:iron_pickaxe", shape="circle",
            ),
            quest(
                "intro_jei_jade", 2, 1.5,
                "JEI, Jade & Polymorph · Seus Olhos no Modpack",
                "Pesquise receitas, usos e resolva conflitos de craft",
                [
                    "Dominar as 4 teclas que resolvem 90% das dúvidas dentro do jogo.",
                    "JEI: passe o mouse sobre qualquer item e aperte 'R' (receitas para fabricar), 'U' (onde o item é usado) ou 'A' (favoritar à esquerda). Digite '@create' ou '@mekanism' para filtrar por mod, ou '#c:ingots/steel' para pesquisar por tag.",
                    "Jade & Polymorph: o Jade exibe no topo da tela o conteúdo/energia de blocos ao olhar para eles. Se duas receitas compartilharem a mesma grade, clique no botão do Polymorph acima do resultado na bancada para escolher qual item produzir.",
                    "Nota: nossas quests mantêm os nomes pesquisáveis em inglês entre parênteses para facilitar a busca no JEI."
                ],
                [make_checkmark_task("intro_jei_jade", "Entendi as teclas R / U / A do JEI e o Jade")],
                deps=["intro_welcome"],
                rewards=[make_xp_reward("intro_jei_jade", 50)],
                icon="minecraft:spyglass", shape="rsquare",
            ),
            quest(
                "intro_backpack", 4, 0,
                "Mochila",
                "Mais espaço sem voltar para casa",
                [
                    "Com tantos minérios e peças, o inventário enche em minutos. A mochila do Sophisticated Backpacks vai nas costas, no espaço de acessórios, e abre com uma tecla própria.",
                    "Comece pela de couro e evolua para ferro, ouro e diamante: o conteúdo é mantido. Os upgrades fazem a diferença. Magnet puxa itens, Feeding alimenta você e Crafting abre uma bancada.",
                    "Cuidado ao morrer: a mochila cai com o resto. Marque o ponto no mapa.",
                ],
                [make_item_task("intro_backpack", "sophisticatedbackpacks:backpack")],
                deps=["intro_ftb_ultimine"],
                rewards=[make_xp_reward("intro_backpack", 75), make_table_reward("intro_backpack", "suprimentos_basicos", "random")],
            ),
            quest(
                "intro_storage_early", 6, 0,
                "Gavetas e Baús",
                "Ordem antes das redes digitais",
                [
                    "Uma gaveta do Functional Storage guarda milhares de unidades de um item só. É o lugar certo para pedra, ferro e carvão.",
                    "Clique para guardar uma pilha e bata para tirar. Um Storage Controller reúne várias gavetas, e a Linking Tool liga cada uma a ele.",
                    "Nada disso é provisório: AE2 e Refined Storage leem as gavetas depois, por um Storage Bus.",
                ],
                [make_item_task("intro_storage_early", "functionalstorage:oak_1")],
                deps=["intro_backpack"],
                rewards=[make_xp_reward("intro_storage_early", 75), make_item_reward("intro_storage_early", "functionalstorage:oak_1", 4)],
            ),
            quest(
                "intro_compasses", 4, 1.5,
                "Bússolas de Biomas e Estruturas",
                "Localize biomas do Regions Unexplored e dungeons sem sorte cega",
                [
                    "O mapa tem biomas e estruturas demais para procurar no palpite. A Nature's Compass localiza biomas, e a Explorer's Compass, estruturas.",
                    "Clique com o botão direito, pesquise pelo nome e siga a direção mostrada. Cada bússola só enxerga a dimensão em que você está.",
                    "Comece pela Nature's Compass. A outra vale a pena quando você for atrás de ruínas, laboratórios e monumentos.",
                    "Se nada for encontrado, afaste-se algumas centenas de blocos e procure de novo. Ao chegar, ative uma Waystone para não repetir a viagem.",
                ],
                [make_item_task("intro_compasses", "naturescompass:naturescompass")],
                deps=["intro_jei_jade"],
                rewards=[make_xp_reward("intro_compasses", 75), make_table_reward("intro_compasses", "kit_exploracao", "random")],
            ),
            quest(
                "intro_waystones", 6, 1.5,
                "Waystones · Viagem Rápida Após Explorar",
                "Conecte vilas, minas e postos avançados já descobertos",
                [
                    "A Waystone transforma um lugar já visitado em destino rápido. A primeira viagem continua sendo sua; a volta fica por conta dela.",
                    "Clique com o botão direito em cada Waystone que encontrar, inclusive nas vilas. Para fabricar a sua, use uma Warp Stone, obsidiana e tijolos de pedra.",
                    "A viagem pode cobrar experiência conforme a distância. Coloque uma na base antes de sair e dê nomes fáceis de reconhecer.",
                    "Próximo passo: saiba como recuperar seus itens depois de uma morte e siga para a Era I.",
                ],
                [make_item_task("intro_waystones", "waystones:waystone")],
                deps=["intro_compasses"],
                rewards=[make_xp_reward("intro_waystones", 100), make_item_reward("intro_waystones", "minecraft:ender_pearl", 2)],
            ),
            quest(
                "intro_corpse_security", 6, -1.5,
                "Corpse, JourneyMap & Segurança de Base",
                "Recupere seu inventário com segurança e proteja cofres",
                [
                    "Conhecer a recuperação de itens após morte e opções de segurança.",
                    "Corpse: ao morrer, seus itens ficam seguros no seu corpo sem desaparecer rapidamente. O mod também registra o histórico de mortes no menu do Corpse e o JourneyMap marca o local da morte no mapa. Veja ou troque a tecla do mapa em Opções > Controles > JourneyMap.",
                    "SecurityCraft: caso queira portas com senha, câmeras ou blocos reforçados na sua base ou parque, pesquise '@securitycraft' no JEI. O mod é liberado para construção sem travar eras.",
                    "Próximo passo: abra o capítulo 'Glossário Técnico & Performance' ou siga direto para 'Mapa Geral das Dez Eras'!"
                ],
                [make_checkmark_task("intro_corpse_security", "Entendi o Corpse, o JourneyMap e o SecurityCraft")],
                deps=["intro_ftb_chunks"],
                rewards=[make_xp_reward("intro_corpse_security", 50)],
                icon="securitycraft:keypad_chest", shape="rsquare",
            ),
        ],
    }

    ch2 = {
        "filename": "02_glossario_sistemas",
        "title": "Glossário Técnico & Performance",
        "subtitle": "FE, SU, RPM, Pressão, Canais, Unificação, LOD e Regras de Era",
        "icon": "minecraft:book",
        "quests": [
            quest(
                "gloss_fe", 0, 0,
                "FE (Forge Energy) · A Moeda Elétrica",
                "Compatível entre Mekanism, IE, Powah, Ender IO, AE2 e Ad Astra",
                [
                    "O que é FE: Forge Energy (também exibida como RF ou IF em alguns mods) é a energia elétrica padrão do modpack.",
                    "Compatibilidade: um gerador do Powah ou Immersive Engineering alimenta máquinas do Mekanism, Oritech, Ender IO, AE2, Industrial Foregoing e Ad Astra automaticamente através de cabos compatíveis (Pipez Energy Pipe, cabos Mekanism, conectores IE ou XNet).",
                    "Dica: no Mekanism, a interface pode mostrar Joules (J) por padrão, mas converte 100% automaticamente para FE (2,5 J = 1 FE). Você pode trocar a unidade clicando no ícone de energia na GUI do Mekanism."
                ],
                [make_checkmark_task("gloss_fe", "Entendi energia elétrica (FE)")],
                rewards=[make_xp_reward("gloss_fe", 30)],
                icon="powah:furnator_starter", shape="octagon",
            ),
            quest(
                "gloss_su_rpm", 2, 0,
                "SU & RPM · Força Cinética do Create",
                "Velocidade e esforço na mesma rede",
                [
                    "RPM é a velocidade de rotação: quanto maior, mais rápido a máquina trabalha. SU é o esforço. Geradores oferecem capacidade de SU e máquinas consomem parte dela.",
                    "O consumo de uma máquina cresce junto com o RPM. Dobrar a velocidade dobra o esforço, mas a capacidade dos geradores continua igual.",
                    "Quando o consumo passa da capacidade, a rede inteira para e mostra Overstressed. Acrescente geração ou reduza a velocidade: de engrenagem pequena para grande, o RPM cai pela metade.",
                ],
                [make_checkmark_task("gloss_su_rpm", "Entendi SU, RPM e Overstressed")],
                rewards=[make_xp_reward("gloss_su_rpm", 30)],
                icon="create:stressometer", shape="octagon",
            ),
            quest(
                "gloss_pressure", 4, 0,
                "Pressão (Bar) · PneumaticCraft",
                "Ar comprimido: eficiência e risco de explosão",
                [
                    "O que é pressão (bar): o PneumaticCraft usa ar comprimido gerado por compressores (Air Compressor) e transportado por Pressure Tubes.",
                    "Regra de ouro: tubos básicos suportam até 5,0 bar; tubos avançados até 20,0 bar. Se a pressão passar do limite sem alívio, o tubo ou compressor explode!",
                    "Segurança obrigatória: sempre instale uma Safety Tube Module ou controle de redstone (Pressure Gauge Tube) para desligar o compressor antes do limite."
                ],
                [make_checkmark_task("gloss_pressure", "Entendi pressão (bar) e segurança no PneumaticCraft")],
                rewards=[make_xp_reward("gloss_pressure", 30)],
                icon="pneumaticcraft:pressure_gauge", shape="octagon",
            ),
            quest(
                "gloss_channels", 6, 0,
                "Canais · Applied Energistics 2 vs Refined Storage",
                "Entenda a principal diferença entre os dois sistemas digitais",
                [
                    "AE2 (Applied Energistics 2): cada dispositivo que consome dados (ME Drive, Terminal, Import/Export Bus, Pattern Provider) usa 1 canal. Um cabo normal (Fluix/Smart Cable) leva 8 canais; um Dense Cable leva 32 canais por face do ME Controller.",
                    "Diagnóstico AE2: use Smart Cables para enxergar visualmente quantos canais estão ocupados! Sem ME Controller, a rede inteira (ad-hoc) suporta no máximo 8 dispositivos.",
                    "RS (Refined Storage): é a alternativa direta sem limite de canais (custa apenas energia FE crescente por bloco). Ambos são aceitos igualmente para avançar na Era V!"
                ],
                [make_checkmark_task("gloss_channels", "Entendi canais do AE2 e a alternativa RS")],
                rewards=[make_xp_reward("gloss_channels", 30)],
                icon="ae2:controller", shape="octagon",
            ),
            quest(
                "gloss_unification", 0, 2,
                "Unificação de Materiais (Almost Unified)",
                "Por que existe apenas uma versão principal de Aço, Bronze e Cobre",
                [
                    "O que faz o Almost Unified: quando vários mods adicionam o mesmo metal (ex.: Steel Ingot do Mekanism, IE, MI e Ad Astra), o Almost Unified padroniza as saídas das receitas e oculta duplicatas redundantes no JEI.",
                    "Receitas com Tags (#c:ingots/steel, #c:plates/iron): qualquer versão equivalente funciona nos crafts das Eras. Se algum item raro vier de baú com outro mod, ele ainda funciona via tag."
                ],
                [make_checkmark_task("gloss_unification", "Entendi unificação de minérios e tags")],
                rewards=[make_xp_reward("gloss_unification", 30)],
                icon="mekanism:ingot_steel", shape="octagon",
            ),
            quest(
                "gloss_oxygen_diff", 2, 2,
                "Oxigênio no Mar e no Espaço",
                "Dois equipamentos que não se substituem",
                [
                    "Deep Seas e Ad Astra têm sistemas de ar separados. Um traje espacial não protege da pressão do mar, e o ar do submarino não enche uma cabine na Lua.",
                    "No mar, use Electrolyzer, Oxygene Diffuser e o traje de mergulho. A pressão cresce com a profundidade e também castiga o casco.",
                    "No espaço, use Space Suit com oxigênio, Oxygen Loader e Oxygen Distributor. Planeje também o combustível da volta e monte veículos no próprio planeta.",
                ],
                [make_checkmark_task("gloss_oxygen_diff", "Entendi a diferença entre Deep Seas e Ad Astra")],
                rewards=[make_xp_reward("gloss_oxygen_diff", 30)],
                icon="ad_astra:space_helmet", shape="octagon",
            ),
            quest(
                "gloss_perf_lod", 4, 2,
                "Performance, Sodium e Distant Horizons (LOD)",
                "Ajustes ideais para 16 GB de RAM (Mac Apple Silicon e Windows)",
                [
                    "Perfis do modpack: 'core' traz Sodium (renderização otimizada sem LOD) e shaders desligados; 'visual' adiciona Distant Horizons (horizontes distantes em LOD); 'fallback' tira o Iris e o DH caso surja incompatibilidade gráfica.",
                    "O que é LOD (Level of Detail): o Distant Horizons renderiza terreno muito distante em blocos simplificados com baixo custo de GPU, permitindo enxergar montanhas e oceanos a 64+ chunks de distância.",
                    "Recomendação para 16 GB RAM: aloque 8 GB de heap no launcher, 8 chunks de renderização normal, 5 de simulação e, no perfil visual, comece com 64 chunks de LOD em qualidade baixa (sem shaders)."
                ],
                [make_checkmark_task("gloss_perf_lod", "Li as recomendações de performance e LOD")],
                rewards=[make_xp_reward("gloss_perf_lod", 30)],
                icon="minecraft:ender_eye", shape="octagon",
            ),
            quest(
                "gloss_eras_emc", 6, 2,
                "Como Funcionam as Eras, Chapters e ProjectE",
                "Regras transparentes de gates e política de EMC",
                [
                    "Gates suaves (Chapters): você sempre vê todas as receitas no JEI e pode guardar loot encontrado cedo sem que o jogo delete ou jogue itens no chão. O servidor apenas impede fabricar ou usar itens de uma Era futura antes de desbloqueá-la.",
                    "Política de EMC (ProjectE): o ProjectE desbloqueia na Era IV (Philosopher's Stone) e Era V (Transmutation Table) para eliminar grind repetitivo de recursos comuns (pedra, madeira, ferro, blocos de construção).",
                    "A mesa aceita materiais básicos e combustíveis com valor explícito. Confira a dica do item antes de montar uma linha. Metais espaciais, componentes de era e equipamentos finais dependem da sua fábrica."
                ],
                [make_checkmark_task("gloss_eras_emc", "Entendi o sistema de Eras e a política de EMC")],
                rewards=[make_xp_reward("gloss_eras_emc", 50), make_table_reward("gloss_eras_emc", "suprimentos_basicos", "random")],
                icon="projecte:philosophers_stone", shape="octagon",
            ),
        ],
    }
    return [ch1, ch2]


def build_group_02_eras() -> list[dict]:
    """Group 2: Preserves ALL 20 deterministic Phase 4 IDs in era_progression_mvp + adds 5 detailed Era walkthrough chapters."""
    # Chapter 3: Main 10-Era Roadmap (preserves exact Phase 4 IDs!)
    era_mvp = {
        "filename": "era_progression_mvp",
        "title": "Mapa Geral das Dez Eras",
        "subtitle": "Linha principal: todos os marcos, rotas OR e desbloqueios da equipe",
        "icon": "ascension:ascension_core",
        "quests": [
            # --- ERA I ---
            quest(
                "era_1", 0.0, 0.0,
                "Era I · Pedra",
                "A primeira picareta de ferro",
                [
                    "O ferro encerra a sobrevivência básica e abre a metalurgia. É o único marco que não pede máquina nenhuma.",
                    "Segure a tecla do FTB Ultimine para minerar o veio inteiro. Crie sua equipe no FTB Teams antes de concluir: o avanço de era vale para todos.",
                    "Mochila, exploração e decoração já estão liberadas. As eras só seguram algumas máquinas e equipamentos fortes.",
                ],
                [make_item_task("era_1", "minecraft:iron_pickaxe")],
                rewards=[
                    *make_stage_rewards("era_1", "ascension:era_2"),
                    make_xp_reward("era_1", 100),
                    make_item_reward("era_1", "minecraft:torch", 16),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA II + 2 Alternative Routes ---
            quest(
                "era_2_route_create", 2.0, -1.75,
                "Rota Create · Latão",
                "Rotação, calor e uma liga",
                [
                    "O latão é cobre com zinco, misturado no Mechanical Mixer sobre um Blaze Burner aceso. Aplique o lingote em um tronco descascado para criar o Brass Casing.",
                    "O Blaze Burner vem de um blaze capturado no Nether com o queimador vazio. Uma roda d'água grande já move prensa e misturador.",
                    "Se o misturador não gira, confira o RPM: ele precisa de rotação rápida. Um par de engrenagens grande e pequena dobra a velocidade.",
                ],
                [make_item_task("era_2_a", "create:brass_casing")],
                deps=["era_1"],
                rewards=[make_xp_reward("era_2_a", 75)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_2_route_industrial", 2.0, 1.75,
                "Rota Industrial · Aço",
                "Fornos e chapas, sem rotação",
                [
                    "Esta rota chega à mesma era pelo Immersive Engineering, com apoio do Modern Industrialization. Não precisa do Create.",
                    "O Coke Oven transforma carvão em coque, e o Crude Blast Furnace usa coque para fazer aço. O martelo do engenheiro bate as chapas do componente.",
                    "Monte dois fornos de coque desde o começo. Cada aço demora, e eles também dão creosoto para tratar madeira.",
                ],
                [make_item_task("era_2_b", "immersiveengineering:component_iron")],
                deps=["era_1"],
                rewards=[make_xp_reward("era_2_b", 75)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_2", 3.5, 0.0,
                "Era II · Metais",
                "Conjunto Mecânico, por uma das duas rotas",
                [
                    "O Conjunto Mecânico prova que você já transforma metal em peça. Basta uma rota.",
                    "Pelo Create: Brass Casing, liga de andesito e latão. Pela indústria: aço, bronze, engrenagem de ferro e o componente mecânico do Immersive Engineering.",
                    "A equipe inteira passa para a Era III, com geração elétrica e veículos.",
                ],
                [make_item_task("era_2", "ascension:mechanical_assembly")],
                deps=["era_1"],
                rewards=[
                    *make_stage_rewards("era_2", "ascension:era_3"),
                    make_xp_reward("era_2", 150),
                    make_table_reward("era_2", "pecas_engenharia", "random"),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA III + 2 Alternative Routes ---
            quest(
                "era_3_route_create", 5.5, -1.75,
                "Rota Create · Alternador",
                "Da rotação à eletricidade",
                [
                    "O Alternator transforma rotação em energia elétrica. Ligue o eixo nele e um cabo na saída.",
                    "Ele gasta muito stress. Meça a rede com um Stressometer antes de ligar: se passar do limite, tudo para junto.",
                    "Os carretéis de cobre saem do Rolling Mill, que também faz fio para outras máquinas.",
                ],
                [make_item_task("era_3_a", "createaddition:alternator")],
                deps=["era_2"],
                rewards=[make_xp_reward("era_3_a", 100)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_3_route_ie", 5.5, 1.75,
                "Rota Industrial · Dínamo",
                "Água ou vento em energia",
                [
                    "O dínamo do Immersive Engineering fica atrás de uma roda d'água ou de um moinho do mesmo mod.",
                    "Três rodas podem compartilhar o eixo. Para o moinho, altura e espaço aberto contam mais que quantidade.",
                    "Leve a energia por fio e conector. Fio de baixa tensão queima se receber demais, então separe as linhas.",
                ],
                [make_item_task("era_3_b", "immersiveengineering:dynamo")],
                deps=["era_2"],
                rewards=[make_xp_reward("era_3_b", 100)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_3", 7.0, 0.0,
                "Era III · Mecânica",
                "Núcleo Elétrico",
                [
                    "O Núcleo Elétrico junta uma fonte de energia, bobina e isolamento.",
                    "Pelo Create: alternador, carretel de cobre e Electron Tube. Pela indústria: dínamo, bobina de baixa tensão e a carcaça dielétrica do Powah.",
                    "A Era IV abre as linhas elétricas de Mekanism, Modern Industrialization, Oritech e Ender IO, além da Pedra Filosofal do ProjectE.",
                ],
                [make_item_task("era_3", "ascension:electrical_core")],
                deps=["era_2"],
                rewards=[
                    *make_stage_rewards("era_3", "ascension:era_4"),
                    make_xp_reward("era_3", 200),
                    make_table_reward("era_3", "pecas_engenharia", "random"),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA IV + 2 Routes (+3rd route in recipe) ---
            quest(
                "era_4_route_mekanism", 9.0, -1.75,
                "Rota Mekanism · Circuito Avançado",
                "Ligas no Metallurgic Infuser",
                [
                    "O Metallurgic Infuser mistura um metal com uma substância. Ferro com redstone vira Infused Alloy; ósmio com redstone vira o circuito básico.",
                    "Junte dois Infused Alloys ao circuito básico para obter o avançado.",
                    "Ponha um Energy Cube entre o gerador e a máquina. Ele segura o pico e mostra se falta energia.",
                ],
                [make_item_task("era_4_a", "mekanism:advanced_control_circuit")],
                deps=["era_3"],
                rewards=[make_xp_reward("era_4_a", 125)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_4_route_alt", 9.0, 1.75,
                "Rotas B e C (Era IV): MI ou Oritech com Ender IO",
                "Escolha uma; a missão aceita qualquer uma das duas",
                [
                    "O Processador Digital tem duas rotas além do Mekanism. Você só precisa de uma delas.",
                    "Modern Industrialization: reúna Electronic Circuits, Advanced Machine Hull e chapas de aço. Oritech com Ender IO: reúna Processing Units, Biosteel e Double-Layer Capacitors.",
                    "Quando tiver a peça da sua rota, marque a confirmação. As três linhas de item abaixo são opcionais e servem para acompanhar; nenhuma delas é exigida.",
                    "Exploradores têm um atalho: Ancient Telemetry Chips de ruínas entram em uma receita que rende dois processadores.",
                ],
                [
                    make_checkmark_task("era_4_b", "[Confirmação manual] Tenho a peça principal da rota que escolhi"),
                    {**make_item_task("era_4_b_oritech", "oritech:processing_unit"), "optional": True},
                    {**make_item_task("era_4_b_enderio", "enderio:double_layer_capacitor"), "optional": True},
                    {**make_item_task("era_4_b_mi", "modern_industrialization:electronic_circuit"), "optional": True},
                ],
                deps=["era_3"],
                rewards=[make_xp_reward("era_4_b", 125)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_4", 10.5, 0.0,
                "Era IV · Elétrica",
                "Processador Digital",
                [
                    "Este é o marco com mais caminhos: Mekanism, Modern Industrialization, ou Oritech com Ender IO.",
                    "Quem explora tem atalho. Um chip de telemetria achado em ruína, com um Núcleo Elétrico e aço, rende dois processadores.",
                    "A Era V abre os controladores de rede e a Mesa de Transmutação. Faça alguns processadores a mais, porque eles voltam nas próximas receitas.",
                ],
                [make_item_task("era_4", "ascension:digital_processor")],
                deps=["era_3"],
                rewards=[
                    *make_stage_rewards("era_4", "ascension:era_5"),
                    make_xp_reward("era_4", 250),
                    make_table_reward("era_4", "pecas_engenharia", "random"),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA V + 2 Alternative Routes ---
            quest(
                "era_5_route_ae2", 12.5, -1.75,
                "Rota AE2 · Controlador ME",
                "De 8 para 32 canais",
                [
                    "Sem controlador, a rede do AE2 aguenta 8 aparelhos. Com ele, cada face entrega 32 canais por cabo denso.",
                    "Cada barramento, terminal e provedor usa um canal. Se um aparelho apaga, conte os canais do cabo antes de mexer na energia.",
                    "Use um controlador só por rede. Dois conjuntos separados na mesma rede desligam tudo.",
                ],
                [make_item_task("era_5_a", "ae2:controller")],
                deps=["era_4"],
                rewards=[make_xp_reward("era_5_a", 150)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_5_route_rs", 12.5, 1.75,
                "Rota Refined Storage · Controlador",
                "Uma rede sem contar canais",
                [
                    "O Refined Storage liga tudo por cabo simples: controlador, discos e grade. O limite é a energia, não os canais.",
                    "Cada aparelho aumenta o consumo. Veja o total no controlador e deixe uma bateria antes dele.",
                    "As duas redes servem para a Era VI. Escolha pela forma de jogar e não pela potência.",
                ],
                [make_item_task("era_5_b", "refinedstorage:controller")],
                deps=["era_4"],
                rewards=[make_xp_reward("era_5_b", 150)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_5", 14.0, 0.0,
                "Era V · Digital",
                "O Controlador Industrial abre energia nuclear e engenharia aeroespacial",
                [
                    "O marco da Era V é o Controlador Industrial. Ele prova que sua base já sabe guardar e fabricar por rede.",
                    "Rota A: ME Controller, Engineering Processors, cristais de Fluix e dois Processadores Digitais. Rota B: Controller do Refined Storage, Advanced Processors, Quartz Enriched Iron e dois Processadores Digitais.",
                    "Concluir o marco abre a Era VI para a equipe. A NASA Workbench e o foguete Tier 1 pertencem a ela, mas a bancada ainda pede o Controlador Aeroespacial, que é o próximo marco.",
                    "Também entram na Era VI os motores físicos Steel Engine, Rocket Thruster, Booster e RCS.",
                ],
                [make_item_task("era_5", "ascension:industrial_controller")],
                deps=["era_4"],
                rewards=[
                    *make_stage_rewards("era_5", "ascension:era_6"),
                    make_xp_reward("era_5", 300),
                    make_table_reward("era_5", "pecas_engenharia", "choice"),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA VI + 2 Alternative Routes ---
            quest(
                "era_6_route_mekanism", 16.0, -1.75,
                "Rota A (Era VI): Revestimento do Reator de Fissão",
                "Fabrique a peça agora; operar o reator fica para depois",
                [
                    "Esta rota pede apenas o Revestimento do Reator de Fissão. Não é preciso ligar um reator para avançar.",
                    "Na receita do Controlador Aeroespacial, os revestimentos entram com um Elite Control Circuit, Controladores Industriais e chapas de aço.",
                    "Operar o reator é outro assunto, com resfriamento, resíduo e desligamento de emergência (SCRAM). As missões do capítulo Mekanism · Fissão Segura tratam disso passo a passo.",
                ],
                [make_item_task("era_6_a", "mekanismgenerators:fission_reactor_casing")],
                deps=["era_5"],
                rewards=[make_xp_reward("era_6_a", 175)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_6_route_reactors", 16.0, 1.75,
                "Rota Reatores · Extreme Reactors",
                "Nuclear sem vazamento",
                [
                    "O reator do Extreme Reactors esquenta e gasta combustível, mas não espalha radiação. É a rota mais calma para a Era VI.",
                    "O controlador fica na parede de uma caixa fechada, com barras de combustível e hastes de controle no topo. Um 3×3×3 já funciona.",
                    "O marco também pede cristal niótico do Powah e placa de circuito do PneumaticCraft. Comece por eles enquanto o reator é construído.",
                ],
                [make_item_task("era_6_b", "bigreactors:basic_reactorcontroller")],
                deps=["era_5"],
                rewards=[make_xp_reward("era_6_b", 175)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_6", 17.5, 0.0,
                "Era VI · Nuclear",
                "O Controlador Aeroespacial abre a NASA Workbench, ainda na Terra",
                [
                    "O marco da Era VI é o Controlador Aeroespacial. Todos os ingredientes existem na Terra, então não há como ficar preso esperando uma peça de outro planeta.",
                    "Use a rota do Mekanism ou a de Extreme Reactors, Powah e PneumaticCraft. As duas também pedem Controladores Industriais e chapas de aço.",
                    "Um controlador vai para a NASA Workbench, onde os foguetes são montados. Outro será usado no Farol Orbital, então planeje fabricar dois.",
                    "O marco abre a Era VII para a equipe: foguetes Tier 2 a 4, Dark Matter e o Vector Thruster para naves físicas.",
                ],
                [make_item_task("era_6", "ascension:aerospace_controller")],
                deps=["era_5"],
                rewards=[
                    *make_stage_rewards("era_6", "ascension:era_7"),
                    make_xp_reward("era_6", 400),
                    make_table_reward("era_6", "kit_exploracao", "choice"),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA VII ---
            quest(
                "era_7", 20.5, 0.0,
                "Era VII · Espacial",
                "Pise na Lua e traga amostras espaciais à base",
                [
                    "Viaje à Lua com um foguete Tier 1 e fabrique o Farol Orbital. A receita rende dois faróis.",
                    "Rota lunar: Desh, Amostras Lunares e Powah Spirited Crystals. Rota marciana: Ostrum, Amostras Marcianas e Atomic Alloy. As duas usam um Controlador Aeroespacial.",
                    "Com uma amostra em casa, Desh e Ostrum passam a ter receita na base, e a amostra volta para a grade. Leve combustível de sobra para o retorno.",
                    "O marco abre a Era VIII: foguetes Tier 5 a 7, Red Matter, equipamentos Wyvern e o Warp Drive do CosmoWarp. Guarde o segundo farol para o fim da campanha.",
                ],
                [
                    make_dimension_task("era_7_moon", "ad_astra:moon", "Visitar a Lua"),
                    make_item_task("era_7", "ascension:orbital_beacon"),
                ],
                deps=["era_6"],
                rewards=[
                    *make_stage_rewards("era_7", "ascension:era_8"),
                    make_xp_reward("era_7", 500),
                    make_table_reward("era_7", "kit_exploracao", "choice"),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA VIII ---
            quest(
                "era_8", 23.5, 0.0,
                "Era VIII · Interplanetária",
                "Calorite + Draconic Wyvern + Computação de Alta Densidade",
                [
                    "Fabrique o Núcleo Quântico. A receita rende dois e junta Calorite, Wyvern Cores, um Farol Orbital e circuitos avançados.",
                    "Os circuitos podem ser Ultimate Control Circuits, do Mekanism, ou Digital Circuits, do Modern Industrialization. Calorite vem de Vênus ou Mercúrio.",
                    "O Farol Orbital é consumido. Se você só tem um, faça outro lote antes, porque a Era X também pede um.",
                    "O marco abre a Era IX: Awakened Cores, foguetes Tier 8 a 10 e o Hyper Drive do CosmoWarp.",
                ],
                [make_item_task("era_8", "ascension:quantum_core")],
                deps=["era_7"],
                rewards=[
                    *make_stage_rewards("era_8", "ascension:era_9"),
                    make_xp_reward("era_8", 650),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA IX ---
            quest(
                "era_9", 26.5, 0.0,
                "Era IX · Cósmica",
                "Matriz Cósmica",
                [
                    "A Matriz Cósmica junta quatro frentes: antimatéria ou compensador quântico, Draconic, ProjectE e o Núcleo Quântico da era anterior.",
                    "Escolha entre o Antimatter Pellet do Mekanism e o Heisenberg Compensator do Oritech. O resto da receita é igual: Awakened Core, Red Matter e Núcleo Quântico.",
                    "O Awakened Core sai de uma fusão que rende dois. Guarde o segundo.",
                ],
                [make_item_task("era_9", "ascension:cosmic_matrix")],
                deps=["era_8"],
                rewards=[
                    *make_stage_rewards("era_9", "ascension:era_10"),
                    make_xp_reward("era_9", 800),
                ],
                shape="hexagon", size=1.3,
            ),
            # --- ERA X ---
            quest(
                "era_10", 29.5, 0.0,
                "Era X · Ascensão",
                "O Núcleo da Ascensão",
                [
                    "Indústria, oceano e espaço terminam aqui. Separe duas Ligas de Pressão, a Matriz Cósmica e um Farol Orbital.",
                    "Complete por um de dois caminhos: Chaotic Core com dois Awakened Draconium, ou Infinity Catalyst com dois lingotes de nêutron.",
                    "O Núcleo não se perde: ele volta para a grade quando você faz um lote de oito Infinity Ingots. Teste na bancada antes de automatizar.",
                    "Chegar aqui não encerra o mundo. Restam megaprojetos, planetas e uma história para terminar.",
                ],
                [make_item_task("era_10", "ascension:ascension_core")],
                deps=["era_9"],
                rewards=[
                    make_xp_reward("era_10", 1500),
                    make_item_reward("era_10", "minecraft:nether_star", 2, team_reward=True),
                ],
                shape="hexagon", size=1.5,
            ),
        ],
    }

    # Detailed paired Era Walkthrough Chapters (linked to the real Era Milestones via quest_links!)
    era_01_02 = {
        "filename": "era_01_02_pedra_metais",
        "title": "Eras I–II · Pedra e Metais",
        "subtitle": "Sobrevivência ágil, primeiras ligas e escolha da sua rota mecânica",
        "icon": "ascension:mechanical_assembly",
        "quest_links": [
            qlink("e12_link_e1", "era_1", 2.0, 0.0),
            qlink("e12_link_e2", "era_2", 8.0, 0.0),
        ],
        "quests": [
            quest(
                "e12_camp", 0, 0,
                "Primeiro Acampamento e Carvão",
                "Base segura, cama e iluminação básica",
                [
                    "Bancada, fornalha, cama e luz: com isso você passa a primeira noite e começa a fundir ferro.",
                    "Escolha um lugar com água corrente, pedra e espaço para crescer. A água move as primeiras rodas do Create, e o espaço evita mudar a fábrica depois.",
                    "Reivindique os chunks da base no FTB Chunks antes de sair para longe. Coloque a cama perto da saída da mina.",
                    "Próximo passo: minere ferro com o FTB Ultimine e faça a picareta que encerra a Era I.",
                ],
                [make_item_task("e12_camp", "minecraft:furnace")],
                rewards=[make_xp_reward("e12_camp", 40), make_item_reward("e12_camp", "minecraft:coal", 12)],
            ),
            quest(
                "e12_copper_iron", 4, -1.5,
                "Liga de Andesito",
                "A base de quase toda peça do Create",
                [
                    "Andesito com pepita de ferro ou de zinco vira Andesite Alloy na bancada comum. É o ingrediente de eixos, engrenagens e carcaças.",
                    "Depois do misturador, a mesma quantidade rende o dobro. Faça só o necessário no começo.",
                    "Zinco aparece perto do cobre, em profundidade média. Guarde: você vai precisar dele para o latão.",
                ],
                [make_item_task("e12_copper_iron", "create:andesite_alloy", 8)],
                deps=["era_1"],
                rewards=[make_xp_reward("e12_copper_iron", 60), make_item_reward("e12_copper_iron", "minecraft:andesite", 16)],
            ),
            quest(
                "e12_plates", 6, -1.5,
                "Chapas de Ferro e Latão (Create)",
                "Prensagem e fundição em bacia",
                [
                    "A Rota A precisa de chapas de ferro e de Brass Ingots. As chapas saem da Mechanical Press, uma para cada lingote; o latão sai do Mixer sobre um Blaze Burner aceso.",
                    "Misture cobre e zinco no Basin aquecido. Depois use um Brass Ingot em tronco descascado para fazer Brass Casing.",
                    "Se o Mixer não gira, confira o RPM: ele precisa de pelo menos 30. Se gira e não mistura, falta calor.",
                    "Prefere outra indústria? A rota logo abaixo usa Immersive Engineering, aço e bronze, e chega ao mesmo marco.",
                ],
                [make_item_task("e12_plates", "create:brass_ingot", 4)],
                deps=["e12_copper_iron"],
                rewards=[make_xp_reward("e12_plates", 75), make_item_reward("e12_plates", "create:shaft", 8)],
            ),
            quest(
                "e12_ie_hammer", 4, 1.5,
                "Martelo do Engenheiro",
                "Ferramenta que constrói máquinas grandes",
                [
                    "Monte os blocos na forma certa e clique com o martelo: eles viram uma máquina só. É assim que nascem o Coke Oven e o Blast Furnace.",
                    "Na bancada, ele bate lingotes em chapas. Serve até você ter uma prensa.",
                    "O Engineer's Manual mostra cada estrutura em 3D, camada por camada. Faça o livro junto com o martelo.",
                ],
                [make_item_task("e12_ie_hammer", "immersiveengineering:hammer")],
                deps=["era_1"],
                rewards=[make_xp_reward("e12_ie_hammer", 60), make_item_reward("e12_ie_hammer", "minecraft:iron_ingot", 4)],
            ),
            quest(
                "e12_steel_bronze", 6, 1.5,
                "Aço",
                "Qualquer mod serve",
                [
                    "Aço de um mod vale nas receitas dos outros. Escolha o caminho mais perto: Crude Blast Furnace do Immersive Engineering, Infuser do Mekanism, forno a vapor do Modern Industrialization ou TFMG.",
                    "O primeiro lote sai mais barato no Immersive Engineering, que não usa eletricidade.",
                    "Se o JEI mostrar vários lingotes iguais, use o que a máquina entregar. As receitas aceitam a família inteira.",
                ],
                [make_item_task("e12_steel_bronze", "mekanism:ingot_steel", 4)],
                deps=["e12_ie_hammer"],
                rewards=[make_xp_reward("e12_steel_bronze", 75), make_table_reward("e12_steel_bronze", "pecas_engenharia", "random")],
            ),
            quest(
                "e12_side_explore", 5, 3.0,
                "Projetos Livres Desde a Era I–II",
                "Magia, Fazenda, Fósseis e Decoração já estão abertos!",
                [
                    "Lembrete: você não precisa ficar preso só à mineração. Desde as Eras I e II você já pode:",
                    "- Cozinhar refeições do Farmer's Delight para melhorar vida e saturação.",
                    "- Escavar fósseis/âmbar para o Projeto Genesis (Jurassic Reborn).",
                    "- Iniciar feitiços no Ars Nouveau ou Iron's Spells e decorar sua base com Chipped, FramedBlocks e Macaw's."
                ],
                [make_checkmark_task("e12_side_explore", "Conheci as atividades paralelas liberadas cedo")],
                deps=["era_1"],
                rewards=[make_xp_reward("e12_side_explore", 40), make_table_reward("e12_side_explore", "pacote_decoracao", "random")],
                icon="chipped:carpenters_table", shape="heart", optional=True,
            ),
        ],
    }

    era_03_04 = {
        "filename": "era_03_04_mecanica_eletrica",
        "title": "Eras III–IV · Mecânica e Elétrica",
        "subtitle": "Da força cinética (SU) à eletricidade (FE), máquinas e Pedra Filosofal",
        "icon": "ascension:electrical_core",
        "quest_links": [
            qlink("e34_link_e2", "era_2", 0.0, 0.0),
            qlink("e34_link_e3", "era_3", 4.0, 0.0),
            qlink("e34_link_e4", "era_4", 8.0, 0.0),
        ],
        "quests": [
            quest(
                "e34_su_to_fe", 2, -1.5,
                "Ponte Cinética → Elétrica",
                "Converta torque do Create em FE ou monte geradores FE",
                [
                    "O Núcleo Elétrico pede um gerador de verdade na receita. Escolha a rota pelo que sua base já tem.",
                    "Com Create, faça a Rolling Mill, os fios de cobre e o Alternator. Com Immersive Engineering, ligue um Dynamo a uma roda d'água ou moinho; o Powah entra com a Dielectric Casing.",
                    "Esta missão confere a Dielectric Casing, peça da rota industrial que também abre os geradores do Powah. Quem segue só com Create pode deixá-la para depois.",
                    "Antes de seguir, ligue uma máquina e veja se a energia se mantém. Gerador que não acompanha uma máquina não vai sustentar a Era IV.",
                ],
                [make_item_task("e34_su_to_fe", "powah:dielectric_casing")],
                deps=["era_2"],
                rewards=[make_xp_reward("e34_su_to_fe", 75), make_item_reward("e34_su_to_fe", "minecraft:redstone", 16)],
            ),
            quest(
                "e34_vehicles_early", 2, 1.5,
                "Primeiros Veículos e Expedições",
                "Terra, água e ar antes do espaço",
                [
                    "Com latão e rotação prontos, já dá para sair da base por terra, água ou ar. Cada veículo resolve uma viagem diferente.",
                    "Barco para arquipélagos, carro para rotas repetidas entre mina e base, dirigível para carregar baús e pousar em qualquer clareira. Comece pelo que combina com o terreno ao redor.",
                    "Use só motores do Create nesta fase. Propulsores de foguete e motores de aço ficam para a Era VI. Veja os capítulos de Engenharia Create & Veículos.",
                ],
                [make_checkmark_task("e34_vehicles_early", "Conheci os capítulos de veículos da Era III")],
                deps=["era_2"],
                rewards=[make_xp_reward("e34_vehicles_early", 50)],
                icon="aeronautics:andesite_propeller", shape="diamond", optional=True,
            ),
            quest(
                "e34_tech_choice", 6, -1.5,
                "Três Rotas Elétricas na Era IV",
                "Mekanism, Modern Industrialization ou Oritech + Ender IO",
                [
                    "Escolher seu mod industrial principal da Era IV.",
                    "- Rota A (Mekanism): Metallurgic Infuser + Enrichment Chamber + Advanced Control Circuit.",
                    "- Rota B (Modern Industrialization): máquinas a vapor evoluindo para Electronic Circuit e Advanced Machine Hull.",
                    "- Rota C (Oritech + Ender IO): Foundry/Assembler + Processing Unit + Double-Layer Capacitor.",
                    "Dica: todas levam ao mesmo Processador Digital!"
                ],
                [make_checkmark_task("e34_tech_choice", "Escolhi minha rota elétrica para a Era IV")],
                deps=["era_3"],
                rewards=[make_xp_reward("e34_tech_choice", 60)],
                icon="mekanism:steel_casing", shape="gear",
            ),
            quest(
                "e34_philo_stone", 6, 1.5,
                "Pedra Filosofal",
                "A alquimia começa na Era IV",
                [
                    "A receita do pack pede redstone, glowstone, diamante e um Núcleo Elétrico. Ela abre a parte de transmutação do ProjectE.",
                    "Com a pedra na mão você troca blocos no mundo, como pedra por grama, e usa uma bancada portátil. As teclas estão em Controles, na seção ProjectE.",
                    "Ela não se gasta. Guarde, porque também entra na Mesa de Transmutação.",
                ],
                [make_item_task("e34_philo_stone", "projecte:philosophers_stone")],
                deps=["era_3"],
                rewards=[make_xp_reward("e34_philo_stone", 125)],
                optional=True,
            ),
        ],
    }

    era_05_06 = {
        "filename": "era_05_06_digital_nuclear",
        "title": "Eras V–VI · Digital e Nuclear",
        "subtitle": "Autocrafting, energia de alta densidade e preparação 100% terrestre para o espaço",
        "icon": "ascension:aerospace_controller",
        "quest_links": [
            qlink("e56_link_e4", "era_4", 0.0, 0.0),
            qlink("e56_link_e5", "era_5", 4.0, 0.0),
            qlink("e56_link_e6", "era_6", 8.0, 0.0),
        ],
        "quests": [
            quest(
                "e56_digital_net", 2, -1.5,
                "Chega de Baús: Rede Digital",
                "Escolha Applied Energistics 2 ou Refined Storage",
                [
                    "Centralizar seus itens e preparar o autocrafting antes de entrar na Era Nuclear.",
                    "Por quê: a partir da Era V, receitas combinam ligas, circuitos e fluidos de vários mods. Ter uma rede AE2 ou RS economiza horas de busca em baús.",
                    "Dica: siga o tutorial completo passo a passo no capítulo 'Redes Digitais · AE2 & RS'."
                ],
                [make_checkmark_task("e56_digital_net", "Planejei minha rede digital AE2 ou RS")],
                deps=["era_4"],
                rewards=[make_xp_reward("e56_digital_net", 75)],
                icon="ae2:crafting_terminal", shape="gear",
            ),
            quest(
                "e56_transmutation", 2, 1.5,
                "Mesa de Transmutação",
                "Troque excesso por falta",
                [
                    "Cada item comum tem um valor chamado EMC. A mesa aprende um item, guarda o valor dele e devolve outro equivalente.",
                    "A receita usa pedra, obsidiana, a Pedra Filosofal e um Processador Digital.",
                    "Peças de era, metais espaciais, Draconic e Avaritia têm valor zero de propósito: a mesa poupa mineração, mas não pula a engenharia.",
                ],
                [make_item_task("e56_transmutation", "projecte:transmutation_table")],
                deps=["era_4"],
                rewards=[make_xp_reward("e56_transmutation", 150)],
                optional=True,
            ),
            quest(
                "e56_nuclear_prep", 6, -1.5,
                "Energia de Alta Densidade (Era VI)",
                "Fissão Mekanism OU Extreme Reactors + Powah + PneumaticCraft",
                [
                    "Escolher sua rota energética para fabricar o Controlador Aeroespacial.",
                    "Rota A (Mekanism): Fission Reactor Casing + Elite Control Circuit + Industrial Controller + chapas de aço.",
                    "Rota B (Alternativa limpa): Extreme Reactors Basic Controller + Powah Niotic Crystal + PneumaticCraft PCB + Industrial Controller + chapas de aço.",
                    "Importante: você NÃO precisa montar um megareator nuclear perigoso antes do primeiro foguete!"
                ],
                [make_checkmark_task("e56_nuclear_prep", "Escolhi minha rota energética da Era VI")],
                deps=["era_5"],
                rewards=[make_xp_reward("e56_nuclear_prep", 100)],
                icon="bigreactors:basic_reactorcontroller", shape="gear",
            ),
            quest(
                "e56_nasa_workbench", 10, 0.0,
                "Mesa da NASA (NASA Workbench)",
                "A porta de entrada do programa espacial, ainda em terra",
                [
                    "A NASA Workbench monta todos os foguetes do Ad Astra e do Ad Astra: Planets. É aqui que o programa espacial começa.",
                    "A receita usa um Controlador Aeroespacial, chapas de aço, redstone e uma bancada comum. A missão entrega uma Launch Pad de presente.",
                    "Se a bancada recusa a montagem, compare a posição das peças com o JEI: ela aceita cada item em um espaço fixo.",
                    "Próximo passo: combustível, traje e oxigênio, no capítulo Ad Astra · Primeiro Foguete, Lua e Marte.",
                ],
                [make_item_task("e56_nasa_workbench", "ad_astra:nasa_workbench")],
                deps=["era_6"],
                rewards=[make_xp_reward("e56_nasa_workbench", 250), make_item_reward("e56_nasa_workbench", "ad_astra:launch_pad", 1)],
                shape="diamond", size=1.15,
            ),
        ],
    }

    era_07_08 = {
        "filename": "era_07_08_espacial_interplanetaria",
        "title": "Eras VII–VIII · Espaço e Interplanetária",
        "subtitle": "Lua, Marte, automação pós-descoberta, Calorite e Draconic Wyvern",
        "icon": "ascension:orbital_beacon",
        "quest_links": [
            qlink("e78_link_e6", "era_6", 0.0, 0.0),
            qlink("e78_link_e7", "era_7", 5.0, 0.0),
            qlink("e78_link_e8", "era_8", 10.0, 0.0),
        ],
        "quests": [
            quest(
                "e78_lunar_sample", 2.5, -1.5,
                "Amostra Lunar",
                "Traga a Lua para a oficina",
                [
                    "A amostra aparece em baús lunares. Também dá para fazer uma com pedra lunar, desh e aço.",
                    "Na base, uma receita usa a amostra com aço e ouro para produzir quatro lingotes de desh. A amostra volta para você.",
                    "Procure por desh no JEI e veja a receita que mostra a amostra. É ela que permite automatizar sem viajar.",
                ],
                [make_item_task("e78_lunar_sample", "ascension:lunar_sample")],
                deps=["era_6"],
                rewards=[make_xp_reward("e78_lunar_sample", 200)],
            ),
            quest(
                "e78_martian_sample", 2.5, 1.5,
                "Amostra Marciana e Ostrum",
                "Rota alternativa via Marte para o Farol Orbital",
                [
                    "Explorar Marte (Foguete Tier 2), minerar Ostrum e obter uma Amostra Marciana via craft ou baús do Templo de Marte.",
                    "Automação pós-descoberta: assim como a Amostra Lunar, a Amostra Marciana libera a síntese automatizada de 4x Ostrum na sua base mantendo a amostra intacta."
                ],
                [make_item_task("e78_martian_sample", "ascension:martian_sample")],
                deps=["era_6"],
                rewards=[make_xp_reward("e78_martian_sample", 225)],
                optional=True,
            ),
            quest(
                "e78_calorite", 7.5, -1.5,
                "Calorite",
                "O metal que só Vênus tem",
                [
                    "O calorite entra no Núcleo Quântico da Era VIII e no foguete Tier 4. Ele nasce no subsolo de Vênus.",
                    "Vá com o Tier 3 e o traje de netherite. Um abrigo cavado no chão protege da chuva ácida.",
                    "Quatro lingotes bastam para o marco. O foguete pede bem mais, então encha a carga.",
                ],
                [make_item_task("e78_calorite", "ad_astra:calorite_ingot", 4)],
                deps=["era_7"],
                rewards=[make_xp_reward("e78_calorite", 250)],
            ),
            quest(
                "e78_wyvern", 7.5, 1.5,
                "Wyvern Core",
                "A primeira fusão do Draconic",
                [
                    "O draconium aparece no End e, em menor quantidade, no fundo do mundo e no Nether. Funda e faça o núcleo básico primeiro.",
                    "O Wyvern Core é a peça que transforma injetores e equipamentos do Draconic no segundo nível.",
                    "O capítulo do Draconic mostra a montagem da bancada de fusão com injetores em volta.",
                ],
                [make_item_task("e78_wyvern", "draconicevolution:wyvern_core")],
                deps=["era_7"],
                rewards=[make_xp_reward("e78_wyvern", 300)],
            ),
        ],
    }

    era_09_10 = {
        "filename": "era_09_10_cosmica_ascensao",
        "title": "Eras IX–X · Cósmica e Ascensão",
        "subtitle": "Antimatéria, Draconic Awakened/Chaotic, Liga de Pressão e Núcleo da Ascensão",
        "icon": "ascension:cosmic_matrix",
        "quest_links": [
            qlink("e910_link_e8", "era_8", 0.0, 0.0),
            qlink("e910_link_e9", "era_9", 5.0, 0.0),
            qlink("e910_link_e10", "era_10", 10.0, 0.0),
        ],
        "quests": [
            quest(
                "e910_cosmic_routes", 2.5, -1.5,
                "Duas Rotas para a Matriz Cósmica",
                "Antimatéria (Mekanism) OU Heisenberg Compensator (Oritech)",
                [
                    "Preparar o componente exótico da Era IX escolhendo a linha que você mais gostou.",
                    "- Rota A (Mekanism): Polonium → SPS (Supercritical Phase Shifter) → Pellet of Antimatter.",
                    "- Rota B (Oritech): Acelerador de Partículas / Atomic Forge → Heisenberg Compensator.",
                    "Escolha só um componente exótico. Combine-o com 1 Quantum Core, 2 Awakened Cores, 2 lingotes de Calorite e 1 Red Matter. Reserve o segundo Quantum Core para a Extreme Crafting Table."
                ],
                [make_checkmark_task("e910_cosmic_routes", "Escolhi minha rota da Era IX (Antimatéria ou Oritech)")],
                deps=["era_8"],
                rewards=[make_xp_reward("e910_cosmic_routes", 150)],
                icon="mekanism:pellet_antimatter", shape="gear",
            ),
            quest(
                "e910_awakened", 2.5, 1.5,
                "Awakened Core e Red Matter",
                "As duas energias da Matriz",
                [
                    "A fusão usa uma Nether Star no centro, dois Wyvern Cores, quatro Awakened Draconium e dois calorites, com oito injetores do nível Wyvern e 8 milhões de FE. Saem dois núcleos.",
                    "A Red Matter do ProjectE tem uma receita do pack com Dark Matter, Aeternalis Fuel e ostrum. Ela rende duas por vez.",
                    "Carregue os injetores antes de começar. Se a energia faltar, a fusão só demora mais.",
                ],
                [
                    make_item_task("e910_aw_core", "draconicevolution:awakened_core"),
                    make_item_task("e910_red_m", "projecte:red_matter"),
                ],
                deps=["era_8"],
                rewards=[make_xp_reward("e910_awakened", 350)],
            ),
            quest(
                "e910_pressure_alloy", 7.5, -1.5,
                "Liga de Pressão",
                "O oceano na receita final",
                [
                    "A liga usa um Catalisador Abissal e chapas de aço, latão e chumbo. O Núcleo da Ascensão pede duas.",
                    "O catalisador sai de baús do oceano. Sem sorte, fabrique com Oxygene Diffuser, coração do mar e concha de náutilo.",
                    "Boa hora para visitar a Base de Pesquisa Abissal, que tem a melhor chance.",
                ],
                [make_item_task("e910_pressure_alloy", "ascension:pressure_alloy", 2)],
                deps=["era_9"],
                rewards=[make_xp_reward("e910_pressure_alloy", 350)],
            ),
            quest(
                "e910_endgame_choice", 7.5, 1.5,
                "Rota Final: Chaotic Core OU Infinity Catalyst",
                "Dois caminhos atingíveis para o Núcleo da Ascensão",
                [
                    "Decidir o catalisador final da Era X.",
                    "Combate: prepare escudo e capacitor para o Chaos Guardian. Use os fragmentos do caos na fusão de nível Draconic indicada pelo JEI. Reserve 2 lingotes despertos para a montagem final.",
                    "Indústria: use o segundo Quantum Core para construir a mesa extrema. Com 4 Neutron Piles faça dois lotes de 4 lingotes. Use 4 na mesa extrema e reserve 2 para o núcleo. Singularidades são opcionais.",
                    "Combine com Pressure Alloy, Cosmic Matrix e Orbital Beacon para concluir a Era X!"
                ],
                [make_checkmark_task("e910_endgame_choice", "Escolhi minha rota final da Era X")],
                deps=["era_9"],
                rewards=[make_xp_reward("e910_endgame_choice", 200)],
                icon="avaritia:crystal_matrix_ingot", shape="diamond",
            ),
        ],
    }

    return [era_mvp, era_01_02, era_03_04, era_05_06, era_07_08, era_09_10]
