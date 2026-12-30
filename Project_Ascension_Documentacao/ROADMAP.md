# Roadmap de implementação

Objetivo: Codex executa em etapas com autonomia para decisões reversíveis, sem pedir aprovação para cada mod. Só parar se houver decisão essencial (core incompatível, autorização de download/licença/compra/alteração externa, hardware indisponível). Sem commit/push automático. O usuário pode retomar a partir de PROGRESS.md.

| Fase | Entrega | Critério mínimo |
|---|---|---|
| 0 — Bootstrap | repo, .gitignore, tooling, catálogo e lock, instância isolada, PROGRESS.md | dependências reais 1.21.1 NeoForge/Java 21 e instruções para launcher |
| 1 — Núcleo/física | Create/Aero/Sable/Deep Seas, FTB, JEI, KubeJS, DH/Sodium/SSRD perfis | cliente mundo novo e veículo, servidor boot, teste Mac se disponível; reduzir risco cedo |
| 2 — Tech e mundo básico | tech, ProjectE, Draconic, AE2, magia, fauna, decoração, worldgen escolhido | loaders sem conflito, registry e recipes extraídos, base/máquinas e geração; catálogo de rejeições |
| 3 — Espaço e exploração | Ad Astra + Planets, oceanos, dungeons, Lost Cities, Genesis/Jurassic Reborn | primeiro foguete/retorno, nave/submarino, estruturas, DNA, entidade; Cosmonautics em sandbox separado |
| 4 — Progressão MVP | 10 eras, milestones, KubeJS, FTB Chapters/Teams, EMC, integração de loot | caminho início→foguete→fim sem softlock, gates e recompensas compartilhadas, 2 rotas alternativas principais |
| 5 — Livro de quests | capítulos e textos originais PT-BR, tutoriais, visual e rewards | aprender sistemas sem guia externo como requisito; primeiro lote coerente, ampliar gradualmente |
| 6 — Estruturas próprias | templates MVP terrestres/mar/Genesis/espaço, loot, schematics | NBT/JSON válido, geração em mundo real, vistoria visual, licenças registradas, sem lag grave |
| 7 — Balanceamento/endgame | recipes avançadas, Draconic, Avaritia, Ascension, integração fina, progressão e diversão | itens OP alcançáveis, EMC sem bypass crítico, marco final jogável |
| 8 — QA e release | server/client packs, docs, configs, changelog, matriz de versões/limitações | manifesto reproduzível, solo/co-op verificado onde possível, backup/reopen, smoke test; pronto para usuário importar |

Fases 3–7 podem usar iteração vertical: fazer trecho jogável da primeira era à primeira viagem antes de expandir volume. Não gerar grandes quantidades de quests até catálogo estável; não deixar mundo definitivo depender de mods P2. Se uma tarefa não puder ser realizada localmente, criar script/instrução, registrar lacuna, continuar outras. Priorizar release 0.1 jogável com núcleo e menos conteúdo; crescer até 1.0. Quantidade de mods/quests/estruturas é meta flexível, não obrigação de inflação.

## Fase 18 — Petroquímica, ciência, narrativa e revisão das quests
Implementada em 29/12/2026, na branch `fase-18`. Especificação: `FASE_18.md`. Estado de cada parte: `docs/phase18-petroleum-science-legacy.md`.

Antes de abrir outra fase, falta a sessão de testes no jogo: boot de cliente e servidor, voo físico, montagem dos schematics, documentos nas arcas, terminal `legado` e uma partida com duas contas.


## Formato de PROGRESS.md
- Data e fase.
- Status (planejado/em execução/concluído/bloqueado).
- Lock e decisões (incluindo por que mods foram removidos ou substituídos).
- Evidência real: ambiente, comando, resultado, log, validações manuais.
- Próximas 3 ações, bloqueadores e como retomar.
- Limitações conhecidas com severidade e workaround.

## Entrega
Launcher exportável CurseForge ou Modrinth/Prism conforme compatibilidade de distribuição; se mods forem exclusivos CurseForge, manifesto CurseForge autorizado e instruções para download manual quando preciso. Server pack sem client-only, lista de versão Java/NeoForge, setup e backups. README de jogador PT-BR (controles, quests, DH, FTB, como jogar solo/servidor) e changelog. Sem colocar JARs sem licença em ZIP, sem publicação automática. Guardar version lock e assets próprios.

## Checklist curto de aceitação
- [ ] Loader e manifesto fixos, core inicializa.
- [ ] FTB: Ultimine, claim, equipe e marcos, incluindo rejoin.
- [ ] Create: cinética, veículo e save/reopen; Deep Seas funcional se aprovado.
- [ ] DH/SSRD fallback; indicação do perfil Mac/Windows.
- [ ] Tech, AE2/RS, EMC, Draconic, geração de energia, autocrafting.
- [ ] Ad Astra primeiro foguete e retorno; recursos bloqueados e automação posterior.
- [ ] Cidades, oceanos e Genesis exploráveis; fauna/decoração sem conflito crítico.
- [ ] Quests PT-BR, eras acessíveis, ausência de softlock identificado, objetivo final.
- [ ] Entrega importável e instruções; testes não executados claramente marcados.
