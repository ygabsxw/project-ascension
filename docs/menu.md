# Menu inicial e telas de carregamento

Só cliente, com o FancyMenu 3.11.2 que já está no pacote. Nenhum mod novo. A tela de abertura do jogo continua a padrão.

## Arquivos

- `tools/generate_menu.py`: posições, dicas, endereço do servidor e layouts. Altere aqui e rode `python tools/generate_menu.py`.
- `pack/client-overrides/common/config/fancymenu/`: saída do gerador (`customization/`, `customizablemenus.txt`, `dicas.txt`) e texturas em `assets/ascension/`, com `LICENCAS.txt`.
- O gerador também escreve, só no cliente, `kubejs/client_scripts/03_ascension_menu.js` (esconde os botões do Create, Flight Control, Deep Seas, Ad Astranautics e Supplementaries no menu inicial) e a configuração do Cumulus (botões), do Aether (frase "Pro Tip" no carregamento) e do Ice and Fire (nome do mod sobre a versão do Minecraft).
- `tests/menu.py`: saída atualizada, texturas presentes, só no cliente, barra só onde há progresso real.

## Telas

| Tela do jogo | O que muda |
|---|---|
| Inicial | fundo, logo, Entrar no servidor, Um jogador, Multijogador, Opções, Mods e Sair |
| Gerando o mundo | fundo, logo, texto, barra com a porcentagem do jogo, dica |
| Carregando terreno | fundo, logo, texto e dica; sem barra |
| Conectando | fundo, logo, status do jogo, dica; sem barra; Cancelar mantido |
| Mensagens e progresso (ler, salvar) | fundo, logo e dica |

A tela de terreno também aparece na troca de dimensão. O botão principal conecta em `enx-cirion-83.enx.host:10064` e, na primeira vez, acrescenta o endereço à lista de servidores do jogador. Idioma e acessibilidade saem do menu e continuam em Opções.

## Testar

Aponte `enx-cirion-83.enx.host` para `127.0.0.1` no arquivo de hosts da máquina de teste antes de abrir o jogo e suba um servidor local na porta 10064. Assim o botão é testado sem alterar o pacote e sem tocar no servidor hospedado.
