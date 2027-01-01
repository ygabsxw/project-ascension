# Project Ascension

A **versão 0.9.1** (candidata local, [atualização](docs/atualizacao-0.9.1.md) ainda sem teste em jogo, sobre as Fases 9–18) expande a base `0.8.0` de 226 para **373 mods** para Minecraft Java **1.21.1**, NeoForge **21.1.269** e **Java 21**. As **1336 missões** em português (**121 capítulos**, **15 grupos**, **7 tabelas de recompensa**) orientam a progressão por dez eras e todas as trilhas de engenharia, **programa espacial unificado** (`Cosmonautics` + `Ad Astranautics` + `Cosmonautics: Warp Drive` + `Ad Astra`/`Planets`/`Giselle`), exploração (**49/49 estruturas naturais com equipamentos recuperáveis / 174 templates / 56 schematics / 204 tabelas de loot**), magia, Genesis (`Jurassic Reborn` + `Unusual Prehistory 2`), colônias, decoração, os **8 megaprojetos opcionais de endgame**, os **14 megaprojetos orbitais** e a **recuperação tecnológica opcional**. Use o ProjectE para os 42 materiais comuns, escolha Mekanism ou Oritech para a Matriz Cósmica e conclua o Núcleo da Ascensão pelo Chaos Guardian ou pela mesa extrema do Re:Avaritia. O núcleo é reutilizável na produção de Infinity Ingots.

[Resultados e limitações](Project_Ascension_Documentacao/PROGRESS.md) · [Petróleo, ciência, narrativa e revisão das quests (Fase 18)](docs/phase18-petroleum-science-legacy.md) · [Integração Espacial & Expansão (Fase 17)](docs/phase17-expansion-space.md) · [Estruturas, Loot & Recuperação (Fase 16)](docs/phase16-structure-recovery.md) · [QA, Otimização & Release (Fase 15)](docs/phase15-qa-release.md) · [Integração & Balanceamento (Fase 14)](docs/phase14-progression-balancing.md) · [Veículos & Espaço (Fase 13)](docs/phase13-vehicles-space.md) · [Livro de Quests (Fase 11)](docs/phase11-questbook.md) · [Mundo, Magia, Deco & QoL (Fase 10)](docs/phase10-world-magic-deco-qol.md) · [Expansão Tech (Fase 9)](docs/phase9-tech-expansion.md) · [Lista de mods](docs/lista-de-mods.md)

## Testes locais da Fase 22

Consulte o [resultado e os limites](docs/FASE_22.md), os [perfis gráficos](docs/f22-cliente.md) e o [guia de memória](docs/f22-memoria.md). Use uma instância nova. Preserve os saves e o catálogo Neo Vitae de mundos antigos. Confira as [instruções de atualização](SERVIDOR.md#antes-de-atualizar-ou-testar-a-fase-22) antes de copiar arquivos. O JAR de teste e o overlay do Core são um delta opcional separado da base e devem coincidir nos dois lados.

## Escolher o perfil

| Perfil | Cliente | Servidor | Índice `.mrpack` | Uso |
|---|---:|---:|---:|---|
| `core` | 370 | 336 | 372 | Primeiro teste no Mac ou Windows. Inclui Iris `1.8.14-beta.1`, Iris Flywheel Compat `2.4.0` e três shaders, todos desligados, Sodium `0.8.15`, Lithium `0.15.4`, ImmediatelyFast `1.6.16` e ServerCore `1.5.19` |
| `visual` | 371 | 336 | 373 | Acrescenta Distant Horizons `3.5.0` ao cliente `core`. Usa o mesmo servidor de `core` |
| `fallback` | 368 | 336 | 370 | Igual ao `core`, sem Iris e sem shaders. Usa o mesmo servidor. Mantém Sodium para Deep Seas |
| `cosmonautics` | 20 | 18 | 20 | Laboratório espacial separado com um mundo novo |

As contagens indicam JARs externos. Os três pacotes de shader de `core` e `visual` somam 3 arquivos ao índice e ficam em `shaderpacks/`. Veja o [guia dos shaders](docs/shaders.md) e os [ajustes para Windows e Mac](Project_Ascension_Documentacao/PERFORMANCE.md#ajustes-por-máquina). O mapa é o JourneyMap, só no cliente; antes de trocar de versão, leia a [ordem de atualização](SERVIDOR.md#troca-do-xaero-pelo-journeymap). Os três perfis principais incluem o Packet Fixer nos dois lados; servidor e jogadores precisam atualizar juntos ([detalhes](SERVIDOR.md)). O perfil `core` inclui `AI Improvements` e `ServerCore` apenas no servidor (`env.client=unsupported`), por isso o índice `.mrpack` lista 2 entradas a mais que os JARs de cliente. (`Biolith 3.0.14` é mantido em cliente e servidor por exigência de `BloomingNature 1.1.15`.) O perfil experimental `cosmonautics` continua separado para diagnóstico (20 JARs de cliente), enquanto a campanha principal integra `Cosmonautics 26.12.310`, `Ad Astranautics 0.2.1-beta` e `Cosmonautics: Warp Drive 1.2.1-beta.1` junto ao `Ad Astra` (`Planets` + `Giselle`). [Integração Espacial (Fase 17)](docs/phase17-expansion-space.md) No Mac M5 de 16 GB, configure **2.048 MiB de memória mínima e 8.704 MiB de máxima** para jogar solo, com Java 21 ARM64 e o argumento adicional `-XX:+UseStringDeduplication`. No Prism, ajuste em **Edit → Settings → Java**. No Windows, use Java 21 x64. O mesmo ajuste é um ponto de partida no Legion de 16 GB, ainda sem teste nessa máquina. Feche aplicativos pesados e evite rodar o dedicado junto. Os perfis iniciam com 6 chunks de renderização, 5 de simulação e limite de 60 FPS com VSync.

O ModernFix carrega modelos sob demanda. O Every Compat guarda os recursos gerados em disco no primeiro início. Reserve espaço no SSD e aguarde a geração do cache. Mesmo após entrar no mundo, o JEI pode demorar para exibir as receitas. Na reabertura de teste no Mac, a indexação levou cerca de 89 segundos. Em perfil novo, confirme que os arquivos `config/modernfix-mixins.properties` e `config/everycomp-client.toml` vieram com o pacote. O perfil visual vem configurado para 64 chunks de LOD, dois trabalhadores do Distant Horizons, geração distante desligada e shaders desativados. Se necessário, reduza a qualidade no menu do DH. São parâmetros iniciais para o teste, sem shaders. [Perfis de hardware](Project_Ascension_Documentacao/PERFORMANCE.md)

## Instalar o cliente

1. Se já recebeu o arquivo `.mrpack`, passe para o passo 2. Para gerar a partir do código, na raiz do projeto, com Python 3.11 ou superior, rode `python3 tools/pack.py build`. Para outro perfil, use por exemplo `python3 tools/pack.py --profile visual build`. No Windows, pode usar `py -3` em lugar de `python3`.
2. No Prism Launcher, use **Add Instance → Import** com `dist/project-ascension-0.9.1-core.mrpack` ou o arquivo do perfil escolhido. Confira o Java em **Edit → Settings → Java → Test**. O índice usa Modrinth, Maven do FTB, CurseForge CDN e GitHub Releases. A importação gráfica no Prism ainda precisa de validação. [Importar no Prism](https://prismlauncher.org/wiki/help-pages/zip-import/)
3. Para CurseForge ou se o launcher recusar alguma origem, crie um perfil vazio com as versões acima. Execute `python3 tools/pack.py --profile core prepare client --versioned` e copie `options.txt` e as pastas `ajustes`, `mods`, `config`, `kubejs`, `schematics` e `shaderpacks` de `dist/0.9.1-core/client/` para o perfil novo antes de abri-lo. Substitua `core` pelo perfil desejado no comando e no caminho. Confira com `python3 tools/pack.py --profile core verify client --versioned`. [Criar perfil no CurseForge](https://support.curseforge.com/support/solutions/articles/9000196904-creating-a-custom-profile-modpack)
4. Entre com a conta licenciada, crie um mundo descartável no criativo e siga o roteiro abaixo. Mantenha cada perfil em uma instância separada.

## Primeira partida

1. Comece em **Um jogador → Criar novo mundo**, com geração padrão. Em um servidor, use **Multijogador → Conexão direta** com o endereço indicado pelo anfitrião. Crie a equipe no FTB Teams e aceite os convites antes de resgatar marcos.
2. Abra o inventário com **E** e procure o livro do FTB Quests. Comece por **Bem-vindo, FTB & Sobrevivência** e acompanhe o **Mapa Geral das Dez Eras**. Resgate o marco ao concluir cada era. As missões de apoio ensinam caminhos opcionais. Abra o mapa do FTB Chunks para proteger a base.
3. No JEI, passe o mouse sobre um item e pressione **R** para receitas ou **U** para usos. Mantenha **W** sobre componentes compatíveis do Create para abrir o Ponder. Em **Opções → Controles → Teclas**, pesquise Ultimine, Quests e Mapa. Resolva conflitos e segure a tecla de Ultimine ao minerar.
4. Faça a picareta de ferro, automatize com Create e escolha uma rota tecnológica. Guarde amostras lunares e marcianas. Reserve o segundo Farol Orbital para a etapa final. O ProjectE só aceita os 42 materiais e combustíveis previstos. Para conferir o valor, leia a dica do item.

## Antes de atualizar um mundo solo

1. Salve, saia do mundo e feche o jogo.
2. Copie a pasta do mundo, que fica dentro de `saves`, para fora da instância. A pasta `saves` fica junto de `mods` e `config`. Se puder, copie a instância inteira.
3. Instale a versão nova em outra instância e coloque uma cópia do mundo na pasta `saves` dela. Teste ali e guarde o original.

**Não atualize mundo com monotrilhos (monobogeys) do Steam 'n' Rails anteriores ao Create 0.5.1. Eles seriam destruídos.** O pack usa `disableDatafixer = true` em `config/railways-common.toml`, e o próprio mod faz esse aviso. Mantenha esse mundo na instalação em que ele já funciona.

**Variantes de madeira que deixaram de existir.** O Every Compat não cria mais peças do Chipped, Rechiseled, Handcrafted e Another Furniture nas madeiras de outros mods. As que já estiverem no mundo, em baús ou no inventário somem quando a versão nova abrir o mundo. O que estiver guardado dentro de um móvel desses se perde junto. Os quatro mods e as peças originais continuam.

Antes de atualizar, abra o mundo na versão antiga, esvazie esses móveis e troque as peças. O ID delas começa com `everycomp:af/`, `everycomp:ch/`, `everycomp:hc/` ou `everycomp:rcd/`. Para ver o ID na dica do item, use F3+H.

**As construções mudam de lugar em área nova.** O que já foi gerado fica onde está. Coordenadas anotadas de lugares ainda não visitados deixam de valer, e na divisa com a área antiga duas construções podem ficar próximas.

Em servidor dedicado, siga a seção de backup do [manual do servidor](SERVIDOR.md).

## Servidor e recuperação

Extraia `dist/project-ascension-0.9.1-core-server.zip` em uma pasta nova e rode `python3 tools/install_server.py` dentro dela. Consulte o [manual do servidor](SERVIDOR.md) para Java, EULA, whitelist, rede privada e backup.

[Versões e limites de QA](docs/phase8-qa.md) · [Histórico](CHANGELOG.md)

## Roteiro de validação no cliente

- Em `core`, consulte uma receita no JEI (incluindo os itens `ascension:*` e suas rotas alternativas) e use a rotação de uma roda d'água para acionar uma prensa do Create. Abra o livro **FTB Quests** (**15 grupos, 121 capítulos, 1336 missões, 7 tabelas de recompensa** em PT-BR — incluindo os 7 novos capítulos do *Programa Espacial Ascension*, *Expedições · Recuperação Tecnológica*, *Guia das Dez Eras* e *Mapa Geral das Dez Eras*), teste as **56 plantas** da biblioteca na **Schematic Table** do Create (incluindo os 12 schematics espaciais modulares), confira `/locate structure ascension:orbital_relay_satellite` (ou `lunar_emergency_bunker` / `abandoned_nuclear_plant` / `genesis_visitor_center`) e teste o desbloqueio de estágios em equipe (`Chapters` + `FTB Teams`), claim e reconexão.
- Use o Ponder da versão instalada para montar um veículo do Aeronautics. Pilote, faça uma curva, pouse e salve. Reabra e confira posição, assento, montagem e controle. Confira acesso aos controles dentro e fora do claim com outro jogador quando disponível.
- Em Deep Seas, teste casco, vedação, oxigênio, imersão, retorno à superfície e reabertura. Registre qualquer falha com o perfil e o `logs/latest.log` da instância.
- Em `visual`, observe o veículo cruzar a distância normal de renderização e voltar. Verifique desaparecimento, duplicação e oclusão pelo terreno. Se falhar, repita em `core`. Se persistir, compare com `fallback` nos dois lados.

### Teste reproduzível de propulsão

O [datapack de teste](tests/vehicle/pack.mcmeta) fica fora dos pacotes. Use exclusivamente em um mundo descartável novo, no criativo, com comandos habilitados. Ele cria uma pista de gelo e dois batentes entre X 32–62, Y 240–244 e Z 32–40 no Overworld. Reserve essa área livre e execute uma única vez por mundo.

1. Copie a pasta `tests/vehicle` para `datapacks/ascension_test` dentro do mundo.
2. Use `/reload` e depois `/function ascension_test:start`. O comando teleporta o jogador à pista e agenda a montagem do trenó. Aguarde dez segundos e olhe para o batente em X 62. Consulte `/sable info @l` para obter a posição do último veículo montado.
3. No servidor dedicado, com os chunks da pista carregados, pode-se executar `function ascension_test:sled` diretamente pelo console. A posição observada no servidor passou de X 47,07 até o batente em X 59,07. O motor criativo alimenta a hélice de madeira. O ensaio cobre montagem, propulsão e colisão. A pilotagem requer teste separado.

## Manutenção

`check` valida os metadados e dependências do perfil. `build` gera os dois pacotes, lock e SHA-256 offline. `prepare both` baixa os arquivos fixados e instala as configurações ausentes. `verify both` confere os hashes dos JARs, a presença das configurações e o instalador. Configurações locais existentes são preservadas. Caso o perfil tenha JARs extras ou divergentes, use uma nova instância ou guarde os arquivos em separado antes de repetir. [Catálogo](pack/catalog.json) · [Lock](pack/lock.json) · [Roadmap](Project_Ascension_Documentacao/ROADMAP.md)
