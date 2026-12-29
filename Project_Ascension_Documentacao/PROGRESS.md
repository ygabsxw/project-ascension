# Estado do desenvolvimento

## 29/12/2026 — Fase 2 · Tech e mundo básico

**Servidor, extração de registries/receitas, smoke test, reopen, builds dos três perfis e boot gráfico dos clientes `core` e `visual` concluídos; entrada em mundo no cliente gráfico e pilotagem seguem pendentes de interação manual.** A fase 2 adicionou 170 JARs externos ao núcleo preservado da fase 1 (`191` mods resolvidos no lock `0.2.0-core`, `218` mods carregados contando bibliotecas embutidas). A fase 3 não foi iniciada.

### Versões, lock e decisões

- **Base da fase 1 preservada integralmente:** Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21` e os 21 JARs da fase 1 sem alteração de versão (`Create 6.0.10`, `Aeronautics 1.3.3`, `Sable 2.0.7`, `Deep Seas 3.4.8`, `AeroClaims 0.9.5`, suíte FTB + `Architectury`, `JEI 19.76.1.484` + `MezzConfig 0.7.6`, `KubeJS 2101.7.2-build.381` + `Rhino 2101.2.8-build.91`, `FerriteCore 7.0.3`, `Mouse Tweaks 2.26.1`, `Sodium 0.8.15`, `SSRD 2.1.3`, `Distant Horizons 3.5.0`).
- **Infraestrutura (`tools/pack.py`):** estendido para suportar provedores oficiais `curseforge` e `github` (além de `modrinth` e `ftb-maven`), validação de `upstream_environment` com `side_override_reason` para libs de singleplayer (`almost-unified-ie`, `lithostitched`, `smartbrainlib`, `lets-do-foundation`), varredura recursiva de `pack/config/` e `pack/kubejs/`, e nomes de JAR com espaços/parênteses (`Super Factory Manager (SFM)-MC1.21.1-4.34.0.jar`).
- **Perfis `0.2.0` (`pack/lock.json` e `pack/catalog.json`):**
  - `core`: **190** cliente / **182** servidor (`dist/project-ascension-0.2.0-core.mrpack`, `dist/server-lock-core.json`).
  - `visual`: **191** cliente (acrescenta Distant Horizons `3.5.0`) / **182** servidor.
  - `fallback`: **189** cliente (sem DH e SSRD) / **181** servidor.
  - Mods exclusivamente cliente (`sides: ["client"]`): `mousetweaks`, `sodium`, `distanthorizons`, `athena-ctm`, `controlling`, `entityculling`, `fusion-connected-textures`, `just-enough-mekanism-multiblocks`, `searchables`. Nenhum deles entrou nos `server-lock-*.json` ou em `dist/core/server/mods/`.
- **Conjuntos integrados na fase 2:**
  - **Infra/unificação/QoL/perf:** `Almost Unified 1.5.1` + `AU: IE 1.0.1`, `Polymorph 1.2.0`, `Curios 9.6.1`, `Patchouli 93`, `Jade 15.11.0` + `Jade Addons`, `KubeJS Create`, `KubeJS Mekanism`, `Chapters 1.8`, `Create Aeronautics: Compatibility 1.1.3`, `Oritech Sable Compat 0.2.0`, `ModernFix 5.29.2`, `Entity Culling 1.12.3` (client), `spark 1.10.124`, `AppleSkin 3.0.9`, `Controlling 19.0.7` (client), `Nature's Compass`, `Explorer's Compass`, `Corpse`, `Waystones 21.1.48`, `Lootr`, `Sophisticated Backpacks/Storage`, `Functional Storage`, `Xaero's Minimap/World Map`, `Just Enough Mekanism Multiblocks` (client), `FTB Essentials 2101.1.10`.
  - **Create (16 addons, todos compatíveis com `6.0.10`):** `Steam 'n' Rails 1.8.2`, `TFMG Community Edition 1.3.3a` (em substituição ao original CurseForge), `Diesel Generators 1.3.16`, `Crafts & Additions 1.7.2`, `New Age 1.2.0` (`esl 1.0.3` embutido), `Connected 1.3.4`, `Enchantment Industry 2.5.5`, `Copycats+ 3.0.11`, `Design n' Decor 2.2b`, `Deco 2.2.0`, `Slice & Dice 4.3.4`, `Garnished 2.1.9.2`, `Power Loader 2.0.5`, `Jetpack 5.2.1`, `Stuff 'N Additions 2.1.5.a`, `Rechiseled: Create 1.1.1`.
  - **Tech P0/P1:** `Mekanism 10.7.20.86` (+ Generators/Tools/Additions), `Modern Industrialization 2.5.14` + `Extended Industrialization 1.16.5`, `Oritech 1.2.15`, `Immersive Engineering`, `Industrial Foregoing 3.6.40`, `PneumaticCraft 8.2.24`, `Ender IO 8.2.15-beta`, `AE2 19.2.20` + `AdvancedAE 1.6.12` + `ExtendedAE 2.2.41` (GitHub `GlodBlock/ExtendedAE` + `Glodium`), `Refined Storage 2.0.14` (+ Quartz Arsenal/Mekanism Integration), `Powah 6.2.10`, `Extreme Reactors 2.4.28` (`ZeroCore`), `Draconic Evolution 3.1.4.633` (`Brandons Core`, `CodeChicken Lib`), **`ProjectE PE1.1.0`** (CurseForge `226410:6611984`, MIT), `Re:Avaritia 1.4.6.r3`, `Actually Additions 1.3.26`, `Pipez`, `Modular Routers`, `XNet`, `SFM 4.34.0`, `Integrated Dynamics/Crafting/Tunnels/Terminals`, `CC: Tweaked` + `Advanced Peripherals`, `RFTools Base/Builder`, `Hostile Neural Networks`, `Productive Bees`, `Mystical Agriculture/Agradditions`, `Silent Gear`, `Replication`.
  - **Magia:** `Ars Nouveau 5.14.0`, `Iron's Spells 'n Spellbooks 3.16.5`, `Occultism 1.228.0`, `Forbidden and Arcanus 2.6.1`, `EvilCraft 1.2.104`, `Mahou Tsukai 1.36.32`, `Neo Vitae`, `Apotheosis 8.9.1`, `Artifacts 13.2.5`, `Relics`.
  - **Worldgen escolhido, fauna, agricultura e decoração:** `Regions Unexplored 0.6.3` (Overworld, 78 biomas) + `Nullscape 1.2.14` (The End, 3 biomas), `Naturalist 2.1.3`, `Alex's Mobs 1.22.17` (`Citadel 2.7.6`), `Farmer's Delight 1.3.4`, `[Let's Do] Vinery/Meadow/HerbalBrews`, `Handcrafted`, `Another Furniture`, `Supplementaries 4.1.10`, `Amendments`, `Beautify!`, `Cluttered`, `Chipped`, `FramedBlocks`, `Rechiseled`, `Every Compat`, `Factory Blocks`, `SecurityCraft`, `Construction Sticks`, e coleção `Macaw's` (11 módulos).
- **Configurações e scripts criados em `pack/`:**
  - `pack/config/almostunified/unification/materials.json` (caminho real do AU 1.5.1, prioridades `minecraft`, `kubejs`, `create`, `mekanism`, `modern_industrialization`, `immersiveengineering`, `oritech`, `enderio`, `ae2`, `tfmg`).
  - `pack/config/ProjectE/{common,mapping,server}.toml` (copiados do `PE1.1.0` real; `craftableTome = false`, `logFoundExploits = true`).
  - `pack/kubejs/{startup,server,client}_scripts/00_ascension_init.js` (bootstrap idempotente sem alterações de receitas de progressão — reservadas à fase 4).
- **Rejeições e substituições (11 no catálogo):** documentadas em [docs/phase2-rejections.md](../docs/phase2-rejections.md) (`GregTech CEu Modern`, `Thermal Expansion`, `Botania Revived`, `Lithium`, `ImmediatelyFast`, `Biomes O' Plenty`, `Terralith`, `Incendium`, `BloomingNature`, `Decorative Blocks`, `AllTheOres`).

### Evidências reais (macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64)

- Mundo da fase 1 salvo em `dist/p1/world-p1-backup`; heap do servidor de teste ajustado para `-Xms4G -Xmx6G` em `dist/core/server/user_jvm_args.txt`. EULA mantida exclusivamente em `dist/core/server/eula.txt`.
- **Pre-flight de JARs:** 170 JARs da fase 2 em `dist/p2/cache/`. Zero `modId` duplicado; `esl` embutido em `create-new-age`; `cryonicconfig` declara `[1.21,1.21.11]`; as 3 incompatibilidades declaradas (`projecte` vs `mekanism <=10.7.8`, `supplementaries` vs `farmersdelight <1.3.0` e `sodium <0.8.12-beta.1`) são atendidas pelas versões fixadas (`10.7.20`, `1.3.4`, `0.8.15`).
- **Lote 1 (`dist/p2/batch1.log`):** 140 JARs (após incluir `rechiseled` + `supermartijn642corelib`, exigidos por `rechiseled-create`) atingiu `Done (7.684s)`, exit `0`, Rapier inicializado em 4 dimensões.
- **Lote 2 completo (`dist/p2/batch2.log`):** 182 JARs atingiu `Done (9.410s)`, exit `0`. Almost Unified carregou `49.029/53.023` receitas em `464,2 ms` (resultando em `52.731`). Rapier inicializado nas 9 dimensões (`overworld`, `neovitae:dungeon`, `irons_spellbooks:pocket_dimension`, `mahoutsukai:reality_marble`, `the_nether`, `the_end`, `ae2:spatial_storage` e 2 dimensões de teste).
- **Extração real de registries e receitas (`dist/p2/audit_export_final.log` → `dist/p2/dumps/` e [docs/phase2-registry-summary.json](../docs/phase2-registry-summary.json)):**
  - `mods=218`, `items=56569`, `blocks=50294`, `fluids=568`, `entities=837`, `biomes=153` (`78` de `regions_unexplored`, `3` de `nullscape`), `dims=6`, `recipes=50369` (`291` tipos), `materialTags=763`.
  - Script temporário `tests/phase2_audit/export_registries.js` removido de `dist/core/server/kubejs/` antes do smoke test e dos builds.
- **Worldgen e smoke test in-world (`dist/p2/smoke_test.log`):**
  - Biomas localizados em mundo real: `regions_unexplored:autumnal_maple_forest` (`181` blocos), `regions_unexplored:bamboo_forest` (`181`), `regions_unexplored:prairie` (`320`), e no The End `nullscape:crystal_peaks` (`2195` blocos, `271 ms`).
  - 30 blocos reais verificados no dump posicionados via `setblock` (Create, TFMG, Diesel Generators, Crafts & Additions, Mekanism, MI, Oritech, IE, Industrial Foregoing, PneumaticCraft, Ender IO, AE2, Refined Storage, Powah, Extreme Reactors, Draconic, ProjectE, Re:Avaritia, Ars Nouveau, Iron's Spells, Occultism, Forbidden & Arcanus, EvilCraft, Neo Vitae, Sophisticated/Functional Storage, FramedBlocks, Macaw's, Regions Unexplored, Waystones) sem falhas.
  - Regressão fase 1: `sable assemble area 5 210 5 7 211 7` montou sublevel de 18 blocos (`3de658e6-e700-4b31-b225-f853125c57f1`, massa `5.0`, assento Create + madeira).
  - `spark tps`: `19.98 / 19.99 / 20.0 / 20.0 / 20.0 TPS` (mediana `4,7 ms`, p95 `12,1 ms`, CPU processo `2%`).
- **Save & reopen (`dist/p2/reopen.log`):** `Done (3.866s)`, exit `0`; `9/9` verificações `execute if block` retornaram `Test passed`; sublevel `3de658e6-e700-4b31-b225-f853125c57f1` persistido intacto (`Mass: 5.0`, `Y: 107.82`).
- **Builds e integridade (`tools/pack.py`):** `check`, `build`, `prepare` e `verify` concluídos para `core`, `visual` e `fallback`. ZIPs válidos, zero `.jar` embutidos, presença confirmada de `overrides/config/` e `overrides/kubejs/`, ausência de mods client-only nos locks de servidor.
- **Cliente gráfico no Apple M5 (`dist/p2/run_client.py`, com autorização do usuário usando `~/Documents/curseforge/minecraft/Install/` e `--gameDir` isolado em `dist/{core,visual}/client/`):**
  - `core` (`190` mods, `dist/p2/client_core.log`): Java 21.0.13.1+2 ARM64, OpenGL `4.1 Metal - 91.7` (Apple M5), Sodium `0.8.15`, SSRD `2.1.3` (`Standard Mode`, `MOD IS ACTIVE AND RUNNING`), `KubeJS Client` (`1/1` script sem erros), `Client resource reload complete!` e `Sound engine started` no menu principal em ~88 s.
  - `visual` (`191` mods, `dist/p2/client_visual.log`): mesma pilha + `DistantHorizons 3.5.0` (`[DistantHorizons] Config initialised`), atingiu `Sound engine started` no menu principal em ~108 s sem crash.

### Limitações conhecidas e avisos benignos

- **Média · Entrada em mundo no cliente gráfico:** os clientes `core` e `visual` abriram o menu principal no Apple M5 sem falhas, mas clicar para criar/abrir mundo e pilotar veículos segue dependente de interação manual (o macOS não expõe a janela Java à automação de cliques/teclas). `relics` e `create_sa` têm 2 mixins cliente ignorados no servidor; `create_jetpack 5.2.1` emite erro benigno de `ModConfigEvent$Reloading` no boot do servidor.
- **Baixa/Média · Every Compat (`19.746` blocos):** corresponde a `39,26%` dos `50.294` blocos registrados (maior volume: `Macaw's Furniture`, `2.440` blocos). Se o uso de RAM ou tempo de carregamento no cliente M5/Windows 16 GB ficar elevado, podar entradas em `pack/config/everycomp-entries.toml`.
- **Baixa · Loot tables/receitas opcionais sem mod alvo:** avisos esperados de `dndecor`, `create_connected` (dye_depot), `beautify`, `createdieselgenerators`, `create_sa`, `extendedae` (`ex_emc_interface`), `sfm`, `advanced_ae` (`ae2wtlib`), `productivebees` (`modularbees`), `factory_blocks` (`chipped:mason_table`) e `farmersdelight` (`silentgear/cutting/netherwood`). Ver [docs/phase2-rejections.md](../docs/phase2-rejections.md).
- **Baixa · Sable / `copycats`:** aviso `Unknown block: copycats:copycat_catwalk` ao aplicar tags de física; sem impacto nos testes de montagem e queda.
- **Nota · `ServerEvents.recipes` e `garnished`:** durante a auditoria, ativar `ServerEvents.recipes` acionou erros de parse do `kubejs-create` em receitas `create:filling` de `garnished` que usam `fluid_stack`/`fluid_tag`. Considerar na fase 4 ao manipular receitas Create via KubeJS.
- **Nota · Projeto CurseForge/GitHub:** `ProjectE` (`curseforge`) e `ExtendedAE` (`github`) podem exigir atenção ao importar `.mrpack` em launchers que aceitam apenas Modrinth no índice; usar `prepare` + cópia manual ou validar no Prism.

### Próximas três ações (retomada pelo Codex — iniciar fase 3)

1. **Validação rápida do cliente `0.2.0-core` / `visual` no Mac M5 (e Windows se disponível):** conferir tempo de carregamento/RAM com Every Compat, JEI/Almost Unified, máquinas base, `Xaero's`, `Entity Culling` e pilotagem de veículo pendente da fase 1.
2. **Fase 3 — Espaço e exploração:** resolver e fixar `Ad Astra` + `Ad Astra: Planets`, `Hybrid Aquatic`, `Aquaculture 2`, `Upgrade Aquatic`, `Deeper Oceans`/`Underwater Village`, `YUNG's` / `When Dungeons Arise` / `Seven Seas`, `The Lost Cities` e `Jurassic Reborn` (Projeto Genesis), mantendo `Create Cosmonautics` em sandbox separado.
3. **Balanceamento preparatório (ponte para fase 4):** revisar `docs/phase2-registry-summary.json` (763 tags de materiais, 291 tipos de receita) e configurar `custom_emc.json` / exclusões do ProjectE antes de abrir gates de progressão.

---

## Histórico da fase 1

## 29/12/2026 — Fase 1 · Núcleo e física

**Implementação entregue, aceitação parcial.** Cliente e servidor abriram mundos novos no Apple M5. A propulsão foi validada no servidor. A pilotagem pelo jogador segue pendente. A fase 2 segue por iniciar.

### Versões e decisões

- Minecraft 1.21.1, NeoForge 21.1.269 e Java 21 preservados. O catálogo e o lock em `pack/` cobrem 21 JARs externos no conjunto dos três perfis. O lock registra os IDs ou coordenadas Maven, hashes, dependências e lados. O índice de cada pacote referencia as origens oficiais. [Modrinth](https://modrinth.com/) · [Maven FTB](https://maven.ftb.dev/releases/dev/ftb/mods/)
- Create 6.0.10 inclui Flywheel 1.0.6, Ponder 1.0.82 e Registrate. Aeronautics 1.3.3 inclui Simulated e Offroad. Sable 2.0.7 e Deep Seas 3.4.8 compartilham Sable Companion 1.6.0. Deep Seas tem classificação beta no Modrinth. O manifesto interno limita a exigência de Sodium ao cliente, assim como o SSRD. [Aeronautics](https://modrinth.com/mod/create-aeronautics/version/demX2roU) · [Deep Seas](https://modrinth.com/mod/create-deep-seas/version/ZL3n46XL)
- FTB Library 2101.1.41, Teams 2101.1.12, Chunks 2101.1.25, Quests 2101.1.42, Ultimine 2101.1.17, XMod Compat 21.1.15 e Architectury 13.0.12. AeroClaims 0.9.5 beta tentava usar OPAC por padrão. Em `pack/config/`, definidos FTB Teams, FTB Chunks, 150 claims e 12 chunks forçados por equipe. O servidor confirmou os dois provedores e manteve os limites.
- A primeira tentativa com JEI 19.51.0.418 falhou pelo mínimo 19.53.0.425 do FTB XMod Compat. A conclusão preliminar da fase 0 sobre a faixa declarada pelo JEI foi revista. O NeoForge carregou **JEI 19.76.1.484 + MezzConfig 0.7.6** sem alterações ao JAR. FTB Quests registrou JEI como provedor e ativou a integração KubeJS. KubeJS 2101.7.2-build.381 inclui Better Advanced Tooltips build.1, confirmado no log. Rhino 2101.2.8-build.91 e MezzConfig são beta.
- `tools/pack.py` aceita `--profile core`, `visual` ou `fallback`. Sodium 0.8.15 está nos três clientes. SSRD 2.1.3 está em ambos os lados de core e visual, com distância inicial 64. DH 3.5.0 entra apenas no cliente visual. O autor registra teste com DH 3.5.0 e Sable 2.0.7 em SSRD 2.1.2. Escolhida a correção 2.1.3 para falhas de renderização. A combinação local ainda requer validação visual. [SSRD 2.1.2](https://modrinth.com/mod/ssrd/version/4xMI2jhY) · [SSRD 2.1.3](https://modrinth.com/mod/ssrd/version/tcD1DJlf)

### Evidência local

- macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64. Aceite da EULA autorizado pelo operador exclusivamente em `dist/core/server/eula.txt`. Servidor em loopback, whitelist e autenticação online. Instalação NeoForge copiada do bootstrap para instância independente, com mundo novo. Servidor encerrado via `stop`.
- `python3 tools/pack.py prepare both` por lado e `verify both` em core. Os três builds foram inspecionados quanto a integridade ZIP, ausência de JARs embutidos e correspondência entre índice e lock de servidor. Hashes dos clientes conferidos para core (20), visual (21) e fallback (19). Locks de servidor com 18, 18 e 17 arquivos respectivamente. Apenas o servidor core foi iniciado.
- `./run.sh nogui` atingiu `Done (3.721s)` e inicializou Rapier nas três dimensões. Em chunk temporariamente forçado, `sable assemble area 5 210 5 7 211 9` montou uma plataforma de madeira com assento Create e envelope Aeronautics. AeroClaims detectou o veículo. Com impulso linear (20, 35, 0), X passou de 6,500 para 8,300. Após `save-all flush`, parada e reinício (`Done (1.382s)`), `sable info a3c87da3-fa5d-4d7a-ac76-facc3d73c424` confirmou o mesmo subnível, massa 8,25 e posição (8,300, 201,572, 7,451). Forceload de teste removido.
- Boot com provedores FTB corrigidos atingiu `Done (1.151s)`. NeoForge completou os valores padrão dos dois TOMLs, incorporados ao pacote. Logs locais em `dist/p1/jei-old.log`, `first.log`, `reopen.log` e `ftb.log`. Avisos de refmap sem falha de inicialização observada.
- O perfil CurseForge foi criado com Minecraft 1.21.1 e NeoForge 21.1.269. O painel listou 19 mods. Os 20 JARs e os três arquivos de configuração na pasta do perfil coincidiram byte a byte com o cliente core. A validação do lock também rejeitou em memória o retorno do JEI 19.51.0.418 pelo requisito do XMod Compat.
- Após renovar a sessão, o cliente core abriu `New World` no CurseForge. O log do perfil em `logs/latest.log` registrou Apple M5 OpenGL 4.1 Metal, Sodium 0.8.15, SSRD ativo com solicitação de 64 chunks, 3.013 receitas, Rapier nas três dimensões, entrada do jogador às 00:31:27 e JEI inicializado em 1,325 s. Flywheel selecionou automaticamente instancing ao invés de indirect. Scripts gerados pelo KubeJS carregaram sem erros.
- Segundo ensaio no servidor com `function ascension_test:sled` e `sable info @l`. O trenó de massa 10, com assento, motor criativo Create e hélice Aeronautics, avançou de X 47,069 a X 59,069 até o batente, sem impulso de comando. Registro em `dist/p1/boot.log`. Chunks de teste liberados e servidor encerrado. Datapack em `tests/vehicle/`, excluído dos builds e copiado para o mundo descartável do cliente.

### Bloqueios e próximas três ações

1. **Alta · Veículo no cliente.** O macOS não expôs a janela Java à automação. Confirmar visualmente a corrida do trenó e a pilotagem no perfil **Project Ascension Fase 1**. [Guia de teste](../README.md)
2. **Alta · Gameplay e multiplayer.** Testar cinética, casco e mergulho em Deep Seas, Ultimine, equipe, permissões e rejoin. O servidor registrou zero jogadores durante os testes.
3. **Média · Renderização.** Comparar core, visual e fallback no cliente M5 e, quando disponível, no Windows. Registrar artefatos e eventuais falhas antes de fechar a aceitação da fase 1.

## Histórico da fase 0

**29/12/2026 · Fase 0 — Bootstrap concluído.** Validação de runtime parcial. O cliente gráfico e a abertura de mundo no servidor seguem pendentes.

## Entregas e decisões

- Mantidas as decisões do brief consolidado em 28/12/2026. A raiz agora tem instruções para o projeto, guia de instalação e regras para excluir instalações de teste, JARs, saves e logs do Git.
- `pack/catalog.json` documenta os candidatos avaliados no bootstrap. `pack/lock.json` fixa Minecraft 1.21.1, NeoForge 21.1.269, Java 21, FerriteCore 7.0.3 para ambos os lados e Mouse Tweaks 2.26.1 para o cliente. Modrinth fornece artefatos primários com IDs, tamanho e SHA-1/SHA-512. O instalador do NeoForge tem SHA-1 conferido contra o Maven oficial e SHA-256 calculado a partir do mesmo arquivo. FerriteCore declara NeoForge `[21.1.218,)` e Minecraft `[1.21.1,1.22)` no JAR. Mouse Tweaks é classificado como exclusivamente cliente no Modrinth e declara o mod ID `mousetweaks` no JAR. A API não declara dependências adicionais para os dois arquivos selecionados. [NeoForge 21.1.269](https://maven.neoforged.net/releases/net/neoforged/neoforge/21.1.269/) · [FerriteCore 7.0.3](https://modrinth.com/mod/ferrite-core/version/x7kQWVju) · [Mouse Tweaks 2.26.1](https://modrinth.com/mod/mouse-tweaks/version/9I21YYxf)
- JEI segue como candidato P0 para a fase 1. Os JARs 19.76.1.484, 19.64.0.455 e 19.51.0.418 trazem a faixa `[1.21, 1.21.1)` no manifesto interno, que exclui o limite 1.21.1. Os três arquivos ficaram fora do lock. Mouse Tweaks cobre o teste de separação por lado. [JEI 19.76.1.484](https://modrinth.com/mod/jei/version/Eynzc0hl) · [JEI 19.64.0.455](https://modrinth.com/mod/jei/version/iv3KiVkE) · [JEI 19.51.0.418](https://modrinth.com/mod/jei/version/ufHUqt9b)
- `tools/pack.py` valida o lock, gera o `.mrpack` para Prism e uma lista derivada para servidor, e prepara os dois perfis locais com verificação de hashes. O [README da raiz](../README.md) cobre também a instalação manual em perfil novo do CurseForge. Os JARs ficam em `dist/`. O servidor de teste usa loopback, whitelist e autenticação online.

## Evidências

- Ambiente local macOS 27.3 ARM64, Python 3.14.7. O Java do sistema era 26. Temurin 21.0.13.1+2 ARM64 foi baixado da Adoptium, conferido por SHA-256 e executado de `dist/bootstrap/runtime/`. [Build Temurin testada](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13.1%2B2)
- `python3 tools/pack.py check`, `build`, `prepare both` e `verify both` passaram. O cliente isolado contém dois JARs. O servidor contém somente FerriteCore. Dois builds geraram um `.mrpack` idêntico byte a byte. O índice e o lock derivado foram conferidos contra o lock principal quanto a plataforma, arquivos, URLs, tamanhos, hashes e lados. [Especificação do .mrpack](https://support.modrinth.com/en/articles/8802351-modrinth-modpack-format-mrpack)
- O instalador oficial com `--installServer .` concluiu em `dist/bootstrap/server/`. `./run.sh nogui` com Temurin 21 detectou Minecraft 1.21.1, NeoForge 21.1.269 e FerriteCore 7.0.3 e parou no aviso de EULA, com `eula=false`. Logs locais em `dist/bootstrap/neoforge-install.log` e `dist/bootstrap/server-smoke.log`.
