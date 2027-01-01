# Fase 21 • Gabriel • 01/01/2027

## 21.0 • Base verificada

Partida local fase20-quality-review 0905644 sobre c135a3a, 0.20.3-dev. Sem diff ou índice pendente. docs/FASE_21.md e phase20-integration/docs/FASE20_RESUMO.md já estavam fora do índice, preservados. Worktrees equipment dc69a70, minerals 97a3cc6 e progression aadb729 limpas. A V3 supera ee7d32e e já registra 206 itens, 238 rotas, 31 módulos, 80 equipamentos e 77 quests. Reaproveitar os ensaios V3 de arte e geração.

GitHub consultado em leitura. main e integracao/atualizacao-0.9.1 em 7b7886a. Cauê e Claude com dev3/cidades df8e118, claude/teste-cidades 4d9d930 e terreno/acesso c1e8ef2, duas últimas mais recentes que os refs locais. Não promover a base. Pendências de acesso, salvamento lunar, login e mundo sob responsabilidade compartilhada.

Edições restritas a ascension-core e phase20-integration. QA local em dist/f21 ignorado. Equipamento/estação, capítulos e economia divididos em arquivos exclusivos. Coordenação cuida de indústria, exploração, síntese, ensaio e handoff. Nenhuma alteração na distribuição. Próximo marco é fechar riscos de energia, interferência entre receitas, expedições e progressão antes dos ensaios agrupados.

## 21.1 a 21.4 • Implementação e primeiras validações

* 21.1. Estação valida dimensão e vida. Corrigidos Radial, energia descontada indevidamente na transferência, escudo por jogador, visão e voo. F21_GEAR.csv separa 80 peças e 861 encaixes individuais previstos. Arte preservada.
* 21.2. Sonda informa distância vertical e recarga sem carregar chunks. Mantida a certificação da equipe, a prova e o custo. Rotas consultadas na cópia de 7b7886a. A missão da Lua física não substitui a visita à Lua do Ad Astra na campanha.
* 21.3. Foram avaliados 60 candidatos, com ajustes no cajado, voo e varinha. 242 IDs protegidos na configuração e tags. Sem alteração direta de loot de sala, livro ou marcos da base.
* 21.4. Mantido o lote já iniciado quando outra receita passa a caber no mesmo painel. Acrescentada sonda de transferência com AE2 e Create. Sem ajuste numérico de chefes sem combate real. Compilador javac 26.0.2.1 com --release 21, usando os JARs locais. Gradle sem socket de lock, dedicado 0.9.1 sem Core sem permissão de bind no loopback. O primeiro servidor GameTest carregou os 126 capítulos, mas Rocketnautics esperava deepSpace no primeiro tick do mundo plano. Próximo ensaio síncrono antes desse tick, com log separado e sem alterar o mod externo.

## 21.5 • Síntese e pós-Star

Dois métodos adicionais de domínio e dois lotes em série autorizados pela insígnia. O gerador tools/star_f21.py calcula custos com sobras, alternativas e amortização. F21_STAR.csv e F21_STAR_COST.csv separam os casos. Sem novos itens ou redesenho. Primeira estrela com fábrica pronta e rota de Nether Star consome 3.052.800 FE internas no cenário de referência.

## 21.6 • Campanha

Cinco capítulos exclusivos do overlay com 82 missões, 82 tarefas de item e duas interações. Mantidos 236 IDs antigos. A checagem corrigida exclui 58 links visuais e encontra 1.336 missões compartilhadas e 82 próprias. Sem colisão, ciclo ou dependência órfã na referência. 1.418 missões no FTB. Testar em equipe e reconciliar novamente na base consolidada.

## 21.7 • Ensaio parcial

Em dist/f21/roundtrip.log, na cópia do mundo V3, a sonda recuperou a picareta com desgaste 33 e 8.192 FE. Passaram os 81 processos, simulação e efetivação via APIs AE2 e Create, 242 proteções, 80 equipamentos, 861 encaixes, NBT da máquina, missões e conflito com Radial. O primeiro ensaio de Radial falhou com afixo dormente. Corrigido o acesso ao componente do Apotheosis e repetido com sucesso. Sonda síncrona antes do primeiro tick com parada local. O runner GameTest encerra com exceção por tracker não iniciado. Vácuo ausente no plano. Não equivale a dedicado funcional, restart integral, viagens, benchmark ou multiplayer. Seguem o pacote isolado e a verificação de instalação.

## 21.8 • Entrega local e gate de integração

Revisão da base remota em 01/01. main e integração permanecem em 7b7886a. claude/teste-cidades chegou a 25b9a91. Ver F21_INTEGRATION_HANDOFF.md para a divisão dos bloqueios e procedimentos. Gate C fechado até coordenação e aprovação posterior. Nenhum commit, push, merge, deploy ou modificação de pack ativo.

Correção final de serviço das peças inquebráveis. A sonda antiga pressupunha gasto de FE também em item inquebrável com dano legado. Separados os casos de dano preservado sem débito e de ferramenta explicitamente danificável com reparo pago. Em dist/f21/checked.log, resultado final F21 offline + NBT errors=0, incluindo o afixo Radial, 861 combinações e 81 lotes. As 30 receitas externas com falha de parsing têm os mesmos IDs do dedicado sem Core. Persistem as limitações de inicialização, encerramento e cobertura de vácuo descritas em F21_PLAYTEST.md. Sem alegação de campanha completa ou validação de multiplayer.

Build 0.21.0-dev com 206 itens, 242 receitas, 80 equipamentos, 31 módulos, 82 quests próprias. SHA-256 do JAR 20d84ab356123fdefc992efe1d903d12ac2de1a0b9006e8e3e28437ebc100d2f. Matrizes, changelog no handoff, planejamento de ensaios e ZIP em dist/f21/artifacts. Verificações negativas do instalador, idempotência e cópia real dos 336 mods validados por SHA-512. Duas aplicações na cópia verificaram 53 arquivos com o datapack opcional, total de 337 JARs, sem sonda. A integridade final fica em SHA256SUMS. Próximo trabalho é testar o cliente atualizado e o dedicado regular em cópias separadas, incluindo retomada de save, viagens e duas contas.

## 01/01/2027 • Reconciliação para integração de código

Gabriel autorizou integrar o código próprio da Fase 21 na main e preservar o trabalho independente de Cauê. A main remota permanece em 7b7886a, com o lock idêntico ao ensaiado. O relatório de acesso 2 (5d9fbe8) melhorou a acessibilidade de 42 construções, com alvos ainda inacessíveis na ilha Genesis e no observatório de Mercúrio. O relatório de cidades (25b9a91) reprova seis modelos e deixa esportes inconclusivo. Esses avanços não serão incorporados. A comparação de 275b7c1 até 25b9a91 completa a lista remota de mudanças recentes da branch de cidades. Nenhuma interseção identificada com os arquivos próprios nas referências locais e nos deltas recentes consultados. Grafo de quests, seis testes Node e hashes dos artefatos novamente conferidos.

A autorização abrange a integração do código e dados próprios no GitHub, mantendo o overlay separado do pack ativo e sem publicar release, modificar a hospedagem ou promover as branches de Cauê. Os critérios de homologação em gameplay e multiplayer continuam pendentes. O commit de integração deve partir da main atual e acrescentar os arquivos próprios na versão local mais recente, sem alterar arquivos preexistentes da main.

## 01/01/2027 • Correções locais 0.21.1-dev

Worktree dedicada sobre 1511090, separada do pack ativo e da Fase 22. Mudanças exclusivas em ascension-core e phase20-integration. O JAR tem SHA-256 `92b66047990858fbcc3187cc3185f217e84a60e32f016371515e2a88a10d8c98`. Nenhum JSON de receita mudou. A conferência com a 0.21.0-dev encontrou diferenças apenas em classes Java, versão e traduções.

- A receita minecraft:repair_item criava uma peça vazia ao combinar dois equipamentos com módulos e 16.000 FE no total. Agora a bancada e o rebolo recusam a combinação protegida. A bigorna recusa sacrificar a peça carregada ou modular e preserva o reparo com liga.
- A missão opcional 6A5FAF1D69F49518 usa o filtro do FTB para aceitar Fragmento ancestral ou suporte de poções, sem trocar IDs. O validador usa os 236 IDs de 77 missões da V3 em quests_v3.csv. Passou em cópia sem Git e rejeitou duas mutações, uma no filtro e outra no ID da tarefa.
- Build com alvo 21 e sonda separada. Passaram seis testes Node com os JARs da base, a geração de 206 itens e 242 receitas, o grafo de 1.418 quests e os testes de conflito do instalador. Duas instalações na mesma cópia dos 336 mods da base verificaram 47 arquivos por aplicação e 337 JARs finais.
- Dedicado NeoForge 21.1.269 com Temurin 21, 1–6 GiB, loopback e mundo de QA V3 copiado. Em dist/f21/dedicated.log, sem o bônus, passaram os 15 caminhos de receita do overlay, 242 proteções, os dois itens aceitos e dois recusados na tarefa arcana, 81 lotes, AE2, Create, cabo e funil com Mekanism, nove perfis de reparo, 80 equipamentos, 861 encaixes, tanque lunar em vácuo, estação e claims simulados. Os mesmos 30 IDs de erro de parsing já constavam na base sem Core.
- A primeira execução de f20test teams registrou dois erros por esperar fragmentos sem o datapack opcional. Os dois chefes entregaram zero como previsto nessa instalação. A sonda passou a consultar o pacote selecionado e a verificar as tabelas também em f20test rejoin.
- Em dist/f21/restart.log, após save-all flush e stop, f20test resume retomou o lote e a picareta com Toque Suave, capacidade 48.000 FE, carga 8.192 FE e desgaste 33. f20test e f20test rejoin passaram com o bônus ativo, inclusive a separação de equipes e a contagem de um fragmento do Wither e três do Ignis nas tabelas com crédito.
- No ensaio extra de desativação do bônus a quente com sondas e reconexões simuladas, o watchdog encerrou a cópia após um tick de 60,11 s. A pilha em tick de nível não isola a causa. Evitar troca a quente e encaminhar a reprodução para a avaliação de performance conjunta. A cópia de QA foi separada do próximo ensaio. Nenhuma mudança no limite de tick, no pack ou no servidor hospedado.
- No ensaio separado sem bônus (dist/f21/no-bonus.log), o watchdog encerrou o dedicado 60 s depois de Done, antes dos comandos de QA. A amostra de pilha mostra CC:Tweaked em onServerStarted, reconstrução das abas criativas, fachadas do AE2 e cálculo de colisão no cache do ModernFix. Nenhuma causa isolada. Relatórios de 02:19:48 e 02:24:12 em dist/f21/qa/crash-reports. A detecção alternativa de itens já tinha passado sem o bônus na primeira execução. A ramificação sem bônus da sonda de loot atualizada ficou pendente.
- Antes de ativar o overlay, comparar o boot em ambiente estável com a base consolidada, repetir f20test teams sem bônus, verificar o cliente, viagens e duas contas reais. A avaliação de desempenho e a integração de código com a Fase 22 continuam separadas.

## 01/01/2027 • Revisão de crafts

Delta local sobre `77b9120`, com o mesmo JAR 0.21.1-dev. O [relatório de receitas](F21_CRAFT_REVIEW.md) cruza 242 rotas internas, 80 equipamentos, 31 módulos e 69 receitas nativas. Os sete minérios refinados ganham usos diretos. Dez rotas de oficina foram adicionadas. Quatro receitas nativas passaram pela oficina, totalizando 18 substituições. O escopo cobre o overlay e sua sonda de testes.

- Geração reproduzida. O JAR manteve o SHA-256 `92b66047990858fbcc3187cc3185f217e84a60e32f016371515e2a88a10d8c98`. Passaram seis testes Node com os JARs da base, o grafo de 1.418 quests e os testes do instalador. Duas aplicações na cópia dos 336 mods verificaram 48 arquivos por aplicação e 337 JARs finais.
- O dedicado em `dist/f21/workshop-live.log` carregou 11 scripts KubeJS e registrou zero falhas nas receitas do evento. A comparação encontrou os mesmos 30 IDs de terceiros com erro de parsing presentes no log da base. Passaram 246 proteções, 81 lotes próprios, 80 equipamentos e 861 encaixes. A cadeia AE2 → Refinaria → Create terminou sem erros na sonda.
- O ensaio inicial da oficina confundiu o Amuleto Orbital passivo com um acessório recarregável. O fixture recebeu um nome e a sonda passou a aplicar energia somente às peças com essa capacidade. O build e o instalador mantêm a sonda fora do pacote.
- O dedicado reabriu o mundo e registrou `Done` em `dist/f21/workshop-restart.log`. O watchdog encerrou o processo antes de rodar os comandos pendentes. A amostra de pilha capturou carregamento de classes durante o início do Create Enchantment Industry. A causa da demora continua sem isolamento.
- O GameTest em `dist/f21/workshop-gametest.log` montou nove receitas de bancada, conferiu a devolução intacta dos oito gabaritos e validou o registro do lote Powah. A sonda síncrona terminou com zero erros, inclusive ao restaurar a máquina de teste a partir do NBT. Após salvar, o encerramento antecipado do GameTest registrou o erro conhecido do tracker ainda ausente. Ficam pendentes a cadência em sobrevivência, a execução do lote no Orb e o uso das novas rotas nos autocrafters de terceiros.

## 01/01/2027 • JEI, Powah e autocrafting em jogo

- O cliente isolado com o Core do commit `88e33ff` exibiu 12 páginas no JEI, incluindo as dez receitas novas e as duas referências de Powah. Verificadas as quantidades na interface renderizada. Logs e capturas em `dist/f21/craft-practice/client/` na cópia de QA.
- O dedicado descartável com o Core compilado da main em `b14c9ca` produziu 1 Spirited por 1.000.000 FE, 3 Spirited por 2.500.000 FE e 16 Nitro por 20.000.000 FE. A rede AE2 fabricou oito brocas devolvendo o único molde com todos os componentes e processou dois lotes Spirited com retorno de seis cristais pelo funil e ejetor. O log `dist/f21/craft-practice/dedicated-final.log` registra `WORKSHOP COMPLETE OK` e salvamento do mundo de teste.
- A sonda passou a fornecer ao planejador AE2 o nó solicitante e a aguardar a devolução do molde depois que a CPU recebe a produção. No processamento, o provedor em modo de bloqueio recebeu de volta o resultado antes de enviar o lote seguinte. As receitas do overlay passaram com essas condições. O ensaio não cobre Refined Storage nem a cadência de uma campanha em sobrevivência.
