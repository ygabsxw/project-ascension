# Geração de estruturas, cidades e decoração

## Estratégia
Combinar estruturas nativas de mods, conteúdo próprio modular e schematics de construção.Pode copiar mapas, níveis, parques ou assets de franquias;pode importar arquivos de terceiros. Separar inspiração estética de reprodução. Não incluir mapas prontos enormes como requisito do mundo, apenas se fizer sentido para tal ideia.

### Modos
1. Configurar dungeons/monumentos/Lost Cities e loot via datapacks/config suportados.
2. Criar templates originais com blocos vanilla e modded validados, interiores usáveis, deterioração, luz, rotas, caixas de loot, pistas e jigsaw connectors. Exportar .nbt de estrutura, JSON worldgen/structure, structure_set e template_pool conforme formato 1.21.1. Não presumir paths antigos. Templates grandes em peças modulares; limites de altura, terreno, água, colisão, rotação e processors.
3. Quando geração nativa não sustentar cidades/ilhas grandes, desenvolver um mod NeoForge de worldgen apenas se necessário; região determinística por seed, orçamento por chunk, sem bloquear thread de servidor ou gerar blocos a distância arbitrária.
4. Para jogadores: schematics compatíveis com Schematicannon Create, blueprint com materiais e instruções. Não confundir NBT de worldgen com schematic; validar conversão/placement e blocos com NBT especiais (máquinas/entidades/contraptions) antes de distribuir. Não prometer construção automática de veículo físico inteiro.

## Catálogo inicial (MVP)
- Terra: laboratório pequeno, bunker, estação ferroviária, fábrica, hangar e bairro modular (residencial, comércio, parque, estrada e prédio público).
- Mar: ruína submersa pequena, naufrágio de carga, estação de pesquisa, templo abissal e porto/plataforma.
- Genesis: escavação, laboratório genético, recinto, central elétrica e ilha/complexo original modular.
- Espaço: sonda caída, laboratório de colônia e depósito (somente dimensões com worldgen compatível).
- Schematics: casa starter, galpão, laboratório, doca, hangar, recinto, estação; expansão conforme teste.

## Metas de expansão (não obrigatórias no primeiro release)
30–50 edifícios urbanos, 10–20 instalações industriais, 15–25 marítimas, 10–15 bunkers/labs, 10–20 espaciais, 15–25 templos/ruínas; parte dos modelos serve várias categorias para não inflar contagem. Genesis 41–65 modelos em longo prazo: 8–12 laboratórios, 10–15 recintos, 3–5 centros visitantes, 5–8 aquáticos, 3–5 aviários, 5–8 elétricos/bunkers, 2–4 parques compostos, 5–8 transporte. Não prometer todos antes de qualidade/estabilidade.

## Regras de arte e geração
- Originalidade: bairros diferentes por seed, sem repetir layout único, ruínas coerentes, interiores com acesso, portas e rotas claras; incluir biomas, relevo, pistas e narração original.
- Cidades raras separadas por natureza; testar Lost Cities no Overworld com o worldgen escolhido ou dimensão alternativa. Não inundar mapa com edifícios infinitos.
- Oceano: definir profundidade, altura do fundo, interior intencionalmente inundado ou seco, pressão e passagem do submarino; loot aquático coerente. Ilhas Genesis raras e não fixadas ao spawn.
- Evitar geração com máquinas ativas/chunkloaders, TNT espontâneo, massa de entidades ou mob spawners sem limite. Usar decoração estática e loot tabelado; não inserir energia/EMC grátis. Lootr quando suportado; estruturar efeitos por equipe. Não usar bloco de máquina sem resolver registry e NBT.
- Estruturas com recompensa crítica têm locator/quest e rota alternativa; não exigir seed específico. Loot progressivo e não concentrado.
- Decoração: coleção Macaw's, Chipped, FramedBlocks, Handcrafted, Refurbished, Another Furniture, Supplementaries, Create decor etc. Selecionar opções complementares e não bloquear estética por era. Compat madeira/bioma e render de sublevels.
- Gerador local programático (Python/Java) pode criar NBT e layouts, validar paleta e bounds; revisão visual no Minecraft em mundo temporário e gerar screenshots de documentação depois de testar. Exportar apenas modelos originais/licenciados. Registrar manifest de asset, tamanho, versão, origem/licença, biomas e loot.

## Verificação
Testar /place structure ou mecanismo real, gerar seeds distintas com limite de amostra, inspecionar visualmente terra/mar/ilha, reabrir mundo/servidor, testar mapas/locators e ausência de colisões graves. Verificar chunks novos; adição após worldgen não retrogera automaticamente. Recomendar mundo novo após congelar modlist de worldgen.

## Fase 18 — documentos, identidade e petróleo
- **Sem estrutura nova:** 49 estruturas e 174 templates, como na Fase 17. Schematics: 56 (8 novos).
- **Refinaria e plataforma:** ganharam equipamento recuperável de TFMG e Diesel Generators.
- **Documentos:** 119 tabelas de loot podem trazer livros escritos. `tools/structures_p12/loot_p18_docs.py` faz o sorteio.
- **Identidade:** `tools/structures_p12/identity_p18.py` coloca placas e estandartes em ar livre junto às arcas, sem trocar parede, máquina ou arca. Regras e símbolos: `NARRATIVE.md`, seção 1.
- **Schematics do jogador** não recebem placas nem estandartes.
- **Mundos existentes:** só chunks novos mudam.
