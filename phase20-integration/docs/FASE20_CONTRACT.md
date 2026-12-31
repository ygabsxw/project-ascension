# Fronteira da Fase 20

Base verificada em c135a3aaca4087792a0d4dbbd35fd91533962765. A especificação local em docs/FASE_20_MATERIAIS.md pertence ao usuário e permanece intacta. Apenas ascension-core/ e phase20-integration/ entram no diff. Perfis e worktrees em dist/f20/ são descartáveis. Nenhuma mudança na distribuição ou no trabalho da 0.9.1.

* fase20-integration recebe as branches locais por dependência. fase20-core cuida do registro e build. Materiais, máquinas e quests partem do núcleo. fase20-minerals controla apenas feições aditivas, loot próprio e prospecção. fase20-equipment controla equipamento, arte vestida e acessórios. fase20-progression controla gates, combate e ajustes de terceiros.
* Namespace ascensioncore, separado de ascension. O gerador grava o catálogo no JAR. raw_<metal>, <metal>_ore, <metal>_sample e <metal>_ingot (cryonite_crystal para Cryonite). ascension:ascension_core continua do KubeJS. ascensioncore:ascension_star exige qualificação da era X.
* O overlay é copiado apenas em perfis independentes. Não incluir novas entradas de lock no pacote distribuído. Sem retrogen, troca de mapas, novas estruturas, alterações globais de rede, capítulos existentes ou loot de terceiros em estruturas.
