# Tarefa: abrir o menu novo no jogo, corrigir o que estiver errado e tirar os prints

Branch do código: `claude/menu` (leia `docs/menu.md`, `tools/generate_menu.py`, `Project_Ascension_Documentacao/AGENTS.md`). Arte aprovada: `aprovado/` nesta branch (`claude/menu-prints`). Os layouts foram escritos a partir da leitura do código do FancyMenu 3.11.2 e **nunca foram abertos no jogo**: espere erros.

Seja econômico: uma sessão só, sem subagentes; se precisar de um, só claude-sonnet-5-6, nunca Opus. Não abra PR, não junte em nenhuma branch, não mude rede nem ambiente do repositório.

## Ambiente

- Cliente `core` completo, como em `docs/otimizacao-diagnostico.md` (Xvfb + llvmpipe, Java 21, `tools/pack.py`). Idioma `pt_br`.
- **Antes de abrir o jogo**, aponte `enx-cirion-83.enx.host` para `127.0.0.1` em `/etc/hosts` e confira com `getent hosts`. O endereço real é um servidor pago de terceiros: **nunca** conecte nele. Se não conseguir editar o hosts, troque o endereço só na instância de teste, nunca no repositório.
- Servidor local de teste na porta 10064, `online-mode=false`, montado com o pacote de servidor do projeto.

## Conferir

1. Menu contra `aprovado/menu.jpg`: fundo, logo, os seis botões com normal e hover, nenhum texto do jogo sobre as texturas, nenhum botão vanilla ou de mod sobrando, **copyright e versão do Minecraft visíveis**.
2. Cada botão: Um jogador, Multijogador, Opções, Mods abrem a tela certa e voltam ao menu; Sair fecha o jogo; Entrar no servidor conecta no servidor local. Com o servidor desligado: tela de erro normal e volta ao menu.
3. Criar um mundo (gerando: texto, barra com a porcentagem real subindo, número, dica em duas linhas, sem o mapa de chunks vanilla), carregar terreno, sair para o menu, entrar de novo. Conectando no servidor: status e Cancelar visíveis, **sem barra e sem número**, nada sobreposto. Capture em laço (ex.: `import -window root` a cada 0,3 s) porque as telas são rápidas.
4. As 10 dicas cabem na placa em duas linhas (pode trocar a lista da instância temporariamente para ver cada uma) e mudam entre um carregamento e outro.
5. 1280x720, 1920x1080, 2560x1080, 1440x1080 e uma janela pequena (854x480); escala de interface Auto, 1, 2, 3 e 4. Sem botão cortado. Depois de sair do menu, a escala escolhida pelo jogador volta nas outras telas.
6. `latest.log`: compare com uma abertura sem `config/fancymenu/customization/` e liste todo erro ou aviso novo (ex.: `[FANCYMENU]`).
7. Memória: heap usado após GC e memória do processo no menu, com e sem os layouts, mesma máquina. Informe os dois números; é medição de nuvem sem placa de vídeo.
8. `python tools/generate_menu.py --check`, `python tests/menu.py`, `python tests/release.py`.

## Corrigir

Altere só o necessário, sempre pelo gerador `tools/generate_menu.py` (nunca editando a saída à mão), e faça commit e push em `claude/menu`. Confira nomes de campo no código do FancyMenu (jar do lock); não chute. Termine a mensagem de commit com:
`Co-authored-by: OpenBot <335604065+openbotgit[bot]@users.noreply.github.com>`

## Entregar

Em `claude/menu-prints` (só prints e relatório, push): `jogo/` com JPEGs de qualidade 90 com nomes claros (ex.: `menu_1920x1080.jpg`, `menu_hover_entrar.jpg`, `mundo_gerando_1920x1080.jpg`, `conectando.jpg`, `servidor_fora.jpg`, `opcoes.jpg`) e `RESULTADO.md`: o que passou, o que falhou, diferenças em relação à arte aprovada, erros de log, memória, tamanhos e a lista do que **não** foi testado. Faça um push parcial assim que tiver o primeiro print do menu. Quando terminar, a primeira linha de `RESULTADO.md` deve ser `FIM`.
