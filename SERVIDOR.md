# Project Ascension 0.9.1 · Servidor dedicado

Use o ZIP de servidor do perfil escolhido. Clientes `core`, `visual` e `fallback` usam os mesmos **336 mods** de servidor. Minecraft 1.21.1, NeoForge 21.1.269, Java 21 de 64 bits e Python 3.11 ou mais novo. O ZIP inclui configurações, receitas, quests e scripts. Os arquivos de terceiros são obtidos das origens do lock durante a instalação. O servidor inclui `AI Improvements`, `Clumps` e `Chunky` (pré-geração opcional) e teve ciclo completo `backup.py save`/`restore` + boot restaurado validados na Fase 15 ([QA e release](docs/phase15-qa-release.md)).

O `server.properties` do pacote define `allow-flight=true`. Sem isso o servidor pode expulsar jogadores em naves Aeronautics em movimento, jetpacks ou armaduras de voo com a mensagem "Flying is not enabled". Isso não concede voo a ninguém; só desliga a expulsão automática. Servidores já instalados precisam mudar essa linha à mão. A whitelist continua obrigatória.

## Antes de atualizar ou testar a Fase 22

Extraia em instância nova. Faça backup integral da anterior, inclusive `config/neovitae/materials.json`, dados das equipes e dimensões. O catálogo comum inclui os 12 materiais que o dedicado gerava. O Neo Vitae 1.1.61 podia cadastrar materiais adicionais no primeiro mundo solo, com efeito no próximo início. Trocar o catálogo em um mundo com esses itens pode causar perda. Se houver divergência, conserve o catálogo e o save juntos, não abra esse mundo na cópia nova e use um mundo descartável para ensaiar multiplayer. O instalador valida o catálogo dos novos ZIPs. Não mescle pastas inteiras de configuração.

Em instalação existente, preserve os demais campos de `config/spark/config.json` e ajuste apenas `"backgroundProfiler": false` com o jogo fechado. No Apple Silicon, use `spark tps` para duração dos ticks e JFR para pilhas. Houve falha nativa com o profiler contínuo.

## Primeira instalação

1. Confira o SHA-256 do ZIP pelo arquivo SHA256 do perfil. Extraia em uma pasta nova e curta, como `C:\Ascension`. Abra um terminal nela. Confira `java -version` e `python3 --version`. No Windows, substitua `python3` por `py -3`.
2. Execute `python3 tools/install_server.py` com internet. O instalador baixa e confere os mods, depois instala o NeoForge. Em caso de falha, repita. Se a origem negar um arquivo, procure o projeto e o ID exatos em `server-lock.json`, obtenha o arquivo pelo canal oficial e coloque-o em `mods/` com o nome indicado. O instalador NeoForge fica em `downloads/`. Confira com `python3 tools/install_server.py --verify`. Essa verificação offline cobre os mods e o instalador. Um arquivo divergente deve ser separado e investigado antes de tentar novamente.
3. Em `user_jvm_args.txt`, comece com `-Xms2G` e `-Xmx8G`, uma opção por linha. Acrescente também a linha `-Dneoforge.readTimeout=180` (veja [Queda em "carregando terreno"](#queda-em-carregando-terreno)). Em máquina com 16 GB, use solo ou hospede em outro computador se também for jogar. Execute `sh run.sh nogui` no macOS/Linux ou `.\run.bat nogui` no Windows. Leia a [EULA](https://aka.ms/MinecraftEULA). Apenas se aceitar, ajuste o arquivo gerado `eula.txt` para `eula=true` e repita o comando.
4. Aguarde `Done`. No console, use `whitelist add NomeDoJogador` para cada participante. Conecte em Multijogador com `127.0.0.1:25565` na mesma máquina. Use `list` para conferir a sessão e `stop` para salvar e encerrar.

## Antes de parar ou reiniciar

**Antes de parar ou reiniciar o servidor:** todos saem, espere 2 minutos, rode `save-all flush` no console e só então `stop`. Jogando sozinho no PC, saia da Lua e espere 2 minutos no mundo normal antes de fechar. É uma limitação conhecida: depois de passar pela Lua, o salvamento ainda pode travar, e a causa está aberta. O servidor dedicado sem jogadores fechou 5 de 5 vezes, em até 5,2 s.

## Cooperativo

O padrão é local, com autenticação online, lista de acesso obrigatória, quatro vagas, PvP desligado, visão 8 e simulação 5. Para rede privada, com o servidor parado, troque `server-ip=127.0.0.1` pelo endereço da interface privada da máquina e limite o acesso à rede dos convidados. Mantenha autenticação e lista de acesso. Não é necessário publicar o servidor.

Crie o grupo no FTB Teams antes de avançar. Confira a equipe e marque a base no mapa de FTB Chunks. Os limites base são 150 chunks protegidos e 12 mantidos ativos. Force apenas os essenciais. Experimente controle e desmontagem de um veículo dentro e fora da área protegida com um colega antes de confiar cargas valiosas. Verifique uma recompensa de era com os dois presentes, reconecte e confira o livro. O progresso também pode ser feito solo. Para testar em duas pessoas, siga o [roteiro de 10 passos](docs/teste-duas-equipes.md).

### Packet Fixer: obrigatório para todos

O servidor e **todos os jogadores** precisam do `packetfixer-3.3.1-1.20.5-1.21.X-merged.jar` em `mods/` e do mesmo `config/packetfixer.properties`. Os dois arquivos fazem parte dos pacotes `core`, `visual` e `fallback` a partir de 31/12/2026. Quem instalou antes precisa acrescentá-los e reiniciar o jogo ou o servidor.

O mod aumenta o limite de tamanho dos pacotes de rede. Sem ele, um jogador pode cair ao entrar, na fase de configuração, com `CorruptedFrameException: length wider than 21-bit`. O mod reescreve o arquivo de configuração ao abrir e acrescenta comentários; os valores não mudam. Com o mod, esse erro não voltou em 31/12/2026, mas o jogador caiu logo depois, ao carregar o terreno. A entrada completa **ainda não foi confirmada** (veja o [PROGRESS](Project_Ascension_Documentacao/PROGRESS.md)).

### Queda em "carregando terreno"

Sinal: o jogador aparece online, fica em "carregando terreno" e recebe "Desconectado" cerca de 30 segundos depois.

Causa provável: ao entrar, o JEI prende o jogo por quase um minuto. O NeoForge derruba quem passa 30 segundos sem mandar nada. No jogo normal, o servidor pergunta a cada 15 segundos se o jogador continua ali, e a resposta sai mesmo com a tela presa. Com `timeout=120`, o Packet Fixer 3.3.1 passa essa pergunta para cada 120 segundos e não muda o limite de 30.

Nos testes com o **delta F22** do Ascension Core, confirme no log `AscensionCompat net.minecraft.server.network.ServerCommonPacketListenerImpl applied`. A correção separa o envio da pergunta em até 15 s do prazo para a resposta. Mantenha autenticação, whitelist, limites de pacotes e `timeout=120`. Teste uma conexão autenticada sem o aumento de readTimeout somente em uma cópia. Anote o tempo até o primeiro frame controlável, o término do JEI e a reconexão. A entrada externa continua pendente.

Na distribuição base sem o delta, os seguintes contornos são temporários. Faça **uma** das opções, só no servidor, e reinicie:

1. **Recomendada:** acrescente `-Dneoforge.readTimeout=180` aos argumentos do Java, em `user_jvm_args.txt` ou no campo de argumentos da JVM do painel. O valor precisa ser maior que o `timeout` do Packet Fixer. Mantenha `timeout=120`.
2. **Se o painel não aceitar argumentos:** em `config/packetfixer.properties` do servidor, troque `timeout=120` por `timeout=20`. O valor precisa ficar abaixo de 30. Ele também reduz o prazo do login para 20 segundos.

Não aumente o `timeout` sozinho: a pergunta demora mais e a queda continua. Os jogadores não precisam mudar nada. O ajuste ainda não foi testado no servidor.

### Troca do Xaero pelo JourneyMap

O JourneyMap fica só no cliente. O servidor não precisa dele nem do Xaero.

**Atualize o servidor primeiro, depois os jogadores.** Por padrão, o Xaero registra 12 efeitos de status no servidor. O NeoForge compara essa lista na entrada e recusa o cliente que não conhece os efeitos (`server-with-unknown-keys`). Um cliente que ainda tem o Xaero entra em um servidor sem ele.

Se o servidor precisar manter o Xaero por enquanto, há duas saídas:

1. **No servidor:** com ele desligado, mude para `false` as opções `register_minimap_status_effects` em `config/xaero/minimap/common.cfg` e `register_status_effects` em `config/xaero/world-map/common.cfg`, e ligue de novo.
2. **No cliente:** registre os mesmos 12 efeitos por um script de inicialização do KubeJS.

As duas saídas e a ordem de atualização vêm da leitura do código; nenhuma foi testada em jogo.

### Voz por proximidade e ferramentas FTB Admin (Fase 10)

- **Simple Voice Chat (`config/voicechat/voicechat-server.properties`):** usa a porta **UDP `24454`** (independente da TCP `25565`). Por padrão herda `server-ip` de `server.properties` (`127.0.0.1`/rede privada), não obriga clientes a terem o mod (`force_voice_chat=false`) e mantém gravação desativada (`allow_recording=false`). Em rede privada/VPN, libere UDP `24454` apenas para os participantes confiáveis.
- **FTB Ranks & FTB Filter System:** disponíveis para cargos/permissões em servidor e filtros inteligentes reutilizáveis de itens.
- **FTB Backups 2 (`config/ftbbackups2.json`):** política conservadora complementar ao `tools/backup.py` (backup ZIP a cada 2h, máximo `3` cópias, somente se houver jogador online desde o último backup e espaço livre mínimo de `2048 MB`).

## Backup, recuperação e atualização

**Antes de atualizar o pack, copie o mundo.** Pare o servidor com `stop`, espere o processo terminar e rode `python3 tools/backup.py save . ../ascension-01.zip` na pasta do servidor. No Windows, use `py -3` no lugar de `python3`. Só continue se aparecer `OK save`.

**Não atualize mundo com monotrilhos (monobogeys) do Steam 'n' Rails anteriores ao Create 0.5.1. Eles seriam destruídos.** O pack usa `disableDatafixer = true` em `config/railways-common.toml`, e o próprio mod faz esse aviso. Mantenha esse mundo na instalação em que ele já funciona.

- Use o nome padrão `world`. Pare com `stop` e aguarde o processo terminar. Execute `python3 tools/backup.py save . ../ascension-01.zip`. Use um nome novo a cada sessão importante e antes de atualizações. Mantenha pelo menos três cópias recentes e uma externa. Guarde também o ZIP de instalação da versão correspondente.
- O backup inclui mundo, dimensões, sublevels, dados FTB, configurações, KubeJS, permissões e lock quando presente. Mantenha-o privado. Mods, bibliotecas, credenciais e aceite da EULA ficam de fora. O bloqueio do mundo é uma proteção adicional. Faça backup apenas com o jogo parado.
- Teste em pasta inexistente com `python3 tools/backup.py restore ../recuperacao ../ascension-01.zip`. Copie para ela a pasta `tools` do ZIP da mesma versão e o `server-lock.json` original se ausente. Entre nessa pasta e repita a instalação. Confira o endereço privado e a whitelist antes de iniciar. Verifique inventário, equipe, era, veículo e dimensões. Preserve a instância anterior.
- Para atualizar, faça primeiro a cópia acima. Depois, instale a nova versão separadamente e copie apenas o mundo restaurado para ela antes do primeiro início. Revise regras locais e permissões, mantendo as receitas e configurações novas. Valide antes de migrar. Para voltar, use a cópia intacta e a versão anterior. Não abra um mundo atualizado em versão antiga.

**Variantes de madeira que deixaram de existir.** O Every Compat não cria mais peças do Chipped, Rechiseled, Handcrafted e Another Furniture nas madeiras de outros mods. As que já estiverem no mundo, em baús ou no inventário somem quando a versão nova abrir o mundo. O que estiver guardado dentro de um móvel desses se perde junto. Os quatro mods e as peças originais continuam.

Antes de atualizar, abra o mundo na versão antiga, esvazie esses móveis e troque as peças. O ID delas começa com `everycomp:af/`, `everycomp:ch/`, `everycomp:hc/` ou `everycomp:rcd/`. Para ver o ID na dica do item, use F3+H.

**As construções mudam de lugar em área nova.** O que já foi gerado fica onde está. Coordenadas anotadas de lugares ainda não visitados deixam de valer, e na divisa com a área antiga duas construções podem ficar próximas.

O arquivo `config/everycomp-hazardous.toml` precisa ser igual no servidor e em todos os clientes.

Se faltar memória, reduza distâncias e chunks ativos. No teste em Windows, com `-Xmx6G`, o processo chegou a 7,7 GB de RAM.

Mantenha `no_mod_creative_tab = true` em `config/everycomp-common.toml`. Com `false`, montar as abas do criativo no boot passou de 60 s neste teste e o `max-tick-time` padrão derrubou o servidor logo após o `Done`. Os itens gerados continuam na aba do Every Compat e no JEI.

Em erro de conexão compare os perfis e os mods comuns. Em falha de carregamento, guarde `logs/latest.log` e o relatório de crash, removendo dados pessoais antes de compartilhar. Evite recarregar dados com jogadores ativos.
