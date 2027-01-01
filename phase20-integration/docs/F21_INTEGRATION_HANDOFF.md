# Handoff • Gabriel e Cauê • 01/01/2027

O [candidato de receitas](F21_CRAFT_REVIEW.md) parte do commit `77b9120`. Reutiliza o JAR abaixo e entrega o overlay atualizado em `dist/f21/workshop-artifacts/`. A composição passa a ter 18 substituições, 11 rotas adicionais e 246 proteções. Para instalar, use uma cópia limpa da base do lock. O histórico abaixo descreve a entrega de correções anterior.

**Candidato 0.21.1-dev. Correção sobre 1511090, separada da Fase 22. Ativação na distribuição e release seguem pendentes de homologação.** A área própria está pronta para ensaio privado. A experiência do cliente, viagens e duas contas continuam como critérios de aceite. Não usar o servidor hospedado. Nenhuma ação de Git ou publicação faz parte do instalador.

## Referências e escopo

- A versão 0.21.0-dev entrou na main em 1511090. Módulo em ascension-core/ e integração em phase20-integration/. As mudanças de terceiros estão apenas no overlay e no instalador de teste. Não distribuir os diretórios locais de QA.
- Base testada de main e integracao/atualizacao-0.9.1 em 7b7886a40235547f1b39b0384eed920788412b46. Lock 0.9.1-core com SHA-256 `1ecae47e600b015862db85d76b1fffb3d36edcdfaaffdcad6b35f3ce77b81f3c`. Minecraft 1.21.1, NeoForge 21.1.269 e Java 21.
- A comparação local de c135a3a a 7b7886a abrange 763 caminhos. Sem sobreposição direta das duas pastas próprias com a base e as referências locais avaliadas. No GitHub, dev3/cidades df8e118, claude/teste-cidades 25b9a91 e terreno/acesso c1e8ef2. As duas últimas estão além das cópias locais 275b7c1 e f005d1d. Não há diff local integral desses dois avanços. A conferência semântica permanece obrigatória quando a base conjunta estiver disponível.
- Entrega em dist/f21/artifacts/. JAR `ascension-core-0.21.1-dev.jar` com SHA-256 `92b66047990858fbcc3187cc3185f217e84a60e32f016371515e2a88a10d8c98`. O arquivo SHA256SUMS ao lado contém também os hashes do ZIP e de phase21-lock.json. O manifesto interno lista o delta com active=false, hashes por arquivo, scripts e capítulos de referência, versões, perfis e JARs da base. O ZIP traz um único JAR, sem a sonda, mundos, credenciais ou mods externos.
- Servidor com 336 JARs antes do Core, 337 depois. Mesma seleção para os três perfis. Cliente antes do Core com 370 em core, 371 em visual e 368 em fallback. Visual acrescenta Distant Horizons. Fallback exclui também Iris e Iris Flywheel Compat. Shaders ficam fora da contagem de mods. O cache cliente antigo carece de JourneyMap 6.0.12 em todos os perfis e das versões de Iris, compatibilidade Flywheel e DH conforme o perfil. Não aproveitar o cache como cliente homologado.

## Correções de 0.21.1-dev

- A bancada e o rebolo recusam combinar equipamentos do Core com carga ou módulos. Na bigorna, use a peça à esquerda e a liga à direita. A peça sacrificada não pode carregar módulos ou FE.
- A missão Dois caminhos para o Domínio Arcano aceita Fragmento ancestral ou suporte de poções. O filtro usa FTB Filter System e FTB XMod Compat já presentes na base. IDs e recompensas permanecem iguais.
- Após gerar os recursos, rode `python3 phase20-integration/tests/quests_f21.py`. A referência de 77 missões está em `phase20-integration/tests/quests_v3.csv` e dispensa o histórico Git da V3.
- Não substitua o JAR em uma instalação já alterada. Aplique o ZIP em uma cópia limpa da base e use cópia do mundo para ensaiar a migração. O JAR sozinho não atualiza o capítulo.

## Alterações desde a V3

| Área | Alteração | Conferência |
|---|---|---|
| Oficina | Validação de sessão e posição, compatibilidade na reativação, proteção contra sobreposição Radial, saldo correto de FE, dívida de escudo e contagem de voo por jogador, visão e reparo | [Equipamento](F21_GEAR.md), [módulos](MODULES.csv) e [80 peças](F21_GEAR.csv) |
| Exploração e fábrica | Prospecção vertical e recarga, controle de acesso, preservação de lote com insumos válidos, duas alternativas de domínio e duas séries industriais | [Rota](F21_EXPEDITIONS.md), [operação](INDUSTRY.md) e [materiais](MATERIALS.md) |
| Progressão | Três ajustes adicionais de receitas externas, 242 proteções, 82 quests opcionais próprias com 25 XP cada | [Economia](ECONOMY_AUDIT_F21.md), [quests](F21_QUESTS.csv) e [combate](F21_BOSSES.md) |
| Síntese | Mantidos oito domínios, uma Star para oito insígnias e escolha de destino. Novas séries reutilizam insígnia | [Balanceamento](F21_BALANCING.md) e [custo](F21_STAR_COST.csv) |
| Visual | Nenhuma alteração de modelo ou textura. Entre os 746 recursos de assets da V3 só mudaram pt_br.json e en_us.json. As 247 entradas em data são idênticas. O catálogo de processos fica fora de data | Preservadas as nove armaduras. O catálogo local dist/f20/v3/revisao-visual.html serve apenas como referência de arte |

## Instalação exclusiva em cópias

1. Fechar clientes e servidor. Fazer backup completo de instância, mundo, dimensões, playerdata, dados FTB, registros e configurações. Reservar cópias independentes para referência, mundo novo e mundo V3. Nunca marcar o diretório ativo. Para ensaiar migração, copiar o save V3 para a instância limpa de destino ainda fechada, mantendo o backup original intacto.
2. Conferir SHA256SUMS antes de extrair. Usar Python 3.11 ou superior. Nos exemplos, partir de dist/f21/artifacts/ e substituir os caminhos absolutos por cópias limpas verificadas da 0.9.1. O diretório de extração deve ser novo. O instalador não baixa mods, não inicia o jogo e não escreve no repositório ativo.

```sh
shasum -a 256 -c SHA256SUMS
python3 -m zipfile -e phase21-0.21.1-dev.zip ../ensaio-f21
cd ../ensaio-f21
SERVIDOR=/caminho/absoluto/copia-servidor
CLIENTE=/caminho/absoluto/copia-cliente
touch "$SERVIDOR/F21_DISPOSABLE" "$CLIENTE/F21_DISPOSABLE"
python3 install_test.py "$SERVIDOR"
python3 install_test.py "$CLIENTE"
```

3. Decidir sobre o bônus antes do boot. Evitar recarga a quente e mudança de datapack com o servidor em execução. O ensaio de recarga seguido de reentrada simulada excedeu o limite do watchdog. Repetir a instalação em cada cliente. Conferir o mesmo JAR nos dois lados. Para o datapack opcional em mundo já existente, incluir `--world world` na aplicação do servidor ou `--world saves/MundoTeste` no singleplayer. Para um mundo novo, gerar e fechar primeiro, depois usar `python3 install_test.py "$SERVIDOR" --world world --bosses-only`. Essa opção não reaplica capítulos normalizados. Manter o nome legado phase20-boss-rewards para evitar duas cópias. Verificar o datapack carregado e o crédito por morte. Não instalar duas vezes sob nomes diferentes.
4. A verificação completa recusa base de mods divergente, scripts distintos, capítulos ausentes, extras ou regravados, EMC inesperado, outra versão do Core e colisões nos arquivos do delta. Preservar o diagnóstico e partir de outra cópia limpa se houver conflito. O marcador é uma proteção operacional, não detecta processos em execução. O modo `--core-only` serve apenas para diagnóstico, pois omite certificação, geração dos minérios e proteções econômicas.
5. Abrir a referência e as variantes separadamente. Seguir [o roteiro](F21_PLAYTEST.md). Em caso de falha, fechar as cópias, guardar logs e restaurar **toda a instância e o mundo correspondentes**. Não abrir o mundo alterado retirando só o JAR. Não há retrogen. Verificar geração apenas em chunks novos.

## Reconciliação antes de autorizar

| Caminho ou estado | Responsável pela próxima verificação | Decisão e teste |
|---|---|---|
| pack/config/ftbquests/quests/chapters, era_progression_mvp e cinco ascensioncore_* | Gabriel com Cauê | Reexecutar o grafo sobre o snapshot conjunto e conferir normalização, interações e marcos. Preservar IDs. Resolver divergência no gerador próprio |
| pack/kubejs/server_scripts, 20_ascensioncore_discovery, 22_ascensioncore_technology | Gabriel | Verificar PlayerStages, ascensioncore:certified_samples, APIs de equipe e as 14 substituições + ascensioncore:infinity_batch. Qualquer receita ignorada requer nova análise |
| config/ProjectE/custom_emc.json e replication/tags/item | Gabriel | Reconciliar lista protegida com as configurações vigentes. Testar EMC, padrões antigos, desmontagem e armazenamento com NBT |
| Loot de salas, NBT de cidades, blocos recuperáveis, recompensas e acesso | Cauê | Cruzar [candidatos](F21_OP.csv) e tags com as branches completas. Conferir drops de máquina recuperada e loot dinâmico. Se houver atalho, propor troca local ao responsável pela sala |
| Geração de minério, acessos e Lua | Cauê com Gabriel | Comparar regiões antigas, bordas de construções e chunks novos. Validar ida, volta e salvamento nas duas Luas. Preservar a visita a ad_astra:moon e distinguir ascension:lunar_sample de ascensioncore:lunarium_sample |
| Lock, cliente, rede, login e parada | Cauê com Gabriel | Confirmar versões e hashes finais nos dois lados, login de duas contas, reentrada, tempo de terreno e parada segura. Isolar falhas com e sem o Core antes de alterar a distribuição |
| Balanceamento e promoção | Gabriel e Cauê | Realizar as sessões e comparar economia, chefes, desempenho, claims e retomada após reinício. Só então decidir pela integração mediante nova autorização |

Para reproduzir a compilação sem o socket do Gradle, usar na raiz `python3 phase20-integration/tools/build_local.py --server dist/f21/baseline` com bibliotecas locais e compilador compatível. O parâmetro opcional `--probe` gera outro JAR exclusivamente para QA interno. Executar `python3 phase20-integration/tools/bundle.py` e `python3 phase20-integration/tests/install.py` após atualizar as matrizes. A referência de base está fixada no gerador. Mudança de referência exige repetir a reconciliação. Evidências e limites no [registro de execução](PROGRESS_F21_GPT.md).
