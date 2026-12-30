# Fase 15 — Otimização, QA, multiplayer e release (`0.9.0` candidata local)

## Status

**Candidata local `0.9.0` concluída (não publicada e não declarada release estável final enquanto testes manuais interativos listados abaixo estiverem pendentes).** Nenhum commit ou push automático foi feito, e nenhuma instalação pessoal foi alterada.

## Perfis e contagens finais (`pack/lock.json`: `361` mods)

| Perfil | Cliente | Servidor | Índice `.mrpack` | Notas |
|---|---:|---:|---:|---|
| `core` | `359` | `328` | `360` | Sodium `0.8.15` + SSRD `2.1.3` (sem Distant Horizons) |
| `visual` | `360` | `328` | `361` | Acrescenta Distant Horizons `3.5.0` no cliente; **mesmo servidor de `core`** |
| `fallback` | `358` | `327` | `359` | Sem SSRD nos dois lados; mantém Sodium para Create Deep Seas |
| `cosmonautics` | `21` | `19` | `21` | Laboratório espacial independente com mundo novo |

O `AI Improvements` (`0.5.3`) é o primeiro mod exclusivamente `server-only` (`env.client=unsupported`, `env.server=required`), motivo pelo qual o índice `.mrpack` lista 1 entrada a mais que os JARs instalados no cliente. `tests/release.py` foi atualizado para validar esse contrato oficial do formato `.mrpack`.

## Matriz de otimização da Fase 15

### Integrados (`+8` mods verificados via Modrinth API + `META-INF/neoforge.mods.toml` + SHA-512/SHA-1)

| Mod | Versão | Lado | Licença | Função |
|---|---|---|---|---|
| **Clumps** | `19.0.0.1` | client + server | MIT | Agrupa orbes de XP, reduzindo entidades em farms. |
| **Chunky** | `1.4.23` | client + server | GPL-3.0-only | Pré-geração administrativa opcional com raio limitado e backup prévio. |
| **AI Improvements** | `0.5.3` | server-only | ARR | Otimiza tarefas de IA no servidor sem alterar comportamento de pets/dinossauros. |
| **Dynamic FPS** | `3.11.4` | client-only | MIT | Reduz uso de GPU/CPU com janela minimizada ou em segundo plano. |
| **BadOptimizations** | `3.0.3` | client-only | ISC | Micro-otimizações de cache; auto-desativa `enable_entity_renderer_caching` com `twilightforest`. |
| **Fast IP Ping** | `v1.0.13` | client-only | LGPL-3.0-only | Evita travamentos de DNS ao consultar servidores multiplayer. |
| **Sodium Extra** | `mc1.21.1-0.9.7` | client-only | LGPL-3.0-only | Exige exatamente `sodium [0.8.15+mc1.21.1]`; 36 opções extras de vídeo. |
| **Reese's Sodium Options** | `mc1.21.1-2.2.9` | client-only | MIT | Exige exatamente `sodium [0.8.15+mc1.21.1]`; menu pesquisável do Sodium. |

### Já presentes da base `0.8.0` (preservados)
- `ModernFix 5.29.2`, `FerriteCore 7.0.3`, `Entity Culling 1.12.3`, `Sodium 0.8.15`, `SSRD 2.1.3`, `Distant Horizons 3.5.0` (perfil `visual`), `spark 1.10.124`, e poda cirúrgica `Every Compat` (`31.210` blocos compat / cache em disco).

### Avaliados e rejeitados/adiados (`pack/catalog.json`)
- **Incompatíveis/não empilhar:** `Embeddium`, `OptiFine`, `Rubidium`, `Lithium` (risco Sable/Rapier), `ImmediatelyFast` (histórico Flywheel/DH/Metal), `C2ME` (experimental/concorrência worldgen).
- **Adiados por segurança/baixo ganho comprovado:** `More Culling` (risco Copycats/FramedBlocks/Sable), `Alternate Current` (ordem redstone Create), `FastSuite`, `FastWorkbench`, `FastFurnace` (conflito/redundância ModernFix+KubeJS), `Noisium` (dimensões custom), `ServerCore` (spawn/ativação sem teste 2+ contas), `Iris` (conflitos Aeronautics/SSRD/Metal/DH), `Observable` (`spark` já cobre), `Let Me Despawn` (risco em pets/dinossauros/NPCs/veículos).
- **Sem release oficial NeoForge 1.21.1 / obsoletos:** `Krypton`, `Connectivity`, `Debugify`, `Memory Leak Fix`, `Smooth Boot Reloaded`, `LazyDFU`.

## Ajustes finais de configuração e testes

- **`pack/config/ProjectE/mapping.toml`:** adicionada seção `[mappers.Crafting-Mapper.IceAndFireDragonForgeMapper]` com `enabled = false` dentro de `Crafting-Mapper` (que permanece `enabled = false`), eliminando o aviso `is not correct. Correcting` no boot do servidor.
- **Servidor dedicado isolado (`dist/p15/server_final.log`, `328` JARs, `-Xms4G -Xmx7G`, `exit 0`):**
  - `AI-Improvements 0.5.3`, `Chunky 1.4.23` e `Clumps 19.0.0.1` confirmados carregados.
  - `Done (34.769s)`, **`4/4` scripts KubeJS com `0` erros/warnings**, **`55` receitas adicionadas / `17` removidas / `0` falhas**, **`9` estágios no Chapters**, **`FTB Quests: 10 chapter groups, 70 chapters, 601 quests, 7 reward tables`**, `0` aviso em `ProjectE/mapping.toml`.
  - `spark tps`: **`20.0, 20.0, 20.0, 20.0, 20.0`** (CPU processo `20%`).
- **Ciclo real de backup e restauração (`tools/backup.py`):**
  - `save` gerou `dist/p15/world-backup-p15.zip` (`8,2 MB`); `restore` criou `dist/p15/server-restored` do zero (com `level-name=world`).
  - Boot do servidor restaurado (`dist/p15/server_restored.log`, `exit 0`): **`Done (15.646s)`**, `4/4` KubeJS `0` erros, `70` capítulos / `601` quests, `spark tps` **`20.0, 20.0, 20.0, 20.0, 20.0`**.
- **Cliente gráfico isolado Apple M5 (`dist/p15/client_core.log`, `359` JARs, `-Xms2G -Xmx9G -XX:+UseStringDeduplication`, `exit 0`):**
  - `GL info: Apple M5 GL version 4.1 Metal - 91.7, Apple`.
  - `BadOptimizations 3.0.3`, `Chunky 1.4.23`, `Clumps 19.0.0.1`, `Dynamic FPS 3.11.4`, `Fast IP Ping 1.0.13`, `Reese's Sodium Options 2.2.9`, `Sodium Extra 0.9.7` (`36 options available`) carregados.
  - `KubeJS` startup `2/2` (`0` erros/warnings) e client `2/2` (`0` erros/warnings).
  - Menu principal (`Sound engine started`) em **`161,6s`**, `alive_after_10s=True`, **`0` `OutOfMemoryError`, `0` `CrashReport`, `0` `FATAL`, `0` `MixinApplyError`**, `0` processos Java residuais.

## Comparativo de evolução (`0.8.0` → `0.9.0`)

| Indicador | `0.8.0` | `0.9.0` (Fase 15) |
|---|---:|---:|
| Mods no lock | `226` | `361` |
| Cliente / Servidor (`core`) | `225 / 217` | `359 / 328` |
| Capítulos / Quests | `28 / 185` | `70 / 601` |
| Estruturas / Templates / Schematics | `11 / 11 / 5` | `43 / 168 / 36` |
| Receitas de progressão (`01` + `03` + datapack) | `37` | `46 + 8 + 3` |
| EMC positivos / Exclusões | `42 / 53` | `42 / 97` |
| Server `Done` (quente) | `~12–15s` | `15,6s` (restaurado) / `34,8s` |
| TPS servidor ocioso | `20.0` | `20.0` |

## Guia de migração (`0.8.0` → `0.9.0`)

1. **Nunca atualize por cima do save único.** Com o jogo/servidor parado, faça backup com `python3 tools/backup.py save . ../backup-080.zip` (ou copie toda a instância). Em mundo solo, siga o [README](../README.md#antes-de-atualizar-um-mundo-solo).
   **Não migre mundo com monotrilhos (monobogeys) do Steam 'n' Rails anteriores ao Create 0.5.1.** Eles seriam destruídos, porque o pack usa `disableDatafixer = true` em `config/railways-common.toml`.
2. Instale `0.9.0` em uma **nova pasta/instância** usando o mesmo perfil (`core`, `visual` ou `fallback`). No servidor, mantenha `eula.txt`, `server.properties`, `whitelist.json` e `ops.json`.
3. Copie apenas o `world/` restaurado para a instância `0.9.0` e teste primeiro em cópia.
4. Estruturas da Fase 12 aparecem em **chunks novos** (não há retrogeração). Quests preservam os IDs anteriores (`185 → 601` e `14` `quest_links`). Os `42` valores positivos de EMC permanecem iguais.
5. **Variantes de madeira que deixaram de existir.** O Every Compat não cria mais peças do Chipped, Rechiseled, Handcrafted e Another Furniture nas madeiras de outros mods. As que já estiverem no mundo, em baús ou no inventário somem quando a versão nova abrir o mundo. O que estiver guardado dentro de um móvel desses se perde junto. Os quatro mods e as peças originais continuam.
   Antes de atualizar, abra o mundo na versão antiga, esvazie esses móveis e troque as peças. O ID delas começa com `everycomp:af/`, `everycomp:ch/`, `everycomp:hc/` ou `everycomp:rcd/`. Para ver o ID na dica do item, use F3+H.

## Matriz de QA e verificações manuais pendentes

- **Automatizado e verificado:** manifesto/hashes dos 4 perfis, separação cliente/servidor, determinismo dos `.mrpack` / `-server.zip`, auditoria estática de progressão/DAG/EMC/loot/estruturas/NBT/schematics, boot e reabertura de servidor dedicado, ciclo `backup.py save`/`restore` + boot restaurado, boot gráfico no Apple M5 com `9 GiB`.
- **Multiplayer pronto por config (pendente teste com 2 contas reais):** `online-mode=true`, `white-list=true`, `enforce-whitelist=true`, `pvp=false`, `server-ip=127.0.0.1`, `4` vagas, `FTB Teams/Chunks` (`150` claims / `12` ativos), `AeroClaims`, `Lootr`, `Simple Voice Chat` (UDP `24454`, `allow_recording=false`, `force_voice_chat=false`), `FTB Backups 2` (2h, máx `3`, `only_if_players_been_online=true`).
- **Pendências manuais explícitas (antes de declarar release estável pública):**
  1. Teste cooperativo com **duas contas reais** (equipe, compartilhamento de era, reconexão, Lootr, permissões de veículos/AeroClaims, voz UDP `24454`).
  2. Teste de **voo/navegação em movimento** atravessando chunks nos perfis `visual` (DH+SSRD), `core` e `fallback`.
  3. Teste em **Windows 16 GB (Legion i9/RTX 4070)** e importação gráfica limpa no **Prism Launcher**.
  4. **Campanha em sobrevivência**: Fusão Orbital real (`8M FE` + 8 injetores), `keepIngredient` em autocrafting, `ad_astra:fuel_refinery` com diesel/gasolina, e inspeção de terreno das estruturas da Fase 12 em múltiplas seeds.
