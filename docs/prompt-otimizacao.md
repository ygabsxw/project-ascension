# Prompt: otimizar o Project Ascension e adicionar shaders

Você trabalha sozinho na nuvem, em português. Leia antes `Project_Ascension_Documentacao/AGENTS.md`, `PERFORMANCE.md`, o topo do `PROGRESS.md` e o `README.md`.

## Objetivo
Deixar o pack mais leve de verdade no Windows e no Mac (Apple Silicon) e incluir shaders. Primeiro descubra o que pesa, com número. Depois corrija, meça de novo e entregue.

## Contexto real
- O servidor pago já está no ar com mundo em andamento. Quem joga usa os perfis `core` ou `visual`, com 9 GB de memória.
- PC Windows do dono: 5min30 a 5min45 até o menu. JEI trava a tela por 51 a 57 s ao entrar no mundo. Memória do processo: 10 a 14 GB.
- Pesos do JEI medidos: farmersdelight 14,7 a 16,3 s; receitas jei:minecraft 7,7 a 8,9 s; ingredientes jei:minecraft 7 a 7,7 s; jei:internal 4 a 4,8 s; jeresources 3 a 3,7 s; filtro 2 s; create 2,3 s; twilightforest 1,9 s. São 78.820 ingredientes.
- Mac M5 16 GB: a indexação do JEI já levou cerca de 89 s.
- Já feito, não repita: corte de variantes do Every Compat, busca por dica desligada no JEI, modelos sob demanda do ModernFix.
- O travamento do JEI também derrubava o jogador do servidor. O ajuste de servidor está em `SERVIDOR.md`; não o altere.

## Limites
1. Trabalhe só na branch `claude/otimizacao`. Nunca altere a `main`, não abra PR e não use force push.
2. Não mude rede nem configuração do ambiente. Se algo for bloqueado, registre e siga.
3. O cliente novo precisa entrar no servidor que já está no ar, sem reinstalar o servidor. Portanto, não mude mods, registros, receitas, tags, worldgen nem config que o servidor precise ter igual. O que exigir isso vira proposta.
4. Não remova conteúdo, mod, item, receita nem missão. Não atualize versões de mods existentes.
5. Autorizado a adicionar: só o necessário para shaders (Iris e Iris Flywheel Compat, nas versões já travadas) e os pacotes de shader. Outro mod de desempenho vira proposta, com ganho medido se você testar em cópia separada.
6. Não esconda receita nem item do JEI para ganhar tempo. Se filtrar algo, prove que as mesmas receitas continuam aparecendo.
7. Baixe só de fontes oficiais (Modrinth, CurseForge, Maven do autor, Mojang) e confira hash. Nada de JAR nem ZIP de terceiros no git.
8. Nenhum endereço de servidor, conta, token ou dado pessoal no git. Não use GitHub Actions: gasta a cota do dono do repositório.
9. Não invente número. Diferencie medido, estimado e não testado.

## Etapa 1: diagnóstico
Faça `docs/otimizacao-diagnostico.md` e dê push antes de mudar qualquer coisa.
- Prepare cliente e servidor `core` pelo `tools/pack.py`. Tente abrir o cliente com Xvfb e Mesa por software, em modo offline, contra um servidor local descartável só para teste (`online-mode=false`, em 127.0.0.1). Se não der, meça o que der e explique o limite.
- Meça: tempo até o menu, tempo do JEI por plugin, memória após GC, tempo de recarga de recursos e abertura do inventário. Repita ao menos duas vezes e separe a primeira abertura (sem cache) da segunda.
- Perfil do JEI com JFR ou spark: descubra a causa exata nos maiores plugins, começando pelo Farmer's Delight (muitas receitas de tábua multiplicadas por ferramentas é só hipótese).
- Veja também: mods de cliente que mais custam no início, texturas e atlas, tarefas em segundo plano, configs de partículas, entidades, nuvens, distância e sombras, argumentos de Java.
- Termine com uma tabela: problema, evidência, correção, ganho esperado, risco, Windows, Mac, e se exige mexer no servidor.

## Etapa 2: otimizar
- Aplique, da maior para a menor, as correções seguras que valem só para o cliente. Meça depois de cada grupo e desfaça o que não ajudar.
- Prefira configuração oficial do mod. Script KubeJS de cliente só se não alterar conteúdo nem sincronização.
- Crie ajustes separados para Windows com placa dedicada e para Mac Apple Silicon: memória, argumentos de Java, distância, FPS, partículas. Documente como aplicar. Não sobrescreva opções de quem já joga.
- No Mac, o limite é OpenGL 4.1. Nada pode depender de versão maior.

## Etapa 3: shaders
- Os shaders entram nos perfis `core` e `visual`, só no cliente e **desligados por padrão**. O Distant Horizons continua só no `visual`.
- Escolha três níveis: leve, equilibrado e bonito. Confira no projeto oficial a licença e a permissão para modpack, o suporte ao Iris travado, ao OpenGL 4.1 do Mac e ao Distant Horizons. Se a licença não permitir, troque.
- Registre no catálogo e no lock com URL e hash, indo para `shaderpacks/` no `.mrpack`. Ajuste `tools/pack.py` se ele só aceitar mods.
- Verifique Iris com Sodium, SSRD, Create/Flywheel, Sable e Aeronautics pelo que os projetos documentam e pelo que você conseguir abrir. A nuvem não tem placa de vídeo: não declare FPS nem aparência.
- Escreva um guia curto: tecla para ligar, qual nível usar em cada máquina e o que fazer se veículo ou máquina sumir.

## Etapa 4: conferir e entregar
- `python3 tests/release.py`, `pack.py check` em todos os perfis e testes novos para o que mudou. Atualize contagens, `README.md`, `PERFORMANCE.md`, `docs/lista-de-mods.md`, `CHANGELOG.md` e `PROGRESS.md`.
- Prove que o cliente novo entra num servidor montado a partir de `c135a3a`, sem alterações nele. Se não conseguir abrir o cliente, diga claramente.
- Faça commits pequenos e push a cada etapa. Não deixe trabalho só na sessão.
- Termine com `docs/otimizacao-resultado.md`: tabela antes e depois, o que mudou, o que ficou como proposta e um roteiro de até 10 passos para testar no Windows e no Mac. A última linha deve ser `STATUS: PRONTO` ou `STATUS: PARCIAL`, com o motivo.
