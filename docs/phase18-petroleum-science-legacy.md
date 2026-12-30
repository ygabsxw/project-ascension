# Fase 18 — Petroquímica, ciência, narrativa e revisão das quests (`0.9.0`)

**Data:** 29/12/2026 · **Base:** commit `0b51650` · Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21`
**Especificação:** [FASE_18.md](../Project_Ascension_Documentacao/FASE_18.md)
**Validação:** estática, contra os `374` JARs do lock. Em 30/12 o servidor e o cliente do perfil `core` foram abertos; o resultado está no `PROGRESS.md`.

| | Fase 17 | Fase 18 |
|---|---|---|
| Capítulos | 78 | 121 |
| Quests | 702 | 1.336 |
| Tarefas | 1.101 | 2.201 |
| Quests opcionais | 558 | 1.192 |
| Só com confirmação manual | 152 | 202 |
| Schematics | 48 | 56 |
| Estruturas naturais | 49 | 49 |
| Mods | 374 | 374 |

## 1. Estado por parte

**Validada** quer dizer conferida por auditor ou teste automático. **Manual pendente** quer dizer pronta, mas ainda não vista no jogo.

| Seção | Entrega | Estado | Evidência |
|---|---|---|---|
| 2.1 | Auditoria dos sistemas de óleo e 7 tags de ligação | Manual pendente | Tags e fluidos existem nos JARs; falta conferir no JEI |
| 2.2 | Cadeia do poço ao motor, com transporte opcional | Manual pendente | 58 quests; fluido em veículo montado não foi testado |
| 2.3 | Petróleo sem ser obrigatório | Validada | O auditor de dependências mostra que nenhuma era depende dele |
| 2.4 | Quests, refinaria, plataforma e 8 schematics | Manual pendente | Auditores de estruturas e de quests; montagem no Schematicannon pendente |
| 3 | Pesquisa, programas Lua e 5 receitas opcionais | Manual pendente | 65 quests; Lua testado em Lua 5.1 com API simulada |
| 4.1–4.3 | História, cronologia e organizações | Validada | `LORE.md` (com spoilers) e `NARRATIVE.md` (sem spoilers) |
| 4.4 | Documentos, terminal, placas e estandartes no mundo | Manual pendente | 119 tabelas de loot, 49 documentos; ver no jogo |
| 4.5 | Investigações e final complementar | Manual pendente | 89 quests, cada pista com mais de uma entrada |
| 5 | Revisão das quests antigas e 422 quests de guia | Validada (texto e estrutura) | `QUEST_AUDIT.md` e `audit_progression.py`; ritmo e layout no jogo pendentes |
| 6 | Multiplayer e desempenho | Parcial | Nada usa verificação contínua; duas contas reais não foram testadas |
| A2 | Motores e dobra por era | Manual pendente | `eras.json` e auditor; o bloqueio precisa ser visto no jogo |
| M8 | `allow-flight=true` com whitelist | Validada | `server.properties` e `SERVIDOR.md` |

Nada ficou bloqueado.

## 2. Motores e dobra por era

| Item | Era |
|---|---|
| `ad_astranautics:steel_engine` | VI |
| `rocketnautics:rocket_thruster` | VI |
| `rocketnautics:booster_thruster` | VI |
| `rocketnautics:rcs_thruster` | VI |
| `rocketnautics:vector_thruster` | VII |
| `cosmowarp:warp_drive` | VIII |
| `cosmowarp:hyper_drive` | IX |

- **Receitas:** as nativas continuam. O bloqueio é por estágio de era.
- **Mundo existente:** o que já está colocado fica. Fabricar, usar e colocar espera a era.
- **Limite conhecido:** uma linha de Mechanical Crafters pode montar o item antes da era. Colocar o bloco continua bloqueado.
- **Sem trava circular:** nenhum item é exigido pela missão que libera a própria era.

## 3. Suspeitas da seção 5.2

| Suspeita | O que era | Situação |
|---|---|---|
| MI, era do vapor | O texto citava três máquinas e a tarefa não pedia todas | Corrigida: martelo, caldeira e triturador são tarefas |
| MI, circuitos | Só o circuito eletrônico era pedido | Corrigida: níveis separados, com o digital no capítulo do mod |
| Oritech, introdução | Não mostrava addons nem drones | Corrigida: ordem certa das máquinas e capítulo avançado com 21 quests |
| Rota Oritech, Ender IO ou MI | Só aceitava o item do Oritech | Corrigida: basta confirmar a peça de uma rota; os itens são opcionais |
| Reator de fissão | A carcaça parecia provar um reator em operação | Corrigida: fabricar, montar, desligar em emergência e testar são quests separadas |
| Comandos de era | Usavam `@p` | Corrigida: `@s`, com a sincronização de equipe já existente. Testar com duas contas |
| Recuperação tecnológica | Quase tudo era confirmação manual | Corrigida: visita à estrutura e item recuperado |
| Nature's Aura | Duas quests com as mesmas tarefas | Corrigida: uma ensina o altar, a outra o ritual |
| Simple Voice Chat | Duas quests quase iguais | Corrigida: uma testa o microfone, a outra trata de grupos |
| Petróleo e energia | Uma fila só para assuntos diferentes | Corrigida: ramos independentes |

Dos 168 pares de quests com a mesma tarefa no início, os que continuam iguais são o marco e o guia da mesma era ou a mesma visita em dois capítulos. A lista está em [QUEST_AUDIT.md](../Project_Ascension_Documentacao/QUEST_AUDIT.md).

## 4. Como repetir a validação

```bash
python3 tools/generate_structures.py
python3 tools/generate_questbook.py
python3 tools/quest_report.py
python3 tools/audit_progression.py
python3 tools/audit_structures.py          # ou --shard 1/4 … 4/4, em paralelo
python3 tools/pack.py --profile core check # também visual, fallback e cosmonautics
python3 tests/release.py
```

Sem os JARs em `dist/`, os auditores avisam `SKIPPED (not verified)` na parte de registros.

## 5. Resultado da rodada final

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

Nada ficou como `SKIPPED` nesta rodada, porque os JARs estavam em `dist/`.

## 6. Teste no jogo

Aprovado em 30/12, no perfil `core`: abertura, KubeJS, loot e livro de quests; as 7 receitas no JEI; o bloqueio de uso do Steel Engine antes da era; um documento e o terminal `legado`; um schematic em holograma; placas e linhas do livro.

Falta testar:

1. Fabricar um item bloqueado antes e depois da era. O teste cobriu só o uso.
2. Achar um documento em uma arca, concluir a tarefa e copiar uma pista no cortador de pedra.
3. Montar uma torre de destilação e construir um schematic até o fim.
4. Levar um tanque cheio em um veículo, desmontar e reabrir o mundo.
5. Voar um foguete físico e confirmar se as estruturas em órbita são alcançáveis.
6. Jogar com duas contas na mesma equipe e em equipes diferentes.
7. Abrir o perfil `visual`.

**Dúvida herdada da Fase 14:** a receita `ascension:p14_jr_dna_extractor_industrial` fabrica o DNA Extractor, que parece ser só decorativo no Jurassic Reborn 1.4.2. Confirme no jogo. Se for, troque a saída ou retire a receita. As quests já ensinam o DNA Processor.
