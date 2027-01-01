# Estado do desenvolvimento

## 01/01/2027 — Ruas e cômodos sem efeito no Rhino (conserto sem teste no jogo)

- Causa (docs/teste-092-resultado.md, `claude/teste-092`): `const` em laço guarda o primeiro valor; `BlockState.is(Block)` é ambíguo.
- `08` e `09`: variáveis declaradas fora dos laços; piso guia comparado por nome; tags de folha/tronco lidas por `getTags()`. `02` (startup): `let` dentro das arrows. Comportamento igual.
- Guarda: `python tests/geracao/sem_const_em_laco.py`.
- Pendente, fora deste conserto: dois `for (const …)` em `04_ascension_phase17_space.js` (linhas 18 e 28, tags de combustível e oxidante). Não verificado no jogo.
- Verificado só com Node/Python (mocks). Falta rodar no Rhino, no servidor da nuvem.

Segunda passada (relatório `claude/teste-092`, 83c002d): o `09` lê a máscara com `JsonIO.readJson` e `.get(...)`/`getAsString()`, porque o `JsonIO.read` transformava em número os setores só de dígitos. `08`/`09` usam `var` dentro das funções e a tag é lida por `getTags().toList()`, como na cópia que rodou no servidor. O `02_ascension_bairros.js` voltou ao original, que escreveu certo na parte 2 do teste. Colisão do Sable e o `04` ficam para depois.

## 01/01/2027 — Branch de teste da 0.9.2 (`integracao/teste-0.9.2`)

`dev3/juncao-0.9.2` (`676d421`) recebeu `terreno/patamares` (`bcc7b38`): cidades e acessos da junção mais o filtro de encosta da ilha Genesis e da biosfera. Passaram `spacing.py` (662 registros), `audit_structures` (272 moldes), `audit_scenarios` (262 NBT), `audit_structure_progression --check-all` (2.035/2.035 barris), `teste_exclusao`, `acessos.py` e `acessos_ilha_mercurio.py`. `encostas.py` para na guarda que compara com `c1e8ef2`, porque a junção muda scripts e estruturas; sem a guarda, passa. Sem servidor nem jogo. Nesta branch, `terreno/patamares` já está integrado.

## 01/01/2027 — Fase 22 e escrita das ruas e dos cômodos

O merge `6965a5b` incorporou `40d41f3` com os dois históricos deste arquivo. Configurações, perfis, instalador, empacotamento, ascension-core e phase20-integration conferem com a main solicitada. O core segue inativo. Passaram os oito testes de memória e quatro de perfis.

Em `472b3d5`, o ensaio de patamares mediu chamadas aninhadas por `SableCommonEvents.handleBlockChange`. No JAR Sable 2.0.7, `plot.LevelChunkMixin.sable$setBlockState` encadeia esse método à escrita por LevelChunk usada nos dois scripts das cidades. Isso identifica a rota, mas ainda não atribui os 4,5 s das ruas ao Sable.

- O editor compartilhado em `kubejs/startup_scripts/02_ascension_bairros.js` usa a seção local e mantém seus contadores, quatro mapas de altura, luz, marca de gravação e notificação de cliente. Só em chunks novos e disponíveis, sem pedir carga. Os degraus seguem a guia da peça porque a gravidade move cada coluna separadamente. A limpeza de vegetação depende da decoração posterior ao molde.
- Instalar também o script de inicialização e reiniciar o servidor descartável. Um reload de scripts de servidor não basta. Usar o perfil descrito abaixo. Verificar erros de Rhino, queda de tempo e reentrância, persistência, luz, visibilidade e colisão de veículos do Sable antes e depois de recarregar. A escrita direta não executa os eventos normais de bloco nem invalida explicitamente colisões já armazenadas pelo Sable.
- Passaram `editor_bairro_mock.js`, `comodos_mock.js` (104.284 intrusões artificiais removidas, preservados pedra, fluidos e entidades), 24 + 54 cenários, vagão, doca, cotas, exclusões, máscaras e auditoria das 1.336 missões. O mock rejeita qualquer chamada a `LevelChunk.setBlockState`. O subúrbio manteve zero perdas nos quatro cortes. Nas seis sem escadas dinâmicas, 18/30 ensaios de divisa ainda perdem ligação. Sem servidor ou cliente local.

## 01/01/2027 — Cidades após o ensaio de 25b9a91

A junção `b92e9b5` recebeu `77b9120` em `ea24ed0`, sem ativar as fases 20 e 21. As correções estão em `dev3/juncao-0.9.2`. A referência da nuvem continua sendo `df8e118`.

- **Ruas do subúrbio** (`601f2d7`, `4d9cdfe`). A origem faltava conforme a ordem de carga. A versão anterior percorria as colunas das caixas, lia altura até de vizinho sem mapa pronto e escrevia durante a carga. O bytecode mostra que `getChunkForLighting` consulta o futuro sem esperar e que `ChunkAccess.getHeight` pode preparar o mapa. Ainda falta isolar o pico de 4,5 s. A projeção `terrain_matching` move cada coluna do molde separadamente. A faixa de tufo marca a rota e a coluna baixa monta a subida após a projeção. Só o subúrbio usa esse script. O evento enfileira, e o tick consulta apenas chunks disponíveis, até 256 pontos por rodada. A meta de 2 ms é flexível. A fila tem limite e expira. Nos cortes +2, −3, +5 e +17, as perdas de conexão sem subida foram 5, 6, 5 e 6. Com o script ficaram em zero nos quatro casos, inclusive com indisponibilidade temporária.
- **Vegetação** (`b8ed82a`, `4d9cdfe`). As sete cidades usam máscaras do ar coberto de 40 moldes. Só troncos e folhas sem entidade de bloco entram na limpeza. O teste de quatro rotações removeu 104.584 intrusões artificiais e preservou os controles de pedra. A limpeza depende de ler a origem em até 200 ticks, com orçamento próprio de 96 faixas e alvo de 2 ms. Regerar as máscaras com `python tools/mascaras_cidades.py` após mudanças nos moldes.
- **Relevo** (`07beba1`). Dezesseis sondas recusaram 56 de 56 quebras laterais sintéticas. O mangue limita a diferença a sete blocos e o metrô exige leito a até dois blocos do pivô. Pode haver desnível entre sondas. Os testes não reproduzem as alturas exatas das seeds.
- **Metrô** (`f4c4a65`). A escada acabava um bloco cedo. Com apoio e mais um segmento em (58,23,8), oito portas e um baú voltaram a ter acesso, inclusive na volta. A grade de 52 para 49 aumentou os candidatos de 239 para 265 e de 238 para 265 antes dos filtros. O recálculo também reduziu em um chunk as grades de centro de dados, ligação industrial e terminal ferroviário de petróleo.
- **Hospital** (`50c36f7`). Os dois pivôs foram reproduzidos. O centro de dados ficava a quatro chunks, já dentro do raio antigo de cinco. Agora o centro de dados e a vila das fadas reservam o sorteio bruto do hospital em sete e oito chunks, inclusive nas bordas de bioma. Podem ceder mesmo onde o hospital acaba recusado. O teste da fenda sonda 80 blocos abaixo da superfície, próximo do Y −16 de `OceanTrenchStructure` no litoral. O bioma é uma aproximação do sorteio do mod.
- **Shopping A** (`aefda0f`). Havia seis partes superiores de portão sem folhas inferiores e obstáculos na descarga. Duas vergas fixas e a calçada livre permitem atravessar as seis posições nos dois sentidos. O medidor ficou intacto.

Para testar o tempo na nuvem, gerar cópias com `python tests/geracao/perfil_bairros.py dist/perfil` ou, para a referência, acrescentar `--antigo` em outra pasta. Usar as cópias apenas na sessão de medição da respectiva versão. Ler cada log com `python tests/geracao/perfil_bairros.py --log caminho/latest.log`. O instrumentador antigo procura trechos removidos. Comparar separadamente origem, varredura e subidas da referência, depois os eventos de carga e os ticks ativos de cada fila da revisão. A parada deve usar arquivos sem instrumentação.

**Validação local.** Passaram 24 casos do subúrbio e 54 dos outros bairros, 19 de acesso, exclusões, 662 registros de espaçamento, máscaras e quatro auditorias (272 moldes, 262 cenários, 2.035/2.035 barris, 1.336 missões). Nos cortes extremos de divisa, 18/30 ensaios das seis cidades sem script ainda perderam conexões. O gerador de perfis produziu três scripts com sintaxe válida e o resumo foi conferido com tempos artificiais.

O diagnóstico `frequencia_cidades.py` sem referência reprova ao comparar a grade orbital de 22 em `6d82e8d` com a de 107 já presente na 0.9.1. A comparação com `ea24ed0` passa no modelo de área. Ele não desconta a reserva especial do hospital, a fenda nem as novas recusas por relevo. Recontar em servidor o metrô (meta 85%), as vizinhas, inclusive vila das fadas e centro de dados, os cruzamentos, a vegetação, a água e os acessos nos pivôs do relatório. Ainda não há medição de custo ou estabilidade desta revisão no jogo.

## 01/01/2027 — Junção da 0.9.2 em dev3/juncao-0.9.2

A partir de `df8e118`, entraram a 0.9.1 (`7b7886a`), os acessos (`c1e8ef2`) e o campus do laboratório (`9cca364`), nessa ordem. O gerador conserva o assentamento nas peças iniciais e a projeção das avenidas. Calcula a grade depois de expandir os biomas. O depósito ferroviário e as duas variantes do centro de lançamento coincidem com os NBT de acesso. As nove peças do laboratório coincidem com as do campus.

A progressão abastece os barris e preserva a despensa nos anexos. O acesso aos estoques exigiu reposicionar barris no hospital e no shopping e ligar o deque da caixa d'água no mangue. A simulação passa a reconhecer `cave_air` e a abertura de barris pela lateral ou por cima. A comparação com a 0.9.1 confirmou 136 plantas e 349 tabelas de loot intactas, duas tabelas de despensa novas, o mesmo lock com JourneyMap, sem Xaero ou SSRD, e os oito arquivos corrigidos do Regions Unexplored.

- Passaram `audit_structures` (272 moldes), `audit_scenarios` (262 NBT), `audit_structure_progression --check-all` (123 estruturas, 2.035/2.035 barris ativos com loot), `audit_progression` (1.336 missões), `tests/phase19/acessos.py` (19 casos), `teste_exclusao` e a comparação dos 660 registros de `spacing.py --sem-medir`.
- Passaram 24 simulações do subúrbio e 54 das outras seis cidades em três relevos. Nos cortes artificiais de divisa, só o subúrbio tem o script de escadas ativo. As outras seis mantiveram perdas de conexão em 18 dos 30 ensaios de divisa, incluindo controles planos na contagem total.
- Removida a duplicação de `sonda` no merge de `Medicao.java`. Conferência estática dos métodos, sem compilação local por falta de javac. Aguardam a nuvem a geração, frequência, acesso, missões, estabilidade e custo reais. `terreno/patamares` fica para outra integração.

## 01/01/2027 — Retenção de Genesis e da biosfera

Na mesma amostra da seed 19001918, Genesis passou de 10 para 35 posições aceitas em 56 (62,5%). Marte passou de 381 para 415 em 661 (62,8%). Mantidos os conjuntos, distâncias e exclusões. O filtro da ilha verifica também as duas pontas e os flancos de cada ala. As 16 montagens aceitas no modelo continuam sem piora do máximo, com 514/514 alvos nos 14 percursos simples. Acessos independentes em `1cf429a`.

[Limites, missões e verificação na nuvem](../docs/patamares.md). As três missões posteriores têm caminhos alternativos. As duas visitas opcionais ainda precisam das estruturas. O teste local não comprova nascimentos ou distância do `/locate`. Usar `tests/phase19/retencao_encostas.py` nas saídas pareadas de espaçamento da nuvem e conferir as visitas, o relevo e o custo antes de integrar.

## 01/01/2027 — Piloto de encostas, somente Genesis e biosfera

O [teste real de 3a5a289](https://github.com/ygabsxw/project-ascension/blob/472b3d5/docs/teste-patamares-resultado.md) reprovou a intervenção no carregamento. Retirada em `19a18ce`. O commit `1cf429a` leva os acessos de `2ac9732` isoladamente sobre `c1e8ef2`. O novo filtro usa o Lithostitched antes da vegetação. Não escreve blocos. Os outros 14 locais voltaram à geração de `c1e8ef2`.

[Limites, amostra e reprodução](../docs/patamares.md). Passaram os 19 casos, os dez pontos dos moldes, oito controles do evento, 658 registros e três auditores. Em 44 cenários foram aceitos 16, sem piora do máximo simulado nesses 16 frente a `7b7886a`. A perda estimada de posições com bioma compatível foi 46/56 na ilha e 280/661 na biosfera. Não integrar antes de medir frequência real, paredes, custo, vizinhos, árvores, aparência e acesso em mundo novo. Não houve teste de servidor nesta etapa.

## 01/01/2027 — Retorno do servidor, ilha Genesis e observatório

O controle real `5d9fbe8` reprovou `c1e8ef2` em oito rolos de garagem, um baú e um barril. Nas duas garagens há agora acesso aos rolos, o desembarque na torre dos herbívoros ganhou dois blocos de ar e o barril do observatório saiu do canto vulnerável ao delta sem perder a tag. A simulação simples reproduziu nove falhas. A décima, na torre, só apareceu com colisão conservadora. A causa exata do baú no mundo segue pendente.

Ao contar também portas sem `half`, os 286 pares chegaram a 8.151/8.151 alvos, com os mesmos máximos e a mesma pegada de `3a5a289`. Os 19 casos e os três auditores passaram. [Comparação real e testes locais](../docs/patamares.md). Repetir na nuvem com atenção ao desembarque, ao magma e às 13 construções comparáveis. Apenas registrados os rebaixos da Lua, de Titã e do aeródromo.

## 01/01/2027 — Patamares em 16 locais

Em `terreno/patamares`, sobre `c1e8ef2`, o máximo externo diminuiu nos 286 pares contra `7b7886a` e ficou em até 8 blocos no modelo. Acesso a 7.898/7.898 alvos, 19 casos anteriores, três auditores e 658 registros conferidos. A única pilha movida, no centro de dados A, preserva as tags. A área de sorteio não mudou. O entorno alterado cresceu em 260 pares e há mais degraus de três ou mais blocos em 38. [Tabela, gerador, script e limites](../docs/patamares.md). Falta testar no mundo a execução do evento, o visual, os acessos, a frequência e o custo por chunk.

## 31/12/2026 — ruas do subúrbio sem espera, com degraus

Ajustes antes da nuvem: consulta que nunca espera no carregamento do chunk, saída imediata sem referência, degraus em desnível de 2 ou 3 e uma escada de mão por trecho em cada chunk. Script desligado nas outras seis até a nuvem aprovar o subúrbio. Passa em simulação; cobertura real da consulta e aspecto no jogo não medidos.

## 31/12/2026 — taludes em seis dos sete bairros e origem do erro de frequência

Os cortes retos em encosta viraram patamares irregulares (`talude.py`) no subúrbio e em cinco cidades; o mangue fica fora. Raio de encaixe 80 sem mudar ruas, lotes ou grades. Em simulação as faces altas caíram muito, mas sobram trechos retos (mais no shopping e na estação). O 100,5% previsto contra 53% medido veio do termo de cessão do modelo; os 99,34% estão descartados. Bateria leve e auditorias passam, menos `frequencia_cidades.py` (terceiros 82,1%, já conhecido). Sem servidor nem jogo. Ver `docs/cidades-validacao.md`.

## 31/12/2026 — hospital com a regra de sorteio do subúrbio

Hospital de volta à grade 53/23, com quadrado 7 e raio > 8 das vilas. Perda calculada para vilas: 89,6% da base, sem medição. Comando de nuvem para subúrbio e hospital juntos em `docs/cidades-validacao.md`. Shopping e estação receberam a mesma regra em commit separado; o cenário teórico de terceiros cai para 82,1%.

## 31/12/2026 — escadas de rua nas sete cidades

O script `08_ascension_ruas.js` atende as sete, e as 15 peças de rua das outras seis têm caixa de 24 (só o byte da altura mudou). Simulação com o script real passou. Sem validação em jogo. A frequência das seis continua sem medição e a projeção por área já errou no subúrbio. A conferência do `make.py` das vilas não rodou por falta de `dist/p19/evidence.json`.

## 31/12/2026 — reteste do bairro residencial

A grade 48/20 recupera 27 dos 30 pivôs após a exclusão de vilas no cálculo. Meta de 24 no servidor. Escadas de serviço no primeiro carregamento de trechos de rua, caixas mais altas para a missão e medidor de `01c3322` com veredito separado. Passaram 24 montagens, cortes em divisas, obstrução por folhas, encosta, 654 registros e exclusões. O cenário de terceiros em prado homogêneo ficou em 91,37%, abaixo de 95%. Falta testar o evento KubeJS, as duas seeds e a vizinhança real. Comandos e evidências em `docs/cidades-validacao.md`, seção Reteste do subúrbio.

## 31/12/2026 — proteger o acesso do sobrado e recusar paredões nas sete cidades

Relatório final do piloto em `claude/teste-suburbio` (`01c3322`). Em `dev3/cidades`, geração após vegetação do chunk, segunda subida do sobrado, folga vertical em seis pátios e sondas nas duas calçadas para confirmar encosta extrema. Dez folhas simuladas na escada reproduziram sete portas e um baú inacessíveis, depois zero. A única folha com coordenada publicada fica na varanda e sozinha não explica o bloqueio. Passaram 24 montagens do subúrbio, 54 das outras cidades, 654 registros e as exclusões. Ver `docs/cidades-validacao.md`. Falta repetir na nuvem, inclusive verificar os 15 pivôs restantes. O piloto gerou 16 contra 30 antigos. Grades e proteções preservadas para comparação, frequência ainda reprovada. Nenhum ajuste no medidor.

## 31/12/2026 — conferir o efeito das sete grades e o acesso pelo terreno

Em dev3/cidades, 54 montagens sintéticas das seis cidades passaram com e sem terreno residual. A estação B ganhou passagem seca na galeria. Reduzi o raio do mangue e ajustei as grades após calcular o efeito nos outros mods. Frequência projetada das sete em 99,34%, menor razão entre as 116 vizinhas em 95,98% e cenário de terceiros em 95,17%. Ver docs/cidades-validacao.md para custos, método, limites e teste na nuvem. Geração real, acesso em jogo, missões e desempenho pendentes.

## 31/12/2026 — ligar as palafitas do mangue por passarelas

Posto e escola conservam os baús no núcleo. Alojamento em patamar independente e passarelas baixas levam a pesca, lavanderia, viveiro, feira, ancoradouro e mirante. Seis casos sintéticos, com e sem terreno nas células não escritas, nove portas, dois baús e dois barris com tabela acessíveis em cada caso, zero escrita fora. Água nas imagens é ilustrativa. Falta confirmar fluidos e vegetação na nuvem.

## 31/12/2026 — dar patamares próprios à quadra, piscina e arquibancada

A praça ganhou bilheteria, vestiário de apoio, sucos, pódio e área de exercício. Seis montagens sintéticas com seis portas, dois baús e dois barris com tabela acessíveis, sem escrita fora. As peças passaram pela inspeção do catálogo da fase 19. Falta teste em mundo novo.

## 31/12/2026 — dividir o quartel, a torre e o heliponto

A garagem e o comando conservam a porta na mesma cota. Torre, heliponto, pátio de treino, socorro e viaturas se ligam pelas ruas. Catálogo F19 confere projeção por ficha. Nos seis casos sintéticos, todas as 11 portas, dois baús e um barril com tabela acessíveis, sem escrita fora. A substituição dos painéis segue fe2f80d. Pendente validação em jogo.

## 31/12/2026 — ligar as duas estações ao largo e às paradas

Vias e galerias subterrâneas contínuas, superfície recortada, banca, ponto de táxi, bicicletário, oficina ferroviária e café. A cabine do vagão afundado ganhou acesso seco pelo poço. Em 12 montagens sintéticas, 20 ou 41 portas, quatro ou cinco baús e cinco barris com tabela por caso acessíveis. Zero escrita fora. Conferir a água e o recobrimento dos túneis na nuvem.

## 31/12/2026 — separar a galeria comercial da feira e da doca

Shopping A ou cinegaleria B com livraria, padaria, feira, comida, entrega e floricultura. Abertos o acesso ao balcão e o corredor da tela. Em 12 montagens sintéticas, todas as 9–10 portas, 5–7 baús e seis barris com tabela por caso foram alcançados. Zero escrita fora. Pendentes os efeitos de geração real.

## 31/12/2026 — assentar o bairro do hospital em patamares

Base comum em bairro.py e cidades.py. Hospital com torre ou ala de triagem, estacionamento de ambulâncias, farmácia, clínica, tenda, jardim, apoio, capela e visitas ou bosque. O teste sintético de 12 montagens passou nos três relevos com 33 ou 43 portas e nove baús por ocorrência, sem escrita fora das caixas. A simulação de espaçamento compensa perdas acumuladas acima de 5%. As prévias estão fora do Git. Falta validar a geração e o percurso em mundo novo.

## 31/12/2026 — Primeiro bairro em avaliação visual

Em `dev3/cidade-suburbio`, sobre `6d82e8d`, só o subúrbio ganhou ruas e lotes. A avenida tem o pivô `ascension:centro`. As três histórias do prédio central mantêm pesos 3/2/2. Cada variante traz duas travessas, uma delas de comprimento sorteado, e 11 ou 13 lotes. As ruas seguem a altura de cada coluna. As casas entram pela cota de sua calçada, com arrimo independente e escadas laterais. O loot dos anexos é só de despensa. O restante das cidades aguarda aprovação.

`python tests/geracao/teste_suburbio.py` passou em 24 montagens sintéticas, cobrindo as 20 peças disponíveis. Em cada relevo, acesso da avenida a 645 portas, 107 baús e 26 barris com tabela em oito bairros. Sem escrita fora das caixas. As auditorias de cenários e de estruturas do subúrbio e a regressão de exclusões passaram. Custos, frequência estimada, limites e próximos testes em `docs/plano-cidades.md`. Pendentes a avaliação das duas prévias e a medição em jogo. O vão da galeria do field_lab em Y=4 fica para a divisão daquele prédio.


## 31/12/2026 — Paredes e validação dos acessos

Os três auditores e as 19 simulações de acesso passaram. O máximo externo aumentou em 332 de 814 comparações de 7b7886a com d86262d. A tabela A de c0c4fc6 tem 17 construções com parede de 20 ou mais. A mina agora usa escadas sem adaptação. As outras 16 são candidatas a patamares. [Resultados, limitações e comandos](../docs/acesso-retorno.md). Ainda sem teste real desta revisão.

## 31/12/2026 — Estantes, sótãos e carga dos veículos

tools/acessos_internos.py entra no passo de progressão ao preencher os barris. Há passarelas nas duas fábricas e escada para o escritório da B, degraus na biosfera e na estação, corredor de carga no rover e barris mais perto da cumeeira nas duas pousadas. No plano, todos os alvos das oito plantas alcançados, incluindo 132/132 na fábrica B. Conferidos os sete moldes alterados com as mesmas tags de loot e a repetição do passo de geração. O audit_scenarios passou nos seis NBT do manifesto relacionados. Falta testar no mundo.

## 31/12/2026 — Usina Terminador em Mercúrio

A chegada sul desce até a base do molde. O acesso de serviço a oeste sobe ao convés por duas escadas de mão. Cada rota isolada alcançou 11/11 no plano, com a outra bloqueada. Antes, bloquear o sul dava 0/11. Os seis recipientes têm rota também em percurso.uma com delta=True. O delta de Mercúrio pode trocar superfície fechada por lava e magma após a estrutura (ver tools/structures_p12/percurso.py, fontes_do_delta). Usei tijolo do Nether nas chegadas. O dano ao barril do observatório e o ponto exato do degrau no mundo real seguem sem confirmação. Repetir em (440, 104).

## 31/12/2026 — Lavra em pico

Após o teste real de d86262d (c0c4fc6, parte A), integradas as mudanças de 7b7886a e reaplicado o ar interno nos 34 conflitos. As três lavras têm escadas de mão por quatro lados, 42 blocos abaixo do piso, sem nivelar a montanha. Em spacing.json mudou apenas a cota do encaixe. Na simulação com queda de 16 e 40 no limite da peça, a variante C foi de 0/5 a 5/5. As três passam nos nove relevos usuais. O conferidor de geração avisa sobre área coberta na B. Rodar antes de distribuir loot aos barris, pois depois ele os trata como baús. Pendente repetir a seed 19001918 na nuvem, inclusive o trecho entre a montanha e o início da escada.

## 31/12/2026 — Construções sem chegada a pé (branch `terreno/acesso`)

O `beard_thin` nivela o terreno pela base do molde, não pelo piso, e abria um fosso. `tools/assentar.py` corta o aterro sob o piso em 42 construções, que passam a nascer com `start_height` 0; o poço de carga da siderúrgica ficou com um bloco. Frequência, loot e espaçamento iguais. Na simulação (`tools/previa_acesso.py`, numpy) todas as portas das 42 são alcançadas nos três relevos; sobram barris altos em algumas. Passam `audit_structures`, `audit_structure_progression --check-all` e `audit_scenarios`. Nada testado em servidor ou jogo.

[Tabela, prévias, peças que ficaram de fora e comando da nuvem](../docs/construcoes-acesso.md). `field_lab` (Dev Minecraft 2) e as cidades (Dev Minecraft 3) não foram tocados.

## 01/01/2027 — Fechamento da Fase 22 para a main local

- Integração sobre `88e33ff`, com Core 0.21.1-dev e a revisão de receitas da Fase 21. Perfil escolhido no M5 é G1 padrão com 8.704 MiB. A reserva de 20% fica optativa. Perfis gráficos e de JVM, compatibilidade cliente-servidor e otimização dos controladores industriais incorporados.
- A comparação de três execuções no dedicado encontrou 27.992 IDs idênticos e variação nos valores mesmo com o cálculo original do Replication. O patch de cópias de conjuntos ficou optativo para ensaios e a configuração integrada mantém o cálculo original. Antes de ampliar o ajuste, isolar a causa dessa variação. O kit consolidado está em `dist/fase22-main-testes.zip` na worktree da main.
- Compilação, testes de compatibilidade, instalação, 1.418 quests, oficina, 81 lotes industriais, transferência entre mods e keepalive simulado passaram. Os próximos alvos de perfil são alocações na geração de chunks, leitura de NBT e fluidos em uma rota reproduzível. Windows, shaders em GPU real e multiplayer autenticado continuam pendentes. [Relatório de integração](../docs/FASE_22.md#integração-e-pendências)

## 01/01/2027 — Ensaio prolongado de reserva do G1 no M5

- Concluído com o Core 0.21.1-dev no M5. Mesma sonda, heap de 2.048/8.704 MiB e 12 minutos em foco por configuração, alternando Farol e voo no mesmo mundo. As duas sessões encerraram normalmente. Os dados válidos estão em `dist/f22/long-g1-10b`, `dist/f22/long-g1-20b` e `dist/f22/qa-long/comparativo-g1-m5.json` na árvore original.
- A reserva de 20% registrou zero Full GCs, ante um no padrão. A maior pausa foi de 1.857 ms com a reserva de 20% e 4.094 ms no padrão. O total de pausas subiu de 18,93 para 44,40 s e o 1% low agregado no voo caiu de 10,17 para 4,55 FPS. O swap global mediano diferiu entre as sessões e o RSS apresentou mediana menor e pico maior. Manter o G1 padrão e a reserva de 20% como opção de diagnóstico. [Relatório do ensaio prolongado](../docs/FASE_22.md#ensaio-prolongado-do-g1-no-m5)

## 01/01/2027 — Fase 22 com Core 0.21.1-dev

- A branch local `fase22-integration` incorporou a correção `77b9120` de equipamentos e missão arcana. Compilação Java 21, teste dos mixins, 1.418 quests, 236 IDs legados e instalação do overlay passaram. O novo kit é `dist/fase22-testes-0.21.1-dev.zip` na worktree.
- A/B no M5 usa o mesmo Java, heap, configuração gráfica e cópia de mundo nas duas variantes de Core 0.21.1-dev. Evidências privadas em `dist/f22/focus-up`, `focus-f22`, `focus2-up` e `focus2-f22` da árvore original. O coletor registra RSS, footprint do kernel, page-ins, GC, heap e NMT. A referência inicial perdeu foco. Sua repetição e as duas rodadas F22 passaram nas cenas sem perda de foco.
- A referência em foco e a F22 padrão tiveram picos de RSS de 5.146 e 5.143 MiB, com footprint de 14.570 e 14.799 MiB. O Full GC durante o voo da F22 derrubou o 1% low para 2,23 FPS ante 6,36 da referência. No ensaio adicional, a reserva do G1 em 20% evitou Full GC e o voo registrou 7,03 FPS de 1% low. O gerador oferece a opção experimental. O limite de heap e o G1 padrão seguem como base.

## 01/01/2027 — Fase 22 com Core 0.21.0-dev

- Branch `fase22-integration` sobre `origin/main` 1511090, worktree em `dist/f22/integration` da árvore original. Lock, terreno e loot preservados. Sem promoção, publicação ou acesso à hospedagem. [Relatório e retomada](../docs/FASE_22.md).
- Dedicado M5 ARM64 em loopback sobre cópia V3, Java 21.0.13.1, NeoForge 21.1.269. A referência F21 e duas execuções do candidato confirmaram 1.418 quests, 76.295 receitas e encerramento normal. Os 81 lotes, automação, certificação de equipe, retomada de lote e persistência de veículo e item passaram com sonda separada. A primeira resposta de keepalive foi exercitada sem autenticação externa em canal incorporado. O histórico de pressão do Mac veta conclusões sobre a redução de RAM física.
- `origin/main` avançou para `77b9120` durante a validação. A composição temporária em `dist/f22/compat-77b9120` com Core 0.21.1-dev compilou e passou nos testes de compatibilidade, instalação e quests. Ainda não foi medida em jogo. Manter os deltas separados.
- Kit da worktree em `dist/fase22-testes.zip` com verificação SHA-256, três MRPACK, dedicado core, overlay, ferramentas e guias. Usar cópias novas e o JAR descrito no relatório. O lock permanece em 0.9.1 e o nome do JAR continua 0.21.0-dev.
- No M5, o JFR do dedicado estimou 67% menos bytes alocados na thread Replication. O RSS de pico aumentou. O cliente solo manteve 79.026 ingredientes e os erros anteriores de integração JEI de Garnished e UnderGarden. JEI em 41,84 s na referência e 87,54 / 38,78 s na F22 com pressão diferente. Evitar uma conclusão geral de ganho de FPS ou RAM.
- Evidências privadas na árvore original em `dist/f22/{antes,depois,reaberto}.{log,jfr}`, `mac-ref/`, `mac-b/` e `mac-c/`. O Replication reduziu as alocações estimadas na thread, mas o total de valores variou na reabertura. Próximas verificações são a equivalência dos valores por ID, duas contas autenticadas com viagem lunar e a matriz de GPU/Windows. O overlay continua optativo.

## Para a 0.9.2

- Feito (só auditores, sem jogo): `irons_spellbooks:pyromancer_tower` cede ao `industrial_bunker` (`TORRE` em `tools/f19/spacing.py`; raio 5 chunks, até 10,5% menos torres nos biomas do bunker).
- **Limitação conhecida:** uma colônia abandonada do MineColonies pode cruzar o campus do `field_lab` (visto em (-2776, -776): 2 baús trocados). A regra de ceder saiu por custo: o menor raio que garante não haver sobreposição é 8 chunks e tira 30% das colônias em planície e savana (limite do Líder: 10%). Não tentar de novo sem medir o alcance real das colônias.
- Aberto: (-792, -792), 3 baús das câmaras. **Não reproduzido** em simulação (relevo irregular, encosta, degrau de rocha e cota das câmaras deslocada de -10 a +10), então a geometria não mudou. Falta o `itest diag` ou as alturas do mundo nesse ponto.
- Aceito pelo Líder: (1064, -3432), contorno 7%. O talude para na borda das caixas das peças; suavizar pede peças maiores, o que muda alcance e espaçamento. Ficou.

## 31/12/2026 — Trava em "Saving worlds" e medidor da usina

Os 8 `placed_feature` do Regions Unexplored 0.6.3 sem o filtro `lithostitched:in_structure` entraram em `pack/kubejs/data/regions_unexplored/` (arquivos do Dev Mine; conferidos contra o JAR, só esse passo saiu). Tirar quando o mod corrigir (Lithostitched, issue 115). O medidor da usina passa a reprovar pelo dano visível (`blocos_visiveis_perdidos`, limite 100). `Medicao.java` não foi compilado aqui (sem JDK).

## 31/12/2026 — Barris do Alex's Caves com loot

`alexscaves:metal_barrel` e `rusty_barrel` têm inventário e não recebem tabela pelo nosso passo de loot: 60 abriam vazios (usina 22, `deep_mining_shaft` 22, `hydroelectric_dam` 16). O gerador usa `minecraft:barrel`, e o `apply_structure_progression.py` preenche (12 cheios por peça, o resto sucata). `audit_structure_progression.py` conta todo bloco terminado em `barrel`, menos os três tanques de fluido (`FLUID_BARRELS`). Não testado em jogo.

A `irons_spellbooks:pyromancer_tower` sobre o bunker em (-2536, -840) não mudou: a missão "Torres habitadas" pede para achar a torre, e o bunker (alcance 39) fica fora de `CEDEM_AS_GRANDES` (alcance 64 ou mais). O Líder aceitou a regra para a 0.9.2.

## 31/12/2026 — Cômodos sem broto e cubo da bilheteria

No Overworld o broto vem de `patch_sprouts_*` (9 biomas do BOP, na altura da superfície original), e não de `sprouts_undergrowth`, que só existe no bioma `undergrowth` do Nether. O filtro é o mesmo, então `cave_air` vale para os dois. `tools/apply_interior_air.py` grava como `cave_air` o ar com teto e paredes nas construções desses biomas (127 peças de 172); cômodo com piso de terra, pátio e área aberta ficam. O `apply_structure_progression.py` chama o passo no final. Corredor que continua na peça vizinha pode ficar de fora. Não testado em jogo.

Dos cubos das outras oito construções, só o da bilheteria de `shopping_arcade_b` era solto e virou `supplementaries:jar`. Os demais são velas de barco, boias, carroceria de vagão, tanque, mastro de sinal e resto de parede. A regeneração também redistribuiu 21 blocos de musgo e capim no telhado dessa peça.

## 31/12/2026 — Bunker sem cubo solto e sem broto

Os 21 cubos de cor sobre estantes, tábuas e toras saíram (`BUNKER_TOPOS`). O broto visto pelo Dev Mine é `biomesoplenty:sprout`, colocado depois da estrutura em qualquer `minecraft:air`. `sem_vegetacao` grava o interior como `cave_air`, que esse filtro não aceita. Falta confirmar em jogo.

## 31/12/2026 — Versão 0.9.1 e colisão da usina

Na branch `integracao/atualizacao-0.9.1`, a Nexus Tower e os fósseis de planície e de penhasco passam a ceder lugar às 11 construções grandes, a usina entre elas, e o teste de geração conta os blocos do molde perdidos dentro das peças e sorteia em uma thread, conferido em ordem inversa (trazido de `01c3322`). O lock, os pacotes, as pastas `dist/` e o nome do servidor passam a `0.9.1`. Órbita e Lua receberam o espaçamento de `d212de4` sem os conjuntos do Ad Astra (travavam em "Saving worlds"); falta o Dev Mine fechar um mundo com o conjunto integrado. Falta a nuvem repetir a seed 20261230 nas usinas A em (5656, 3112) e (−1992, 4440), somar pelo menos 10 usinas nas duas seeds e compilar o `Medicao.java`. Nada testado em jogo.
## 31/12/2026 — Mobília do laboratório de campo

No `field_lab`, 79 células de ar receberam mobília na galeria e no mezanino, no refeitório e nas câmaras de teste. Todas as bases dos móveis caem nos setores vazios da lista C1. Ficam livres dois trechos da entrada norte e a passarela. Nenhum baú novo. Porta, escadas, estufas, jigsaw, recipientes e tabelas originais preservados.

`python tests/geracao/teste_mobilia.py` projeta 3/116 setores ainda vazios (2,6%) no laboratório. O cálculo alcança 14 baús, 17 barris e a porta. Os dois percursos dispensam subir nos móveis. `python tools/audit_scenarios.py industrial_bunker field_lab` verifica os dois NBT e o manifesto. Falta conferir no cliente após a integração do loot de barris. As quatro prévias são cortes dos NBT em cores aproximadas, fora do repositório.

## 31/12/2026 — Mobília do bunker industrial

O bunker recebeu 351 blocos em células de ar, com rádio, dormitório, copa, banho, enfermaria, oficina, estoque e estufa de emergência. As quatro máquinas da bancada viraram as carcaças de `dev5/maquinas-progressao` (`fe2f80d`). Nenhum baú novo. Os 14 baús originais, a porta de ferro com dois botões, o jigsaw e as entidades de bloco foram preservados. Na integração, regenerar a peça e reaplicar o passo de progressão e loot do Dev 5 para incluir os barris.

`python tests/geracao/teste_mobilia.py industrial_bunker` projeta 11/181 setores sem mobília (6,1%) e alcança a porta, 14 baús e 48 barris a partir da entrada. A lista bruta de `devmine-c1-cenarios.json` tem 126 vazios, não os 111 do resumo. Os 11 restantes ficam na faixa do piso externo em Y=24–27. A conta usa o setor original de 6 × 4 × 6, sem recalcular a amostragem do jogo. `python tools/audit_scenarios.py industrial_bunker` confere o manifesto e as bancadas. Falta repetir no cliente.

## 31/12/2026 — Usina em patamares, aguardando a terceira rodada

Na branch `construcoes-tematicas`, a grade de 81 pontos de `663e67d` foi substituída por cinco sondas locais e o espaçamento retornou a 79/35. A usina A tem 23 peças e B tem 16. A simulação local de sete relevos por variante alcançou 21/21 recipientes com loot e 59/59 portas em cada par. A medição por posição separa a linha de base de 92 e 112 colunas do terreno novo. O teto segue em 20.

[Procedimento e limites](../docs/terreno-usina.md). Ainda falta compilar e executar o medidor na nuvem, confirmar pelo menos 10 inícios em duas seeds, seis buscas abaixo de cinco segundos e a regressão do aviário. Nenhum jogo, servidor, build ou CI nesta revisão local. Cauê aprovou o visual da A em 31/12 às 07h33. O relatório agora compara as duas métricas no mesmo mundo e sonda três casos da A e o maior corte da B fora da área de frequência. O sorteio do marcador marítimo confere, mas a razão da ausência do início não consta no log.

## 31/12/2026 — Filtro da usina e interseções com outros mods

**Branch `construcoes-tematicas`, validação offline.** Merge de `24fbbac` com o ajuste do medidor e o [relatório parcial](../docs/teste-geracao-resultado.md). A usina A/B agora verifica o fundo em 81 pontos. O espaçamento provisório de 46 chunks supõe retenção de um terço. A regra de distância ganhou 38 IDs de terceiros, inclusive os três covis e o cemitério do Ice and Fire. Nenhum NBT, missão ou mod alterado nesta revisão.

- [Método, estimativas e comando da nuvem](../docs/terreno-usina.md). Nas posições antigas de duas sementes, 15 → 0 pares com os grupos adicionados e 3.864 → 3.815 inícios de terceiros projetados. Ainda falta medir a frequência real, o custo e o aviário em (3224, 8).
- Passaram os três audits, 654 registros de espaçamento e o catálogo da fase 19 (218 fichas, 728 registros). O teste da nuvem passou a registrar cruzamentos de peças. A alteração Java aguarda compilação na nuvem. Estilo das demais construções e cidades aguardam aprovação.

## 31/12/2026 — Equipamento por sala nas ruínas

**Validado offline em `construcoes-tematicas` sobre `c135a3a`.** A estufa sul do campo de pesquisa tinha seis equipamentos soltos. O gerador passou a usar bancadas com coordenadas e orientação por peça. Das 43 famílias originais, 37 usavam a distribuição automática e seis já tinham autoria manual. Mudaram 136 NBT, o inventário e os textos de quatro capítulos. As 1.336 missões continuam no livro.

- [Tabela, seis cortes e instalação](../docs/cenarios-tematicos.md). `audit_scenarios.py` conferiu 164 arquivos ativos distintos. `compare_scenarios.py c135a3a` isolou as 1.969 posições alteradas e confirmou que casca, contêineres, portas, placas, jigsaws e distribuição ficaram intactos.
- `audit_structures.py` e `audit_progression.py` passaram com os índices locais. Sem cliente, servidor ou CI. Ainda falta validar a rotação, a desmontagem e a sincronização das pistas em multiplayer. Aplicação só para geração nova, sem migração de chunks.

## 31/12/2026 — Desempenho do cliente e shaders (branch `claude/otimizacao`)

**Estado: pronto para teste em Windows e Mac reais. Nada disso está na `main`.** Tudo foi medido em uma máquina de nuvem sem placa de vídeo; FPS não foi medido.

- **Diagnóstico:** três mods faziam contas repetidas na abertura e no JEI (Lightman's Currency, Farmer's Delight e Every Compat). Medições em [otimizacao-diagnostico.md](../docs/otimizacao-diagnostico.md).
- **Correção:** `kubejs/client_scripts/02_ascension_desempenho.js`, só no cliente. JEI de 80–91 s para 50–54 s; menu de 179–203 s para 160–174 s. Itens e receitas do JEI conferidos.
- **Ajustes por máquina:** pasta `ajustes/` no cliente, aplicada à mão.
- **Shaders:** MakeUp, Complementary Reimagined e Complementary Unbound em `core` e `visual`, desligados. Iris e Iris Flywheel Compat passaram a entrar no `core`. Os três compilaram no `visual` com OpenGL 4.1 simulado.
- **Contagens de JARs (cliente/servidor/índice):** `core` 372/339/374, `visual` 373/339/375, `fallback` 369/338/371, mais 3 pacotes de shader em `core` e `visual`. As contagens antigas nos registros abaixo ficam como história.
- **Servidor:** mesma lista de mods, configurações e scripts de `c135a3a`. O cliente novo entrou em um servidor montado daquele commit, sem mudança.
- **Não testado:** Windows, Mac, placa de vídeo, FPS, o servidor da equipe e a queda em "carregando terreno".

**Falta:** seguir o roteiro de [otimizacao-resultado.md](../docs/otimizacao-resultado.md) nas máquinas reais e decidir sobre as propostas.

## 31/12/2026 — JourneyMap no lugar do Xaero (branch `mapa-journeymap`)

**Estado: troca pronta nos arquivos; nenhum teste em jogo.** Pedido do Cauê. Saem Xaero's Minimap `26.6.0`, Xaero's World Map `1.47.0` e a XaeroLib embutida. Entra o JourneyMap `6.0.12` (Modrinth `lfHFW1mp` / `Gd0iKn8F`), só no cliente. Lock: 374 mods; `core` 369/337/371, `visual` 372/337/374, `fallback` 368/336/370.

- **Versão:** a 6.0.12 só tem correções sobre a 6.0.11. Entre elas: travamento ao sair de um mundo solo, mapa quebrado perto de jogador ou mob em equipe sem cor, e pontos perdidos. Saiu em 30/12, então tem pouco tempo de uso. A 6.0.11 fica como alternativa.
- **Licença:** todos os direitos reservados. O pack pode incluir o mod se o JAR for baixado do Modrinth ou do CurseForge na instalação. Não colocar o JAR dentro de ZIP distribuído (`overrides/mods`).
- **Entrada no servidor (lido no bytecode):**
  - Os canais de rede do Xaero e do JourneyMap são opcionais. A documentação do JourneyMap confirma que o servidor não precisa dele.
  - O Xaero registra 12 efeitos em `minecraft:mob_effect`, ligado por padrão. O NeoForge 21.1.269 sincroniza esse registro e desconecta o cliente que não tem algum item (`neoforge.network.registries.sync.server-with-unknown-keys`).
  - Por isso, **um cliente sem Xaero deve ser recusado por um servidor que tenha o Xaero na configuração padrão**. O contrário é aceito. Ordem: servidor primeiro, jogadores depois.
  - A configuração do servidor hospedado não foi vista.
- **Compatibilidade (metadados e classes):** Waystones, MineColonies e Create têm integração própria com o JourneyMap, e a 6.0.12 atende às versões mínimas pedidas por MineColonies e Create. O minimapa do FTB Chunks vem desligado por padrão; o mapa de claims continua no M.
- **Teclas:** vírgula, `Insert`, `Home` e `Ctrl+J` estavam livres no perfil completo. Só valem em instalação nova.
- **Missões:** `intro_corpse_security` e `p11u_13` mudaram só o texto; os IDs são os mesmos.
- **Pontos do Xaero:** o JourneyMap tem o botão **Import External** na lista de pontos. Ele lê a pasta `xaero`, que precisa continuar na instância.

**Falta:** abrir o cliente, conferir minimapa, teclas e importação de pontos; entrar em um servidor sem o Xaero; testar as duas saídas para servidor ainda com o Xaero ([SERVIDOR.md](../SERVIDOR.md#troca-do-xaero-pelo-journeymap)). A branch não foi para a `main`.

## 31/12/2026 — Hotfix de conexão com o Packet Fixer

**Estado: mod no pacote; o erro de 21 bits não voltou, mas a entrada no servidor ainda não foi confirmada.** O jogador cai em "carregando terreno". Um registro anterior desta página dava a entrada como confirmada; estava errado. Antes, sem o mod, o Cauê caiu duas vezes em duas tentativas ao entrar no servidor hospedado, na fase de configuração, com `CorruptedFrameException: length wider than 21-bit`. O Viana enviou o hotfix com o Packet Fixer `3.3.1` para o cliente.

- **Dedução, não confirmada:** o servidor parece já ter o mod, porque enviou um pacote maior que o limite normal do jogo. O fim do erro de 21 bits combina com isso, mas não prova. Falta conferir na pasta `mods` do servidor.
- **Mod:** Modrinth `c7m1mi73` / `2C41Q8WX`, MIT, sem dependências. O JAR do Viana é idêntico ao oficial (SHA-512). Entrou nos dois lados de `core`, `visual` e `fallback`. Lock: 375 mods; `core` 370/339/372, `visual` 373/339/375, `fallback` 369/338/371. O laboratório `cosmonautics` ficou como estava.
- **Configuração:** `pack/config/packetfixer.properties`, com o conteúdo do hotfix. `varInt21=4` aumenta o prefixo de tamanho de 3 para 4 bytes; os outros limites seguem o padrão do mod. O mod reescreve o arquivo ao abrir e acrescenta comentários.
- **Visto no Windows:** o cliente `core` com o hotfix carregou o Packet Fixer 3.3.1.
- **Queda no terreno (31/12, 2 de 2):** entrou às 01:18:16 e a conexão fechou às 01:18:51; entrou às 01:19:38 e fechou às 01:20:10. O jogador aparecia online, mas a tela não saiu de "carregando terreno". O JEI levou 56,8 s e 51,4 s, na mesma thread da tela.
- **Lido no bytecode:**
  - NeoForge 21.1.269: `ServerConnectionListener` fecha a conexão após `neoforge.readTimeout` segundos sem receber nada; o padrão é 30.
  - Packet Fixer 3.3.1: `timeout` troca o intervalo do keep-alive do servidor (15 s → `timeout`), o prazo do login (`timeout` × 20 ticks) e o limite de leitura do cliente (30 s → `timeout`).
  - O mod só lê `neoforge.readTimeout` (`System.getProperty` com valor padrão, resultado descartado). Não grava a propriedade, então o limite do servidor continua em 30 s, e um `-D` passado à JVM é respeitado.
  - O cliente responde ao keep-alive na thread de rede, mesmo com a tela presa.
- **Causa provável:** com `timeout=120`, o primeiro keep-alive sai depois dos 30 s, e o servidor derruba o cliente preso no JEI. As quedas em 32 a 35 s combinam com isso. A configuração em uso no servidor não foi vista.
- **Ajuste, ainda não testado:** `-Dneoforge.readTimeout=180` na JVM do servidor ou, sem acesso aos argumentos, `timeout=20` só no servidor. `timeout` continua 120 no pack: subir para 180 aumentaria o intervalo do keep-alive. Passos em [SERVIDOR.md](../SERVIDOR.md#queda-em-carregando-terreno).
- **Não testado:** entrada completa, sessão longa, voz entre jogadores e entrada dos outros amigos.

**Falta:** aplicar o ajuste no servidor e testar o que está em "Não testado"; conferir o mod e a configuração na pasta do servidor; gerar e entregar os ZIPs novos. O `.mrpack` leve do `core`, com o Packet Fixer, foi montado só localmente; a importação no Prism e no Modrinth App ainda não foi testada. Os pacotes de `1b142c3` não têm o Packet Fixer.

## 31/12/2026 — Pacotes de `1b142c3` e importação no CurseForge (Windows)

- O ZIP foi importado pelo aplicativo do CurseForge: 369 JARs, NeoForge 21.1.269 e arquivos do pack iguais ao commit. A conferência foi feita antes de abrir o jogo.
- **Ad Astranautics (projeto `1837667` do lock) está na categoria Bedrock do CurseForge.** O aplicativo recusa instalar por ID (`Installation of child project is not supported`) e desfaz o perfil inteiro. No ZIP do CurseForge, esse JAR precisa ir dentro de `overrides/mods`. O autor abriu o projeto `1874246` na categoria certa; em 31/12 a lista de arquivos dele aparecia vazia.
- O aplicativo lê `recommendedRam` do `manifest.json`: a memória já vem em 9216 MB.
- No pacote para host, só o `server-ip` do `server.properties` muda em relação ao commit: fica vazio.

## 30/12/2026 — Core real no Mac e correção do JEI

O perfil instalado com nome Core tinha os três opcionais do Visual. O teste isolado manteve os 369 JARs do Core (mais a sonda), o Java 21 ARM64, o heap de 8.704 MiB, as distâncias 6/5 e o mundo descartável do Farol e Doca. Desativou Distant Horizons, Iris e Iris Flywheel Compat, manteve as variantes do Every Compat e os itens na própria aba, sem copiá-los às abas dos mods de origem.

O Cataclysm Spellbooks 1.1.11 referencia o orbe de tecnomancia, mas o JAR não inclui sua definição para a bigorna arcana. O datapack comum registra `technomancy_power` com o atributo e o item confirmados no JAR. Usa a mesma operação e intensidade do orbe equivalente. O JEI indexou os mesmos 104.788 ingredientes; as 859 ocorrências do erro de registro não reapareceram. Nenhum mod ou receita do pacote foi removido por essa correção.

| Medição no Mac M5 16 GB | Referência instalada (Visual) | Core com correções |
|---|---:|---:|
| Até à entrada no mundo | ~280 s | 216 s |
| Carregamento do JEI | 121,4 s | 81,1 s |
| Memória física do processo após o JEI | 13,6 GiB | 13,3 GiB |
| Farol, média de FPS | 16,7 | 33,6 |
| Farol, p95 do quadro | 62,0 ms | 38,3 ms |
| Farol, p95 do tick local | 200,8 ms | 77,4 ms |

Uma rodada por configuração, janela focada, resolução 2120×1360 e posição igual no Farol. Core completou as duas cenas, salvou e saiu com código 0. A exploração não é comparável (trajetos diferentes) e ainda produziu picos ao gerar terreno. A partida local segue pesada: 22 coletas completas, pior pausa de 4,52 s, mesmo com menos JARs visuais. Não baixar o heap para poupar RAM sem testar. O servidor dedicado, preferencialmente noutra máquina, evita concentrar jogo e simulação no mesmo Mac; a economia ainda não foi medida.

No CurseForge local, as três extensões visuais foram desativadas de forma reversível, sem apagar os JARs. Aplicadas só a opção de abas e a correção do orbe; preservados os pools de variantes do Every Compat, demais preferências e saves pessoais. A lista de mods já aberta no launcher não foi regravada. O Visual continua opção nos pacotes novos. Backup com instruções em `dist/perf-mac/backup-core-dot-20261230-235527/`; logs em `dist/perf-mac/benchmark/core-dot/`.

`tests/release.py` passou para os três perfis principais e o laboratório, incluindo os checksums e a presença da correção nos pacotes cliente/servidor. Novos arquivos em `dist/perf-mac/export-dot/`, sem substituir a exportação anterior. Teste do cliente validou o servidor integrado, não conectou dois jogadores reais nem foi executado pela interface do CurseForge no perfil pessoal.

## 30/12/2026 — Medição do cliente em jogo no Mac

**As duas cenas foram executadas nas cópias isoladas.** A execução de referência registrou falha nativa depois das cenas, no encerramento. A candidata salvou o mundo e encerrou as tarefas do jogo no log, mas a sessão anterior não registrou o código de saída. A cópia de medição em `dist/perf-mac/benchmark/atual/` pulou a tela descartável de acessibilidade. Ela usa os 372 JARs e as configurações do perfil instalado, incluindo seus módulos do Every Compat. O mundo de referência é uma cópia do Farol e Doca, na semente 19001918. Nenhum save pessoal foi aberto.

A medição aguarda o término do JEI antes de registrar tempos de quadro parados no farol e durante exploração. O gravador da JVM registra pausas de coleta de lixo. A amostragem do macOS registra memória residente e, em pontos de controle, o tamanho físico do processo, que também considera memória comprimida.

A referência entrou no mundo em 280 s. O JEI adicionou 104.788 ingredientes e terminou aos 404 s. O macOS registrou 13,6 GiB de memória física do processo após o JEI. A primeira amostra no farol foi de 16,7 FPS, com p95 de 62,0 ms por quadro e p95 de 200,8 ms por tick. Uma captura da thread gráfica durante a espera após o JEI mostrou o Every Compat inserindo variantes nas abas criativas dos mods de origem, apesar de já existir uma aba dedicada. A candidata mantém os itens da aba dedicada e desativa as inserções nas abas de origem. Ela também simplifica os efeitos e a resolução dos LODs do Distant Horizons, mantendo raio 64, o mesmo heap e a mesma dimensão de janela.

A candidata reduziu a espera do JEI de 121,4 s para 86,9 s e o tamanho físico, medido logo após o JEI, de 13,6 para 13,3 GiB. A aba do Every Compat continuou mostrando 41.529 de seus 41.530 itens registrados. Em ambas as rodadas houve 24 coletas completas de heap, com a maior pausa perto de 4 s. Não usar a diferença de FPS como ganho confirmado: o foco da janela mudou no farol, e a exploração terminou em posições diferentes. O heap de 8.704 MiB ainda ficou perto de esgotar; reduzir o limite agora pode piorar as pausas.

## 30/12/2026 — Acesso aos baús e desempenho no Mac

**Correções locais e instalação de desempenho concluídas.** O conferidor trata `minecraft:azure_bluet` e outras flores vanilla sem colisão como passagem e usa um único trabalhador por padrão. Cercas e muros conservam a colisão de 1,5 bloco. A trilha para o baú (38,9,18) de Vênus B recebeu quatro blocos de tijolos do Nether. A clínica Santa Luzia (`city_mx_clinic_b`) recuperou um degrau interno. O posto do aviário (`genesis_aviary_dome_b`) recebeu o piso entre o patamar e a porta dupla, e a cama foi recuada. As correções dos moldes valem em geração nova. Tabelas de loot, posições dos baús e conjuntos de estruturas foram preservados.

O perfil instalado com nome Core contém os três JARs exclusivos do Visual. Estava com Distant Horizons em 256 chunks de LOD e geração distante ativa, shaders habilitados nas preferências do Iris, renderização e simulação em 12 e limite de 260 FPS. O limite de heap era 9.216 MiB. O pack exportado passa a iniciar em 6 chunks de renderização, 5 de simulação, 60 FPS com VSync e dois trabalhadores de malha do Sodium. O Visual continua com LOD 64 e geração distante desligada, agora com shaders desativados de partida. Os mods e registros de conteúdo são os mesmos.

O perfil pessoal recebeu os mesmos limites de vídeo, 8.704 MiB de heap máximo, indexação de texto de dicas do JEI desligada e servidor web do KubeJS desativado. Distant Horizons e Iris ficaram instalados. A geração distante e os shaders ficaram desligados. Também foi desativada a renderização dos objetos genéricos do DH, pois o log do Mac registrava uma exceção de OpenGL ao tentar desenhá-los. A pasta `dist/perf-mac/backup-curseforge-20261230-230435/` guarda as sete preferências anteriores. Nenhum mundo pessoal ou registro do Every Compat foi alterado.

**Validações**

- `tests/phase19/percurso_delta.py` passou em 34 de 34 casos. `percurso.py --delta` encontrou caminho para 12 de 12 baús sob o pior caso de lava e colunas. A rodada completa com a regra de cerca avaliou 762 baús em 123 estruturas. Ela apontou três reprovações novas na Terra, na clínica e no aviário. A revalidação dos dois moldes corrigidos e do farol passou para os 74 baús das três estruturas. A auditoria ainda aponta seis casos anteriores às mudanças, três na usina nuclear e três atrás de portas que exigem redstone em Gênese e no metrô.
- O dedicado com 338 JARs recriou, na semente 19001918, o laboratório B de Vênus em (-448,176), a Usina Terminador de Mercúrio e o Farol e Doca B. Os sete baús tinham a tabela correta e foram convertidos em Lootr. O auditor achou caminhos no terreno salvo até os sete. O Spark registrou 19,99 TPS e p95 de 12,9 ms nos últimos dez segundos após a geração. Na reabertura, um jogador simulado usou o clique normal e recebeu loot nos três baús visados. A primeira tentativa enviou o comando duas vezes e interferiu no jogador simulado. A repetição com um único comando confirmou mira livre e loot nos três.
- `tests/release.py` passou para os três perfis principais e o laboratório. Os pacotes novos estão em `dist/perf-mac/export/`, com SHA-256. O ZIP anterior foi preservado. O perfil pessoal recebeu as preferências de desempenho, e os três moldes corrigidos estão nos pacotes novos.
- O cliente gráfico Visual isolado inicializou com Java 21 ARM64 e 8.704 MiB de heap, mas ficou na tela de carregamento sem abrir a cópia do mundo. A medição de FPS e RAM em jogo fica pendente de partida real. Não extrapolar a medição de memória da abertura para gameplay. Cliente e servidor de teste foram encerrados.

Para a limpeza do SSD, guardar `dist/perf-mac/backup-curseforge-20261230-230435/`, `dist/perf-mac/export/`, os logs de validação na raiz de `dist/perf-mac/` e o mundo de evidência `dist/perf-mac/server/world-access/`. Preservar os saves pessoais no CurseForge. Os JARs fixados e caches de teste são reproduzíveis.

## 30/12/2026 — Entradas das orbitais e proteção contra lava na `main`

**Estado:** na `main` por pedido do Cauê (30/12, 22:47), antes do fim da validação. Os moldes são os do commit `286f921`, testado no servidor. **O cliente não foi aberto com esta versão.** O conferidor de caminhos (`percurso.py`) entrou com uma regra nova que ainda não rodou por inteiro.

**O que entrou:** porta e plataforma em quatro orbitais (`asteroid_mining_rig`, `deep_space_observatory`, `orbital_relay_satellite`, `orbital_shipyard_berth`), caminho até um baú no farol (`coastal_lighthouse_drydock_b`) e outro na galeria (`city_dt_gallery`), e tijolo do Nether no caminho dos baús em Vênus (`venus_atmospheric_lab_f19a/b`) e Mercúrio (`p19_space_mercury_crawler`, `mercury_solar_observatory_f19a/b`), porque a lava do bioma não o substitui. Construções já geradas não mudam.

### Passou no servidor

- **Orbitais:** a porta abre no clique, as luminárias acendem e o jogador simulado, sem gravidade, abriu os dois baús de cada uma.
- **Mundo da versão `a914611` (rodada em `c49a99d`):** abre sem peça ausente, e as construções pela metade terminaram de gerar. Os cinco moldes de Vênus e Mercúrio mudaram depois dessa rodada.
- **Vênus e Mercúrio, três lugares por modelo (`286f921`):** 29 de 30 baús com caminho, sem subir em cerca. Conta provisória sobre o mundo salvo, feita com uma regra de cerca diferente da que está no `percurso.py`.
- **Receitas (rodada em `c49a99d`):** as mesmas 30 falhas já conhecidas, nenhum erro citando o pack.
- **Atraso de tick ao gerar terreno, medido sozinho:** pior aviso 28,9 s. O limite que derruba o servidor é 60 s.

A última rodada (`286f921`) deu 148 checagens certas e 3 falhas: duas de baú do relay lido antes de o Lootr converter e uma do piloto no farol.

### Falta

1. **`percurso.py`:** rodar `tests/phase19/percurso_delta.py` inteiro, `--delta` e `--todas` com a regra de altura (cerca, sebe e muro 1,5; pulo medido por planeta) e listar os baús que passarem a reprovar, inclusive na Terra.
2. **Flor como piso:** o `percurso.py` trata `azure_bluet` como chão. Por isso o baú (7,12,19) do farol não foi aberto com física; o caminho passo a passo foi aceito pelo servidor.
3. **Servidor:** confirmar os caminhos de Vênus e da usina de Mercúrio que passavam por cima de cerca.
4. **Cliente:** aparência das bases e das entradas, animação das portas, FPS ao lado do cargueiro e na Lua.
5. ZIP importado pelo CurseForge, dois jogadores de verdade, outra semente e o perfil visual.
6. `tests/release.py` não foi repetido depois deste merge.

### Problemas conhecidos

- **Vênus b em (-448,176):** colunas do bioma fecham o corredor até o baú (38,9,18). Dá para quebrá-las.
- **Lava em outros cômodos:** a proteção cobre o caminho dos baús, não a base toda.
- **`p19_helios_collider` e `p19_sea_abyssal_ruins`:** pedra natural pode cobrir a passagem até um baú.
- **`deep_space_observatory`:** o ponto mais escuro do caminho tem luz 3.

**Pacote:** o ZIP entregue em 30/12 é do commit `a914611` e **não tem** estas mudanças. Falta gerar um novo.

## 30/12/2026 — Seis bases espaciais novas e portas na `main`: o que passou e o que falta

**Estado:** aprovado no servidor. **O cliente não foi aberto com esta versão.** Cauê decidiu fechar assim em 30/12, com as pendências registradas aqui.

**O que entrou:** desenho novo das bases da Lua, Vênus, Mercúrio, Glacio, Marte e órbita (13 modelos `*_f19*`), as cinco portas `metal_*` que abrem na mão, a escada do Sítio Zero e a porta do vestiário da siderúrgica. Os `.nbt` antigos continuam no pack, para mundos já criados não perderem peças.

### Passou no servidor

- **Rodada completa (139 checagens, 0 falha):** cópia de um mundo da versão anterior abre sem peça ausente, e as seis bases que estavam pela metade terminaram de gerar. Em mundo novo, os 13 modelos geram em 3,3 a 5,3 s cada, todos os baús viram Lootr, e nos 13 a porta abre com o clique e um baú dá loot.
- **Sítio Zero:** 63 passos de descida até o baú mais fundo e 63 de volta. **Siderúrgica:** entra e sai do vestiário.
- **Cargueiro:** 20 cofres do Create, contra 3.109 no primeiro desenho. O tick parado ao lado ficou longe do limite de 50 ms: antigo 8,4 e 10,1 ms, novo 9,3 e 12,8 ms. O ruído não permite dizer se o novo pesa mais.
- **Entrada das bases, em sobrevivência:** o chão em volta fica 2 blocos abaixo do piso na Lua, em Mercúrio e em Marte. O pulo medido com a gravidade do planeta vence esse degrau: 6,83 blocos na Lua, 3,39 em Mercúrio, 3,37 em Marte e em Glacio. O jogador simulado fez o caminho inteiro em 7 dos 11 modelos de solo.
- **Baús com caminho a pé:** 24 de 25 nas bases de solo.

### Falta testar

1. **Cliente com esta versão:** aparência das seis bases, animação das portas, FPS ao lado do cargueiro e na Lua, escada do Sítio Zero. O último cliente medido foi o da versão anterior (`bb4c325`).
2. **Lua, modelos a e c:** o jogador simulado venceu o degrau, mas não terminou o caminho. Parece falha do piloto do teste, que pula também em chão plano. Confirmar no jogo.
3. **Vênus, entrada a pé:** o jogador simulado não saiu do lugar, porque o caminho calculado começava dentro de uma coluna do bioma. Confirmar no jogo.
4. Importar o ZIP pelo CurseForge, dois jogadores de verdade (`docs/teste-duas-equipes.md`), outra semente e o perfil visual.

### Problemas conhecidos

- **Vênus:** as colunas (`ad_astra:infernal_spire_block`) e a lava do bioma nascem dentro da base e podem fechar o caminho até um baú. Dá para quebrar as colunas. Varia de um mundo para outro.
- **`percurso.py`:** os defeitos desta versão (chão nivelado, pulo de 1 bloco, "fern" no nome) foram tratados depois; ver a seção acima.
- **Decoração do bioma dentro das bases:** lava em Vênus e Mercúrio, neve e gelo em Glacio. Já acontecia nas bases antigas.
- **Picos de atraso:** até 20,5 s quando o teste gerava terreno e movia jogadores simulados. O limite que derruba o servidor é 60 s.

**Pacote:** o ZIP foi gerado do commit `a914611`. As mudanças da seção acima vieram depois e não estão nele.

## 30/12/2026 — Portas metálicas que abrem na mão (`portas-abrem`)

**Provado no servidor com jogadores simulados:** 47 de 47 checagens. **Falta ver no cliente real.**

**Causa.** O mcw-doors cria as cinco portas `metal_*` com o tipo de porta de ferro do jogo, que só abre com redstone. Em mais de 100 peças de construção da `main` há alguma porta desse tipo sem botão, alavanca ou placa por perto. O jogador só entrava quebrando.

**Correção.** `pack/kubejs/server_scripts/07_ascension_portas.js` abre e fecha com o clique. Nenhum `.nbt`, mod ou receita mudou, então vale também para mundos já criados.

- **Lista única:** `pack/kubejs/config/ascension_portas.json`, campo `abrem_na_mao`. O script e o conferidor de estruturas leem esse arquivo. Só entram IDs completos que o JAR mostra como trancados: `metal_door`, `metal_hospital_door`, `metal_reinforced_door`, `metal_warning_door` e `metal_windowed_door`.
- **Proteção:** o FTB Chunks cancela o clique antes, e o script não recebe clique cancelado.
- **Bloco na mão:** coloca o bloco e a porta não mexe. Nas portas de madeira é diferente: elas abrem. Agachado com item também segue o jogo normal.
- **Mesmo clique, duas ações:** o cliente não sabe que a porta abriu e ainda manda o uso do item e a outra mão. O script barra cada resto uma vez, em até dois ticks. Um segundo uso do item logo depois funciona.
- **Porta dupla:** uma folha por clique, porque o jogo faz assim nas de madeira e não há mod de porta dupla no pack.
- **Limite:** com um item em recarga na mão (pérola recém-usada, por exemplo), o KubeJS não avisa o script e a porta não abre naquele instante.

**Ficam trancadas, por decisão do Líder.** Pôr estes IDs na lista destrancaria também as portas que os jogadores construírem.

- `jurassicreborn:security_door`. Em `genesis_wing_bunker` ela não tem acionador e fecha o arsenal, com os baús `p12_genesis_armory` e `p12_genesis_fossil`. Dá para entrar quebrando, e os documentos de quest dos dois também saem em outros baús.
- `minecraft:iron_door`. Só a de `metro_station_ruin_b` não tem acionador, e há outro caminho para o outro lado.

**Fora da lista porque o código já deixa abrir na mão:** `createdeco:industrial_iron_door` e `railways:white_sliding_locometal_door`.

**Teste no servidor.** Cópia de um mundo que já existia, jogadores simulados, `max-tick-time=-1` só no servidor de teste.

| ID | Onde foi testada | Clique, duas metades e som | Redstone | Proteção |
|---|---|---|---|---|
| `metal_windowed_door` | mundo antigo: Overworld, Nether e Lua | passou | passou | passou |
| `metal_reinforced_door` | mundo antigo: Overworld | passou | passou | passou |
| `metal_door` | mundo antigo: Overworld | passou | passou | passou |
| `metal_warning_door` | mundo antigo: Overworld e Nether | passou | passou | passou |
| `metal_hospital_door` | `abandoned_hospital` gerado no teste, no mesmo mundo | passou | passou | passou |

- **Proteção:** outra equipe e não aliado barrados; dono, membro e aliado abrem; aliança desfeita barra de novo. Redstone e proteção foram testadas em portas colocadas pelo teste, não dentro das construções.
- **Itens:** bloco na mão e agachado com bloco colocam o bloco. Escudo, pérola, balde e bloco na outra mão não disparam junto.
- **Sinal constante:** o clique fecha a porta, como na de madeira, e o próximo sinal abre de novo.
- **`/reload`:** um clique continua abrindo uma vez.
- **Não testado:** cliente real (animação e bloco fantasma), dois jogadores de verdade e cada construção do pack uma a uma.
- **Observação à parte:** gerar terreno novo perto de (-3000, -3000) travou o servidor de teste por mais de 60 s em duas rodadas, e o limite padrão o derrubou. O teste forçava vários chunks de uma vez. A causa não foi investigada.

**Verificado sem abrir o jogo:** `tests/release.py`, `tests/phase19/audit.py`, `tests/phase19/check.py`, `tools/audit_structures.py` (4 partes) e `tools/audit_progression.py`, que pulou a conferência com o registro. O mod do teste, `tests/portas/src/Portas.java`, compila.

## 30/12/2026 — `integracao-final`: servidor e cliente

Junta `ajustes-cliente`, `poda-everycompat`, o servidor web do KubeJS desligado, o espaçamento das construções e o ícone do Smart Filter. O servidor rodou em `b57bd08` e o cliente em `8c0fcba`. Entre os dois só mudaram o ícone de uma quest, o gerador dela e este arquivo.

### Servidor

Rodada completa, semente 19001918: Done em 77,8 s, KubeJS sem erro, 1.336 quests, 123 de 123 `/locate`, TPS 20, saída normal e reabertura sem falha. O registro confirma a conta da poda: 56.124 blocos e 1.960.338 estados. Houve 3 falhas, todas do teste:

- **`/place` do `p19_aether_sky_observatory`.** A regra dele exige chão, igual na `main`, e os seis pontos tentados caíram no vazio. O `/locate` acha a construção.
- **Área dos quatro jogadores e Era I da Beta.** O jogador simulado só tem o inventário lido com a área ativa, e ela ainda não estava. A Beta concluiu a Era I segundos depois da checagem, e a reabertura mostra isso. `tests/duas_equipes/src/Equipes.java` agora força as três áreas. **A correção compila, mas ainda não rodou.**

Gerar as mesmas 13 áreas levou 498 s, contra 437 s na madrugada (+14%). É uma medição só, com o PC mais ocupado.

### Cliente

Uma medição só, sem cache do Every Compat, mundo novo, mesma semente e mesmo heap da madrugada (`-Xmx8704M`), visão de 4 chunks. A janela foi menor: 854×480, contra 1060×900. Fora do jogo, nenhum processo passou de 4% da CPU.

| Medida | Madrugada | Hoje |
|---|---|---|
| Até o menu (ModernFix) | 477 s | 319 s |
| Do menu ao mundo novo (ModernFix) | 327 s | 203 s |
| JEI pronto | 2 min | 1 min 16 s |
| Do JEI pronto até o jogador andar | cerca de 86 s | 32 s |
| Maior memória do processo | 13,8 GB | 12,9 GB |
| FPS parado no ponto de entrada | não medido | 59, no teto de 60 |

- **A espera mudou de lugar.** A tela para por 110 s ainda no carregamento, com o JEI e as abas criativas. Depois que o mundo aparece, a maior travada é de 1,9 s e o jogador anda em 1,3 s.
- **Primeira abertura do inventário:** 11,8 s parado, no modo criativo.
- **FPS sem limite não medido.** A sincronização vertical segurou em 60.
- **JEI:** `diamante` dá 141 itens, `@create` dá 5.195 e `C418`, que só existe na descrição dos discos, dá zero.
- **Menu** igual ao da madrugada e sem a barra do FancyMenu.
- **Livro:** 121 capítulos. A quest do Smart Filter mostra o ícone, abre e continua concluindo sozinha na entrada.
- **Poda:** nenhuma variante restante e 55 peças de amostra sem textura faltando.
- **Construções:** o `p19_nexus_archive_library` aparece inteiro. As fotos de `abandoned_nuclear_plant` e `p19_link_rural` saíram cortadas pela distância da câmera e **não valem como conferência**.
- **Folhas brancas.** Numa das duas fotos do Nexus as folhas aparecem brancas; na outra, do lado oposto, estão verdes. Causa não encontrada.

### Limites conhecidos

- **Construções nossas do Nether podem ceder a uma fortaleza que não vai nascer.** `tools/f19/spacing.py` não considera a exclusão de 10 chunks da fortaleza do YUNG. Elas ficam um pouco mais raras do que precisariam. Fica para depois.
- **Falta testar:** a correção das equipes, a segunda semente com terreno, as duas construções acima, reabrir o mundo no cliente, dois jogadores de verdade e a importação do ZIP no CurseForge.

## 30/12/2026 — Ícone da quest Um Filtro no Lugar de Dez

A quest opcional `1405AD068785265F` usa o próprio Smart Filter como ícone. O dado vem de `tools/questbook_data/group_05_06_space_world_magic.py`. A tarefa, o XP e os IDs continuam iguais.

- **Motivo.** A pilha `pilha-f19.txt`, linhas 107–124, liga o aviso de conclusão à reconstrução das abas criativas. Sem ícone explícito, o FTB Quests consulta os itens aceitos pelo filtro. Essa é a única tarefa de Smart Filter do livro. Os quatro jogadores simulados concluíram a quest na entrada.
- **Limite.** Um Smart Filter sem expressão aceita qualquer item. A conclusão automática já ocorria e foi preservada. O ícone evita a busca no aviso. Abrir a tarefa ou o JEI ainda pode montar as abas.
- **Verificado.** Ao gerar o livro, só o ícone mudou no SNBT. A auditoria de progressão passou com 1.336 quests e 10 eras. Falta medir a primeira entrada com equipe nova, a abertura da tarefa e o tempo total até o JEI responder.

## 30/12/2026 — Servidor web do KubeJS desligado

`pack/kubejs/config/web_server.json` traz `"enabled": false`. O KubeJS abre no cliente um servidor web local para quem edita o pack. Nesta versão ele aceita conexões em laço, sem pausa. Na abertura da madrugada, a thread dele usou 96% de um núcleo. É um defeito aberto do mod ([#1132](https://github.com/kube-mods/kubejs/issues/1132)).

- **Quem usa:** nenhum dos outros 368 mods do cliente `core` cita as classes desse servidor, e nenhum script, quest ou documento do pack usa o endereço dele.
- **Conferência:** `tests/release.py` exige a opção nos dois pacotes. `tools/pack.py verify` só confere se os arquivos de `kubejs/config` existem, porque o KubeJS os completa ao abrir.

## 30/12/2026 — Every Compat sem Chipped, Rechiseled, Handcrafted e Another Furniture

Decisão do Cauê, para o jogo abrir mais rápido e usar menos memória. O Every Compat cria peças desses quatro mods nas madeiras e folhas dos outros mods. Agora esses quatro módulos ficam desligados em `pack/config/everycomp-hazardous.toml`. Nenhum mod saiu, e as peças originais continuam.

| Módulo | Variantes que saem | Blocos originais que ficam |
|---|---|---|
| Chipped | 13.757 | 6.981 |
| Rechiseled | 10.434 | 4.047 |
| Handcrafted | 1.399 | 267 |
| Another Furniture | 646 | 174 |
| **Total** | **26.236** | |

- **Conta feita sobre o registro do servidor de 30/12 (04:06):** o pack deve passar de 82.360 para 56.124 blocos e de 3.390.698 para 1.960.338 estados (menos 42%). O servidor e o cliente abertos confirmaram os dois números.
- **Cliente e servidor:** a config fica em `pack/config`, então entra nos dois pacotes. Ela precisa ser igual dos dois lados. `tests/release.py` agora confere isso nos três perfis.
- **Citações:** nenhuma quest, script, receita, tag, tabela de loot, estrutura ou planta usa `everycomp:`. A busca leu também os 444 arquivos comprimidos do repositório, inclusive as peças da fase 19 e o trabalho em andamento do ajuste de espaçamento.
- **Mundo existente:** as variantes já colocadas ou guardadas somem. O aviso está no `README.md`, no `SERVIDOR.md` e no guia de migração (`docs/phase15-qa-release.md`).
- **Falta testar:** abrir um mundo antigo que tenha essas peças.

## 30/12/2026 — Construções afastadas umas das outras (`ajuste-espacamento`)

**Causa.** O jogo sorteia cada conjunto de estruturas numa grade própria, com sal próprio, sem olhar os outros. Não havia sal repetido. Uma `exclusion_zone` só aceita um conjunto e não sabe se o vizinho vai mesmo nascer naquele bioma, então usá-la aqui cortaria muito mais do que o necessário. Agravava o problema a peça inicial girar em torno do canto: a construção podia cair em qualquer um dos quatro lados do ponto sorteado.

**Correção**, em `tools/f19/spacing.py`, com o Lithostitched, que já estava no pack:

1. A peça inicial gira em torno de um encaixe central. Isso mudou 185 arquivos `.nbt`: em cada um, um único bloco virou encaixe e volta a ser o mesmo bloco ao nascer. Comparação dos 10.763.088 blocos com a `main`: nenhuma outra diferença.
2. A construção menor cede lugar à maior quando a maior nasce perto.
3. Quem cede ganha espaçamento menor, na medida do que perde, para a quantidade por área continuar igual. As fichas guardam o valor nominal; o final está em `pack/structures/spacing.json`.
4. Estruturas de outros mods que cruzavam as nossas também cedem. No Nether, as nossas cedem à fortaleza. As cavernas do Alex's Caves não cedem.

### Os 12 pares da medição anterior

Semente 19001918, os mesmos 58.271 chunks do Overworld. Nenhum deles existe mais.

| Construção | Outra | Chunks entre as duas | Tamanhos (blocos) |
|---|---|---|---|
| `genesis_island_complex` | `genesis_monorail_quarantine` | 7 | 195×195 e 51×63 |
| `abandoned_nuclear_plant` | `oil_refinery_complex` | 2 | 108×124 e 86×100 |
| `genesis_research_paddock` | `p19_link_rural` | 4 | 81×97 e 89×83 |
| `automotive_factory` | `residential_suburb` | 8 | 96×92 e 44×54 |
| `residential_suburb` | `field_lab` | 4 | 44×54 e 73×91 |
| `p19_sea_tanker_wreck` | `p19_sea_abyssal_lab` | 1 | 64×96 e 124×99 |
| `aeronautics_hangar` | `metro_station_ruin` | 3 | 43×73 e 64×40 |
| `p19_small_rail_halt` | `industrial_village` | 3 | 20×25 e 55×49 |
| `p19_sea_shipyard` | `p19_sea_marina` | 6 | 82×78 e 66×74 |
| `p19_helios_collider` | `genesis_digsite_lab` | 7 | 64×128 e 65×89 |
| `p19_sea_abyssal_lab` | `p19_sea_dome_settlement` | 1 | 124×99 e 148×133 |
| `p19_genesis_valley_reserve` | `p19_aether_rift_observatory` | 2 | 159×100 e 45×45 |

Todos têm a mesma causa: grades independentes. Nos que estavam a 4 chunks ou mais, pesou também o tamanho ou o giro pelo canto. A contagem de 12 olhava só pares entre nossas no Overworld. Com outros mods eram mais 45, e em órbita e na Lua mais 3.

### Resultado

Medição em servidor, antes e depois, no perfil do teste. "Área comum" são os 58.271 chunks do Overworld da rodada completa; "grade" é um quadrado de 1 milhão de chunks só com as nossas.

| Medida | Semente 19001918 | Semente 20261230 |
|---|---|---|
| Pares entre nossas, área comum | 12 → 0 | 8 → 0 |
| Pares entre nossas, grade do Overworld | 13 (em 90 mil chunks) → 7 (em 1 milhão) | 148 → 0 |
| Pares entre nossas, órbita, Lua e Marte (160 mil chunks cada) | sem comparação no mesmo tamanho → 0 | 92 → 0 |
| Pares de nossas com outros mods, área comum | 45 → 11 | 71 → 42 |
| Nossas, Overworld, mesma grade | 151 → 155 (90 mil chunks) | 1.692 → 1.697 (1 milhão) |
| De outros mods, área comum | 1.894 → 1.816 (−4%) | 2.315 → 2.100 (−9%) |
| Tempo para sortear a área comum | 223 → 218 s | 248 → 263 s |

- **Raridade das nossas.** Na semente 20261230, somando todas as áreas, 3.773 → 3.759. Na área comum da 19001918 caem de 171 para 95, mas esse 171 era alto porque a área foi escolhida em volta das construções antigas. A outra semente, sem esse viés, tem 89 → 93.
- **Outros mods.** Quase metade da queda na 20261230 é de `minecraft:nether_fossil` (225 → 121). Também cedem mais: `mineshaft_overgrown` (60 → 38 nas duas sementes), `ae2:meteorite` (61 → 38) e `nova_structures:bunker` (14 → 5).
- **Tempo.** A diferença fica dentro do ruído: −2% numa semente e +6% na outra, que rodou junto com os auditores. É o tempo do sorteio das estruturas, não o de gerar o terreno completo.

### O que sobrou

- **7 pares entre nossas** em 1.712, na grade da 19001918. Quatro ficam no mesmo ponto, perto de X −6330, Z −4650. Causa não encontrada.
- **Cavernas do Alex's Caves.** 17 dos 42 pares da 20261230 são com `alexscaves:dino_bowl`. Numa versão anterior ela também cedia, e um bioma inteiro perdeu as 22 cavernas, porque a caverna e a nossa cediam uma à outra. Agora as seis cavernas do mod ficam como na `main`, e as nossas podem nascer dentro delas. O ajuste que deveria fazer as nossas cederem ali não funcionou.
- **Os demais** (11 e 25) são com ruínas, minas e torres que raramente cruzam as nossas. Fazer todas cederem zera quase tudo (sobravam 4 na 20261230), mas tira 18% das estruturas dos outros mods.
- **Nether.** As nossas foram de 5 para 1, somando as duas sementes, em 9.332 chunks. A amostra é pequena demais para dizer se ficaram mais raras.
- **Sem medir.** A semente 777. A última mudança (cavernas sem ceder) não foi medida no servidor: os números acima juntam a medição final com as cavernas da medição de antes, já que o sorteio delas voltou a ser o da `main`. Falta também ver as construções no jogo e a rodada completa, que será feita na `integracao-final`.

### Como repetir

```
python tests/phase19/spacing.py medir --servidor <servidor de teste> --saida <pasta>
python tests/phase19/spacing.py comparar <pasta> [<pasta do antes>] --detalhes
```

Liga o servidor de teste em segundo plano, um por vez, com os dados deste repositório, e devolve tudo ao que era. Leva cerca de 9 minutos por semente e termina com erro se sobrar par com construção nossa, o que hoje ainda acontece. O sorteio usa o gerador do próprio jogo, sem criar terreno: na semente 19001918 ele repetiu os mesmos 12 e 45 pares do mundo gerado de verdade.

### Atenção ao atualizar um mundo

**Faça backup antes.** As posições das construções mudam. O que já foi gerado continua no lugar, mas áreas novas seguem o sorteio novo, `/locate` aponta para outros pontos, e na divisa entre área antiga e nova uma construção pode nascer perto de outra antiga. Mapas e coordenadas anotadas de lugares ainda não visitados deixam de valer.

`/place structure` também respeita a regra: perto de onde uma maior nasceria, responde que falhou.

## 30/12/2026 — Quedas do servidor pelo Watchdog: causa e correção

O servidor caiu quatro vezes com a fase 19 junta: 03:06:54, 03:23:46, 03:39:55 e 03:59:34. Todas aconteceram dentro de um `/forceload` do roteiro de teste.

**Causa.** O Steam 'n' Rails tem um conversor de dados para mundos antigos. Todo molde de estrutura sem a marca `Railways_DataVersion` é lido como versão 0 e convertido inteiro. Nenhum dos nossos tem essa marca. A primeira conversão de cada formato pode levar dezenas de segundos na thread que gera o terreno. Se o servidor precisa daquele chunk na hora, ele para junto, e o limite de 60 s encerra o jogo.

- Em 03:06, 03:39 e 03:59 essa thread estava em `StructureTemplateManager.readStructure` → `railways … updateWithAllFixers` → `DataFixerUpper.update`.
- Às 03:59 o lote era de só 9 chunks e um deles não ficou pronto em 55 s. Por isso, juntar comandos no roteiro piorava a queda, mas não era a causa.
- Às 03:23 a pilha era outra: água e lava se acomodando em chunks recém-gerados, no meio de um único comando de 225 chunks. O relatório não traz a posição do bloco. Não há sinal de peça com água aberta.

**Correção.** `pack/config/railways-common.toml` traz `disableDatafixer = true`, opção do próprio mod. Nenhum mod entrou ou saiu, e o `max-tick-time` continua em 60 s.

**Ressalva.** Segundo o mod, a opção não pode ser usada em mundo com monobogeys anteriores ao Create 0.5.1, porque eles seriam destruídos. Nenhum molde do pack nem dos outros mods usa os blocos antigos que o conversor corrige.

| Mesma semente e mesmas áreas | Antes | Depois |
|---|---|---|
| Área do Data Center (225 chunks em 36 lotes) | 82 s; queda em três rodadas | 51 s |
| Área do `p19_link_industrial` | queda depois de 55 s em um lote | 59 s para os 36 lotes |
| Maior atraso no trecho de forceload | mais de 60 s | 14 s |

No resto da rodada, os lotes de forceload chegaram a 33,8 s de atraso, na área do `p19_helios_collider`. É carga artificial: nenhum jogador pede chunks assim.

**Ritmo de jogador**, depois da correção: 75 s em terreno novo para cada velocidade.

| Velocidade | Maior travada | Tick médio | Chegou antes do chunk |
|---|---|---|---|
| Correndo, 5,6 blocos/s | 1,65 s, uma vez | 50 ms | 12 de 27 |
| Veículo, 14 blocos/s | 0,16 s | 50 ms | 34 de 66 |
| Elytra, 30 blocos/s | 0,54 s, uma vez | 50 ms | 140 de 141 |

O servidor não trava, mas a geração não acompanha quem voa: o jogador vê o terreno aparecer atrasado. O teste roda em prioridade baixa, então um servidor dedicado deve ir melhor. Isso não foi medido.

**`tests/phase19/save.py`, linha 44.** O erro era do teste, não do save. Ele lê o `p19_link_rural` do mundo, e as rodadas interrompidas pararam antes de gerar essa construção. O chunk existia só pela metade.

## 30/12/2026 — Servidor dedicado com a fase 19 completa

74 construções naturais, 80 plantas e 64 peças. Mundo novo, semente 19001918, perfil `core`, heap de 6 GB.

| Rodada | Commit | Conteúdo | Resultado |
|---|---|---|---|
| `20261230-040630` | `774768c` | Completa: boot, receitas, EMC, loot, Lua, ritmo de jogador, estruturas, TPS, parar e reabrir, auditores | 0 falhas |
| `20261230-050155` | `b4f6bdd` | Só o que mudou depois: Aether e End | 0 falhas |

| Verificação | Resultado |
|---|---|
| `/locate` | 123 de 123 estruturas do pack |
| `/place` | 47 de 47 amostras, sem encaixe sobrando |
| Geração natural | 9 construções na completa e 12 nas ilhas |
| TPS parado | 20, com 6,0 ms por tick |
| Memória | pico de 7,8 GB |
| Parar e reabrir | saída normal nas duas vezes, nenhum relatório de crash |
| `tests/phase19` | `audit`, `check` e `save` aprovados |

### Corrigido: Aether e End

Entre as ilhas, a altura do terreno mede 0. O `p19_aether_sky_observatory` colocado no vazio nasceu no fundo do mundo, cortado e sem os baús. No Aether, 63% das colunas geradas na amostra eram vazio. O mesmo valia para `p19_end_containment` e `p19_end_outpost`.

As três agora exigem terra no centro e nos quatro lados (`lithostitched/worldgen_modifier`, gerado por `tools/f19/catalog.py`). O Lithostitched já estava no pack. Depois da mudança, 12 de 12 nasceram em terra firme, com os baús.

### Decidido: construções que se sobrepõem

Eram 12 pares em 178 construções nossas. Corrigido em "Construções afastadas umas das outras", no alto deste arquivo.

## 30/12/2026 — Cliente com a fase 19 completa

Mesmo commit do servidor (`b4f6bdd`), perfil `core`, heap de 8,5 GB (`-Xmx8704M`), mundo novo criativo com a semente 19001918. Prints 30 a 40 em `project-ascension-teste/registros/cliente/prints/`.

| Verificação | Resultado |
|---|---|
| Abrir | 7,5 min até o menu, sem crash; KubeJS com 0 erros |
| Terra: `p19_city_sports_ground` | Visto de perto, assentado no terreno e sem corte |
| Mar: `p19_sea_abyssal_ruins` | Visto de perto, no fundo do mar e sem corte |
| Espaço: `p19_space_lunar_heritage` | Visto de perto na Lua, sem corte. Em encosta, a borda da base fica exposta |
| Aether: `p19_aether_sky_observatory` | Em terra firme, na ilha, depois da correção acima |
| Planta `p19_home_lake` | Aceita na mesa do Create, com holograma no mundo |
| Pendurar um quadro | Funciona |
| Livro de quests | Abre com textos, linhas e ícones certos; o índice mostra os títulos com `&` |
| Salvar, fechar e reabrir | Aprovado, com o jogo fechado por inteiro. O quadro, o inventário, o mapa e o complexo esportivo voltaram iguais. Reabrir levou 8 min até o menu, mais 5 min até o mundo responder |
| Memória | 13,8 GB usados pelo jogo e entre 2,7 e 4,3 GB livres no PC. O heap passou de 8 dos 8,5 GB |

**Travadas vistas:**

- **49 s** em um teleporte para terreno novo e distante, com o spawn ainda carregando. É geração comum, não o conversor do Steam 'n' Rails. No jogo local não derruba nada, mas em um servidor dedicado ficaria perto do limite de 60 s. Os teleportes seguintes levaram até 8 s.
- **Cerca de 90 s** logo depois de entrar no mundo pela primeira vez, quando o FTB Quests monta as abas criativas. Repete, mais curta, ao reabrir. O JEI leva outros 2 min.

**Falta testar no cliente:** multijogador com duas equipes, perfil `visual`, 70 das 74 construções naturais de perto, as outras 79 plantas na mesa e a montagem com o Schematicannon.

## 30/12/2026 — Ajustes do cliente: JEI e FancyMenu

Dois arquivos novos em `pack/client-overrides/common/config/`, nos perfis `core`, `visual` e `fallback`. Nenhum mod mudou.

| Arquivo | O que faz |
|---|---|
| `jei/client/default/jei-client.ini` | `tooltipSearchMode = DISABLED`. A busca por nome, `@mod` e `#tag` continua. Só o texto das dicas deixa de ser procurado |
| `fancymenu/options.txt` | Modo modpack ligado, barra de edição e aviso de boas-vindas desligados. No modo modpack, Ctrl+Alt+C também não abre a barra |

- **JEI, tempo já medido no cliente em 30/12:** 4,3 min com o texto das dicas e 2,5 min sem. O filtro caiu de 77 s para 4 s. As duas aberturas seguintes, também sem o texto, levaram 2,0 e 1,8 min.
- **FancyMenu:** o pack não tem layout próprio, então o menu é o mesmo de antes. Para editar o menu, troque `modpack_mode` para `false` na instância.
- **Conferido sem abrir o jogo:** o leitor de config do próprio FancyMenu lê e preserva os três valores, e os dois arquivos entram só no pacote do cliente.
- **Falta ver no jogo:** menu sem a barra e busca por nome no JEI, na verificação única do cliente.

## 30/12/2026 — Duas equipes no servidor, com jogadores simulados

**Não é teste multijogador real.** São quatro jogadores criados dentro do servidor descartável, pelo mecanismo de GameTest do NeoForge, sem cliente, conta ou login. O que depende de duas pessoas está em `docs/teste-duas-equipes.md`. O código fica em `tests/duas_equipes/` e nunca entra no pack.

Rodada `equipes-20261230-083728` (servidor aberto, fechado e reaberto; saída normal nas duas vezes):

| Item | Resultado |
|---|---|
| Equipes | Duas equipes de dois. Sem convite ninguém entra |
| Quests | A Alfa conclui a Era I inteira com a picareta de um só membro. A Beta fica em 0% |
| Era II | Liberada só para a equipe que concluiu |
| Recompensa de equipe | Entregue uma vez, marcada para os dois membros e sem efeito na outra equipe |
| Recompensa individual | Cada membro resgata a sua, uma vez só, também depois de reabrir e de sair da equipe |
| Claims | Quem é de fora não quebra, não coloca, não abre baú, não despeja lava, não toma nem desfaz o claim. Colega e aliado conseguem. Quem sai da equipe perde o acesso |
| Limites | 150 chunks protegidos por equipe e 12 ativos. Uma equipe não gasta o limite da outra |

Rodada `20261230-111255`, na `integracao-final`, em `project-ascension-otimizacao/teste/registros/`. As 11 checagens depois de reabrir passaram; antes de reabrir, 45 de 47:

| Item | Resultado |
|---|---|
| Conjunto Mecânico | Liberado na Alfa e bloqueado na Beta, pela regra do Chapters. Fabricar na bancada não foi testado |
| Membro desconectado | A equipe avança sem ele. Ao voltar, ele já está na Era III |
| Lootr | Em baú natural do pack, cada jogador tem os seus itens, até dentro da mesma equipe. O vazio e o cheio continuam depois de reabrir |
| Quem sai da equipe | Mantém as eras, mas as quests feitas pela equipe não vão junto |

**As duas falhas são de tempo do teste.** A área da Beta ainda não estava ativa no servidor lento, e o jogador só tem o inventário lido em área ativa. A leitura foi às 11:49:59, e o mundo salvo mostra a Beta concluindo a Era I às 11:50:13, na mesma sessão. Depois de reabrir, ela estava na Era II e não na III. Essa checagem nunca passou no momento da leitura; a prova é o dado salvo.

As falhas da primeira rodada no Conjunto Mecânico, na Era III e no Lootr eram erro do teste, já corrigido.

## 30/12/2026 — Primeiro teste no jogo: cliente

Launcher oficial, instância isolada `Project Ascension Teste`, perfil `core` (369 mods), janela de 1040×900, mundo novo local. O heap foi de 9 GB na 1ª abertura, 7 GB na 2ª e 8,5 GB (`-Xmx8704M`) na 3ª e na 4ª, segundo o log do launcher. Prints e logs em `project-ascension-teste/registros/cliente/`.

| Verificação | Resultado |
|---|---|
| Abrir, salvar, fechar e reabrir | Aprovado, sem crash. A primeira carga leva 12 min porque o Every Compat gera 326 MB de cache; as seguintes, 7,5 a 9,5 min |
| KubeJS | 0 erros nos três tipos de script |
| Livro de quests | Seis capítulos abertos, linhas certas e nenhum ícone sobreposto. O índice tinha um erro, corrigido abaixo |
| Receitas da fase 18 no JEI | 7 de 7, ao lado das originais |
| Trava de era | O Steel Engine é recusado na Era I e colocado depois da Era VI |
| Documentos | O livro ABYSS-03 abre e vira as páginas; o terminal `legado` lista o arquivo e abre o GEN-012 com acentos |
| Estrutura e placas | Hangar de aviação e placa conferidos de perto |
| Schematic | O terminal do aeroporto passa pela mesa do Create e mostra o holograma |
| EMC | A dica aparece ao olhar para a pedra (EMC: 1) |

### Corrigido

- **Títulos quebrados no livro.** O FTB Quests lê `&` como código de cor e mostrava "Invalid formatting!" em 121 textos, com mais da metade do índice ilegível. O gerador agora escapa o `&`. IDs e textos não mudaram, e o conserto foi visto no jogo.

### Conclusões pendentes da rodada do servidor

- **EMC:** está certo no pack. O ProjectE só monta o mapa quando um jogador entra ou depois de `/reload`. Os valores vazios vinham do roteiro, que exportava antes disso. Com jogador, o log mostra `Registered 42 EMC values`.
- **Três receitas com saída "ar":** não há defeito. `p14_refine_diesel_to_fuel` e `p14_refine_gasoline_to_fuel` produzem fluido, e `p18_hdpe_from_ethylene` usa a máquina do Mekanism, que não informa o resultado do jeito comum. O JEI mostra a pastilha de PEAD e o combustível na saída.

### Sessões encerradas antes do fim

- **01:13 a 01:27:** o vigia do teste fechou o jogo com menos de 1,5 GB livre. Um clique no aviso do FancyMenu abriu o Brave às 01:27:19, que passou a usar cerca de 4 GB. O Brave foi fechado pela janela às 02:38.
- **Sessão com 7 GB:** o jogo precisou de 7,08 GB e passou a travar por até 22 s. O README está certo em pedir 9 GB.
- **02:14 a 02:25:** o vigia fechou o jogo de novo, porque a validação da fase 19 rodava ao mesmo tempo. Não foi crash do pack.

### Recomendações, ainda sem mudança no pack

- **JEI:** ele congela a tela por 4,3 min ao entrar no mundo. Sem a busca por dica (`tooltipSearchMode = DISABLED`), caiu para 2,5 min, e o filtro foi de 77 s para 4 s. Perde-se só a busca pelo texto da dica.
- **FancyMenu:** mostra a barra de edição e o aviso de boas-vindas ao jogador. `show_customization_overlay = false` resolve.

### Erros dos mods, não do pack

- 859 receitas do Iron's Spells não aparecem no JEI, todas ligadas ao `cataclysm_spellbooks` obsoleto.
- A refinaria do Ad Astra aparece no JEI pela máquina, mas não pela busca do fluido.
- A mensagem da trava de era sai em inglês: "You cannot use this item yet".

### Falta testar no cliente

- Multijogador, com duas equipes.
- Pendurar um quadro: testado depois, funciona (seção da fase 19). O Jurassic Reborn cita sete quadros que não existem, e o jogo descartava a lista inteira. O pack agora tira esses nomes.
- Perfil `visual`.

## 30/12/2026 — Primeiro teste no jogo: servidor dedicado

Servidor descartável no Windows, perfil `core` (338 mods), NeoForge 21.1.269, heap de 6 GB, mundo novo e só em `127.0.0.1`.

| Verificação | Resultado |
|---|---|
| Abrir, parar e reabrir | Aprovado: 95 s com mundo novo, 46 s ao reabrir, saída limpa |
| KubeJS | 0 erros. 70 receitas novas, 17 removidas, 14 alteradas, 0 falhas |
| Receitas do pack | 81 de 81 carregadas |
| Livro de quests | 121 capítulos, 1.336 quests e 7 tabelas carregadas |
| Loot | 218 de 218 tabelas geram itens; documentos em 10 de 10 tabelas |
| Programas Lua | 23 de 23 conferências em um computador real do CC: Tweaked |
| Estruturas | 54 de 54 localizadas e 11 de 11 colocadas; placas, estandartes e loot presentes, nenhum bloco de encaixe sobrando |
| Desempenho parado | 20 TPS, cerca de 6,7 ms por tick, pico de 7,7 GB de RAM |
| `tests/phase19` (`audit`, `check` e `save`) | Aprovados com o registro real deste servidor |
| `audit_progression.py` e `audit_structures.py` | Aprovados com o mesmo registro |

O registro em `dist/p19/` agora sai deste pacote e não depende mais do Mac do Viana.

### Corrigido

- **O servidor caía logo após abrir.** O Every Compat repetia os itens em todas as abas criativas e o CC: Tweaked montava essas abas em um único tick, acima do limite de 60 s. `pack/config/everycomp-common.toml` desliga a repetição (`no_mod_creative_tab = true`). Os blocos continuam na aba do próprio Every Compat. A espera caiu de 91 s para 49 s; um PC mais lento ainda pode passar do limite.
- **Ícone inválido** na quest da Hephaestus Forge: agora usa `hephaestus_forge_tier_1`.

### Erros dos mods, não do pack

- 30 receitas de integração obsoleta, as mesmas da tabela da seção seguinte.
- 291 tabelas de loot de mods citam itens não registrados. Nenhuma é nossa.
- O Jurassic Reborn lista 7 quadros que não existem. Por isso o jogo descarta a lista de quadros que podem ser pendurados.
- Avisos de `mastic_resin` do Garnished: as receitas carregam mesmo assim.

## 30/12/2026 — Integração da fase 18 com a base da fase 19

Branch `fase19-integracao`: `fase-18` (`5dfe64c`) mais a `main` (`18a4fb5`), por merge. A `main` não foi alterada. O jogo não foi aberto.

### Conflitos

- **Dez tags de bioma:** união dos dois lados, sem repetição. Conferidas as 54 tags: nenhum bioma se perdeu. Bioma de mod externo entra como opcional (`"required": false`), como na fase 18.
- **`audit_structures.py`:** mantém a divisão por partes, a leitura dos JARs e o registro do servidor em `dist/p19`, quando existir. O limite máximo de estruturas e plantas saiu.
- **`block_states.py`:** aceita os caminhos de JAR das duas máquinas.
- **`generate_structures.py`:** gera a lista de plantas e depois aplica os habitats da fase 19. As estruturas foram geradas de novo na base unida.
- **Windows:** as ferramentas da fase 19 agora leem e gravam UTF-8 e usam `/` nos caminhos do catálogo.

### Achados do PROJECT_AUDIT.md

| Achado | Situação |
|---|---|
| Ícone `jurassicreborn:cultivator_bottom` | Resolvido na revisão das quests; o livro usa `cultivator_white` |
| Nove seletores `@p` | Todos são `@s`. Falta testar com duas equipes |
| 26 receitas de `cataclysm_spellbooks` | Integração obsoleta: citam itens que a versão 1.1.11 não registra. A lista foi reproduzida pelas classes do JAR |
| `avaritia:botania_creative_pool` e `avaritia:botania_mana_tablet` | Integração obsoleta: usam nomes que o Botania Revived não tem. A primeira é item criativo e deve continuar desligada |
| `farmersdelight:integration/silentgear/cutting/netherwood` | Integração opcional: só tira a casca de um tronco do Silent Gear. A causa exata não foi confirmada |
| `jurassicreborn:bug_crate` | O item não é registrado. Uma quest nova da fase 18 pedia essa caixa; agora pede a Insectivore Food Crate, com o mesmo ID |
| Avisos de `mastic_resin` do Garnished | Não revisados: precisam do log do servidor |

Nenhuma das 30 receitas é necessária. O único resultado pedido no pack é o Mana Tablet, em uma quest de magia, e o próprio Botania tem duas receitas para ele. Os auditores agora recusam os itens não registrados (`UNREGISTERED` em `tools/registry_index.py`).

### Validação

| Verificação | Resultado |
|---|---|
| `audit_progression.py` | Aprovada: 121 capítulos, 1.336 quests, 0 erros |
| `audit_structures.py` (4 partes) | Aprovada: 0 erros |
| `pack.py check` | 4 perfis válidos |
| `tests/release.py` | Aprovado |
| `tests/phase19/check.py` | Aprovado com registro montado a partir dos JARs: 5 regiões, 14 peças, 3 plantas, vias e kits |
| `tests/phase19/audit.py` | Aprovado em itens, biomas e distribuição. Fluidos e receitas em execução: não verificados |
| `tests/phase19/save.py` | Não executado: precisa de um mundo salvo |
| Visualizador | Gerado com 251 construções |

O registro real do servidor (`dist/p19/*.json`) está só no Mac do Viana. Os dois testes acima devem ser repetidos com um registro novo do pacote unido.

**Próximo passo:** abrir servidor e cliente com esta branch, exportar o registro com `tests/phase19/registry.js` e repetir os testes. Depois, receber as construções de `fase19-structures`.

## 29/12/2026 — Fase 18 · Petroquímica, ciência, narrativa e revisão das quests · 0.9.0

**Concluída na parte estática e publicada na branch `fase-18`.** O jogo não foi aberto nesta fase. Base: `0b51650`. Especificação: [FASE_18.md](FASE_18.md). Estado de cada parte e roteiro de testes: [docs/phase18-petroleum-science-legacy.md](../docs/phase18-petroleum-science-legacy.md).

**Números finais:** 121 capítulos, 1.336 quests, 2.201 tarefas, 1.192 opcionais e 202 só com confirmação manual, em 15 grupos. Nenhum ID da Fase 17 foi perdido.

### 18.0 — Auditoria

- **Ponto de partida:** 78 capítulos, 702 quests, 1.101 tarefas, 558 opcionais, 152 manuais, 14 links, 9 grupos, 49 estruturas, 174 templates, 48 schematics e 204 tabelas de loot. IDs guardados em `tools/baseline/quests_p17.json`.
- **Problemas e correções:** [QUEST_AUDIT.md](QUEST_AUDIT.md). Cobertura por mod, capítulo e era: [docs/phase18-quest-coverage.md](../docs/phase18-quest-coverage.md), gerada por `tools/quest_report.py`.
- **Conferência contra os JARs:** `tools/registry_index.py` lê itens, estruturas, dimensões, biomas, criaturas e avanços dos 374 mods do lock. Sem os JARs em `dist/`, os auditores escrevem `SKIPPED (not verified)`.
- **Auditores:** `audit_progression.py` cobre os scripts `03_*` a `09_*`, compara os IDs com a Fase 17 e avisa quando uma linha passa por cima de outra quest. `audit_structures.py` aceita `--shard n/4`.
- **Geradores:** saída sempre com LF. `generate_structures.py --only id1,id2` refaz só o que foi citado.

### Decisões do Cauê (29/12)

| Item | Era |
|---|---|
| `ad_astranautics:steel_engine` | VI |
| `rocketnautics:rocket_thruster`, `booster_thruster` e `rcs_thruster` | VI |
| `rocketnautics:vector_thruster` | VII |
| `cosmowarp:warp_drive` | VIII |
| `cosmowarp:hyper_drive` | IX |

- **Como funciona:** o bloqueio está em `eras.json`. As receitas nativas continuam.
- **Mundos existentes:** bloco colocado fica no lugar. Fabricar, usar e colocar espera a era. Mechanical Crafters podem montar o item antes, mas ele não pode ser colocado.
- **Resultado da auditoria:** aprovada, sem trava circular. Nenhum desses itens é exigido pela missão que libera a própria era.
- **Servidor:** `allow-flight=true` em `server.properties`, com whitelist mantida. Explicação em `SERVIDOR.md`.

### 18.1 — Petróleo (concluída)

- **Quests:** 58 em 3 capítulos (`tools/questbook_data/p18_petroleum.py`). O capítulo antigo de petróleo e energia foi separado em ramos.
- **Receitas:** `05_ascension_phase18_petroleum.js`, com 7 tags que ligam combustíveis e 2 rotas novas (HDPE e borracha). Tabelas e contas em `PETROCHEMISTRY.md`.
- **Construções:** 8 schematics em `tools/structures_p12/schematics_p18.py` e kit de TFMG e Diesel Generators na refinaria e na plataforma (`loot_p18.py`, `tech_integration.py`).
- **Decisão:** nenhuma geração nova de óleo no mar, porque três mods já criam reservas lá. Nenhuma era depende de petróleo.
- **Pendente no jogo:** produção da torre, fluido em veículo montado e montagem dos schematics.

### 18.2 — Ciência (concluída)

- **Quests:** 65 em 4 capítulos (`p18_science.py`). Guia em `RESEARCH.md`.
- **Receitas:** 5 alternativas em `06_ascension_phase18_research.js`.
- **Lua:** 8 programas em `pack/kubejs/data/computercraft/lua/rom/programs/ascension`, mais `autorun`, `help` e módulo comum. O benefício é igual para todos, sem moeda de pesquisa nem temporizador.
- **Pendente no jogo:** conferir se o CC: Tweaked carrega os programas pelo datapack do KubeJS.

### 18.3 — Fundação narrativa (concluída)

- `LORE.md` guarda cronologia, organizações, verdade central e regras de escrita, com spoilers. `NARRATIVE.md` tem o mapa de pistas, sem spoilers.
- **Decisão:** toda pista aparece em duas estruturas ou mais e no terminal. Nada depende só de estrutura em órbita.

### 18.4 — Narrativa no mundo (concluída)

- **Documentos:** 49 em `p18_documents.py`, distribuídos em 119 tabelas de loot por `tools/structures_p12/loot_p18_docs.py`.
- **Quests:** 89 em 7 capítulos (`p18_narrative.py`).
- **Terminal:** programa `legado` em `rom/programs`. 8 receitas `p18_doc_*` copiam a primeira pista de cada organização no cortador de pedra.
- **Identidade:** 215 placas e 141 estandartes junto às arcas (`identity_p18.py`). O auditor aceita placa em cima de arca, porque ela não trava a tampa.
- **Biomas:** estruturas terrestres e lunares alinhadas aos biomas dos JARs, com Biomes O' Plenty como opcional.
- **Pendente no jogo:** ler um documento da arca, concluir a tarefa e rodar `legado`.

### 18.5 — Revisão das quests (concluída)

- **Textos antigos:** reescritos nos geradores `group_*`, `p11_*`, `p12_*`, `p13_*`, `p14_*`, `p16_*` e `p17_*`. Saíram ID técnico, parágrafo repetido e número de fase.
- **Guias novos:** 422 quests em `p18_exp_create.py`, `p18_exp_tech.py`, `p18_exp_ae.py`, `p18_exp_world.py` e `p18_exp_magic.py`.
- **Dependências:** a fila única virou necessidade real. Posições recalculadas pela lista `RELAYOUT` em `generate_questbook.py`.
- **Repetições:** dos 168 pares com a mesma tarefa no início, quase todos pedem agora coisas diferentes. A lista par a par está em `QUEST_AUDIT.md`.
- **Decisão:** quem trocou de alvo manteve o ID. Um jogador que já concluiu a quest continua com ela concluída.
- **Itens impossíveis:** três tarefas pediam itens sem receita (controlador do Modular Machinery Reborn, âmbar comum e forja de Hefesto). Foram trocadas.

### 18.6 — Validação

| Verificação | Resultado |
|---|---|
| `audit_progression.py` | Aprovada: 0 erros, 0 ciclos, 0 linhas por cima de outra quest, 107 exclusões de EMC, 46 receitas com 2 rotas ou mais por era e 1.769 itens conferidos nos JARs |
| `audit_structures.py` (4 partes) | Aprovada: 0 erros em 49 estruturas, 174 templates e 56 schematics |
| IDs da Fase 17 | 2.821 de 2.821 presentes: capítulos, quests, tarefas e recompensas |
| Campanha sem os pilares novos | Nenhuma quest antiga depende de uma nova. A Era X depende só das eras I a IX |
| `pack.py check` | `core` 371 mods, `visual` 374, `fallback` 370 e `cosmonautics` 21, todos válidos |
| `tests/release.py` | Aprovado |
| Scripts KubeJS | Sintaxe conferida com `node --check` |
| Programas Lua | Todos carregam e rodam em um CC: Tweaked simulado (Lua 5.1 e 5.2) |
| Visualizador | Regerado com 229 construções |

### Falta fazer no jogo

- **Boot de cliente e servidor não foi feito:** o PC é dividido com outros projetos e o Java 21 só existe dentro da instalação do CurseForge, que não podia ser tocada.
- O roteiro de 10 testes está no relatório da fase, seção 6.

**Próximo passo:** fazer os testes no jogo pelo roteiro. Não iniciar outra fase antes.

## 29/12/2026 — Fase 17 · Integração espacial, expansão orbital e Lote 3 · 0.9.0

**Fase 17 concluída localmente (sem commit/push automático; nenhuma fase seguinte iniciada).** Todo o conteúdo das Fases 0–16 e o hotfix `Botania Revived 3.0.10 × Productive Bees 1.21.1-13.14.0` foram preservados (`dist/p17/baseline_quest_ids.json`: `71` capítulos, `610` quests, `14` links). Relatório completo em [docs/phase17-expansion-space.md](../docs/phase17-expansion-space.md).

### Totais finais da versão `0.9.0`

- **Mods externos (`pack/lock.json`):** **`374`** (`+13`: `3` espaciais + `10` Lote 3) · **Catálogo:** **`425`** entradas (`374` resolvidas, `51` rejeitadas/adiadas).
- **Perfis (cliente / servidor / índice `.mrpack`):** `core` (`369/338/371`) · `visual` (`372/338/374`) · `fallback` (`368/337/370`) · `cosmonautics` lab (`21/19/21`).
- **Conteúdo:** **`49` estruturas naturais** (`174` templates, `49/49` recuperáveis), **`48` schematics Create**, **`204` tabelas de loot**, **`221` construções no visualizador**, **`9` grupos (`10` runtime) / `78` capítulos / `702` quests PT-BR**, **`106` exclusões EMC (`42` positivos)**.

### Entrega dos Lotes 1–3 e correções

- **Lotes 1–2 (Integração Espacial):** `Create Cosmonautics 26.12.310` (`micg1iTH`/`ra9FEsE4`) + `Ad Astranautics 0.2.1-beta` (CF `1837667`/`10117337`, Rapier f64 nativo ARM64) + `Cosmonautics: Warp Drive 1.2.1-beta.1` (`hS575ieU`/`ZvosD2qK`, MIT); configs `ad_astranautics-server.toml`/`rocketnautics-server.toml`; laboratório de `21` mods preservado. `04_ascension_phase17_space.js` (`8` receitas `ascension:p17_*`, tags `rocketnautics:rocket_fuel`/`oxidizer`), `+9` exclusões `emc: 0`, `+6` estruturas espaciais (`ORBITAL_BIOMES = ["ad_astra:orbit"]` para evitar `ILootrBlockEntity` em `ad_astranautics:space`), `+12` loot tables, `+12` schematics, `+7` capítulos / `+92` quests (`SputnikPeripheral` + `ThrusterMethods` + 14 megaprojetos).
- **Lote 3 (Biomas, Fauna, Performance & Shaders):** `[Let's Do] BloomingNature 1.1.15`, `Biolith 3.0.14` (`side_override_reason` client+server), `Biomes O' Plenty 21.1.0.15`, `Unusual Prehistory 2 2.0.0-beta4`, `Sinew 1.5.0`, `Lithium 0.15.4` (Sable desabilita mixins conflitantes nativamente), `ImmediatelyFast 1.6.16` (safe no Apple M5 + compat Ad Astranautics), `ServerCore 1.5.19` (`server-only`), e `Iris 1.8.14-beta.1` + `Iris & Oculus Flywheel Compat 2.4.0` exclusivos do perfil `visual`. `Terralith`, `Incendium` (`5.4.4` alpha), `Blood Magic`, `Blue Skies`, `Thermal Expansion` e `MineJurassic: Hammond's Legacy` (`355,02 MB`) mantidos fora com justificativas atualizadas em `pack/catalog.json`; `Decorative Blocks Reborn 6.0.3` já estava `resolved`.
- **Correções descobertas nos testes reais:** (1) `rocketnautics:fluid_hose` (não registrado em runtime na `26.12.310`) substituído por `rocketnautics:hose_anchor` em `p17_space_program.py` e `space_p17.py` (`0` ocorrências restantes); (2) `Biolith 3.0.14` promovido a `client+server` com `side_override_reason` após `NoClassDefFoundError` em `WorldgenRegistry.init()` do `BloomingNature` no cliente.

### Evidências reais desta rodada

- **Offline:** `pack.py check` (4 perfis), `audit_progression.py` (`PASSED`, `78` cap. / `702` quests / `737` itens / `106` EMC / `0` erros), `audit_structures.py` (`PASSED`, `49/49` recuperáveis / `0` erros) e `tests/release.py` (`OK`).
- **Lotes 1–2 (servidor):** `test_both.log` (`exit 0`, `Done 94.2s`, `6/6` dimensões, `20.0 TPS`); `server_lote2.log` (`exit 0`, `Done 84.6s`, `6/6 /loot spawn`, `6/6 /place structure`, `*20.0` TPS, `0` erros `LootrAPI`/`Watchdog`); `server_lote2_reopen.log` (`exit 0`, `Done 57.4s`, `20.0 TPS`, `0` erros).
- **Servidor final combinado (`dist/p17/final/`, `338` JARs, Overworld normal):** `server_p17_final.log` (`exit 0`, `Done 100.9s`, `Biolith`+`TerraBlender`, Chunky **`289` chunks em `16s`**, `4/4` abelhas `AscensionBeeTest` em `flower_pos [7, 181, 4]` sem `ClassCastException`, `5/5` KubeJS `0` erros / `63` add / `0` fail, `78` cap. / `702` quests, `20.0/*20.0 TPS`); `server_p17_reopen.log` (`exit 0`, `Done 64.9s`, `20.0 TPS`, `0` erros pós-boot).
- **Cliente gráfico Apple M5 (`dist/p17/final/client_core.log`, `core`, `369` JARs, `9 GiB`):** `exit 0`, `GL info: Apple M5 GL version 4.1 Metal - 91.7`, `2/2` KubeJS startup + `2/2` client `0` erros, `Sound engine started` em **`129.5s`**, `alive_after_10s=True`, **`0` `FATAL`, `0` `OutOfMemoryError`, `0` `CrashReport`, `0` `MixinApplyError`, `0` `fluid_hose`**, `0` processos Java do jogo residuais.
- **Documentação atualizada:** [docs/phase17-expansion-space.md](../docs/phase17-expansion-space.md), [docs/lista-de-mods.md](../docs/lista-de-mods.md), [README.md](../README.md) e [CHANGELOG.md](../CHANGELOG.md).

### Pendências manuais antes de declarar release estável

1. Voo físico real (`Cosmonautics` + `Ad Astranautics`), acoplamento, salto de dobra (`Cosmowarp`) e scripts Lua (`SputnikPeripheral` / `ThrusterMethods`) in-game.
2. Montagem prática dos schematics espaciais e inspeção visual das 6 estruturas em `ad_astra:earth_orbit` / Lua.
3. Sessão gráfica do perfil `visual` (`Iris` + `Iris Flywheel Compat` + `Distant Horizons` + veículos em movimento).
4. Multiplayer real com 2+ contas (FTB Teams, AeroClaims em órbita, Lootr, Simple Voice Chat, reconexão), Windows 16 GB e importação gráfica no Prism Launcher.

## 29/12/2026 — Hotfix Fase 16 · Compatibilidade Botania Revived × Productive Bees · 0.9.0

**Bloqueador de estabilidade da Fase 16 resolvido permanentemente (sem commit/push automático, ambos os mods preservados, `361` mods mantidos e nenhum JAR de terceiro modificado).**

### Causa raiz e solução (prioridade 1 — atualização upstream)

- **Causa raiz (`javap`):** `productivebees-1.21.1-13.13.0.jar` (`BeePollinateGoalMixin`) sobrescrevia o campo vanilla `VALID_POLLINATION_BLOCKS` (`Predicate<BlockState>`) com `Predicate<BlockPos>` e passava `MutableBlockPos`, enquanto `Botania-Revived-1.21.1-3.0.10-NeoForge.jar` (`PollinateGoalMixin`) encadeava `.or(BlockState -> b.is(SPECIAL_FLOWERS))`, causando `ClassCastException: MutableBlockPos cannot be cast to BlockState` em `Bee$BeePollinateGoal.findNearestBlock`.
- **Correção:** atualizado **`Productive Bees`** para **`1.21.1-13.14.0`** (CurseForge `377897` / arquivo `8987967`, SHA-512 `5fe34453...135f3`), que isola seu campo e método como `@Unique PB_VALID_POLLINATION_BLOCKS` e `@Unique productivebees$findNearestBlockByBlockPos`, preservando `VALID_POLLINATION_BLOCKS` vanilla intacto. Dependências (`productivelib [1.21.1-0.2.0,1.21.1-0.3.0)`, `neoforge [21.1.214,)`) inalteradas.
- **Arquivos atualizados:** [pack/catalog.json](../pack/catalog.json), [pack/lock.json](../pack/lock.json) (incl. dependência de `ModularBees-1.21.1-3.4-neoforge.jar` → `377897`), [docs/lista-de-mods.md](../docs/lista-de-mods.md), [docs/phase16-structure-recovery.md](../docs/phase16-structure-recovery.md), [README.md](../README.md) e [CHANGELOG.md](../CHANGELOG.md).

### Evidências de validação

- **Offline / perfis:** `pack.py check` nos 4 perfis (`core=360`, `visual=361`, `fallback=359`, `cosmonautics=21`), `audit_structures.py` (`PASSED`, `43/43`, `0` erros), `audit_progression.py` (`PASSED`, `71` capítulos / `610` quests / `97` exclusões EMC, `0` erros) e `tests/release.py` (`OK`).
- **Overworld normal (`dist/p16-hotfix/server_overworld.log`, `exit 0`, `Done 70.5s`):**
  - `2/2` KubeJS startup + `4/4` KubeJS server (`0` erros/warnings; `55` adicionadas / `17` removidas / `0` falhas), `9` estágios Chapters, `71` capítulos / `610` quests / `7` tabelas.
  - **Polinização ativa verificada:** abelhas `AscensionBeeTest` (jardim de vidro com flores vanilla + Botania + `beehive`) executaram o `BeePollinateGoal` e **4/4 abelhas** travaram `flower_pos` em flores do Botania (`white_mystical_flower`, `cyan_mystical_flower` e `endoflame`), com **`0` `ClassCastException`**.
  - **Validações da Fase 16 retomadas em Overworld normal:** Chunky `961 chunks` reais (`46s`, `Done=True`), **8/8 `/loot spawn`** (`7, 8, 6, 10, 6, 7, 6, 7` itens), **8/8 `/place structure`** (`abandoned_nuclear_plant`, `abandoned_data_center`, `genesis_visitor_center`, `medieval_hamlet`, `terrestrial_launch_center`, `rail_depot`, `aeronautics_hangar`, `field_lab`), `spark tps` **`*20.0, *20.0, 20.0, *20.0, *20.0`** (CPU `8%`), **`0` erros pós-boot**.
- **Reabertura (`dist/p16-hotfix/server_overworld_reopen.log`, `exit 0`, `Done 56.2s`):** `2/2` startup + `4/4` server KubeJS `0` erros, `71` capítulos / `610` quests, `spark tps` **`20.0, 20.0, 20.0, 20.0, 20.0`** (CPU `18%`), **`0` erros pós-boot** de `BlockEntity`/desserialização.

### Pendências manuais

1. Testar ciclo completo de abelhas vanilla + Productive Bees coletando néctar (`HasNectar: 1b`) e voltando à colmeia perto de flores Botania em sobrevivência.
2. Desmontagem/coleta com chaves (`Create Wrench`, `Configurator`, `Yeta Wrench`, `Engineer's Hammer`), reinstalação/energização de máquinas recuperadas, Lootr em multiplayer com 2+ contas e inspeção visual em cliente gráfico (terreno natural + capítulo `Expedições · Recuperação Tecnológica`).

## 29/12/2026 — Fase 16 · Integração de estruturas, loot temático e recuperação tecnológica · 0.9.0

**Implementação da Fase 16 concluída localmente (sem commit/push automático e sem adicionar novos mods).** Todo o conteúdo das Fases 0–15 foi preservado (`361` mods em `pack/lock.json`, `10` eras, `14` itens `ascension:*`, `46` receitas base + `8` Fase 14 + `3` datapack, `42` EMC positivos / `97` exclusões, `601` quests anteriores validadas via `dist/p16/baseline_quest_ids.json`, `43` estruturas / `168` templates / `36` schematics). Relatório completo em [docs/phase16-structure-recovery.md](../docs/phase16-structure-recovery.md).

### Entrega e decisões técnicas

- **Registro real com Jar-in-Jar:** [tools/block_states.py](../tools/block_states.py) agora lê `dist/p15/client/mods` e `META-INF/jarjar/*.jar` (`aeronautics`, `offroad`, `simulated`). Reconstruídos `dist/p12/blockstates.json` (`40.354` blocos) e `dist/p16/item_registry.json` (`59.939` itens em `231` namespaces).
- **Política seletiva de recuperação tecnológica:** [tools/audit_structures.py](../tools/audit_structures.py) substitui o banimento genérico de máquinas por política seletiva (permite equipamentos 1×1 desenergizados seguros e cascas incompletas de reator/turbina; barra blocos criativos, namespaces exploit, portas/controladores ativos de fissão/fusão/SPS/BigReactors, itens de Era VI+, NBT pré-carregado e qualquer equipamento recuperável com `emc > 0`). Linhas duplicadas no topo de `audit_structures.py` também foram removidas.
- **Integração nas 43/43 estruturas:** [tools/structures_p12/tech_integration.py](../tools/structures_p12/tech_integration.py) integra **`312` block IDs recuperáveis únicos** em **`37` namespaces** nos `168` templates (incluindo upgrades contextuais como `jurassicreborn:{med,high}_security_fence_wire` e racks AE2/RS2/CC, preservando portas/baús/escadas/jigsaw e excluindo multiparte de posicionamento genérico 1×1).
- **Loot temático estratificado:** [tools/structures_p12/loot_p16.py](../tools/structures_p12/loot_p16.py) enriquece **`188` tabelas de loot** (`115` legadas + `73` p12; das `192` em disco, `4` bônus legados ficaram intactos: `mars_bonus`, `moon_bonus`, `ocean_bonus`, `ruins_bonus`), com camadas `common`/`tech`/`vault` compatíveis com Lootr e sem bypass dimensional/endgame.
- **Quests de recuperação tecnológica:** 4 pistas atualizadas em [tools/questbook_data/p12_expeditions.py](../tools/questbook_data/p12_expeditions.py) e novo capítulo opcional `recuperacao_tecnologica.snbt` ([tools/questbook_data/p16_salvage_recovery.py](../tools/questbook_data/p16_salvage_recovery.py), `+9` quests PT-BR) → **`9` grupos (`10` runtime), `71` capítulos, `610` quests acíclicas, `14` links e `7` tabelas**.

### Evidências desta rodada

- **Validações offline:** `generate_structures.py`, `generate_questbook.py`, `audit_structures.py` (`PASSED`, `43/43` com equipamentos recuperáveis, `0` erros), `audit_progression.py` (`PASSED`, `71` capítulos / `610` quests / `97` exclusões EMC, `0` erros), `visualizador/build.py` (`203` construções, `1.124/1.162` texturas locais) e `tests/release.py` (`OK`).
- **Servidor dedicado isolado em `minecraft:flat` descartável (`dist/p16/server`, `328` JARs):**
  - `server_place.log` (`exit 0`): `Done (54.9s)`, `4/4` KubeJS `0` erros/warnings (`55` adicionadas / `17` removidas / `0` falhas), `9` estágios Chapters, `FTB Quests` (`10` grupos, `71` capítulos, `610` quests, `7` tabelas), Chunky `961 chunks` em `3s`, **8/8 `/loot spawn`** (`6, 9, 6, 8, 9, 6, 4, 7` itens), **8/8 `/place structure`** (`abandoned_nuclear_plant`, `abandoned_data_center`, `genesis_visitor_center`, `medieval_hamlet`, `terrestrial_launch_center`, `rail_depot`, `aeronautics_hangar`, `field_lab`), `spark tps` **`20.0, 20.0, 20.0, *20.0, *20.0`** (CPU `8%`), `0` erros de `BlockEntity`/`ascension:*`/chunk.
  - `server_reopen.log` (`exit 0`): `Done (55.7s)`, `4/4` KubeJS `0` erros/warnings, `71` capítulos / `610` quests, `spark tps` **`20.0, 20.0, 20.0, 20.0, 20.0`** (CPU `18%`), `0` erros de `BlockEntity`/desserialização.

### Bug pré-existente descoberto em QA (bloqueador para Overworld / release estável)

- **`Botania-Revived-1.21.1-3.0.10-NeoForge.jar` (`velrondevs.botania.mixin.PollinateGoalMixin`) × `productivebees-1.21.1-13.13.0.jar` (`BeePollinateGoalMixin`):** duas rodadas em Overworld normal sofreram crash (`ClassCastException: MutableBlockPos cannot be cast to BlockState` em `Bee$BeePollinateGoal.findNearestBlock`) antes mesmo de posicionar qualquer estrutura da Fase 16 (`crash-2026-12-29_20.32.23-server.txt` e `20.38.59-server.txt`). Como a Fase 16 não permite alterar `pack/lock.json`, o problema foi isolado apenas no harness `dist/p16/` com `minecraft:flat` e deve ser corrigido em rodada dedicada (hotfix/compat mixin ou substituição controlada) antes de declarar `0.9.0` estável.

### Verificações manuais pendentes e próximos passos

1. **Corrigir o conflito Botania Revived × Productive Bees** antes de jogar em Overworld ou publicar `0.9.0`.
2. Testar em sobrevivência a **desmontagem/coleta com chaves** (`Create Wrench`, `Configurator`, `Yeta Wrench`, `Engineer's Hammer`), reinstalação e energização das máquinas recuperadas.
3. Validar **Lootr em multiplayer** (2+ contas reais), encaixe das estruturas em terreno natural no cliente gráfico e leitura visual do capítulo `Expedições · Recuperação Tecnológica`.

## 29/12/2026 — Fase 15 · Otimização, QA, multiplayer e release · 0.9.0 (candidata local)

**Fase 15 concluída localmente (candidata `0.9.0`, não publicada e não declarada release estável final enquanto testes manuais interativos estiverem pendentes).** Sem commit/push automático e sem alterações em perfis pessoais. Todo o conteúdo das Fases 0–14 foi preservado (`353` mods anteriores com hashes inalterados, `10` eras, `14` itens `ascension:*`, `46` receitas base + `8` Fase 14 + `3` datapack, `42` EMC positivos / `97` exclusões, `43` estruturas / `168` templates / `36` schematics, `70` capítulos / `601` quests). Relatório completo em [docs/phase15-qa-release.md](../docs/phase15-qa-release.md).

### Entrega e decisões técnicas

- **+8 mods de otimização verificados** (`pack/lock.json`: `353 → 361` mods; `pack/catalog.json`: `420` entradas): **Clumps** `19.0.0.1` (`client+server`), **Chunky** `1.4.23` (`client+server`, pré-geração opcional), **AI Improvements** `0.5.3` (`server-only`, respeitando metadados da Modrinth), **Dynamic FPS** `3.11.4` (`client`), **BadOptimizations** `3.0.3` (`client`), **Fast IP Ping** `v1.0.13` (`client`), **Sodium Extra** `0.9.7` (`client`, exato para Sodium `0.8.15`) e **Reese's Sodium Options** `2.2.9` (`client`, exato para Sodium `0.8.15`).
- **20 candidatos da Fase 15 avaliados e rejeitados/adiados** registrados em `pack/catalog.json` (sem duplicar `Lithium` ou `ImmediatelyFast`): `Embeddium`, `OptiFine`, `Rubidium`, `C2ME`, `More Culling`, `Alternate Current`, `FastSuite`, `FastWorkbench`, `FastFurnace`, `Noisium`, `ServerCore`, `Iris`, `Observable`, `Krypton`, `Connectivity`, `Debugify`, `Memory Leak Fix`, `Smooth Boot Reloaded`, `LazyDFU` e `Let Me Despawn`.
- **Contagens finais dos 4 perfis:** `core` (`359` cliente / `328` servidor / `360` índice `.mrpack`), `visual` (`360/328/361`), `fallback` (`358/327/359`), `cosmonautics` (`21/19/21`). [tests/release.py](../tests/release.py) ajustado para validar mods `server-only` listados no `modrinth.index.json` com `env.client = "unsupported"`.
- **Configuração ProjectE:** adicionada seção `[mappers.Crafting-Mapper.IceAndFireDragonForgeMapper]` com `enabled = false` em [mapping.toml](../pack/config/ProjectE/mapping.toml), eliminando o aviso `is not correct. Correcting` no boot do servidor.
- **Documentação final atualizada:** [docs/phase15-qa-release.md](../docs/phase15-qa-release.md), [README.md](../README.md), [SERVIDOR.md](../SERVIDOR.md), [CHANGELOG.md](../CHANGELOG.md) e [docs/lista-de-mods.md](../docs/lista-de-mods.md).

### Evidências desta rodada

- **Validações offline:** `pack.py check` nos 4 perfis (`core`, `visual`, `fallback`, `cosmonautics`), `audit_progression.py` (`0` erros, `601` quests, `97` exclusões EMC), `audit_structures.py` (`0` erros, `43` tipos / `168` templates / `36` schematics) e `tests/release.py` (`OK: perfis principais e laboratório reproduzíveis, separação cliente/servidor e backup`).
- **Servidor dedicado isolado (`dist/p15/server_final.log`, `328` JARs, `exit 0`):** `Done (34.769s)`, `AI-Improvements 0.5.3`, `Chunky 1.4.23` e `Clumps 19.0.0.1` carregados, `0` aviso em `ProjectE/mapping.toml`, `4/4` scripts KubeJS (`0` erros/warnings, `55` adicionadas / `17` removidas / `0` falhas), `9` estágios Chapters, `FTB Quests` (`10` grupos, `70` capítulos, `601` quests, `7` tabelas), `spark tps` **`20.0, 20.0, 20.0, 20.0, 20.0`** (CPU processo `20%`).
- **Backup e restauração real (`tools/backup.py`):** `save` (`dist/p15/world-backup-p15.zip`, `8,2 MB`) → `restore` em `dist/p15/server-restored` → boot (`dist/p15/server_restored.log`, `exit 0`): `Done (15.646s)`, `4/4` KubeJS `0` erros, `70` capítulos / `601` quests, `spark tps` **`20.0`**.
- **Cliente gráfico isolado Apple M5 (`dist/p15/client_core.log`, `359` JARs, `-Xms2G -Xmx9G -XX:+UseStringDeduplication`, `exit 0`):** `GL info: Apple M5`, `7/7` novos mods cliente/comuns carregados (`Sodium Extra: 36 options available`, `BadOptimizations` auto-desativou caching de entidades com `twilightforest`), `KubeJS` startup `2/2` e client `2/2` (`0` erros/warnings), `Sound engine started` em `161,6s`, `alive_after_10s=True`, **`0` `OutOfMemoryError`, `0` `CrashReport`, `0` `FATAL`, `0` `MixinApplyError`**, `0` processos Java residuais.

### Pendências manuais antes de declarar release estável

1. Teste cooperativo com **2 contas reais** (FTB Teams, eras compartilhadas, reconexão, Lootr, permissões de veículos/AeroClaims, Simple Voice Chat UDP `24454`).
2. Teste de **voo/navegação em movimento** atravessando chunks nos perfis `visual` (DH+SSRD), `core` e `fallback`.
3. Teste em **Windows 16 GB (Legion i9/RTX 4070)**, importação gráfica no **Prism Launcher** e amostragem de campanha em sobrevivência (Fusão Orbital `8M FE`, `keepIngredient` em autocrafting, `ad_astra:fuel_refinery`, terreno das estruturas da Fase 12).

## 29/12/2026 — Fase 14 · Integração de receitas, eras e balanceamento · 0.9.0

**Implementação da fase 14 concluída localmente (sem commit/push automático e sem iniciar a fase 15).** Base `0.8.0` e Fases 9–13 integralmente preservadas: `pack/lock.json` intocado (`352/353/351` nos perfis principais + `cosmonautics`), `10` eras, `14` itens `ascension:*`, `46` receitas base, `orbital_fusion.json`, `42` valores positivos de EMC, `43` estruturas / `36` schematics e todas as `592` quests / `69` capítulos / `14` links / `7` tabelas anteriores (`dist/p14/baseline/` e `dist/p14/baseline_quest_ids.json`). Detalhes completos em [docs/phase14-progression-balancing.md](../docs/phase14-progression-balancing.md).

### Entrega e decisões técnicas

- **Política de eras, EMC e unificação:** `pack/progression/eras.json` atualizado para `version: "0.9.0"`; `ad_astra_giselle_addon:gravity_normalizer` gateado na Era VIII; **+4 exclusões explícitas de EMC** (`93 → 97`, `139` entradas em `pack/config/ProjectE/custom_emc.json`, `42` valores positivos preservados): `gravity_normalizer`, `mechanical_extruder`, `mechanical_brass_extruder` e `nethersteel_ingot`. `pack/config/almostunified/unification/materials.json` mantém as 10 prioridades originais e acrescenta `ad_astra` e `bigreactors`.
- **Auditoria anti-exploit e compatibilidade:**
  - `adastraplanets`: 23/23 `laser_drill_ore` já restringem `dimension_filter.whitelist` ao planeta real (`0` no Overworld/vazio); 23/23 `productivebees:bee_conversion` exigem `c:storage_blocks/<metal>`.
  - `projecte:tome`: já desabilitado por `craftableTome = false` em `common.toml` e com trava dupla via `event.remove({ output: "projecte:tome" })`.
  - **`reliquary:alkahestry_tome`:** identificadas e removidas **3 receitas de duplicação abusiva/loop EMC positivo**: `diamond` (`+100%` EMC via redstone), `emerald` (`+700%` EMC via redstone) e `nether_star` (duplicação de boss drop).
  - Mappers recursivos do ProjectE e limites de aceleração (`timePedBonus = 2`, `justdirethings` `minimum_machine_tick_speed = 4`, `industrialforegoingsouls` `ACCELERATION_TICK = 2`) conferidos e preservados.
- **Cadeias cruzadas ([03_ascension_phase14_integration.js](../pack/kubejs/server_scripts/03_ascension_phase14_integration.js) + datapack):**
  - Unificação de fluidos `ad_astra:oil` e `ad_astra:fuel` (Oritech, MI, PneumaticCraft, TFMG, Diesel Generators) e 2 receitas `ad_astra:refining` 1:1 (`p14_refine_diesel_to_fuel.json` e `p14_refine_gasoline_to_fuel.json`, `5 mB → 5 mB`, `30 FE`).
  - `8` receitas `ascension:p14_*`: químicos AE2↔Mekanism (`appmek:chemical_storage_cell_4k`), ponte Create+Mekanism+AE2 (`digital_processor`), genética industrial (`plaster_and_bandage` `8x`, `empty_syringe` `6x`, `dna_extractor`), magia alternativa opcional (`abyssal_catalyst`), fallback pesquisável Era V (`ancient_telemetry_chip`) e automação pós-descoberta Era VIII (`4x calorite_ingot` preservando `quantum_core`).
- **Quests e auditoria:** novo capítulo opcional PT-BR `endgame_megaprojetos_integracao.snbt` ([p14_endgame_integration.py](../tools/questbook_data/p14_endgame_integration.py)) com guia da Fase 14 e os 8 megaprojetos opcionais (`[Checklist manual]`, recompensas apenas de tabelas utilitárias existentes) → **`9` grupos (`10` runtime), `70` capítulos, `601` quests acíclicas, `14` links e `7` tabelas**. [tools/audit_progression.py](../tools/audit_progression.py) endurecido para validar `03_ascension_phase14_integration.js`, `pack/kubejs/data/ascension/recipe/*.json` e o baseline `dist/p14/baseline_quest_ids.json`.

### Evidências desta rodada

- **Auditorias e pacotes:** `generate_progression.py`, `generate_questbook.py`, `audit_progression.py` (`0` erros, `601` quests, `97` exclusões EMC, `3` JSONs datapack), `audit_structures.py` (`0` erros, `43` tipos / `168` templates / `36` schematics) e `tests/release.py` (`OK: perfis principais e laboratório reproduzíveis, separação cliente/servidor e backup`).
- **Servidor dedicado isolado (`dist/p14/server_final.log`, `exit 0`):** `Done (41.683s)`, **`Loaded 4/4 KubeJS server scripts in 0.022 s with 0 errors and 0 warnings`**, **`Added 55 recipes, removed 17 recipes, modified 14 recipes, with 0 failed recipes`**, `Loaded 9 datapack stage definitions`, **`FTB Quests: Loaded 10 chapter groups, 70 chapters, 601 quests, 7 reward tables`**, `spark tps` `20.0, 20.0, 20.0, 20.0, 20.0` (CPU processo `16%`).
- **Reabertura (`dist/p14/server_reopen.log`, `exit 0`):** `Done (14.752s)`, `4/4` scripts KubeJS com `0` erros/warnings, `55` adicionadas / `17` removidas / `0` falhas, `70` capítulos / `601` quests, `spark tps` `20.0, 20.0, 20.0, 20.0, 20.0` (CPU processo `19%`).

### Pendências e próximas três ações (Fase 15)

- **Testes manuais pendentes:** fusão orbital real (`8M FE` + 8 injetores), autocrafting com `keepIngredient` em sobrevivência, validação visual das novas receitas na `ad_astra:fuel_refinery`/JEI, inspeção GUI do capítulo de megaprojetos e teste cooperativo com duas contas. Observação menor: `ProjectE/mapping.toml` gera aviso `is not correct. Correcting` no servidor porque `Ice and Fire CE` injeta `IceAndFireDragonForgeMapper` dentro de `Crafting-Mapper` (que permanece `enabled = false`).
- **Próximas 3 ações (iniciar em nova sessão para Fase 15):**
  1. Executar otimização, profiling de RAM/JEI/FPS nos três perfis (`core`, `visual` com DH+SSRD, `fallback`) no Apple M5 e ajustar `ProjectE/mapping.toml` se desejado para silenciar o aviso de `IceAndFireDragonForgeMapper`.
  2. Realizar bateria de QA multiplayer (2 contas: equipe, claims, Lootr, reconexão, backup/restauração) e smoke tests de sobrevivência da campanha.
  3. Atualizar `README.md`, `SERVIDOR.md`, `CHANGELOG.md`, `MODLIST.md`/`lista-de-mods.md`, guia de migração e gerar a candidata final `0.9.0` revisada.

## 29/12/2026 — Fase 13 · Veículos e espaço · 0.9.0

**Implementação da fase 13 concluída. Validação de servidor aprovada e testes interativos detalhados abaixo.**

- Base 0.8.0 preservada. Comparação com o lock anterior confirmou 226/226 arquivos com os mesmos hashes. Os três perfis principais passam a 352/353/351 JARs de cliente (core/visual/fallback), contando 12 acréscimos. `pack/catalog.json` e `pack/lock.json` fixam a origem, os IDs, a licença e os hashes.
- A oficina em `p13_vehicles.py` acrescentou 6 quests opcionais e o livro tem 69 capítulos e 592 quests. Três plantas em `vehicle_plans.py` ampliaram a biblioteca para 36. Receitas seletivas de Ultimate Factory e Mechanical Extruder, correções de Garnished e Copycats e proteções de Propulsion e Big Cannons estão nos dados e configs do pacote.
- `tools/pack.py --profile cosmonautics build` produz cliente e servidor independentes com mundo novo, 21 JARs de cliente e três missões próprias. A análise do JAR mostrou que o mecanismo de transferência substitui o sublevel e remove a origem sem oferecer reversão transacional para uma ponte com Ad Astra. As viagens da campanha continuam em Ad Astra e o Cosmonautics usa as próprias dimensões. Decisões por candidato e roteiro em [Veículos e espaço](../docs/phase13-vehicles-space.md).
- Auditorias de progressão, NBT e release passaram. Os dois servidores chegaram a Done e carregaram os capítulos esperados. No laboratório, o trenó de Aeronautics e Sable se moveu de X 47,069 até X 59,068 e foi recuperado na reabertura com o mesmo UUID e massa 10. O Core iniciou graficamente e chegou ao menu no Mac. A abertura automática do mundo ficou pendente.

### Evidências da fase 13

- Core dedicado isolado, Java 21 ARM64 no M5. O mundo novo iniciou em 54,442 s na primeira rodada. A reabertura com Flight Control atingiu Done em 19,389 s, carregou 69 capítulos, 592 quests e 7 tabelas e encerrou normalmente. Logs em `dist/p13/core.log` e `dist/p13/final.log`. Nenhum erro das oito etapas do Garnished ou do catwalk reapareceu. Continuam avisos de outros addons e integrações opcionais, entre eles Cataclysm Spellbooks.
- Laboratório dedicado com 19 JARs de servidor. Mundo novo atingiu Done em 5,616 s, carregou as três quests próprias e respondeu a comandos de tempo nas duas dimensões Rocketnautics. O mesmo veículo apareceu após reabrir, com UUID `cff491cc-bb63-47a6-a6fa-91cb38b61859`. O ensaio demonstrou deslocamento por hélice e colisão no batente. A logística espacial com piloto depende de teste de voo. Logs em `dist/p13-lab/{laboratory,motion,reopen}.log`. Os carregamentos forçados dos chunks foram retirados no laboratório.
- Cliente Core com Java 21 ARM64 e 9 GiB. O primeiro início gráfico levou 137,229 s e a segunda execução levou 96,936 s. Carregaram OpenGL, som, atlas e shaders. Na segunda tentativa, o processo mantinha uma instância de `TitleScreen` e o mundo copiado não foi aberto pela opção Quick Play. Nenhuma queda de memória foi registrada. O processo de teste foi encerrado. Evidências em `dist/p13/client_core.log`, `dist/p13/client_reopen.log` e `dist/p13/client-screen-types.log`. A entrada no mundo e o uso do JEI com o pacote final precisam ser testados no menu normal.
- Os quatro perfis foram exportados em `dist/`. A suíte verificou hashes, separação por lado, reprodução dos ZIPs, exclusão do Cosmonautics do core e separação das quests do laboratório. As auditorias registraram 0 erros, 36 schematics e 592 quests. Conferência adicional do ZIP confirma os bloqueios de compactação de tufos e rochas metalíferas após a revisão do rendimento na trituração.
- Sem mudança em mundos pessoais, sem commit ou push. A fase 14 permanece fora desta entrega.

### Verificações manuais pendentes

1. Abrir um mundo descartável pelo menu do Core e consultar no JEI uma receita nova. Pilotar Offroad, trem, barco, submarino e aeronave com carga em solo e em dupla. Testar claims, desconexão, resgate, montagem das plantas novas e retorno ao mesmo veículo depois de salvar.
2. Verificar Fuel Loader, oxigênio, pouso e retorno no foguete Ad Astra. Repetir a viagem dentro do laboratório Cosmonautics com carga descartável, inspeção antes/depois e recuperação em caso de falha. Nenhuma ponte intermod foi empacotada.
3. Comparar Visual, Core e Fallback com o mesmo veículo atravessando o limite de chunks de renderização. Verificar oclusão, reaparecimento e estabilidade em Apple Silicon e Windows. A distribuição de Visual preserva DH e SSRD. A inicialização do Core não cobre o teste visual em movimento com DH.

## 29/12/2026 — Fase 12 · Cidades, estruturas e schematics · 0.9.0

**Implementação concluída localmente.** Sem commit, push ou início da fase 13. O pacote foi gerado e testado em uma instância separada. Nenhum perfil pessoal ou mundo de jogo foi atualizado.

### Entrega

- São 43 tipos naturais, dos quais 32 novos. O catálogo inclui 7 urbanos, 6 industriais, 8 marítimos, 8 Genesis, 10 espaciais e os 4 terrestres legados. Os 168 registros de modelos representam **164 arquivos NBT distintos**, incluindo ruas, galerias e terminais compartilhados. O total ultrapassa a faixa orientativa de 80 a 150 pela decomposição dos grandes conjuntos. Rotações não entram na contagem. Os onze NBT naturais e as cinco plantas anteriores foram comparados byte a byte com HEAD.
- Os módulos em `tools/structures_p12/` e `tools/generate_structures.py` produzem as construções originais CC0, 73 tabelas de loot da fase, pools ponderados, biomas, espaçamentos e sais em `pack/kubejs/data/ascension/`. A cidade, Atlantis e o parque Gênese são modulares. Duas variantes de ilhas em oceanos quentes e mornos complementam o parque tropical, com recintos rompidos, ninhos, torre, cais e laboratórios. Não há spawn de dinossauros nem alteração global de biomas. A estação e o cargueiro usam o bioma real de órbita, sem projeção no solo. Equipamentos industriais e núcleos de contenção são cenográficos.
- O Atlas de expedições em `pack/config/ftbquests/quests/chapters/atlas_expedicoes.snbt` usa tarefas de estrutura, sem dependências obrigatórias, com biomas, dicas e IDs para Explorer’s Compass. Os outros arquivos do livro permaneceram iguais aos anteriores à integração. O total é de 586 quests em 68 capítulos.
- As 33 plantas em `pack/schematics/` incluem quatro cascos estáticos. Quantidades por bloco e instruções de montagem estão em `pack/structures/manifest.json`, no visualizador e em `Ascension - Plantas.txt`, distribuído na raiz do cliente. O custo real depende da lista do Schematicannon. Sem cópia de inventários ou veículos montados.
- `dist/visualizador/index.html` tem 200 entradas, incluindo três montagens de exemplo. Busca por nome, ID ou categoria, corte por altura e opção de ocultar a água. Foram inspecionadas vistas e plantas por amostragem. Há texturas locais para 962 de 967 blocos. Barris de IE, caldeirões e a floreira de Supplementaries usam cores aproximadas. As texturas locais não entram nos pacotes.

### Evidências finais

- `python3 tools/audit_structures.py` passou sem erros de estados, biomas, pools, loot, tampas, blocos proibidos ou montagem. `python3 tools/audit_progression.py` passou com 10 eras, 46 receitas, 586 quests acíclicas e 14 links. `python3 tests/release.py` validou builds reproduzíveis dos perfis core, visual e fallback, separação de cliente e servidor e backup. O arquivo core inclui as 33 plantas, o guia e o atlas.
- NeoForge 21.1.269 no servidor isolado em `dist/p12/server`, mundo novo `exploracao12`, acesso em loopback. A primeira tentativa não conseguiu abrir a porta. A execução com permissão local chegou a Done em 32,557 s, carregou os 68 capítulos e 586 quests, localizou quatro estruturas e colocou o metrô A. Consultar a maleta retornou `ascension:chests/p12_metro_cache`. Um sorteio separado dessa tabela gerou cinco itens. Evidência em `dist/p12/play.log`.
- Reabertura em 12,376 s e saída normal nas duas execuções. Os quatro chunks de origem alcançaram `minecraft:full` e os dados salvos dos arredores contêm tabelas temáticas. Cidade em (672, 2912) com 127 peças, ilha em (4592, −1424), Atlantis em (−2208, 1584) com 17 peças e estação ou cargueiro na órbita terrestre em (0, 544). Coordenadas X/Z exclusivas da amostra. Removidos os carregamentos forçados do teste. Evidências em `dist/p12/natural.log` e `dist/p12/chunks.log`.

### Limitações e verificações manuais

- Não foi feita uma volta em cliente gráfico por cada variante. Conferir transições de terreno e água em outras seeds, iluminação à noite, pressão e oxigênio com Deep Seas e Ad Astra, movimentação em baixa gravidade e coleta por jogador com Lootr. Usar chunks novos. Não há retrogeração. A adaptação ao terreno e o afastamento de vilas reduzem conflitos, sem garantia de exclusão de todas as dungeons de terceiros. Na montagem offline da cidade, algumas testadas e ruas terminam sem peça quando o próximo lote não cabe.
- Imprimir uma planta mobiliada e testar um casco de cada família no Schematicannon, incluindo montagem, combustível, equilíbrio, vedação, desmontagem e persistência. A validação de NBT não atesta voo, navegação ou restauração de máquinas.
- Os logs ainda registram avisos e erros de terceiros, incluindo receitas opcionais de Cataclysm Spellbooks, tabelas de blocos de decoração e referência do Sable a `copycats:copycat_catwalk`. Não impediram a localização, a geração ou o salvamento das amostras. Não houve mudança da lista de mods.

### Histórico de retomada do Codex após o Kiro

Conferência inicial dos arquivos de trabalho, sem commit. Os geradores de cidade, oceano, indústria, Genesis e urbano avançaram além do registro abaixo, inclusive metrô e hidrelétrica. Há 27 tipos novos ativos no código. Os arquivos gerados da lagoa e do monotrilho ainda existem, mas faltam as definições no gerador. Preservar os conjuntos detalhados. Restam recuperar essas definições, revisar vilas, centro de dados, espaço e plantas, integrar e validar o conjunto.

- O novo campus.py e as chamadas de urban.py e industrial.py substituem os nove modelos provisórios de vilas e centros de dados. Vistoria local sem estados inválidos, 27/27 baús com caminho. Corrigida a captura de vistoria.py, que sinalizava sucesso mesmo sem gerar PNG.

- genesis.py voltou a emitir os IDs e sais originais da lagoa e do monotrilho. Quatro modelos com túnel submerso, arena, quarentena e composição elevada. Conferidos no visualizador, 10/10 pontos de loot com caminho. Conferidas também vistas de cidade, Atlantis, hidrelétrica, vilas e corte do centro de dados.

- space.py agora gera 18 modelos, com órbita real a Y 144 sem projeção no chão, biosferas de Marte, santuários, extração lunar, observatórios e lançamento. loot.py separa a colheita marciana das amostras lunares. generate_structures.py adiciona afastamento das vilas vanilla. A primeira integração gerou 42 tipos e 166 NBT naturais (incluindo subpeças), 33 plantas. Revisadas as 28 plantas novas em schematics.py, incluindo mobiliário e acessos, e regeneradas com generate_phase12_plans. Hidrelétrica corrigida, 3/3 baús no modelo B. Nova saída no metrô A em teste. Faltam validar o pacote integrado e as missões.

- Acrescentadas duas ilhas oceânicas de carnívoros em genesis.py independentemente do parque modular. As fotos revelaram a necessidade de rota auxiliar na torre. O metrô A passou com 8/8 baús. A auditoria encontrou duas tabelas ausentes no metrô, folhas sobre um baú medieval e divergência no estoque de peças do centro de dados. Corrigidos urban.py e campus.py. Atlas de expedições em questbook_data/p12_expeditions.py e generate_questbook.py com detecção por estrutura nas 32 visitas opcionais. Comparação das pastas de quests mostrou somente atlas_expedicoes.snbt novo. Regeneração final em curso.

- Geração completa com 43 tipos, 168 referências em pools, 164 arquivos NBT naturais distintos, 73 tabelas p12_* e 33 plantas. Sem arquivos de modelo ou pools órfãos. Confirmados os 16 NBT legados contra HEAD. As duas torres insulares passaram com 3/3 baús cada. Montagem offline com seed 1 gerou cidade de 120 peças (10 encaixes periféricos sem espaço), Atlantis com 17 e Gênese com 21 peças, ambas sem encaixes pendentes. audit_structures.py e audit_progression.py passaram. tests/release.py confirmou três perfis determinísticos e backup. Visualizador ganhou busca por ID, materiais, guia de montagem e carregamento de geometria por seleção. Execução local do NeoForge em andamento.

### Registro anterior à retomada · superado pelo fechamento acima

**Status: em execução (revisão de qualidade). Sem commit.** O Antigravity gerou a quantidade da fase (29 tipos novos + 11 preservados = 40 tipos, 95 modelos, 28 schematics novos + 5 preservados = 33), mas a vistoria visual mostrou caixas retangulares, interiores quase vazios, só blocos vanilla e cidade pequena (praça + avenidas). Os 11 tipos e 5 schematics originais continuam byte a byte (gerador determinístico). Nenhum PROGRESS registrava a fase 12; este bloco é a primeira entrada.

- **Feito pelo Antigravity (preservado como base):** `tools/structures_p12/` (`urban`, `industrial`, `ocean`, `genesis`, `space`, `schematics`, `loot`, `common`), `generate_phase12()` em `tools/generate_structures.py`, 34 tabelas `p12_*`, pools/sets/tags em `pack/kubejs/data/ascension/worldgen/`, correção dos IDs `jurassicreborn:bones/*` nas tabelas `dig_*`/`park_*` (conferidos no registro vivo).
- **Feito nesta sessão (infraestrutura):**
  - `tools/block_states.py`: cache `dist/p12/blockstates.json` com 39.881 blocos e propriedades extraídos dos JARs (vanilla + 340 mods do Core). O registro `dist/p12/live_registries.json` estava truncado em 60 blocos por mod e reprovaria blocos de decoração válidos.
  - `tools/audit_structures.py`: valida IDs e valores de propriedades pelo cache; bloqueia máquinas funcionais em estruturas naturais; permite Ad Astra só em schematics espaciais e Jurassic Reborn só em plantas de parque.
  - `tools/structures_p12/kit.py` e `interiors.py`: kit de arquitetura (fachada com relevo, janelas recuadas `mcwwindows`, telhados `mcwroofs`, escada em U, 10 estilos com blocos de Macaw's, Refurbished Furniture, Handcrafted, Another Furniture, Supplementaries, Beautify, Cluttered, Create Deco, Factory Blocks, IE, Ad Astra), planejamento de andares por corredor com passagens das entradas, 24 tipos de sala mobiliada, paisagismo, veículos, passes `weather` (abandono caminhável) e `connect` (cercas/painéis/muros explícitos, necessários porque peças jigsaw usam formas conhecidas).
  - `tools/structures_p12/vistoria.py`: gera só os modelos filtrados, valida estados, testa caminhada até cada baú e fotografa vistas e plantas por andar no visualizador via Chrome headless (`dist/p12/shots/`). `jigsaw_preview.py` monta jigsaws offline (cidade/Atlântida/ilha Genesis) e lista encaixes sem peça.
  - Visualizador: modo de captura por hash (`#shot&id=…&a=&t=&h=&lo=&z=&nowater`), peças e montagem de exemplo dos jigsaws, tonalização de folhagem, vinhas e plantas finas, texturas do perfil 0.9.0.
  - `tools/structures_p12/README.md`: guia de qualidade e regras técnicas para todos os construtores. Cidade movida para `city.py`; módulos podem declarar `EXTRA_LOOT`.
- **Em andamento:** reconstrução por família com o kit (cidade; urbano; industrial; mar; Genesis; espaço; schematics), cada uma inspecionada nas fotos e no teste de caminhada.
- **Como retomar:** ler `tools/structures_p12/README.md`; rodar `python3 tools/structures_p12/vistoria.py <id> --views iso iso2 --cut <camadas>` para a família pendente; depois `python3 tools/generate_structures.py`, `python3 tools/audit_structures.py`, `python3 tools/visualizador/build.py`, quests de exploração das novas estruturas e boot do servidor. `_proto.py` é protótipo descartável do kit.

## 29/12/2026 — Fase 11 · Livro de quests completo (`0.9.0`)

**Implementação concluída (candidata local `0.9.0`, sem commit automático e sem avançar para a Fase 12).** Todos os `341` mods, `10` eras, `14` itens `ascension:*`, `46` receitas de progressão, `42` valores explícitos de EMC (`93` exclusões), `230` quests anteriores, `14` `quest_links` e `16` modelos estruturais foram preservados integralmente. Índice completo e evidências em [docs/phase11-questbook.md](../docs/phase11-questbook.md).

### Entrega e decisões técnicas

- **Snapshot de preservação:** `dist/p11/baseline_quest_ids.json` capturou os `33` capítulos, `230` IDs de quest e `14` IDs de `quest_link` pré-existentes. Todos os `4` arquivos originais em `tools/questbook_data/` foram mantidos intocados.
- **Auditoria endurecida ([tools/audit_progression.py](../tools/audit_progression.py)):** adicionadas dimensões da Fase 9/10 (`the_bumblezone`, `undergarden`, `everyminingdimension:*`, `compactmachines:compact_world`), validação de campos não vazios (`title`/`description`/`tasks`), detecção geométrica de sobreposição (`dist >= 0.75` entre quests/links no mesmo capítulo) e checagem estrita de preservação dos `230` IDs e `14` links baseline.
- **7 novos módulos didáticos em PT-BR (`tools/questbook_data/`):** `p11_common.py`, `p11_intro_campaign.py`, `p11_create_vehicles.py`, `p11_mekanism_mi_oritech.py`, `p11_tech_ae_rs.py`, `p11_space_exploration.py`, `p11_magic_genesis.py` e `p11_farm_deco_endgame.py`.
- **Estrutura final ([tools/generate_questbook.py](../tools/generate_questbook.py)):** **`9` grupos lógicos (`10` no runtime FTB), `67` capítulos (`+34`), `554` quests acíclicas (`+324`), `14` links e `7` tabelas de recompensa (`+3`: `suprimentos_culinaria`, `suprimentos_magia`, `suprimentos_espaco`)**. Cobre todas as `14` trilhas de `EXPANSION.md` §5 com textos didáticos, busca JEI, checklists honestos e zero referências a mods rejeitados.
- **Decisão editorial honesta:** respeitando a regra de *"números são metas orientativas, não quotas; não gerar quests vazias"*, a Fase 11 entrega `554` quests densas em `67` capítulos (dentro da faixa orientativa de 50–70 capítulos) com `689` referências de itens reais verificadas contra os dumps `dist/p5`, `dist/p9` e `dist/p10`.

### Evidências desta rodada

- **Auditorias e pacotes:** `generate_progression.py`, `audit_progression.py` (`0` erros, `689` refs de itens, `230/230` quests e `14/14` links preservados, `0` sobreposições), `audit_structures.py` (`0` erros) e `tests/release.py` (`OK: três perfis reproduzíveis, separação cliente/servidor e backup`).
- **Servidor dedicado (`dist/p11/server_final.log`):** `Done (12.420s)`, **`FTB Quests: Loaded 10 chapter groups, 67 chapters, 554 quests, 7 reward tables`** (`0` erros), `Chapters: 9 datapack stage definitions`, CPU processo `18%`, `exit 0`.
- **Cliente gráfico isolado Apple M5 (`dist/p11/client_core.log`, `340` JARs, `-Xms2G -Xmx9G -XX:+UseStringDeduplication`):** `GL info: Apple M5`, `Every Compat: 31.210 (44,38%)`, `TextureAtlas: 16384×8192×4`, `KubeJS` startup/client/server `0` erros/warnings, **`FTB Quests: Loaded 10 chapter groups, 67 chapters, 554 quests, 7 reward tables` (`0` WARN, `0` ERROR)**, **`PECore: Registered 42 EMC values. (took 39 ms)`**, menu `~75s`, entrada no mundo `~169s`, **`Starting JEI took 1.819 minutes` (`~109s`)**, `0` OOM, `0` crashes, `0` erros de mixin, `0` processos Java residuais.

### Limitações conhecidas e próximas três ações (Fase 12)

- **Testes manuais pendentes:** amostragem visual em GUI dos 9 grupos/67 capítulos do FTB Quests (quebras de linha e legibilidade em resoluções menores) e teste cooperativo real com duas contas para recompensas de equipe/reconexão.
- **Próximas 3 ações (iniciar em nova sessão para Fase 12):**
  1. Preservar as `11` estruturas ampliadas e `5` schematics atuais e projetar o primeiro lote de novas estruturas modulares (`EXPANSION.md` §6: urbano, industrial, mar, Genesis e espaço) usando `tools/nbt_lib.py` e `tools/generate_structures.py`.
  2. Corrigir as referências pré-existentes `jurassicreborn:*` ausentes nas loot tables `ascension:chests/{dig_horn,dig_neck,park_*}` aproveitando a rodada de estruturas.
  3. Expandir a biblioteca Schematicannon e adicionar quests correspondentes preservando os `554` IDs atuais.

## 29/12/2026 — Fase 10 · Natureza, magia, decoração e qualidade de vida (`0.9.0`)

**Implementação concluída (candidata local `0.9.0`, sem commit automático e sem avançar para a Fase 11).** Todos os `226` mods da `0.8.0`, os `37` mods da Fase 9, as `10` eras, os `14` itens `ascension:*`, as `42` receitas de progressão anteriores, os `42` valores explícitos de EMC (`73` exclusões anteriores), as `202` quests anteriores e os `16` modelos estruturais foram preservados. Detalhes completos em [docs/phase10-world-magic-deco-qol.md](../docs/phase10-world-magic-deco-qol.md) e [docs/lista-de-mods.md](../docs/lista-de-mods.md).

### Entrega e decisões técnicas

- **Snapshot baseline `0.9.0`** preservado em `dist/p10/baseline-0.9.0/` e backup do mundo em `dist/p10/world-0.9.0-backup`.
- **Suporte a IDs CurseForge de 8 dígitos:** [tools/pack.py](../tools/pack.py) atualizado de `fid[:4]/int(fid[4:])` para `fid[:-3]/int(fid[-3:])`, compatível com IDs de 7 e 8 dígitos.
- **78 novos JARs integrados (`59` servidor+cliente / `19` cliente-only)** → `pack/lock.json` atualizado de `263` para **`341` mods** (`core`: `340/313`, `visual`: `341/313`, `fallback`: `339/312`). Inclui `MineColonies` (+ `Structurize`, `Domum Ornamentum`, `BlockUI`, `Multi-Piston`), `Serene Seasons` (+ `GlitchCore`), coleção `Let's Do` (`Farm & Charm`, `Bakery`, `Candlelight`, `Beachparty`, `Brewery`, `Camping`), `My Nether's`/`End's`/`Ocean's Delight`, `Ecologics`, `Friends&Foes`, `Critters and Companions` (+ `YACL`), `Animal Feeding Trough`, `Redomesticate`, `Ars` addons (`Creo`, `Énergistique`, `Additions`, `Elemental`), `Cataclysm: Spellbooks` (+ `Ace's Spell Utils`, `AzureLib`), `Reliquary`, `Nature's Aura`, `Ice and Fire CE` (+ `Uranus`, `Jupiter`), `Botania Revived`, `The Bumblezone`, `The Undergarden`, `Deep Aether`, `YUNG's Bridges`/`Extras`, `MrCrayfish's Furniture: Refurbished` (+ `Framework`), `Macaw's Holidays`, `Decorative Blocks Reborn`, `Supplementaries Squared`, `Simply Light`, `Additional Lights`, `Lightman's Currency`, `Exposure`, `Simple Voice Chat`, `AmbientSounds` (+ `CreativeCore`), `Sound Physics Remastered`, `Falling Leaves`, `Particular Reforged`, `Visuality: Reforged`, `Snow! Real Magic!` (+ `Kiwi`), `Better Advancements`, `Advancement Plaques` (+ `Iceberg`, `Prism`), `BetterF3`, `Inventory Profiles Next` (+ `libIPN`), `Crafting Tweaks`, `Shulker Box Tooltip`, `JER`, `JEP`, `JEBr` (cliente-only), `JEI Integration: Reborn`, `FancyMenu` (+ `Konkrete`, `Melody`), `FTB Backups 2` (+ `PolyLib`), `FTB Filter System` e `FTB Ranks`.
- **19 candidatos rejeitados/substituídos na Fase 10** (`38` no total em `pack/catalog.json`):
  - **`Hexerei 0.5.0.3`:** removido após crash `ServerHangWatchdog` (`>60s`) em `WoodcutterRecipes.createRecipes()` iterando sobre `82.785` receitas na inicialização (sem config nem release 1.21.1 mais recente).
  - **`MineJurassic: Hammond's Legacy 1.1.0`:** removido por bloat extremo (`355 MB`), texturas `526×526` degradando mipmaps (`2 → 1`), caminhos inválidos de personagens protegidos e pressão sobre o atlas Metal (`16384×16384`).
  - Demais indisponíveis/substituídos/omitidos: `Dynamic Trees`, `Delightful`, `Untamed Wilds`, `Better Animals Plus`, `Domestication Innovation` (`Redomesticate`), `Blood Magic` (`Neo Vitae`), `Blue Skies`, `Aether: Lost Content` (`Deep Aether`), `YUNG's Better Caves`, `LittleTiles`, `Chisels & Bits`, `BlockCarpentry`, `ArchitectureCraft`, `Camera Mod`, `Effective` (`Particular`/`Visuality`), `EMI` e `Better Loading Screen`.
- **Poda cirúrgica do `Every Compat`:** criados [everycomp-hazardous.toml](../pack/config/everycomp-hazardous.toml) (blacklist pré-registro apenas para tipos/módulos cruzados da Fase 10) e [everycomp-entries.toml](../pack/config/everycomp-entries.toml) (`142` entradas dinâmicas desativadas). Preservados 100% dos blocos de `0.8.0` e Fase 9; todos os mods novos mantêm 100% de seus blocos nativos. Blocos compat caíram de `53.327` (`57,55%`) para **`31.210` (`44,38%`)**, atlas voltou de `16384×16384` para **`16384×8192`** e cache caiu de `2,0 GB` para **`1,2 GB`**.
- **Configs de balanceamento, privacidade e segurança:** `sereneseasons/fertility.toml` (`out_of_season_crop_behavior = 0`, `underground_fertility_level = 64`), `voicechat/voicechat-server.properties` (UDP `24454`, `allow_recording=false`, `force_voice_chat=false`), `iceandfire/iaf-common.json` (todo griefing/explosão/quebra de barco `false`, `dangerousDistanceLimit = 1500.0`) e `ftbbackups2.json` (ZIP a cada 2h, máx `3`, `only_if_players_been_online=true`, `minimum_free_space=2048`).
- **Progressão, EMC, receitas e quests:** `+16` itens opcionais gateados em [eras.json](../pack/progression/eras.json) (Eras IV `+2`, V `+5`, VI `+5`, VIII `+4`) e `+20` exclusões de EMC (incluindo moedas `lightmanscurrency:*`) → **`93` exclusões, `42` valores permitidos** (`135` entradas em `custom_emc.json`). `+4` receitas opcionais em [01_ascension_progression.js](../pack/kubejs/server_scripts/01_ascension_progression.js) (`starbuncle_wheel`, `me_source_jar`, `botania:terra_plate`, `reliquary:alkahestry_tome`) → **`46` receitas de progressão**. `+3` capítulos didáticos PT-BR em [group_05_06_space_world_magic.py](../tools/questbook_data/group_05_06_space_world_magic.py) → **`33` capítulos, `230` quests acíclicas, `14` links e `4` reward tables**. `tools/audit_progression.py` atualizado para carregar `dist/p10/dumps/p10_items.json`.

### Evidências desta rodada

- **Auditorias e release:** `pack.py check` nos 3 perfis, `generate_progression.py`, `audit_progression.py` (`0` erros, `388` refs de itens, `93` exclusões EMC), `audit_structures.py` (`0` erros) e `tests/release.py` (`OK: três perfis reproduzíveis, separação cliente/servidor e backup` — pacotes `project-ascension-0.9.0-{core,visual,fallback}.{mrpack,-server.zip}` + `SHA256-*.txt`).
- **Servidor dedicado (`dist/p10/server_final.log`, `server_reopen.log`, `server_pruned2.log`):**
  - `server_final.log` (`exit 0`): `Done (21.119s)`, `81.489` receitas (pré-poda), `KubeJS` 3/3 scripts (`0` erros, `0` falhas), `spark` **`20.0, 20.0, 20.0, 20.0, 20.0` TPS**, `10/10` blocos Fase 10 colocados.
  - `server_reopen.log` (`exit 0`): `Done (22.528s)`, **`10/10` blocos persistidos (`Test passed`)**.
  - `server_pruned2.log` (`exit 0`, pós-poda `Every Compat` + remoção `MineJurassic`): `Every Compat` **`31.210` (`44,38%`)**, `71.259` receitas, **`Done (12.239s)`**, `33` capítulos / `230` quests, CPU processo `19%`.
- **Cliente gráfico isolado Apple M5 (`dist/p10/client_core.log`, `dist/0.9.0-core/client`, `340` JARs, `-Xms2G -Xmx9G -XX:+UseStringDeduplication`):**
  - `GL info: Apple M5 GL version 4.1 Metal - 91.7, Apple`; **`Every Compat`: `31.210` blocos compat (`44,38%`)**; **`TextureAtlas`: `16384×8192×4`**; cache `1,2 GB`.
  - `KubeJS` startup/client/server: `0` erros e `0` warnings (`72.186` receitas carregadas, `0` falhas); `Chapters`: `9` estágios; `FTB Quests`: `7` grupos, `33` capítulos, `230` quests, `4` reward tables; **`PECore`: `Registered 42 EMC values. (took 44 ms)`**.
  - Menu (`SoundEngine`): `~103s` · Entrada no mundo: `~206s` · **`Starting JEI took 1.920 minutes` (`~115s`)**.
  - **`17/17` mods P10 chave confirmados carregados**; `0` `OutOfMemoryError`, `0` `CrashReport`, `0` `FATAL`, `0` erros mixin; `0` processos Java residuais.

### Limitações conhecidas e próximas três ações (Fase 11)

- **Avisos de terceiros não bloqueantes:** integração PostInit `PneumaticCraft`/`Botania Revived`, 2 receitas Botania em `Re:Avaritia`, typo `dragonegg_amythest` no `JEBr`, avisos menores de sprite/path em `MineColonies`/`IPN`/`BetterF3`, `BaseHelmet` no `justdirethings` e pré-existentes (`garnished`/`create`, `Sable`/`Copycats`, loot tables `ascension:chests/{dig_*,park_*}` com IDs `jurassicreborn:*` ausentes).
- **Testes manuais pendentes:** colônia ativa `MineColonies`, áudio/UDP `24454` do `Simple Voice Chat`, fotos `Exposure`, visual `FancyMenu`, lojas `Lightman's Currency`, dimensões `The Bumblezone`/`The Undergarden`/`Deep Aether`, Windows e importação gráfica Prism.
- **Próximas 3 ações (iniciar em nova sessão para Fase 11):**
  1. Expandir `tools/questbook_data/` para a **Fase 11** (`EXPANSION.md` §5: trilhas didáticas completas de Create, Mekanism, MI, Oritech, AE2/RS, espaço, exploração, magia, genética, agricultura/colônias e endgame) preservando as `230` quests existentes e seus IDs 64-bit.
  2. Reconciliar quests de mods aceitos/substituídos nas Fases 9 e 10 (e corrigir referências `jurassicreborn:*` nas loot tables `dig_*`/`park_*` quando oportuno).
  3. Validar DAG completo, IDs reais contra `dist/p5`+`p9`+`p10`, recompensas e carregamento FTB em lote.

## 29/12/2026 — Fase 9 · Expansão tecnológica (`0.9.0`)

**Implementação concluída (candidata local `0.9.0`, sem commit automático e sem avançar para a Fase 10).** Todos os `226` mods, `10` eras, `14` itens `ascension:*`, `37` receitas da Fase 7, `42` valores explícitos de EMC (`53` exclusões originais), `185` quests originais e `16` modelos estruturais (`11` estruturas + `5` schematics) da `0.8.0` foram preservados. Detalhes completos, matriz de candidatos e comparativo de desempenho em [docs/phase9-tech-expansion.md](../docs/phase9-tech-expansion.md) e [docs/lista-de-mods.md](../docs/lista-de-mods.md).

### Entrega e decisões técnicas

- **Snapshot baseline `0.8.0`** preservado em `dist/p9/baseline-0.8.0/` (`lock.json`, `catalog.json`, `eras.json`, `manifest.json`, `SHA256-*.txt`) e backup do mundo em `dist/p9/world-0.8.0-backup`.
- **37 novos JARs integrados (`24` Modrinth + `13` CurseForge)** → `pack/lock.json` atualizado para **`263` mods** (`core`: `262/254`, `visual`: `263/254`, `fallback`: `261/253`), com `0` colisões de `modId` e `0` dependências obrigatórias ausentes:
  - **P0 (8):** Flux Networks `8.0.0`, LaserIO `1.9.11`, Just Dire Things `1.5.7`, Advanced Generators Reforged `1.7.0.4` (MIT, CurseForge `9839313` — selecionada em vez de `1.7.0.5`/`10285238` de 8 dígitos para preservar `tools/pack.py` intacto), Productive Metalworks `1.15.1`, Mekanism: More Machine `1.4.3`, Applied Mekanistics `1.6.3`, Building Gadgets 2 `21.1.1`.
  - **P1/P2 (29):** QuarryPlus `21.1.171` + ScalableCatsForce `3.7.1-build-11`, More Mekanism Processing `6.4`, Entangled `1.4.1`, Industrial Foregoing: Souls `1.10.7` (beta), Wireless Chargers `1.1.0`, RFTools Utility `7.0.17` (beta), MFFS `5.4.44`, Tesseract `1.0.41`, Ender Storage `2.13.0.191`, AE2 Wireless Terminals `19.6.1`, ME Requester `1.5.1`, AE2 Import Export Card `1.9.1`, AE2 Network Analyser `2.1.6`, MEGA Cells `4.11.0`, AE2 Things `1.4.2-beta`, RS Curios Integration `1.0.0`, RS JEI Integration `1.1.0`, Cable Tiers `0.7.1`, Universal Grid `0.3.3`, Refined Types `0.3.2`, Modular Bees `3.4`, Energy Meter `0.6.0`, Trash Cans `1.1.3`, TrashSlot `21.1.11`, Every Mining Dimension `2.0.0`, Compact Machines `7.0.81`, Modular Machinery Reborn `3.0.27` + ExperienceLib `1.2.1`.
- **7 candidatos rejeitados/substituídos** registrados em `pack/catalog.json`: Mining Gadgets, Advanced Mining Dimension (substituído por Every Mining Dimension), Advanced Generators original bdew (substituído por Reforged), Construction Wand, Modular Powersuits, Simply Jetpacks 2 e Expanded AE.
- **Progressão e EMC:** `+20` itens gateados em [pack/progression/eras.json](../pack/progression/eras.json) (Era IV `+4`, Era V `+9`, Era VI `+4`, Era VIII `+3`) e **`+20` exclusões explícitas de EMC** (`53` → `73` em `pack/config/ProjectE/custom_emc.json`), mantendo exatos `42` valores permitidos no ProjectE.
- **Receitas interoperáveis KubeJS:** `+5` receitas adicionadas em [01_ascension_progression.js](../pack/kubejs/server_scripts/01_ascension_progression.js) (`flux_controller`, `entangled:block`, `tesseract:tesseract`, `soul_laser_base`, `quarryplus:quarry`), preservando as `37` originais (`42` receitas de progressão / `43` adicionadas no total).
- **Configs de balanceamento/TPS:** `pack/config/fluxnetworks-server.toml` (`enableChunkLoading = false`), `pack/config/industrialforegoingsouls/industrialforegoing-souls-machines.toml` (`ACCELERATION_TICK = 2`, `ENTITIES_ACCELERATION_TICK = 2`, `BLOCK_ACCELERATION_TICK = 2`) e `pack/config/justdirethings-server.toml` (`minimum_machine_tick_speed = 4`).
- **Quests PT-BR:** `+2` capítulos didáticos em [group_04_tech.py](../tools/questbook_data/group_04_tech.py) (`tech_p9_redes_logistica` e `tech_p9_industria_ae_rs`) → **`7` grupos, `30` capítulos, `202` quests, `14` links e `4` reward tables**. `tools/audit_progression.py` atualizado para carregar `dist/p9/dumps/p9_items.json` (`2.233` IDs em `34` namespaces).

### Evidências desta rodada

- **Auditorias e release:** `tools/generate_progression.py`, `tools/audit_progression.py` (`0` erros), `tools/audit_structures.py` (`0` erros) e `tests/release.py` (três perfis `0.9.0` reproduzíveis `.mrpack` + `-server.zip` + `SHA256-*.txt`) aprovados.
- **Servidor dedicado (`dist/p9/server_final.log` e `dist/p9/server_reopen.log`):** `Done (14.868s)` / reabertura `Done (11.716s)`; `63.310` receitas no `RecipeManager` (`62.533` vistas pelo KubeJS, `0` falhas); `9` estágios no Chapters; `30` capítulos / `202` quests no FTB Quests; `PECore: Registered 42 EMC values. (took 53 ms)`; `10/10` blocos novos colocados e confirmados na reabertura (`Test passed`); `spark tps` estável `*20.0, *20.0` (10s: min/med/p95/max `4.6/7.5/10.8/25.6 ms`, CPU processo `6%`). O erro pré-existente `productivebees:centrifuge/modularbees/honeycomb_imperial` foi resolvido pela inclusão do `Modular Bees`.
- **Cliente gráfico isolado Apple M5 (`dist/p9/client_core.log`, `dist/0.9.0-core/client`, `-Xms2G -Xmx9G -XX:+UseStringDeduplication`):** `GL info: Apple M5 GL version 4.1 Metal - 91.7, Apple`; `KubeJS` startup/client/server com `0` erros e `0` warnings; `Sound engine started` em `~85 s`; `PECore: Registered 42 EMC values. (took 39 ms)`; entrada em `Ascension_090_test` em `~178 s`; **`Starting JEI took 1.202 minutes` (`~72 s`, mais rápido que `1.487 min` da `0.8.0`)**; `0` `OutOfMemoryError`, `0` crashes e `0` erros de mixin (incluindo `modular_machinery_reborn` com `Athena`). Perfil pessoal do CurseForge não foi tocado.

### Limitações conhecidas e próximas três ações (Fase 10)

- **Avisos de terceiros / pré-existentes:** avisos menores do QuarryPlus (`elecArmor_layer_1.png`), Veil/EnderStorage (`starfield.{vsh,fsh}`), `moremekanismprocessing` (minérios opcionais ausentes) e erros pré-existentes de `garnished`/`create` e `Sable`/`Copycats`. Também foi identificado nos logs erro pré-existente de parse nas loot tables `ascension:chests/{dig_horn,dig_neck,park_giants,park_swamp,park_canyon,park_raptors}` (referências `jurassicreborn:*` ausentes, oriundas das revisões pós-0.8.0 e não alteradas pela Fase 9).
- **Testes manuais pendentes:** GUIs interativas (Flux Networks, AE2/RS2 wireless terminals, Ender Storage, Tesseract), interior do Compact Machines, prévia do Building Gadgets 2, aceleração IF Souls/Just Dire Things em carga sustentada, cooperativo com duas contas e Windows/Prism.
- **Próximas 3 ações (iniciar em nova sessão para Fase 10):**
  1. Verificar disponibilidade e compatibilidade dos candidatos da **Fase 10** (`EXPANSION.md` §4: natureza, magia, decoração e QoL) sem duplicar `Regions Unexplored` ou `Jurassic Reborn`.
  2. Integrar lotes aprovados em `pack/catalog.json` / `pack/lock.json`, preservando `0.9.0` e monitorando RAM/JEI no Apple M5.
  3. Reavaliar e corrigir em lote apropriado as referências `jurassicreborn:*` ausentes nas loot tables de `dig_*`/`park_*`.

## Complexo de Pesquisa Abandonado

- A estrutura `ascension:field_lab` passou de 11 × 7 × 9 para 91 × 24 × 73 blocos (X, Y, Z). O laboratório original virou posto de entrada. O prédio central reúne mineralogia, botânica, óptica, eletrônica, arquivo e rádio. Uma passarela envidraçada leva aos alojamentos com oito camas e refeitório. Duas estufas e uma ala de experimentos com tanques e prensas completam o campus. Geração em seis biomas abertos.
- Quatorze baús com tabelas distintas. A chance original de chip de telemetria fica no posto de entrada. A análise do NBT verificou apoios e tampas livres, acesso aos 14 baús e travessia da passarela com cada uma das duas subidas bloqueada separadamente.
- Auditoria de estruturas e testes de distribuição dos três perfis aprovados. O visualizador abre no complexo e permite isolar o térreo e o andar superior. Texturas encontradas para os 181 IDs do catálogo. Testadas em canvas simulado as 16 construções e as vistas do complexo e do bunker.
- Dezesseis arquivos instalados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Versão anterior em dist/field/before. Pendente verificar em jogo o terreno, os cultivos e o loot em regiões novas com `/locate structure ascension:field_lab`.

## Complexo Industrial Subterrâneo Abandonado

- A estrutura `ascension:industrial_bunker` passou de 13 × 8 × 13 para 79 × 36 × 59 blocos (X, Y, Z). O bunker original serve de portaria. Uma segunda entrada dá acesso ao poço de emergência. Geração em seis biomas abertos, com o piso da portaria na altura do terreno e galerias fechadas sob a superfície.
- Doze salas em três subsolos ligados por escadaria, túneis e poço de serviço. Amarelo indica segurança, arquivo, alojamento e suprimentos. Laranja indica produção, oficina, carga e despacho. Ciano indica turbinas, controle elétrico, bombas e refrigeração. O maquinário é cenográfico. Dois baús originais e doze novos com tabelas temáticas.
- A análise do NBT identificou e permitiu corrigir a altura livre sobre a escadaria. O teste final alcançou os 14 baús de cada entrada e da portaria com o poço secundário bloqueado. Conferidos apoios das escadas, tampas e continuidade da vedação subterrânea. Auditoria de estruturas e testes dos três perfis aprovados.
- O visualizador abre no subsolo de produção e permite isolar os três andares, a superfície ou o conjunto completo. As cinco vistas e a seleção dos 16 modelos foram testadas em canvas simulado. Texturas encontradas para os 175 IDs do catálogo.
- Quinze arquivos atualizados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Cópia anterior em dist/bunker/before. Pendente em jogo verificar relevo, cavernas, abertura das portas e sorteios em regiões novas com `/locate structure ascension:industrial_bunker`.

## Base Marciana Abandonada

- A estrutura `ascension:mars_colony_outpost` passou de 13 × 8 × 13 para 99 × 30 × 75 blocos (X, Y, Z). O posto original integra uma base com dois laboratórios ligados por galeria envidraçada, alojamento com seis beliches, duas estufas, seis conjuntos solares, dois veículos e área de lançamento com torre e tanques. Beliches, veículos e painéis são cenográficos.
- O baú original mantém a chance de amostra marciana e chip de telemetria. Onze tabelas novas incluem uma plataforma `ad_astra:launch_pad` garantida no topo da torre, destinada à marca branca de 3 × 3. O teste estático confirmou espaço vertical acima da marca, rotas entre as quatro bordas e os doze baús, apoios e tampas livres.
- Auditoria das estruturas e testes dos três perfis aprovados. O visualizador abre em Marte, com texturas para os 174 IDs do catálogo. Abertura, zoom, giro e cinco cortes testados em canvas simulado.
- Treze arquivos atualizados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Cópia anterior em dist/mars/before. Pendente em jogo conferir terreno, comportamento das plantações, acesso, loot e instalação da plataforma. Em Marte, usar `/locate structure ascension:mars_colony_outpost`.

## Nave Lunar Acidentada

- A estrutura `ascension:lunar_crashed_probe` passou de 11 × 6 × 11 para 93 × 25 × 69 blocos (X, Y, Z), incluindo a cratera. O impacto separou a popa da seção de comando. Há três motores na popa, um motor arrancado, fragmentos de painéis, compartimento de carga e laboratórios de geologia e criogenia. A nave é um cenário estático em `ad_astra:lunar_wastelands`.
- A sonda original mantém a única tabela com a chance de amostra lunar e chip de telemetria. Nove novos baús têm recompensas temáticas. A análise do NBT verificou rotas entre as quatro bordas e os dez baús, apoios e espaço sobre as tampas.
- Auditoria das estruturas e testes de distribuição dos três perfis aprovados. O visualizador abre na nave e encontrou texturas para os 168 IDs do catálogo. Abertura, zoom, rotação e cinco cortes testados em canvas simulado.
- Onze arquivos instalados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Cópia anterior em dist/lunar/before. Pendente em jogo conferir encaixe da cratera, travessia na gravidade lunar e loot em regiões novas. Na Lua, usar `/locate structure ascension:lunar_crashed_probe`.

## Parque de Dinossauros Abandonado

- A estrutura `ascension:genesis_research_paddock` passou de 15 × 8 × 15 para 97 × 22 × 81 blocos (X, Y, Z). O parque aparece em seis biomas abertos. O recinto original virou quarentena entre os laboratórios de botânica e veterinária. Quatro habitats têm cercas rompidas e quatro torres ligadas por uma passarela. O parque conta a história da fuga com rastros, um veículo abandonado e fósseis, sem gerar entidades.
- Doze baús. O pasto, a mata, o pântano e o cânion garantem respectivamente uma vértebra caudal de apatossauro, uma garra de velociraptor, um dente de espinossauro e um de estegossauro do Jurassic Reborn. A tabela original permanece no mirante de quarentena.
- A análise do NBT encontrou acesso aos doze baús desde a entrada sul e espaço sobre as tampas. Conferidas as quatro tabelas de fósseis. Auditoria das estruturas e testes dos três perfis aprovados. O visualizador abre no parque, com texturas para os 162 IDs do catálogo. Zoom, giro e cinco cortes testados com canvas simulado.
- Quatorze arquivos instalados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Versão anterior em dist/park/before. Pendente em jogo conferir o encaixe no terreno, acessos e sorteios em regiões novas com `/locate structure ascension:genesis_research_paddock`.

## Complexo Paleontológico Abandonado

- A estrutura `ascension:genesis_digsite_lab` passou de 15 × 7 × 13 para 89 × 21 × 65 blocos (X, Y, Z). Gera em desertos, savanas, planícies e pradarias do Regions Unexplored. Duas escavações em degraus exibem esqueletos de braquiossauro e tricerátops. A trincheira de âmbar e a tenda originais integram o conjunto com dois laboratórios, três novas tendas, escavadeira, pórtico e esteira cenográficos.
- Onze baús, incluindo o saque original de Genesis. Cada escavação principal garante uma peça do Jurassic Reborn da respectiva espécie. O NBT contém dois esqueletos contínuos de 188 e 99 blocos. A análise de caminhos a partir da entrada sul alcançou os onze baús com espaço para abrir as tampas.
- Auditoria das estruturas e testes dos três pacotes aprovados. O visualizador abre em vista elevada sobre as fossas, com texturas para os 150 IDs do catálogo. Zoom, rotação e cinco cortes verificados em canvas simulado.
- Treze arquivos instalados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Versão anterior em dist/dig/before. Pendente em jogo conferir relevo, acesso à escavadeira e sorteios em áreas novas com `/locate structure ascension:genesis_digsite_lab`.

## Base de Pesquisa Abissal Abandonada

- A estrutura `ascension:abyssal_research_station` passou de 13 × 8 × 13 para 83 × 18 × 73 blocos (X, Y, Z). Sete módulos ligados por oito galerias envidraçadas incluem o núcleo original, dois laboratórios, sonar e arquivo, alojamento com oito camas, bombas e acesso às docas. Duas baías inundadas com iluminação e antecâmaras de portas duplas recebem submarinos.
- Geração limitada a três biomas oceânicos profundos com altura relativa ao fundo, sem elevação artificial do terreno e com `liquid_settings` definido como `ignore_waterlogging`. A tabela especial original continua em um único baú. Outros nove usam tabelas temáticas.
- A análise do NBT encontrou rotas até todos os dez baús a partir de ambas as entradas e nenhuma abertura direta para água nos interiores secos. Auditoria de estruturas e testes dos três pacotes aprovados. O visualizador abre na base, oculta a água das baías para mostrar os acessos e carregou referências de textura para 140 IDs. Zoom, giro e cinco cortes testados em canvas simulado.
- Doze arquivos instalados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Cópia anterior em dist/abyss/before. Pendente no jogo verificar relevo e profundidade, entrada com submarino, comportamento da água e sorteios. Usar `/locate structure ascension:abyssal_research_station` em áreas novas.

## Plataforma de Petróleo Abandonada

- A estrutura `ascension:ocean_platform` passou de 13 × 11 × 13 para 75 × 48 × 59 blocos (X, Y, Z). O cais reaproveita a plataforma antiga. Duas torres escaláveis, tubulações rompidas, tanques, oficina, refeitório, sala de controle, oito camas no alojamento e heliponto com balizamento compõem o complexo. Os equipamentos industriais são cenográficos.
- O cais mantém a tabela original e nove tabelas novas distribuem suprimentos pelas áreas de exploração. Na análise do NBT, as duas entradas pelo mar dão acesso aos dez baús com tampas livres. Verificados os apoios das escadas e das nove camas, incluindo a do cais.
- Auditoria das estruturas e testes de distribuição aprovados. O visualizador abre na plataforma com mar ilustrativo e encontrou texturas para os 132 IDs do catálogo. Abertura, zoom, rotação e cinco cortes verificados em canvas simulado.
- Onze arquivos instalados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Cópia anterior em dist/rig/before. Pendente conferir geração na água, escalada e sorteios em jogo. Em regiões novas, localizar com `/locate structure ascension:ocean_platform`.

## Porto Abandonado

- Nova estrutura oceânica `ascension:abandoned_port` de 85 × 27 × 61 blocos (X, Y, Z). A doca do Create também serve de alfândega no porto. A versão gerada inclui dois armazéns, três píeres, dois guindastes, doze contêineres contando o embarcado, um cargueiro e um pesqueiro. Navios e guindastes são estáticos.
- Dez tabelas temáticas de loot. A análise do NBT encontrou caminhos das três escadas de desembarque até os dez baús, espaço para abrir as tampas e cascos fechados ao redor dos porões na linha submersa.
- O visualizador abre no porto, com superfície do mar ilustrativa e descarte de faces ocultas. Cobertura de texturas para 129 IDs e teste com canvas simulado das 16 construções. Auditoria de estruturas e testes de distribuição dos três perfis aprovados.
- Quinze arquivos novos instalados e conferidos no Core do CurseForge e na cópia local. Pendente conferir altura do cais, entrada de água, acesso e loot em jogo, em regiões novas. Para localizar com comandos, usar `/locate structure ascension:abandoned_port`.

## Estação Ferroviária Abandonada

- A estrutura `ascension:rail_depot` passou de 15 × 8 × 11 para 77 × 20 × 43 blocos (X, Y, Z). Integra a antiga sala de despacho, bilheteria com relógio, três plataformas com passarela e três linhas em biomas abertos. A locomotiva e os quatro vagões são cenários estáticos com interiores acessíveis.
- Oito baús usam a tabela de despacho existente e sete tabelas temáticas. No NBT, a verificação de acesso a partir da borda oeste alcançou os oito baús e os três desembarques da passarela. Conferidos o espaço das tampas e os 231 trilhos apoiados.
- A auditoria das estruturas e os testes dos três pacotes passaram. Na revisão da estação, o visualizador passou a abrir nela, com texturas para os 124 tipos de bloco do catálogo e orientação corrigida dos trilhos. Abertura, zoom e corte testados em canvas simulado.
- Dez arquivos instalados e conferidos em cada cópia Core (CurseForge e dist/0.8.0-core/client). Backup em dist/station/before. Pendente conferir em jogo o terreno nas regiões novas, o sorteio do loot e o comportamento dos trilhos após geração.

## Aeroporto abandonado

- O ID de geração `ascension:aeronautics_hangar` passa a colocar um aeroporto de 73 × 21 × 43 blocos em seis biomas de terreno aberto. O conjunto incorpora os dois hangares com avarias, pista 09/27, terminal, torre e aeronave abandonada. A planta independente do Create continua disponível para impressão.
- Cinco baús usam tabelas distintas de peças aeronáuticas, oficina, bagagens, navegação e carga. A auditoria agora verifica todas as tabelas referenciadas no manifesto. O teste estático percorreu os cinco acessos a partir da pista e conferiu o espaço sobre as tampas.
- O visualizador abre no aeroporto com zoom centrado no cursor e deslocamento por Shift e arraste. A geração encontrou texturas para os 115 IDs do catálogo. Vista inicial, zoom e corte testados com canvas simulado.
- Auditoria de estruturas e testes de distribuição aprovados. Sete arquivos conferidos em cada cópia Core, no CurseForge e em dist/0.8.0-core/client. Backup anterior em dist/airport/before.
- Pendente em jogo — confirmar terreno e rotações em regiões novas, acesso à torre e sorteios dos baús.

## Visualizador com texturas locais

- O visualizador usa as texturas do Minecraft 1.21.1 e dos mods do perfil Core. A geração local encontrou texturas para os 104 IDs de bloco usados nas 15 construções. O HTML gerado fica em `dist/visualizador/index.html`.
- O visualizador simplifica a geometria, a seleção de texturas por face e a iluminação. A confirmação visual com o renderizador do Minecraft continua pendente.

## 29/12/2026 — Revisão das construções da 0.8.0

- Regeneradas as dez estruturas do mundo e os cinco projetos do Create com as dimensões e identificadores existentes. A revisão inclui treliças e pistas iluminadas, cúpula submarina, guindastes, escavação com costelas expostas, mirante, painéis solares, varanda e chaminé. Removidos pisos internos que obstruíam a passagem e adicionadas escadas de acesso ao bunker e à plataforma. Os materiais exigidos pelos projetos mudaram. As tabelas de saque e as regras de geração foram preservadas.
- O comando `python3 tools/visualizador/build.py` gera `dist/visualizador/index.html` para inspeção offline dos arquivos NBT, com rotação, zoom, corte por camada e formas e cores aproximadas.
- `python3 tools/audit_structures.py` passou nos 15 modelos. Verificados os apoios de lanternas e portas e o espaço acima dos baús nos NBT. O teste do visualizador com canvas simulado percorreu os 15 modelos em duas vistas. `python3 tests/release.py` regenerou e validou os três perfis e os pacotes de servidor.
- Atualizados e conferidos os 15 NBT originais do perfil isolado Project Ascension 0.8.0 Core no CurseForge e da cópia local em `dist/0.8.0-core/client`. Originais preservados em `dist/visualizador/backup`. Nenhum mundo foi editado.
- **Pendente em jogo** — conferir encaixe no terreno, acessos, iluminação e impressão no Schematicannon. Reiniciar o jogo e usar áreas ainda não geradas ou um mundo novo para ver as estruturas revisadas. As construções já colocadas permanecem como estavam.

## 29/12/2026 — Fase 8 · QA e release

**Implementação concluída. Candidata local 0.8.0, sem publicação.** A base das fases anteriores ficou no commit `5e889fc` e os arquivos de distribuição e testes em `e3e92d2`, com ajustes de memória em `281089a`. Os 226 mods e as decisões de progressão da fase 7 foram preservados. A validação abrange os cenários abaixo. O aceite cooperativo continua pendente.

### Entrega

- [Guia do jogador](../README.md), [manual do servidor](../SERVIDOR.md), [changelog](../CHANGELOG.md) e [matriz de versões, evidências e limitações](../docs/phase8-qa.md).
- [Empacotador](../tools/pack.py) com exportações determinísticas. Em `dist/`, cada perfil tem `project-ascension-0.8.0-PERFIL.mrpack`, `project-ascension-0.8.0-PERFIL-server.zip`, `server-lock-PERFIL.json` e `SHA256-PERFIL.txt`. Core tem 225/217 mods, visual 226/217 e fallback 224/216 (cliente/servidor). O ZIP de servidor inclui [instalador](../tools/install_server.py), [backup](../tools/backup.py), configurações, scripts e manuais. Os pacotes excluem JARs, EULA, saves e scripts de auditoria.
- O servidor padrão usa 127.0.0.1, autenticação online, whitelist obrigatória, quatro vagas e PvP desligado. Mantidos FTB Teams, 150 claims e 12 chunks ativos como limites base. O perfil visual usa o esquema 6 observado no Distant Horizons 3.5.0, com 64 chunks de LOD, geração distante e atualização automática desligadas. Fallback dispensa SSRD e DH.
- A opção `--versioned` cria uma instância por versão e perfil. Aproveita JARs locais após verificar hashes. Evita misturar as configurações de teste anteriores com a instalação entregue.

### Evidências desta rodada

- Mac Apple M5, ARM64, Java 21.0.13.1, NeoForge 21.1.269, Minecraft 1.21.1, Python 3.14.7. `python3 tests/release.py` produziu duas vezes os três pares de arquivos e conferiu os índices, conteúdo, lados, hashes e recusa de sobrescrita dos backups. Repetido em árvore limpa extraída por `git archive 281089a`. Os três arquivos de checksums coincidiram byte a byte com os da área de trabalho.
- `python3 tools/audit_progression.py` e `python3 tools/audit_structures.py` passaram inclusive na árvore limpa. Dez eras, 185 missões sem ciclos, 28 capítulos, 53 exclusões explícitas de EMC, dez estruturas e cinco schematics. A verificação das seis montagens finais continua registrada na fase 7, sem alterações nas receitas.
- `python3 tools/pack.py prepare client --versioned` e `python3 tools/pack.py verify client --versioned` passaram para core. Os hashes e tamanhos dos JARs dos clientes visual e fallback também foram conferidos contra o lock. No ZIP core extraído, `python3 tools/install_server.py --verify` e o instalador em modo normal reconheceram 217 JARs, o instalador oficial e uma instalação NeoForge já preparada.
- Backup offline real com `python3 tools/backup.py save dist/core/server dist/p8/world.zip` e `python3 tools/backup.py restore dist/p8/reopen dist/p8/world.zip`. Comparação recursiva do mundo sem diferenças, desconsiderando `session.lock` e `.DS_Store`. Sem alterações no mundo original. A cópia QA8 abriu na instância dedicada autorizada, com configurações e scripts extraídos do ZIP core. O console registrou `Done (14.149s)`, 60.031 receitas, nove estágios e 185 missões. Consultas confirmaram NASA Workbench, DNA Extractor, foguete Tier 1 e anquilossauro. `sable info @l` encontrou o veículo salvo. `save-all flush` e `stop` salvaram todas as dimensões, saída 0. As configurações de desenvolvimento foram recolocadas após a execução. Evidências locais em `dist/p8/server.log` e `dist/p8/runtime/`.
- Cliente gráfico core em cópia isolada de QA8, usando os recursos locais do launcher de desenvolvimento. O primeiro limite de 210 s interrompeu o carregamento. A repetição com 8 GiB de heap produziu `OutOfMemoryError: Java heap space` (`dist/p8/oom.log`). A correção ativa modelos sob demanda do ModernFix e cache em disco do Every Compat somente nos clientes, sem remover mods. Com `-Xms2G -Xmx9G -XX:+UseStringDeduplication`, renderização 8 e simulação 5, o servidor integrado carregou as 185 missões e registrou a entrada às 02:51:15. O SSRD recebeu a solicitação de 64 chunks. Log local `dist/p8/solo.log`. A sessão de teste com UUID nulo produziu avisos do FTB Chunks. O teste terminou durante a indexação do JEI.
- Reabertura gráfica da mesma cópia solo com outro identificador de teste local, não nulo, às 02:54:14. FTB Teams carregou dados anteriores de uma equipe, FTB Quests carregou novamente 28 capítulos e 185 missões, sem repetição do aviso de UUID nulo. JEI concluiu a inicialização em 1,487 minuto (cerca de 89 s) às 02:55:47, sem novo erro de heap. Log em `dist/p8/client_p8.log`. O roteiro local encerrou o cliente por sinal após a verificação (JVM 143, roteiro 0). A validação de salvamento normal foi feita no dedicado. A troca de identidade de teste não valida reconexão de uma conta real ou progresso compartilhado.

### Limitações e próximas três ações

1. **Alta para cooperativo.** Sem segundo jogador disponível. Validar duas contas reais, Ultimine, claims, entrega de marco, reconexão, troca de equipe, permissões do veículo e loot individual conforme a matriz. Para jogar sem depender dessa validação, usar solo.
2. **Média para instalação e desempenho.** Importação no Prism, downloads do zero, Windows e voo com DH ainda não exercitados nesta versão. Usar preparação versionada se o launcher rejeitar uma origem. Aplicar os parâmetros do README e aguardar a indexação do JEI. No Mac de 16 GB, evitar servidor dedicado e cliente simultâneos. Verificar texturas e modelos sob demanda no percurso de teste.
3. **Média para cobertura de gameplay.** Fazer um percurso manual com veículo, mergulho, foguete e retorno, automação e conclusão. Os logs ainda mostram erros localizados de Garnished/Create, Sable/Copycats e três receitas de terceiros detalhadas na matriz. Evitar essas receitas e o bloco afetado. Sem comprovação de campanha integral ou de desempenho sustentado em bases grandes.

## 29/12/2026 — Fase 7 · Balanceamento e endgame

**Implementação concluída na versão `0.7.0-core`.** Mantidos os 226 mods do lock, Minecraft 1.21.1, NeoForge 21.1.269 e Java 21. O servidor confirmou as duas rotas finais e a devolução do Núcleo da Ascensão. A experiência de uma campanha completa ainda não foi medida. Fase 8 não iniciada.

### Decisões e alterações

- Em [eras.json](../pack/progression/eras.json), [gerador](../tools/generate_progression.py) e [configurações do ProjectE](../pack/config/ProjectE/), 42 materiais comuns e combustíveis têm valor explícito e 53 itens críticos têm exclusão explícita. Os demais ficam sem valor por padrão. Desativada a inferência recursiva por receitas, tags e conversões. Tábuas continuam disponíveis. Troncos, arenito e sílex ficaram de fora para evitar ganhos na serraria, trituração e processamento de cascalho. Netherite continua dependente de exploração. O bônus de ticks do relógio no pedestal caiu de 18 para 2.
- Nas [receitas de progressão](../pack/kubejs/server_scripts/01_ascension_progression.js), o condensador MK1 usa dois Processadores Digitais e o coletor MK1 usa um Controlador Industrial. Desh e Ostrum permitem fabricar Dark Matter e Red Matter em lotes. As receitas tradicionais de matéria continuam disponíveis.
- As duas rotas do Farol Orbital e do Núcleo Quântico rendem duas unidades por fabricação. O segundo farol entra na montagem final. O segundo núcleo pode virar uma mesa extrema sem consumir ovo de dragão ou ardósia reforçada. A [fusão orbital](../pack/kubejs/data/ascension/recipe/orbital_fusion.json) usa oito injetores Wyvern, uma Nether Star e 8 milhões de FE para produzir os dois Awakened Cores da Matriz Cósmica. Escolhe-se um Pellet of Antimatter ou um Heisenberg Compensator.
- Na Era X, duas Ligas de Pressão, uma Matriz Cósmica e um Farol Orbital recebem **um Chaotic Core e dois lingotes despertos** ou **um Infinity Catalyst e dois Neutron Ingots**. A primeira rota dispensa Re:Avaritia. A segunda dispensa o Chaos Guardian. A mesa extrema produz dois catalisadores sem bedrock ou singularidades. O [Re:Avaritia](../pack/config/avaritia-common.toml) deixa de elevar automaticamente o custo das singularidades a 10 mil por causa do ProjectE.
- O Núcleo da Ascensão conclui a missão de equipe e retorna à grade na receita de oito Infinity Ingots. MekaSuit, Meka-Tool e Wyvern chegam na VIII, equipamento Draconic, voo gravitacional e armadura Gem na IX, Chaotic e Infinity na X. Mantidos coleta, inventário e visibilidade no JEI. As [missões](../tools/questbook_data/) e dicas explicam as reservas e os lotes. O compressor de nêutrons passou a ser opcional e os IDs das missões foram preservados.

### Validação executada

- `python3 tools/generate_progression.py` e `python3 tools/audit_progression.py` passaram. São 10 eras, 37 receitas de bancada, 28 capítulos, 185 missões sem ciclos, 14 links e quatro tabelas de recompensa. A auditoria também compara a política de EMC, as entradas finais e os requisitos da fusão.
- Servidor dedicado isolado `core` com 217 mods, nove estágios carregados e encerramento normal. Para reproduzir, copiar [verify.js](../tests/phase7_audit/verify.js) somente na instância de desenvolvimento como `kubejs/server_scripts/99_phase7_audit.js`, iniciar e executar `reload` antes de `ascension_endgame` no console. Antes da sincronização, a consulta com o servidor vazio retornou zero valores. Após a sincronização, a API do ProjectE confirmou exatamente os 42 valores esperados entre 75.833 itens padrão. Nenhum item de era, componente espacial ou equipamento final recebeu EMC.
- `python3 tests/phase7_audit/check.py dist/p7/endgame.json` passou. O servidor registrou as 37 receitas de bancada, a receita da mesa extrema e a fusão, todas com saída e sem ingredientes incompletos. Seis grades simuladas executaram correspondência e montagem das duas Matrizes, dos dois Núcleos finais, dos catalisadores e dos oito lingotes. Confirmada a devolução do núcleo pelo método de sobras da receita. Script temporário e relatório retirados da instância após o teste. Evidências locais em `dist/p7/`.
- `python3 tools/pack.py --profile PERFIL build` gerou os três arquivos `.mrpack` e locks de servidor. Verificados os índices de cliente (225 core, 226 visual, 224 fallback), as configurações e receitas críticas, sem JARs ou script de teste nos pacotes. `git diff --check` passou.

### Limites e próximos passos de validação

1. Em perfil isolado novo, conferir no JEI e na interface do ProjectE o aprendizado de ferro, a rejeição de Calorite e a condensação automática. Ao atualizar perfis que preservam configurações antigas, conferir os arquivos de ProjectE e Re:Avaritia. A leitura dos itens padrão não cobre todas as interações de máquinas, componentes e reciclagem.
2. Testar a fusão com energia e injetores reais, a restrição de equipamentos antes e depois do marco de equipe e a devolução do núcleo no autocrafting escolhido. Usar bancada manual até confirmar o comportamento da automação. Não houve teste gráfico, combate, campanha completa ou sessão cooperativa nesta rodada.
3. Medir a espera do coletor e o custo das duas rotas em sobrevivência. O servidor ainda registra oito erros de interpretação de receitas de enchimento do Garnished/Create e avisos de compatibilidade de terceiros, incluindo Sable/Copycats. Sem falha observada nas 39 receitas Ascension. Essas integrações externas ficaram fora do escopo desta fase.

## 29/12/2026 — Fase 6 · Estruturas próprias

**10 estruturas próprias de worldgen (terra, mar, Projeto Genesis e espaço) em NBT/JSON 1.21.1, 10 loot tables dedicadas, 5 schematics Create Schematicannon, manifesto de licenças (`CC0-1.0`), integração no livro de quests (`185` missões), validação real de `/locate structure` (10/10) e `/place structure` (5/5 em 3 dimensões) no servidor dedicado sem lag grave e builds `0.6.0` dos três perfis concluídos; vistoria visual 3D in-game e posicionamento interativo pelo Schematicannon no cliente gráfico seguem pendentes de validação manual.** A fase 6 não adicionou nem alterou mods (preservados todos os `226` mods do lock `0.6.0-core`). A fase 7 não foi iniciada.

### Versões, lock e decisões

- **Bases das fases 0–5 preservadas integralmente:** Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21`, os `226` JARs resolvidos (`core`: `225/217`; `visual`: `226/217`; `fallback`: `224/216`) e todos os sistemas de progressão/quests anteriores mantidos intactos. Versão elevada para `0.6.0-core` em `pack/lock.json` e `pack/catalog.json`.
- **Pipeline programático 100% original em Python puro (`DataVersion 3955`, licença `CC0-1.0`):**
  - [tools/nbt_lib.py](../tools/nbt_lib.py): codificador/decodificador determinístico de Minecraft Structure Template `.nbt` (gzip com `mtime=0`) e `StructureCanvas` 3D.
  - [tools/generate_structures.py](../tools/generate_structures.py) e [tools/audit_structures.py](../tools/audit_structures.py): geração e auditoria round-trip de bounds, paletas, blocos proibidos (`spawner`, `tnt`, `command_block`, `chunk_loader`), biomas reais e loot tables.
  - Manifesto completo de autoria, dimensões, paletas/materiais e licenças em [pack/structures/manifest.json](../pack/structures/manifest.json) e documentação em [docs/phase6-structures.md](../docs/phase6-structures.md).
- **10 estruturas próprias de worldgen (`pack/kubejs/data/ascension/`):**
  - *Terra (4):* `ascension:field_lab` (Laboratório de Campo 11×7×9), `ascension:industrial_bunker` (Bunker Industrial semi-enterrado 13×8×13), `ascension:aeronautics_hangar` (Hangar de Aeronaves 15×9×15), `ascension:rail_depot` (Estação Ferroviária Antiga 15×8×11).
  - *Mar (2):* `ascension:abyssal_research_station` (Estação de Pesquisa Abissal 13×8×13 em `OCEAN_FLOOR_WG`, interior seco pressurizado com vidro ciano e prismarinho escuro) e `ascension:ocean_platform` (Plataforma Oceânica 13×11×13).
  - *Projeto Genesis (2):* `ascension:genesis_digsite_lab` (Sítio de Escavação com `bone_block` + `jurassicreborn:amber_ore` e tenda científica 15×7×13) e `ascension:genesis_research_paddock` (Recinto de Pesquisa reforçado com torre de observação 15×8×15).
  - *Espaço (2):* `ascension:lunar_crashed_probe` (Sonda Lunar Caída 11×6×11 em `ad_astra:lunar_wastelands`) e `ascension:mars_colony_outpost` (Posto Colonial Marciano 13×8×13 com câmara de ar dupla e estufa em `ad_astra:martian_*`).
  - Todos os baús usam `minecraft:chest` com `LootTable` (`ascension:chests/structure_*`, compatíveis com `Lootr` em co-op), zero energia/EMC grátis e zero bypass de marcos.
- **5 schematics originais para Create Schematicannon (`pack/schematics/`):** `ascension_starter_house.nbt`, `ascension_workshop_hall.nbt`, `ascension_airship_hangar.nbt`, `ascension_coastal_dock.nbt` e `ascension_research_lab.nbt` (100% blocos estáticos seguros, sem block entities de máquinas ou contraptions). `tools/pack.py` foi estendido para empacotar `pack/schematics/` em `overrides/schematics/` nos `.mrpack` e em `dist/{profile}/client/schematics/`.
- **Integração com o Livro de Quests (`0.5.0` → `0.6.0`):** adicionadas 4 missões opcionais com `StructureTask` reais (`ascension:field_lab`, `ascension:abyssal_research_station`, `ascension:genesis_digsite_lab`, `ascension:lunar_crashed_probe`) e dica dos 5 blueprints prontos na missão `Schematicannon` (total agora: **28 capítulos, 185 missões**).

### Evidências reais (macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64)

- **Auditorias estáticas:**
  - `python3 tools/audit_structures.py`: `STRUCTURE AUDIT PASSED: 10 worldgen structures (espaco, genesis, mar, terra), 5 Create schematics, 100% NBT/JSON/biome/loot valid, 0 forbidden blocks, 0 errors!`.
  - `python3 tools/audit_progression.py`: `PROGRESSION & QUESTBOOK AUDIT PASSED: 10 eras, 29 recipes (>=2 routes/era), 6 quest groups, 28 chapters, 185 acyclic quests, 14 quest links, 4 reward tables, 290 unique item refs verified, 53 EMC exclusions, 4 loot modifiers, 0 errors!`.
- **Geração e posicionamento reais no servidor dedicado (`dist/p6/structures_live.log`):**
  - `Done (14.371s)`, exit `0`; `FTB Quests: Loaded 7 chapter groups, 28 chapters, 185 quests, 4 reward tables` (`0` erros).
  - **`10/10` `/locate structure` bem-sucedidos em mundo real (`14–186 ms`):** `field_lab` (`1066` b, `60 ms`), `industrial_bunker` (`1011` b, `186 ms`), `aeronautics_hangar` (`1609` b, `14 ms`), `rail_depot` (`1445` b, `17 ms`), `abyssal_research_station` (`997` b, `32 ms`), `ocean_platform` (`1428` b, `58 ms`), `genesis_digsite_lab` (`1098` b, `20 ms`), `genesis_research_paddock` (`577` b, `22 ms`), `lunar_crashed_probe` na Lua (`295` b, `22 ms`), `mars_colony_outpost` em Marte (`328` b, `16 ms`).
  - **`5/5` `/place structure` executados sem erro em 3 dimensões:** `field_lab`, `abyssal_research_station` e `genesis_digsite_lab` no Overworld; `lunar_crashed_probe` em `ad_astra:moon`; `mars_colony_outpost` em `ad_astra:mars`.
  - **`4/4` rolagens `/loot spawn` de estruturas bem-sucedidas:** `structure_abyssal_station` (`3` itens), `structure_lunar_probe` (`5` itens), `structure_mars_outpost` (`5` itens), `structure_genesis_lab` (`4` itens).
  - **`spark tps` pós-geração/placement:** `20.0 / 20.0 / 20.0 / 19.06 / 19.68 TPS` (mediana `9,1–9,3 ms`, p95 `12,4–12,6 ms`, CPU processo `6%`).
- **Builds e integridade dos 3 perfis (`0.6.0`):** `core` (`225/217`, `508.7 KB`, `164` overrides, `15` NBTs = `10` estruturas + `5` schematics), `visual` (`226/217`, `509.3 KB`, `164` overrides) e `fallback` (`224/216`, `508.0 KB`, `163` overrides) exportados e verificados por hash, com `0` JARs embutidos.

### Limitações conhecidas e pendências

- **Média · Vistoria visual 3D in-game e teste do Schematicannon no cliente:** todas as 10 estruturas geraram e foram posicionadas no servidor real (com bounds/paletas/portas/iluminação validados), mas a inspeção visual em primeira pessoa (terreno ao redor, imersão submarina da `abyssal_research_station`, estética dos telhados/janelas) e o carregamento dos 5 `.nbt` na `Schematic Table`/`Schematicannon` dependem de sessão interativa no cliente gráfico.
- **Baixa · Mundo novo recomendado após congelar worldgen:** estruturas adicionadas via worldgen aparecem automaticamente apenas em chunks ainda não gerados; ao iniciar o save definitivo após a fase 8, criar mundo novo.
- **Baixa · Aviso benigno do `Blueprint` ao colocar `abyssal_research_station`:** `Blueprint` (dependência do Upgrade Aquatic) emitiu 2 linhas benignas `Failed to encode Structure Repaletter Entry: Unknown registry element: END` durante operações de geração; sem impacto na colocação ou no TPS.

### Próximas três ações (retomada pelo Codex — iniciar fase 7)

1. **Fase 7 — Balanceamento e endgame:** revisar receitas avançadas de integração fina (`Draconic Evolution`, `Re:Avaritia`, `Ascension Core` e pontes entre mods tech/espaço/oceanos), fechar eventuais micro-exploits relevantes de EMC acusados por `logFoundExploits = true` (ex.: `flint → gunpowder`, `clay → clay_ball`, `c:mushrooms`), e validar que equipamentos OP e o marco final da Era X sejam divertidos e alcançáveis sem bypass crítico.
2. **Vistoria visual 3D das estruturas próprias (`0.6.0-core`):** no criativo em mundo novo, teleportar até `/locate structure ascension:field_lab`, `abyssal_research_station`, `genesis_digsite_lab` e `lunar_crashed_probe`, confirmar o acabamento visual e testar a `Schematic Table` com os 5 schematics em `schematics/`.
3. **Preparação para a Fase 8 (QA e release):** consolidar checklist de aceitação, manual do jogador PT-BR e matriz final de versões/limitações.

---

## Histórico da fase 5

## 29/12/2026 — Fase 5 · Livro de quests

**Livro de quests didático em PT-BR (`0.5.0`), pipeline determinístico, auditoria estática de 100% das referências, validação limpa no servidor dedicado com `verify_on_load: true` (`0` erros de FTB Quests/ItemStack) e builds `0.5.0` dos três perfis concluídos; revisão visual da interface gráfica do livro (caixas de texto/layout na tela do cliente) e playtest interativo por amostragem seguem pendentes de validação manual.** A fase 5 não adicionou nem alterou mods (preservados todos os `226` mods do lock `0.5.0-core`). A fase 6 não foi iniciada.

### Versões, lock e decisões

- **Bases das fases 0–4 preservadas integralmente:** Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21`, os `226` JARs resolvidos (`core`: `225/217`; `visual`: `226/217`; `fallback`: `224/216`), os `14` itens `ascension:*`, as `29` receitas de progressão, os `9` estágios `Chapters`, as `53` exclusões de EMC e os `4` Global Loot Modifiers mantidos intactos. Versão elevada para `0.5.0-core` em `pack/lock.json` e `pack/catalog.json`.
- **Arquitetura modular e determinística do livro (`tools/questbook_lib.py`, `tools/generate_questbook.py` e `tools/questbook_data/`):**
  - `tools/generate_progression.py` passou a delegar a geração do FTB Quests para `tools/generate_questbook.py`, mantendo um único ponto de regeneração.
  - **Correção crítica de IDs 64-bit com sinal (`FTB Quests 2101.1.42`):** a primeira validação ao vivo no servidor revelou 6 erros em `QuestLink` (`For input string: "AE52..." under radix 16`) porque `QuestObjectBase.parseCodeString` e `QuestLink.readData` usam `Long.parseLong(hex, 16)` (com sinal, exigindo nibble inicial `1..7`). `fid()` foi corrigido em `tools/questbook_lib.py` e `tools/generate_progression.py`, e `tools/audit_progression.py` passou a bloquear qualquer ID fora da faixa `1..7`.
  - **Nota de migração:** mundos descartáveis anteriores da fase 4 que tinham IDs com nibble `8..F` receberam novos IDs estáveis válidos (`1..7`); a partir de `0.5.0`, todos os IDs permanecem determinísticos e imutáveis por chave semântica.
- **Conteúdo PT-BR entregue ([docs/phase5-questbook.md](../docs/phase5-questbook.md)):**
  - **6 grupos temáticos** (`7` no log contando o grupo padrão interno do FTB Quests), **28 capítulos**, **181 missões didáticas originais em PT-BR**, **14 `quest_links`** conectando os guias de era aos marcos oficiais, e **4 tabelas de recompensa** (`suprimentos_basicos`, `pecas_engenharia`, `kit_exploracao`, `pacote_decoracao`).
  - **Cobertura integral de todos os pilares:**
    - *Guia & Primeiros Passos (2 caps):* boas-vindas, FTB Teams/Chunks/Ultimine, JEI/Jade/Polymorph, mochilas, armazenamento inicial, bússolas, Waystones, Corpse/SecurityCraft e **Glossário Técnico** (`FE`, `SU & RPM`, pressão `bar`, canais `AE2` vs `RS`, unificação, diferença de oxigênio `Deep Seas` vs `Ad Astra`, performance/LOD e política de Eras/EMC).
    - *Campanha Principal — Dez Eras (6 caps + 14 links):* `Mapa Geral das Dez Eras` (com os 10 marcos de era, recompensas duplas `gamestage` + `/chapters add @p ascension:era_X` por equipe e 10 rotas alternativas OR) + 5 capítulos guiados pareados (`Eras I–II` até `Eras IX–X`).
    - *Engenharia Create & Veículos (4 caps):* Cinética/Stress/Processamento/Schematicannon, Logística Create 6 (`Packager`/`Frogport`)/Trens/Petróleo/Eletricidade, Aeronautics & Offroad (Sable/AeroClaims) e Deep Seas & High Seas (casco, lastro, oxigênio marinho, sonar).
    - *Tecnologia, Automação & Endgame (7 caps):* Energia Industrial (`IE`, `Powah`, `Extreme Reactors`), `Mekanism` (2x/3x, Fissão segura com SCRAM, Polônio, SPS/Antimatéria, MekaSuit), Indústria Alternativa (`MI`, `Oritech`, `Ender IO`, `PneumaticCraft`, `Industrial Foregoing`), Redes Digitais (`AE2` "Chega de baús" + canais + autocrafting externo e `Refined Storage`), Logística/Controle (`Pipez`, `Modular Routers`, `XNet`, `SFM`, `CC: Tweaked`, `HNN`/`RFTools`), `ProjectE` balanceado e Endgame (`Draconic Evolution` + segurança do reator + `Re:Avaritia`).
    - *Espaço & Exploração (5 caps):* `Ad Astra` (Tiers 1–4, checklist de lançamento/retorno, Lua/Marte e automação pós-descoberta), `Ad Astra: Planets` (Tiers 5–10), Oceanos (`Hybrid Aquatic`, `Aquaculture 2`, `Deeper Oceans`, Catalisador Abissal/Liga de Pressão), Mundo/Biomas/`The Lost Cities` (receita real do portal na cama + diamante + crânios)/Dungeons/`Lootr`, Dimensões & Chefes (`Twilight Forest`, `Aether`, `Otherside`, `Alex's Caves`, `Cataclysm`, `Mowzie`, `Apotheosis`).
    - *Magia, Genesis & Projetos (4 caps):* Artes Arcanas (`Ars Nouveau`, `Iron's Spells`, `Occultism`, `Forbidden & Arcanus`, `Neo Vitae`, `EvilCraft`), **Projeto Genesis** (`Jurassic Reborn`: fóssil → limpeza → extração/sequenciamento/síntese de DNA → incubação → contenção → parque próprio), Fazenda/Abelhas/Cultivos (`Farmer's Delight`, `Let's Do`, `Productive Bees`, `Mystical Agriculture`) e Arquitetura/Decoração/Megaprojetos (`Chipped`, `FramedBlocks`, `Macaw's`, `Construction Sticks`).
  - **Segurança de recompensas:** verificado estaticamente e em runtime que nenhuma missão ou tabela de recompensa concede itens bloqueados pelo `Chapters` ou excluídos do `ProjectE`.

### Evidências reais (macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64)

- **Auditoria estática expandida (`python3 tools/audit_progression.py`):**
  - `PROGRESSION & QUESTBOOK AUDIT PASSED: 10 eras, 29 recipes (>=2 routes/era), 6 quest groups, 28 chapters, 181 acyclic quests, 14 quest links, 4 reward tables, 287 unique item refs verified, 53 EMC exclusions, 4 loot modifiers, 0 errors!`.
- **Validação ao vivo no servidor dedicado (`dist/p5/questbook_server_verified.log`):**
  - Primeiro ensaio (`dist/p5/questbook_server.log`) identificou os 6 `QuestLink`s com nibble `>= 8` (corrigido) e o segundo (`dist/p5/questbook_server_clean.log`) identificou 1 item inexistente (`railways:conductor_cap` → corrigido para `railways:blue_conductor_cap`).
  - Ensaio final limpo (`dist/p5/questbook_server_verified.log`, exit `0`): `Done (11.441s)`, `KubeJS Startup 2/2 (0 errors)`, `KubeJS Server 3/3 (0 errors)`, `Chapters: Loaded 9 datapack stage definitions`, **`FTB Quests: Loaded 7 chapter groups, 28 chapters, 181 quests, 4 reward tables`** com `verify_on_load: true`, **`0` erros de `FTB Quests`** e **`0` erros de `ItemStack`**, e `spark tps: 20.0, 20.0, 20.0, 20.0, 20.0`.
- **Builds e verificação dos 3 perfis (`0.5.0`):** `check`, `build` e `verify` concluídos para `core` (`225/217`, `411.9 KB`, `99` overrides, `34` arquivos `ftbquests`), `visual` (`226/217`, `412.5 KB`, `99` overrides) e `fallback` (`224/216`, `411.2 KB`, `98` overrides), `0` JARs embutidos. Arquivos `config/ftbquests/` sincronizados em `dist/{core,visual,fallback}/client` e `dist/core/server`.

### Limitações conhecidas e pendências

- **Média · Vistoria visual do livro no cliente gráfico e gameplay por amostragem:** nenhum mod/asset/script de cliente foi alterado na fase 5 (cliente `core` já validado em boot gráfico na fase 4), mas abrir a GUI do FTB Quests em jogo para conferir quebra de linha PT-BR, espaçamento dos nós (`x`/`y`), exibição dos `quest_links` e recebimento das 4 tabelas de recompensa em solo/co-op depende de interação manual na janela do jogo.
- **Baixa · Ampliação gradual opcional:** o primeiro lote coerente entrega `28` capítulos e `181` missões cobrindo todos os pilares sem enchimento artificial; capítulos adicionais ou missões específicas de estruturas próprias podem ser acrescentados diretamente em `tools/questbook_data/` nas fases 6 e 7 mantendo os mesmos IDs determinísticos.

### Próximas três ações (retomada pelo Codex — iniciar fase 6)

1. **Fase 6 — Estruturas próprias (MVP):** criar templates originais (terrestre, marinho, Projeto Genesis e espacial) com NBT/JSON válidos via datapack em `pack/kubejs/data/` (ou `pack/datapacks/`), loot coerente, registro de autoria/licença e validação de geração real via `/locate structure` e `spark tps` sem lag grave.
2. **Vistoria manual do livro de quests (`0.5.0-core`):** abrir o FTB Quests no cliente, navegar pelos 6 grupos, conferir layout/textos PT-BR e validar uma trilha completa (ex.: Era I → II, Create Cinética, AE2 e Projeto Genesis) com equipe FTB Teams.
3. **Conectar futuras estruturas próprias da fase 6 ao livro de quests:** adicionar tarefas `StructureTask` correspondentes nos capítulos de Exploração/Oceanos/Genesis/Espaço via `tools/questbook_data/` após confirmar seus IDs reais no servidor.

---

## Histórico da fase 4

## 29/12/2026 — Fase 4 · Progressão MVP

**Implementação completa das 10 eras, marcos exclusivos, rotas alternativas (`>= 2` por era), integração `Chapters` + `FTB Quests` / `FTB Teams`, política de EMC do `ProjectE`, integração aditiva de loot, auditoria estática de DAG, validação no servidor dedicado, builds `0.4.0` dos três perfis e boot gráfico do cliente `core` concluídos; testes interativos de gameplay/co-op (crafting sequencial, clique de quests e entrada/saída de equipe com 2 jogadores) seguem pendentes de validação manual.** A fase 4 não adicionou nem alterou versões de mods (preservados todos os `226` mods resolvidos no lock `0.4.0-core`). A fase 5 não foi iniciada.

### Versões, lock e decisões

- **Bases das fases 0, 1, 2 e 3 preservadas integralmente:** Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21` e os `226` JARs resolvidos na fase 3 mantidos sem alteração (`core`: `225` cliente / `217` servidor; `visual`: `226` / `217`; `fallback`: `224` / `216`). Versão do pacote elevada para `0.4.0-core` em `pack/lock.json` e `pack/catalog.json`.
- **Fonte canônica e ferramentas determinísticas:**
  - [pack/progression/eras.json](../pack/progression/eras.json): especificação única das 10 eras (`Era I — Pedra` até `Era X — Ascensão`), estágios `ascension:era_2`..`ascension:era_10`, rotas alternativas e 53 exclusões de EMC.
  - [tools/generate_progression.py](../tools/generate_progression.py) e [tools/generate_ascension_assets.py](../tools/generate_ascension_assets.py): geração determinística de estágios Chapters, capítulo MVP do FTB Quests, `custom_emc.json`, Global Loot Modifiers e 14 texturas/modelos 16×16 originais.
  - [tools/audit_progression.py](../tools/audit_progression.py): auditoria estática de IDs contra os registry dumps das fases 2/3, exigência de `>= 2` rotas por era (II–X), ausência de softlock pré-foguete, aciclicidade do grafo FTB Quests e paridade EMC/Chapters.
  - Detalhamento arquitetural completo em [docs/phase4-progression.md](../docs/phase4-progression.md).
- **14 itens originais `ascension:*` e 29 receitas de progressão (`pack/kubejs/`):**
  - `startup_scripts/01_ascension_items.js`: `mechanical_assembly`, `electrical_core`, `digital_processor`, `industrial_controller`, `aerospace_controller`, `lunar_sample`, `martian_sample`, `orbital_beacon`, `quantum_core`, `cosmic_matrix`, `ascension_core`, `abyssal_catalyst`, `pressure_alloy`, `ancient_telemetry_chip` (14 texturas PNG 16×16 + 14 modelos em `pack/kubejs/assets/ascension/` e tooltips PT-BR em `client_scripts/01_ascension_tooltips.js`).
  - `server_scripts/01_ascension_progression.js`: 4 tags canônicas (`#ascension:era1_metal_pickaxes`, `#ascension:era3_generators`, `#ascension:era5_storage_controllers`, `#ascension:era6_power_cores`) e **29 receitas** garantindo pelo menos 2 rotas alternativas distintas em todas as eras II–X (Create vs Metalurgia IE/MI; Create Crafts & Additions vs IE/Powah; Mekanism vs MI vs Oritech/Ender IO; AE2 vs Refined Storage; Mekanism Fissão vs Extreme Reactors/Powah/PneumaticCraft; Expedição Lunar vs Marciana; Mekanism Ultimate vs MI; Antimatéria vs Oritech; Draconic Chaotic vs Re:Avaritia Infinity).
  - **Anti-softlock:** `ad_astra:nasa_workbench` e `ascension:aerospace_controller` usam 100% insumos terrestres; pós-descoberta, `ascension:lunar_sample` e `ascension:martian_sample` habilitam automação de `desh_ingot` e `ostrum_ingot` via `keepIngredient`; `ascension:abyssal_catalyst` (base de `pressure_alloy`) possui receita craftável de fallback com `create_submarine:oxygene_diffuser` e `heart_of_the_sea`.
- **`Chapters 1.8` + `FTB Quests 2101.1.42` + `FTB Teams`:**
  - `pack/config/chapters-common.toml`: `syncWithFtbTeams = true`, `lockMachinesByOwner = true`.
  - 9 arquivos de estágio em `pack/kubejs/data/ascension/chapters/stages/era_2.json`..`era_10.json` com restrições suaves anti-frustração (`preventPickup: false`, `dropFromInventory: false`, `hideInJei: false`, `preventCraft: true`, `preventStationCraft: true`, `preventUse: true`).
  - Capítulo MVP `pack/config/ftbquests/quests/chapters/era_progression_mvp.snbt` (`20` quests cobrindo as 10 eras, rotas paralelas e tarefa de dimensão `ad_astra:moon`, `verify_on_load: true`, `team_reward: true`).
  - **Ponte `Chapters` ↔ `KubeJS Stages`:** como o `FTB XMod Compat` sobrescreve o provider do `FTB Library` para `KubeJS Stages`, toda quest de transição de era concede `gamestage` + comando elevado silencioso `/chapters add @p ascension:era_X` (`elevate_perms: true`, `silent: true`, `team_reward: true`, `auto: "invisible"`), complementado por `server_scripts/02_ascension_stage_sync.js` que reconcilia `player.stages` com `PlayerStages.of(player).get()` (API verificada no bytecode do Chapters 1.8) no login, respawn e eventos `ChaptersEvents.stageAdded`/`stageRemoved`.
- **`ProjectE PE1.1.0` balanceado:**
  - `pack/config/ProjectE/custom_emc.json` zera (`"emc": 0`, schema oficial `"id"`) **53 itens** (14 `ascension:*`, lingotes `ad_astra` e `adastraplanets`, linha `Draconic Evolution`, `pellet_polonium`/`plutonium`/`antimatter`, linha `Re:Avaritia` e `projecte:tome`).
  - `pack/config/ProjectE/mapping.toml` mantém `logFoundExploits = true` e desativa os 4 auto-mappers do Re:Avaritia (`Avaritia-Extreme`, `Avaritia-Extreme-Smithing`, `Avaritia-Compressor`, `avaritia_emc_mapper = false`).
  - `projecte:philosophers_stone` (Era IV) e `projecte:transmutation_table` (Era V) integrados aos marcos `electrical_core` e `digital_processor`.
- **Integração aditiva de loot (`neoforge:add_table`):** 4 Global Loot Modifiers em `pack/kubejs/data/neoforge/loot_modifiers/global_loot_modifiers.json` adicionando `abyssal_catalyst` (oceanos), `lunar_sample` (Lua), `martian_sample` (Marte) e `ancient_telemetry_chip` (ruínas/atalho opcional) sem sobrescrever loot tables originais.

### Evidências reais (macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64)

- **Auditoria estática (`python3 tools/audit_progression.py`):** `PROGRESSION AUDIT PASSED: 10 eras, 29 recipes (>=2 routes/era), 20 acyclic FTB quests, 53 EMC exclusions, 4 loot modifiers, 0 errors!`.
- **Validação de loot e receitas no servidor (`dist/p4/progression_boot.log` e `dist/p4/progression_verify2.log`):**
  - `Done (13.191s)`, exit `0`; `14` itens `ascension:*` e `29` receitas carregados com `0 errors`; `Chapters` carregou `9 datapack stage definitions`; `FTB Quests` carregou `2 chapter groups, 1 chapters, 20 quests, 0 reward tables`.
  - Rolagens reais via `/loot spawn` e `/loot insert` em tabelas `ad_astra:*` e bônus produziram `ascension:martian_sample`, `ascension:lunar_sample` e `ascension:ancient_telemetry_chip`.
- **Validação ao vivo do EMC (`dist/p4/progression_emc_live.log`, `Done (14.295s)`, exit `0`):**
  - Após `reload`, `PECore` concluiu `Registered 27430 EMC values. (took 3079 ms)` com `0` erros de desserialização em `custom_emc.json`.
  - Consulta direta ao `IEMCProxy.INSTANCE` (via script temporário `tests/phase4_audit/verify_p4.js`, removido de `dist/core/server/kubejs/` antes do boot limpo): `minecraft:cobblestone=1`, `minecraft:iron_ingot=256`, `minecraft:diamond=8192`; todos os `19` itens excluídos amostrados (`9` marcos `ascension:*`, `desh_ingot`, `ostrum_ingot`, `calorite_ingot`, `abyssium_ingot`, `draconium_ingot`, `wyvern_core`, `chaotic_core`, `pellet_antimatter`, `infinity_ingot`, `projecte:tome`) retornaram exatamente **`0`**.
- **Boot limpo final no servidor (`dist/p4/progression_clean_boot.log`, sem scripts de auditoria):**
  - `Done (10.416s)`, exit `0`; `Loaded 2/2 KubeJS startup scripts ... 0 errors and 0 warnings`; `Loaded 3/3 KubeJS server scripts ... 0 errors and 0 warnings` (incluindo `02_ascension_stage_sync.js` atualizado, também validado em `/reload`); `Chapters: Loaded 9 datapack stage definitions`; `FTB Quests: Loaded 2 chapter groups, 1 chapters, 20 quests, 0 reward tables`; `PECore: Registered 27416 EMC values. (took 2012 ms)` sem erros de desserialização; `spark tps`: `20.0, 20.0, 20.0, 20.0, 20.0`.
- **Builds e verificação dos 3 perfis (`0.4.0`):** `check`, `build`, `prepare` e `verify` concluídos para `core` (`225/217`, `69` entradas no `.mrpack`), `visual` (`226/217`, `69` entradas) e `fallback` (`224/216`, `68` entradas), com `0` JARs embutidos e `57` arquivos de override da fase 4 presentes nos três pacotes.
- **Cliente gráfico no Apple M5 (`dist/p4/client_core.log`, perfil `0.4.0-core`):**
  - `OpenGL 4.1 Metal - 91.7`, Sodium `0.8.15`, SSRD `2.1.3` (`MOD IS ACTIVE AND RUNNING`), `Chapters` + `FTB Teams` inicializados, `2/2` scripts startup e `2/2` scripts client (`01_ascension_tooltips.js`) carregados com `0 errors and 0 warnings`, `28` arquivos em `kubejs/assets/` (14 PNGs + 14 modelos) e `18` arquivos em `kubejs/data/` validados com `0` avisos para `ascension:*`, `Sound engine started` no menu principal em `3m 04s` sem crashes.

### Limitações conhecidas e pendências

- **Média · Testes interativos de progressão solo e co-op (validação manual):** abrir o capítulo `Era Progression (MVP)` no cliente/servidor com 1 e 2 jogadores na mesma equipe FTB Teams para confirmar na prática: (a) bloqueio de craft/uso antes do estágio e desbloqueio sincronizado para toda a equipe ao completar um marco; (b) ausência de vazamento de estágios ao sair/trocar de equipe; (c) persistência pós-rejoin/reinício; (d) visualização de JEI/tooltips PT-BR dos 14 itens `ascension:*`.
- **Baixa/Média · Diagnósticos de micro-arbitragem do ProjectE (`logFoundExploits = true`):** o log do `PECore` acusou `403` avisos de micro-diferenças de EMC em receitas vanilla/cross-mod (ex.: arredondamento de pepitas `9×28=252 → 256`, `clay → 4 clay_ball`, `flint → gunpowder`, `dead_coral → coral`, `c:mushrooms → mushroom`). Nenhum item avançado/marco recebeu EMC, mas vale fechar eventuais loops de recursos básicos no passe de balanceamento da fase 6.
- **Baixa · Avisos benignos herdados:** `FTB Library` registra `Overriding existing game stages provider: Chapters -> KubeJS Stages` (mitigado pela recompensa dupla + `02_ascension_stage_sync.js`); `kubejs-create` registra avisos de fallback para receitas `create:filling` do `garnished` quando `ServerEvents.recipes` está ativo (comportamento herdado e documentado desde a fase 2).

### Próximas três ações (retomada pelo Codex — iniciar fase 5)

1. **Fase 5 — Livro de quests completo em PT-BR:** expandir `pack/config/ftbquests/quests/` sobre a base da fase 4 (`pack/progression/eras.json` e `era_progression_mvp.snbt`) para o livro completo (40–60 capítulos organizados nas 10 eras + trilhas de tecnologia, exploração espacial/oceânica, dimensões/bosses, magia, agricultura/decoração e Projeto Genesis) com guias curtos, dicas de controle/veículos e recompensas de suporte sem quebrar a economia.
2. **Validação manual em co-op (`0.4.0-core`):** testar no cliente + servidor local com 2 contas em equipe FTB Teams o fluxo início → Era VI → foguete Tier 1 na Lua → Era VII, saída/reentrada de equipe e visualização das tooltips/texturas `ascension:*` no JEI.
3. **Ajuste fino de ProjectE (preparação para fase 6):** revisar os `403` avisos de `logFoundExploits` (especialmente `flint → gunpowder`, `clay → clay_ball` e `c:mushrooms`) se algum mod de automação criar geração trivial de EMC.

---

## Histórico da fase 3

## 29/12/2026 — Fase 3 · Espaço e exploração

**Servidor, extração de registries/dimensões/estruturas/receitas, smoke test completo, reopen, sandbox separado do Create Cosmonautics, builds dos três perfis (`0.3.0`) e boot gráfico dos clientes `core` e `visual` concluídos; voo interativo no cliente gráfico segue pendente de interação manual.** A fase 3 adicionou 35 JARs externos ao lock da fase 2 (`226` mods resolvidos no lock `0.3.0-core`, `260` mods carregados contando bibliotecas embutidas). A fase 4 não foi iniciada.

### Versões, lock e decisões

- **Bases das fases 0, 1 e 2 preservadas integralmente:** Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21` e todos os `191` mods do lock `0.2.0-core` mantidos sem downgrade. `tools/pack.py` recebeu apenas ajuste de regex para aceitar apóstrofo no nome oficial do JAR `L_Ender's Cataclysm 1.21.1-3.33.jar`.
- **Perfis `0.3.0` (`pack/lock.json` e `pack/catalog.json`):**
  - `core`: **225** cliente / **217** servidor (`dist/project-ascension-0.3.0-core.mrpack`, `dist/server-lock-core.json`).
  - `visual`: **226** cliente (acrescenta Distant Horizons `3.5.0`) / **217** servidor.
  - `fallback`: **224** cliente (sem DH e SSRD) / **216** servidor.
  - Separação cliente/servidor preservada (`9` mods exclusivamente cliente ausentes de todos os `server-lock-*.json`). Mods de estrutura marcados `client=unsupported/server=required` no Modrinth entraram no cliente com `side_override_reason` explícito para paridade do servidor integrado em singleplayer.
- **Conjuntos integrados na fase 3 (`+35` JARs):**
  - **Espaço (P0):** `Ad Astra 1.16.26` (`Common Storage Lib 0.0.10`), `Ad Astra: Planets 1.0.0` (CurseForge `1765411:9323739`, release verificado com todos os planetas/luas externos, 107 estruturas e foguetes Tier 5–10; `1.0.1` citado na página CF sem file ID numérico exposto na busca).
  - **Oceanos (P0/P1, somando-se ao Create Deep Seas da fase 1):** `Hybrid Aquatic 1.7.5` (`Hybrid API 1.2.1`), `YUNG's API 5.1.9`, `YUNG's Better Ocean Monuments 4.1.2`, `When Dungeons Arise: Seven Seas 1.0.4`, `Underwater Village 1.0.2`, `Deeper Oceans 2.0.1`, `Aquaculture 2 2.7.22`, `Upgrade Aquatic 7.0.4` (`Blueprint 8.2.5`).
  - **The Lost Cities e Dungeons/Estruturas:** `The Lost Cities 1.21-8.4.12`, `When Dungeons Arise 2.1.68`, `Dungeons and Taverns v4.4.4`, `Dungeon Crawl 2.3.17`, `Repurposed Structures 7.5.22`, coleção `YUNG's Better` (Dungeons, Mineshafts, Strongholds, Desert Temples, Jungle Temples, Nether Fortresses, End Island, Witch Huts).
  - **Dimensões e Bosses (P1):** `The Twilight Forest 4.8.3260` (CurseForge `227639:7371728`), `The Aether 1.5.10` (`oωo-lib 0.12.15.6-beta.1`), `L_Ender's Cataclysm 3.33` (`Lionfish-API 3.1`), `Mowzie's Mobs 1.8.2`, `Deeper and Darker 1.4.1`, `Alex's Caves (Unofficial Port) 2.0.10`.
  - **Projeto Genesis (P0):** `Jurassic Reborn 1.4.2` (`3cnkUCbj`, Modrinth). Não duplicado o JAR oficial de `Citadel 2.7.1`: `citadel-1.21.1-port 2.7.6` da fase 2 atendeu `Jurassic Reborn` (`[2.7.0,)`), `Alex's Mobs` e `Alex's Caves` (`[2.6.0,)`) sem conflito.
- **Configuração de The Lost Cities (`pack/config/lostcities/common.toml` e `pack/config/lostcities-server.toml`):** `selectedProfile = ""` no Overworld (preservando `Regions Unexplored`, `Deeper Oceans` e dungeons sem inundar o mapa com prédios), com dimensão dedicada `lostcities:lostcity=default` (acessada via cama sobre `minecraft:diamond_block` cercada por crânios) e `avoidStructuresAdjacent = true` / `avoidVillagesAdjacent = true`.
- **Create Cosmonautics (`26.12.310`) em sandbox separado:** validado isoladamente em `dist/p3-cosmonautics/` e mantido fora do lock principal (`status: "sandbox"` no `pack/catalog.json`). Detalhes em [docs/phase3-cosmonautics-sandbox.md](../docs/phase3-cosmonautics-sandbox.md).
- **Rejeições e reservas:** registradas em [docs/phase3-rejections.md](../docs/phase3-rejections.md) (`Jurassic Revived`, `Unusual Prehistory 2`, `Ice and Fire` port não oficial, `MineJurassic: Hammond's Legacy`, `Citadel 2.7.1` duplicado, sistemas espaciais concorrentes).

### Evidências reais (macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64)

- Mundo da fase 2 salvo em `dist/p2/world-p2-backup`; heap ajustado para `-Xms4G -Xmx7G` em `dist/core/server/user_jvm_args.txt`; EULA preservada exclusivamente em `dist/core/server/eula.txt`.
- **Pre-flight de JARs:** `35/35` JARs em `dist/p3/cache/` com `0` falhas, `0` dependências obrigatórias ausentes, `0` `modId`s duplicados e `0` incompatibilidades declaradas.
- **Boot em lotes no servidor:**
  - Lote 1 (`dist/p3/batch1.log`, `196` JARs — Espaço + Oceanos + Jurassic Reborn): `Done`, exit `0`, Rapier inicializado em todas as dimensões espaciais.
  - Lote 2 completo (`dist/p3/batch2.log`, `217` JARs): `Done (26.453s)`, exit `0`.
- **Extração real (`dist/p3/dumps/` e [docs/phase3-registry-summary.json](../docs/phase3-registry-summary.json)):**
  - `mods=260`, `items=75819`, `blocks=64877`, `fluids=632`, `entities=1557`, `biomes=253`, `dims=65` (incluindo Lua, Marte, Vênus, Mercúrio, Glacio, órbitas, Júpiter/Saturno/Urano/Netuno/Plutão/Éris + luas, `twilightforest:twilight_forest`, `aether:the_aether`, `deeperdarker:otherside`, `lostcities:lostcity`), `structures=540`, `recipes=61265` (`315` tipos).
- **Smoke test in-world (`dist/p3/smoke_test.log`, `45` comandos — `Done (13.436s)`):**
  - **Foguete e destinos espaciais:** posicionados `ad_astra:launch_pad`, `nasa_workbench`, `fuel_refinery`, `oxygen_loader`, `oxygen_distributor`, `solar_panel`; invocado `ad_astra:tier_1_rocket` (`Summoned new Tier 1 Rocket`, confirmado vivo); localizadas estruturas em 3 dimensões espaciais: `ad_astra:lunarian_village` (Lua, `490` b), `ad_astra:mars_temple` (Marte, `524` b), `adastraplanets:callisto/alien_ruin` (Calisto, `107` b).
  - **Submarino / Deep Seas e oceanos:** montado sublevel submarino de `18` blocos via `sable assemble area` com `create_submarine:ballast_tank`, `oxygene_diffuser`, `submarine_propeller`, `command_sub` e `create:white_seat` (`Mass: 9.0`); localizadas estruturas oceânicas `betteroceanmonuments:ocean_monument` (`1501` b), `dungeons_arise_seven_seas:corsair_corvette` (`1600` b), `underwater_village:cold_big_gate` (`1579` b) e `hybrid_aquatic:whale_fall` (`867` b).
  - **Estruturas, dimensões e Lost Cities:** localizadas `betterdungeons:skeleton_dungeon` (`1336` b), `dungeons_arise:abandoned_temple` (`2256` b), `dungeoncrawl:dungeon` (`386` b), `jurassicreborn:abandoned_paddock` (`817` b), `twilightforest:dark_tower` (`392` b), `aether:bronze_dungeon` (`150` b) e `deeperdarker:ancient_temple` (`837` b); bloco posicionado em `lostcities:lostcity`.
  - **Projeto Genesis (DNA e entidade):** posicionadas máquinas reais `cleaning_station`, `dna_extractor`, `dna_sequencer`, `dna_synthesizer`, `embryonic_machine`, `incubator`, `amber_ore`; itens `jurassicreborn:dna/dna_*` confirmados no registro; invocado `jurassicreborn:ankylosaurus` em recinto fechado (`Summoned new Ankylosaurus`, confirmado vivo).
  - **`spark tps`:** `*20.0 / *20.0 / *20.0 / *20.0 / *20.0 TPS` (mediana `6,8 ms`, p95 `11,8 ms`, CPU processo `10%`).
- **Save & reopen (`dist/p3/reopen.log`):** `Done (14.456s)`, exit `0`; `launch_pad`, `nasa_workbench`, `dna_extractor`, `incubator`, `ad_astra:tier_1_rocket`, `jurassicreborn:ankylosaurus` e o sublevel submarino Deep Seas (`Mass: 9.0`, `Y: 200.97`) persistiram intactos.
- **Sandbox separado Create Cosmonautics (`dist/p3-cosmonautics/sandbox.log`):** `19` JARs (núcleo fase 1 + `cosmonautics-26.12.310.jar`), `Done (2.809s)`, exit `0`, Rapier inicializado em `rocketnautics:deep_space` e `rocketnautics:moon` (`40` blocos, `56` itens). Servidor principal restaurado intacto após o ensaio.
- **Builds e verificação dos 3 perfis (`tools/pack.py`):** `core` (`225/217`), `visual` (`226/217`) e `fallback` (`224/216`) exportados e verificados por SHA-1/SHA-512, integridade ZIP e overrides (`lostcities`, `almostunified`, `ProjectE`, `kubejs`, `aeroclaims`, `ftbchunks`, `ssrd`).
- **Cliente gráfico no Apple M5 (`dist/p3/client_core.log` e `dist/p3/client_visual.log`):**
  - `core` (`225` mods): `OpenGL 4.1 Metal - 91.7`, Sodium `0.8.15`, SSRD `2.1.3`, `Sound engine started` no menu principal em ~3m 27s sem crashes.
  - `visual` (`226` mods): mesma pilha + `DistantHorizons 3.5.0` (`Config initialised`), `Sound engine started` no menu principal em ~3m 13s sem crashes.

### Limitações conhecidas e pendências

- **Média · Teste interativo no cliente gráfico:** lançamento/pouso manual do foguete Tier 1 na Lua e retorno ao Overworld, mergulho em submarino Deep Seas, entrada pela cama na dimensão `lostcities:lostcity` e incubação manual de ovo no `Jurassic Reborn` dependem de interação manual na janela do jogo.
- **Média · Tempo de boot do cliente (~3m15s) e Every Compat:** com `64.877` blocos registrados (maior contribuinte `Every Compat` + `Macaw's Furniture`: `3.880` blocos), o bake inicial de modelos/atlas no cliente passou de ~1m30s (fase 2) para ~3m15s (fase 3). Avaliar poda seletiva em `pack/config/everycomp-entries.toml` antes do release ou se RAM em 16 GB ficar justa.
- **Baixa · `Ad Astra: Planets` versão `1.0.0`:** atualizável para `1.0.1` caso o file ID oficial no CurseForge seja confirmado posteriormente.
- **Baixa · `Create Cosmonautics` fora do lock principal:** mantido em sandbox separado por criar `rocketnautics:moon` sem ponte para `ad_astra:*`.

### Próximas três ações (retomada pelo Codex — iniciar fase 4)

1. **Fase 4 — Progressão MVP (10 eras e marcos):** usar [docs/phase2-registry-summary.json](../docs/phase2-registry-summary.json) e [docs/phase3-registry-summary.json](../docs/phase3-registry-summary.json) para definir `pack/kubejs/` (itens exclusivos de marcos, rotas alternativas OR, receitas e tags), configurar `Chapters` + `FTB Quests`/`FTB Teams` por equipe no servidor e validar ausência de ciclos/softlocks do início ao primeiro foguete e ao endgame.
2. **ProjectE balanceado (Fase 4):** configurar `pack/config/ProjectE/custom_emc.json` e exclusões explícitas para itens avançados, minerais espaciais, Draconic e componentes de marco, testando no servidor contra loops de EMC.
3. **Validação manual no cliente `0.3.0-core`/`visual`:** voar o primeiro foguete Tier 1 à Lua e retornar, testar mergulho Deep Seas, confirmar Lost Cities via cama + bloco de diamante + crânios e avaliar desempenho/RAM com Every Compat.

---

## Histórico da fase 2

## 29/12/2026 — Fase 2 · Tech e mundo básico

**Servidor, extração de registries/receitas, smoke test, reopen, builds dos três perfis e boot gráfico dos clientes `core` e `visual` concluídos; entrada em mundo no cliente gráfico e pilotagem seguem pendentes de interação manual.** A fase 2 adicionou 170 JARs externos ao núcleo preservado da fase 1 (`191` mods resolvidos no lock `0.2.0-core`, `218` mods carregados contando bibliotecas embutidas). A fase 3 não foi iniciada.

### Versões, lock e decisões

- **Base da fase 1 preservada integralmente:** Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21` e os 21 JARs da fase 1 sem alteração de versão (`Create 6.0.10`, `Aeronautics 1.3.3`, `Sable 2.0.7`, `Deep Seas 3.4.8`, `AeroClaims 0.9.5`, suíte FTB + `Architectury`, `JEI 19.76.1.484` + `MezzConfig 0.7.6`, `KubeJS 2101.7.2-build.381` + `Rhino 2101.2.8-build.91`, `FerriteCore 7.0.3`, `Mouse Tweaks 2.26.1`, `Sodium 0.8.15`, `SSRD 2.1.3`, `Distant Horizons 3.5.0`).
- **Infraestrutura (`tools/pack.py`):** estendido para suportar provedores oficiais `curseforge` e `github` (além de `modrinth` e `ftb-maven`), validação de `upstream_environment` com `side_override_reason` para libs de singleplayer (`almost-unified-ie`, `lithostitched`, `smartbrainlib`, `lets-do-foundation`), varredura recursiva de `pack/config/` e `pack/kubejs/`, e nomes de JAR com espaços/parênteses (`Super Factory Manager (SFM)-MC1.21.1-4.34.0.jar`).
- **Perfis `0.2.0` (`pack/lock.json` e `pack/catalog.json`):**
  - `core`: **190** cliente / **182** servidor (`dist/project-ascension-0.2.0-core.mrpack`, `dist/server-lock-core.json`).
  - `visual`: **191** cliente (acrescenta Distant Horizons `3.5.0`) / **182** servidor.
  - `fallback`: **189** cliente (sem DH e SSRD) / **181** servidor.
  - Mods exclusivamente cliente (`sides: ["client"]`): `mousetweaks`, `sodium`, `distanthorizons`, `athena-ctm`, `controlling`, `entityculling`, `fusion-connected-textures`, `just-enough-mekanism-multiblocks`, `searchables`. Nenhum deles entrou nos `server-lock-*.json` ou em `dist/core/server/mods/`.
- **Conjuntos integrados na fase 2:**
  - **Infra/unificação/QoL/perf:** `Almost Unified 1.5.1` + `AU: IE 1.0.1`, `Polymorph 1.2.0`, `Curios 9.6.1`, `Patchouli 93`, `Jade 15.11.0` + `Jade Addons`, `KubeJS Create`, `KubeJS Mekanism`, `Chapters 1.8`, `Create Aeronautics: Compatibility 1.1.3`, `Oritech Sable Compat 0.2.0`, `ModernFix 5.29.2`, `Entity Culling 1.12.3` (client), `spark 1.10.124`, `AppleSkin 3.0.9`, `Controlling 19.0.7` (client), `Nature's Compass`, `Explorer's Compass`, `Corpse`, `Waystones 21.1.48`, `Lootr`, `Sophisticated Backpacks/Storage`, `Functional Storage`, `Xaero's Minimap/World Map`, `Just Enough Mekanism Multiblocks` (client), `FTB Essentials 2101.1.10`.
  - **Create (16 addons, todos compatíveis com `6.0.10`):** `Steam 'n' Rails 1.8.2`, `TFMG Community Edition 1.3.3a` (em substituição ao original CurseForge), `Diesel Generators 1.3.16`, `Crafts & Additions 1.7.2`, `New Age 1.2.0` (`esl 1.0.3` embutido), `Connected 1.3.4`, `Enchantment Industry 2.5.5`, `Copycats+ 3.0.11`, `Design n' Decor 2.2b`, `Deco 2.2.0`, `Slice & Dice 4.3.4`, `Garnished 2.1.9.2`, `Power Loader 2.0.5`, `Jetpack 5.2.1`, `Stuff 'N Additions 2.1.5.a`, `Rechiseled: Create 1.1.1`.
  - **Tech P0/P1:** `Mekanism 10.7.20.86` (+ Generators/Tools/Additions), `Modern Industrialization 2.5.14` + `Extended Industrialization 1.16.5`, `Oritech 1.2.15`, `Immersive Engineering`, `Industrial Foregoing 3.6.40`, `PneumaticCraft 8.2.24`, `Ender IO 8.2.15-beta`, `AE2 19.2.20` + `AdvancedAE 1.6.12` + `ExtendedAE 2.2.41` (GitHub `GlodBlock/ExtendedAE` + `Glodium`), `Refined Storage 2.0.14` (+ Quartz Arsenal/Mekanism Integration), `Powah 6.2.10`, `Extreme Reactors 2.4.28` (`ZeroCore`), `Draconic Evolution 3.1.4.633` (`Brandons Core`, `CodeChicken Lib`), **`ProjectE PE1.1.0`** (CurseForge `226410:6611984`, MIT), `Re:Avaritia 1.4.6.r3`, `Actually Additions 1.3.26`, `Pipez`, `Modular Routers`, `XNet`, `SFM 4.34.0`, `Integrated Dynamics/Crafting/Tunnels/Terminals`, `CC: Tweaked` + `Advanced Peripherals`, `RFTools Base/Builder`, `Hostile Neural Networks`, `Productive Bees`, `Mystical Agriculture/Agradditions`, `Silent Gear`, `Replication`.
  - **Magia:** `Ars Nouveau 5.14.0`, `Iron's Spells 'n Spellbooks 3.16.5`, `Occultism 1.228.0`, `Forbidden and Arcanus 2.6.1`, `EvilCraft 1.2.104`, `Mahou Tsukai 1.36.32`, `Neo Vitae`, `Apotheosis 8.9.1`, `Artifacts 13.2.5`, `Relics`.
  - **Worldgen escolhido, fauna, agricultura e decoração:** `Regions Unexplored 0.6.3` (Overworld, 78 biomas) + `Nullscape 1.2.14` (The End, 3 biomas), `Naturalist 2.1.3`, `Alex's Mobs 1.22.17` (`Citadel 2.7.6`), `Farmer's Delight 1.3.4`, `[Let's Do] Vinery/Meadow/HerbalBrews`, `Handcrafted`, `Another Furniture`, `Supplementaries 4.1.10`, `Amendments`, `Beautify!`, `Cluttered`, `Chipped`, `FramedBlocks`, `Rechiseled`, `Every Compat`, `Factory Blocks`, `SecurityCraft`, `Construction Sticks`, e coleção `Macaw's` (11 módulos).
- **Configurações e scripts criados em `pack/`:**
  - `pack/config/almostunified/unification/materials.json` (caminho real do AU 1.5.1, prioridades `minecraft`, `kubejs`, `create`, `mekanism`, `modern_industrialization`, `immersiveengineering`, `oritech`, `enderio`, `ae2`, `tfmg`).
  - `pack/config/ProjectE/{common,mapping,server}.toml` (copiados do `PE1.1.0` real; `craftableTome = false`, `logFoundExploits = true`).
  - `pack/kubejs/{startup,server,client}_scripts/00_ascension_init.js` (bootstrap idempotente sem alterações de receitas de progressão — reservadas à fase 4).
- **Rejeições e substituições (11 no catálogo):** documentadas em [docs/phase2-rejections.md](../docs/phase2-rejections.md) (`GregTech CEu Modern`, `Thermal Expansion`, `Botania Revived`, `Lithium`, `ImmediatelyFast`, `Biomes O' Plenty`, `Terralith`, `Incendium`, `BloomingNature`, `Decorative Blocks`, `AllTheOres`).

### Evidências reais (macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64)

- Mundo da fase 1 salvo em `dist/p1/world-p1-backup`; heap do servidor de teste ajustado para `-Xms4G -Xmx6G` em `dist/core/server/user_jvm_args.txt`. EULA mantida exclusivamente em `dist/core/server/eula.txt`.
- **Pre-flight de JARs:** 170 JARs da fase 2 em `dist/p2/cache/`. Zero `modId` duplicado; `esl` embutido em `create-new-age`; `cryonicconfig` declara `[1.21,1.21.11]`; as 3 incompatibilidades declaradas (`projecte` vs `mekanism <=10.7.8`, `supplementaries` vs `farmersdelight <1.3.0` e `sodium <0.8.12-beta.1`) são atendidas pelas versões fixadas (`10.7.20`, `1.3.4`, `0.8.15`).
- **Lote 1 (`dist/p2/batch1.log`):** 140 JARs (após incluir `rechiseled` + `supermartijn642corelib`, exigidos por `rechiseled-create`) atingiu `Done (7.684s)`, exit `0`, Rapier inicializado em 4 dimensões.
- **Lote 2 completo (`dist/p2/batch2.log`):** 182 JARs atingiu `Done (9.410s)`, exit `0`. Almost Unified carregou `49.029/53.023` receitas em `464,2 ms` (resultando em `52.731`). Rapier inicializado nas 9 dimensões (`overworld`, `neovitae:dungeon`, `irons_spellbooks:pocket_dimension`, `mahoutsukai:reality_marble`, `the_nether`, `the_end`, `ae2:spatial_storage` e 2 dimensões de teste).
- **Extração real de registries e receitas (`dist/p2/audit_export_final.log` → `dist/p2/dumps/` e [docs/phase2-registry-summary.json](../docs/phase2-registry-summary.json)):**
  - `mods=218`, `items=56569`, `blocks=50294`, `fluids=568`, `entities=837`, `biomes=153` (`78` de `regions_unexplored`, `3` de `nullscape`), `dims=6`, `recipes=50369` (`291` tipos), `materialTags=763`.
  - Script temporário `tests/phase2_audit/export_registries.js` removido de `dist/core/server/kubejs/` antes do smoke test e dos builds.
- **Worldgen e smoke test in-world (`dist/p2/smoke_test.log`):**
  - Biomas localizados em mundo real: `regions_unexplored:autumnal_maple_forest` (`181` blocos), `regions_unexplored:bamboo_forest` (`181`), `regions_unexplored:prairie` (`320`), e no The End `nullscape:crystal_peaks` (`2195` blocos, `271 ms`).
  - 30 blocos reais verificados no dump posicionados via `setblock` (Create, TFMG, Diesel Generators, Crafts & Additions, Mekanism, MI, Oritech, IE, Industrial Foregoing, PneumaticCraft, Ender IO, AE2, Refined Storage, Powah, Extreme Reactors, Draconic, ProjectE, Re:Avaritia, Ars Nouveau, Iron's Spells, Occultism, Forbidden & Arcanus, EvilCraft, Neo Vitae, Sophisticated/Functional Storage, FramedBlocks, Macaw's, Regions Unexplored, Waystones) sem falhas.
  - Regressão fase 1: `sable assemble area 5 210 5 7 211 7` montou sublevel de 18 blocos (`3de658e6-e700-4b31-b225-f853125c57f1`, massa `5.0`, assento Create + madeira).
  - `spark tps`: `19.98 / 19.99 / 20.0 / 20.0 / 20.0 TPS` (mediana `4,7 ms`, p95 `12,1 ms`, CPU processo `2%`).
- **Save & reopen (`dist/p2/reopen.log`):** `Done (3.866s)`, exit `0`; `9/9` verificações `execute if block` retornaram `Test passed`; sublevel `3de658e6-e700-4b31-b225-f853125c57f1` persistido intacto (`Mass: 5.0`, `Y: 107.82`).
- **Builds e integridade (`tools/pack.py`):** `check`, `build`, `prepare` e `verify` concluídos para `core`, `visual` e `fallback`. ZIPs válidos, zero `.jar` embutidos, presença confirmada de `overrides/config/` e `overrides/kubejs/`, ausência de mods client-only nos locks de servidor.
- **Cliente gráfico no Apple M5 (`dist/p2/run_client.py`, com autorização do usuário usando `~/Documents/curseforge/minecraft/Install/` e `--gameDir` isolado em `dist/{core,visual}/client/`):**
  - `core` (`190` mods, `dist/p2/client_core.log`): Java 21.0.13.1+2 ARM64, OpenGL `4.1 Metal - 91.7` (Apple M5), Sodium `0.8.15`, SSRD `2.1.3` (`Standard Mode`, `MOD IS ACTIVE AND RUNNING`), `KubeJS Client` (`1/1` script sem erros), `Client resource reload complete!` e `Sound engine started` no menu principal em ~88 s.
  - `visual` (`191` mods, `dist/p2/client_visual.log`): mesma pilha + `DistantHorizons 3.5.0` (`[DistantHorizons] Config initialised`), atingiu `Sound engine started` no menu principal em ~108 s sem crash.

### Limitações conhecidas e avisos benignos

- **Média · Entrada em mundo no cliente gráfico:** os clientes `core` e `visual` abriram o menu principal no Apple M5 sem falhas, mas clicar para criar/abrir mundo e pilotar veículos segue dependente de interação manual (o macOS não expõe a janela Java à automação de cliques/teclas). `relics` e `create_sa` têm 2 mixins cliente ignorados no servidor; `create_jetpack 5.2.1` emite erro benigno de `ModConfigEvent$Reloading` no boot do servidor.
- **Baixa/Média · Every Compat (`19.746` blocos):** corresponde a `39,26%` dos `50.294` blocos registrados (maior volume: `Macaw's Furniture`, `2.440` blocos). Se o uso de RAM ou tempo de carregamento no cliente M5/Windows 16 GB ficar elevado, podar entradas em `pack/config/everycomp-entries.toml`.
- **Baixa · Loot tables/receitas opcionais sem mod alvo:** avisos esperados de `dndecor`, `create_connected` (dye_depot), `beautify`, `createdieselgenerators`, `create_sa`, `extendedae` (`ex_emc_interface`), `sfm`, `advanced_ae` (`ae2wtlib`), `productivebees` (`modularbees`), `factory_blocks` (`chipped:mason_table`) e `farmersdelight` (`silentgear/cutting/netherwood`). Ver [docs/phase2-rejections.md](../docs/phase2-rejections.md).
- **Baixa · Sable / `copycats`:** aviso `Unknown block: copycats:copycat_catwalk` ao aplicar tags de física; sem impacto nos testes de montagem e queda.
- **Nota · `ServerEvents.recipes` e `garnished`:** durante a auditoria, ativar `ServerEvents.recipes` acionou erros de parse do `kubejs-create` em receitas `create:filling` de `garnished` que usam `fluid_stack`/`fluid_tag`. Considerar na fase 4 ao manipular receitas Create via KubeJS.
- **Nota · Projeto CurseForge/GitHub:** `ProjectE` (`curseforge`) e `ExtendedAE` (`github`) podem exigir atenção ao importar `.mrpack` em launchers que aceitam apenas Modrinth no índice; usar `prepare` + cópia manual ou validar no Prism.

### Próximas três ações (retomada pelo Codex — iniciar fase 3)

1. **Validação rápida do cliente `0.2.0-core` / `visual` no Mac M5 (e Windows se disponível):** conferir tempo de carregamento/RAM com Every Compat, JEI/Almost Unified, máquinas base, `Xaero's`, `Entity Culling` e pilotagem de veículo pendente da fase 1.
2. **Fase 3 — Espaço e exploração:** resolver e fixar `Ad Astra` + `Ad Astra: Planets`, `Hybrid Aquatic`, `Aquaculture 2`, `Upgrade Aquatic`, `Deeper Oceans`/`Underwater Village`, `YUNG's` / `When Dungeons Arise` / `Seven Seas`, `The Lost Cities` e `Jurassic Reborn` (Projeto Genesis), mantendo `Create Cosmonautics` em sandbox separado.
3. **Balanceamento preparatório (ponte para fase 4):** revisar `docs/phase2-registry-summary.json` (763 tags de materiais, 291 tipos de receita) e configurar `custom_emc.json` / exclusões do ProjectE antes de abrir gates de progressão.

---

## Histórico da fase 1

## 29/12/2026 — Fase 1 · Núcleo e física

**Implementação entregue, aceitação parcial.** Cliente e servidor abriram mundos novos no Apple M5. A propulsão foi validada no servidor. A pilotagem pelo jogador segue pendente. A fase 2 segue por iniciar.

### Versões e decisões

- Minecraft 1.21.1, NeoForge 21.1.269 e Java 21 preservados. O catálogo e o lock em `pack/` cobrem 21 JARs externos no conjunto dos três perfis. O lock registra os IDs ou coordenadas Maven, hashes, dependências e lados. O índice de cada pacote referencia as origens oficiais. [Modrinth](https://modrinth.com/) · [Maven FTB](https://maven.ftb.dev/releases/dev/ftb/mods/)
- Create 6.0.10 inclui Flywheel 1.0.6, Ponder 1.0.82 e Registrate. Aeronautics 1.3.3 inclui Simulated e Offroad. Sable 2.0.7 e Deep Seas 3.4.8 compartilham Sable Companion 1.6.0. Deep Seas tem classificação beta no Modrinth. O manifesto interno limita a exigência de Sodium ao cliente, assim como o SSRD. [Aeronautics](https://modrinth.com/mod/create-aeronautics/version/demX2roU) · [Deep Seas](https://modrinth.com/mod/create-deep-seas/version/ZL3n46XL)
- FTB Library 2101.1.41, Teams 2101.1.12, Chunks 2101.1.25, Quests 2101.1.42, Ultimine 2101.1.17, XMod Compat 21.1.15 e Architectury 13.0.12. AeroClaims 0.9.5 beta tentava usar OPAC por padrão. Em `pack/config/`, definidos FTB Teams, FTB Chunks, 150 claims e 12 chunks forçados por equipe. O servidor confirmou os dois provedores e manteve os limites.
- A primeira tentativa com JEI 19.51.0.418 falhou pelo mínimo 19.53.0.425 do FTB XMod Compat. A conclusão preliminar da fase 0 sobre a faixa declarada pelo JEI foi revista. O NeoForge carregou **JEI 19.76.1.484 + MezzConfig 0.7.6** sem alterações ao JAR. FTB Quests registrou JEI como provedor e ativou a integração KubeJS. KubeJS 2101.7.2-build.381 inclui Better Advanced Tooltips build.1, confirmado no log. Rhino 2101.2.8-build.91 e MezzConfig são beta.
- `tools/pack.py` aceita `--profile core`, `visual` ou `fallback`. Sodium 0.8.15 está nos três clientes. SSRD 2.1.3 está em ambos os lados de core e visual, com distância inicial 64. DH 3.5.0 entra apenas no cliente visual. O autor registra teste com DH 3.5.0 e Sable 2.0.7 em SSRD 2.1.2. Escolhida a correção 2.1.3 para falhas de renderização. A combinação local ainda requer validação visual. [SSRD 2.1.2](https://modrinth.com/mod/ssrd/version/4xMI2jhY) · [SSRD 2.1.3](https://modrinth.com/mod/ssrd/version/tcD1DJlf)

### Evidência local

- macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64. Aceite da EULA autorizado pelo operador exclusivamente em `dist/core/server/eula.txt`. Servidor em loopback, whitelist e autenticação online. Instalação NeoForge copiada do bootstrap para instância independente, com mundo novo. Servidor encerrado via `stop`.
- `python3 tools/pack.py prepare both` por lado e `verify both` em core. Os três builds foram inspecionados quanto a integridade ZIP, ausência de JARs embutidos e correspondência entre índice e lock de servidor. Hashes dos clientes conferidos para core (20), visual (21) e fallback (19). Locks de servidor com 18, 18 e 17 arquivos respectivamente. Apenas o servidor core foi iniciado.
- `./run.sh nogui` atingiu `Done (3.721s)` e inicializou Rapier nas três dimensões. Em chunk temporariamente forçado, `sable assemble area 5 210 5 7 211 9` montou uma plataforma de madeira com assento Create e envelope Aeronautics. AeroClaims detectou o veículo. Com impulso linear (20, 35, 0), X passou de 6,500 para 8,300. Após `save-all flush`, parada e reinício (`Done (1.382s)`), `sable info a3c87da3-fa5d-4d7a-ac76-facc3d73c424` confirmou o mesmo subnível, massa 8,25 e posição (8,300, 201,572, 7,451). Forceload de teste removido.
- Boot com provedores FTB corrigidos atingiu `Done (1.151s)`. NeoForge completou os valores padrão dos dois TOMLs, incorporados ao pacote. Logs locais em `dist/p1/jei-old.log`, `first.log`, `reopen.log` e `ftb.log`. Avisos de refmap sem falha de inicialização observada.
- O perfil CurseForge foi criado com Minecraft 1.21.1 e NeoForge 21.1.269. O painel listou 19 mods. Os 20 JARs e os três arquivos de configuração na pasta do perfil coincidiram byte a byte com o cliente core. A validação do lock também rejeitou em memória o retorno do JEI 19.51.0.418 pelo requisito do XMod Compat.
- Após renovar a sessão, o cliente core abriu `New World` no CurseForge. O log do perfil em `logs/latest.log` registrou Apple M5 OpenGL 4.1 Metal, Sodium 0.8.15, SSRD ativo com solicitação de 64 chunks, 3.013 receitas, Rapier nas três dimensões, entrada do jogador às 00:31:27 e JEI inicializado em 1,325 s. Flywheel selecionou automaticamente instancing ao invés de indirect. Scripts gerados pelo KubeJS carregaram sem erros.
- Segundo ensaio no servidor com `function ascension_test:sled` e `sable info @l`. O trenó de massa 10, com assento, motor criativo Create e hélice Aeronautics, avançou de X 47,069 a X 59,069 até o batente, sem impulso de comando. Registro em `dist/p1/boot.log`. Chunks de teste liberados e servidor encerrado. Datapack em `tests/vehicle/`, excluído dos builds e copiado para o mundo descartável do cliente.

### Bloqueios e próximas três ações

1. **Alta · Veículo no cliente.** O macOS não expôs a janela Java à automação. Confirmar visualmente a corrida do trenó e a pilotagem no perfil **Project Ascension Fase 1**. [Guia de teste](../README.md)
2. **Alta · Gameplay e multiplayer.** Testar cinética, casco e mergulho em Deep Seas, Ultimine, equipe, permissões e rejoin. O servidor registrou zero jogadores durante os testes.
3. **Média · Renderização.** Comparar core, visual e fallback no cliente M5 e, quando disponível, no Windows. Registrar artefatos e eventuais falhas antes de fechar a aceitação da fase 1.

## Histórico da fase 0

**29/12/2026 · Fase 0 — Bootstrap concluído.** Validação de runtime parcial. O cliente gráfico e a abertura de mundo no servidor seguem pendentes.

## Entregas e decisões

- Mantidas as decisões do brief consolidado em 28/12/2026. A raiz agora tem instruções para o projeto, guia de instalação e regras para excluir instalações de teste, JARs, saves e logs do Git.
- `pack/catalog.json` documenta os candidatos avaliados no bootstrap. `pack/lock.json` fixa Minecraft 1.21.1, NeoForge 21.1.269, Java 21, FerriteCore 7.0.3 para ambos os lados e Mouse Tweaks 2.26.1 para o cliente. Modrinth fornece artefatos primários com IDs, tamanho e SHA-1/SHA-512. O instalador do NeoForge tem SHA-1 conferido contra o Maven oficial e SHA-256 calculado a partir do mesmo arquivo. FerriteCore declara NeoForge `[21.1.218,)` e Minecraft `[1.21.1,1.22)` no JAR. Mouse Tweaks é classificado como exclusivamente cliente no Modrinth e declara o mod ID `mousetweaks` no JAR. A API não declara dependências adicionais para os dois arquivos selecionados. [NeoForge 21.1.269](https://maven.neoforged.net/releases/net/neoforged/neoforge/21.1.269/) · [FerriteCore 7.0.3](https://modrinth.com/mod/ferrite-core/version/x7kQWVju) · [Mouse Tweaks 2.26.1](https://modrinth.com/mod/mouse-tweaks/version/9I21YYxf)
- JEI segue como candidato P0 para a fase 1. Os JARs 19.76.1.484, 19.64.0.455 e 19.51.0.418 trazem a faixa `[1.21, 1.21.1)` no manifesto interno, que exclui o limite 1.21.1. Os três arquivos ficaram fora do lock. Mouse Tweaks cobre o teste de separação por lado. [JEI 19.76.1.484](https://modrinth.com/mod/jei/version/Eynzc0hl) · [JEI 19.64.0.455](https://modrinth.com/mod/jei/version/iv3KiVkE) · [JEI 19.51.0.418](https://modrinth.com/mod/jei/version/ufHUqt9b)
- `tools/pack.py` valida o lock, gera o `.mrpack` para Prism e uma lista derivada para servidor, e prepara os dois perfis locais com verificação de hashes. O [README da raiz](../README.md) cobre também a instalação manual em perfil novo do CurseForge. Os JARs ficam em `dist/`. O servidor de teste usa loopback, whitelist e autenticação online.

## Evidências

- Ambiente local macOS 27.3 ARM64, Python 3.14.7. O Java do sistema era 26. Temurin 21.0.13.1+2 ARM64 foi baixado da Adoptium, conferido por SHA-256 e executado de `dist/bootstrap/runtime/`. [Build Temurin testada](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13.1%2B2)
- `python3 tools/pack.py check`, `build`, `prepare both` e `verify both` passaram. O cliente isolado contém dois JARs. O servidor contém somente FerriteCore. Dois builds geraram um `.mrpack` idêntico byte a byte. O índice e o lock derivado foram conferidos contra o lock principal quanto a plataforma, arquivos, URLs, tamanhos, hashes e lados. [Especificação do .mrpack](https://support.modrinth.com/en/articles/8802351-modrinth-modpack-format-mrpack)
- O instalador oficial com `--installServer .` concluiu em `dist/bootstrap/server/`. `./run.sh nogui` com Temurin 21 detectou Minecraft 1.21.1, NeoForge 21.1.269 e FerriteCore 7.0.3 e parou no aviso de EULA, com `eula=false`. Logs locais em `dist/bootstrap/neoforge-install.log` e `dist/bootstrap/server-smoke.log`.
