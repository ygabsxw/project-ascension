# Integração em cópia de teste

Use Minecraft 1.21.1, NeoForge 21.1.269 e Java 21 nos dois lados. A base de ensaio é a 0.9.0 em c135a3a com o hotfix Packet Fixer. A distribuição comum, os perfis oficiais e a hospedagem continuam inalterados.

## Gerar o pacote

Prepare um servidor descartável com as bibliotecas de uma instalação NeoForge completa e a pasta mods do perfil core conferida pelo lock da base. A compilação precisa de javac com suporte a --release 21, Gradle 8.12 e Python 3.11 ou superior. Não há dependência de rede no Gradle. Na raiz do repositório execute os comandos abaixo. A variável F20_SERVER aponta para a cópia de ensaio.

```sh
gradle -p ascension-core --offline -Pserver="$F20_SERVER" build
python3 phase20-integration/tools/quests.py
python3 phase20-integration/tools/replication.py
python3 phase20-integration/tools/materials.py
F20_BASE_MODS="$F20_SERVER/mods" node --test phase20-integration/tests/progression.test.cjs
python3 phase20-integration/tools/bundle.py
python3 phase20-integration/tests/install.py
cd dist/f20/artifacts
shasum -a 256 -c SHA256SUMS
```

O ZIP é o complemento da base. Contém o JAR próprio, documentação, overlay, pacote de recompensas e o delta de lock. O arquivo phase20-lock.json registra o hash da base, os dois lados, os hashes dos recursos e a origem local. O campo active permanece falso. Os JARs de terceiros não são redistribuídos. Para um build futuro, o empacotador deve aplicar este delta às cópias finais de cliente e servidor depois da conferência do lock externo. Não adicionar um download fictício ao índice Modrinth.

## Instalar o ZIP extraído

1. Pare a cópia de teste. Preserve uma cópia integral da instância original, com mundo, dados de equipes, inventários, configurações e mods. Use uma pasta independente para cada lado. Verifique a base e crie um arquivo vazio chamado F20_DISPOSABLE apenas na raiz da cópia de teste.
2. Extraia o ZIP numa pasta separada. Nessa pasta rode `python3 install_test.py /copia/cliente` e `python3 install_test.py /copia/servidor --world world`. A instalação valida hashes, evita sobrescrever arquivos divergentes, aplica EMC zero e copia o mesmo JAR e overlay para ambos. Não copie o mod de testes. Se o mundo ainda não existir, instale sem --world, crie o mundo, encerre e repita com `--world world --bosses-only`. O FTB normaliza os capítulos após abrir o jogo e a segunda chamada deve preservar a versão salva. Para solo use por exemplo `--world saves/Teste`. O argumento inclui as recompensas opcionais de chefes na cópia escolhida.
3. A geração só atinge chunks novos. Em mundo pré-gerado, viaje além das áreas conhecidas, confirme o bioma e use a sonda. Nenhum procedimento de retrogen é necessário. Para voltar à versão anterior, pare o jogo e restaure a instância e o backup correspondentes. Não abra o mundo modificado sem os registros do Core.

## Ensaio técnico

O alvo opcional `probe` do Gradle compila um JAR separado, local-test-only, exclusivamente para o servidor descartável marcado com F20_DISPOSABLE. Ele instala comandos administrativos de QA que alteram blocos em 9 220 9 e na área de 8 208 8, simulam claims e usam jogadores simulados. Reserve essa região, carregue o chunk 0 0, então execute `f20test` e `f20test teams`. Aguarde a linha `F20 teams reopen=false` antes de `save-all flush` e `stop`. Use os testes de primeira emissão em mundo limpo, com o datapack de chefes ativo. Na reabertura use `f20test rejoin`. Confira as linhas F20 no log. O teste injeta insumos e energia, acelera ticks das máquinas em condições controladas e confere as capacidades e a saída. Não equivale a concluir uma partida em sobrevivência.

## Critérios para a base consolidada

Antes de promover, atualize referências, confira a ascendência da 0.9.1 e as proteções da main. Revalide o índice de IDs, os 11 overrides, as mudanças em equipamentos recuperáveis, recompensas de barris, claims e o grafo de eras. Confronte os quatro capítulos com os novos IDs do livro. Valide mundo novo e cópia antiga, rota de ida e volta dos planetas, geração perto de estruturas, JEI, energia e transferências por rede, mapa e login com dois clientes no servidor atualizado. Compare a mesma seed e situação de carga nos perfis com e sem o módulo. Nenhuma alteração nas estruturas, no handshake ou na configuração global deve ser aplicada pelo instalador desta fase.
