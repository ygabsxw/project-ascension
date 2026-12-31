# Histórico do Project Ascension

## 0.9.2 · em preparo

- **Colônias do MineColonies:** as 12 colônias abandonadas cedem lugar às construções grandes (alcance 64 ou mais) e ao laboratório de campo; uma delas cruzou o campus em teste. Há menos colônias: por sorteio, cerca de 40% a menos em planície e savana, 10% a 25% na floresta, taiga, selva e deserto, e no máximo 72%. As nossas não mudam. Vale em área nova. Não testado em jogo.
- **Torre de piromante:** cede lugar ao bunker industrial (até uns 10% menos torres). Vale em área nova. Não testado em jogo.

## 0.9.1 · 31/12/2026 · Atualização integrada

Junta mobília e usina no relevo, máquinas, loot e barris, desempenho e shaders, e o JourneyMap. **Sem teste em jogo.** Passos e volta atrás em [docs/atualizacao-0.9.1.md](docs/atualizacao-0.9.1.md). Os itens abaixo, de 0.9.0, descrevem cada parte.

- **Versão `0.9.1`:** lock, pacotes (`project-ascension-0.9.1-*`), pastas `dist/0.9.1-*` e nome do servidor. Quem preparou a instância pelo código precisa preparar de novo.
- **Servidor:** saem SSRD, Xaero's Minimap e Xaero's World Map (`339 → 336` mods). Atualize o servidor antes dos jogadores.
- **SSRD removido** de todos os perfis: fazia a água piscar.
- **Shader inicial:** Complementary Reimagined `r5.10.1`, desligado. A pasta de ajustes do Mac fica no MakeUp.
- **Usina nuclear:** entra na regra de máquinas e barris por era.
- **Bunker industrial:** 21 cubos coloridos no alto das pilhas de estoque viram livros e caixotes, e o interior passa a `cave_air` para o broto do Biomes O' Plenty não nascer dentro. Vale em área nova. Não testado em jogo.
- **Brotos dentro das construções:** nos biomas do Biomes O' Plenty que espalham brotos, os cômodos com teto passam a `cave_air`; pátio, jardim e estufa ficam. O cubo amarelo da bilheteria da galeria vira um pote. Vale em área nova. Não testado em jogo.
- **Barris do Alex's Caves:** os 60 barris da usina, do poço de mineração e da barragem abriam vazios; viram barril comum com a tabela da construção (até 12 cheios por peça, o resto sucata). O auditor passa a recusar barril de itens sem loot. Vale em área nova. Não testado em jogo.
- **Trava em "Saving worlds" (Regions Unexplored):** 8 `placed_feature` do mod (6 em `patch/`, `lava_fall` e `overworld_lava_delta`) passam a vir do pack sem o filtro `lithostitched:in_structure`, a causa provada da trava ([Lithostitched, issue 115](https://github.com/Apollounknowndev/lithostitched/issues/115)). Só esse passo saiu, conferido contra o JAR 0.6.3. Em troca, essas plantas, cristais e lava podem nascer dentro de construções. Apagar `pack/kubejs/data/regions_unexplored/worldgen/placed_feature/` quando o mod corrigir.
- **Órbita e Lua:** as nossas construções ficam ao menos 296 blocos umas das outras. As do Ad Astra ficam de fora, porque a regra delas travava o jogo ao salvar. Não testado em jogo nesta versão.
- **Colisão da usina:** a Nexus Tower (Ars Additions) e os fósseis de planície e de penhasco (Unusual Prehistory) cedem lugar às 11 construções grandes, a usina entre elas, e ficam mais raros (pelo menos 63% e 67% da frequência, sem contar biomas). O teste de geração passa a contar blocos do molde perdidos. Não testado em jogo.
- **Contagens** (cliente/servidor/índice): `core` `370/336/372`, `visual` `371/336/373`, `fallback` `368/336/370`; lock `373`, mais 3 pacotes de shader.
- **Inventário mais limpo (só no cliente).** Saíram os botões de criativo, dia, noite, chuva e a lixeira duplicada, a barra de perfis e os botões de edição do Inventory Profiles. O minimapa some com o inventário ou um baú aberto. As teclas não mudaram.

## 0.9.0 · 31/12/2026 · Desempenho do cliente e shaders

- **Abertura e JEI mais rápidos.** Um script de cliente evita contas repetidas de três mods: Lightman's Currency (modelos), Farmer's Delight (receitas da tábua) e Every Compat (abas do criativo). Nenhum item, receita ou tag muda. Medições em `docs/otimizacao-resultado.md`.
- **Shaders em `core` e `visual`, desligados por padrão.** MakeUp Ultra Fast `9.6c` (leve), Complementary Reimagined `r5.10.1` (equilibrado) e Complementary Unbound `r5.10.1` (bonito), do Modrinth, só no cliente. A tecla **K** liga e desliga. Guia em `docs/shaders.md`.
- Iris `1.8.14-beta.1` e Iris Flywheel Compat `2.4.0` passam a entrar também no `core`, nas versões já travadas. O `fallback` segue sem os dois e sem shaders.
- Instalação nova vem sem a tecla **R** do Iris, que recarregava os shaders e batia com a roda de magias e o JEI. Quem já joga precisa apagar essa tecla em Controles.
- Pasta `ajustes/` no cliente, com opções prontas para Windows com placa dedicada e Mac Apple Silicon. Nada é aplicado sozinho.
- `tools/pack.py` aceita pacotes de shader (`shaderpacks/`, só `.zip`, só Modrinth, só cliente).
- **O servidor não muda.** A lista de mods, as configurações e os scripts do servidor são os mesmos do commit `c135a3a`; não é preciso reinstalar.
- Contagens de JARs (cliente/servidor/índice): `core` `372/339/374`, `visual` `373/339/375`, `fallback` `369/338/371`. `core` e `visual` levam mais 3 pacotes de shader. O lock segue com 375 mods, e nenhum mudou de versão.

## 0.9.0 · 31/12/2026 · JourneyMap no lugar do Xaero

- Troca Xaero's Minimap `26.6.0` e Xaero's World Map `1.47.0` pelo JourneyMap `6.0.12` (Modrinth), só no cliente, em `core`, `visual` e `fallback`. **Ainda não foi testado em jogo.**
- **O servidor precisa ser atualizado antes dos jogadores.** Um servidor com o Xaero na configuração padrão recusa clientes sem ele. Veja a [ordem de atualização](SERVIDOR.md#troca-do-xaero-pelo-journeymap).
- Em instalação nova, o mapa abre na vírgula, `Insert` cria um ponto, `Home` abre a lista de pontos e `Ctrl+J` mostra ou esconde o minimapa. Quem já joga mantém o próprio `options.txt`.
- Atualiza o texto de duas missões, sem mudar os IDs.
- Contagens (cliente/servidor/índice): `core` `369/337/371`, `visual` `372/337/374`, `fallback` `368/336/370`; lock `375 → 374`. O laboratório `cosmonautics` não muda.

## 0.9.0 · 31/12/2026 · Hotfix de conexão

- Acrescenta o Packet Fixer `3.3.1` (Modrinth, MIT) nos dois lados de `core`, `visual` e `fallback`, com `config/packetfixer.properties`. O motivo foi a queda ao entrar no servidor com `CorruptedFrameException: length wider than 21-bit`. **O erro de 21 bits não voltou, mas a entrada ainda não foi confirmada:** em 31/12 o jogador apareceu online e caiu em "carregando terreno" nas duas tentativas. O ajuste é no servidor e está em [SERVIDOR.md](SERVIDOR.md#queda-em-carregando-terreno). O servidor e todos os jogadores precisam atualizar juntos.
- Contagens (cliente/servidor/índice): `core` `370/339/372`, `visual` `373/339/375`, `fallback` `369/338/371`; lock `374 → 375`. Nenhum outro mod mudou de versão. O laboratório `cosmonautics` continua em `21/19/21`, sem o Packet Fixer.

## 0.9.0 · 30/12/2026 · Acesso e desempenho

- Corrige o registro ausente do orbe de tecnomancia do Cataclysm Spellbooks, que fazia o JEI repetir centenas de erros na aba da bigorna arcana. O registro também segue no servidor para funcionar no multiplayer.

- Protege os últimos quatro blocos da rota até o baú da gôndola do Laboratório Atmosférico de Vênus B. Repõe o degrau da clínica Santa Luzia e libera o patamar e a entrada do posto no aviário Tenda das Asas. O auditor deixa de usar flores sem colisão como piso e mantém a altura real de cercas e muros.
- Perfis principais iniciam com 6 chunks de renderização, 5 de simulação, 60 FPS e dois trabalhadores do Sodium. O Visual mantém LOD 64 com geração distante desligada e limita os trabalhadores do Distant Horizons a dois. Shaders e objetos distantes do DH ficam desligados de partida. O terreno em LOD continua disponível.

## 0.9.0 · 29/12/2026 · Candidata local (Fases 9–18)

- **Expansão de mods (`226 → 374` no lock):** `core` `369/338/371`, `visual` `372/338/374`, `fallback` `368/337/370`, mais laboratório espacial `cosmonautics` (`21/19/21`).
- **Fase 9 (Tecnologia):** `+37` mods (Flux Networks, LaserIO, Just Dire Things, Advanced Generators Reforged, Productive Metalworks, Mekanism: More Machine, Applied Mekanistics, Building Gadgets 2, QuarryPlus, Entangled, Tesseract, IF Souls, MFFS, Compact Machines, Modular Machinery Reborn e addons AE2/RS2).
- **Fase 10 (Natureza, magia, decoração e QoL):** `+78` mods (MineColonies, Serene Seasons, Let's Do, FD Addons, Ars addons, Botania Revived, Ice and Fire CE, The Bumblezone, The Undergarden, Deep Aether, MrCrayfish Furniture Refurbished, Simple Voice Chat, Exposure, Lightman's Currency, JER/JEP/JEBr, FancyMenu, FTB Backups 2/Filter System/Ranks), poda cirúrgica do Every Compat (`31.210` blocos) e configs de segurança.
- **Fase 11 (Livro de quests):** expandido para `67` capítulos e `554` quests didáticas PT-BR (`7` tabelas de recompensa).
- **Fase 12 (Cidades, estruturas e schematics):** `43` tipos naturais (`168` templates / `164` NBTs distintos) nas famílias Urbano, Industrial, Mar, Genesis e Espaço, correção dos `6` IDs `jurassicreborn:bones/*`, `33` schematics Create e capítulo Atlas de expedições.
- **Fase 13 (Veículos e espaço):** `+12` mods (Big Cannons, Ultimate Factory, Mechanical Extruder, Central Kitchen, Bitterballen, Bells & Whistles, Interiors, Propulsion: Simulated, Flight Control, Ad Astra Giselle), correções Garnished e Sable/Copycats, `+3` plantas de veículos (`36` schematics), `6` quests na Oficina de veículos e perfil experimental `cosmonautics`.
- **Fase 14 (Integração, eras e balanceamento):** unificação de combustíveis `ad_astra:oil`/`ad_astra:fuel` (`2` receitas `ad_astra:refining` 1:1), `8` receitas `ascension:p14_*`, remoção de `3` loops do `reliquary:alkahestry_tome`, trava dupla em `projecte:tome`, `+4` exclusões EMC (`42` positivas / `97` exclusões), gate de `gravity_normalizer` (Era VIII) e capítulo de `8` megaprojetos opcionais (`70` capítulos / `601` quests).
- **Fase 15 (Otimização, QA e release):** `+8` mods verificados (`Clumps`, `Chunky`, `AI Improvements` server-only, `Dynamic FPS`, `BadOptimizations`, `Fast IP Ping`, `Sodium Extra` e `Reese's Sodium Options` exatos para Sodium `0.8.15`), silenciamento do aviso `ProjectE/mapping.toml` (`IceAndFireDragonForgeMapper = false`), validação real de `backup.py save`/`restore` + boot restaurado (`20.0 TPS`) e boot gráfico no Apple M5 (`359` JARs, `9 GiB`, `0` OOM/crash).
- **Fase 16 (Estruturas, loot temático e recuperação tecnológica):** política seletiva de recuperação em `tools/audit_structures.py` (permitindo equipamentos 1×1 desenergizados seguros e cascas incompletas de reator/turbina, barrando criativos, namespaces exploit, controladores/portas ativos, itens de Era VI+, NBT pré-carregado e equipamentos com EMC positivo), integração real em **43/43 estruturas** (`312` blocos recuperáveis únicos em `37` namespaces, incluindo `aeronautics`/`offroad`/`simulated` via Jar-in-Jar), enriquecimento estratificado (`common`/`tech`/`vault`, compatível com Lootr) em **188 tabelas de loot** (das `192` em disco), atualização de pistas em `Atlas de expedições` e novo capítulo opcional `recuperacao_tecnologica` (`+9` quests → `71` capítulos / `610` quests).
- **Hotfix pós-Fase 16 (Botania Revived × Productive Bees):** `Productive Bees` atualizado de `1.21.1-13.13.0` (Modrinth) para `1.21.1-13.14.0` (CurseForge `377897`/`8987967`), resolvendo o `ClassCastException: MutableBlockPos cannot be cast to BlockState` em `Bee$BeePollinateGoal.findNearestBlock` (a `13.14.0` isola `PB_VALID_POLLINATION_BLOCKS` com `@Unique`, preservando ambos os mods e os `361` mods do pack). Validado em Overworld normal com polinização ativa em flores Botania (`white_mystical_flower`, `cyan_mystical_flower`, `endoflame`), Chunky `961` chunks reais, `8/8 /loot spawn` e `8/8 /place structure`. Ver [docs/phase16-structure-recovery.md](docs/phase16-structure-recovery.md).
- **Fase 17 (Integração espacial, expansão orbital e reavaliação de catálogo):**
  - `+3` mods espaciais (`Create Cosmonautics 26.12.310`, `Ad Astranautics 0.2.1-beta` com Rapier f64 nativo ARM64 e `Cosmonautics: Warp Drive 1.2.1-beta.1`) em coexistência real com `Ad Astra`, `Planets` e `Giselle`; laboratório de `21` mods preservado.
  - Receitas e tags cross-mod em `04_ascension_phase17_space.js` (`8` receitas `ascension:p17_*`, tags `rocketnautics:rocket_fuel`/`oxidizer`), `+9` exclusões `emc: 0` (`106` exclusões / `42` positivos).
  - `+6` estruturas espaciais naturais (`orbital_relay_satellite`, `orbital_shipyard_berth`, `orbital_fuel_refinery`, `asteroid_mining_rig`, `deep_space_observatory`, `lunar_emergency_bunker` — alocadas em `ad_astra:orbit` / Lua para evitar erro `ILootrBlockEntity` em `ad_astranautics:space`), `+12` tabelas de loot, `+12` schematics espaciais modulares (`49` estruturas / `174` templates / `48` schematics / `204` tabelas de loot), `221` construções no visualizador e `+7` capítulos / `+92` quests PT-BR (`78` capítulos / `702` quests, referência não registrada `rocketnautics:fluid_hose` substituída por `rocketnautics:hose_anchor`).
  - `+10` mods do Lote 3 (`[Let's Do] BloomingNature 1.1.15`, `Biolith 3.0.14` com `side_override_reason` client+server, `Biomes O' Plenty 21.1.0.15`, `Unusual Prehistory 2 2.0.0-beta4`, `Sinew 1.5.0`, `Lithium 0.15.4`, `ImmediatelyFast 1.6.16`, `ServerCore 1.5.19`, e `Iris 1.8.14-beta.1` + `Iris & Oculus Flywheel Compat 2.4.0` exclusivos do perfil `visual`). Ver [docs/phase17-expansion-space.md](docs/phase17-expansion-space.md).
- **Fase 18 (petroquímica, ciência, narrativa e revisão das quests):**
  - **Números do livro:** 121 capítulos, 1.336 quests, 2.201 tarefas, 1.192 opcionais e 202 só com confirmação manual (na Fase 17: 78, 702, 1.101, 558 e 152). Todos os IDs antigos foram mantidos.
  - **Petróleo opcional:** 58 quests, 7 tags que ligam os combustíveis dos mods, 2 rotas alternativas (HDPE e borracha), equipamento recuperável na refinaria e na plataforma e 8 schematics novos (56 no total). Guia: `PETROCHEMISTRY.md`.
  - **Ciência opcional:** 65 quests, biblioteca com 8 programas Lua no computador do CC: Tweaked e 5 receitas alternativas. Guia: `RESEARCH.md`.
  - **O legado perdido:** 89 quests, 49 documentos em português, terminal `legado` e final complementar. Placas e estandartes identificam 7 das 8 organizações nas estruturas; o Instituto Aether usa só o símbolo. Guia sem spoilers: `NARRATIVE.md`; história completa: `LORE.md`.
  - **Quests antigas:** textos revistos um a um, tarefas presas a estruturas de sorte trocadas por alternativas e 422 quests novas de guia para os mods principais.
  - **Motores e dobra por era** (receitas nativas mantidas; o bloqueio é por estágio, em `eras.json`):
    - Era VI: `ad_astranautics:steel_engine`, `rocketnautics:rocket_thruster`, `rocketnautics:booster_thruster` e `rocketnautics:rcs_thruster`.
    - Era VII: `rocketnautics:vector_thruster`.
    - Era VIII: `cosmowarp:warp_drive` (`cosmowarp:gravity_normalizer` já estava nela).
    - Era IX: `cosmowarp:hyper_drive`.
  - **Mundos existentes:** blocos já colocados continuam no lugar. Quem ainda não chegou à era do item deixa de poder fabricar, usar e colocar; ao liberar a era, tudo volta. Uma linha de Mechanical Crafters pode ainda montar o item, mas ele não pode ser colocado antes da era.
  - **Servidor:** `allow-flight=true` em `server.properties`, para o voo de aeronaves e jetpacks não expulsar jogadores. A whitelist continua ligada (`SERVIDOR.md`).
  - **Estruturas:** documentos, placas e equipamento novo só aparecem em chunks novos. Arcas já abertas não mudam.
  - **Livro de quests:** 121 textos com `&` apareciam como "Invalid formatting!". Corrigido.
  - **JEI:** a busca não procura mais no texto das dicas, o que encurta o congelamento ao entrar no mundo (de 4,3 para 2,5 min no teste). A busca por nome, `@mod` e `#tag` continua igual.
  - **Menu:** a barra de edição e o aviso do FancyMenu não aparecem mais para o jogador.
  - **Servidor:** gerar terreno podia travar o jogo por mais de 60 s e derrubar o servidor. O conversor de mundos antigos do Steam 'n' Rails agora fica desligado (`pack/config/railways-common.toml`). Não use esta versão em mundo com monobogeys anteriores ao Create 0.5.1.
  - **Teste no jogo:** servidor e cliente do perfil `core` abertos em 30/12. O que falta está em `docs/phase18-petroleum-science-legacy.md`.
- **Bases espaciais e portas (30/12):**
  - Desenho novo das bases da Lua, Vênus, Mercúrio, Glacio, Marte e órbita. Em mundos existentes, elas aparecem só em áreas ainda não visitadas.
  - As portas de metal das construções abrem com um clique, também em mundos já criados. A proteção do FTB Chunks continua valendo.
  - A escada do Sítio Zero e a porta do vestiário da siderúrgica foram desobstruídas.
  - Quatro construções da órbita ganharam porta e plataforma, e um baú do farol e outro da galeria ficaram acessíveis.
  - Em Vênus e Mercúrio, o caminho até os baús usa tijolo do Nether, que a lava do planeta não substitui. Vale para construções ainda não geradas.
  - Testado no servidor; falta abrir esta versão no cliente. Pendências e problemas conhecidos: `Project_Ascension_Documentacao/PROGRESS.md`.
- **Construções afastadas umas das outras:**
  - A construção menor cede lugar à maior. Os 12 pares que se cruzavam no mundo de teste sumiram, e a quantidade das nossas por área ficou igual. Ainda há cruzamentos com estruturas de outros mods, menos que antes, e raramente entre as nossas.
  - Algumas estruturas de outros mods ficam um pouco mais raras perto das nossas: de 4% a 9% menos no total medido.
  - **Mundos existentes: faça backup antes de atualizar.** As posições mudam em áreas novas. O que já foi gerado fica onde está, mas `/locate` e coordenadas anotadas de lugares não visitados deixam de valer, e na divisa com a área antiga ainda pode haver cruzamento.
  - `/place structure` centra a construção no ponto pedido e pode falhar perto de onde uma maior nasceria.
  - Detalhes e como medir: `Project_Ascension_Documentacao/PROGRESS.md`.

- **Servidor web do KubeJS desligado (30/12/2026):** ele é uma ferramenta de quem edita o pack e ocupava quase um núcleo do processador com o jogo aberto. Scripts, receitas e quests não dependem dele. Para religar, use `"enabled": true` em `kubejs/config/web_server.json`.

- **Every Compat mais enxuto (30/12/2026):**
  - Saem as variantes de madeira de outros mods criadas para Chipped, Rechiseled, Handcrafted e Another Furniture: 26.236 blocos, 32% de todos os blocos do pack. Os quatro mods e as peças originais ficam.
  - **Mundos existentes:** essas variantes somem do mundo, dos baús e do inventário. Troque as peças antes de atualizar. Veja o guia de migração.
  - A primeira abertura depois de atualizar demora mais, porque o Every Compat refaz o cache.

- **Guia de migração e pendências:** ver [docs/phase15-qa-release.md](docs/phase15-qa-release.md), [docs/phase16-structure-recovery.md](docs/phase16-structure-recovery.md) e [docs/phase17-expansion-space.md](docs/phase17-expansion-space.md).

## 0.8.0 · 29/12/2026 · Candidata local

- Pacotes importáveis de cliente e instaláveis de servidor para core, visual e fallback. Lista de versões por perfil, hashes SHA-256, conferência offline e backup com restauração em diretório novo.
- Servidor local para até quatro jogadores com whitelist obrigatória e PvP desligado. Perfil visual inicia com 64 chunks de LOD e geração distante desativada.
- Modelos sob demanda pelo ModernFix e cache do Every Compat no cliente. Consulte o README para os parâmetros de memória do teste solo.
- Mesmos mods, receitas, missões e geração de mundo da 0.7.0. Faça backup antes de migrar. As limitações de teste estão na matriz de QA do projeto.

## 0.7.0 · Balanceamento

EMC explícito, fusão orbital, equipamentos por era, duas rotas para a Ascensão e núcleo reutilizável.

## 0.4.0 a 0.6.0 · Progressão e exploração

Dez eras, 185 missões em português, dez estruturas originais e cinco schematics do Create.

## 0.1.0 a 0.3.0 · Base

Perfis de física e renderização, tecnologia, oceanos, espaço e Projeto Genesis.
