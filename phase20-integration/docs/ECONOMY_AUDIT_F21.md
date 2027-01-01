# Economia da campanha • F21

Este registro descreve a primeira auditoria. A [revisão de crafts](F21_CRAFT_REVIEW.md) e o CSV atualizado incorporam as rotas da oficina e as proteções adicionais.

**Escopo de teste.** Base 0.9.1 em `7b7886a`, overlay inativo, dados de Minecraft 1.21.1 e NeoForge 21.1.269. [F21_OP.csv](F21_OP.csv) reúne 60 produtos distintos. O campo de marco usa a restrição direta de Chapters. O acesso por materiais pode ocorrer depois dela. O custo representa um lote do JSON nativo antes da substituição. Rotas paralelas mostram saídas JSON reconhecidas, inclusive receitas condicionais. Uma referência em tabela de bloco indica recuperação potencial ao quebrá-lo, não geração espontânea nem disponibilidade em uma sala.

## Decisões

| Prioridade | Antes | F21 | Regressão a conferir em cópia |
|---|---|---|---|
| P0 · Time Wand | Trava VIII. Receita barata com Ferricore duplo, Blazegold e cristal. A configuração permite 256× e jogadores simulados | Um dos dois Ferricore vira Liga Criogênica. Glacio dá acesso à aceleração. Mantidos custos em fluido e FE, sem editar configuração | Produzir após Glacio. Verificar FE e subprodutos por lote acelerado, inclusive com saída cheia |
| P0 · Voo do Mekanism | Módulo na IX com duas ligas ultimate, dois provedores, estrela, base e três pellets | Um dos dois espaços de liga usa Liga do Vazio. End ganha uso industrial no voo. Não exige voo para chegar às ilhas | Fabricar no JEI, instalar na MekaSuit, observar descarga. Não antecipar o marco ao transferir |
| P0 · Cajado Caótico | Rota direta ignorava o Astrálio exigido pelo cajado Dracônico da rota alternativa | A fusão direta troca um dos seis fragmentos médios por Liga Astral e mantém 1.024 MFE, tier e catalisador. Upgrade alternativo preservado, inclusive para cajados antigos | Produzir pelas duas fusões. Conferir componentes dos equipamentos, consumo e energia |
| P0 · EMC e Replication | 206 + 12 protegidos. Algumas formas reversíveis fora das tags | 206 + 36, total 242. Mesma lista para EMC zero e três tags de Replication. Sem conversão global de recursos comuns | Comparar peças com módulos, blocos e padrões gravados antes da atualização |
| P1 · Demais receitas | 11 substituições e 1 alternativa da V3 | Preservadas. 45 candidatos sem ajuste novo nem anterior. Nenhuma receita criativa adicional | Em Zero FE, comparar o resultado de `mekanism:mek_data` com o de uma entrada carregada. No Orb conferir 20 MFE e 16 cristais |

O script compara tipo, ID de saída e quantidade. Também verifica as posições relevantes. Se não encontrar exatamente uma receita compatível, mantém a base e escreve um aviso. O aviso bloqueia a promoção até reconciliar o JAR e o script. A disponibilidade dos equipamentos é individual. Máquinas e linhas de síntese podem atender a equipe inteira.

## Atalhos e limites

| Rota | Evidência e resposta |
|---|---|
| ProjectE | Em `pack/config/ProjectE/mapping.toml`, Custom-EMC ativo, Crafting-Mapper desligado e usePregenerated falso. Cinco dos 36 externos já estavam zerados. Preservada a tabela restante. Inspecionar transmutação, aprendizagem e condensador após reinício. Bolsas e baús apenas transportam itens neste desenho. Testar retirada de equipamento carregado e contagem de módulos. |
| Replication | `skip_calculation`, `cant_be_scanned` e `cant_be_disintegrated` apontam para `#ascensioncore:protected`. Cobrem todos os 206 IDs do JAR 0.21.1-dev, inclusive formas de armazenamento e as 31 variantes de módulos. Não comprovam invalidação de padrões já salvos. Tentar copiar um padrão antigo em uma cópia do mundo. Se funcionar, reter a atualização até coordenar migração, sem limpar a rede do jogador. |
| MEGA Cells | No JAR 4.11.0, sete células, seis portáteis e armazenamento de crafting de 256M podem devolver o componente. As 14 formas entram na proteção mesmo se a receita de desmontagem exigir um addon. A rede inicial e armazenamento 256k seguem livres. |
| Nitro | Bloco reversível 9↔1, sementes e essência entram na proteção. Mystical Agradditions pede oito essências e Nether Star para 12 cristais. O ovo de Productive Bees exige dois blocos Nitro no Orb. Preservar cultivos, centrifugação e comércio após produção inicial. Conferir o material resolvido da semente em JEI e se há semente comprável antes de Vênus. O favo configurável é compartilhado com outras abelhas e não recebe bloqueio global. |
| Infinity | Bloco, pepita, catalisador e Núcleo da Ascensão entram na proteção junto do lingote. O núcleo é reutilizado em ambos os lotes. Quatro lingotes com duas ligas finais ou oito com dois catalisadores. A receita extrema nativa continua válida. O núcleo tem rotas próprias sem Star. |
| Laser, pedreiras e mineração automática | Os JARs não fornecem tabela específica do laser para os minérios do Core. Uma máquina que produza bruto pode antecipar a coleta. A certificação ainda exige era e prova física na primeira emissão. A reposição e transferência de amostras físicas mantêm o desenho de cooperação. Verificar permissões de extração por claim em cada rede. |
| Combate | O modelo Wither do Hostile Neural Networks produz Nether Star. Fragmento ancestral só entra pelo datapack opcional em mortes creditadas. Ver [matriz de combate](F21_BOSSES.md). |
| Equipamento, fundição e reparo | A versão 0.21.1-dev protege os módulos e a carga nas combinações da bancada, bigorna e rebolo. Conferir também a ferraria em partida. Comparar carga, módulos e desgaste antes e depois. Interromper a promoção se houver ganho de módulos ou perda silenciosa. Confirmar Toque Suave sem fundição. Comparar a contagem da coleta com inventário cheio. |
| Loot e equipes | Para os 79 IDs distintos da união de candidatos e externos protegidos, nenhum ID direto encontrado nos 358 NBT, 349 tabelas de loot e 130 SNBT examinados no snapshot. Busca por strings em NBT descompactado, recompensas em capítulos e demais arquivos de quests. As referências nos JARs foram tabelas de quebra de bloco. Tags indiretas, sorteios dinâmicos, trocas, máquinas geradas por scripts e branches mais recentes continuam sujeitos a conferência com Cauê. A ausência de ID literal não prova inexistência de uma rota. |

## Reprodução e leitura dos resultados

Na raiz, após build local, rodar em ambiente de desenvolvimento com inventário de registros em `dist/p19/registry.json`. O inventário é evidência anterior de registro. A receita atual foi lida do JAR e o arquivo de origem de cada candidato foi validado pelo hash do lock.

```sh
python3 phase20-integration/tools/replication.py
python3 phase20-integration/tools/economy_f21.py --base 7b7886a --mods dist/f20/v3-server/mods
F20_BASE_MODS="$PWD/dist/f20/v3-server/mods" node --test phase20-integration/tests/progression.test.cjs
```

O cruzamento validou os 60 produtos e a aplicação idempotente de EMC em arquivo temporário, sem alterar entradas alheias. A lista protegida corresponde ao JAR 0.21.1-dev. Os seis testes Node passaram com os JARs fornecidos. As APIs de KubeJS e de equipe são simuladas nesse teste. O conjunto inclui as 14 substituições, a alternativa Infinity e casos de divergência. O controle de receitas no servidor consta do registro geral da fase. Nenhum desses checks demonstra desempenho de uma fábrica acelerada, combate real ou operação manual das 14 receitas.
