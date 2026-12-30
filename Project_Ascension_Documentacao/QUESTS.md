# Quests — livro de engenharia e aventura

Meta de expansão 1.000–1.600 quests bem escritas, 40–60 capítulos se houver conteúdo. MVP deve cobrir caminho completo; não gerar 1.000 tarefas superficiais. Tudo PT-BR, nomes de item pesquisáveis em JEI, glossário FE, SU, EU se aplicável, pressão, canais, recipes, chunk, claim, LOD. Capítulos opcionais não bloqueiam eras.

## Estado na Fase 18
- **Livro atual:** 121 capítulos em 15 grupos, 1.336 quests, 2.201 tarefas, 1.192 opcionais e 202 só com confirmação manual.
- **Grupos novos:** petróleo (58 quests), ciência (65), "O legado perdido" (89) e guias dos mods principais (422), todos opcionais.
- **Fonte única:** o SNBT sai de `tools/questbook_data/` por `python3 tools/generate_questbook.py`. Não edite o SNBT à mão: o ID de cada quest, tarefa e recompensa vem da chave no arquivo Python.
- **IDs:** `tools/baseline/quests_p17.json` guarda os da Fase 17. `python3 tools/audit_progression.py` falha se algum sumir.
- **Texto padrão:** o que fazer, como fazer, o erro comum e para que serve. A era aparece quando há bloqueio. Tarefa manual diz isso no texto.
- **Problemas e correções:** `QUEST_AUDIT.md`. Cobertura por mod: `docs/phase18-quest-coverage.md`.


## Organização
- Inicial: sobrevivência/QoL, FTB Teams/Chunks/Ultimine, mapa, JEI/Jade, segurança, mochilas.
- Dez capítulos Era I–X mostram marcos, alternativas e próximos desbloqueios.
- Trilhas Create (mecânica, stress, processamento, logística, montagem, trens, Aeronautics/Offroad, barcos/Deep Seas, refinaria, eletricidade, Schematicannon).
- Trilhas tech: Mekanism básico/avançado/nuclear, MI por tiers, Oritech, IE, Ender IO, Actually Additions, PneumaticCraft, Industrial Foregoing, AE2, RS, Powah/reatores, automação/logística, CC, bees/agricultura, ProjectE, Draconic, Re:Avaritia.
- Trilhas espaço: Ad Astra básicos, Lua/Marte e bases, tiers e planetas de Planets, recursos, logística; Cosmonautics experimental separado.
- Trilhas exploração: biomas e vida selvagem, cidades e ruínas, dungeons/bosses, Nether/End, Aether/Twilight, mar/submarino, civilização perdida.
- Trilhas magia: Ars, Iron's, Occultism, Forbidden, Botania port se aprovado, Neo Vitae etc.
- Projetos Genesis, zoológico/aquário, fazenda e alimentação, cidades/decoração, ferrovia/porto/aeroporto, fábrica, base móvel, usina, colônia, megaprojetos endgame.

## Modelo de missão
Cada quest: título curto, objetivo explícito, por quê, pré-requisitos, passos reais, dica de diagnóstico/JEI, próxima ação, recompensa proporcional. Tarefa de item para aquisição, advancement/evento de servidor para visita/ação, checkbox manual claramente marcado quando não houver API para verificar uma construção. Não afirmar que foi automatizado apenas por possuir uma máquina. Recompensas úteis (insumos básicos, XP, peças de reposição, plantas, mapas, decorações), nunca permitir pular marcos por loot/recompensa. Escolha de rotas e tarefas opcionais. Usar ícones de itens reais, organizar árvores com dependências visíveis, layouts legíveis, não exibir IDs inexistentes.

## Exemplo didático (não registrar até verificar IDs)
**AE2 — Chega de baús:** fabricar primeira rede funcional com fonte, ME Drive, storage cell e terminal. Explicar diferença de célula/drive e alimentação, referência ao JEI. Depois import/export buses, capacidade e canais, padrão de crafting, processamento externo, automação real de uma liga em Mekanism.
**Create — Energia cinética:** produzir rotação, explicar SU/stress e RPM, usar water wheel, shaft, gearbox, press, mixer; distinguir visualmente direção e configuração; produzir primeiro circuito com rota disponível.
**Deep Seas — Expedição:** comprovar casco/oxigênio conforme versão, construir embarcação, testar profundidade antes de expedição, levar rota de retorno, recuperar amostra submersa. Não exigir feature inexistente, não confundir oxigênio Ad Astra com Deep Seas.
**Genesis:** fóssil → DNA → incubação → cuidados/recinto → aquático/aviário → parque próprio. Não obrigar completar espécies.
**Draconic:** entender energia e Fusion Crafting, equipamento modular, Energy Core, desafios avançados e segurança do reator no contexto do jogo. Verificar features da versão real.

## Implementação
- Fazer instância gerar/exportar schema SNBT oficial FTB Quests e tradução; usar gerador determinístico a partir de dados fonte se escala justificar. Não reutilizar texto/quest/IDs protegidos de ATM. IDs persistentes (mapeamento por chave semântica); não regenerar aleatoriamente ao atualizar.
- Layout por capítulos e grupos, links, progresso/navegação e rewards. Dependências acíclicas. Validar cada item/loot/advancement/command contra registro real; tags para rotas alternativas. Só declarar tarefa de construção/ação se detectável; opcionais podem ser confirmação honesta do jogador.
- Marcos por equipe devem sobreviver a restart e reconexão. Condições no servidor, ações idempotentes; não usar recompensa consumível única de forma que prenda outro jogador. Itens compartilháveis e repetíveis quando necessário.
- Recursos originais: diagramas simples de máquinas, imagens/schematics próprios ou autorizados e guia rápido. Livre de lore extensa obrigatória.
- Validação: export abre no FTB, textos cabem, navegação e quests de todas as eras, tarefa/recompensa e transição por equipe, ausência de referências mortas. Revisar amostra representativa de capítulos por gameplay. Não usar geração massiva de quests como critério isolado.
