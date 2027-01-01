# Fronteira da Fase 20

Base verificada em c135a3aaca4087792a0d4dbbd35fd91533962765. A especificação local em docs/FASE_20_MATERIAIS.md pertence ao usuário e permanece intacta. Apenas ascension-core/ e phase20-integration/ entram no diff. Perfis e worktrees em dist/f20/ são descartáveis. Nenhuma mudança na distribuição ou no trabalho da 0.9.1.

* fase20-integration recebe as branches locais por dependência. fase20-core cuida do registro e build. Materiais, máquinas e quests partem do núcleo. fase20-minerals controla apenas feições aditivas, loot próprio e prospecção. fase20-equipment controla equipamento, arte vestida e acessórios. fase20-progression controla gates, combate e ajustes de terceiros.
* Namespace ascensioncore, separado de ascension. O gerador grava o catálogo no JAR. raw_<metal>, <metal>_ore, <metal>_sample e <metal>_ingot (cryonite_crystal para Cryonite). ascension:ascension_core continua do KubeJS. ascensioncore:ascension_star exige qualificação da era X.
* O overlay é copiado apenas em perfis independentes. Não incluir novas entradas de lock no pacote distribuído. Sem retrogen, troca de mapas, novas estruturas, alterações globais de rede, capítulos existentes ou loot de terceiros em estruturas.

## Contrato da V3

Base local de Gabriel em `87a8057`, branch `fase20-quality-review`. O delta acrescenta `ascensioncore:modification_station`, 31 itens `module_*` e componentes de pilha `modules` e `shield_recovery`. Os dados antigos de FE e modo continuam em `gear_energy` e `gear_active_mode`. A ausência do componente modular equivale a zero encaixes ocupados. A versão 1 contém até oito referências, estado de ativação e filtro. A estação bloqueia edições de versões e IDs desconhecidos. O dano vanilla continua gravado durante a indestrutibilidade. O reservatório de cada peça é independente. A lista de IDs e a origem estão em [MATERIALS.csv](MATERIALS.csv), [MODULES.csv](MODULES.csv) e [RECIPES.csv](RECIPES.csv).

Antes da integração pós-0.9.1, conferir cobertura de EMC zero e Replication, candidatos recuperáveis em construções, equivalência de custo das rotas de módulos e os 11 ajustes de receitas externas. Reconciliar com Cauê o voo permitido, a mobilidade em claims, a certificação por equipe e a fonte de Astrálio em Fobos. O capítulo modular usa detecção de itens para conduzir o aprendizado. A conclusão de uma missão de item não certifica o clique na estação. As alterações ficam no overlay da Fase 20 desativado.

Os efeitos usam eventos de dano e coleta, verificações locais de equipamento, pulso de ímã a cada dez ticks e passivos a cada 20 ou 80 ticks. O voo processa o impulso por tick. O corte verifica até 25 posições e respeita alcance, chunks, dureza, linha de visão e autorização do servidor. A estação sincroniza as pilhas e quatro valores de menu. Os efeitos visuais das máquinas acompanham o estado de operação.
