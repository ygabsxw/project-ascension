# Combate • matriz de validação

A F21 mantém HP, dano, IA, arenas, fases e loot nativo. Faltam lutas comparáveis. A referência de equipamento é uma sugestão de ensaio, sem nova trava. Classes e tabelas consultadas nos JARs locais da base. Voo do peito significa o impulso do Core, restrito ao Mundo Normal quando permitido pelo servidor. Distinguir elytra, magia, MekaSuit e voo de outras fontes.

| Encontro e evidência local | Preparação solo e dupla | Risco a medir | Recompensa e decisão |
|---|---|---|---|
| Wither, tabela vanilla | Netherite e arco, depois Ascêndio e regeneração | Troca de alvo e fase corpo a corpo. Separar armadilha de luta aberta | Nether Star preservada. +1 fragmento opcional por morte creditada |
| Ender Dragon, vanilla | Netherite, arco, blocos e queda lenta. Repetir com equipamento lunar | Queda, cristais, pousos e dano combinado. Não exigir Vóidio ou voo para a primeira luta | Acesso às ilhas exteriores e recursos vanilla. Sem bônus |
| Ignis, Cataclysm 3.33, tabela ignis | Interplanetário, depois Astral. Alternar proteção térmica e escudo | Golpes sucessivos e dano de fogo. Verificar dano residual sem combinar duas absorções do mesmo evento | Loot original e +3 fragmentos opcionais por morte creditada |
| Leviathan, tabela the_leviathan | Abissal, respiração e arma de alcance. Segundo jogador sem bônus aquático | Nado, posição, sobrevivência sem FE e visibilidade | Conservar especialização marítima e recompensa original |
| Chaos Guardian, DraconicGuardianEntity | Draconic ou Astral, energia e voo nativo disponível. Sem exigir item caótico | Cristais, escudo, fases, evasão e retorno. Identificar dano que ignora efeitos | Preservar acesso a Chaos e progressão da fusão |
| Twilight Forest 4.8.3260, tabelas naga e lich | Primeiro encontro com diamante e equipamento da dimensão | Testar sequência e mecânica do escudo com dois atacantes. Repetição com Astral não define o alvo de dificuldade | Manter conquistas e ordem nativa |
| Aether 1.5.10, tabelas slider e valkyrie_queen | Ferramentas e proteções locais, depois picareta de Ascêndio | Confirmar restrições de dano, arena e aggro em dupla | Preservar chaves, baús e recompensas |
| Deep Aether 1.1.5.1, EOTSController e EOTSSegment | Equipamento da dimensão e mitigação de queda | Verificar segmentos, ataques em movimento e retorno ao perder altura | Sem intervenção na progressão própria |
| Mowzie’s Mobs 1.8.2, tabela frostmaw | Netherite, depois isolamento criogênico | Comparar congelamento e controle. Não presumir imunidade por efeito ambiental | Manter recompensa original |
| Ice and Fire CE 2.2.4, FireDragonEntity | Netherite e resistência ao fogo, depois Solar | Registrar estágio do dragão, fogo e ataques físicos separadamente | Preservar acesso a materiais de dragões |

## Referência para distinguir redução de invulnerabilidade

Cálculo em Abilities.damage para um evento elegível que chega ao escudo com 20 de dano, sem proteção específica aplicada antes. Escudo I cheio absorve 6, cobra 2.400 FE e deixa 14. Escudo II cheio absorve 9, cobra 3.600 FE e deixa 11. A dívida acompanha a peça e o usuário. Trocar por outro peitoral não deve renovar a reserva instantaneamente. Recupera um ponto por 40 ticks. Com FE insuficiente para a ativação, o escudo não paga parte do golpe. Regeneração custa 700 FE por ponto de vida a cada 80 ticks. São previsões do código, não medidas de HP perdidos durante luta.

## Roteiro em cópia privada

1. Manter dificuldade, boss, estágio e arena. Medir do primeiro aggro à morte ou recuo. Comparar solo e dupla, com carga inicial anotada. Registrar arma, afixos de Apotheosis, feitiços, comida e proteções externas.
2. Observar ao menos uma janela de ataque relevante. Anotar tempo, HP perdido e curado, FE inicial e final, mortes, consumíveis, fases ignoradas e origem do voo. Desligar o módulo suspeito e repetir apenas se houver trivialização específica.
3. Para o bônus opcional, conferir uma morte creditada em grupo e uma sem crédito. Um lote por entidade, sem duplicação por membro. Registrar loot nativo. A V3 executou as tabelas com e sem crédito em f20test teams, conforme VALIDATION.md. O datapack permaneceu idêntico. O modelo Wither do Hostile Neural Networks 6.6.0 lista apenas Nether Star na fabricação. Não há prova de luta real neste ensaio.
4. Se a causa for escudo, cura ou mobilidade próprios, ajustar o módulo antes de propor mudanças externas. Encaminhar aos responsáveis a comparação com e sem módulo, sem alterar configuração compartilhada. Sem evidência de luta, nenhuma mudança de atributos é proposta para ativação.
