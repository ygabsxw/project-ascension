# Catálogo de produção

Todos os caminhos sem namespace abaixo pertencem a `ascensioncore`. Os equipamentos estão em EQUIPMENT.md. O catálogo operacional no JAR fica em `ascensioncore/catalog.json` e `ascensioncore/processes.json`. Nenhuma construção recebe estes blocos automaticamente.

## Coleta

Consulte MATERIAL_AUDIT.md para biomas, rochas e alturas. A picareta de diamante é o mínimo vanilla em todos os veios. Outras ferramentas podem coletar antes do marco. O refino exige a amostra. Cada bruto rende duas unidades e o cultivo tardio no Fabricador rende uma unidade com alimentação externa. A sonda usa bússola, luneta, fragmento de ametista e cobre.

| Era | Veio | Bruto | Produto | Amostra |
|---|---|---|---|---|
| 5 | ascendium_ore | raw_ascendium | ascendium_ingot | ascendium_sample |
| 6 | abyssium_ore | raw_abyssium | abyssium_ingot | abyssium_sample |
| 7 | lunarium_ore | raw_lunarium | lunarium_ingot | lunarium_sample |
| 8 | solarite_ore | raw_solarite | solarite_ingot | solarite_sample |
| 8 | cryonite_ore | raw_cryonite | cryonite_crystal | cryonite_sample |
| 9 | voidium_ore | raw_voidium | voidium_ingot | voidium_sample |
| 9 | astralium_ore | raw_astralium | astralium_ingot | astralium_sample |

## Metalurgia e síntese

A chapa `create:sturdy_sheet` e a liga `rocketnautics:titanium_alloy` cumprem as duas primeiras funções. A carcaça aceita chapa reforçada ou a alternativa de aço com obsidiana. A liga de titânio vem do misturador superaquecido com três titânios e um fragmento de netherita. As nove ligas da refinaria também podem sair do misturador com as mesmas quantidades, aquecido até a era VII e superaquecido nas eras VIII e IX.

A base da refinaria pede quatro carcaças de precisão dispostas em cruz sem centro. A do Fabricador pede oito ressonantes em anel 3×3. O controlador fica no plano logo acima do centro vazio. A máquina de era IX já produz recursos cultivados e os domínios. Liga da Ascensão e Estrela exigem a amostra X. Cada entrada na tabela custa uma unidade. A coluna de amostra indica o catalisador reutilizável.

| Máquina | Entradas | Amostra | Saída | FE/t | Segundos |
|---|---|---|---|---:|---:|
| Refinaria | raw_ascendium | ascendium_sample | 2 × ascendium_ingot | 64 | 5 |
| Fabricador | minecraft:deepslate + minecraft:diamond + minecraft:amethyst_shard | ascendium_sample | 1 × ascendium_ingot | 256 | 15 |
| Refinaria | raw_abyssium | abyssium_sample | 2 × abyssium_ingot | 96 | 6 |
| Fabricador | minecraft:prismarine + minecraft:diamond + minecraft:amethyst_shard | abyssium_sample | 1 × abyssium_ingot | 384 | 18 |
| Refinaria | raw_lunarium | lunarium_sample | 2 × lunarium_ingot | 128 | 7 |
| Fabricador | ad_astra:desh_ingot + minecraft:diamond + minecraft:amethyst_shard | lunarium_sample | 1 × lunarium_ingot | 512 | 21 |
| Refinaria | raw_solarite | solarite_sample | 2 × solarite_ingot | 160 | 8 |
| Fabricador | ad_astra:calorite_ingot + minecraft:diamond + minecraft:amethyst_shard | solarite_sample | 1 × solarite_ingot | 640 | 24 |
| Refinaria | raw_cryonite | cryonite_sample | 2 × cryonite_crystal | 160 | 8 |
| Fabricador | minecraft:packed_ice + minecraft:diamond + minecraft:amethyst_shard | cryonite_sample | 1 × cryonite_crystal | 640 | 24 |
| Refinaria | raw_voidium | voidium_sample | 2 × voidium_ingot | 192 | 9 |
| Fabricador | minecraft:chorus_fruit + minecraft:diamond + minecraft:amethyst_shard | voidium_sample | 1 × voidium_ingot | 768 | 27 |
| Refinaria | raw_astralium | astralium_sample | 2 × astralium_ingot | 192 | 9 |
| Fabricador | ad_astra:ostrum_ingot + minecraft:diamond + minecraft:amethyst_shard | astralium_sample | 1 × astralium_ingot | 768 | 27 |
| Refinaria | ascendium_ingot + minecraft:netherite_scrap | — | 2 × ascendium_alloy | 128 | 5 |
| Refinaria | abyssium_ingot + ascendium_alloy | — | 2 × abyssal_alloy | 192 | 6 |
| Refinaria | lunarium_ingot + rocketnautics:titanium_alloy | — | 2 × lunasteel | 256 | 7 |
| Refinaria | solarite_ingot + lunasteel | — | 2 × solar_alloy | 320 | 8 |
| Refinaria | cryonite_crystal + minecraft:copper_ingot | — | 2 × cryogenic_alloy | 320 | 8 |
| Refinaria | solar_alloy + cryogenic_alloy + lunasteel | — | 3 × interplanetary_alloy | 320 | 8 |
| Refinaria | voidium_ingot + ascendium_alloy | — | 2 × void_alloy | 384 | 9 |
| Refinaria | astralium_ingot + interplanetary_alloy | — | 2 × astral_alloy | 384 | 9 |
| Refinaria | voidium_ingot + astralium_ingot + cryogenic_alloy | — | 3 × quantum_alloy | 384 | 9 |
| Fabricador | abyssal_alloy + astral_alloy + quantum_alloy + resonator | ascension_sample | 4 × ascension_alloy | 448 | 10 |
| Refinaria | ascendium_alloy + minecraft:piston | — | 1 × precision_rotor | 256 | 6 |
| Refinaria | solar_alloy + cryogenic_alloy | — | 1 × thermal_cell | 256 | 6 |
| Refinaria | lunasteel + minecraft:spyglass | — | 1 × orbital_sensor | 256 | 6 |
| Refinaria | void_alloy + astral_alloy + minecraft:nether_star | — | 1 × resonator | 256 | 6 |
| Refinaria | void_alloy + astral_alloy + ascension:industrial_controller | — | 1 × resonator | 1024 | 20 |
| Fabricador | precision_rotor + abyssal_alloy | — | 1 × industrial_domain | 512 | 10 |
| Fabricador | thermal_cell + minecraft:redstone_block | — | 1 × energy_domain | 512 | 10 |
| Fabricador | orbital_sensor + interplanetary_alloy | — | 1 × space_domain | 512 | 10 |
| Fabricador | quantum_alloy + minecraft:echo_shard | — | 1 × quantum_domain | 512 | 10 |
| Fabricador | void_alloy + minecraft:enchanted_book | — | 1 × arcane_domain | 512 | 10 |
| Fabricador | cryogenic_alloy + minecraft:honey_block + minecraft:moss_block | — | 1 × biotic_domain | 512 | 10 |
| Fabricador | void_alloy + minecraft:ender_eye | — | 1 × dimensional_domain | 512 | 10 |
| Fabricador | quantum_alloy + ae2:engineering_processor | — | 1 × computing_domain | 512 | 10 |
| Fabricador | quantum_alloy + refinedstorage:advanced_processor | — | 1 × computing_domain | 512 | 10 |
| Fabricador | quantum_alloy + minecraft:end_crystal | — | 1 × quantum_domain | 512 | 10 |
| Fabricador | void_alloy + ancestral_shard | — | 1 × arcane_domain | 512 | 10 |
| Fabricador | void_alloy + minecraft:brewing_stand | — | 1 × arcane_domain | 512 | 10 |
| Fabricador | thermal_cell + minecraft:glowstone | — | 1 × energy_domain | 512 | 10 |
| Fabricador | ascension_alloy + industrial_domain + energy_domain + space_domain + quantum_domain + arcane_domain + biotic_domain + dimensional_domain + computing_domain | ascension_sample | 1 × ascension_star | 2048 | 30 |

## Custo e armazenamento

Uma Star pela rota industrial de tests/verify.py usa 3.431.680 FE dentro das máquinas próprias. Partindo de estoque vazio para o lote, são dois brutos de Vóidio, um de cada um dos demais materiais e oito certificados. A conta aproveita sobras, escolhe o Controlador Industrial em vez da estrela do Nether e usa o processador do RS. Exclui infraestrutura, combustível de expedição e a fabricação de itens de outros mods. O núcleo anterior e os marcos não são gastos na certificação. Outra Star pode aproveitar ligas remanescentes.

A broca usa duas ligas interplanetárias, um rotor de precisão, uma célula térmica, dois cobres e um graveto. O custo de área é 320 FE por bloco. A Estrela pode virar oito insígnias, uma por peça final. O bloco de nove estrelas é reversível e opcional. Para cada bruto, metal e liga própria há um bloco de nove unidades com sufixo `_block`. Carcaças e controladores têm função industrial. Nenhuma liga possui minério próprio.
