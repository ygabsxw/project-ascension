# Project Ascension — EXPANSION.md

**Versão alvo:** 0.9.0 (expansão da candidata local 0.8.0)  
**Plataforma:** Minecraft 1.21.1 · NeoForge 21.1.269 · Java 21  
**Idioma:** português brasileiro (nomes originais de itens quando úteis)  
**Destinatários:** Codex e Antigravity

## 1. Mandato e prioridades

Transformar a base já implementada em um modpack amplo no estilo ATM, com identidade própria: dez eras, engenharia industrial, veículos físicos, exploração terrestre/aquática/espacial, genética, magia, construção e endgame poderoso. A dificuldade deve vir de aprender, automatizar e explorar, não de repetir tarefas ou fabricar milhares de itens manualmente. Solo e cooperativo devem ser igualmente viáveis.

Este documento complementa AGENTS.md, ROADMAP.md, MODLIST.md, PROGRESSION.md, QUESTS.md, RECIPES.md, BALANCING.md, EXPLORATION.md, STRUCTURES.md, MULTIPLAYER.md e PERFORMANCE.md. Em conflitos de escopo, aplicar as prioridades desta expansão; preservar decisões técnicas comprovadas e IDs existentes. Ler PROGRESS.md antes de alterar qualquer coisa. Não reimplementar fases 0–8. Implementar de verdade, não apenas escrever relatórios. Trabalhar uma fase por sessão, registrar progresso e parar no limite da fase solicitada. Não fazer commits automaticamente; não sobrescrever mundos do jogador. Não exigir aprovação para decisões reversíveis. Não baixar executáveis ou JARs de origem duvidosa.

### Base documental e lacunas

A lista de mods e PROGRESS(1).md fornecidos registram 226 JARs no lock, core 225/217, visual 226/217, fallback 224/216 (cliente/servidor), 185 quests, 28 capítulos, 10 eras, 9 estágios, 37 receitas próprias de bancada, 42 materiais com EMC explícito e 53 exclusões. A revisão posterior ampliou os complexos e acrescentou o porto: 11 estruturas naturais e 5 schematics (16 modelos). Não confundir contagem histórica de 10 estruturas com a revisão mais recente. Conferir a árvore real, pois os relatórios são snapshots.

A fase 8 produziu candidata local, não publicação nem campanha integral validada. O cliente M5 apresentou OOM com 8 GiB e iniciou com 9 GiB após ModernFix e cache Every Compat; JEI levou cerca de 89 s para indexar. Servidor iniciou, salvou e reabriu. Faltam dois jogadores reais, voo com DH, Windows, importação Prism/download limpo, campanha em sobrevivência, fusão real e inspeção das estruturas no terreno. Existem erros Garnished/Create, Sable/Copycats e receitas de terceiros. Cosmonautics iniciou em sandbox, sem ponte Ad Astra. Lost Cities está em dimensão separada, não cidades naturais do Overworld. As estruturas atuais têm interiores e loot, mas vários veículos/máquinas são cenográficos e o parque não gera dinossauros. Não declarar essas funcionalidades completas por testes estáticos.

| Indicador | Base | Alvo orientativo 0.9 |
|---|---:|---:|
| JARs externos (inclui bibliotecas) | 226 | 300–400; até 500 apenas se sustentável |
| Quests | 185 | 1.000–1.400 úteis |
| Capítulos | 28 | 50–70 |
| Tipos de estruturas próprias | 11 | 30–50 |
| Variações estruturais | conferir | 80–150 |
| Schematics | 5 | 25–40 |
| Eras | 10 | 10 preservadas |

Números são metas de conteúdo, não quotas. Não instalar mods redundantes ou gerar quests vazias para atingir contagem. Se houver restrição de RAM, priorizar conteúdo e quests, reduzir duplicações cosméticas e oferecer perfis opcionais compatíveis.

## 2. Processo de seleção de mods

Todos os nomes abaixo são candidatos a verificar, não afirmações de que exista release compatível. P0 = prioridade alta, P1 = expansão desejada, P2 = opcional/experimental. Consultar páginas oficiais Modrinth, CurseForge, GitHub do autor e Maven oficial; ausência em uma plataforma não é rejeição automática. Registrar URL, projeto/file ID, versão exata, loader, MC, dependências, lado, licença, hash, status e motivo. Validar metadados do JAR e compatibilidade com Create 6.0.10, Sable 2.0.7, Aeronautics 1.3.3, Sodium 0.8.15 e demais versões fixadas. Não inventar IDs ou versões. Não instalar Forge/Fabric incompatível por simples renomeação; não introduzir Connector como solução padrão. Se já instalado, ampliar integração, não duplicar. Atualizar dependências apenas quando necessário e registrar rollback. Classificar cada candidato como integrado, já presente, substituído, incompatível, experimental ou adiado com alternativa concreta. Não rejeitar beta automaticamente; exigir teste focalizado e fallback. Não empilhar dois ports com mesmo modId.

## 3. Fase 9 — Expansão tecnológica (Sol médio; Astra alto para conflitos)

Preservar Create, Mekanism e módulos, Modern/Extended Industrialization, Oritech, IE, IF, PneumaticCraft, Ender IO, Actually Additions, Powah, Extreme Reactors, AE2/ExtendedAE/AdvancedAE, RS2, XNet, Pipez, Modular Routers, Integrated Dynamics e complementos, Super Factory Manager, RFTools Builder, CC Tweaked/Advanced Peripherals, ProjectE, Replication, Productive Bees, Mystical Agriculture, Hostile Neural Networks, Draconic e Re:Avaritia.

| Candidato | Prioridade | Uso/integração |
|---|---|---|
| Flux Networks | P0 | Rede FE sem fio; liberar após infraestrutura elétrica/digital |
| LaserIO | P0 | Logística de itens/fluidos/energia, alternativa a XNet |
| Just Dire Things | P0 | Máquinas, ferramentas e automação; controlar aceleração e itens OP |
| Advanced Generators | P0 | Turbinas e combustíveis industriais; unificar fluidos |
| Productive Metalworks | P0 | Fundição, ligas e moldes integrados |
| More Mekanism Machines / Mekanism Machine addon equivalente | P0 | Máquinas adicionais; verificar nome oficial e tier |
| Applied Mekanistics | P0 | Armazenamento químico AE2 |
| QuarryPlus | P1 | Mineração automatizada com custo energético e limites |
| Entangled | P1 | Acesso remoto; respeitar claims e chunk loading |
| Industrial Foregoing: Souls | P1 | Aceleração; limites de ticks e EMC |
| AE2 Things | P1 | Células adicionais; evitar bypass de progressão |
| Wireless Chargers | P1 | Recarga sem fio |
| RFTools Utility | P1 | Utilidades, controle e automação |
| Modular Force Field System (MFFS) | P1 | Campos de força e contenção |
| Building Gadgets 2 | P0 | Construção de megafábricas |
| Construction Wand | P2 | Somente se agregar ao Construction Sticks existente |
| Modular Machinery Reborn | P1 | Multiblocos próprios para endgame, se API estável |
| Modular Beehives / addons Productive Bees | P2 | Automação apícola sem duplicar sistemas |
| Industrial Foregoing addons, Mekanism additions compatíveis | P1 | Selecionar por máquinas realmente novas |
| Powah addons, Energy Meter, Cable Tiers | P2 | Diagnóstico e redes; confirmar projetos exatos |
| AE2 Wireless Terminals, ME Requester, AE2 Import Export Card, AE2 Network Analyser | P1 | Autocrafting, manutenção de estoque e diagnóstico |
| Refined Storage 2 addons oficiais/compatíveis | P1 | Paridade de rotas com AE2, sem instalar addons RS1 |
| Advanced Mining Dimension / Mining Gadgets | P1 | Mineração avançada; dimensão não pode substituir exploração obrigatória |
| Compact Machines | P2 | Automação compacta; avaliar chunks e Sable |
| Tesseract (mod funcional), Ender Storage | P1 | Transporte remoto, sem confundir com biblioteca Tesseract API |
| Trash Cans, TrashSlot | P2 | Descarte e qualidade de vida |
| Modular Powersuits, Simply Jetpacks 2 | P2 | Só se não redundantes com Mekanism/Create |
| Applied Energistics addons de autocrafting e armazenamento | P1 | Seleção por função, sem sobrepor AdvancedAE/ExtendedAE |

Não adicionar GregTech; Thermal Expansion somente se futuramente houver release legítima compatível e justificativa; AllTheOres redundante com Almost Unified. Priorizar novos processos industriais e multiblocos, não mais cinco geradores iguais. Cada mod integrado recebe trilha de quests, política de eras e EMC, receitas interoperáveis e documentação. Manter rotas alternativas de tecnologia; nenhum mod industrial secundário obrigatório em toda campanha.

## 4. Fase 10 — Natureza, magia, decoração, qualidade de vida (Sol médio)

Preservar Regions Unexplored, Naturalist, Alex's Mobs/Caves e Citadel port atual, Hybrid Aquatic, Aquaculture, Upgrade Aquatic, Jurassic Reborn, Farmer's Delight, Let's Do Foundation/Meadow/Vinery/HerbalBrews, Ars, Iron's, Occultism, Forbidden & Arcanus, Mahou, EvilCraft, Neo Vitae, Macaw's, Handcrafted, Another Furniture, Beautify, Cluttered, Supplementaries, Amendments, Chipped, Chisel Reborn, Rechiseled, FramedBlocks, Factory Blocks, Every Compat e SecurityCraft.

| Candidatos | Prioridade | Objetivo |
|---|---|---|
| MineColonies + Structurize e dependências | P0 | Colônias vivas opcionais, trabalhadores, guardas, produção |
| Ice and Fire (port legítimo), Botania Revived | P1 | Reavaliar exclusões por origem; não substituir Citadel sem necessidade |
| Serene Seasons | P0 | Estações e agricultura; não tornar comida frustrante |
| Dynamic Trees + compat de Regions Unexplored | P2 | Árvores naturais; não instalar se quebrar worldgen |
| Let's Do Bakery, Farm & Charm, Candlelight, Beachparty, Brewery, Camping | P1 | Comida, agricultura, lazer, decoração |
| Let's Do BloomingNature | P2 | Apenas se não duplicar biomas |
| Farmer's Delight addons: Nether's Delight, End's Delight, Ocean's Delight, Delightful | P1 | Culinária de exploração; confirmar ports |
| Ecologics, Friends & Foes, Critters and Companions, Untamed Wilds | P1 | Fauna e ecossistemas; controlar densidade de entidades |
| Better Animals Plus, Animal Feeding Trough, Domestication Innovation | P2 | Animais e manejo, se versões disponíveis |
| Ars Elemental, Ars Creo, Ars Énergistique, Ars Additions | P1 | Integração magia/engenharia/AE2 |
| Iron's Spells addons, Reliquary, Hexerei, Nature's Aura, Blood Magic | P1 | Magia variada; escolher conteúdo compatível e não obrigatório |
| The Bumblezone, Blue Skies, The Undergarden, The Aether addons | P1 | Dimensões opcionais com recompensas próprias |
| Incendium (datapack legítimo), Terralith, Biomes O' Plenty | P2 | Incendium avaliar conflitos Nether; não empilhar Overworld por padrão |
| YUNG's Bridges, Extras, Better Caves, Better Ocean addons | P1 | Complementar estruturas atuais se houver versão |
| MineJurassic: Hammond's Legacy | P0 | Sinalização, cercas e decoração de parques; reavaliar bloat |
| MrCrayfish's Furniture: Refurbished | P0 | Casas modernas, móveis funcionais |
| Simply Light, Additional Lights, Macaw's Holidays | P1 | Iluminação e decoração |
| Decorative Blocks, Decorative Blocks equivalente | P1 | Construção rústica |
| LittleTiles ou Chisels & Bits | P2 | Microblocos; escolher um, testar memória e física |
| Lightman's Currency | P1 | Comércio opcional entre jogadores, não monetização real |
| Exposure, Camera Mod | P1 | Fotografias e decoração; evitar duplicação |
| Supplementaries Squared, Handcrafted addons, Rechiseled addons | P1 | Mais detalhes arquitetônicos |
| BlockCarpentry, ArchitectureCraft equivalente, Domum Ornamentum | P2 | Formas e arquitetura se não redundantes |
| AmbientSounds, Sound Physics Remastered, Falling Leaves, Particular, Visuality | P1 | Imersão, preferencialmente opcionais cliente |
| Snow! Real Magic!, Effective equivalente | P2 | Clima e efeitos; testar renderização |
| Simple Voice Chat | P0 | Voz por proximidade; opcional, configurar porta e privacidade |
| Better Advancements, Advancement Plaques, BetterF3, AppleSkin (já presente) | P1 | Interface e informação |
| Inventory Profiles Next, Crafting Tweaks, Mouse Tweaks (já presente), ShulkerBoxTooltip | P1 | Inventário e crafting; sem conflito de atalhos |
| JEI Integration, Just Enough Resources, Just Enough Professions, Just Enough Breeding | P1 | Receitas, drops, profissões, animais; verificar carga de indexação |
| EMI | P2 | Alternativa ao JEI, não duplicar indexação sem benefício |
| FTB Backups 2, FTB Filter System, FTB Ranks | P1 | Administração, backups e permissões; preservar ferramentas existentes |
| FancyMenu, Better Loading Screen equivalente | P2 | Identidade visual, menus simples e acessíveis |

Não duplicar Jurassic Reborn com Jurassic Revived ou Unusual Prehistory 2; manter reservas. Não exigir MineColonies, magia ou agricultura na rota principal salvo alternativa equivalente. Ajustar spawn, drops, loot e desempenho antes de liberar novas dimensões.

## 5. Fase 11 — Livro de quests completo (Sol médio)

Expandir `tools/questbook_data/`, `tools/questbook_lib.py`, `tools/generate_questbook.py` e pipeline existente. Preservar chaves semânticas e IDs FTB 64-bit positivos (nibble 1–7); nunca renumerar as 185 quests existentes. Preservar 14 links e recompensas quando válidos. Usar IDs reais dos registries, não nomes imaginados. Não editar apenas SNBT gerado; fonte canônica deve produzir o resultado. Reconciliar quests com mods efetivamente aceitos nas fases 9/10 e complementar após fase 13.

| Trilha | Meta total (inclui existentes) |
|---|---:|
| Primeiros passos, eras e campanha | 80 |
| Create, automação mecânica, trens e veículos | 160 |
| Mekanism e energia nuclear | 100 |
| Modern Industrialization | 100 |
| Oritech | 65 |
| Outros industriais e logística | 150 |
| AE2, RS e autocrafting | 80 |
| Espaço e planetas | 100 |
| Exploração terrestre e aquática | 100 |
| Magia, bosses e combate | 100 |
| Genesis e genética | 70 |
| Agricultura, fauna e colônias | 65 |
| ProjectE, Draconic, Avaritia e endgame | 100 |
| Construção e decoração | 50 |
| **Total orientativo** | **1.320** |

### Padrão didático obrigatório

Cada capítulo começa com objetivo, pré-requisitos e utilidade. Cada quest ensina uma ação concreta: o que é, por que usar, materiais, montagem, energia/pressão/RPM, entrada/saída, configuração, como conferir funcionamento, erros comuns e próxima automação. Textos PT-BR curtos e precisos, nomes JEI reconhecíveis. Usar imagens/ícones próprios ou licenciados quando úteis, não inventar interfaces. Evitar quests de apenas obter cada bloco decorativo. Separar trilhas obrigatórias, aprendizado opcional e megaprojetos. Recompensas úteis sem entregar máquinas avançadas antes da era; preferir componentes, consumíveis, comida, decoração e XP. Tarefas de detecção real quando API permite; quando não permite, checklist manual explicitamente identificado. Não fingir detectar funcionamento com simples posse do item.

Exemplos de sequência: Create roda d'água → stress → prensa → mixer → latão → esteira → filtros → linha automática → logística de pacotes → trem → avião → manutenção. Mekanism energia → cabos → enriquecimento → 2x/3x → gases → fábricas → 4x/5x opcional → fissão com SCRAM e descarte → polônio → SPS → fusão → MekaSuit. AE2 meteorito → inscriber → energia → canais → terminais → células → padrões → providers → autocrafting → químicos → diagnóstico. MI vapor → bronze → eletricidade → tiers → multiblocos → automação. Oritech máquinas → processamento → upgrades → logística → energia. Genesis fósseis → limpeza → DNA → sequenciamento → síntese → embrião → incubação → alimentação → contenção → aquário/aviário/parque. Espaço combustível → oxigênio → checklist → lançamento → pouso → retorno → amostra → automação → planetas avançados. Cada planeta real recebe guia de riscos, recursos e retorno. Magia recebe trilhas por mod e bosses; não exigir todos.

Layout: grupos temáticos, mapa das dez eras, capítulos por mod e tier, links cruzados sem ciclos, legendas de obrigatório/opcional, espaçamento legível em GUI e navegação sem mural gigante. Não duplicar marcos oficiais. Compartilhar marcos por equipe; aprendizado e loot pessoal quando apropriado. Garantir que novo membro recebe estágio correto sem liberar etapas indevidas. Validar DAG, IDs, referências, recompensas e carregamento FTB em lote; inspeção visual e playtest por amostragem, não mil testes manuais repetidos.

## 6. Fase 12 — Cidades, estruturas e schematics (Astra médio; Sol médio para variações)

Preservar as 11 estruturas ampliadas: field_lab, industrial_bunker, aeronautics_hangar, rail_depot, abyssal_research_station, ocean_platform, abandoned_port, genesis_digsite_lab, genesis_research_paddock, lunar_crashed_probe, mars_colony_outpost. Preservar loot de marcos, IDs e schematics existentes. Usar `tools/nbt_lib.py`, `tools/generate_structures.py`, `tools/audit_structures.py`, `pack/structures/manifest.json` e visualizador existente. Gerar NBT/JSON original, DataVersion compatível, jigsaw quando apropriado. Licenciar autoria própria e registrar licença de qualquer modelo importado; não copiar mapas protegidos sem autorização.

### Catálogo de novos tipos (priorizar os primeiros de cada grupo)

- Urbano: cidade moderna abandonada rara no Overworld, bairro residencial, hospital, shopping, metrô, estação de energia, centro comercial, escola, hotel, praça, edifício administrativo, vila medieval e vila industrial. Cidade modular com ruas, lotes, iluminação, esgoto e interiores; não uma caixa gigante. Lost Cities continua dimensão opcional, não substitui cidade natural.
- Industrial: usina nuclear abandonada, refinaria, fábrica de automóveis, fábrica de eletrônicos, bunker de pesquisa, mina profunda, complexo hidrelétrico, centro de dados, depósito logístico e laboratório de materiais. Máquinas funcionais somente se não concederem progressão gratuita; distinguir cenário de máquina utilizável.
- Mar: Atlantis/cidade submersa modular, grande naufrágio cargueiro, navio de pesquisa naufragado, submarino acidentado, estação abissal avançada, farol, doca seca, ruína de templo submerso, laboratório de fauna marinha. Docas com dimensões suficientes para submarinos; pressão/oxigênio coerentes.
- Genesis: ilhas inspiradas em Nublar e Sorna (originais, sem copiar mapas), centro de visitantes, laboratório genético, recinto de herbívoros, recinto de carnívoros, aviário, lagoa de répteis aquáticos, estação de monotrilho, centro veterinário, instalação de quarentena e bunker de operações. Ilha rara como conjunto de estruturas, não forçar alteração global de biomas. Usar fósseis, rastros e narrativa ambiental; dinossauros vivos apenas com spawn controlado e compatível com Jurassic Reborn.
- Espaço: centro de lançamento terrestre, colônia lunar, mina lunar, estação orbital abandonada, cargueiro espacial, laboratório de Vênus, base de Mercúrio, colônias em luas/planetas efetivamente existentes, ruínas alienígenas, observatório, instalação de antimatéria e santuário Draconic. Europa/oceanos extraterrestres somente se dimensão e mecânica suportarem; não inventar planeta.

Selecionar 30–50 tipos totais, com 2–4 variações relevantes por família (80–150 orientativo), não contar rotações como novos modelos. Cidades por peças jigsaw e pools ponderados, limites de extensão e raridade, evitar colisão com vilas e dungeons, ajustar fundações ao terreno. Estruturas raras devem ser localizáveis por bússola/quest sem caminhada interminável. Não gerar chunks em massa no boot. Não substituir mundo existente: novos chunks ou mundo novo. Validar terreno, água, gravidade, acesso, loot, iluminação e tamanho; visualizador não substitui render real.

### Biblioteca Schematicannon

25–40 modelos totais: casas, mansão, galpão, fábrica modular, armazém, laboratório, usina cenográfica, aeroporto, hangar, estação ferroviária, ponte, porto, doca, base submarina, aquário, parque, recintos, aviário, centro de visitantes, estufa, fazenda, colônia lunar/marciana, estação orbital, carro, avião, barco, submarino. Separar plantas decorativas de veículos funcionais; para estes, instruções de montagem, massa, propulsão, controle, combustível, segurança e desmontagem. Não prometer que Schematicannon restaura entidades, sublevels ou NBT de máquina sem testar. Materiais listados e custo justo; sem duplicação de inventários. Importação de construções comunitárias somente com licença e atribuição.

## 7. Fase 13 — Veículos e espaço (Astra alto)

Preservar Aeronautics/Offroad, Sable, Deep Seas, Steam 'n' Rails, TFMG Community, Diesel Generators, New Age, Crafts & Additions, Connected, Copycats+, Enchantment Industry, Power Loader, Slice & Dice, Garnished, Jetpack, Stuff 'N Additions, Dragons Plus, Deco e Design n' Decor. Corrigir erros localizados de Garnished e Sable/Copycats com atualização compatível, configuração ou patch mínimo; documentar receita/bloco afetado e alternativa.

| Candidato | Prioridade | Objetivo |
|---|---|---|
| Create: Big Cannons | P1 | Engenharia e defesa opcional, sem PvP obrigatório |
| Create: Ultimate Factory | P0 | Integração de processos industriais |
| Create: Central Kitchen | P1 | Automação alimentar |
| Create: Mechanical Extruder | P1 | Produção de materiais, balancear geração infinita |
| Create: Numismatics | P1 | Economia opcional |
| Create: Bells & Whistles, Interiors | P1 | Trens e interiores |
| Create: Dreams & Desires, Bitterballen | P1 | Máquinas e processamento |
| Create: Propulsion, Flight Control, Aeronautics addons/Offroad/Simulated | P0 | Controle e veículos; identificar projetos reais e não duplicar módulos já embutidos |
| Create: Cosmonautics | P0 experimental | Foguetes físicos e órbita |
| Ad Astra: Giselle Addon, Extra Additions | P1 | Equipamentos e conteúdo espacial |
| Immersive Aircraft, Man of Many Planes | P2 | Alternativas simples de aeronaves, não substituir engenharia Create |
| Advanced Rocketry Beyond, Create Aeronauten | P2 sandbox | Alternativas apenas se Cosmonautics/Ad Astra não atenderem |
| Create: Interactive, Valkyrien Skies addons | P2 sandbox | Não misturar motores físicos por padrão; avaliar somente se necessário |
| Create Astral | referência | Modpack Fabric 1.18.2; não instalar como addon |

### Ponte espacial

Cosmonautics já iniciou isoladamente em `dist/p3-cosmonautics/`, com dimensões rocketnautics próprias. Inspecionar APIs e licença antes de propor bridge Java NeoForge. Objetivo: foguete físico construído pelo jogador, combustível/oxigênio, seleção de destino, viagem/pouso/retorno, preservar sublevel, passageiros, inventário, orientação e claims; aplicar gravidade e requisitos de Ad Astra e progressão por tier. Não teleportar estruturas por comandos frágeis nem duplicar entidades. Tratar desconexão, falha de energia, destino bloqueado, recuperação e persistência. Implementar prova de conceito em sandbox; se APIs não suportarem transferência segura, manter Ad Astra como rota principal e Cosmonautics como perfil experimental separado com quests próprias, sem prometer integração. Não criar dependência obrigatória do bridge na campanha.

Veículos devem ter propósito: transporte de minério, abastecimento, exploração aérea, mergulho, carga ferroviária, expedições espaciais. Fornecer modelos iniciais e avançados, tutoriais e resgate. Validar em movimento, não só assemble por comando. Evitar chunkloader ilimitado e movimento dentro de claims alheios. Distant Horizons + SSRD devem permitir paisagem e veículos distantes quando suportado, sem sacrificar fallback.

## 8. Fase 14 — Integração de receitas, eras e balanceamento (Astra alto)

Manter `pack/progression/eras.json`, KubeJS, Chapters, FTB Quests/Teams, Almost Unified e política ProjectE como fontes canônicas. Dez eras: I Pedra, II Metais, III Mecânica, IV Elétrica, V Digital, VI Nuclear, VII Espacial, VIII Interplanetária, IX Cósmica, X Ascensão (preservar nomes/IDs reais). Desbloquear tiers e receitas, não mods inteiros. Pelo menos duas rotas alternativas para marcos quando possível. Não mover equipamentos já liberados sem plano de migração. Manter 14 itens originais, 37 receitas e duas rotas finais como base; adicionar componentes apenas quando realmente conectarem sistemas.

| Era | Integração desejada |
|---|---|
| I–II | Ferramentas, comida, mineração, fósseis e ruínas; decoração livre |
| III | Create, latão, automação mecânica, trens/veículos iniciais |
| IV | FE, processamento, geradores, fluidos, logística inicial, mergulho |
| V | AE2/RS, automação digital, DNA, redes avançadas, transmutação conforme gates atuais |
| VI | Fissão/fusão, multiblocos, infraestrutura de lançamento e pressão |
| VII | Lua/Marte, amostras e retorno; foguetes iniciais sem exigir antimatéria |
| VIII | Planetas avançados, antimateria, Wyvern/MekaSuit conforme base |
| IX | Draconic, fusão avançada, Gem, voo gravitacional |
| X | Chaotic/Infinity, Núcleo da Ascensão e megaprojetos opcionais |

Criar cadeias cruzadas: placas e ligas unificadas Create/IE/MI/Mekanism/Oritech; combustíveis TFMG/Diesel/PneumaticCraft/Ad Astra com conversões balanceadas; químicos AE2/Mekanism; logística de máquinas e autocrafting; genética alimentada por indústria; magia como rota alternativa de recursos, não barreira obrigatória. Usar tags e serializers reais, preservar receitas alternativas, evitar conflito Polymorph. Não impor 10 mods para cada craft. Exploração inicial única de recurso por região/planeta, depois automação via abelhas, agricultura, replicação ou processamento condicionado à descoberta. Não permitir EMC, quarry ou dimensão de mineração pular primeira visita. Garantir retorno e alternativa se loot raro falhar; amostras não devem depender exclusivamente de RNG.

### ProjectE e itens poderosos

Preservar whitelist de 42 valores e 53 exclusões explícitas, inferência recursiva desligada e relógio limitado a 2 ticks de bônus conforme relatório. Novos itens sem EMC por padrão; permitir materiais comuns após análise de conversões, excluir componentes de era, minérios extraterrestres, máquinas, DNA, boss drops, antimatéria e endgame. Testar loops com serraria, trituração, reciclagem, extrusores, abelhas, crops, replicação, condensadores, autocrafting, magia e fluidos. Não liberar Tome of Knowledge ou equivalentes para contornar descoberta. Preservar matéria escura/vermelha e equipamentos fortes com custos alcançáveis, sem grind artificial. Avaliar aceleração Just Dire Things/IF Souls e coletores para não destruir TPS ou economia.

Manter as duas rotas finais Draconic ou Avaritia, retorno do Núcleo da Ascensão e oito Infinity Ingots conforme fase 7. Verificar fusão orbital real (energia/injetores), autocrafting com sobras, custos em sobrevivência e ausência de softlocks. Endgame opcional: megafábrica automática, parque completo, cidade habitada, rede ferroviária, frota, base abissal, colônia espacial e desafio cósmico. Recompensas cosméticas ou utilitárias, não exigir tudo para concluir. Não nerfar equipamento OP até perder graça; poder deve recompensar infraestrutura construída.

## 9. Fase 15 — Otimização, QA, multiplayer e release (Astra alto para conflitos; Sol médio para ajustes)

Otimização começa antes da fase 9: medir baseline e aplicar mudanças seguras em cada lote. Manter Sodium, FerriteCore, ModernFix, Entity Culling, spark, SSRD e DH conforme perfis atuais. Não remover conteúdo por suposição. O problema comprovado é heap e indexação, não apenas FPS. Priorizar poda seletiva Every Compat (combinações de madeira/móveis pouco usadas), atlas/modelos sob demanda, cache em disco, reduzir duplicações de blocos e recipes JEI, sem apagar IDs de mundos existentes sem migração.

| Candidato de otimização | Alvo | Condição |
|---|---|---|
| ImmediatelyFast | GUI/render | Reavaliar somente sandbox: histórico Flywheel/DH/Metal |
| Lithium | ticks/IA | Sandbox: risco Sable/Rapier e colisão |
| Noisium | worldgen | Verificar NeoForge e compat de dimensões |
| C2ME | geração paralela | Experimental; risco de concorrência, não padrão |
| Alternate Current | redstone | Validar máquinas Create e comportamento vanilla |
| FastSuite, FastWorkbench, FastFurnace | receitas | Medir benefício e conflito ModernFix/KubeJS |
| Clumps | orbes XP | Testar farms e progressão |
| AI Improvements | IA | Verificar versão e comportamento de animais/dinossauros |
| ServerCore | ticks/chunks | Não alterar física ou spawn sem medir |
| Let Me Despawn | entidades | Excluir pets, dinossauros, NPCs, veículos e mobs especiais |
| Dynamic FPS | cliente ocioso | Não interferir em multiplayer |
| More Culling | render | Testar Copycats, FramedBlocks, transparência e veículos |
| Sodium Extra, Reese's Sodium Options | configurações | Verificar versão e compatibilidade |
| Iris | shaders | Perfil visual opcional, testar DH/Flywheel/Sable; não exigir |
| Memory Leak Fix / Memory Settings | memória | Somente versão legítima e ganho comprovado, evitar redundância |
| Smooth Boot Reloaded / LazyDFU | boot | Só se aplicável à versão e não redundante |
| Krypton / Connectivity | rede | Verificar loader, ganho e estabilidade; não mascarar erros |
| Chunky | pré-geração | Ferramenta administrativa opcional, raio limitado e backup |
| Observable / profiling equivalente | diagnóstico | Desenvolvimento, não obrigatório em release |
| BadOptimizations, Fast IP Ping, Debugify | cliente/correções | Verificar compatibilidade exata e benefício |
| Embeddium, OptiFine, Rubidium | alternativas | Não empilhar com Sodium; evitar por padrão |

### Perfis e hardware

Preservar core (SSRD sem DH), visual (DH + SSRD), fallback (sem ambos). Novos mods puramente cliente podem ser opcionais; conteúdo de gameplay e registries devem ser iguais entre perfis que compartilham mundo/servidor. Não criar perfil reduzido de conteúdo que abra o mesmo save removendo blocos. Mac M5 16 GB: partir de Xms2G/Xmx9G e render 8/simulação 5, DH 64 LOD no visual, geração distante e atualização automática desligadas inicialmente; medir memória do sistema, swap e temperatura. Não subir heap indefinidamente. Se necessário reduzir LOD, partículas, entidades e combinações cosméticas. Não rodar dedicado + cliente no mesmo Mac de 16 GB por padrão. Windows 16 GB: começar equivalente e medir; 32 GB: testar 10–12 GiB conforme necessidade. Servidor dedicado separado: começar 6–8 GiB e ajustar por carga real, sem prometer capacidade. Java 21 ARM64 no Mac e x64 no Windows. Não usar flags JVM aleatórias; preservar StringDeduplication se benéfica. DH é prioridade visual, não obrigatório para jogar.

Medir mesma seed/rota, mesma configuração, boot até JEI pronto, heap/RSS, GC, FPS médio/1% low, TPS/MSPT mediana/p95, geração de chunks, voo, mergulho e base industrial. Meta de servidor 20 TPS com p95 abaixo de 50 ms em cenário representativo; cliente 60 FPS desejável, 30 estável como fallback, sem garantia. Comparar antes/depois e documentar hardware. Se regressão importante, isolar lote e reverter candidato, não refazer auditoria inteira. Limitar entidades, máquinas aceleradas, chunkloaders e redes de tubos; otimizar configuração antes de retirar conteúdo.

### Multiplayer e aceite

Preservar FTB Teams/Chunks/Ultimine/Essentials, Lootr, claims Aeronautics, Waystones, whitelist, autenticação online e PvP desligado por padrão. Base atual: 4 vagas, 150 claims e 12 chunks ativos; ajustar após teste. Testar duas contas reais: criar equipe, entrar/sair, marcos compartilhados, reconexão, loot individual, permissões de máquinas/veículos, travessia de claims, chunk loading, viagem dimensional, morte/retorno, backup e restauração. Não expor servidor sem configuração explícita; manter localhost por padrão e documentar rede/porta de voz. Não desativar autenticação para contornar testes. Solo deve completar tudo sem segundo jogador.

### Validação mínima e distribuição

1. Antes da expansão, guardar snapshot/backup 0.8.0, lock, configurações e save separado. Conferir três perfis e registrar baseline.
2. Por lote de mods, resolver dependências, verificar hashes/lados/modIds e iniciar dedicado/cliente quando relevante. Usar logs e testes existentes; não reiniciar a cada arquivo.
3. Rodar `tools/audit_progression.py`, `tools/audit_structures.py` e `tests/release.py` nos marcos relevantes, atualizar testes apenas para novas invariantes. Não mascarar falhas alterando testes para sempre passar.
4. Teste manual amostral: primeira era, fábrica Create, AE2 autocrafting, fissão/fusão, avião/carro/trem, submarino, Lua ida/volta, genética, cidade/estrutura, ProjectE, duas rotas finais e equipe. Distinguir simulação/creative de sobrevivência. Campanha integral requer jogador real; registrar pendente se indisponível.
5. Testar instalação limpa Prism/CurseForge conforme suporte, Windows e Mac, reabertura de save migrado em cópia, exportação dos três perfis, servidor, checksums, backup/restauração. Não embutir JARs sem permissão; preservar licenças e fontes. Publicação não autorizada automaticamente.
6. Atualizar README, SERVIDOR.md, CHANGELOG.md, MODLIST.md/lista-de-mods.md, catálogo, lock, docs de compatibilidade, guia de migração, manual de quests e PROGRESS.md. Gerar 0.9.0 candidata, não declarar release estável se aceite pendente.

## 10. Ordem de execução e uso de modelos

| Fase | Entrega | Modelo sugerido |
|---|---|---|
| 9 | Tecnologia + baseline de desempenho | Sol médio; Astra alto para conflitos |
| 10 | Natureza, magia, decoração, QoL | Sol médio |
| 11 | Quests ampliadas | Sol médio |
| 12 | Cidades, estruturas, schematics | Astra médio; Sol para variações |
| 13 | Veículos e espaço | Astra alto |
| 14 | Receitas, eras, EMC, endgame | Astra alto |
| 15 | Otimização, multiplayer, QA e release | Astra alto; Sol para ajustes |

Antigravity pode executar fases 9–12 com modelo competente de programação disponível, preservando os mesmos arquivos e locks. Não trabalhar simultaneamente nos mesmos arquivos. Fases 11 e 14 devem receber complementos após fase 13; não gerar quests para mods rejeitados. A cada fase registrar implementado, evidência, pendências, candidatos rejeitados e motivo, arquivos alterados, próximos três passos. Se limite acabar, deixar estado retomável; não declarar conclusão parcial como completa.

### Prompt inicial

> Leia AGENTS.md, EXPANSION.md, ROADMAP.md, PROGRESS.md e documentos relevantes. Preserve a candidata 0.8.0 e implemente efetivamente a fase 9 da expansão. Verifique os candidatos nas fontes oficiais, integre todos os compatíveis que agreguem conteúdo, registre alternativas e motivos dos demais. Faça baseline de memória/desempenho e correções seguras antes de ampliar o lock. Não refaça fases anteriores, não faça commits automaticamente, não reduza escopo sem justificativa e não execute testes redundantes. Atualize PROGRESS.md e encerre ao concluir a fase solicitada. Nas sessões seguintes substitua 9 pelo número da fase.

## 11. Critério final de sucesso

O jogador iniciante consegue aprender os principais mods pelo livro, construir fábricas e veículos úteis, explorar cidades, oceanos e planetas, criar dinossauros, decorar livremente e chegar a equipamentos poderosos por caminhos variados. A campanha não depende de grinding excessivo, RNG raro sem alternativa ou um único mod complexo. O pacote inicia, salva, reabre e funciona em solo e cooperativo com desempenho aceitável. Quantidade de mods é secundária à experiência. Toda limitação real permanece explícita.

**Nota de escopo:** esta especificação foi elaborada a partir da lista-de-mods.md e PROGRESS(1).md da 0.8.0 e das decisões de design anteriores. Os candidatos novos não tiveram versões ou compatibilidade individual verificadas nesta elaboração; essa resolução é tarefa de implementação. As metas são propostas ajustáveis, não evidências de conteúdo já instalado. Nenhum arquivo do modpack ou mundo foi alterado por este documento.
