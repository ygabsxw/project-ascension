FIM

# Menu novo aberto no jogo

Cliente `core` (426 mods), Minecraft 1.21.1 / NeoForge 21.1.269, FancyMenu 3.11.2, Xvfb + llvmpipe (nuvem, sem placa de vídeo), `pt_br`. Servidor local em `127.0.0.1:10064`, com `enx-cirion-83.enx.host` apontado para `127.0.0.1` no `/etc/hosts`; o servidor real nunca foi contatado. Correções em `claude/menu`.

## Falhou na primeira abertura e foi corrigido
| Problema | Correção |
|---|---|
| Botões de Create, Flight Control, Deep Seas, Supplementaries, aviso do Ad Astranautics e "W"/"Menu List" do Cumulus sobre o menu | configs do Cumulus e script KubeJS de cliente `03_ascension_menu.js` |
| Nome de mod do Ice and Fire sobre a linha "Minecraft 1.21.1" | `customMainMenu: false` |
| Logo menor que o aprovado (555 px contra 590 px) | medidas do logo no menu e no carregamento |
| "Pro Tip" do Aether embaixo das telas de carregamento | curiosidades aleatórias desligadas |
| Primeira tela de criação de mundo sem a placa da dica | pré-carga das imagens |

A primeira versão do script derrubou o jogo (`getClass` no Rhino). Foi trocada antes do commit, e o script final se desliga sozinho se falhar.

## Passou (versão final)
1. **Menu 1920x1080:** fundo, logo, seis botões, normal e hover dos seis; sem texto sobre as texturas; copyright e versão visíveis.
2. **Botões:** Um jogador, Multijogador, Opções e Mods abrem a tela e voltam com Esc; Sair fecha o jogo; Entrar no servidor conecta no servidor local. Cancelar volta ao menu. Servidor desligado: "Connection refused" normal, e o botão de voltar leva ao menu.
3. **Mundo:** barra subiu com valores reais (0, 2, 4, 18, 20, 40, 100%), número, dica em duas linhas, sem mapa de chunks. Terreno, salvar, ler dados e preparar recursos sem barra. Sair e entrar de novo funcionou. Conectando: status e Cancelar visíveis, sem barra nem número, nada sobreposto.
4. **Dicas:** as 10 vistas, todas em duas linhas; mudam entre carregamentos (sorteio a cada 20 s).
5. **Resoluções:** 1280x720, 1920x1080, 2560x1080, 1440x1080 e 854x480, cada uma em Auto, 1, 2, 3 e 4: menu igual nas 25, sem botão cortado, e a escala do jogador volta em Opções.
8. `generate_menu.py --check` (13 arquivos, 0 desatualizados), `tests/menu.py` e `tests/release.py`: OK.

## Diferenças da arte aprovada
- Até 1 px ou serrilhado nas bordas do logo e dos botões.
- Canto inferior esquerdo com três linhas: Minecraft, ModernFix e NeoForge (426 mods).
- Ponto verde de atualização do NeoForge no botão Mods (dá para desligar em `config/fml.toml`, `versionCheck`; não mexi).
- Cancelar, na conexão, fica na posição vanilla, no meio da tela.
- Mensagens como "Preparando recursos" mantêm a caixa preta vanilla do status.
- Um quadro de "Lendo dados do mundo" mostrou a placa ainda sem texto.
- Só na primeiríssima abertura, o Ad Astranautics mostra o popup "Gloria's Notification" sobre o menu.
- O menu de pausa continua com botões de mods (fora do escopo).

## Log (abertura até o menu, com e sem `customization/`)
- Avisos/erros `[FANCYMENU]`: 0 e 0. Sobram só os avisos de refmap dos mixins do FancyMenu, presentes nos dois casos.
- WARN/ERROR/FATAL: 1891 com, 1888 sem. A diferença é só de avisos de tempo (ModernFix, MineColonies). **Nenhum erro novo.**
- "Cannot get config value before config is loaded" (96 vezes) já vinha do original.

## Memória no menu após GC (`-Xmx7G`, uma medição de cada)
| | Heap usado | RSS | Swap | Processo (RSS + swap) |
|---|---|---|---|---|
| Com layouts | 2.992 MiB | 11,85 GiB | 195 MiB | 12,04 GiB |
| Sem layouts | 2.991 MiB | 11,93 GiB | 0 | 11,93 GiB |

A diferença está dentro do ruído. É medição de nuvem sem placa de vídeo. Com `-Xmx5G`, reabrir o mundo local estourou o heap neste ambiente; com 7G carregou.

## Tamanhos
`assets/ascension` soma 667 KB (666.546 bytes): fundo 2560x1080, logo 1912x584, placa 1920x200, barra 1920x68, botões de 528 a 1080 px de largura.

## Prints (`jogo/`)
`menu_*`, `menu_hover_*`, telas dos botões, `mundo_gerando_*`, `terreno_*`, `conectando*`, `servidor_fora`, `dicas_placa`. `menu_1920x1080_antes.jpg` é a primeira abertura. Os `carregando_sonda_*` foram abertos à força por um mod de teste (barra em 100%), fora do pack.

## Não testado
- Windows/Mac reais, placa de vídeo, FPS.
- Servidor hospedado real (de propósito).
- Perfis `visual`, `fallback` e `cosmonautics` no jogo.
- Carregamento real fora de 1920x1080; cliques e hover em outras resoluções.
- Troca de dimensão e tela inicial de acessibilidade.
- Atualização sobre configs de um jogador: os arquivos de Cumulus, Aether e Ice and Fire substituem os dele.
