# Materiais e geração da Fase 20

## Evidência da base

A base Git `c135a3a` usa o lock de Minecraft 1.21.1, NeoForge 21.1.269 e Java 21. Os JARs locais de Ad Astra 1.16.26, Ad Astra: Planets 1.0.0, Cosmonautics 26.12.310, Ad Astranautics 0.2.1-beta, Create 6.0.10, Mekanism 10.7.20.86, Modern Industrialization 2.5.14 e Productive Metalworks 1.15.1 coincidiram com os hashes do lock. Foram cruzados `dimension`, `dimension_type`, `planets`, `worldgen/noise_settings` e `worldgen/biome` dos JARs com o snapshot local `dist/p19/registry.json`. Esse snapshot mostra 76 dimensões, 393 biomas, 82.360 blocos e 96.130 itens registrados na execução anterior. Essas contagens descrevem o snapshot e precisam ser atualizadas para a base consolidada da 0.9.1.

Os 14 itens iniciais de `pack/kubejs/startup_scripts/01_ascension_items.js` permanecem em `ascension:`, incluindo `ascension:ascension_core`, `ascension:pressure_alloy`, `ascension:abyssal_catalyst`, `ascension:lunar_sample` e os núcleos de era. A busca nos arquivos ativos e no snapshot local encontrou o namespace novo `ascensioncore` livre.

## Fontes e prospecção

| Minério | Dimensão e bioma | Host | Faixa Y da origem, tamanho do veio, tentativas | Preparação para a primeira coleta |
|---|---|---|---|---|
| Ascendium · V | `minecraft:overworld`, biomas de `#minecraft:is_overworld` | `minecraft:deepslate` | −58 a −34, tamanho 5, 1 em 3 chunks elegíveis | Picareta de netherita ou equivalente, rota de túneis |
| Abyssium · VI | `minecraft:overworld`, oceanos profundos temperado, frio, congelado e morno | `minecraft:deepslate` | −24 a −5, tamanho 6, 1 em 2 | Ferramenta da etapa Ascendium, respiração aquática, acesso ao leito |
| Lunarium · VII | `ad_astra:moon`, `ad_astra:lunar_wastelands`; `rocketnautics:moon`, os sete biomas lunares da dimensão | `ad_astra:moon_stone` e `rocketnautics:lunar_rock` | −32 a 32, tamanho 6, 1 em 2 | Foguete 1 ou viagem física do pack, traje/oxigênio já disponível, ferramenta da etapa Ascendium |
| Solarite · VIII | `ad_astra:venus`, `ad_astra:venus_wastelands` e `ad_astra:infernal_venus_barrens` | `ad_astra:venus_stone` | 8 a 56, tamanho 5, 1 em 3 | Foguete 3, Jet Suit e oxigênio, ferramenta da etapa Lunasteel |
| Cryonite · VIII | `ad_astra:glacio`, `ad_astra:glacio_snowy_barrens` e `ad_astra:glacio_ice_peaks` | `ad_astra:glacio_stone` | −16 a 48, tamanho 5, 1 em 3 | Foguete 4, ferramenta da etapa Lunasteel |
| Voidium · IX | `minecraft:the_end`, `minecraft:end_highlands` e `minecraft:end_midlands` | `minecraft:end_stone` | 36 a 68, tamanho 5, 1 em 4 | Ilhas exteriores via portal ou travessia, ferramenta interplanetária |
| Astralium · IX | `adastraplanets:phobos`, `adastraplanets:phobos_grooves` | `adastraplanets:carbon_rock` | −36 a 24, tamanho 5, 1 em 4 | Foguete 2, traje/oxigênio e ferramenta interplanetária |

As faixas dizem onde a tentativa começa. Os veios podem ultrapassar alguns blocos, encontrar ar ou falhar ao encontrar o host. Frequências e tamanhos são parâmetros de projeto; rendimentos do pacote completo exigem amostra natural. As alturas das fontes Ad Astra e Planets foram verificadas de Y −64 a 319, e os hosts são os blocos de rocha base confirmados nas configurações de ruído. No Abyssium, a faixa abaixo do leito e a seleção de quatro biomas delimitam a expedição marítima.

O Prospector lê apenas chunks que o servidor já tem carregados, em um raio de 16 blocos. Ele informa o minério exótico mais próximo, o rumo aproximado e a profundidade relativa, com intervalo de cinco segundos. O aparelho não altera blocos e funciona sem depender de mapa. As sete tabelas de loot usam as convenções da 1.21.1 para devolver um bloco com Toque Suave ou bruto com bônus de Fortuna e chance de perda em explosões. As receitas de qualificação/refino limitam o primeiro acesso ao material avançado mesmo se um minerador de outro mod ignorar o tier vanilla.

A lista de biomas e os blocos permitidos são tags próprias. Cada `neoforge:add_features` conecta uma feição inédita à etapa `underground_ores`. O filtro `ascensioncore:in_dimension` exclui dimensões de mineração e outros mundos que usam os mesmos biomas. Não há geração em chunks existentes nem edição de tabelas de dimensões, estruturas ou asteroides. Os dados de geração permanecem no overlay de teste. A ordem de geração e a interação com estruturas em chunks novos ainda devem ser comparadas na base final. [Biome modifiers do NeoForge 1.21.1](https://docs.neoforged.net/docs/1.21.1/worldgen/biomemodifier/)

### Acesso espacial e alternativa cósmica

- Os arquivos `data/ad_astra/planets` descrevem Lua (tier 1), Marte (tier 2), Vênus e Mercúrio (tier 3), e Glacio (tier 4, Proxima Centauri). Os dados `data/adastraplanets/planets/phobos.json` registram Fobos como tier 2, sem oxigênio. As receitas NASA usam aço → Desh → Ostrum → Calorite. A cadeia de viagem independe dos sete minérios.
- Vênus foi escolhida por reunir ambiente quente, host com distribuição compatível e a etapa nativa de Calorite necessária para Glacio. Mercúrio é outra superfície quente registrada, com feições próprias, e permanece com sua distribuição original.
- Júpiter e Urano 2.3.7/3.0 são bibliotecas, segundo os metadados dos JARs. As dimensões homônimas vêm de Planets. A rocha de nuvens em `adastraplanets:jupiter` é distinta de um corpo rochoso como Fobos.
- Cosmonautics tem um `AsteroidSpawner` que, em ticks do jogador, verifica o caminho `space` da dimensão ou Y acima de 5.000, aloca um subnível Sable e escreve os blocos por conta própria. A dimensão `rocketnautics:deep_space` e a dimensão `ad_astranautics:space` têm gerador plano, camadas vazias/de ar e feições desligadas. As órbitas Ad Astra também não oferecem host validado para este caso. Os asteroides em runtime ficam fora da etapa de minerais do NeoForge. A feição rara em Fobos aproveita a rocha nativa também usada pelo minério de Umbrite e conserva o escopo de isolamento. O refino e os equipamentos de Era IX mantêm a finalidade do Astralium mesmo com acesso de foguete tier 2.
- Viajar, extrair no destino em sobrevivência e voltar com suprimentos requer validação no jogo. A existência de dados e ingredientes nos JARs comprova o suporte previsto do mod.

## Integração e deduplicação

| Família | Materiais registrados | Aplicação na Fase 20 |
|---|---|---|
| Aço e componentes rígidos | `#c:ingots/steel`, `ad_astra:steel_ingot`, `mekanism:ingot_steel`, `modern_industrialization:steel_ingot`, `oritech:steel_ingot`, `mekanism:alloy_reinforced`, `create:sturdy_sheet` | Reutilizar as rotas de aço; a liga reforçada de Mekanism é intermediário de infusão com diamante, e a chapa de Create é obtida de obsidiana/lava/duas prensagens. Unificar insumos comuns antes de propor liga nova. |
| Metalurgia aeroespacial | `#c:ingots/titanium`, `modern_industrialization:titanium_ingot`, `rocketnautics:titanium_ingot`, `rocketnautics:titanium_alloy`, `#c:ingots/titanium_alloy` | A liga de titânio existente tem mistura superaquecida com três titânios e um fragmento de netherita, rendendo quatro. O pack também tem a receita `ascension:p17_titanium_alloy_cross`. Útil como rota existente de liga aeroespacial sem minério lunar. |
| Recursos nativos por destino | `ad_astra:desh_ingot`, `ad_astra:ostrum_ingot`, `ad_astra:calorite_ingot`, `ad_astra:ice_shard`, `adastraplanets:umbrite_ingot` | Os combustíveis, motores, foguetes e trajes nativos mantêm a rota de viagem. Lunarium/Astralium atendem a cadeia industrial exótica. Cryonite atende refrigeração e computação e tem forma de cristal. |
| Minérios comuns, early-game e Nether | Ferro, cobre, ouro, redstone, lápis-lazúli, carvão, quartzo, diamante, detritos ancestrais; metais comuns por `c:ingots/*` | Usar infraestrutura existente e preservar a mineração, vanilla e rotas iniciais do pack. |
| Mar, End e late-game | `ascension:abyssal_catalyst`, `ascension:pressure_alloy`, `ascension:orbital_beacon`, `ascension:quantum_core`, `ascension:cosmic_matrix`, `ascension:ascension_core` | Reutilizar marcos existentes. Ligas próprias devem oferecer funções abissais, dimensionais e energéticas, com a Star posterior ao Núcleo. |
| Formas alternativas | `moremekanismprocessing:desh_ingot`, `moremekanismprocessing:titanium_ingot` e variantes, unificação Almost Unified do pacote | Confirmar variantes JEI após reload. Tags próprias evitam que unificação, EMC ou um mapper de materiais classifique os sete exóticos como recursos comuns. |

### Funções industriais no V2

As receitas internas abaixo constam em `RECIPES.csv`. A coluna de aplicações reúne cadeias industriais e produtos fora dos conjuntos de armadura e ferramentas. As receitas de terceiros propostas para integração ficam em uma coluna específica de `MATERIALS.csv` e exigem o overlay.

| Papel | Matéria-prima ou composição | Aplicações no módulo |
|---|---|---|
| Aço reforçado · III | `create:sturdy_sheet` com `#c:ingots/steel`. A rota alternativa usa obsidiana e `#c:plates/steel`. | Quatro carcaças de precisão por lote. A carcaça é estrutura e matéria-prima de controlador, retorta, cabeçote e carcaça ressonante. |
| Liga aeroespacial · IV | `rocketnautics:titanium_alloy`, mistura nativa superaquecida de três titânios e um fragmento de netherita, com rota alternativa da campanha. | Liga o Aço Lunar e dobra o rendimento da fabricação de cabeçotes. A rota de cabeçotes exige a primeira Liga de Ascêndio. |
| Liga de Ascêndio · V | Ascêndio refinado e fragmento de netherita. | Montadora, rotor, cabeçote, magnetizador e anel energético. O módulo oferece também o material correspondente ao Silent Gear. |
| Liga Abissal · VI | Abíssio refinado e Liga de Ascêndio. | Produção em série de retortas, núcleo vital e domínio industrial. A primeira retorta mantém a receita de caldeirão. |
| Aço Lunar · VII | Lunário refinado e liga de titânio do Rocketnautics. | Sensor orbital, amuleto, Liga Solar e Liga Interplanetária. |
| Liga Solar · VIII | Solarita refinada e Aço Lunar. | Célula térmica e estabilizador térmico. A célula entra no Fabricador e no domínio energético. |
| Liga Criogênica · VIII | Cristal de Crionita e cobre. | Célula térmica, estabilizador, Liga Quântica e domínio biológico. |
| Liga Interplanetária · VIII | Ligas Solar, Criogênica e Aço Lunar. | Carcaça ressonante, matéria-prima da Liga Astral e domínio espacial. |
| Liga do Vazio · IX | Vóidio refinado e Liga de Ascêndio. | Ressonador, domínios arcano e dimensional. |
| Liga Astral · IX | Astrálio refinado e Liga Interplanetária. | Ressonador e componente da Liga da Ascensão. O módulo oferece o material ao Silent Gear. O Astrálio refinado também entra na Liga Quântica. |
| Liga Quântica · IX | Vóidio e Astrálio refinados com Liga Criogênica. | Bobina de indução, anel dimensional, domínios quântico e computacional. |
| Liga da Ascensão · X | Ligas Abissal, Astral e Quântica com ressonador. A amostra da Ascensão é reutilizada. | Estrela da Ascensão e peças finais com insígnia obtida da Estrela. |

No módulo, os sete minérios compartilham a exigência de mineração com diamante ou melhor. O avanço nas expedições depende dos destinos e da certificação por era na campanha. A coluna de preparação na tabela de expedições indica o equipamento recomendado. Fobos oferece a fonte alternativa documentada de Astralium. Ainda falta conferir a extração, certificação e volta em sobrevivência na base consolidada.

## Medição de chunks naturais

Em mundo novo de teste, gere ao menos uma área de 12×12 chunks por ambiente elegível. Use `/locate biome minecraft:deep_ocean` para escolher a amostra do Abyssium e `/locate biome minecraft:end_highlands` para as ilhas exteriores. Em teste automatizado sem jogador, pode-se usar `execute in <dimensão> run forceload add <x1> <z1> <x2> <z2>` em uma área descartável. As coordenadas desse comando são de blocos. Aguarde a geração terminar, execute `save-all flush`, remova a área forçada e desligue o servidor. Restrinja os resultados da amostra com `--chunks` quando houver outros pontos já explorados. As coordenadas dessa opção são de chunks.

```sh
python3 phase20-integration/tools/check_mineral_chunks.py /caminho/do/mundo --check
python3 phase20-integration/tools/check_mineral_chunks.py /caminho/do/mundo \
  --dimension everyminingdimension:overworld_mining_dimension --check
```

O primeiro comando exige pelo menos uma ocorrência de cada minério nas dimensões planejadas, incluindo ambas as Luas. O segundo exige uma amostra sem minérios da Fase 20 na dimensão de mineração. A ferramenta lê somente chunks completos salvos em Anvil e relata contagens, faixas Y efetivas e uma posição de amostra para inspeção. Para que a execução comprove worldgen, use chunks gerados com o overlay desde o início e sem blocos colocados por jogador, `/place` ou `setblock`.
