# Verificação da Fase 20

Base controlada 0.9.0 com hotfix em c135a3a. Evidências locais em dist/f20/, fora do Git. Os mundos e os perfis de QA são descartáveis. O teste de equipe simula conexões internas no dedicado. Credenciais, autenticação remota e hospedagem ficam fora desse ensaio.

## Verificações de conteúdo

* Servidor core com 339 JARs externos conferidos por SHA-1 do lock. O perfil isolado de cliente teve 370. Cliente demo em Java 21 ARM64, Apple M5, Metal OpenGL 4.1, com rede desligada. O mundo de controle reabriu pelo Quick Play. O log confirmou entrada local, carregamento de 76.573 receitas, 125 capítulos, 1.402 quests e 7 tabelas, registro das duas categorias do Core e conclusão da inicialização do JEI em 58,37 s. O cliente foi encerrado por sinal. A interface em jogo e o salvamento no encerramento do cliente não foram inspecionados. Duas explicações e a dependência do anel foram revistas no livro depois do teste gráfico.
* No dedicado original eram 121 capítulos e 1.336 quests. O overlay inclui 23 quests de prospecção, 17 de indústria, 11 de síntese e 15 de equipamentos. As 202 referências de ID próprias não colidiram com a base nem com os 5.805 IDs identificados na integração da 0.9.1 em c92c23f. O gerador verifica ciclos e liga os capítulos à campanha e ao grupo Indústria sem escrever em nenhum arquivo anterior.
* Cinco testes Node, incluindo as 11 substituições contra receitas originais nos JARs. Python confere as duas traduções, o grafo dos oito domínios, custo por lote, compactação, os modelos, as seis receitas pós-Estrela e as texturas vestidas. A galeria dos ícones foi inspecionada. O build usa bytecode 21. O compilador avisa sobre API de seta do JEI depreciada na versão fixada.
* O primeiro ensaio real mostrou que a enumeração de tags via KubeJS não aplicava as três restrições do Replication. A correção gera os dados a partir dos modelos do JAR. Outro ensaio executou os comandos de criação e ingresso de equipe no mesmo tick e o FTB terminou a entrada após a asserção. A sonda de teste passou a separar ações em ticks e a verificar a equipe ativa.
* O bloco de controle em 0 160 0 sobreviveu à atualização do mundo. Uma refinaria em 3 161 3 salva com uma unidade bruta, uma amostra e 50/100 ticks voltou no mesmo ponto. Injetar os 3.200 FE restantes terminou o lote, entregando dois lingotes, uma amostra e zero FE. O comando de loot contra um veio natural de Ascêndio com picareta de diamante retornou o bruto. Com Toque Suave retornou o bloco.

## Minérios em chunks novos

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

## Base e regressões

A segunda atualização das referências encontrou atividade de menu e terreno. A integração 0.9.1 altera o lock, sete capítulos, dados de construções e loot. O arquivo de eras mudou o número da versão e preservou os marcos na revisão consultada. A consulta textual às tabelas de loot e metadados das construções não encontrou os 12 IDs das saídas ajustadas. Ainda é necessário reconciliar os itens efetivos das salas e barris. A base de teste já registra falhas de receitas de terceiros, loot do DnDecor e referência de tag do Jurassic Reborn. O primeiro boot com o conjunto completo teve as mesmas 60 linhas de erro do RecipeManager e 291 do LootDataType que o controle, sem atribuição a registros do Core. O teste sem rede também registra falhas de serviços externos.

## Sonda do servidor dedicado

Em dist/f20/validation.log, `f20test` consultou 128 registros. O ProjectE não atribuiu valor a nenhum deles e as três exclusões do Replication estavam presentes em todos. O RecipeManager do dedicado carregou 76.245 receitas. As 11 receitas alteradas e a alternativa de Infinity foram localizadas e serializadas com ingredientes do Core. Os testes de carga de quatro ferramentas e acessórios, cópia de pilha, 66 predicados de tarefas de item do FTB, controles de movimentação e todos os 43 processos passaram. Cada lote foi executado pela capacidade de itens e energia e pelo ticker da entidade real em área descartável. A sonda verifica o bloqueio sem amostra, a quantidade produzida, o consumo e a preservação do catalisador.

`f20test teams` conectou três jogadores simulados em duas equipes. O servidor negou emissão antes da era e sem bruto, exigiu uma ametista, preservou o bruto e autorizou a reposição para o segundo membro. A outra equipe não herdou essa descoberta. No mesmo ensaio, a broca da equipe extraiu os nove blocos com custo de 2.880 FE e a externa quebrou zero no claim. As tabelas de Wither e Ignis foram executadas com e sem crédito ao jogador. Atribuíram um e três fragmentos apenas com crédito. Não houve luta nem alteração em IA. O ensaio com contexto de loot e o teste de receitas não medem dificuldade de combate nem substituem a fabricação manual em máquinas de terceiros.

No reinício seguinte, dist/f20/rejoin.log confirmou a reabertura do livro com 1.402 quests, o ingresso dos três jogadores e `F20 teams reopen=true errors 0`. O membro da equipe pôde solicitar nova amostra sem portar o bruto e o jogador externo com a mesma era ainda teve de fornecer prova. O FTB transferiu os títulos e textos inline de SNBT ao arquivo de idioma do perfil no primeiro salvamento. Por isso o instalador oferece --bosses-only para a etapa em que o mundo só é criado depois da instalação.

O pacote de teste foi extraído em cópia descartável. O instalador recusou a ausência do marcador, conferiu os hashes e repetiu a instalação sem mudar os arquivos antes do primeiro boot. A comparação do pacote com o dedicado foi feita antes da normalização do FTB no ensaio de mundo novo.

## Perfil de mundo novo

Comparação única no mesmo Mac, Java 21, heap de 2 a 7 GiB, seed 202020, distância e simulação 4, 339 mods externos e nenhum jogador. Cada pasta começou sem mundo e sem configuração gerada pelo primeiro boot. O segundo perfil incluiu o JAR e as alterações de dados da fase. Nenhum dos dois recebeu a sonda de testes. O ponto final foi salvar um bloco de controle e encerrar o servidor. Os tempos entre a inicialização e o encerramento variaram.

| Medida | Controle baseline.log | Fase 20 cold.log |
|---|---:|---:|
| Primeira linha do ModLauncher até Done, aproximado | 75 s | 78 s |
| Intervalo informado pelo DedicatedServer em Done | 35,615 s | 34,485 s |
| Memória residente máxima, /usr/bin/time -l | 4.837 MiB | 5.525 MiB |
| Pico de memória do processo, peak memory footprint | 8.742 MiB | 8.891 MiB |
| Receitas do servidor | 76.132 | 76.245 |

O footprint subiu 149 MiB e o máximo residente subiu 688 MiB. Uma execução por perfil não separa o efeito do Core de variações de cache, coleta de lixo e memória comprimida. Isso não valida o orçamento de desempenho da 0.9.1. O perfil frio não teve erros com IDs da Fase 20 e as contagens de erros de loot e receitas ficaram iguais às do controle.

## Parecer de release

O complemento está disponível para ensaio local. A integração definitiva continua bloqueada pela ausência da 0.9.1 na main e pela validação conjunta pendente. O teste local de entrada em modo demo e as conexões simuladas não validam autenticação, Packet Fixer, timeout de hospedagem ou coop com duas contas. Ainda faltam sessão survival com viagens e retorno, duração real da progressão, avaliação das telas e dos trajes vestidos, transporte efetivo com Sable, balanceamento de afixos e magia, automação por redes externas e desempenho com jogadores. O teste do Sable verificou a tag e o caminho no código, sem montar um veículo. A lista de instalação e rollback está em FASE20_INTEGRATION.md.
