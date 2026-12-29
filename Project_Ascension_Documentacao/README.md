# Project Ascension — documentação de desenvolvimento

**Nome provisório:** Project Ascension (alternativa: Project Epoch).  
**Base:** Minecraft Java Edition 1.21.1, NeoForge 21.1.x, Java 21.  
**Brief consolidado:** 28/12/2026.  
**Estado:** fase 1 com servidor validado e teste gráfico pendente. Consulte o [guia de instalação](../README.md) e os [resultados de validação](PROGRESS.md).

Modpack original de tecnologia e automação inspirado na liberdade de packs kitchen-sink, com dez eras, exploração terrestre, marítima, aérea e espacial, engenharia genética, magia, natureza e construção. Para jogar solo ou cooperativamente com um amigo, expansível para pequenos grupos. Não recriar um modpack existente nem redistribuir seus scripts, artes ou quests.

## Como usar no Codex

1. Extraia o ZIP no diretório do novo repositório Git (ou copie todos os Markdown).
2. Abra a **raiz do repositório** no Codex local, idealmente no computador em que poderá executar Minecraft Java.
3. Envie: “Leia AGENTS.md e todos os documentos vinculados. Implemente Project Ascension conforme ROADMAP.md, do bootstrap até o release jogável, por fases e sem interromper por decisões de implementação reversíveis. Resolva e fixe versões reais, registre decisões e valide os marcos essenciais. Não invente resultados de testes. Quando houver um bloqueio real, explique e continue as tarefas independentes.”
4. O agente deve consultar as fontes, montar uma instância isolada, não alterar outras instalações, e iniciar pela matriz de compatibilidade. Não é necessário colar dezenas de prompts.
5. Quando o limite de uso acabar, retomar pelo estado persistido em PROGRESS.md; não recomeçar. O usuário controla commits e publicação.

## Documentos

| Arquivo | Responsabilidade |
|---|---|
| AGENTS.md | Instruções permanentes para o Codex |
| GAME_DESIGN.md | Visão, gameplay, escopo e critérios de diversão |
| MODLIST.md | Catálogo de mods, prioridades, candidatos e exclusões |
| COMPATIBILITY.md | Dependências, riscos e resolução real de versões |
| PROGRESSION.md | Dez eras, regras compartilhadas, marcos e caminhos alternativos |
| QUESTS.md | Estrutura do livro, tutoriais PT-BR e requisitos de validação |
| RECIPES.md | KubeJS, materiais exclusivos, integração entre máquinas |
| BALANCING.md | EMC, energia, recursos, equipamento OP e antifrustração |
| EXPLORATION.md | Terra, mar, ar, espaço, magia e campanha científica |
| STRUCTURES.md | Cidades, ruínas, parques, schematics e geração procedural |
| MULTIPLAYER.md | FTB, equipes, servidor, permissões e backups |
| PERFORMANCE.md | Distant Horizons, Sable, Macs M5 e PCs Windows |
| ROADMAP.md | Desenvolvimento incremental, entregáveis e critérios de release |
| SOURCES.md | Referências e resultados da pesquisa; não substitui resolver dependências |

**Meta indicativa:** 350–500 mods incluindo bibliotecas, 1.000–1.600 quests originais quando houver conteúdo suficiente; não inflar contagem artificialmente. Uma campanha excelente de menor tamanho é preferível a um pacote enorme instável.
