# Ascension Core 0.20.3-dev · Refinamento V3

- Redesenho de 104 texturas e dois atlas de dispositivos. A comparação com a V2 preserva os 174 IDs de inventário existentes, a arte das nove armaduras, os ícones 2D originais dos acessórios e os desenhos dos painéis industriais.
- As 36 peças dos nove trajes usam o modelo do personagem no inventário e na bancada. O visor permite girar cada peça individualmente.
- A estação exibe a ferramenta ou a peça de armadura entre dois apoios escuros. Ao instalar ou evoluir, o cartucho desce e os quatro contatos acendem em sequência. A luz na cor do módulo percorre o topo, as laterais e as pontas dos apoios. Os dois ficam acesos até a peça brilhar. O catálogo permite escolher entre 31 módulos, filtrar os equipamentos compatíveis e repetir a demonstração.
- Durante a produção, a Refinaria libera vapor, a Montadora aciona as prensas em sequência e o Fabricador gira o núcleo. As grades verdes e as bobinas âmbar acendem de baixo para cima, até o terminal da bobina baixa. No HTML, o cabeçote e a carcaça de precisão também têm animações individuais. As carcaças ressonantes conduzem luz dos cantos ao núcleo. As retortas borbulham e o raio no topo da Refinaria acende ao concluir o lote. O visor permite pausar o movimento e examinar a base ou a torre.
- As três máquinas multibloco, as cinco peças estruturais e a estação de modificação ganharam novos modelos. A aba Máquinas permite girar as estruturas, isolar os controladores e comparar o estado de repouso com o de operação.
- Os 31 módulos ganharam modelos 3D com símbolos em relevo e encaixes laterais que variam conforme a função. O inventário mantém a vista frontal original. Na aba Módulos, cada receita abre o modelo correspondente.
- A aba Estrela e componentes reúne os oito Domínios, quatro componentes industriais, o fragmento ancestral, a Estrela da Ascensão, a insígnia e o bloco de armazenamento. Cada Domínio tem uma forma própria e uma cor na Estrela.
- Os sete minérios ganharam veios em relevo sobre a rocha de origem. A aba Minérios e lingotes reúne 32 itens em 3D e 31 blocos. Cada família mostra o local previsto na campanha, o bruto, a amostra, o refinado e a liga. O seletor também inclui as ligas avançadas.
- Os seis acessórios usam modelos 3D no inventário, nas mãos, no chão e nas molduras. O magnetizador ligado mostra um arco entre os polos. A aba Acessórios permite girar cada peça e comparar os dois estados do ímã.
- A aba Especiais mostra os novos modelos 3D da sonda, da broca, da escavadeira e das duas multiferramentas. Os quatro equipamentos energizados mudam de forma ao alternar o modo de área.
- As 40 ferramentas clássicas ganharam cabos de madeira, encaixes distintos e lâminas revistas em 16×16. O machado tem a face de corte aberta e a nuca curta. A enxada usa um gume estreito de um lado só. As 40 peças agora usam modelos 3D nativos no inventário, nas mãos, nas molduras e no chão. O catálogo offline permite girá-las e comparar as silhuetas com a arte 2D.
- A coleção 3D adota os encaixes, cabos e acabamentos das oito armaduras. As picaretas têm pontas e curvaturas específicas, e as enxadas receberam lâminas de capina mais largas. O visor permite comparar o modelo atual com o anterior no mesmo ângulo.
- Estação de modificação, 31 módulos e variantes, pontos por peça, FE, evolução, escudo, mobilidade e corte de até 5×5. Veja [equipamentos](EQUIPMENT.md).
- Setenta e sete processos com subprodutos do refino, componentes industriais e síntese final. O [guia da oficina](INDUSTRY.md) descreve a segunda saída.
- O capítulo de equipamento modular e a proteção econômica dos novos IDs ficam no overlay inativo. [Teste isolado](FASE20_INTEGRATION.md) · [Validação](VALIDATION.md)

# Ascension Core 0.20.2-dev · Refinamento V2

A revisão preserva os 174 IDs da 0.20.1. Para experimentar, instale apenas o [Core em uma cópia isolada](FASE20_INTEGRATION.md).

- Os nove trajes ganharam volumetria específica em quatro peças, ícones novos e juntas que acompanham a pose. As ferramentas clássicas têm cortes e cabos próprios. A broca interplanetária e a multiferramenta da Ascensão abrem as garras no modo de área.
- O traje lunar usa o tanque reconhecido pelo Ad Astra. A [tabela de equipamentos](EQUIPMENT.md) detalha as especializações, as restrições e os custos de uso.
- A Refinaria usa duas colunas e retorta opcional. A Montadora tem estações em linha e terceiro cabeçote para lotes duplos. O Fabricador envolve a câmara de síntese com torres de indução. As telas mostram falhas de montagem, estado, taxas e guia de camadas. **Complete os novos layouts em volta dos painéis salvos.** Veja a [montagem e migração](INDUSTRY.md).
- Duas rotas alternativas de bancada consomem Liga Abissal para retortas e Liga Aeroespacial para cabeçotes. As [matrizes](MATERIALS.md) separam usos no Core, descoberta e mudanças de terceiros. Os capítulos de prospecção e indústria foram ajustados somente no overlay inativo.
- As [evidências](VALIDATION.md) distinguem fabricação e operação observadas de pré-requisitos ainda dependentes da campanha.

---

# Ascension Core 0.20.1-dev

Revisão local de 0.20.0-dev em Minecraft 1.21.1 com NeoForge 21.1.269. Para experimentar, siga o [guia do perfil isolado](FASE20_INTEGRATION.md). O servidor de produção, os perfis distribuídos e a 0.9.1 permanecem separados.

## Equipamentos e materiais

- O catálogo passa de 128 para 174 registros de inventário. Mantém os IDs anteriores. As 42 novas peças básicas completam oito famílias de nove itens. A picareta de resgate integra o conjunto abissal. O traje interplanetário e as quatro ferramentas de área continuam como opções adicionais.
- Os trajes têm duas camadas pintadas por família. As ferramentas recebem cabos com contorno contínuo, cunhas, gumes e guardas próprios. O modelo ajusta a posição e a escala nas duas mãos em primeira pessoa. Os seis acessórios conservam os PNGs anteriores.
- A especialização combina durabilidade, atributos de movimento, condições de mineração e combate, reparo e proteção com custo de FE. A primeira viagem ainda usa o traje existente. O conjunto lunar entra depois do primeiro pouso.
- A indústria combina dez ligas próprias com aço, chapa rígida e liga de titânio da base. As matrizes detalham [origem e aplicações](MATERIALS.csv), [insumos e taxas](RECIPES.csv) e [equipamentos](EQUIPMENT.csv). Não há atalho de bancada para obter amostras.
- Uma Estrela rende oito insígnias. Cada um dos nove itens finais e a multiferramenta exigem uma. Duas Estrelas bastam para a coleção final completa.

## Indústria e atualização

- A refinaria ganha retorta central e recuperação de calor opcional. A montadora assume cinco processos de componentes e pode executar dois lotes simultâneos. O Fabricador exige bobinas e reserva de energia para o ciclo inteiro.
- O painel mostra avanço, custo, carga, receita e falhas de formação. A automação tem faces dedicadas. A montagem, o diagnóstico e a migração dos dois controladores anteriores estão no [manual industrial](INDUSTRY.md).
- As receitas dos painéis e a variante de carcaça com chapa rígida só carregam quando os itens externos estão registrados. O JEI omite os processos sem insumos registrados.
- Ao testar uma cópia antiga, complete as estruturas e reposicione os cabos antes de retomar a operação. Retire da refinaria os insumos das receitas que passaram à montadora. Lotes transferidos começam novamente na nova estação.

## Integração

O ZIP inclui os patches inativos. Sem eles, a origem dos minérios, a emissão das amostras, as proteções econômicas da campanha e as quests da Fase 20 permanecem fora do perfil. A revisão deve ser experimentada em criativo. Confira as [verificações e pendências](VALIDATION.md).
