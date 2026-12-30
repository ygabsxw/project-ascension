"""Fase 18: guias de magia, Projeto Genesis e combate.

Completa os capítulos antigos só onde faltava cobertura. Receitas, custos e efeitos citados foram lidos nos JARs do lock.
"""
from questbook_data.p18_common import N, tree_chapter


def _spells() -> list[dict]:
    return [
        # Ars Nouveau: criaturas ajudantes
        N("p18mg_ars1", "Um ladrão que trabalha", "Starbuncle: carregador de itens",
          """Starbuncles vivem em matas e adoram pepitas de ouro. Jogue uma perto dele: ele pega, some e deixa um Token. Quatro lingotes de ouro no Enchanting Apparatus transformam o Token em Charm.
          Use o Charm no chão para chamar o ajudante. Com a Dominion Wand, clique nele e no baú de destino; do baú de origem para ele, faça o contrário.
          Um bloco usado no Starbuncle vira o caminho preferido dele. Serve para evitar que ele passeie pela casa.""",
          "A:ars_nouveau:starby_charm|Obtenha o amuleto do Starbuncle", "mg_ars_app", "60;minecraft:gold_nugget*16", icon="ars_nouveau:starbuncle_charm"),
        N("p18mg_ars2", "Jardineira invisível", "Whirlisprig: madeira, sementes e flores",
          """Plante uma muda perto de um Whirlisprig selvagem e faça a árvore crescer. Ele deixa um Token, que vira Charm no aparato com Mageblooms, mudas e um diamante.
          Use o Charm em uma flor. A casa dele vai até 10 blocos em volta, e a produção cai em um baú encostado na flor.
          Ele produz o que existe por perto. Mais árvores dão mais troncos, e variedade deixa o humor melhor do que quantidade.""",
          "A:ars_nouveau:whirlisprig_charm|Obtenha o amuleto do Whirlisprig", "p18mg_ars1", "80;minecraft:bone_meal*16", icon="ars_nouveau:whirlisprig_charm"),
        N("p18mg_ars3", "Pastor de criaturas", "Drygmy: drops sem matar ninguém",
          """O Drygmy recolhe itens de animais e monstros próximos sem machucar. Use o Charm em Mossy Cobblestone para criar a casa dele.
          O alcance é de 10 blocos. Cada tipo diferente de criatura aumenta a felicidade, e criaturas presas em Containment Jars também contam.
          Cada ciclo gasta Source. Um curral pequeno com seis espécies rende mais que um lotado de vacas.""",
          "A:ars_nouveau:drygmy_charm|Obtenha o amuleto do Drygmy", "p18mg_ars1", "80;minecraft:lead*4", icon="ars_nouveau:drygmy_charm"),
        N("p18mg_ars4", "A bruxa que virou cozinheira", "Wixie: fabricação e poções automáticas",
          """Deixe uma bruxa com metade da vida ou menos e acerte Dispel nela. O Token vira Charm com muda, esmeralda, bancada e suporte de poções.
          Use o Charm em um caldeirão e depois o item que você quer. A Wixie escolhe os materiais nos baús próximos e gasta Source por fabricação.
          Para poções, deixe um Potion Jar vazio por perto. Cada preparo rende três doses.""",
          "A:ars_nouveau:wixie_charm|Obtenha o amuleto da Wixie", "p18mg_ars1", "100;minecraft:nether_wart*8", icon="ars_nouveau:wixie_charm"),
        N("p18mg_ars5", "Adega de poções", "Potion Jar e Potion Melder",
          """Um Potion Jar guarda cem doses e enche garrafas, frascos e até flechas. Ele é um Source Jar com Abjuration Essence.
          O Potion Melder junta duas poções em uma só. Ligue dois jarros de entrada com a Dominion Wand e, por último, o Melder ao jarro de saída.
          Agache e use a varinha no jarro para travar o tipo. Assim a Wixie não mistura poções.""",
          "ars_nouveau:potion_jar*3;ars_nouveau:potion_melder", "p18mg_ars4", "100;minecraft:glass_bottle*16"),
        # Ars Nouveau: rituais, torretas e viagem
        N("p18mg_ars6", "Braseiro de rituais", "Chuva, colheita e ilhas em uma tábua",
          """Cada ritual é uma tábua. Use-a no Ritual Brazier, acrescente reforços se quiser e clique com a mão vazia para começar.
          Bons primeiros rituais: Cloudshaping limpa o tempo, Harvest colhe em volta e Animal Summoning traz bichos do bioma.
          Depois de aceso não dá para voltar atrás, e a tábua é gasta. Um sinal de redstone pausa o ritual.""",
          "ars_nouveau:ritual_brazier;A:ars_nouveau:ritual_brazier|Prepare o braseiro", "mg_ars_app", "60;C:suprimentos_magia"),
        N("p18mg_ars7", "Torreta e prisma", "Feitiços que trabalham sozinhos",
          """A Basic Spell Turret lança um feitiço gravado quando recebe redstone. O Spell Prism desvia o projétil para o lado que ele aponta.
          Uma torreta com Break e outra com Smelt resolvem uma parede de minério. Com Harvest, uma torreta cuida de uma lavoura pequena.
          Torretas gastam Source, não a sua mana. As versões melhoradas gastam metade.""",
          "ars_nouveau:basic_spell_turret;ars_nouveau:spell_prism", "p11ma_03", "80;minecraft:redstone_block*2"),
        N("p18mg_ars8", "Portal de pedra", "Warp Scroll e moldura de Sourcestone",
          """Use o Warp Scroll agachado para gravar o lugar atual. Ele leva você de volta uma vez, dentro da mesma dimensão.
          Para um portal fixo, monte um retângulo de Sourcestone, deixe um Source Jar cheio ao lado e jogue o pergaminho gravado na moldura. Vale de 1 por 1 até 21 por 21.
          O portal só tem ida. Para voltar, construa outro do lado de lá.""",
          "ars_nouveau:warp_scroll*2;A:ars_nouveau:create_portal|Abra um portal", "p11ma_03", "100;minecraft:ender_pearl*4"),
        N("p18mg_ars9", "Olho no cristal", "Scry Crystal e Oculus",
          """O Scry Crystal mostra a vista de onde ele está. Leve um Blank Parchment até o cristal para gravar a posição.
          Coloque os pergaminhos em pedestais em volta do Scryer's Oculus e escolha qual câmera abrir.
          O cristal precisa estar em área carregada. É ótimo para vigiar recintos e plantações.""",
          "ars_nouveau:scryers_oculus;ars_nouveau:scryers_crystal*2", "p11ma_03", "80;minecraft:amethyst_shard*8"),
        N("p18mg_ars10", "Costura de fios", "Alteration Table e armadura mágica",
          """Fios são melhorias para as roupas do Ars. Vista a armadura no suporte da Alteration Table e encaixe os fios no painel.
          As vestes de Sorcerer protegem pouco e têm os melhores encaixes. As de Battlemage protegem mais e aceitam fios menores.
          Melhorar o nível da roupa no aparato abre mais encaixes, então não gaste fios caros cedo.""",
          "ars_nouveau:alteration_table;ars_nouveau:blank_thread", "p11ma_03", "80;minecraft:string*16"),
        N("p18mg_ars11", "Tocas dos Wilden", "Matilhas da noite",
          """Os Wilden rondam tocas em florestas; as de guardião ficam em lugares frios. O caçador chama lobos, o perseguidor ataca do alto e o defensor bate forte e devagar.
          Os espólios deles entram no Ritual of Wilden Tribute, que invoca a Quimera. Ela resiste ao frio e pede feitiços de nível 2.
          Derrubar a Quimera rende o Wilden Tribute, usado no livro de Arquimago.""",
          "S:ars_nouveau:hunter_wilden_den|Encontre uma toca de caçadores;~A:ars_nouveau:wilden_tribute|Obtenha um Wilden Tribute", "p18mg_ars6", "120;T:kit_exploracao", icon="ars_nouveau:wilden_tribute"),
        N("p18mg_ars12", "Aprendiz e Arquimago", "Os dois degraus do livro",
          """O livro de aprendiz pede três diamantes, obsidiana, dois blocos de quartzo e duas varas de blaze. Ele libera os glifos de nível 2.
          O de Arquimago é caro: Nether Star, Totem of Undying, três Ender Pearls, duas esmeraldas e um Wilden Tribute.
          Os glifos aprendidos continuam com você. Troque de livro sem medo.""",
          "ars_nouveau:apprentice_spell_book;~A:ars_nouveau:archmage_spell_book|Obtenha o livro de Arquimago", "p11ma_01", "150;minecraft:experience_bottle*8"),
        N("p18mg_ars13", "Companheiro no ombro", "Ritual of Binding e familiares",
          """O Ritual of Binding transforma uma criatura mágica próxima em Bound Script. Leia o pergaminho para ganhar o familiar.
          O Starbuncle dá velocidade, o Drygmy melhora o saque e a Wixie estica as poções. O Bookwyrm puxa itens e experiência.
          Chame pelo menu do livro de feitiços. Trocar de familiar deixa você enjoado por um tempo.""",
          "A:ars_nouveau:familiar|Invoque um familiar", "p18mg_ars6 p18mg_ars1", "100;C:suprimentos_magia", icon="ars_nouveau:ritual_binding"),

        # Iron's Spells
        N("p18mg_iron1", "Caldeirão de tintas", "Quatro tintas viram uma melhor",
          """O Alchemist Cauldron sobe a qualidade da tinta em proporção de quatro para um. Cobre faz Uncommon, ferro faz Rare, ouro faz Epic e ametista faz Legendary.
          Coloque as tintas, jogue o material e recolha com garrafas. O caldeirão leva Cinder Essence, que cai de Ancient Knights.
          Com o Create, garrafas de tinta também passam por Item Drain e Spout.""",
          "irons_spellbooks:alchemist_cauldron;A:irons_spellbooks:irons_spellbooks/ink_root|Obtenha uma tinta mágica", "p11ma_06", "80;minecraft:glass_bottle*16"),
        N("p18mg_iron2", "Bússola para os mortos", "Catacumbas e o Dead King",
          """A Wayward Compass leva Arcane Essence, ferro e uma Soul Lantern. Ela aponta para as Catacumbas mais próximas.
          Lá embaixo descansa o Dead King, com um cajado e um livro só dele. Entre com cura, luz e um caminho de volta marcado.
          Feche cada sala antes de abrir a próxima. Os corredores juntam inimigos rápido.""",
          "irons_spellbooks:wayward_compass;A:irons_spellbooks:irons_spellbooks/enter_catacombs|Entre nas Catacumbas", "p11ma_05", "120;T:kit_exploracao"),
        N("p18mg_iron3", "Torres habitadas", "Magos que não gostam de visitas",
          """Torres nas montanhas e torres de piromante têm magos, livros e baús. Abrir um baú na frente do dono irrita o mago.
          Fale com o mago antes de mexer nas coisas dele: alguns negociam.
          Um Furled Map aponta para uma estrutura específica. Guarde os que não usar para trocar.""",
          "S:irons_spellbooks:mountain_tower|Encontre uma torre na montanha;S:irons_spellbooks:pyromancer_tower|Encontre uma torre de piromante", "p11ma_05", "100;minecraft:book*8", icon="irons_spellbooks:furled_map"),
        N("p18mg_iron4", "Forte dos Evokers", "Um livro com dono",
          """O forte dos Evokers guarda um grimório que só existe com os illagers. Os feitiços de Evocação combinam com ele.
          Derrube primeiro quem invoca Vexes. Corredores estreitos ajudam contra as presas que saem do chão.
          Desça com escudo e pergaminho de cura, e deixe a porta livre para recuar.""",
          "S:irons_spellbooks:evoker_fort|Encontre um forte de Evokers;~A:irons_spellbooks:irons_spellbooks/spell_book_evoker|Obtenha o grimório dos illagers", "p18mg_iron3", "120;minecraft:emerald*8", icon="minecraft:totem_of_undying"),
        N("p18mg_iron5", "Grimório de diamante", "Couro de hoglin e pano mágico",
          """O Enchanted Spell Book pede dois diamantes, quatro Hogskins, dois Magic Cloths e um livro encantado. Hogskin cai de hoglins no Nether.
          Cada livro tem número de espaços e um bônus próprio. Compare na descrição antes de trocar.
          Use a Inscription Table para tirar os pergaminhos do livro velho e passar para o novo.""",
          "irons_spellbooks:diamond_spell_book", "p18mg_iron1", "150;C:suprimentos_magia"),
        N("p18mg_iron6", "Orbes de melhoria", "Escolha uma escola e fique nela",
          """O Upgrade Orb usa Arcane Ingot, Cinder Essence e Mithril. Com um foco ele vira orbe de uma escola, de mana ou de recarga.
          Aplique na Arcane Anvil. Cada peça aceita um número limitado de melhorias.
          Concentrar tudo em uma escola rende muito mais que espalhar. Decida pelos feitiços que você realmente usa.""",
          "irons_spellbooks:upgrade_orb", "p18mg_iron1", "150;minecraft:amethyst_block*4"),
    ]


def _nature() -> list[dict]:
    return [
        N("p18mg_bot1", "Faíscas de mana", "Transferência sem mira",
          """Sparks levam mana entre blocos próximos. Coloque uma sobre a piscina e outra sobre o bloco que vai receber.
          Uma Spark leva pétalas, pó de blaze e uma pepita de ouro. Agache e use a Wand of the Forest para retirar.
          Pinte com corante para separar redes: cores diferentes não conversam entre si.""",
          "botania:spark*2;A:botania:main/spark_craft|Fabrique uma Spark", "p10m_botania", "80;minecraft:blaze_powder*4"),
        N("p18mg_bot2", "Mana de bolso", "Tablet e anéis",
          """O Mana Tablet é uma piscina portátil. Jogue-o em uma Mana Pool para encher, e as ferramentas de Manasteel se consertam com ele na mochila.
          Agachado, use a varinha na piscina para inverter o fluxo e devolver mana.
          O Ring of Magnetization puxa itens do chão. Ele desliga quando você agacha.""",
          "botania:mana_tablet;botania:magnet_ring", "p10m_botania_terra", "100;C:suprimentos_magia"),
        N("p18mg_bot3", "Flores que trabalham", "O outro uso da mana",
          """O Petal Apothecary cria dois tipos de flor. As geradoras fazem mana e as funcionais gastam para ajudar.
          Encha com água, jogue as pétalas e finalize com uma semente. A Lexica mostra a combinação de cada flor.
          Comece por uma função que você faz todo dia: colher, coletar itens ou afastar monstros.""",
          "A:botania:main/functional_flower|Crie uma flor funcional", "p10m_botania", "80;minecraft:bone_meal*32", icon="botania:apothecary_default"),
        N("p18mg_bot4", "Primeira runa", "Água, fogo, terra e ar",
          """O Runic Altar usa mana para juntar ingredientes em runas. Aponte um spreader para ele e coloque os itens.
          Quando a mana bastar, jogue um Livingrock por cima e use a varinha. A runa base volta em muitas receitas.
          As quatro elementares abrem as de estação e, depois, as de pecado.""",
          "A:botania:main/rune_pickup|Obtenha uma runa", "p10m_botania_terra", "100;botania:livingrock*8", icon="botania:rune_mana"),
        N("p18mg_bot5", "Cervejaria botânica", "Poções fortes e simples",
          """A Botanical Brewery usa mana no lugar de pó de blaze. Coloque o frasco, os ingredientes e aponte um spreader.
          Uma Brew rende vários goles, e muitas são mais fortes que a poção comum: Regeneração II, Resistência II, Pressa II.
          A receita leva um suporte de poções, Livingrock, um bloco de Manasteel e uma Rune of Mana.""",
          "botania:brewery;A:botania:main/brew_pickup|Prepare uma bebida", "p18mg_bot4", "120;minecraft:nether_wart*8"),
        N("p18mg_bot6", "Encantar sem sorteio", "Mana Enchanter",
          """O Mana Enchanter aplica encantamentos de livros no equipamento sem gastar os livros. O custo é mana.
          Ele é uma construção de 11 por 7: 17 blocos de obsidiana, 10 flores místicas, 6 Mana Pylons e um bloco de lápis-lazúli no centro. A Lexica mostra a planta.
          Guarde uma cópia de cada livro bom. Eles servem para o grupo inteiro.""",
          "A:botania:main/enchanter_make|Monte o Mana Enchanter", "p18mg_bot4 p18mg_bot1", "150;minecraft:lapis_block*2", icon="botania:enchanter"),
        N("p18mg_bot7", "Porta de Alfheim", "Trocas com os elfos · Era V",
          """O portal precisa do Elven Gateway Core, de uma moldura de Livingwood e de duas Mana Pools com Natura Pylons por cima. Ele pertence à Era V.
          Jogue itens pela luz e os elfos devolvem a versão deles: Manasteel vira Elementium, Mana Pearl vira Pixie Dust.
          Leia a página dos elfos antes de jogar algo valioso. Nem tudo volta.""",
          "A:botania:main/elf_portal_open|Abra o portal de Alfheim", "p11mb_02", "250;C:suprimentos_magia", icon="botania:alfheim_portal", shape="hexagon"),
        N("p18mg_bot8", "Duelo com Gaia", "O teste final do Botania",
          """Monte um Beacon ativo com quatro Gaia Pylons e ofereça um lingote de Terrasteel, agachado. O Guardião aparece na hora.
          O efeito do Beacon não funciona durante a luta. Leve Brews, armadura de Elementium e chão limpo, sem plantas nem buracos.
          Os Gaia Spirits servem para itens do fim do mod. O lingote de Gaia pertence à Era VIII.""",
          "A:botania:main/gaia_guardian_kill|Vença o Guardião de Gaia", "p18mg_bot7", "400;C:suprimentos_magia", icon="botania:gaia_pylon", shape="hexagon"),

        # Nature's Aura
        N("p18mg_aura1", "Garrafa de ar", "Aura engarrafada",
          """Bottle and Cork prende a aura do lugar. Overworld, Nether e End dão conteúdos diferentes, e cada um entra em receitas próprias.
          Você precisa de aura engarrafada para os Tokens, que são os sentimentos usados em altares e geradores.
          Encha algumas em cada dimensão quando estiver de passagem.""",
          "A:naturesaura:aura_bottle_overworld|Engarrafe aura no Overworld;~A:naturesaura:aura_bottle_nether|Engarrafe aura no Nether", "p11mb_04", "60;minecraft:glass_bottle*8", icon="naturesaura:aura_bottle"),
        N("p18mg_aura2", "Cache de aura", "Energia na mochila",
          """O Aura Cache guarda aura e alimenta ferramentas que precisam dela. Ele leva quatro Infused Stones, quatro Infused Iron e um balde.
          Ele absorve do ambiente enquanto está com você. Encha em um lugar saudável, longe dos seus altares.
          Se a barra do ambiente cair muito, plante árvores e dê um tempo ao lugar.""",
          "naturesaura:aura_cache", "p10m_naturesaura", "80;minecraft:oak_sapling*16"),
        N("p18mg_aura3", "Oferenda aos deuses", "Sky Ingot · Era IV",
          """A Offering Table fica cercada de flores. Ponha Infused Iron na tigela e jogue um Calling Spirit por cima.
          A luz desce, consome a oferenda e entrega Ingot of the Skies. Ele pertence à Era IV e entra nas máquinas melhores do mod.
          Você pode oferecer vários lingotes de uma vez na mesma tigela.""",
          "naturesaura:offering_table;A:naturesaura:sky_ingot|Receba um Ingot of the Skies", "p10m_naturesaura p18mg_aura1", "150;minecraft:poppy*16"),
        N("p18mg_aura4", "Catalisador de conversão", "Uma coisa vira outra",
          """O Transmutation Catalyst fica sobre um dos quatro blocos baixos do Natural Altar. Com ele, o altar troca materiais em vez de infundir.
          Areia vira areia das almas, carne podre vira couro e a aura do End rende Dragon's Breath.
          Cada troca gasta aura. Faça poucas por vez.""",
          "naturesaura:conversion_catalyst", "p18mg_aura3", "150;C:suprimentos_magia"),
    ]


def _occult() -> list[dict]:
    return [
        # Occultism
        N("p18mg_occ1", "Livro com nome", "Como amarrar um espírito",
          """Todo ritual pede um Book of Binding. Fogo espiritual prepara as três peças: pena desperta, tinta purificada e Taboo Book.
          As cores escolhem o tipo: azul para Foliot, roxo para Djinni, amarelo para Afrit e verde para Marid.
          Junte o livro com o Dictionary of Spirits para escrever o nome. O dicionário não é gasto.""",
          "occultism:book_of_binding_bound_foliot", "p11mb_03", "60;minecraft:feather*8"),
        N("p18mg_occ2", "Triturador particular", "Um Foliot que dobra minério",
          """O Foliot triturador transforma cada minério em dois pós. Djinni faz três e Afrit faz quatro.
          Invoque com ferro, ouro, cobre e prata nas tigelas. Jogue o minério perto dele e recolha o pó do chão.
          Um espírito transportador e um faxineiro completam a linha sem tubos.""",
          "A:occultism:occultism/summon_foliot_crusher|Invoque um triturador", "p18mg_occ1", "100;minecraft:raw_iron*16", icon="occultism:chalk_white"),
        N("p18mg_occ3", "Mochila com porteiro", "Satchel do Occultism",
          """O Satchel guarda muito mais do que parece, porque um Foliot dobra o espaço por dentro.
          A Ritual Satchel é outra: leva giz, velas e tigelas, e coloca a peça certa quando você segue a prévia do dicionário.
          Faça a segunda antes de tentar pentagramas grandes.""",
          "occultism:satchel;occultism:ritual_satchel_t1", "p18mg_occ1", "80;minecraft:leather*8"),
        N("p18mg_occ4", "Armazém em outra dimensão", "Matriz, base e controlador",
          """Um Djinni segura a Dimensional Matrix e um Foliot trabalha na base. Junte os dois no Storage Actuator para ter um terminal único.
          Estabilizadores aumentam o espaço. O primeiro nível já soma 64 tipos de item.
          É uma alternativa a AE2 e Refined Storage, com menos automação e nenhum gasto de energia.""",
          "occultism:dimensional_matrix;occultism:storage_controller", "p18mg_occ1", "150;C:suprimentos_magia"),
        N("p18mg_occ5", "Buraco estável", "Acesso remoto ao armazém",
          """Agache e clique no Storage Actuator com o Stable Wormhole na mão. Depois coloque-o onde quiser outro acesso.
          Um na oficina e outro na mina economizam muita caminhada.
          Ele leva uma Ender Pearl, quartzo, ouro e a moldura de Otherstone.""",
          "occultism:stable_wormhole", "p18mg_occ4", "100;minecraft:ender_pearl*4"),
        N("p18mg_occ6", "Mina sem buraco", "Dimensional Mineshaft",
          """O Dimensional Mineshaft recebe um espírito mineiro preso em lâmpada mágica. O Foliot traz de tudo, o Djinni só minério e o Marid até detritos ancestrais.
          A lâmpada gasta com o uso. Encantamentos de Eficiência, Fortuna e Unbreaking funcionam nela.
          O que não couber é jogado fora. Esvazie com funil por baixo: a lâmpada entra por cima.""",
          "occultism:dimensional_mineshaft;A:occultism:occultism/craft_miner_foliot_unspecialized|Prenda um Foliot mineiro", "p18mg_occ4", "200;minecraft:hopper*2"),
        N("p18mg_occ7", "Família estranha", "Familiares e o anel",
          """Familiares dão bônus só por estar perto. O ferreiro conserta seu equipamento quando você pega pedra; o guloso busca itens; o cervo dá velocidade e salto.
          O Familiar Ring leva um deles no dedo e mantém o efeito.
          O ferreiro também melhora os outros. Dê ferro a ele e espere a estrela no nome.""",
          "occultism:familiar_ring;A:occultism:occultism/familiar/root|Invoque um familiar", "p18mg_occ1", "120;C:suprimentos_magia"),

        # Neo Vitae
        N("p18mg_vit1", "A primeira tábua", "Tabula Rasa e o sigilo de leitura",
          """O Ara Vitae grava ardósia por 1.000 de Essentia Vitae e entrega uma Tabula Rasa. Quase tudo do mod começa nela.
          O Divination Sigil mostra quanta vida há na sua rede e o nível do altar. Ele nasce em um círculo de alquimia, com redstone e uma tábua.
          Retire a tábua assim que ficar pronta, senão o altar continua para a próxima etapa.""",
          "neovitae:tabula_rasa*2;neovitae:sigil_divination", "p11mb_07", "80;minecraft:deepslate*32"),
        N("p18mg_vit2", "Balde sem fundo", "Sigilos do dia a dia",
          """Sigilos gastam Essentia da sua rede em vez de durabilidade. O de água coloca água, o de lava coloca lava e o de ar lança você para a frente.
          O Green Grove acelera plantações, e o Magnetism puxa itens. Os dois ficam ligados e gastam o tempo todo.
          Confira a rede com o Divination Sigil e desligue os contínuos antes de sair.""",
          "neovitae:sigil_water;~neovitae:sigil_green_grove", "p18mg_vit1", "100;minecraft:golden_carrot*8"),
        N("p18mg_vit3", "Desenhar rituais", "Ritual Diviner e a pedra mestra",
          """O Ritual Diviner coloca as pedras do ritual para você. Ele leva quatro ferramentas elementais, feitas no altar de nível 2.
          No centro vai a Master Ritual Stone. Ligue com um Weak Activation Crystal vinculado a você.
          O custo sai da rede do dono do cristal. Confira com o Divination Sigil antes de ativar.""",
          "neovitae:ritual_diviner;A:neovitae:neovitae/first_ritual|Ative um ritual", "p18mg_vit1", "150;C:suprimentos_magia"),
        N("p18mg_vit4", "Lâmina que aprende", "Spiritus e a Sentient Sword",
          """Acerte um monstro com a Throwing Dagger e derrote-o em seguida para recolher Raw Spiritus. A Petty Spiritus Gem guarda 64, e as maiores guardam muito mais.
          No Hellfire Forge, uma espada de ferro e essa gema viram a Sentient Sword. Quanto mais Spiritus você carrega, mais forte o golpe.
          A própria espada colhe Spiritus depois. Faça outra gema para levar no inventário.""",
          "A:neovitae:neovitae/spiritus_gem_petty|Fabrique a primeira gema;A:neovitae:neovitae/sentient_sword|Fabrique a espada senciente", "p11mb_07", "120;minecraft:iron_block*2", icon="minecraft:iron_sword"),

        # EvilCraft
        N("p18mg_evil1", "Vassoura de respeito", "Voo movido a sangue",
          """A vassoura tem cabo, cerdas e ponta. Cada peça muda velocidade, manobra ou resistência, então vale trocar partes depois.
          O pó de Dark Gem e o Dark Stick formam a base. O sangue é o combustível: encha no Blood Infuser.
          Teste baixo e em lugar aberto. Sem sangue ela desce.""",
          "evilcraft:broom;?Voei com a vassoura e pousei inteiro.", "p11mb_06", "120;minecraft:slime_ball*8"),
        N("p18mg_evil2", "Baú que conserta", "Blood Chest e fornalha de espíritos",
          """O Blood Chest repara ferramentas guardadas nele aos poucos, gastando sangue. De vez em quando uma peça ganha um efeito ruim, então não guarde a sua favorita.
          O Spirit Furnace cozinha espíritos e devolve os itens da criatura. Ele é o núcleo de uma estrutura de tijolos de sangue escuro.
          Os dois usam a Blood Infusion Core.""",
          "evilcraft:blood_chest;A:evilcraft:spirit_cooker|Fabrique a fornalha de espíritos", "p11mb_06", "120;C:suprimentos_magia"),
        N("p18mg_evil3", "Templo escuro", "O acumulador que muda o clima",
          """Dark Temples guardam o Environmental Accumulator, que não tem receita. Ele enche garrafas com o clima e com o bioma do lugar.
          Use a Explorer's Compass para achar um. Não fique parado perto da máquina: ela desgasta o bioma e já matou visitantes.
          Existe uma versão movida a sangue que você pode fabricar, sem esses problemas.""",
          "S:evilcraft:dark_temple|Encontre um Dark Temple", "p11mb_06", "120;T:kit_exploracao", icon="evilcraft:dark_gem"),

        # Forbidden & Arcanus
        N("p18mg_forb1", "Clibano", "Uma fornalha que guarda sobras",
          """O Clibano nasce de um núcleo com Darkstone e uma Blast Furnace. Montado em 3 por 3 por 3, ele funde minério e às vezes guarda um resíduo.
          Resíduos se acumulam até virar material extra. Com um Artisan Relic, ferro e obsidiana fundem em Obsidiansteel.
          É um bom vizinho para a Forja de Hefesto.""",
          "forbidden_arcanus:clibano_core", "p11mb_05", "100;minecraft:blast_furnace"),
        N("p18mg_forb2", "Estrela eterna", "Uma ferramenta que não quebra",
          """A Eternal Stella torna uma peça de equipamento indestrutível. O ritual pede forja de nível 3, um diamante, três Xpetrified Orbs e um Stellarite Piece.
          A forja também precisa de Aureal, sangue e uma alma guardados.
          Use na ferramenta que você mais gasta, não na mais bonita.""",
          "forbidden_arcanus:eternal_stella", "p11mb_05", "250;C:suprimentos_magia"),

        # Mahou Tsukai
        N("p18mg_mah1", "Círculo no chão", "Atributos e catalisadores",
          """Um feitiço do Mahou Tsukai é um círculo de sangue no chão com três pós por cima. Cada pó pertence a uma família: ferro para barreiras, pérola para deslocamento, diamante para projeção.
          A combinação decide o resultado. Com um pano embaixo do círculo, o feitiço sai em pergaminho. O compêndio do mod mostra as receitas.
          Comece por uma barreira de alarme: ela avisa quando alguém entra na área.""",
          "mahoutsukai:guidebook;A:mahoutsukai:root|Desenhe o primeiro círculo", "p11mb_08", "80;minecraft:quartz*8"),
        N("p18mg_mah2", "Código místico", "Três pilhas de pergaminhos em um item",
          """O Mystic Code guarda três pilhas de pergaminhos e lança o selecionado. Agache e clique para abrir; uma tecla própria troca entre eles.
          Mana Circuits guardam mana em bloco e servem só ao dono. Quem clica primeiro depois de colocar vira o dono.
          Clique para guardar mana e agache para ligar ou desligar o bloco.""",
          "mahoutsukai:mystic_code", "p18mg_mah1", "120;minecraft:gold_ingot*8"),
    ]


def _genesis_lab() -> list[dict]:
    return [
        N("p18mg_gl1", "Kit de campo", "Gesso, papel e lã",
          """Plaster and Bandage leva papel, pó de gesso e lã branca e rende nove. Este pack também tem uma receita com farinha de osso e argila, que rende oito.
          Use no bloco de fóssil antes de quebrar. O bloco sai embrulhado e pronto para o laboratório.
          Pincel, tocha e uma mochila vazia completam o kit. Espaço falta mais rápido do que parece.""",
          "A:jurassicreborn:jurassicreborn/plaster|Fabrique gesso e bandagem", "gen_fossils", "50;minecraft:paper*16", icon="jurassicreborn:plaster_and_bandage"),
        N("p18mg_gl2", "Mina de âmbar", "Trilhos, tochas e mosquitos",
          """As minas de âmbar abandonadas juntam vários veios em um lugar só. Leve Fortune para o minério e Silk Touch para guardar blocos.
          Âmbar com mosquito serve para animais. Âmbar com pulgão serve para plantas.
          Marque a mina no mapa. Ela rende várias visitas.""",
          "S:jurassicreborn:amber_mine|Encontre uma mina de âmbar;jurassicreborn:amber_aphid", "gen_fossils", "80;T:kit_exploracao", icon="jurassicreborn:amber_mosquito"),
        N("p18mg_gl3", "Areia e gelo", "Dois sítios, duas coleções",
          """Sítios no deserto têm fósseis terrestres expostos. Os do gelo guardam animais congelados, e tecido congelado também vai direto para o digitalizador.
          Procure rochas e estacas fora do lugar, em vez de cavar às cegas.
          Leve comida e abrigo: os dois biomas castigam quem fica até de noite.""",
          "S:jurassicreborn:desert_digsite|Encontre o sítio do deserto;S:jurassicreborn:ice_fossil_digsite|Encontre o sítio do gelo", "p18mg_gl1", "100;C:kit_exploracao", icon="minecraft:brush"),
        N("p18mg_gl4", "Primeiro frasco viável", "Cem por cento em vidro",
          """Quando a biblioteca chegar a 100%, escolha a espécie na parte de baixo do DNA Processor e coloque enzima e frascos.
          A falha gasta os materiais, mas não apaga a biblioteca. Você pode tentar de novo quantas vezes quiser.
          Leve o frasco direto para o DNA Storage. Deixe os dois aparelhos lado a lado.""",
          "A:jurassicreborn:jurassicreborn/dna|Obtenha um frasco de DNA", "gen_sequencer p11gd_05", "100;minecraft:slime_ball*8", icon="jurassicreborn:empty_vial"),
        N("p18mg_gl5", "Enzima avançada", "Menos falha, mais rápido",
          """A versão avançada falha em 25% das vezes e entrega dois frascos por ciclo. A comum falha em 50% e entrega um.
          Uma enzima comum, pó de blaze e glowstone rendem duas avançadas.
          Use a comum em espécies fáceis de repetir e guarde a avançada para material raro.""",
          "jurassicreborn:advanced_enzyme*4", "p18mg_gl4", "80;minecraft:blaze_powder*4"),
        N("p18mg_gl6", "Um ovo de verdade", "Ainda sem nome",
          """Coloque frasco, seringa e ovo de galinha no Egg Processor. O ovo sai com a espécie na descrição.
          Confira os três espaços antes: com o ovo de galinha faltando, a máquina espera uma planta.
          Leve o ovo para a incubadora só quando o recinto estiver pronto.""",
          "A:jurassicreborn:jurassicreborn/dino_egg|Obtenha um ovo de dinossauro", "gen_incubator p18mg_gl4", "100;minecraft:egg*16", icon="minecraft:egg"),
        N("p18mg_gl7", "Pequeno e curioso", "Compsognathus",
          """O Compsognathus tem o tamanho de um peru. É um bom teste de incubadora, porque o recinto pode ser pequeno.
          Ele é carnívoro e anda em grupo. Sozinho é engraçado; em bando, nem tanto.
          Dê carne em porções pequenas e feche as frestas do cercado.""",
          "A:jurassicreborn:jurassicreborn/compsognathus_hatched_egg|Choque um Compsognathus", "p18mg_gl6 gen_enclosure", "150;minecraft:chicken*16", icon="minecraft:chicken"),
        N("p18mg_gl8", "Vizinho pacífico", "Parasaurolophus",
          """O Parasaurolophus come plantas e convive bem com outros herbívoros. É o primeiro animal grande que vale a pena manter.
          Reserve um pasto com água e sombra. Dois ou três já parecem uma manada.
          Fique atento ao portão na hora da comida: eles chegam todos juntos.""",
          "A:jurassicreborn:jurassicreborn/parasaurolophus_hatched_egg|Choque um Parasaurolophus", "p18mg_gl6 gen_enclosure", "150;minecraft:hay_block*16", icon="minecraft:hay_block"),
        N("p18mg_gl9", "Pescoço acima das árvores", "Brachiosaurus",
          """Um saurópode adulto precisa de espaço para virar o corpo. Faça o recinto três vezes maior do que parece necessário.
          A Food Crate de saurópodes usa fardos de feno e concentra a comida que ele exige.
          Portas altas são parte do projeto. Reformar com o animal dentro é muito pior.""",
          "A:jurassicreborn:jurassicreborn/brachiosaurus_hatched_egg|Choque um Brachiosaurus;jurassicreborn:food_crate_sauropod", "p18mg_gl8", "250;minecraft:hay_block*32"),
        N("p18mg_gl10", "Caçador esperto", "Velociraptor",
          """Rápido, atento e difícil de manter. O Velociraptor testa cada canto da cerca, então use pelo menos o nível médio de segurança.
          Nunca entre sozinho. Tenha dardos carregados e alguém no portão de fora.
          Visite um Raptor Paddock abandonado e procure por onde os antigos saíram.""",
          "A:jurassicreborn:jurassicreborn/velociraptor_hatched_egg|Choque um Velociraptor;S:jurassicreborn:raptor_paddock|Visite um recinto de raptores", "p18mg_gl7 p18mg_gp1", "300;C:kit_exploracao", icon="jurassicreborn:dart_gun", shape="hexagon"),
        N("p18mg_gl11", "Rei em cativeiro", "Tyrannosaurus",
          """Não incube este ovo por impulso. Prepare cerca de alta segurança, comedouro cheio de carne e duas portas em sequência.
          Deixe-o longe do público e dos herbívoros. O barulho sozinho já muda o comportamento do parque.
          Tenha um plano escrito para fuga: quem fecha o quê e onde todos se encontram.""",
          "A:jurassicreborn:jurassicreborn/tyrannosaurus_hatched_egg|Choque um Tyrannosaurus", "p18mg_gl10 p18mg_gp2", "500;C:kit_exploracao;C:pacote_decoracao", icon="jurassicreborn:food_crate_carnivore", shape="hexagon", size=1.25),
        N("p18mg_gl12", "Tanque de gestação", "Cultivator para quem não bota ovo",
          """Mamíferos, anfíbios e peixes crescem no Cultivator. Ele pede água, o embrião e quatro nutrientes: lipídios, minerais, vitaminas e proximatos.
          Coloque comida variada para encher as quatro barras. Só carne enche uma e deixa as outras vazias.
          Cada cor de Cultivator é apenas decoração. Escolha a que combina com o laboratório.""",
          "jurassicreborn:cultivator_white", "gen_incubator", "120;minecraft:glass*16"),
        N("p18mg_gl13", "Fóssil vivo", "Celacanto",
          """O Celacanto é um peixe que todos davam por extinto. É um primeiro morador tranquilo para a lagoa.
          Transfira com a Aquatic Cage para não perder o animal fora d'água.
          Confira a dieta no Field Guide e não misture com peixes que você queira manter.""",
          "A:jurassicreborn:jurassicreborn/coelacanth_hatched_egg|Gere um Celacanto", "p18mg_gl12 p11gp_04", "180;minecraft:cod*16", icon="minecraft:cod_bucket"),
        N("p18mg_gl14", "Dono da lagoa", "Mosasaurus",
          """O Mosasaurus ocupa o tanque inteiro. Pense em profundidade, não em largura, e mantenha a borda alta.
          Esvazie a lagoa de outros moradores antes. Ele não divide.
          Uma arquibancada de vidro grosso, a certa distância, rende a melhor visita do parque.""",
          "A:jurassicreborn:jurassicreborn/mosasaurus_hatched_egg|Gere um Mosasaurus", "p18mg_gl13", "400;C:pacote_decoracao", icon="jurassicreborn:food_crate_aquatic", shape="hexagon"),
        N("p18mg_gl15", "Mistura de genomas", "DNA Assembler",
          """O DNA Assembler tem dois modos. O combinador junta discos parciais da mesma espécie; o hibridizador cria espécies que nunca existiram.
          Um híbrido exige os discos dos parentes certos. Comece pela espécie que você já tem completa.
          Não é um passo obrigatório. É o que alguém faria por curiosidade, e a história do Genesis mostra onde isso termina.""",
          "jurassicreborn:dna_assembler", "gen_sequencer", "150;C:pecas_engenharia"),
        N("p18mg_gl16", "Algo novo", "O primeiro híbrido",
          """Escolha um híbrido, junte os discos e siga o mesmo caminho de frasco, ovo e incubadora.
          Trate o animal como predador grande até ter certeza do contrário. Ele não tem comportamento conhecido.
          Registre o que você viu. Quem vier depois vai agradecer.""",
          "A:jurassicreborn:jurassicreborn/hybrids_dino_egg|Choque um híbrido", "p18mg_gl15 p18mg_gl11", "600;C:pecas_engenharia;C:kit_exploracao", icon="jurassicreborn:storage_disc", shape="hexagon"),

        # Unusual Prehistory 2
        N("p18mg_up1", "Leito fossilizado", "Outro mod, outro pincel",
          """O Unusual Prehistory esconde fósseis em leitos na planície e em encostas. Use o pincel nos blocos de Fossil Bed, sem quebrar.
          Na planície aparece o Runner Fossil. Nas encostas aparecem o Spiral e, nos leitos mais raros, o Gargantuan.
          Leitos raros demoram mais para achar. Limpe o sítio inteiro antes de ir embora.""",
          "S:unusual_prehistory:plains_fossil|Encontre um leito na planície;unusual_prehistory:runner_fossil", "p11gd_00", "80;minecraft:brush"),
        N("p18mg_up2", "Laboratório abandonado", "A máquina que ninguém sabe montar",
          """O Transmogrifier não tem receita. Ele está dentro dos laboratórios abandonados: quebre com cuidado e leve para casa.
          Os baús do lugar trazem leite, slime, açúcar e carne podre: tudo que o Organic Ooze pede.
          A pressa de quem saiu é visível. Olhe as mesas antes de recolher tudo.""",
          "S:unusual_prehistory:abandoned_lab|Encontre o laboratório;unusual_prehistory:transmogrifier", "p18mg_up1", "120;T:kit_exploracao"),
        N("p18mg_up3", "Gosma orgânica", "Do fóssil ao ovo em um minuto",
          """O Organic Ooze é cozido na Cooking Pot do Farmer's Delight com slime, carne podre, açúcar e leite. Cada panela rende dois e alimenta o Transmogrifier.
          O Runner Fossil vira um ovo de Dromaeosaurus em um minuto. Não há discos nem frascos nesta rota.
          Coloque o ovo em lugar protegido. Ele fica no mundo como bloco até chocar.""",
          "unusual_prehistory:organic_ooze*2;unusual_prehistory:dromaeosaurus_egg", "p18mg_up2", "150;minecraft:milk_bucket"),
        N("p18mg_up4", "Espiral e gigante", "Amonites e Leedsichthys",
          """O Spiral Fossil rende dois ovos de amonite. O Gargantuan Fossil vira ovas de Leedsichthys e leva três minutos.
          Amonites cabem em um balde e ficam bem em aquário pequeno. O Leedsichthys é um peixe enorme: só na lagoa.
          Procure nas encostas, porque os dois fósseis vêm de lá.""",
          "S:unusual_prehistory:cliff_fossil|Encontre um fóssil de encosta;unusual_prehistory:ammonite_eggs;~unusual_prehistory:leedsichthys_roe", "p18mg_up2", "200;C:pacote_decoracao"),
    ]


def _genesis_park() -> list[dict]:
    return [
        N("p18mg_gp1", "Segurança média", "Cerca com placa de perigo",
          """A cerca média pede aço no lugar do ferro. O fio só encaixa em poste do mesmo nível, com a mesma altura e base embaixo de tudo.
          Com a Configuration Tool você põe a placa de perigo no fio e gira as luzes do poste.
          Se o fio não instala, procure um bloco no caminho. A mensagem na tela diz qual é o problema.""",
          "jurassicreborn:med_security_fence_pole*4;jurassicreborn:med_security_fence_wire*12;jurassicreborn:configuration_tool", "p11gp_02", "120;minecraft:redstone*32"),
        N("p18mg_gp2", "Segurança máxima", "Para o que não pode sair",
          """A cerca alta é feita a partir da média, com mais aço e redstone. Ela é a única sensata para grandes predadores.
          Faça duas voltas com um corredor no meio. Se a primeira cair, a segunda dá tempo de agir.
          Deixe um ponto de observação elevado do lado de fora.""",
          "jurassicreborn:high_security_fence_pole*4;jurassicreborn:high_security_fence_wire*12", "p18mg_gp1", "200;minecraft:iron_block*2"),
        N("p18mg_gp3", "Portão do parque", "A foto que todo mundo tira",
          """O portão grande leva pedra reforçada e grades de aço. Ele abre para carros e marca a entrada do parque.
          Pedra reforçada rende oito por lingote de ferro. Use também em muros e no laboratório.
          Plante árvores altas dos dois lados e deixe a estrada reta por alguns blocos.""",
          "jurassicreborn:jp_car_gate;jurassicreborn:reinforced_stone*32", "p11gp_00", "120;C:pacote_decoracao"),
        N("p18mg_gp4", "Dardos de campo", "Dormir em vez de matar",
          """A Dart Gun leva linha, ferro e redstone. Os dardos tranquilizantes rendem seis por pederneira e pepita de ferro.
          Animais grandes precisam de mais de um dardo e não caem na hora. Atire de longe e com saída atrás de você.
          Existem dardos com veneno e com poção. Guarde separado para não confundir em uma emergência.""",
          "jurassicreborn:dart_gun;jurassicreborn:dart_tranquilizer*12", "p11gp_05", "100;minecraft:flint*16"),
        N("p18mg_gp5", "Transporte seguro", "Jaulas de terra e de água",
          """A Cage guarda um animal para transporte e mostra na descrição quem está dentro. Ela custa quatro diamantes, quatro hastes de ferro e uma guia de laço.
          A versão aquática troca as hastes por linha.
          Tranquilize o animal antes e abra a jaula com o recinto já fechado.""",
          "jurassicreborn:cage;~jurassicreborn:aquatic_cage", "p18mg_gp4", "120;minecraft:lead*4"),
        N("p18mg_gp6", "Quem saiu do lugar", "Rastreador e dardo de rastreio",
          """O Tracking Dart marca um animal, e o Tracker aponta para ele. Os dois usam bússola, ferro e redstone.
          Marque os predadores assim que saírem da quarentena, não depois da primeira fuga.
          Também serve para herbívoros soltos em reserva grande.""",
          "jurassicreborn:tracker;jurassicreborn:tracker_dart*6", "p18mg_gp4", "100;minecraft:compass*2"),
        N("p18mg_gp7", "Cardápio completo", "Uma caixa para cada boca",
          """Carnívoros usam carne crua e onívoros aceitam uma mistura de carne e planta. A caixa certa evita briga no comedouro.
          Marque cada baú com uma placa. Trocar caixas por engano é o erro mais comum de quem cuida de dois recintos.
          Uma fazenda comum de bois e trigo sustenta um parque médio.""",
          "jurassicreborn:food_crate_carnivore*2;jurassicreborn:food_crate_omnivore*2", "p11gp_01", "100;minecraft:beef*32"),
        N("p18mg_gp8", "Cardápio de insetívoro", "Grilos, baratas e besouros",
          """Insetívoros comem insetos, e eles aparecem de vez em quando ao quebrar mato, folhas de carvalho, trigo, batata, abóbora ou fardo de feno.
          Junte quatro e faça uma Insectivore Food Crate com um baú e tábuas. A caixa vai no comedouro, como as outras.
          Uma fazenda automática de trigo ou batata rende insetos sem esforço: ponha um filtro para separá-los da colheita.""",
          "jurassicreborn:food_crate_insectivore", "p11gp_01", "80;minecraft:wheat*32"),
        N("p18mg_gp9", "Prontuário", "Guia de campo, teste e soro",
          """O Field Guide mostra o estado do animal que você examina. Consulte antes de decidir se ele está doente ou só com fome.
          O Pregnancy Test responde na hora e só funciona em fêmeas. O Growth Serum adianta o crescimento.
          Use o soro com cuidado: um adulto em cercado de filhote é um problema novo.""",
          "jurassicreborn:field_guide;jurassicreborn:pregnancy_test;jurassicreborn:growth_serum", "p11gp_05", "120;minecraft:golden_carrot*8"),
        N("p18mg_gp10", "Parque na palma da mão", "Paleo Pad",
          """O Paleo Pad reúne informações do parque em uma tela portátil. O aplicativo Feeder Tracker ajuda a acompanhar os comedouros.
          Ele leva circuitos básicos, vidro, ferro e dois diamantes.
          Consulte antes da ronda e visite só os recintos que precisam.""",
          "jurassicreborn:paleo_pad", "p11gp_01", "150;C:pecas_engenharia"),
        N("p18mg_gp11", "Olhos na cerca", "Câmeras de segurança",
          """As câmeras combinam com a sala de controle e ajudam a mostrar que a área é vigiada. Elas usam um circuito avançado cada.
          Coloque nos cantos, no portão e no corredor entre as cercas.
          Para ver a imagem de longe, instale também a câmera do SecurityCraft com o Camera Monitor, ou um Scry Crystal do Ars Nouveau.""",
          "jurassicreborn:security_camera*4", "p11gp_06", "100;minecraft:glass_pane*16"),
        N("p18mg_gp12", "Passeio sobre trilho", "O carro que não sai da rota",
          """Tour Rail guia o carro de visita sozinho. A receita rende dezesseis, e na bancada o trilho alterna entre as versões lenta, média e rápida.
          Use trechos lentos em frente aos recintos e rápidos entre eles.
          O Ford Explorer combina com o trilho. Dê uma volta sozinho antes de levar visitas.""",
          "jurassicreborn:tour_rail*32;jurassicreborn:ford_explorer", "p18mg_gp3", "200;C:pacote_decoracao"),
        N("p18mg_gp13", "Carro de serviço", "Jeep, esfera e barco",
          """O Jeep vai aonde o trilho não chega. Ele nasce de um carro inacabado, com motor, bancos, para-brisa e pneus.
          A Gyrosphere é uma esfera de vidro para andar entre herbívoros. O River Cruiser faz o mesmo pela água.
          Nunca use a esfera em recinto de predador. O vidro não foi feito para isso.""",
          "jurassicreborn:jeep_wrangler;~jurassicreborn:gyrosphere;~jurassicreborn:river_cruiser", "p18mg_gp3", "200;C:pecas_engenharia"),
        N("p18mg_gp14", "O que restou do primeiro", "Centro de visitantes e laboratório da ilha",
          """O centro de visitantes ainda está de pé em algumas regiões. O laboratório da ilha guarda máquinas antigas, que hoje são só peças.
          Ande pelos dois como quem lê um relatório: onde ficava a saída, o que quebrou primeiro, quem ficou para trás.
          Volte ao seu mapa e corrija o que for parecido.""",
          "S:jurassicreborn:visitor_centre|Visite o centro de visitantes;S:jurassicreborn:isla_sorna_lab|Visite o laboratório da ilha", "p11gp_00", "200;C:kit_exploracao", icon="minecraft:lectern"),
        N("p18mg_gp15", "Dia de abertura", "Tudo ligado, tudo fechado",
          """Faça uma lista e percorra o parque inteiro: comedouros cheios, portas em sequência, dardos na enfermaria e rota de saída livre.
          Convide outras pessoas e deixe que andem sem você por alguns minutos.
          Se algo falhar, você descobriu a tempo.""",
          "?Recebi visitas e nenhum animal saiu do recinto.", "p18mg_gp10 p18mg_gp12 p11gp_06", "500;C:pacote_decoracao;C:pecas_engenharia", icon="jurassicreborn:jw_car_gate", shape="hexagon", size=1.25),
    ]


def _equipment() -> list[dict]:
    return [
        # Artifacts e Relics
        N("p18mg_eq1", "Um achado estranho", "Artifacts: não se fabrica, se encontra",
          """Artefatos aparecem em baús, em areia suspeita e às vezes no corpo de um zumbi ou esqueleto. Nenhum tem receita.
          Vista pelo menu de acessórios. Cada um muda uma coisa só: pulo duplo, corrida, visão noturna, imã de itens.
          Teste antes de guardar. O efeito mais útil costuma ser o que você não esperava.""",
          "A:artifacts:amateur_archaeologist|Encontre um artefato", "", "60;T:kit_exploracao", icon="artifacts:cloud_in_a_bottle"),
        N("p18mg_eq2", "O baú que morde", "Mimic no acampamento",
          """Acampamentos subterrâneos às vezes têm um Mimic no lugar do baú. Bata uma vez antes de abrir.
          Ele salta e acerta forte, mas é lento para virar. Lute com espaço em volta.
          Um Mimic derrotado sempre compensa o susto: ele carrega um artefato.""",
          "A:artifacts:chest_slayer|Derrote um Mimic", "p18mg_eq1", "100;minecraft:chest*4", icon="minecraft:chest"),
        N("p18mg_eq3", "Relíquias que aprendem", "Relics: pesquise antes de usar",
          """Relíquias também são achadas. Passe o mouse sobre uma e aperte a tecla de pesquisa para abrir a tela dela.
          Lá você conclui a pesquisa de cada habilidade e vê como ela ganha experiência. Usar a relíquia do jeito certo faz o nível subir.
          Experiência comum serve para sortear de novo os números de uma habilidade.""",
          "?Encontrei uma relíquia e concluí a pesquisa de uma habilidade.", "p18mg_eq1", "80;minecraft:experience_bottle*8", icon="relics:springy_boot"),
        N("p18mg_eq4", "Uma relíquia ensina a outra", "Experience Disperser",
          """Enquanto você usa o Experience Disperser, uma parte da experiência que uma relíquia ganha vai para todas as outras equipadas.
          Ele acelera um conjunto inteiro. Coloque-o assim que encontrar, mesmo fraco.
          Quebrar uma relíquia repetida dá pontos de classe para a que você mantém.""",
          "relics:experience_disperser", "p18mg_eq3", "120;C:kit_exploracao"),
        N("p18mg_eq5", "Céu dentro da bolsa", "Astral Satchel",
          """A Astral Satchel abre um espaço próprio. Você entra, larga itens no chão e eles ficam guardados lá.
          Em classe mais alta ela ganha uma janela comum de inventário e pode salvar você de um golpe fatal dentro do espaço.
          Não deixe nela o que precisa na hora do aperto. Entrar leva tempo.""",
          "relics:astral_satchel", "p18mg_eq3", "150;C:kit_exploracao"),

        # Apothic Enchanting
        N("p18mg_en1", "Três números na mesa", "Eterna, Quanta e Arcana",
          """A mesa de encantamento mostra três medidas. Eterna é o nível máximo, Quanta é a variação do sorteio e Arcana aumenta a chance de encantamentos raros.
          Cada estante muda esses números. A descrição dela mostra quanto.
          Com estantes comuns você chega ao nível 30. Para passar disso, você precisa de estantes melhores e de um World Tier mais alto.""",
          "A:apothic_enchanting:30ench|Encante no nível 30", "", "60;minecraft:lapis_lazuli*16", icon="minecraft:enchanting_table"),
        N("p18mg_en2", "Estantes do Nether e do mar", "Hellshelf e Seashelf",
          """A Hellshelf leva tijolos do Nether, varas de blaze, uma estante e uma poção. A Seashelf usa prismarinho e baiacu.
          O tipo da poção importa, então confira no JEI antes de preparar.
          Misture as duas famílias. Só uma delas desequilibra os três números.""",
          "apothic_enchanting:hellshelf*4;apothic_enchanting:seashelf*4", "p18mg_en1", "120;minecraft:book*16"),
        N("p18mg_en3", "Infundir na própria mesa", "A estante vira o item encantado",
          """Coloque uma Hellshelf na mesa como se fosse uma espada. Com Eterna 45 e Quanta 30, o encantamento a transforma em Infused Hellshelf.
          A infusão só aparece quando os números batem com a receita. Ajuste trocando estantes, uma por vez.
          O World Tier limita a Eterna: 30 no Haven e 45 no Frontier. Ative o Frontier antes de tentar.""",
          "apothic_enchanting:infused_hellshelf", "p18mg_en2 p18mg_ap1", "200;minecraft:experience_bottle*16"),
        N("p18mg_en4", "Biblioteca de encantamentos", "Livros viram pontos",
          """A biblioteca engole livros encantados e guarda tudo em pontos por encantamento. Depois você retira o livro no nível que precisar.
          Ela leva quatro Ender Chests, estantes infundidas e uma mesa de encantamento.
          Livros repetidos deixam de ocupar baús, e o grupo todo pode usar.""",
          "apothic_enchanting:library", "p18mg_en3", "200;minecraft:book*16"),
        N("p18mg_en5", "Estante das profundezas", "Acorde uma Dormant Deepshelf",
          """No Ascent, o limite de Eterna sobe para 60. É o que a Dormant Deepshelf pede para acordar, junto com Quanta 40 e Arcana 40.
          Misture estantes infundidas do Nether e do mar até os três números fecharem.
          Aproveite a mesma mesa para o primeiro encantamento de nível 60.""",
          "apothic_enchanting:deepshelf;A:apothic_enchanting:60ench|Encante no nível 60", "p18mg_en3 p18mg_ap5", "250;minecraft:experience_bottle*16"),
        N("p18mg_en6", "Nível cem", "Sculk e o último World Tier",
          """A Sculkshelf pede o tendão de um Warden e uma Deepshelf melhorada. Ela é o degrau antes do máximo.
          O limite de Eterna é 75 no Summit e só chega a 100 no Pinnacle. Sem esse World Tier, nenhuma estante resolve.
          O preço em experiência também sobe. Leve o que vai encantar já escolhido.""",
          "A:apothic_enchanting:sculkshelf|Fabrique uma Sculkshelf;A:apothic_enchanting:100ench|Encante no nível 100", "p18mg_en5 bs_otherside", "500;minecraft:experience_bottle*32", icon="minecraft:sculk_catalyst", shape="hexagon"),

        # Apotheosis
        N("p18mg_ap1", "O mundo mais difícil", "World Tiers do Apotheosis",
          """Abra a tela com CTRL+T. Ela aparece quando você acha um equipamento com bônus. O Frontier pede as quatro peças de armadura e uma arma desse tipo.
          Cada nível deixa os monstros mais fortes e melhora os achados. A partir do Frontier aparecem Apothic Invaders, que são chefes errantes.
          Você ativa o nível à mão e pode voltar para o anterior.""",
          "A:apotheosis:progression/frontier|Libere o Frontier", "bs_mowzie_apoth", "120;C:kit_exploracao", icon="minecraft:diamond_chestplate"),
        N("p18mg_ap2", "Portal de ondas", "Um desafio que você escolhe quando começa",
          """Uma Gate Pearl abre um portal de ondas de monstros. A do First Frontier leva Ender Pearl, ferro, ossos, carne podre e olho de aranha.
          Use em lugar plano, longe da base. Cada onda tem dois minutos, e a primeira já traz zumbis e esqueletos com armadura.
          Passe na frente do tempo: atrasar uma onda faz perder o desafio.""",
          "A:apotheosis:gateways/frontier|Conclua o portal First Frontier", "p18mg_ap1", "250;T:kit_exploracao;C:kit_exploracao", icon="minecraft:ender_eye"),
        N("p18mg_ap5", "Caça ao invasor", "Libere o Ascent",
          """Um barulho, um aviso e um feixe de luz no céu anunciam um Apothic Invader. Ele deixa um equipamento especial garantido.
          Derrotar um deles e vestir um conjunto Uncommon completo, com arma, libera o Ascent.
          Volte ao Frontier se a noite ficar difícil demais. O nível é só seu, não do servidor inteiro.""",
          "A:apotheosis:progression/ascent|Libere o Ascent", "p18mg_ap1", "250;C:kit_exploracao", icon="minecraft:beacon"),
        N("p18mg_ap3", "Estojo de gemas", "Organize antes de lapidar",
          """O Gem Case guarda gemas por tipo e pureza em um bloco só. Ele usa a Gem Cutting Table, vidro, basalto e um Ender Chest.
          Ele também junta duas gemas iguais em uma de pureza maior, se os materiais estiverem à mão.
          Guarde as que combinam com o seu estilo e recicle o resto.""",
          "apotheosis:gem_case", "p11bd_08", "120;C:kit_exploracao"),
        N("p18mg_ap4", "Ajuste fino", "Augmenting Table",
          """A Augmenting Table melhora um bônus de cada vez, usando Sigils of Enhancement. É para a peça que você decidiu usar até o fim.
          A receita pede uma Nether Star, duas Godforged Pearls, blackstone polida e uma mesa de encantamento.
          Godforged Pearl vem de equipamento Mythic desmontado.""",
          "apotheosis:augmenting_table", "p18mg_ap3 p18mg_ap2", "300;C:kit_exploracao", shape="hexagon"),
    ]


def _bosses() -> list[dict]:
    return [
        # Mowzie's Mobs
        N("p18mg_mz1", "Armadura vazia", "Ferrous Wroughtnaut",
          """Ele fica parado em uma câmara subterrânea até alguém chegar perto. Durante a luta quase nada o machuca.
          Espere o golpe vertical. Quando o machado prende no chão, as costas ficam abertas: é o único momento para bater.
          Ele deixa o machado e o elmo. O machado cria uma onda de choque no chão.""",
          "S:mowziesmobs:wrought_chamber|Encontre a câmara;A:mowziesmobs:kill_ferrous_wroughtnaut|Derrote o Wroughtnaut", "p11bd_00", "200;C:kit_exploracao", icon="minecraft:iron_axe"),
        N("p18mg_mz2", "Sono pesado", "Frostmaw e o cristal de gelo",
          """O Frostmaw dorme na neve e só acorda se você incomodar. Dá para roubar o Ice Crystal da mão dele e fugir.
          Para vencer, use fogo e fique perto das pernas. O sopro congela quem está na frente.
          O cristal na sua mão vira um sopro de gelo só seu.""",
          "S:mowziesmobs:frostmaw_spawn|Encontre um Frostmaw;A:mowziesmobs:steal_ice_crystal|Roube o cristal de gelo;~A:mowziesmobs:kill_frostmaw|Derrote o Frostmaw", "p11bd_00", "200;minecraft:campfire*4", icon="minecraft:blue_ice"),
        N("p18mg_mz3", "Sol no bosque", "Umvuthi e o Escultor",
          """Os Umvuthana vivem em um bosque com fogueiras e cabanas de palha. Vista uma das máscaras deles para entrar sem briga e negociar com Umvuthi.
          Lutar também é possível, mas a tribo inteira ajuda o chefe.
          No mosteiro, entregue um Bluff Rod ao Escultor para começar outra prova: suba o percurso sem voar, teleportar, quebrar ou colocar blocos.""",
          "S:mowziesmobs:umvuthana_grove|Encontre o bosque;~A:mowziesmobs:sneak_grove|Entre disfarçado;A:mowziesmobs:sculptor_challenge|Vença a prova do Escultor", "p18mg_mz1", "250;C:kit_exploracao", icon="minecraft:sunflower"),

        # Cataclysm
        N("p18mg_ct1", "A forja das almas", "Netherite Monstrosity",
          """O Monstrous Eye leva quatro baldes de lava, dois Netherite Scrap, blackstone e um Ender Eye. Ele procura a Soul Forge, no Nether.
          O chefe carrega o ataque com lava. Lute longe das poças e com resistência a fogo.
          Ela deixa a Infernal Forge, um martelo que também serve de picareta, e Lava Power Cells.""",
          "cataclysm:monstrous_eye;A:cataclysm:kill_monstrosity|Derrote a Netherite Monstrosity", "p11bd_04", "300;C:kit_exploracao", shape="hexagon"),
        N("p18mg_ct2", "A cidadela em ruínas", "Ender Guardian",
          """O Void Eye usa Shulker Shells, purpur e um Ender Eye. A Ruined Citadel fica nas ilhas do End.
          O Guardião puxa você e quebra o chão. Fique no centro e carregue Slow Falling.
          O prêmio é a Gauntlet of Guard, que puxa inimigos para perto de você.""",
          "cataclysm:void_eye;A:cataclysm:kill_ender_guardian|Derrote o Ender Guardian", "p11bd_04", "300;minecraft:shulker_shell*2", shape="hexagon"),
        N("p18mg_ct3", "O que dorme na areia", "Ancient Remnant",
          """O Desert Eye leva ouro, esmeralda, cacto e outros itens do deserto. Ele aponta para a Cursed Pyramid.
          Use o pincel na areia suspeita da pirâmide para acordar o chefe. Prepare-se antes de escovar o último bloco.
          Limpe os corredores antes. Lutar com o chefe e os guardas juntos é o pior cenário.""",
          "cataclysm:desert_eye;A:cataclysm:kill_remnant|Derrote o Ancient Remnant", "p11bd_04", "300;C:kit_exploracao", shape="hexagon"),
        N("p18mg_ct4", "Cidade afundada", "The Leviathan",
          """O Abyss Eye leva obsidiana, obsidiana chorona e um Ender Eye. A Sunken City fica no fundo do oceano, e o altar dela pede um Abyssal Sacrifice.
          A luta acontece na água. Leve respiração, visão noturna e velocidade de nado, ou não vale começar.
          Monte uma sala seca perto da entrada, com cama e baú.""",
          "cataclysm:abyss_eye;A:cataclysm:kill_leviathan|Derrote o Leviathan", "p11bd_04", "350;minecraft:sponge*4", shape="hexagon"),
        N("p18mg_ct5", "Lista completa", "Todos os chefes do Cataclysm",
          """Faltam Maledictus, na Frosted Prison, e Scylla, na Acropolis. O Cursed Eye e o Storm Eye mostram o caminho.
          Vá em grupo e troque de papel: um segura a atenção, outro cuida da cura.
          É um desafio de coleção. Nenhuma etapa do pack depende disto.""",
          "cataclysm:cursed_eye;cataclysm:storm_eye;A:cataclysm:kill_all_bosses|Derrote todos os chefes", "p18mg_ct1 p18mg_ct2 p18mg_ct3 p18mg_ct4", "800;C:kit_exploracao;C:pacote_decoracao", shape="hexagon", size=1.25),

        # Ice and Fire
        N("p18mg_if1", "Mesa do bestiário", "Transforme manuscritos em páginas",
          """O Bestiary Lectern gasta manuscritos para liberar páginas novas. As de dragão explicam fases, comida e fraquezas.
          Leia antes de caçar. Muita criatura do mod tem um jeito seguro de ser vencida ou domada.
          Manuscritos sobrando podem ficar no baú do grupo.""",
          "iceandfire:lectern", "p10m_iaf", "80;minecraft:paper*16"),
        N("p18mg_if2", "Montaria alada", "Hippogryph",
          """Hippogryphs vivem em montanhas. Jogue pés de coelho no chão perto de um até ele aceitar você.
          Depois de domado, ele carrega sela e voa. É mais simples e mais seguro que um dragão.
          Leve um estábulo coberto em conta: ele não gosta de ficar solto perto de monstros.""",
          "A:iceandfire:iceandfire/tame_hippogryph|Dome um Hippogryph", "p18mg_if1", "150;minecraft:saddle", icon="minecraft:rabbit_foot"),
        N("p18mg_if3", "Primeiro dragão", "Escolha o menor da região",
          """Ataque de dia, com arco e resistência ao elemento dele. Dragões dormem; o primeiro golpe pode ser seu.
          O corpo fica no chão e guarda escamas, carne, sangue e, por último, ossos. Use garrafas vazias para o sangue antes do resto.
          Só as fêmeas adultas rendem um ovo.""",
          "A:iceandfire:iceandfire/kill_if_dragon|Derrote um dragão", "p11bd_06", "300;minecraft:glass_bottle*16", icon="iceandfire:dragonbone", shape="hexagon"),
        N("p18mg_if4", "Ovo no calor certo", "Criar em vez de caçar",
          """Ovo de fogo choca em fogo aceso, ovo de gelo em água fria e ovo de raio sob chuva. Fique por perto quando ele abrir.
          Dragon Meal acelera o crescimento. A Dragon Flute faz pousar um dragão que saiu voando.
          Um dragão adulto não cabe na casa. Faça o pouso antes.""",
          "A:iceandfire:iceandfire/dragon_egg|Obtenha um ovo de dragão;iceandfire:dragon_flute;iceandfire:dragon_meal*4", "p18mg_if3", "300;minecraft:bone_meal*32"),

        # Dimensões
        N("p18mg_tf1", "Os três caminhos do crepúsculo", "Labirinto, Cavaleiros e Yeti",
          """Depois do Lich, três rotas ficam livres. O Labirinto leva à Hidra, a cripta dos Cavaleiros leva à torre do Ur-Ghast e a caverna do Yeti leva à Rainha da Neve.
          O Labirinto só conta quando você come o Meef Stroganoff: ele protege do calor do Fire Swamp. Do Yeti, leve o pelo, que protege do frio.
          Quem vence Hidra, Ur-Ghast e Rainha da Neve abre o caminho para as terras altas.""",
          "A:twilightforest:progress_labyrinth|Conclua o Labirinto;A:twilightforest:progress_knights|Vença os Cavaleiros;A:twilightforest:progress_yeti|Vença o Alpha Yeti", "p11bd_01", "400;C:kit_exploracao", icon="twilightforest:lich_trophy"),
        N("p18mg_tf2", "Mesa que desfaz", "Uncrafting Table",
          """A Uncrafting Table desmonta itens nos ingredientes e cobra experiência. A receita põe um Maze Map Focus no centro de oito bancadas.
          O foco aparece no Labirinto e às vezes com os Minotauros.
          Compare o custo antes: às vezes o ingrediente novo sai mais barato.""",
          "twilightforest:uncrafting_table", "p18mg_tf1", "120;minecraft:experience_bottle*8"),
        N("p18mg_ae1", "Prata e ouro", "As duas masmorras finais do Aether",
          """No templo de prata, vença Valquírias para juntar medalhas e desafiar a rainha. No de ouro, o Sun Spirit só sente o gelo que você rebate nele.
          Resistência a fogo ajuda na de ouro, e um arco ajuda pouco nas duas.
          Uma Regeneration Stone, da prata, faz muita diferença na última.""",
          "A:aether:silver_dungeon|Vença a masmorra de prata;A:aether:gold_dungeon|Vença a masmorra de ouro", "p11bd_03", "400;C:kit_exploracao", icon="aether:enchanted_gravitite", shape="hexagon"),
        N("p18mg_ae2", "Pássaro de criação", "Incubadora de Moa",
          """O Incubator do Aether choca ovos de Moa e queima tochas de Ambrosium. A receita leva oito Holystone e uma dessas tochas.
          Alimente o filhote com pétalas de Aechor até ele crescer. Só um Moa nascido na incubadora aceita sela.
          A cor decide os pulos no ar: três no azul, quatro no branco e oito no preto, o mais raro.""",
          "aether:incubator;A:aether:incubate_moa|Choque um Moa", "bs_aether", "150;minecraft:saddle"),
        N("p18mg_dd1", "Templo sob o sculk", "Mais fundo no Otherside",
          """O Otherside esconde templos antigos entre as raízes. Procure por construções que não combinam com o bioma.
          O Reinforced Echo Shard junta Warden Carapace, Echo Shards e membrana de Phantom. Ele é a base da armadura do Warden.
          Leve lã para abafar passos e blocos para tampar corredores.""",
          "A:deeperdarker:main/find_ancient_temple|Encontre um templo;deeperdarker:reinforced_echo_shard", "p11bd_05", "300;minecraft:echo_shard*2", shape="hexagon"),
        N("p18mg_ug1", "Guardião esquecido", "O chefe das catacumbas",
          """As catacumbas do Undergarden guardam os Forgotten e um Guardião. Ele é lento e muito resistente.
          Escolha uma sala larga, bata e recue. Leve comida para uma luta longa.
          As pepitas dele formam o Forgotten Ingot, que pertence à Era V.""",
          "A:undergarden:undergarden/catacombs|Entre nas catacumbas;A:undergarden:undergarden/kill_forgotten_guardian|Derrote o Guardião", "p10m_undergarden", "300;C:kit_exploracao", icon="undergarden:cloggrum_ingot", shape="hexagon"),
    ]


def build() -> list[dict]:
    return [
        tree_chapter("guia_magia_feiticos", "Magia · Ajudantes, rituais e grimórios",
                     "O que fazer depois do primeiro feitiço", "ars_nouveau:apprentice_spell_book", _spells()),
        tree_chapter("guia_magia_natureza", "Magia · Mana e aura",
                     "Botania e Nature's Aura além do básico", "botania:rune_mana", _nature()),
        tree_chapter("guia_magia_ocultismo", "Magia · Espíritos, sangue e círculos",
                     "Occultism, Neo Vitae, EvilCraft, Forbidden & Arcanus e Mahou Tsukai", "occultism:dimensional_matrix", _occult()),
        tree_chapter("guia_genesis_laboratorio", "Projeto Genesis · Espécies e laboratório",
                     "Frascos, ovos, tanques e uma segunda rota de fósseis", "jurassicreborn:egg_processor", _genesis_lab()),
        tree_chapter("guia_genesis_parque", "Projeto Genesis · Operação do parque",
                     "Cercas, dardos, rações, passeio e abertura", "jurassicreborn:jp_car_gate", _genesis_park()),
        tree_chapter("guia_combate_equipamentos", "Combate · Artefatos, encantos e gemas",
                     "Equipamento que se acha, se estuda e se melhora", "apothic_enchanting:hellshelf", _equipment()),
        tree_chapter("guia_combate_chefes", "Combate · Chefes e desafios",
                     "Como chegar, o que levar e quando bater", "cataclysm:void_eye", _bosses()),
    ]
