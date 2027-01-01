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
