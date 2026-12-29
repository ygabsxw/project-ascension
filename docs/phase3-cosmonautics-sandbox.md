# Sandbox separado — Create: Cosmonautics (`26.12.310`)

Data: 29/12/2026 · Ambiente: macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64, Minecraft `1.21.1`, NeoForge `21.1.269`.

## Configuração do sandbox

- **Isolamento:** executado em `dist/core/server/` com troca temporária de `mods/` e `world/` (preservando a autorização única da EULA em `dist/core/server/eula.txt`), contendo apenas os **18** JARs de servidor da Fase 1 (`Create 6.0.10`, `Aeronautics 1.3.3`, `Sable 2.0.7`, `Deep Seas 3.4.8`, suíte FTB, `JEI`, `KubeJS`, `FerriteCore`, `SSRD`) + **`cosmonautics-26.12.310.jar`** (`22.513.684 B`, Modrinth `micg1iTH`).
- **Módulos internos detectados no JAR:** `rocketnautics` (`26.12.310`) e `dimensional_sable` (`1.0.5`).
- **Dependências declaradas no JAR:** `minecraft [1.21.1]`, `neoforge [21.1.1,)`, `create [1.21.1,)`, `aeronautics [1.0.0,)`, `sable [2.0.3,)`.

## Evidência real (`dist/p3-cosmonautics/sandbox.log` e `cosmo_dump.json`)

- **Inicialização:** `Done (2.809s)`, exit `0`.
- **Física Rapier:** inicializada sem erros em todas as 5 dimensões (`minecraft:overworld`, `minecraft:the_nether`, `minecraft:the_end`, `rocketnautics:deep_space`, `rocketnautics:moon`).
- **Registros extraídos (`[CosmoSandbox] OK`):**
  - `2` dimensões próprias: `rocketnautics:deep_space`, `rocketnautics:moon`.
  - `40` blocos e `56` itens (`rocket_thruster`, `booster_thruster`, `rcs_thruster`, `vector_thruster`, `separator`, `magnetic_stabilizer`, `hologram_block`, `sputnik`, `titanium_ore`/`titanium_alloy`, `space_helmet`, `jetpack`).
- **Save/shutdown:** `Saving sub-levels` concluído nas duas dimensões `rocketnautics:*` sem exceções.

## Conclusão técnica e decisão para o pacote principal

- **Compatibilidade técnica com Create 6.0.10 + Aeronautics 1.3.3 + Sable 2.0.7:** confirmada em servidor dedicado.
- **Motivo para manter fora do lock `0.3.0` (`status: "sandbox"`):** o mod cria sua própria dimensão `rocketnautics:moon` e `rocketnautics:deep_space` sem ponte nativa para as 55+ dimensões do `Ad Astra` + `Ad Astra: Planets` (evitando duplicidade de "duas Luas" e dois sistemas de foguete concorrentes na campanha principal, conforme `ROADMAP.md` e `COMPATIBILITY.md`).
- **Caminho futuro opcional (pós-MVP):** se desejado no futuro, pode ser habilitado apenas como módulo experimental/opcional com papéis claramente separados ou ponte Java dedicada — nunca como requisito de progressão.
