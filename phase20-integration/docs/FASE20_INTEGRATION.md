# Integração em cópia de teste

Use Minecraft 1.21.1, NeoForge 21.1.269 e Java 21 nos dois lados. A base de ensaio é a 0.9.0 em c135a3a com o hotfix Packet Fixer. A distribuição comum, os perfis oficiais e a hospedagem continuam inalterados.

## Experimentar somente o Core 0.20.3-dev

1. Duplique o perfil **core 0.9.0 com Packet Fixer** no launcher e use uma pasta nova, sem mundos reais nem outra versão do Ascension Core. Feche o jogo antes de modificar essa cópia.
2. Coloque somente `ascension-core-0.20.3-dev.jar` em `mods/`. Deixe de fora os JARs de QA. Como alternativa, extraia o ZIP da revisão em outra pasta, crie um arquivo vazio `F20_DISPOSABLE` na raiz da cópia e execute `python3 install_test.py /copia/cliente --core-only` na pasta extraída. Esse modo confere o pacote, copia apenas o JAR e preserva configurações e dados de progressão.
3. Crie um mundo local descartável em criativo. Procure `@ascensioncore` no JEI e as abas Materiais, Indústria e Equipamentos. A geração natural, o comando de certificação e a economia da campanha ficaram no patch inativo. Pegue os brutos e as amostras na aba de materiais para os ensaios.
4. Siga os desenhos em [INDUSTRY.md](INDUSTRY.md). Ligue uma fonte de FE pelo topo. Na refinaria, teste um Ascêndio em bruto com sua amostra. Na montadora, insira duas ligas de Ascêndio e dois pistões. Para a Estrela, forneça os oito domínios, uma liga final, a amostra da Ascensão e pelo menos 1.228.800 FE. Veja [EQUIPMENT.md](EQUIPMENT.md) para os modos de uso.
5. Para descartar o teste, volte ao perfil original. Mantenha a cópia de teste separada de perfis pessoais e servidores. O mod usa os itens da base em várias receitas.

### Atualizar a cópia da V2

Com o jogo parado, troque o JAR nas cópias do cliente e do dedicado. A estação usa a energia do bloco e devolve os itens ao fechar. A Refinaria acrescenta a posição de subproduto 11. As tubulações existentes da posição 10 continuam retirando o produto principal. Adicione uma segunda extração para evitar paradas. Para voltar à V2, restaure juntos o JAR e o backup anterior.

### Testar a atualização da 0.20.1

Abra apenas uma cópia do save de ensaio, com backup separado. Substitua o JAR do Core e preserve os controladores no lugar. As máquinas antigas ficam pausadas até você completar as novas camadas. Compare os estoques, a carga e o avanço antes de voltar a alimentar as máquinas. Desmontar o painel descarta a energia e o progresso. Para reverter o ensaio, use juntos o JAR e o save anteriores.

## Gerar o pacote

Prepare um servidor descartável com as bibliotecas de uma instalação NeoForge completa e a pasta mods do perfil core conferida pelo lock da base. A compilação precisa de javac com suporte a --release 21, Gradle e Python 3.11 ou superior. A revisão usou Gradle 9.8.1 e o compilador do JDK 26 com --release 21. A interface requer as bibliotecas mapeadas do cliente NeoForge 21.1.269. Passe -PclientLibraries=/caminho/Install/libraries se a instalação CurseForge estiver fora da pasta padrão do Mac. Não há dependência de rede no Gradle. Na raiz do repositório execute os comandos abaixo. A variável F20_SERVER aponta para a cópia de ensaio.

```sh
gradle -p ascension-core --offline -Pserver="$F20_SERVER" build
python3 phase20-integration/tools/quests.py
python3 phase20-integration/tools/replication.py
python3 phase20-integration/tools/materials.py --jar ascension-core/build/distributions/ascension-core-0.20.3-dev.jar
F20_BASE_MODS="$F20_SERVER/mods" node --test phase20-integration/tests/progression.test.cjs
python3 phase20-integration/tools/bundle.py
python3 phase20-integration/tests/install.py
cd dist/f20/v3/artifacts
shasum -a 256 -c SHA256SUMS
```

O ZIP é o complemento da base. Contém o JAR próprio, documentação, overlay, pacote de recompensas e o delta de lock. O arquivo phase20-lock.json registra o hash da base, os dois lados, os hashes dos recursos e a origem local. O campo active permanece falso. Os JARs de terceiros não são redistribuídos. Para um build futuro, o empacotador deve aplicar este delta às cópias finais de cliente e servidor depois da conferência do lock externo. Não adicionar um download fictício ao índice Modrinth.

## Integração futura do ZIP completo após autorização

Esta seção aplica também os patches de campanha. Use o procedimento acima com `--core-only` para a revisão atual.

1. Pare a cópia de teste. Preserve uma cópia integral da instância original, com mundo, dados de equipes, inventários, configurações e mods. Use uma pasta independente para cada lado. Verifique a base e crie um arquivo vazio chamado F20_DISPOSABLE apenas na raiz da cópia de teste.
2. Extraia o ZIP numa pasta separada. Nessa pasta rode `python3 install_test.py /copia/cliente` e `python3 install_test.py /copia/servidor --world world`. A instalação valida hashes, evita sobrescrever arquivos divergentes, aplica EMC zero e copia o mesmo JAR e overlay para ambos. Não copie o mod de testes. Se o mundo ainda não existir, instale sem --world, crie o mundo, encerre e repita com `--world world --bosses-only`. O FTB normaliza os capítulos após abrir o jogo e a segunda chamada deve preservar a versão salva. Para solo use por exemplo `--world saves/Teste`. O argumento inclui as recompensas opcionais de chefes na cópia escolhida.
3. A geração só atinge chunks novos. Em mundo pré-gerado, viaje além das áreas conhecidas, confirme o bioma e use a sonda. Nenhum procedimento de retrogen é necessário. Para voltar à versão anterior, pare o jogo e restaure a instância e o backup correspondentes. Não abra o mundo modificado sem os registros do Core.

## Verificação da revisão

O alvo Gradle `probe` gera `local-test-only`. Com o marcador `F20_DISPOSABLE` no dedicado exclusivo de testes, use `f20test industry` e depois `f20test resume` conforme [INDUSTRY.md](INDUSTRY.md). A primeira execução inclui os equipamentos. Aguarde a conclusão no log antes de salvar e reiniciar. Use também `f20test automation` para a rota de FE do Mekanism e `f20test drill` para a broca com dois jogadores simulados em um claim. São ensaios independentes da campanha. A sonda substitui blocos em X/Z 6 a 12, Y 207 a 232 e cria dados de jogadores na cópia de teste.

O alvo `galleryProbe` gera `gallery-test-only`. Atua somente no cliente com os dois arquivos marcadores `F20_DISPOSABLE` e `F20_PHOTOS` na pasta de jogo. Use exclusivamente um mundo solo **novo e descartável**, no modo sobrevivência e na dificuldade fácil. A sonda substitui blocos perto de 0 220 0, limpa o inventário do jogador, equipa itens, ataca um alvo vanilla sem IA, grava em `screenshots/core` e fecha o jogo. Não distribua as sondas.

Para conferir a migração, duplique o mundo descartável fotografado pela sonda da 0.20.1. Abra a cópia com o Core e a sonda da V2, os dois marcadores e um arquivo vazio `F20_LEGACY`. Essa verificação requer os painéis nas posições da galeria antiga. Mantenha o terceiro marcador fora do ensaio normal.

Para reproduzir o catálogo, mantenha o JAR anterior em `dist/f20/v2/artifacts` e o atual em `ascension-core/build/distributions`. Os perfis de teste ficam em `dist/f20/`. Use `v3-studio` para a sequência normal, `v3-surfaces` com marcador adicional `F20_MATERIALS` para os 25 ambientes de armazenamento e `v3-controls` com `F20_CONTROLS` para o ensaio de voo e a estação. Cada perfil parte da cópia limpa do mundo de QA. O perfil de controles usa a janela da estação sem a barra lateral do JEI. Use `v3-families` com `F20_MODELS` para as dez cenas das ferramentas 3D, incluindo uma parede com as 40 peças. Use `v3-specials-final` com `F20_SPECIALS` para fotografar os cinco especiais e os quatro modos de área. Use `v3-accessories` com `F20_ACCESSORIES` para as seis peças e a ativação do magnetizador. Use `v3-minerals-final` com `F20_MINERALS` para as amostras, minérios, lingotes, ligas e as 24 superfícies atualizadas. Use `v3-star-final` com `F20_STAR` para as duas fileiras de Domínios e componentes e a superfície do bloco de estrelas. Use `v3-modules-final` com `F20_CARTRIDGES` para as 11 cenas dos módulos, incluindo as molduras e a estação. Use `v3-coil-tip` com `F20_WORKSHOP` para as três estruturas e a bancada. Salve a saída do cliente em `dist/f20/v3/coil-tip.log`. O gerador lê as linhas `F20 LAYOUT` desse arquivo para selecionar as variantes de cada peça conforme as conexões registradas no mundo. Use `v3-lens-final` com `F20_BENCH` para as instalações e a evolução mostradas na aba Estação. Salve a saída do cliente em `dist/f20/v3/lens-final.log`. As linhas `F20 FIT` alimentam o seletor de equipamentos compatíveis. Preserve também `v3-lens-final/screenshots/core/suits.json`, que contém as faces e coordenadas de textura das 36 peças renderizadas pelo cliente. Para habilitar a comparação 3D, guarde o primeiro JAR 3D em `dist/f20/v3/base-models/` antes de gerar o HTML. A comparação histórica entre os dois desenhos 2D da V3 usa a cópia opcional do primeiro JAR em `dist/f20/v3/pre-tools/`. No macOS, execute o comando a seguir após gerar as tabelas.

```sh
python3 phase20-integration/tools/review_v3.py
```

A saída `dist/f20/v3/revisao-visual.html` funciona offline. A galeria compara as texturas reais dos dois JARs, as imagens de cliente e as tabelas da V3. Os hashes em `preservados.sha256` usam caminhos internos do JAR. Consulte [equipamentos](EQUIPMENT.md) e [módulos](MODULES.csv) para as regras de uso.

## Ensaios futuros com o patch integrado

O alvo opcional `probe` do Gradle compila um JAR separado, local-test-only, exclusivamente para o servidor descartável marcado com F20_DISPOSABLE. Ele instala comandos administrativos de QA que alteram blocos em 9 220 9 e na área de 8 208 8, simulam claims e usam jogadores simulados. Reserve essa região, carregue o chunk 0 0, então execute `f20test` e `f20test teams`. Aguarde a linha `F20 teams reopen=false` antes de `save-all flush` e `stop`. Use os testes de primeira emissão em mundo limpo, com o datapack de chefes ativo. Na reabertura use `f20test rejoin`. Confira as linhas F20 no log. O teste injeta insumos e energia, acelera ticks das máquinas em condições controladas e confere as capacidades e a saída. Não equivale a concluir uma partida em sobrevivência.

## Critérios para a base consolidada

Antes de promover, atualize referências, confira a ascendência da 0.9.1 e as proteções da main. Revalide o índice de IDs, os 11 overrides, as mudanças em equipamentos recuperáveis, recompensas de barris, claims e o grafo de eras. Confronte os cinco capítulos com os novos IDs do livro. Valide mundo novo e cópia antiga, rota de ida e volta dos planetas, geração perto de estruturas, JEI, energia e transferências por rede, mapa e login com dois clientes no servidor atualizado. Compare a mesma seed e situação de carga nos perfis com e sem o módulo. Nenhuma alteração nas estruturas, no handshake ou na configuração global deve ser aplicada pelo instalador desta fase.
