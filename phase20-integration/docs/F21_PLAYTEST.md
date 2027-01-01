# Roteiro de aceitação • 0.21.1-dev

Usar [instalações descartáveis](F21_INTEGRATION_HANDOFF.md) e manter o mesmo hash nos dois lados. Uma pessoa joga, a outra anota a primeira dúvida e troca de função no marco seguinte. Para testar solo, concluir a etapa antes de criar a equipe. Para quatro, repetir o caso de isolamento com uma segunda dupla.

## O que já foi observado

| Ensaio | Resultado e alcance |
|---|---|
| Build local e arquivos | Compilação Java com alvo 21. 206 registros com modelos, 152 receitas de bancada, 9 de mistura e 81 processos. Três categorias industriais. Sem lacunas no cruzamento estático. Catálogo e matrizes disponíveis no ZIP |
| Scripts em isolamento | Seis testes Node com API simulada e dados dos JARs. Grafo estático de 1.418 quests acíclico e sem referência ausente. 236 IDs legados preservados. 121 capítulos da base mais cinco próprios |
| Dados no NeoForge | A sonda verificou receitas, 242 proteções, 82 alvos de item e duas interações. FTB carregou 126 capítulos e 1.418 quests. Verificar ainda a execução das interações e a experiência pelo JEI |
| Indústria | Ticks controlados, 81 lotes, sinal, saída cheia, rotação, FE, estrutura incompleta, troca de receita, serialização e restauração do controlador em memória. Inserção via API AE2 e extração via API Create com simulação e efetivação. Falta montar as redes e medir em jogo |
| Save legado | Cópia do mundo de QA V3 forneceu a picareta de Ascêndio com Toque Suave, desgaste 33, 8.192 de 48.000 FE. A 0.21.1-dev retomou o equipamento e o refino após reinício do dedicado. Falta migração completa de um mundo jogado |
| Equipamentos | Sonda com jogador sintético. 80 perfis, 2.480 pares avaliados e 861 aceitos individualmente. Afixo Radial real, encaixe e retirada, custos, desgaste, campos, reparo e limites. O dedicado verificou o tanque no vácuo lunar com jogador simulado. Gema Radial e viagem real pendentes |
| Referência V3 | Amostra de 974 chunks, transporte de energia por Mekanism e cenários simulados de claims e equipes servem para comparação. Não há duas contas autenticadas nesta rodada |

### Histórico do ambiente anterior (0.21.0-dev)

Na primeira rodada, o dedicado sem Core falhou ao abrir o socket local. No GameTest plano, faltou o espaço profundo esperado por Rocketnautics. O ensaio isolado roda no evento de servidor iniciado e solicita parada antes do primeiro tick do universo. O encerramento padrão consulta um testTracker ainda nulo. O resultado da sonda deve ser lido separadamente do encerramento do processo. Houve avisos/erros externos de parsing de receitas, cache de perfil no ProjectE e sincronização do Create Jetpack. Reavaliar no mesmo cenário com e sem Core em dedicado normal. Não atribuir ao Core ou ignorar na promoção sem comparação. O teste de vácuo foi pulado explicitamente. Sem sessão jogável ou cliente 0.9.1 completo.

### Regressões de 0.21.1-dev

No dedicado de teste, `f20test` valida o filtro da tarefa 681E8BE4AEF949B9. Sem o datapack opcional, confira também a detecção de um suporte de poções no inventário no cliente. Com o bônus, teste o fragmento em outra equipe. O filtro e um bloco de terra devem ser recusados.

`f20test industry` verifica o reparo em nove perfis, com carga, módulos ativos e módulo desativado sem carga. Na bancada e no rebolo, a combinação protegida deve ficar sem saída. Na bigorna, troque a liga por uma segunda peça equipada e confira se a saída anterior desaparece. Teste o reparo normal com liga e confira módulo, desgaste e FE. Verifique também o texto da dica no cliente.

Em cópia de QA, `save-all flush`, `stop` e nova inicialização seguidos de `f20test resume` confirmaram a peça e o refino. `f20test rejoin` passou com a recompensa opcional ativa. A tentativa adicional de desativar o datapack a quente e executar sondas com três reconexões no mesmo ciclo resultou em parada pelo watchdog (60,11 s). A pilha não identifica o mod responsável. Use instalações separadas e desligadas para comparar versões. Não alterar limites globais do servidor.

Uma terceira partida do dedicado, sem o datapack e com outra cópia do mundo V3, excedeu o limite de 60 s durante a construção de abas criativas, antes dos comandos. A pilha passa por CC:Tweaked, AE2 e ModernFix. Falta isolar o custo e confirmar a sonda de loot revisada sem bônus. As duas alternativas da missão já passaram com o pacote desligado e ligado.

## Survival, do spawn à segunda linha

Registrar versão, seed, perfil, modo, duração, equipe e marcos iniciais. Começar sem comandos de concessão, teleporte, itens criativos, recompensas de administrador ou atalhos de outro mundo. Usar o comando de certificação previsto no jogo. Em cada passo, guardar o ID da quest, receita exibida, contagem antes/depois e o que o jogador entendeu do texto.

1. **Mundo novo.** Confirmar livro e mapa geral, entrar nas cinco abas opcionais sem liberar itens, cumprir as eras iniciais do livro compartilhado. Procurar receita da sonda e painéis da indústria no JEI. Testar uma emissão antes da era. Esperar recusa sem gastar a ametista.
2. **Subsolo.** No marco V, usar a sonda e verificar recarga, direção e diferença de altura. Coletar Ascêndio com diamante. Refazer a prova com Toque Suave e com Fortuna em blocos distintos. Emitir e reemitir a amostra. Formar a Refinaria conforme [oficina](INDUSTRY.md), garantir duas saídas e produzir liga, rotor e picareta. Observar retorno ao remover uma parte.
3. **Oceano.** No marco VI, encontrar Abíssio em bioma profundo, deslocar-se sob o leito e voltar de barco. Comparar tempo de quebra e ar com e sem peças abissais. Validar a primeira estação em posse e interação onde exigida. Instalar, desativar, evoluir e retirar um módulo. Registrar saldo de FE e materiais.
4. **Espaço.** Seguir [o percurso detalhado](F21_EXPEDITIONS.md) com retorno após cada destino. Confirmar Controlador Aeroespacial e foguete T1 antes de Lunário. Conferir Ad Astra, Desh, Farol Orbital e era da Lua. Só testar a Lua física numa cópia separada e com restauração garantida. Testar Fobos com T2, Marte, Vênus e Glacio. Checar O₂, frio, calor, combustível e retorno com inventário. Confirmar que a amostra de Astrálio continua dependente da era mesmo se houver coleta antecipada.
5. **End.** Lutar sem equipamento que dependa das ilhas exteriores. Cronometrar apenas a busca em ilhas elegíveis. Trazer Vóidio e fruta do coro, cultivar com certificado e comparar custos. Completar as sete linhas e a certificação de Ascensão. Conferir que amostra física e descoberta são estados distintos.
6. **Energia e combate.** Executar os casos da [matriz de bosses](F21_BOSSES.md). Comparar 239 e 240 FE no reparo natural sem Eficiência. Verificar que a remoção de Indestrutibilidade recupera o dano anterior. Testar Escudo I e II com carga insuficiente e troca de peça. Acionar voo apenas onde permitido. Conferir visão com poção independente antes e após logout.
7. **Economia.** Tentar registrar itens protegidos nas redes de matéria e EMC, inclusive formas compactadas, padrões anteriores e equipamento carregado com módulo. Tentar reciclar e desmontar em circuito fechado. Investigar ganho líquido sem insumo, energia ou avanço. Conferir as duas rotas do Cajado Caótico, a Time Wand e o módulo gravitacional, além dos casos de [economia](ECONOMY_AUDIT_F21.md). Observar se um usuário sem estágio ganha acesso ao receber um item.
8. **Star.** Montar o Fabricador sem usar itens pós-Star. Cumprir os oito domínios, testar uma variante com âmbar e outra com essência. Conferir catalisador e 1.228.800 FE no lote final. Obter oito insígnias e reservar uma. Montar os lotes em série de carcaças e bobinas, conferir saída de quatro e insígnia preservada. Comparar custo da segunda Star com [a estimativa](F21_BALANCING.md). Registrar onde a produção travou e se é possível paralelizar.

## Coop com duas contas autenticadas

| Passo | Ação de A e B | Aceite |
|---|---|---|
| 1 | Entrar, abrir o livro, criar equipe e claim, sair e retornar. Repetir com B fora do grupo | Sem timeout, perda de progresso ou permissão indevida |
| 2 | A minera e certifica. B recebe bruto, solicita reemissão com ametista, troca de equipe e consulta novamente | Mesma descoberta na equipe. Outra equipe não a herda. Amostra transferível não cria o marco |
| 3 | A opera estação. B tenta shift-click simultâneo, troca de dimensão, desconexão e reconexão. Repetir em claim sem acesso | Somar bancada, chão e inventários. Uma peça e um módulo, sem duplicação, troca remota ou consumo indevido |
| 4 | Quebrar em 3×3 e 5×5 na borda de claim. Alternar Ultimine, afixo e gema Radial, filtro, Silk e Fortuna. Encher inventário | Conferir cada alvo, drops e energia. Nada quebra fora da permissão ou do carregamento. Área não se acumula |
| 5 | Alternar peitoral após golpe, transferir carga com Eficiência, desconectar no ar, voltar e pousar | Sem ganho de FE, escudo restaurado por troca, voo infinito ou perda de efeito legítimo |
| 6 | Voar juntos, reconectar com A no destino, retornar com B e repetir reentrada | Conferir posição, traje, O₂, módulos, quests, combustível e log de pacotes. Capturar a primeira falha para Cauê |
| 7 | Usar rede AE2, correia/funil Create e cabo Mekanism. Parar por redstone, retirar FE, bloquear saída, descarregar o chunk e reiniciar | Contagens e FE conciliadas, progresso válido, um resultado por lote. Sem item fantasma ao reconectar a rede |

## Saves e desempenho

- Criar três cópias independentes. Usar base limpa para referência, mundo novo para survival e backup V3 para migração. Registrar hashes, poços de teste e coordenadas. Comparar chunks antigos e novos sem retrogen. Reabrir após parada normal, inclusive com carga, equipamento danificado, NBT de módulos, máquina em processamento, claims, certificação e objetivos parciais. Restaurar o backup completo em caso de falha.
- Ensaio local em macOS 27.3 arm64, Java Temurin 21.0.13.1+2, heap 2–7 GiB e zero jogadores reais. O dedicado de referência usava distâncias 8/5. O GameTest plano pré-tick não sustenta uma comparação de tempos, RAM ou MSPT. O JAR passou de 810.857 para 803.765 bytes com empacotadores diferentes, quatro processos adicionais, sem novos modelos ou renderizadores. Isso só descreve o conteúdo.
- Em hardware idêntico, comparar base limpa, V3 e F21 com mesma seed, perfil, Java, heap e distâncias. Usar mundo novo por variante, ou clones compatíveis. Medir boot até pronto, entrada de ambos e JEI, depois cinco minutos ociosos e dez com as três máquinas, automação, voo e mineração. Registrar RSS máximo e estável, pausas de GC, FPS do cliente, MSPT mediano e p95, TPS e total de lotes. Repetir só discrepâncias relevantes. Nenhuma alteração global de JVM ou renderização.
- Para cada caso anotar esperado, observado, estado, horário, trecho de log, reprodução mínima, responsável e versão. Falha de login, corrupção, duplicação, quebra indevida, trava de viagem ou regressão própria impede promoção.
