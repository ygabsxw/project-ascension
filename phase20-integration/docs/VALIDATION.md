# Validação do Ascension Core 0.20.3-dev

Minecraft 1.21.1, NeoForge 21.1.269, Java 21. O cliente de controles e o dedicado usaram a primeira versão da V3 com SHA-256 `ac3f5eef6807f5d6c93e75af505b39b38d0bf8f924d97ec9a1dc4becfdee6088`. Os logs ficam em `dist/f20/v3/`. Os perfis de execução são cópias de QA descartáveis da Fase 20.

## Componentes individuais e terminal da bobina

O JAR atual tem 810.857 bytes e SHA-256 `ab61eb3ce48d19ebabf2a1c7e662cd8e8195fbdaee0d9c7d2d03cec01e8206d0`. Apenas o renderizador da oficina, o modelo do terminal e a textura do terminal diferem da etapa anterior. O build em `coil-tip-build.log` verificou as cinco faces expostas. No cliente integrado, `coil-tip.log` registrou a produção das três máquinas, pausa e retorno. As capturas `workshop-ring-0` e `workshop-ring-1` mostram o topo aceso e apagado.

O Chrome verificou 16 vistas animadas, 206 atalhos e a sequência do terminal na bobina baixa, inclusive a ausência desse efeito na torre. O cabeçote e a carcaça de precisão usam as mesmas peças e curvas de movimento das estruturas no HTML. A prévia `pecas-em-operacao.gif` reúne 80 quadros do visor. A rodada não incluiu servidor dedicado.

## Sinalização da oficina e lentes da estação

O JAR da etapa anterior tem 809.947 bytes e SHA-256 `d7678df0420e3cb0402f71eb703f6dd8e636420acec88a41e3780816a762e8d5`. O build em `work-lights-build.log` verificou as duas lentes, as extremidades e os quadros de animação da carcaça ressonante, das retortas e do raio. A comparação com o JAR anterior preservou 1.019 arquivos idênticos.

O cliente integrado usou esse JAR em dois perfis descartáveis. As 33 capturas em `work-lights.log` cobrem operação, pausa por redstone, retorno, remoção de uma bobina e repouso. A saída da Refinaria passou de dois a quatro lingotes no tick 570. As fotos `workshop-column-0` e `workshop-column-4` mostram o raio aceso e o retorno ao dourado. O evento só é emitido depois de inserir a produção. O efeito dura 22 ticks e requer o espaço livre acima da placa. A estação em `lens-final.log` gerou outras 24 capturas, incluindo os apoios apagados, o percurso da luz, o brilho da peça e o retorno ao repouso.

O Chrome verificou 206 atalhos, 31 módulos, 84 poses e 14 vistas animadas. A demonstração da Refinaria usa os 100 ticks de um lote de Ascêndio. No jogo, o intervalo segue a receita efetivamente processada. O GIF `luzes-da-oficina.gif` reúne seis vistas. Esta rodada não incluiu servidor dedicado nem multiplayer.

## Armaduras 3D e pulso de instalação

O JAR da primeira revisão dos peitorais tem 792.422 bytes e SHA-256 `cf6dde8872e8b0f5f6840c88d946d10b5b48880f0715eca384512e9592c011a6`. O build em `suit-long-build.log` verifica as texturas das 36 peças, as sete poses de exibição e os limites das faixas sobre os dois apoios.

A cada recarga de recursos, `SuitItems` monta as peças de inventário com a mesma geometria usada por `Suits` no personagem. O HTML lê os vértices exportados pelo cliente de teste. O capacete fica apoiado na borda, com a viseira para a frente. Na versão de item, o corpo dos nove peitorais é 22% mais comprido. As ombreiras e os modelos vestidos mantêm o tamanho original. A luz parte da traseira dos dois apoios no tick 28. O brilho da peça atinge o pico no tick 48 e termina no 56. A operação não ganhou tempo de espera.

O cliente integrado registrou 24 capturas em `suit-long.log`, incluindo o inventário com as 36 peças, a multiferramenta, o peitoral, a evolução de Escudo II e Visão noturna no capacete. A comparação dos vértices antes e depois do ajuste de comprimento confirmou a mudança dos nove peitorais e a preservação das outras 27 peças. A verificação do HTML no Chrome percorreu 206 atalhos, 84 poses de equipamento, os 31 módulos e as nove vistas industriais. O ajuste final dos peitorais foi conferido no HTML e no jogo. A prévia em `estacao-luz.gif` usa 80 quadros do visor. Esta revisão visual não incluiu nova rodada em servidor dedicado ou com dois jogadores.

## Encaixe físico na estação

O JAR do primeiro encaixe tem 751.815 bytes e SHA-256 `6a47bf2bca6cdd5ea66859b515f2c506b74f9f8f7065f320e179b303c2bbd423`. O build em `dock-raised-build.log` confere o alinhamento dos quatro pinos de cada módulo e os limites das peças entre os apoios. A confirmação do servidor dispara 80 ticks de animação, sem atrasar a operação. O evento carrega apenas os índices visuais e o sinal de confirmação. Se o bloco acima estiver ocupado, a peça, a tela e os contatos continuam visíveis e o cartucho fica oculto.

O cliente integrado usou o mesmo JAR e registrou 19 capturas em `dock-raised.log`. Foram verificados Eficiência na multiferramenta, Proteção térmica no peitoral, evolução para Escudo II e retorno ao repouso. As linhas `F20 FIT` registram a compatibilidade de 80 equipamentos sem melhorias. Não houve rodada em servidor dedicado nem teste com dois jogadores nesta revisão.

O Chrome verificou os 31 módulos, 84 posições de equipamento incluindo quatro modos de área, encaixe, luzes, pausa, repetição e repouso. Também percorreu os 170 atalhos e as nove vistas industriais. A prévia `estacao-encaixe.gif` reúne 80 quadros do visor.

## Tela da estação e contatos

O JAR da etapa de tela e contatos tem 748.267 bytes e SHA-256 `b72e4a69db44fd45e8a690799509ff2bf548f3d9ddec4ef806decdb6a0c042f1`. O build em `station-final-build.log` conferiu os pictogramas dos 31 módulos, as duas faces da tela e as posições dos quatro contatos. A estação recebe eventos visuais com o índice do módulo. A animação de confirmação dura 64 ticks e não adia o serviço. Os itens continuam no menu de cada jogador. O bloco mantém apenas a energia ao salvar.

O ensaio em `station-final.log` registrou 15 capturas no cliente integrado, incluindo a instalação de Eficiência e Proteção térmica, a evolução para Escudo II, a luz sequencial, a confirmação dentro do menu e o retorno ao repouso. O menu rejeitou a repetição do comando já executado em cada operação. Não houve teste simultâneo com dois jogadores nem nova rodada em servidor dedicado.

O Chrome exibiu 31 imagens distintas no seletor e testou a sequência e a repetição para cada módulo. O ensaio também percorreu os 170 atalhos e conferiu pausa, retorno e ciclo nas nove vistas industriais. O HTML repete a demonstração e inclui cenas do cliente. A prévia `estacao-em-operacao.gif` tem 80 quadros extraídos do visor.

## Oficina em movimento

O JAR desta etapa tem 717.550 bytes e SHA-256 `d7cf5753d617ee54d016fc3f26318f96a6b89b3c7807daa5cfa6e9c51ddd854e`. Em relação à oficina estática, 922 arquivos são idênticos. Mudaram o controlador e cinco modelos. Entraram o renderizador de cliente, três peças móveis, duas faixas de luz e suas texturas. Os processos e os dados persistidos não mudaram.

O build em `motion-vents-build.log` conferiu geometrias, conectores, curso das peças e faces luminosas. O cliente integrado em `motion-vents.log` registrou 33 capturas, seis quadros por máquina em operação, pausa por redstone, retomada e repouso. A sonda conferiu o estado de operação nos três controladores e encontrou 16 lingotes de Ascêndio, 14 rotores e uma Estrela nas saídas. A rodada usou o cliente integrado, sem repetir os testes de servidor dedicado.

O Chrome percorreu os 170 atalhos. Nas nove vistas das máquinas verificou mudança de quadro, pausa, retomada, ciclo e repouso. A prévia de oito segundos em `maquinas-em-operacao.gif` foi renderizada a partir do visor. O vapor do HTML simula as partículas distribuídas pelo cliente do Minecraft. As luzes iluminam a própria superfície, sem alterar a iluminação dos blocos vizinhos.

## Máquinas e estruturas

O JAR da etapa estática tem 708.621 bytes e SHA-256 `ce21c2d1b34389115f0a302786dfeda2e7eaec6ff2ac0d76cbe6b57c40298d67`. Em relação à revisão dos módulos, 896 arquivos permaneceram idênticos. Mudaram 21 modelos de bloco e a textura da estação. As dez adições são os recursos dos sinais de operação e o acabamento dos contatos. Nenhum arquivo foi removido.

O build em `workshop-checked-build.log` verificou limites, texturas, portas e sobreposição de faces dos 21 modelos. O cliente integrado com `F20_WORKSHOP` registrou 16 cenas e os estados dos 42 blocos externos aos painéis em `workshop.log`. A sonda verificou as saídas de lingotes de Ascêndio, rotores e uma Estrela da Ascensão. O ensaio no Chrome percorreu 170 atalhos, testou o acesso pela aba Estação e alternou entre o controlador e a máquina montada. Naquela revisão, o HTML mostrava apenas um quadro da operação.

## Módulos em 3D

O JAR desta etapa tem 698.166 bytes e SHA-256 `1863a4d522f330fbf26024a458efc2749be8d931dd3151a8663b23d00b28df8d`. Em relação à revisão da Estrela, mudaram apenas os 31 JSON de modelos dos módulos. Os outros 887 arquivos permaneceram idênticos, incluindo as texturas originais.

O build em `modules-final-build.log` conferiu as sete poses e a projeção frontal de cada peça na grade de 16×16. O cliente com `F20_CARTRIDGES` registrou 11 cenas em `modules-final.log`, incluindo os 31 módulos em molduras, pares nas mãos, inventário, chão e estação. O teste do HTML no Chrome percorreu os 161 atalhos de Todos os itens, alternou entre perfil e perspectiva, abriu os 31 modelos pelas fichas de receita e filtrou por “térmica”.

## Estrela, componentes e Domínios

O JAR desta etapa tem 648.532 bytes e SHA-256 `48a205025b89315db9de1de73065fc402634ce77e9badab2ed729b88a893ca25`. Em relação à revisão dos minérios, 886 arquivos permaneceram idênticos e nenhum foi removido. As 32 diferenças correspondem a 15 modelos de item, 15 atlas, um modelo de bloco e uma textura de bloco. Nenhum ID, processo ou atributo mudou.

O build em `star-final-build.log` validou as 15 geometrias distintas, as sete poses de exibição de cada uma e o descarte do relevo em faces cobertas. A conferência das caixas rotacionadas incluiu limites, conexão entre elementos e faces coplanares. O cliente de demonstração com `F20_STAR` registrou dez cenas em `star-final.log`, incluindo os 16 modelos em molduras, itens nas mãos, inventário, chão, parede e piso. O teste do HTML no Chrome percorreu 130 atalhos do visor, girou os modelos e verificou as duas seleções da aba Estrela e componentes.

## Minérios e ligas em 3D

O JAR desta etapa tem 617.491 bytes e SHA-256 `58430be9bc48bf287e5bf999d258e263c1d1312d04e5607059efed8dd6c390ba`. Em relação à revisão dos acessórios, 823 arquivos permaneceram iguais e nenhum foi removido. As 80 diferenças se limitam a 32 modelos de item, sete modelos de minério, 31 texturas de bloco e dez atlas de cores. As receitas, os IDs e as classes Java são idênticos.

O build em `minerals-final-build.log` validou os modelos e as faces de relevo com descarte por direção. A conferência de geometria verificou as peças conectadas e os limites dos itens com a rotação aplicada. Os veios têm até 0,9 pixel de relevo visual. A colisão continua cúbica. O cliente de demonstração registrou 34 cenas em `minerals-final.log`, incluindo as 24 superfícies de armazenamento, os materiais em molduras, as mãos e o inventário. O teste do HTML no Chrome percorreu os 114 atalhos 3D, incluindo os 63 da aba de materiais, e conferiu o retorno da vista de perfil à perspectiva. Os mundos de QA usam blocos posicionados para inspeção, sem ativar a geração natural da campanha.

## Acessórios em 3D

O JAR desta etapa tem 567.922 bytes e SHA-256 `790aa23436c5aa63e8871fafebd09b685a5d03a1cf45d2c5cc2910adbab39d3c`. A comparação com a revisão dos especiais preservou 879 arquivos e não encontrou remoções. As 14 diferenças correspondem a seis modelos, seis texturas de dispositivo, um modelo de magnetizador ligado e o registro visual no cliente.

O build em `accessories-build.log` validou 56 geometrias. O cliente de demonstração com `F20_ACCESSORIES` registrou nove cenas em `accessories.log`, incluindo molduras, mãos, ativação do magnetizador, inventário, chão e terceira pessoa. O teste do HTML no Chrome percorreu os 51 atalhos de itens, conferiu os modos disponíveis e a volta à perspectiva inicial. O ensaio cobre os modelos de item. A revisão não adicionou renderização no corpo via Curios nem alterou os efeitos no servidor.

## Cinco especiais em 3D

O JAR desta etapa tem 554.037 bytes e SHA-256 `e2362010777f8e12be9c3f3da2454a3c7637dae5fa9d5485ba5f59b25bc33aa4`. Em relação à revisão das cabeças, 871 arquivos permanecem idênticos. A alteração abrange cinco modelos de inventário, quatro modelos de área, cinco texturas de dispositivo e o registro visual de modo no cliente. Não houve remoções.

O build em `specials-final-build.log` verificou 49 geometrias distintas com sete poses de exibição. A verificação das caixas rotacionadas dos nove estados especiais confirmou a continuidade das peças e os limites da grade. O catálogo lê essas geometrias e suas texturas do JAR. O Chrome conferiu os 45 atalhos do visor, as comparações das 40 clássicas e a troca de modo dos quatro dispositivos. O cliente de demonstração com o marcador `F20_SPECIALS` registrou dez cenas em `specials-final.log`, incluindo a parede com os nove estados, as duas mãos, inventário, chão e terceira pessoa. A revisão visual não repetiu os ensaios de servidor dedicado.

## Espessura das picaretas e enxadas

O JAR desta etapa tem 543.520 bytes e SHA-256 `d680697b201a07dfdd2edded2a491de09131f23ee7dced7fe64b82b961e8e572`. Mudaram as cabeças de oito picaretas e oito enxadas. O gume da enxada subiu 0,51 unidade na grade de 16. A comparação confirmou cabos, encaixes centrais, texturas e poses idênticos, além de 865 arquivos inalterados. O build está em `thickness-build.log` e as dez cenas do cliente em `thickness.log`. O catálogo usa o perfil `v3-thickness` e a cópia de `v3/pre-thickness/` para comparar essas 16 peças com a versão imediatamente anterior.

## Estilos 3D por família

O JAR da primeira revisão por família tem 543.492 bytes e SHA-256 `b2eeef29de8f04a2a111a43512f05aeb715ffdd74569cabbddd1b540aed0e828`. Somente o campo `elements` dos 40 modelos clássicos mudou em relação à primeira versão 3D. Os outros 841 arquivos permanecem idênticos. Os modelos usam de 14 a 23 elementos. A conferência das caixas rotacionadas verificou a continuidade das peças. O teste do visor em Chrome alternou as duas versões dos 40 modelos e conferiu o retorno à imagem inicial.

O build offline está em `families-build.log`. O cliente integrado de demonstração registrou dez cenas em `families.log`, com as oito famílias em molduras, seis ferramentas nas mãos, inventário, chão e terceira pessoa. A conferência cobre a resolução e o campo de visão usados no ensaio.

## Primeiros modelos 3D

O JAR 3D de 543.168 bytes tem SHA-256 `07e749dac87147304dd0428c87d2564dda094e837037a01e84d91063f948dd72`. Em relação à revisão 2D, mudaram os 40 modelos JSON das ferramentas clássicas e foram adicionados oito atlas de 16×16. Os demais 833 arquivos permaneceram idênticos, desconsiderando diretórios. O build em `forge-build.log` conferiu 40 geometrias distintas, sete contextos de exibição e as duas mãos. Cada modelo tem entre 14 e 23 elementos. Uma verificação local das caixas rotacionadas confirmou que todas as peças estão conectadas.

O cliente integrado com o marcador `F20_MODELS` registrou dez cenas em `forge-final.log`, incluindo as 40 ferramentas em molduras, três pares nas mãos, o inventário, o chão e a pose em terceira pessoa. O visor HTML usa projeção ortográfica com luz própria. As imagens em molduras e nas mãos são capturas do cliente de demonstração. O teste de câmera cobre as condições de resolução e campo de visão do perfil local. Os ensaios do dedicado são os da lógica original da V3, preservada nesta revisão visual.

## Revisão anterior em 2D

O JAR de teste com as ferramentas redesenhadas tem 491.803 bytes e SHA-256 `a12fbe785c9331932949aec3d3c33522eae6166f0a1b6603d3d2b2ab4b710558`. A lista de entradas permaneceu igual. Em relação à primeira V3, mudaram os 40 PNGs das ferramentas clássicas e a escala e posição das oito picaretas em primeira pessoa. Os outros 894 arquivos são idênticos. As matrizes de materiais e equipamentos foram conferidas contra as texturas do JAR.

A primeira passagem registrou 39 cenas em `tools.log` e mostrou uma ponta de picareta fora do quadro. Após o ajuste, `hands-build.log` registra o build e os testes de conectividade. O cliente descartável com `F20_PHOTOS` e `F20_TOOLS` repetiu sete cenas em `hands.log`. As pontas ficaram visíveis em repouso com a picareta de Ascêndio à direita e a criogênica à esquerda. O teste usou o campo de visão e a resolução do perfil de demonstração.

## Implementado e ensaiado

- `build.log` registra 206 modelos, 18 texturas vestidas, 152 receitas de bancada, 80 desbloqueios e 77 lotes. Há nove receitas Create adicionais. A verificação estática do grafo considera os materiais externos e as amostras disponíveis na era prevista. A rota-base até a primeira Estrela custa 3.052.800 FE sem a infraestrutura.
- A comparação por SHA-256 preservou 218 arquivos de assets da V2, incluindo os ícones 2D de referência e as texturas vestidas dos nove trajes, desenhos 2D dos acessórios e texturas originais dos painéis industriais. Os 106 PNGs redesenhados, os 40 modelos de ferramentas clássicas, os 36 modelos de inventário dos trajes, sete modelos de especiais, seis modelos de acessórios, 39 modelos minerais, 16 modelos da cadeia da Estrela, 20 modelos industriais e os dois arquivos de idioma explicam as alterações nos 490 arquivos-base. `preservados.sha256` contém a lista individual. Os 174 modelos anteriores estão presentes. O JAR passou de 420.667 bytes na V2 para 491.983 na primeira V3.
- `client.log` documenta cenas das duas mãos, terceira pessoa, combate, chão, molduras, inventário e saída dos três controladores em uma compilação intermediária da V3. `surfaces.log` registra 25 ambientes de 5×5 sem shaders com um cubo avulso e carcaça industrial. `controls.log` registra a interface final em perfil mínimo. A sonda posiciona itens diretamente para as fotos. O dedicado testa as operações separadamente.
- Nas fotos da galeria inicial, a mediana da V2 foi 58 FPS, 1,01 ms/tick e 1.101 MiB de heap em 35 cenas. A primeira galeria V3 registrou 58 FPS, 1,25 ms/tick e 937 MiB em 39 cenas. Cenas, tempo de coleta de lixo e condições de carga variam. Os valores caracterizam essas execuções locais.
- `final.log` registra reinício de um lote pela metade, entrega única dos insumos na desmontagem, 77 lotes completos com controle de energia, subprodutos, saída cheia, redstone, estrutura e automação por cabo do Mekanism e funil. O dedicado partiu de cópia do mundo da V2. A pilha de ensaio criada na V3 com nome próprio, Reserva II, Toque suave, 33 de dano e 8.192 FE foi serializada e recuperada de baú após reinício.
- O menu da estação passou por transferência de inventário, instalação, repetição da mesma ação, alternância, recarga, rejeição por pontos, retirada com dano preservado, saída ocupada, evolução, conflito Fortuna/Toque suave e fechamento. Os equipamentos da V2 sem encaixes são representados no ensaio por pilhas sem componente modular.
- O teste do corte 3×3 usa o módulo Toque suave. A consulta inicial via lista persistida foi substituída pela leitura de nível efetivo. O dono do claim recebeu nove pedras com custo de 2.880 FE e nove de desgaste. O visitante manteve 8.000 FE e nenhum bloco foi perdido. No 5×5 com filtro, fundição e coleta, o teste sem carga preservou o centro. A picareta da Ascensão entregou 25 lingotes de ferro, preservou a durabilidade e consumiu 18.000 FE de 24.000.
- A sonda fabricou 80 equipamentos. Verificou escudo, proteção de queda e fogo, congelamento, visão e retirada, comida, cura, ar, síntese e reparo com eficiência, além das especializações e Curios. Na Lua do Ad Astra, o traje consumiu gás no vácuo e o regulador economizou uma unidade usando 96 FE. No cliente integrado com voo permitido, 22 chamadas de tick da sonda acionaram 20 impulsos de 240 FE, restando 3.200 de 8.000 FE.
- O dedicado final apresentou os mesmos 30 IDs de receitas externas com erro de leitura do dedicado V2. A integração PneumaticCraft com Botania também já aparecia na V2. A rede bloqueada no cliente demo impediu a consulta de chave pública do launcher. Os registros de erro examinados não apontaram falha de carregamento do Core.

## Implementado com validação parcial

Faltam partidas reais com dois clientes para avaliar concorrência e reconexão, morte, travessia de dimensão, enchimento total do inventário ao fechar, salto dimensional, voo prolongado de tier V, atração com Curios, interação simultânea com Ultimine e encantamentos de terceiros. O teste de voo simula os ticks do jogador. O ensaio de migração usou cópia descartável e uma pilha sem encaixes, sem inventários pessoais. As redes de autocrafting de AE2 e Create, a carga direta em máquina de outro mod, o Oxygen Loader e os perfis com shaders ainda precisam de ensaio. A versão atual usa energia e itens nas capacidades próprias. O tanque lunar usa a API do Ad Astra.

## Integração futura

Os 77 objetivos dos cinco capítulos foram conferidos estaticamente quanto a referências e ciclos. Geração, emissão de certificados, loot de chefes, gates, regras de EMC e Replication e os ajustes de progressão externa continuam na área inativa. As capturas e as sondas usam insumos fornecidos. A campanha survival completa e a obtenção de Astrálio em Fobos na versão compartilhada dependem de reconciliação com a 0.9.1.

# Validação do Ascension Core 0.20.2-dev

JAR de ensaio local com SHA-256 `a6681b562f28a7f9060b1c8c0547e018d9ec231d27e3cd8667ea7ceb8052bc67`. O cliente fotografado e o dedicado usaram esse mesmo arquivo. Minecraft 1.21.1, NeoForge 21.1.269, Java 21, perfis descartáveis e overlay inativo. Os arquivos citados nesta seção ficam em `dist/f20/v2/`. O [guia de teste](FASE20_INTEGRATION.md) explica a reprodução.

## Evidência funcional

| Ensaio | Resultado observado |
|---|---|
| Build offline e catálogo | `v2.log` registra 174 modelos, 18 camadas, 44 ferramentas, 24 estados orientados de painéis e duas traduções. Os 174 IDs de modelo da 0.20.1 permanecem. Os seis acessórios e a insígnia preservam os PNGs. O cruzamento estático conferiu 123 IDs explícitos com o catálogo e o registro local. |
| Receitas e progressão | 150 grades de bancada, 9 misturas Create e 43 processos. O cálculo até a primeira Estrela usa 3.052.800 FE nos lotes-base, com recursos externos fornecidos e sem infraestrutura. Os cinco testes Node do patch passaram. Os 66 objetivos propostos ficam nos capítulos inativos. |
| Dedicado de teste | `final-server.log` registra 76.292 receitas com 339 JARs de terceiros. Os 30 erros de leitura de receitas externas têm os mesmos IDs de `dist/f20/quality/server.log` da 0.20.1. São 26 de cataclysm_spellbooks, dois de avaritia, um de jurassicreborn e um de farmersdelight. Nenhum erro de receita do Core. |
| Equipamentos | A sonda fabricou e verificou o reparo de 36 peças, 40 ferramentas clássicas e quatro energizadas. Fabricou seis acessórios e testou slots ativos do Curios. Conferiu velocidade submersa da enxada abissal na mão principal, em terra, guardada e na outra mão, efeitos térmicos, alvos, carga, desgaste e intervalos de uso. |
| Ambiente | O Ad Astra reconheceu o traje lunar completo e consumiu oxigênio da pilha equipada no vácuo da Lua. A comparação em ambiente respirável preservou a carga. Solar e Criogênico passaram nas tags de calor e frio sem reconhecimento como trajes pressurizados. |
| Broca 3×3 | Em `drill-claims.log`, dois jogadores simulados pelo servidor tentaram quebrar pedra no mesmo claim do FTB Chunks. O visitante conservou 8.000 FE, sem quebra, desgaste ou drops. O dono ficou com 5.120 FE, nove pontos de desgaste e nove pedras com Toque Suave. |
| Indústria | 16 lotes de refino, cinco de montagem e 22 de síntese passaram com insumos fornecidos e ticks acelerados. A sonda conferiu rotação incorreta, peça ausente, redstone, FE, saída cheia, preservação de amostra, reserva, transferência rápida, rendimento e remoção do cabeçote durante lote duplo. |
| Automação em ticks do mundo | O cubo básico do Mekanism alimentou a Refinaria pelo cabo universal básico. Um funil lateral forneceu o bruto. Dos 32.000 FE iniciais, restaram 25.600 no painel. A consulta de dados mostrou dois lingotes no slot 10 e uma amostra no slot 1. A sonda forneceu a amostra e conferiu a porta de saída. |
| Reinício | Um refino ficou em 50/100 ticks, 0 FE, dois brutos e uma amostra. Depois de salvar e reabrir, os 3.200 FE restantes bastaram para produzir dois lingotes. O bruto restante caiu uma única vez ao quebrar o painel. `final-reopen.log` registra `reopen=true errors 0`. |
| Save 0.20.1 | Uma cópia do mundo fotografado na versão anterior abriu durante o refinamento da V2. Os três painéis antigos ficaram pausados com FE e estoque. `legacy.log` registra 1.602.784 FE e 14 lingotes na Refinaria, 1.258.496 FE e 12 rotores na Montadora, 1.167.360 FE e 16 ligas de entrada no Fabricador. Mantenha os controladores e complete as camadas descritas em [INDUSTRY.md](INDUSTRY.md). |

## Imagens e custo observado

A galeria local `revisao-visual.html` incorpora dez folhas, 24 capturas da 0.20.1, 35 da V2 e uma da migração. O cliente usou sete JARs externos, incluindo JEI, Ad Astra e Curios, sem shaders. A comparação cobre nove trajes de frente, lado e costas em suportes, mistura de peças, pose de golpe, agachamento do jogador, inventário, mãos, molduras, chão, atividade, repouso, interfaces e falha de formação.

Após os ciclos em tempo de jogo, a sonda leu nas portas de saída **14 lingotes de Ascêndio, 12 rotores de precisão e uma Estrela da Ascensão**. São estoques acumulados. As fotos das interfaces mostram momentos anteriores à leitura de `F20 product` em `studio.log`. Durante a revisão foram corrigidos o registro duplicado do peitoral do Ad Astra, a sobreposição no conjunto abissal e o caminho das texturas dos dois dispositivos 3D no atlas de itens.

| Medida | 0.20.1 | 0.20.2 |
|---|---:|---:|
| FPS mediano das 24 cenas comuns | 58 | 58 |
| Tempo mediano de tick do servidor integrado | 1,185 ms | 1,040 ms |
| Heap usado mediano da JVM | 871 MiB | 1.133 MiB |
| Maior heap observado nas cenas comuns | 1.052 MiB | 1.450 MiB |
| Inicialização do JEI | 657,3 ms | 659,2 ms |

Amostras em `cenas.csv` extraídas de `base.log` e `studio.log`. Uma leitura por captura e uma inicialização de JEI por versão. A V2 percorreu mais cenas entre as medições. A memória usada aumentou nessa rodada e inclui alocações transitórias do cliente, servidor integrado e capturas. A coleta de lixo e a ordem das fotos impedem atribuir o aumento aos modelos ou concluir sobre retenção de memória. A comparação é local e curta.

## Limites da revisão

- O dedicado usou a base 0.9.0 com Packet Fixer. O cliente reduzido permitiu inspecionar as renderizações e o JEI sem as interferências de interface da base completa. Faltam revisão de todas as escalas de GUI, das interações com outros modelos vestíveis em voo e da navegação das categorias com o catálogo completo.
- Os testes do tanque e do ambiente usam as APIs dos mods. Faltam abastecimento manual no Oxygen Loader, viagem de ida e volta a Fobos, coleta natural e campanha de sobrevivência. O perfil sem overlay não emite certificados. Os equipamentos e as máquinas foram ensaiados com suprimentos controlados.
- A rota comprovada de automação usa Mekanism e funil. As máquinas recebem itens e FE. Não há tanque industrial. Transporte por Create e autocrafting AE2 não foram montados. Fortuna e a convivência com Ultimine em uma sessão de jogadores autenticados continuam pendentes.
- A validação com duas conexões simuladas não cobre login de duas contas reais. As receitas externas, a economia, as quests e o desempenho do pack consolidado dependem da reconciliação da 0.9.1. As sondas e os dados dos mundos ficam fora da distribuição.

---

# Validação do Ascension Core 0.20.1-dev

JAR de entrega com SHA-256 `9c7254938eedc2d37ed1419c0aab8db1f9c85aac743c043533f41988bdd6dee1`.

## Ambiente e resultados

Perfis descartáveis da base core 0.9.0 com Packet Fixer, Minecraft 1.21.1, NeoForge 21.1.269 e Java 21. Nenhum perfil do jogo recebeu o overlay desta revisão. Os logs citados ficam em `dist/f20/quality/`. O jogo e o dedicado carregaram sondas locais distintas, excluídas da distribuição.

| Verificação | Evidência |
|---|---|
| Build Gradle offline | Bytecode 21, 174 modelos, traduções pt_BR e en_US, 18 camadas de armadura, 44 ferramentas com pixels conectados, 24 variantes orientadas de controladores e 80 desbloqueios de equipamento. Ver `build-models.log`. |
| Preservação e progressão | 128 modelos anteriores preservados por ID, seis acessórios e insígnia com PNGs idênticos. 148 receitas de bancada sem grades repetidas, 9 misturas do Create e 43 processos. O grafo alcança os produtos fabricáveis com brutos, amostras e demais entradas externas fornecidos. Inclui controladores e peças de montagem, sem usar cultivo para obter o primeiro material. |
| Patch inativo | Cinco testes Node passaram, incluindo emissão por equipe, reposição, restrições do Replication e 11 ajustes de receitas. Os quatro capítulos próprios têm 66 objetivos e 202 IDs reservados. A análise estática não encontrou ciclos ou referências ausentes. |
| Dedicado em 127.0.0.1 | Com 339 JARs externos, carregou 76.290 receitas. A sonda fabricou os 72 equipamentos básicos pelas receitas reais, verificou reparo, atributos e nível de coleta e exercitou especializações, tanque lunar, FE e intervalos de uso. |
| Máquinas | 16 processos de refino, 5 de montagem e 22 de síntese. A sonda usou as capacidades NeoForge e o ticker real com insumos injetados e ticks acelerados. Conferiu sentidos, amostras, saldo de FE, saídas, redstone, estrutura incompleta, reserva, dois lotes simultâneos, recuperação térmica, bloqueio por saída cheia, transferência rápida e referências após quebra. |
| Persistência | Em `server.log`, um refino com dois brutos e uma amostra parou em 50/100 ticks e zero FE. Depois de salvar, parar e abrir a mesma cópia, `reopen.log` mostra `reopen=true errors 0`. Os 3.200 FE restantes renderam dois lingotes. Quebrar o painel devolveu o bruto restante uma única vez. O carregamento manual temporário do chunk da sonda foi desfeito. |

## Cliente e inspeção visual

O cliente demo com 370 JARs externos abriu o mundo local, carregou 76.618 receitas e salvou no encerramento. O log de depuração do JEI registrou as três categorias. Essa primeira passagem, no JAR iniciado por `1f1439ac`, revelou frestas no topo de capacetes e sobreposição de botões do Inventory Profiles Next à prévia da receita. As correções foram vistas com esse mod no perfil reduzido de `photo.log`, no JAR `4d67a93b` usado também para a reabertura do dedicado.

O mesmo ensaio revelou quatro receitas de bancada com insumos de campanha ausentes no cliente reduzido e ferramentas cortadas nas bordas da câmera. A revisão condiciona essas receitas aos itens registrados e reposiciona as ferramentas apenas em primeira pessoa. Duas aberturas de uma nova cópia reduzida pararam na inicialização de `Features.ENABLE_PROFILES` do Inventory Profiles Next 2.2.5, antes do ingresso no mundo. Os relatórios estão em `dist/f20/quality-render/crash-reports`. Não houve alteração da configuração compartilhada.

## JAR de entrega

No primeiro ensaio simultâneo desse JAR, o dedicado terminou com SIGSEGV em `ThreadFilter::accept` do profiler nativo do Spark. Ver `conditions.log` e o diagnóstico local `dist/f20/quality-server/hs_err_pid23657.log`. No ensaio isolado seguinte, com o mesmo perfil e o profiler ativo, as quatro receitas condicionais estavam registradas. `final.log` confirma 43 lotes sem erros, 72 equipamentos, pausa, retomada, quebra e encerramento normal. Essa última retomada ocorreu no mesmo processo. A prova de persistência entre processos consta na tabela acima.

A captura final do mesmo JAR em `studio.log` usou o cliente demo reduzido com sete JARs externos, incluindo Ad Astra, Curios e JEI, sem Inventory Profiles Next. As quatro receitas ausentes nesse perfil deixaram de gerar erros. O cliente salvou e encerrou normalmente. A galeria `revisao-visual.html` incorpora oito folhas comparativas e as 17 capturas de `dist/f20/quality-studio/screenshots/core/`, sem shaders. Conferimos frente, lateral e costas das oito linhas em suportes, misturas com peitorais encantados, traje lunar no inventário, acessórios na barra rápida, ferramentas nas mãos e no chão, um golpe de espada solar em alvo vanilla sem IA, os sete grupos de blocos, as três estruturas em operação, seus menus e o diagnóstico de uma bobina ausente. O golpe isolado não mede dificuldade. A amostra não cobre todos os movimentos, campos de visão ou combinações.

As matrizes têm 80 equipamentos, 174 registros de inventário e 200 receitas com IDs únicos em cada arquivo. O único JAR no ZIP é o Core. O instalador foi exercitado em pastas temporárias, incluindo o modo `--core-only`, conflitos, repetição da instalação, integridade e a seleção de recompensas. Nenhum desses testes abriu um jogo com o patch.

## Limites e continuidade

As falhas preexistentes de terceiros continuam visíveis. O controle e o dedicado da revisão registraram 60 erros do RecipeManager e 291 do LootDataType. No cliente completo foram 74 e 291 respectivamente. Nessas execuções não houve linha de erro com ID `ascensioncore:`. O cliente isolado sem rede também registrou falhas de serviços externos.

Faltam viagens e tempos de progressão em sobrevivência, operação manual no Oxygen Loader, acessórios em conjunto com outros equipamentos em campo, testes de claims com dois clientes autenticados, rede de tubos externa, transporte pelo Sable e avaliação de desempenho na base consolidada. A obtenção natural, a certificação, as proteções econômicas e as quests pertencem ao patch inativo. Os testes anteriores com esses recursos não certificam a nova versão. A entrega é para [ensaio local em criativo](FASE20_INTEGRATION.md).

---

## Histórico de 0.20.0-dev

Os registros abaixo descrevem a integração anterior e permanecem para comparação. Incluem testes que usavam o overlay e a implementação antiga de duas máquinas.

Base controlada 0.9.0 com hotfix em c135a3a. Evidências locais em dist/f20/, fora do Git. Os mundos e os perfis de QA são descartáveis. O teste de equipe simula conexões internas no dedicado. Credenciais, autenticação remota e hospedagem ficam fora desse ensaio.

### Verificações de conteúdo

* Servidor core com 339 JARs externos conferidos por SHA-1 do lock. O perfil isolado de cliente teve 370. Cliente demo em Java 21 ARM64, Apple M5, Metal OpenGL 4.1, com rede desligada. O mundo de controle reabriu pelo Quick Play. O log confirmou entrada local, carregamento de 76.573 receitas, 125 capítulos, 1.402 quests e 7 tabelas, registro das duas categorias do Core e conclusão da inicialização do JEI em 58,37 s. O cliente foi encerrado por sinal. A interface em jogo e o salvamento no encerramento do cliente não foram inspecionados. Duas explicações e a dependência do anel foram revistas no livro depois do teste gráfico.
* No dedicado original eram 121 capítulos e 1.336 quests. O overlay inclui 23 quests de prospecção, 17 de indústria, 11 de síntese e 15 de equipamentos. As 202 referências de ID próprias não colidiram com a base nem com os 5.805 IDs identificados na integração da 0.9.1 em c92c23f. O gerador verifica ciclos e liga os capítulos à campanha e ao grupo Indústria sem escrever em nenhum arquivo anterior.
* Cinco testes Node, incluindo as 11 substituições contra receitas originais nos JARs. Python confere as duas traduções, o grafo dos oito domínios, custo por lote, compactação, os modelos, as seis receitas pós-Estrela e as texturas vestidas. A galeria dos ícones foi inspecionada. O build usa bytecode 21. O compilador avisa sobre API de seta do JEI depreciada na versão fixada.
* O primeiro ensaio real mostrou que a enumeração de tags via KubeJS não aplicava as três restrições do Replication. A correção gera os dados a partir dos modelos do JAR. Outro ensaio executou os comandos de criação e ingresso de equipe no mesmo tick e o FTB terminou a entrada após a asserção. A sonda de teste passou a separar ações em ticks e a verificar a equipe ativa.
* O bloco de controle em 0 160 0 sobreviveu à atualização do mundo. Uma refinaria em 3 161 3 salva com uma unidade bruta, uma amostra e 50/100 ticks voltou no mesmo ponto. Injetar os 3.200 FE restantes terminou o lote, entregando dois lingotes, uma amostra e zero FE. O comando de loot contra um veio natural de Ascêndio com picareta de diamante retornou o bruto. Com Toque Suave retornou o bloco.

### Minérios em chunks novos

O leitor Anvil contou 974 chunks completos do mundo descartável. Foram gerados pelo servidor de teste com seed 202020. Nenhum minério foi colocado por comando na amostra. Os números são contagens dessa seleção, sem estimativa de rendimento por hora. Nenhum dos sete apareceu em uma dimensão não prevista dentro da amostra.

| Ambiente | Chunks completos | Minérios encontrados |
|---|---:|---|
| Mundo normal, inclusive oceano profundo | 248 | 43 Ascêndio e 157 Abíssio |
| Lua do Ad Astra | 121 | 176 Lunário |
| Lua física | 121 | 209 Lunário |
| Vênus | 121 | 93 Solarita |
| Glacio | 121 | 56 Crionita |
| Ilhas do End | 121 | 7 Vóidio |
| Fobos | 121 | 84 Astrálio |

O resultado fica em dist/f20/final-chunks.json. Este teste não comprova a viagem de ida e volta em survival. Os mundos importados continuam precisando de chunks novos.

### Base e regressões

A segunda atualização das referências encontrou atividade de menu e terreno. A integração 0.9.1 altera o lock, sete capítulos, dados de construções e loot. O arquivo de eras mudou o número da versão e preservou os marcos na revisão consultada. A consulta textual às tabelas de loot e metadados das construções não encontrou os 12 IDs das saídas ajustadas. Ainda é necessário reconciliar os itens efetivos das salas e barris. A base de teste já registra falhas de receitas de terceiros, loot do DnDecor e referência de tag do Jurassic Reborn. O primeiro boot com o conjunto completo teve as mesmas 60 linhas de erro do RecipeManager e 291 do LootDataType que o controle, sem atribuição a registros do Core. O teste sem rede também registra falhas de serviços externos.

### Sonda do servidor dedicado

Em dist/f20/validation.log, `f20test` consultou 128 registros. O ProjectE não atribuiu valor a nenhum deles e as três exclusões do Replication estavam presentes em todos. O RecipeManager do dedicado carregou 76.245 receitas. As 11 receitas alteradas e a alternativa de Infinity foram localizadas e serializadas com ingredientes do Core. Os testes de carga de quatro ferramentas e acessórios, cópia de pilha, 66 predicados de tarefas de item do FTB, controles de movimentação e todos os 43 processos passaram. Cada lote foi executado pela capacidade de itens e energia e pelo ticker da entidade real em área descartável. A sonda verifica o bloqueio sem amostra, a quantidade produzida, o consumo e a preservação do catalisador.

`f20test teams` conectou três jogadores simulados em duas equipes. O servidor negou emissão antes da era e sem bruto, exigiu uma ametista, preservou o bruto e autorizou a reposição para o segundo membro. A outra equipe não herdou essa descoberta. No mesmo ensaio, a broca da equipe extraiu os nove blocos com custo de 2.880 FE e a externa quebrou zero no claim. As tabelas de Wither e Ignis foram executadas com e sem crédito ao jogador. Atribuíram um e três fragmentos apenas com crédito. Não houve luta nem alteração em IA. O ensaio com contexto de loot e o teste de receitas não medem dificuldade de combate nem substituem a fabricação manual em máquinas de terceiros.

No reinício seguinte, dist/f20/rejoin.log confirmou a reabertura do livro com 1.402 quests, o ingresso dos três jogadores e `F20 teams reopen=true errors 0`. O membro da equipe pôde solicitar nova amostra sem portar o bruto e o jogador externo com a mesma era ainda teve de fornecer prova. O FTB transferiu os títulos e textos inline de SNBT ao arquivo de idioma do perfil no primeiro salvamento. Por isso o instalador oferece --bosses-only para a etapa em que o mundo só é criado depois da instalação.

O pacote de teste foi extraído em cópia descartável. O instalador recusou a ausência do marcador, conferiu os hashes e repetiu a instalação sem mudar os arquivos antes do primeiro boot. A comparação do pacote com o dedicado foi feita antes da normalização do FTB no ensaio de mundo novo.

### Perfil de mundo novo

Comparação única no mesmo Mac, Java 21, heap de 2 a 7 GiB, seed 202020, distância e simulação 4, 339 mods externos e nenhum jogador. Cada pasta começou sem mundo e sem configuração gerada pelo primeiro boot. O segundo perfil incluiu o JAR e as alterações de dados da fase. Nenhum dos dois recebeu a sonda de testes. O ponto final foi salvar um bloco de controle e encerrar o servidor. Os tempos entre a inicialização e o encerramento variaram.

| Medida | Controle baseline.log | Fase 20 cold.log |
|---|---:|---:|
| Primeira linha do ModLauncher até Done, aproximado | 75 s | 78 s |
| Intervalo informado pelo DedicatedServer em Done | 35,615 s | 34,485 s |
| Memória residente máxima, /usr/bin/time -l | 4.837 MiB | 5.525 MiB |
| Pico de memória do processo, peak memory footprint | 8.742 MiB | 8.891 MiB |
| Receitas do servidor | 76.132 | 76.245 |

O footprint subiu 149 MiB e o máximo residente subiu 688 MiB. Uma execução por perfil não separa o efeito do Core de variações de cache, coleta de lixo e memória comprimida. Isso não valida o orçamento de desempenho da 0.9.1. O perfil frio não teve erros com IDs da Fase 20 e as contagens de erros de loot e receitas ficaram iguais às do controle.

### Parecer de release

O complemento está disponível para ensaio local. A integração definitiva continua bloqueada pela ausência da 0.9.1 na main e pela validação conjunta pendente. O teste local de entrada em modo demo e as conexões simuladas não validam autenticação, Packet Fixer, timeout de hospedagem ou coop com duas contas. Ainda faltam sessão survival com viagens e retorno, duração real da progressão, avaliação das telas e dos trajes vestidos, transporte efetivo com Sable, balanceamento de afixos e magia, automação por redes externas e desempenho com jogadores. O teste do Sable verificou a tag e o caminho no código, sem montar um veículo. A lista de instalação e rollback está em FASE20_INTEGRATION.md.
