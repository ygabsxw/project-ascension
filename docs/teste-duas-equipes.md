# Teste com duas pessoas: Cauê e Viana

Este teste precisa de duas pessoas reais, cada uma com a própria conta e o próprio PC. **Os testes com jogadores simulados no servidor não substituem este.** Eles não mostram o que cada um vê na tela, não falam no microfone e não entram com duas contas de verdade.

Tempo de jogo: 30 a 40 minutos. A preparação e o carregamento do jogo ficam fora dessa conta.

## Antes de começar

- Use um mundo novo, só para o teste. Siga o [manual do servidor](../SERVIDOR.md). Os dois precisam do mesmo pack.
- O servidor vem com `server-ip=127.0.0.1`, que só aceita conexão da própria máquina. Troque pelo endereço da rede privada, como o manual explica. Libere também a porta UDP 24454 para a voz.
- Cauê fica com permissão de operador e monta tudo no criativo. Viana fica sem ela. Do passo 1 em diante, os dois jogam no sobrevivência. Para viagem longa, podem usar o criativo.
- **Ninguém pega picareta de ferro antes do passo 3.** Ter o item já conclui a quest.
- Deixe dois baús comuns prontos:
  - Cauê: 3 lingotes de ferro e 2 gravetos.
  - Viana: 4 chapas de ferro, 2 lingotes de latão, 2 ligas de andesito e 1 Brass Casing. São os ingredientes do Conjunto Mecânico pela rota do Create.
- Monte perto dali uma plataforma de madeira com assento, baú e Physics Assembler. Cole tudo com Super Glue, sem colar no chão. Não puxe a alavanca ainda.
- Ache uma estrutura com baú, por exemplo com `/locate structure ascension:p19_link_rural`. Vá até lá antes, espere o terreno carregar, anote as coordenadas e não abra nenhum baú.

## Passos

1. **Entrar no servidor.**
   - Viana tenta entrar antes de estar na whitelist. Depois, quem hospeda usa `whitelist add NomeDoJogador` no console para cada um, e os dois entram.
   - Deve acontecer: a primeira tentativa é recusada. Depois os dois entram, e `list` no console mostra os dois nomes.

2. **Criar uma equipe cada um.**
   - Cada um abre o inventário, clica no ícone do FTB Teams e cria a própria equipe. O comando `/ftbteams party create` faz o mesmo. Ninguém convida ninguém ainda.
   - Deve acontecer: são duas equipes separadas. Cada um aparece só na sua.

3. **Concluir a Era I só na equipe do Cauê.**
   - Os dois abrem o livro de quests em **Mapa Geral das Dez Eras**. Cauê fabrica a picareta de ferro e resgata as recompensas de **Era I · Pedra**. Viana reabre o livro dele. Depois tenta fabricar o Conjunto Mecânico na bancada e guarda os ingredientes.
   - Deve acontecer com Cauê: a quest fica concluída. A tela oferece 100 de XP e 16 tochas, e ele recebe os dois. A Era II é liberada sozinha, sem recompensa extra para clicar.
   - Deve acontecer com Viana: o livro não muda e a Era I continua aberta. Ele não consegue fabricar o Conjunto Mecânico.

4. **Proteger um chunk.**
   - Cauê abre o mapa do FTB Chunks pelo ícone no inventário. Com o botão esquerdo, protege os chunks da plataforma e de um baú dele. Viana tenta quebrar um bloco, colocar um bloco e abrir o baú ali dentro.
   - Deve acontecer: Viana não consegue nenhuma das três coisas. Cauê consegue todas. O limite da equipe é de 150 chunks protegidos e 12 mantidos carregados.

5. **Veículo na área protegida.**
   - Cauê puxa a alavanca do Physics Assembler, e a plataforma vira veículo. Viana tenta quebrar um bloco dela, abrir o baú, sentar e desmontar pelo Assembler.
   - Deve acontecer: Viana não quebra, não abre e não desmonta. O veículo continua inteiro. Anote se ele conseguiu sentar, porque o pack não define isso.

6. **Juntar os dois na mesma equipe.**
   - Viana sai da equipe dele. Cauê convida, e Viana aceita. Viana abre o livro, resgata a parte dele na Era I e marca **Bem-vindo ao Project Ascension**, no capítulo **Bem-vindo, FTB & Sobrevivência**. Depois fabrica o Conjunto Mecânico que falhou no passo 3 e abre o baú protegido.
   - Deve acontecer com Viana: a Era I aparece concluída. Ele recebe o próprio XP e as próprias tochas. Agora consegue fabricar o item e abrir o baú.
   - Deve acontecer com Cauê: **Bem-vindo ao Project Ascension** e **Era II · Metais** aparecem concluídas no livro dele. Ele não consegue resgatar a Era I outra vez.

7. **Abrir o mesmo baú de estrutura.**
   - Os dois vão até a estrutura anotada, fora da área protegida. Cauê abre um baú, tira tudo e fecha. Viana abre o mesmo baú. Ninguém quebra o baú.
   - Deve acontecer: Viana encontra itens, mesmo depois de Cauê esvaziar. Ao reabrir, cada um vê o próprio conteúdo. Alguns itens podem coincidir por sorteio.

8. **Falar por proximidade.**
   - Cada um aperta V e testa o microfone. Fiquem fora de grupos de voz e desliguem qualquer outra chamada. Conversem lado a lado. Depois Viana se afasta mais de 48 blocos, falando, e volta.
   - Deve acontecer: os dois se ouvem de perto. A voz enfraquece com a distância, some depois de 48 blocos e volta na aproximação.

9. **Um sai, o outro avança.**
   - Viana sai do servidor, mas continua na equipe. Cauê marca **FTB Ultimine · Mineração em Veia**, no capítulo **Bem-vindo, FTB & Sobrevivência**. Viana volta e abre o livro.
   - Deve acontecer: Viana continua na equipe, com as Eras I e II concluídas. A quest que Cauê marcou aparece concluída, e Viana pode resgatar a parte dele.

10. **Sair e reabrir.**
    - Os dois saem e fecham o jogo. Quem hospeda usa `stop` no console, espera terminar e liga o servidor de novo. Os dois entram.
    - Deve acontecer: equipe, quests, eras, inventários e área protegida estão iguais. O veículo está inteiro e no mesmo lugar. No baú do passo 7, cada um ainda vê o próprio conteúdo.

**Se algo falhar, anote:** número do passo, quem viu, hora, print e o `logs/latest.log` do jogo e do servidor, sem dados pessoais.
