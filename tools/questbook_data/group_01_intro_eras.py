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
                    "Objetivo: conhecer a proposta do modpack e como navegar pelo livro de missões.",
                    "Por quê: o Project Ascension organiza o progresso em 10 Eras flexíveis com rotas alternativas (OR). Você nunca precisa dominar todos os mods — escolha o estilo de engenharia, exploração ou magia que preferir.",
                    "Como usar o livro: siga o grupo 'Campanha Principal — Dez Eras' para avançar de era e consulte os capítulos temáticos sempre que quiser aprender um mod sem depender de wiki externa.",
                    "Regra anti-frustração: decoração, mochilas, FTB Ultimine, exploração básica e dimensões vanilla ficam livres desde o começo. Próximo passo: organize sua equipe e conheça o JEI."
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
                    "Objetivo: configurar sua equipe (ou jogar solo com a mesma progressão).",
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
                    "Objetivo: entender proteção de terreno (Claims) e carregamento forçado (Force-Load).",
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
                    "Objetivo: usar o FTB Ultimine para acelerar coleta sem grind desnecessário.",
                    "Passos: segure a tecla configurada de Ultimine (padrão '`', configurável em Controles → FTB Ultimine com auxílio do mod Controlling) enquanto mina um bloco compatível. Use Shift + roda do mouse para trocar o formato (veia, túnel 1x2, escada).",
                    "Diagnóstico: consome durabilidade da ferramenta e um pouco de fome proporcional aos blocos quebrados. Verifique na tela se aparece 'Ultimine: Active' antes de quebrar.",
                    "Próximo passo: fabrique uma mochila para carregar toda essa coleta."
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
                    "Objetivo: dominar as 4 teclas que resolvem 90% das dúvidas dentro do jogo.",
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
                "Mochila Modular (Sophisticated Backpacks)",
                "Carregue inventário extra, bancada e imã nas costas",
                [
                    "Objetivo: fabricar sua primeira Mochila (Backpack).",
                    "Por quê: com tantos mods, minérios e ferramentas, o inventário vanilla enche em minutos. A mochila do Sophisticated Backpacks pode ser equipada no slot de Curios (costas) e aberta com uma tecla dedicada.",
                    "Dica JEI: procure 'sophisticatedbackpacks:backpack' e evolua depois para Iron/Gold/Diamond Backpack. Upgrades como Magnet Upgrade, Feeding Upgrade e Crafting Upgrade transformam sua exploração.",
                    "Próximo passo: organize a base com Sophisticated Storage ou Functional Storage."
                ],
                [make_item_task("intro_backpack", "sophisticatedbackpacks:backpack")],
                deps=["intro_ftb_ultimine"],
                rewards=[make_xp_reward("intro_backpack", 75), make_table_reward("intro_backpack", "suprimentos_basicos", "random")],
            ),
            quest(
                "intro_storage_early", 6, 0,
                "Armazenamento Inicial (Storage & Drawers)",
                "Organize itens antes de chegar às redes digitais AE2/RS",
                [
                    "Objetivo: montar gavetas compactas (Functional Storage) ou baús aprimoráveis (Sophisticated Storage).",
                    "Por quê: gavetas do Functional Storage armazenam milhares de unidades de um mesmo item (pedra, ferro, carvão) com controle centralizado por Storage Controller — e mais tarde conectam direto no AE2 ou Refined Storage via Storage Bus!",
                    "Dica JEI: pesquise 'functionalstorage:oak_1' ou 'sophisticatedstorage:barrel'. Use a Linking Tool para vincular gavetas ao controlador.",
                    "Próximo passo: prepare bússolas e Waystones para explorar sem se perder."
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
                    "Objetivo: fabricar a Nature's Compass (e depois a Explorer's Compass).",
                    "Por quê: o mundo tem 253 biomas e 540 estruturas registradas. Em vez de andar horas ao acaso procurando um bioma específico ou uma ruína, clique com o botão direito com a bússola para pesquisar o destino.",
                    "Dica JEI: pesquise 'naturescompass:naturescompass' para biomas e 'explorerscompass:explorerscompass' para estruturas (dungeons, monumentos, laboratórios).",
                    "Próximo passo: use Waystones para conectar pontos importantes já visitados."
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
                    "Objetivo: fabricar ou encontrar uma Waystone (ou Warp Stone).",
                    "Por quê: o Project Ascension valoriza viagens com veículos, navios, aviões e foguetes na ida — e oferece Waystones para conveniência depois que você já conquistou o local.",
                    "Passos: clique com o botão direito em qualquer Waystone encontrada em vilas para ativá-la, ou fabrique sua própria Waystone com uma Warp Stone.",
                    "Próximo passo: proteja seus itens ao morrer com o Corpse e avance para a Era I!"
                ],
                [make_item_task("intro_waystones", "waystones:waystone")],
                deps=["intro_compasses"],
                rewards=[make_xp_reward("intro_waystones", 100), make_item_reward("intro_waystones", "minecraft:ender_pearl", 2)],
            ),
            quest(
                "intro_corpse_security", 6, -1.5,
                "Corpse, Mapa Xaero & Segurança de Base",
                "Recupere seu inventário com segurança e proteja cofres",
                [
                    "Objetivo: conhecer a recuperação de itens após morte e opções de segurança.",
                    "Corpse: ao morrer, seus itens ficam seguros no seu corpo sem desaparecer rapidamente. O mod também registra o histórico de mortes no menu do Corpse e marca o ponto no Xaero's Minimap/World Map (tecla 'M').",
                    "SecurityCraft: caso queira portas com senha, câmeras ou blocos reforçados na sua base ou parque, pesquise '@securitycraft' no JEI — liberado para construção sem travar eras.",
                    "Próximo passo: abra o capítulo 'Glossário Técnico & Performance' ou siga direto para 'Mapa Geral das Dez Eras'!"
                ],
                [make_checkmark_task("intro_corpse_security", "Entendi o Corpse, Xaero's Map e SecurityCraft")],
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
                "Velocidade (RPM) vs Capacidade de Torque (SU)",
                [
                    "O que é RPM: rotações por minuto — determina quão RÁPIDO uma máquina do Create opera.",
                    "O que é SU (Stress Units): é o 'torque' disponível na rede cinética. Cada gerador (Water Wheel, Windmill, Steam Engine) produz uma capacidade de SU; cada máquina consome (impacto × RPM) de SU.",
                    "Diagnóstico de 'Overstressed': se a rede travar com fumaça, significa que o consumo de SU superou a capacidade dos geradores. Solução: adicione mais geradores (ex.: Large Water Wheels ou Steam Engine) ou reduza o RPM temporariamente usando engrenagens (Small → Large Cogwheel divide o RPM por 2)."
                ],
                [make_checkmark_task("gloss_su_rpm", "Entendi SU, RPM e Overstressed")],
                deps=["gloss_fe"],
                rewards=[make_xp_reward("gloss_su_rpm", 30)],
                icon="create:stressometer", shape="octagon",
            ),
            quest(
                "gloss_pressure", 4, 0,
                "Pressão (Bar) · PneumaticCraft",
                "Ar comprimido — eficiência e risco de explosão",
                [
                    "O que é pressão (bar): o PneumaticCraft usa ar comprimido gerado por compressores (Air Compressor) e transportado por Pressure Tubes.",
                    "Regra de ouro: tubos básicos suportam até 5,0 bar; tubos avançados até 20,0 bar. Se a pressão passar do limite sem alívio, o tubo ou compressor explode!",
                    "Segurança obrigatória: sempre instale uma Safety Tube Module ou controle de redstone (Pressure Gauge Tube) para desligar o compressor antes do limite."
                ],
                [make_checkmark_task("gloss_pressure", "Entendi pressão (bar) e segurança no PneumaticCraft")],
                deps=["gloss_su_rpm"],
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
                deps=["gloss_pressure"],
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
                "Oxigênio no Mar vs Oxigênio no Espaço",
                "NÃO confunda Create Deep Seas com Ad Astra!",
                [
                    "Atenção técnica importante: Create Deep Seas (submarinos/oceano) e Ad Astra (foguetes/planetas) têm sistemas de oxigênio e proteção INDEPENDENTES.",
                    "No mar (Deep Seas): use Oxygene Diffuser, Ballast Tank, Diving Suit e Pressure Goggles do create_submarine.",
                    "No espaço (Ad Astra): use Space Suit, Oxygen Loader, Oxygen Distributor e combustível do ad_astra. Além disso, submarinos físicos (Sable) não cruzam dimensões — construa veículos ou bases localmente em cada planeta!"
                ],
                [make_checkmark_task("gloss_oxygen_diff", "Entendi a diferença entre Deep Seas e Ad Astra")],
                deps=["gloss_unification"],
                rewards=[make_xp_reward("gloss_oxygen_diff", 30)],
                icon="ad_astra:space_helmet", shape="octagon",
            ),
            quest(
                "gloss_perf_lod", 4, 2,
                "Performance, Sodium, SSRD e Distant Horizons (LOD)",
                "Ajustes ideais para 16 GB de RAM (Mac Apple Silicon e Windows)",
                [
                    "Perfis do modpack: 'core' traz Sodium + SSRD (renderização otimizada sem LOD); 'visual' adiciona Distant Horizons (horizontes distantes em LOD); 'fallback' remove SSRD/DH caso surja incompatibilidade gráfica.",
                    "O que é LOD (Level of Detail): o Distant Horizons renderiza terreno muito distante em blocos simplificados com baixo custo de GPU, permitindo enxergar montanhas e oceanos a 64+ chunks de distância.",
                    "Recomendação para 16 GB RAM: aloque 8 GB de heap no launcher, 8 chunks de renderização normal, 5 de simulação e, no perfil visual, comece com 64 chunks de LOD em qualidade baixa (sem shaders)."
                ],
                [make_checkmark_task("gloss_perf_lod", "Li as recomendações de performance e LOD")],
                deps=["gloss_oxygen_diff"],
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
                deps=["gloss_perf_lod"],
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
        "subtitle": "Linha principal — todos os marcos, rotas OR e desbloqueios da equipe",
        "icon": "ascension:ascension_core",
        "quests": [
            # --- ERA I ---
            quest(
                "era_1", 0.0, 0.0,
                "Era I — Pedra: Primeiras Ferramentas",
                "Começo rápido sem grind primitivo",
                [
                    "Objetivo: obter sua primeira Picareta de Ferro (Iron Pickaxe).",
                    "Por quê: marca a saída da sobrevivência primitiva e libera a metalurgia avançada da Era II. Decoração, mochilas (Sophisticated Backpacks), FTB Ultimine e exploração básica ficam liberados desde o início.",
                    "Dica: use FTB Ultimine em veios de ferro e organize sua equipe no FTB Teams antes de concluir o marco.",
                    "Recompensa de equipe: desbloqueia a Era II (estágio ascension:era_2) para todos os membros da equipe. Próximo passo: abra o capítulo 'Eras I–II · Da Pedra à Metalurgia'."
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
                "Rota A (Era II): Metalurgia Create",
                "Caminho cinético (Andesite Alloy e Brass Casing)",
                [
                    "Objetivo: fabricar um Revestimento de Latão (Create Brass Casing).",
                    "Como fazer: monte força cinética com Water Wheel, use Mechanical Mixer + Blaze Burner (alimentado no Nether ou com Blaze Cake) para fundir Cobre + Zinco em Brass Ingot e aplique sobre troncos descascados.",
                    "Dica JEI: pesquise 'ascension:mechanical_assembly' para conferir a receita da Rota A (Create). Tutorial completo no capítulo 'Create · Energia Cinética'."
                ],
                [make_item_task("era_2_a", "create:brass_casing")],
                deps=["era_1"],
                rewards=[make_xp_reward("era_2_a", 75)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_2_route_industrial", 2.0, 1.75,
                "Rota B (Era II): Metalurgia Industrial",
                "Caminho IE/MI (Aço, Bronze e Iron Mechanical Component)",
                [
                    "Objetivo: fabricar um Componente Mecânico de Ferro (Immersive Engineering Iron Mechanical Component).",
                    "Por quê: permite avançar à Era III por engenharia pesada (Immersive Engineering / Modern Industrialization) sem exigir o Create.",
                    "Dica JEI: pesquise 'immersiveengineering:component_iron' e 'ascension:mechanical_assembly' para ver a receita da Rota B."
                ],
                [make_item_task("era_2_b", "immersiveengineering:component_iron")],
                deps=["era_1"],
                rewards=[make_xp_reward("era_2_b", 75)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_2", 3.5, 0.0,
                "Era II — Metais: Conjunto Mecânico",
                "Marco mecânico (aceita Rota A ou Rota B)",
                [
                    "Objetivo: fabricar 1 Conjunto Mecânico (ascension:mechanical_assembly).",
                    "Rotas alternativas: escolha a Rota A (Create: Brass Casing + Andesite Alloy + Brass Ingot) OU a Rota B (Industrial: Steel + Bronze + Iron Gear + IE Component Iron).",
                    "Recompensa de equipe: desbloqueia a Era III (ascension:era_3) — abrindo geração elétrica, veículos e máquinas mecânicas avançadas."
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
                "Rota A (Era III): Alternador Create",
                "Converta rotação cinética (SU) em energia elétrica (FE)",
                [
                    "Objetivo: fabricar um Alternador (createaddition:alternator).",
                    "Como funciona: acople o Alternador a um eixo giratório (Water Wheel, Windmill ou Steam Engine) para produzir FE continuamente e alimentar máquinas elétricas da Era IV.",
                    "Dica JEI: pesquise 'createaddition:alternator' e use Copper Spool + Rolling Mill para os fios."
                ],
                [make_item_task("era_3_a", "createaddition:alternator")],
                deps=["era_2"],
                rewards=[make_xp_reward("era_3_a", 100)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_3_route_ie", 5.5, 1.75,
                "Rota B (Era III): Dínamo Industrial",
                "Geração elétrica via Immersive Engineering / Powah",
                [
                    "Objetivo: fabricar um Dínamo Cinético (immersiveengineering:dynamo).",
                    "Como funciona: conecte uma roda d'água ou moinho de vento do Immersive Engineering ao Dynamo para gerar FE de forma limpa e constante.",
                    "Dica JEI: pesquise 'immersiveengineering:dynamo' e 'powah:dielectric_casing'."
                ],
                [make_item_task("era_3_b", "immersiveengineering:dynamo")],
                deps=["era_2"],
                rewards=[make_xp_reward("era_3_b", 100)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_3", 7.0, 0.0,
                "Era III — Mecânica: Núcleo Elétrico",
                "Marco elétrico — abre FE industrial e Alquimia inicial",
                [
                    "Objetivo: fabricar 1 Núcleo Elétrico (ascension:electrical_core).",
                    "Rotas alternativas: Rota A (Create Crafts & Additions: Alternator + Copper Spool + Electron Tube) OU Rota B (Immersive Engineering/Powah: Dynamo + LV Coil + Dielectric Casing).",
                    "Recompensa de equipe: desbloqueia a Era IV (ascension:era_4), incluindo a Pedra Filosofal (Philosopher's Stone) do ProjectE e as linhas elétricas do Mekanism, MI, Oritech e Ender IO."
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
                "Rota A (Era IV): Circuito Avançado Mekanism",
                "Processamento de minérios e ligas no Metallurgic Infuser",
                [
                    "Objetivo: fabricar um Circuito de Controle Avançado (mekanism:advanced_control_circuit).",
                    "Como fazer: infunda ferro com redstone no Metallurgic Infuser para criar Infused Alloy, faça o Basic Control Circuit com ósmio e combine-os para o Advanced Control Circuit.",
                    "Tutorial completo no capítulo 'Mekanism · Do Básico à Fissão'."
                ],
                [make_item_task("era_4_a", "mekanism:advanced_control_circuit")],
                deps=["era_3"],
                rewards=[make_xp_reward("era_4_a", 125)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_4_route_alt", 9.0, 1.75,
                "Rota B/C (Era IV): Oritech / Ender IO / MI",
                "Rotas industriais alternativas ao Mekanism",
                [
                    "Objetivo: fabricar uma Unidade de Processamento (oritech:processing_unit) — ou siga pelo Electronic Circuit do Modern Industrialization.",
                    "Por quê: a Era IV oferece TRÊS rotas completas no JEI para o Processador Digital (Mekanism, Modern Industrialization ou Oritech + Ender IO).",
                    "Dica extra: chips de telemetria (ascension:ancient_telemetry_chip) encontrados em ruínas oferecem uma receita bônus de atalho para 2x Processador Digital!"
                ],
                [make_item_task("era_4_b", "oritech:processing_unit")],
                deps=["era_3"],
                rewards=[make_xp_reward("era_4_b", 125)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_4", 10.5, 0.0,
                "Era IV — Elétrica: Processador Digital",
                "Marco digital — abre AE2, Refined Storage e Transmutação",
                [
                    "Objetivo: fabricar 1 Processador Digital (ascension:digital_processor).",
                    "Rotas alternativas: Rota A (Mekanism), Rota B (Modern Industrialization) OU Rota C (Oritech + Ender IO) — além do atalho opcional de exploração com Ancient Telemetry Chip.",
                    "Recompensa de equipe: desbloqueia a Era V (ascension:era_5), incluindo a Mesa de Transmutação (Transmutation Table) do ProjectE e automação digital completa."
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
                "Rota A (Era V): Controlador ME (AE2)",
                "Armazenamento digital com canais e autocrafting avançado",
                [
                    "Objetivo: fabricar um ME Controller (ae2:controller).",
                    "Por quê: expande sua rede AE2 de 8 canais (ad-hoc) para 32 canais por face, permitindo escalar drives, buses e Pattern Providers sem limite.",
                    "Tutorial passo a passo no capítulo 'Redes Digitais · AE2 & RS'."
                ],
                [make_item_task("era_5_a", "ae2:controller")],
                deps=["era_4"],
                rewards=[make_xp_reward("era_5_a", 150)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_5_route_rs", 12.5, 1.75,
                "Rota B (Era V): Controlador Refined Storage",
                "Rede digital direta sem gerenciamento de canais",
                [
                    "Objetivo: fabricar um Controller do Refined Storage (refinedstorage:controller).",
                    "Por quê: oferece armazenamento centralizado, Crafting Grid e autocrafting simples sem precisar planejar canais. Totalmente aceito para avançar à Era VI!"
                ],
                [make_item_task("era_5_b", "refinedstorage:controller")],
                deps=["era_4"],
                rewards=[make_xp_reward("era_5_b", 150)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_5", 14.0, 0.0,
                "Era V — Digital: Controlador Industrial",
                "Marco de automação — abre energia nuclear e engenharia aeroespacial",
                [
                    "Objetivo: fabricar 1 Controlador Industrial (ascension:industrial_controller).",
                    "Rotas alternativas: Rota A (AE2 Controller + Engineering Processor + Fluix) OU Rota B (Refined Storage Controller + Advanced Processor + Quartz Enriched Iron).",
                    "Recompensa de equipe: desbloqueia a Era VI (ascension:era_6), incluindo a NASA Workbench e o primeiro Foguete Tier 1!"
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
                "Rota A (Era VI): Reator de Fissão Mekanism",
                "Energia nuclear de alta densidade (100% terrestre)",
                [
                    "Objetivo: fabricar Revestimento de Reator de Fissão (mekanismgenerators:fission_reactor_casing).",
                    "Importante: você pode construir o primeiro foguete ANTES de ligar um megareator de fissão completo. O revestimento + Elite Control Circuit já habilitam o Controlador Aeroespacial pela Rota A."
                ],
                [make_item_task("era_6_a", "mekanismgenerators:fission_reactor_casing")],
                deps=["era_5"],
                rewards=[make_xp_reward("era_6_a", 175)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_6_route_reactors", 16.0, 1.75,
                "Rota B (Era VI): Extreme Reactors / Powah / PneumaticCraft",
                "Alternativa sem risco de radiação do Mekanism",
                [
                    "Objetivo: fabricar o Controlador Básico do Extreme Reactors (bigreactors:basic_reactorcontroller).",
                    "Por quê: combinado com Powah Niotic Crystal e PneumaticCraft PCB, oferece uma rota 100% segura e livre de vazamento radioativo para o Controlador Aeroespacial."
                ],
                [make_item_task("era_6_b", "bigreactors:basic_reactorcontroller")],
                deps=["era_5"],
                rewards=[make_xp_reward("era_6_b", 175)],
                shape="rsquare", optional=True,
            ),
            quest(
                "era_6", 17.5, 0.0,
                "Era VI — Nuclear: Controlador Aeroespacial",
                "Marco pré-espacial (100% terrestre — abre a NASA Workbench)",
                [
                    "Objetivo: fabricar 1 Controlador Aeroespacial (ascension:aerospace_controller).",
                    "Garantia anti-softlock: 100% dos ingredientes desta receita são obtidos na Terra. Este componente é usado para fabricar a NASA Workbench (ad_astra:nasa_workbench) e iniciar seu programa espacial.",
                    "Recompensa de equipe: desbloqueia a Era VII (ascension:era_7) — Lua, Marte, Dark Matter e foguetes Tiers 2–4."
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
                "Era VII — Espacial: Farol Orbital",
                "Pise na Lua e traga amostras espaciais à base",
                [
                    "Objetivo: viajar à Lua (ad_astra:moon) com um Foguete Tier 1 e fabricar o Farol Orbital (ascension:orbital_beacon).",
                    "Rotas alternativas: Rota Lunar (Desh + ascension:lunar_sample + Powah Spirited Crystal) OU Rota Marciana (Ostrum + ascension:martian_sample + Mekanism Atomic Alloy).",
                    "Automação pós-descoberta: depois de conquistar uma Amostra Lunar ou Marciana (craftável no planeta ou encontrada em baús de estruturas), você pode automatizar Desh e Ostrum na sua base sem consumir a amostra!",
                    "Recompensa de equipe: desbloqueia a Era VIII (ascension:era_8) — Sistema Solar exterior (foguetes T5–T7), Red Matter e Draconic Wyvern."
                ],
                [
                    make_dimension_task("era_7_moon", "ad_astra:moon", "Visitar a Lua (ad_astra:moon)"),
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
                "Era VIII — Interplanetária: Núcleo Quântico",
                "Calorite + Draconic Wyvern + Computação de Alta Densidade",
                [
                    "Objetivo: fabricar 1 Núcleo Quântico (ascension:quantum_core).",
                    "Rotas alternativas: Rota A (Mekanism Ultimate Control Circuit) OU Rota B (Modern Industrialization Digital Circuit), combinados com Calorite Ingot, Wyvern Core e Orbital Beacon.",
                    "Recompensa de equipe: desbloqueia a Era IX (ascension:era_9) — Antimatéria, Draconic Awakened/Chaotic e foguetes Tiers 8–10 (Urano, Netuno, Plutão e Éris)."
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
                "Era IX — Cósmica: Matriz Cósmica",
                "Antimatéria ou Oritech + Draconic Awakened + Red Matter",
                [
                    "Objetivo: fabricar 1 Matriz Cósmica (ascension:cosmic_matrix).",
                    "Rotas alternativas: Rota A (Mekanism Pellet of Antimatter) OU Rota B (Oritech Heisenberg Compensator), combinados com Draconic Awakened Core, ProjectE Red Matter e Quantum Core.",
                    "Recompensa de equipe: desbloqueia a Era X (ascension:era_10) — o estágio final da civilização cósmica e os artefatos de Re:Avaritia."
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
                "Era X — Ascensão: Núcleo da Ascensão",
                "Objetivo final atingível — união de indústria, oceanos, espaço e cosmos",
                [
                    "Objetivo: fabricar o Núcleo da Ascensão (ascension:ascension_core).",
                    "Reserve 2 Ligas de Pressão, a Matriz Cósmica e o segundo Farol Orbital. Complete com 1 Chaotic Core e 2 Awakened Draconium Ingots ou com 1 Infinity Catalyst e 2 Neutron Ingots.",
                    "Guarde o Núcleo. Ele retorna à grade quando você fabrica o lote de 8 Infinity Ingots. Use-o na bancada manual para conferir a devolução antes de automatizar.",
                    "Parabéns! Sua equipe completou a jornada da Era da Pedra à Civilização Cósmica."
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
                    "Objetivo: montar sua primeira bancada, fornalha e cama.",
                    "Dica: o Overworld usa Regions Unexplored (78 biomas). Assim que escolher um vale ou litoral agradável, faça claim dos chunks iniciais no FTB Chunks.",
                    "Próximo passo: mine ferro com FTB Ultimine e conclua o marco da Era I ao lado."
                ],
                [make_item_task("e12_camp", "minecraft:furnace")],
                rewards=[make_xp_reward("e12_camp", 40), make_item_reward("e12_camp", "minecraft:coal", 12)],
            ),
            quest(
                "e12_copper_iron", 4, -1.5,
                "Cobre, Zinco e Liga de Andesito",
                "Matéria-prima da engenharia Create",
                [
                    "Objetivo: reunir Andesite Alloy (create:andesite_alloy) — a base de quase toda engrenagem e máquina inicial do Create.",
                    "Como fazer: combine pepitas de ferro ou zinco com andesito na bancada (ou depois com 2x mais rendimento no Mechanical Mixer!).",
                    "Dica JEI: pesquise 'create:andesite_alloy' e aperte U para ver os blocos mecânicos iniciais."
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
                    "Objetivo: obter chapas de ferro (#c:plates/iron ou create:iron_sheet) e Brass Ingot.",
                    "Por quê: a Mechanical Press dobra o rendimento de chapas e o Mechanical Mixer + Blaze Burner produz Brass Ingot (Cobre + Zinco) para o Brass Casing da Rota A.",
                    "Dica: se preferir não usar Create agora, siga pela Rota B abaixo (Immersive Engineering / Bronze & Aço)."
                ],
                [make_item_task("e12_plates", "create:brass_ingot", 4)],
                deps=["e12_copper_iron"],
                rewards=[make_xp_reward("e12_plates", 75), make_item_reward("e12_plates", "create:shaft", 8)],
            ),
            quest(
                "e12_ie_hammer", 4, 1.5,
                "Martelo do Engenheiro e Forno de Coque",
                "Início da Rota B (Immersive Engineering)",
                [
                    "Objetivo: fabricar o Engineer's Hammer (immersiveengineering:hammer).",
                    "Por quê: além de montar estruturas multibloco do IE (Coke Oven, Blast Furnace) clicando com o botão direito, o martelo permite bater chapas metálicas manualmente na bancada desde cedo.",
                    "Dica JEI: pesquise 'immersiveengineering:cokebrick' e 'immersiveengineering:blastbrick' para produzir aço."
                ],
                [make_item_task("e12_ie_hammer", "immersiveengineering:hammer")],
                deps=["era_1"],
                rewards=[make_xp_reward("e12_ie_hammer", 60), make_item_reward("e12_ie_hammer", "minecraft:iron_ingot", 4)],
            ),
            quest(
                "e12_steel_bronze", 6, 1.5,
                "Aço e Bronze Unificados",
                "Ligas metálicas aceitas em toda a indústria",
                [
                    "Objetivo: produzir seus primeiros lingotes de Aço (mekanism:ingot_steel ou equivalente unificado).",
                    "Como conseguir: pelo Crude Blast Furnace do IE, pelo Metallurgic Infuser (Mekanism), pelo Steam Blast Furnace (MI) ou pelo Blast Furnace do TFMG — o Almost Unified unifica tudo na mesma tag #c:ingots/steel!",
                    "Próximo passo: fabrique o Conjunto Mecânico (ascension:mechanical_assembly) no marco da Era II à direita."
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
                    "Objetivo: preparar sua primeira geração estável de FE para o Núcleo Elétrico.",
                    "Rota A (Create): construa Rolling Mill + Copper Spool + Alternator (Create Crafts & Additions).",
                    "Rota B (IE/Powah): monte Kinetic Dynamo com Water Wheels do IE, ou um Furnator/Thermo Generator do Powah.",
                    "Próximo passo: conclua o Núcleo Elétrico (Era III) para abrir a Era IV."
                ],
                [make_item_task("e34_su_to_fe", "powah:dielectric_casing")],
                deps=["era_2"],
                rewards=[make_xp_reward("e34_su_to_fe", 75), make_item_reward("e34_su_to_fe", "minecraft:redstone", 16)],
            ),
            quest(
                "e34_vehicles_early", 2, 1.5,
                "Primeiros Veículos e Expedições (Era III)",
                "Aviões, carros Offroad e barcos antes mesmo do espaço",
                [
                    "Objetivo: lembrar que a Era III é o momento ideal para montar seu primeiro barco (High Seas), carro (Offroad) ou aeronave leve (Create Aeronautics).",
                    "Por quê: veículos transformam a busca por biomas, vilas, ilhas e ruínas em uma aventura real. Consulte os capítulos do Grupo 3 (Engenharia Create & Veículos)."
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
                    "Objetivo: escolher seu mod industrial principal da Era IV.",
                    "- Rota A (Mekanism): Metallurgic Infuser + Enrichment Chamber + Advanced Control Circuit.",
                    "- Rota B (Modern Industrialization): máquinas a vapor evoluindo para Electronic Circuit e Advanced Machine Hull.",
                    "- Rota C (Oritech + Ender IO): Foundry/Assembler + Processing Unit + Double-Layer Capacitor.",
                    "Dica: todas levam ao mesmo Processador Digital (ascension:digital_processor)!"
                ],
                [make_checkmark_task("e34_tech_choice", "Escolhi minha rota elétrica para a Era IV")],
                deps=["era_3"],
                rewards=[make_xp_reward("e34_tech_choice", 60)],
                icon="mekanism:steel_casing", shape="gear",
            ),
            quest(
                "e34_philo_stone", 6, 1.5,
                "Alquimia Desbloqueada: Pedra Filosofal",
                "Primeiro contato com o ProjectE balanceado",
                [
                    "Objetivo: fabricar a Pedra Filosofal (projecte:philosophers_stone), desbloqueada na Era IV.",
                    "Receita integrada: combina Redstone, Glowstone, Diamante e 1 Núcleo Elétrico (ascension:electrical_core).",
                    "Uso prático: transmutação rápida no mundo (tecla 'V'/'C' do ProjectE), bancada portátil e pré-requisito para a Mesa de Transmutação na Era V."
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
                    "Objetivo: centralizar seus itens e preparar o autocrafting antes de entrar na Era Nuclear.",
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
                "Mesa de Transmutação (Era V)",
                "Zero grind de blocos básicos mantendo o valor da engenharia",
                [
                    "Objetivo: fabricar a Transmutation Table (projecte:transmutation_table).",
                    "Receita integrada: usa Obsidian, Stone, Philosopher's Stone e 1 Processador Digital.",
                    "Lembrete: recursos comuns (pedra, tábuas, vidro, metais básicos) têm EMC; marcos de era, metais espaciais, Draconic e Avaritia têm EMC = 0."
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
                    "Objetivo: escolher sua rota energética para fabricar o Controlador Aeroespacial.",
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
                "A porta de entrada do programa espacial — 100% terrestre!",
                [
                    "Objetivo: fabricar a NASA Workbench (ad_astra:nasa_workbench) usando seu Controlador Aeroespacial.",
                    "Por quê: todos os foguetes do Ad Astra (e Ad Astra: Planets) são montados nesta bancada especial.",
                    "Próximo passo: abra o capítulo 'Ad Astra · Primeiro Foguete, Lua e Marte' para montar combustível, oxigênio, traje espacial e decolar!"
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
                "Amostra Lunar e Desh",
                "Conquiste a Lua e desbloqueie automação na base",
                [
                    "Objetivo: coletar Desh na Lua e obter uma Amostra Lunar (ascension:lunar_sample) — seja fabricando com Moon Stone + Desh + Aço ou encontrando em baús de vilas/dungeons lunares.",
                    "Automação pós-descoberta: com a Amostra Lunar em mãos, pesquise 'ad_astra:desh_ingot' no JEI — a receita 'automate_desh_from_sample' produz 4x Desh usando aço e ouro SEM consumir a amostra!"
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
                    "Objetivo: explorar Marte (Foguete Tier 2), minerar Ostrum e obter uma Amostra Marciana (ascension:martian_sample) via craft ou baús do Templo de Marte.",
                    "Automação pós-descoberta: assim como a Amostra Lunar, a Amostra Marciana libera a síntese automatizada de 4x Ostrum na sua base mantendo a amostra intacta."
                ],
                [make_item_task("e78_martian_sample", "ascension:martian_sample")],
                deps=["era_6"],
                rewards=[make_xp_reward("e78_martian_sample", 225)],
                optional=True,
            ),
            quest(
                "e78_calorite", 7.5, -1.5,
                "Calorite · Vênus e Mercúrio",
                "O metal térmico da Era Interplanetária",
                [
                    "Objetivo: obter Calorite Ingot (ad_astra:calorite_ingot) em Vênus ou Mercúrio (Foguete Tier 3 + Netherite Space Suit contra calor extremo).",
                    "Dica: o Calorite é essencial para o Núcleo Quântico (Era VIII) e para os foguetes Tier 4+ rumo a Glacio e ao Sistema Solar Exterior."
                ],
                [make_item_task("e78_calorite", "ad_astra:calorite_ingot", 4)],
                deps=["era_7"],
                rewards=[make_xp_reward("e78_calorite", 250)],
            ),
            quest(
                "e78_wyvern", 7.5, 1.5,
                "Despertar do Draconic: Wyvern Core",
                "Primeiros passos em Fusion Crafting",
                [
                    "Objetivo: fabricar um Wyvern Core (draconicevolution:wyvern_core).",
                    "Como fazer: minere Draconium no End (ou em planetas/dimensões compatíveis), monte o Fusion Crafting Core cercado por Crafting Injectors alimentados por FE e siga a receita no JEI.",
                    "Tutorial detalhado no capítulo 'Endgame · Draconic Evolution & Re:Avaritia'."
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
                    "Objetivo: preparar o componente exótico da Era IX escolhendo a linha que você mais gostou.",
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
                "Awakened Core & Red Matter",
                "Convergência de energia dracônica e alquimia avançada",
                [
                    "Objetivo: fabricar Awakened Core (draconicevolution:awakened_core) e Red Matter (projecte:red_matter).",
                    "Na Fusion Crafting, use uma Nether Star como catalisador, 2 Wyvern Cores, 4 Awakened Draconium Ingots e 2 Calorite Ingots. Oito injetores Wyvern ou superiores e 8 milhões de FE produzem os dois núcleos da matriz."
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
                "Liga de Pressão Abissal",
                "A contribuição dos oceanos para o Núcleo da Ascensão",
                [
                    "Objetivo: fabricar Liga de Pressão (ascension:pressure_alloy).",
                    "Como fazer: obtenha um Catalisador Abissal (ascension:abyssal_catalyst) em tesouros oceânicos (Ocean Monuments, Seven Seas, Underwater Village) OU pela receita craftável com Oxygene Diffuser + Heart of the Sea + Nautilus Shell, e combine com chapas de aço, latão e chumbo."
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
                    "Objetivo: decidir o catalisador final da Era X.",
                    "Combate — prepare escudo e capacitor para o Chaos Guardian. Use os fragmentos do caos na fusão de nível Draconic indicada pelo JEI. Reserve 2 lingotes despertos para a montagem final.",
                    "Indústria — use o segundo Quantum Core para construir a mesa extrema. Com 4 Neutron Piles faça dois lotes de 4 lingotes. Use 4 na mesa extrema e reserve 2 para o núcleo. Singularidades são opcionais.",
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
