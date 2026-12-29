# Rejeições, reservas e sandbox separado — Fase 3 (Espaço e exploração)

Data: 29/12/2026 · Base preservada: Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21`, lock `0.3.0-core`.

## Rejeições, reservas e substituições

| Candidato | Origem | Decisão | Motivo técnico / design | Alternativa adotada |
|---|---|---|---|---|
| `Create Cosmonautics` (`micg1iTH`, `26.12.310`) | Modrinth | **Sandbox separado (`status: "sandbox"`)** | Sem ponte confirmada para dimensões do `Ad Astra` (`ROADMAP.md` / `COMPATIBILITY.md`). Validado isoladamente em `dist/p3-cosmonautics/` e mantido fora do lock principal para não duplicar progressão espacial. | `Ad Astra 1.16.26` + `Ad Astra: Planets 1.0.0` (65 dimensões totais no servidor). Ver [phase3-cosmonautics-sandbox.md](phase3-cosmonautics-sandbox.md). |
| `Jurassic Revived` (`o8XByMF0`) | Modrinth | Rejeitado (reserva) | `MODLIST.md` define `Jurassic Reborn 1.4.2` como sistema genético P0 único; não duplicar dois sistemas de dinossauros/DNA. | `Jurassic Reborn 1.4.2` (`3cnkUCbj`) |
| `Unusual Prehistory 2` (`KwCqEdeN`) | Modrinth | Rejeitado (reserva) | Reserva beta; evitada duplicação de fósseis e entidades pré-históricas com `Jurassic Reborn`. | `Jurassic Reborn 1.4.2` (`3cnkUCbj`) |
| `Citadel` oficial (`jJfV67b1`, `2.7.1`) | Modrinth | Não duplicado | A Fase 2 já fornece `citadel-1.21.1-port` (`XjY0RcQj`, `2.7.6`), que declara `modId = citadel` e atende integralmente às faixas de `Jurassic Reborn` (`[2.7.0,)`), `Alex's Mobs` (`1.22.17`) e `Alex's Caves` (`[2.6.0,)`) sem conflito em runtime. | `citadel-1.21.1-port 2.7.6` (preservado da Fase 2) |
| `Ice and Fire (Unofficial Port)` | CurseForge | Rejeitado | Port comunitário fora do Modrinth, sem necessidade crítica após inclusão de `Twilight Forest`, `Aether`, `Cataclysm`, `Mowzie's Mobs`, `Deeper and Darker` e `Alex's Caves`. | Suíte de bosses e dimensões P1 validada |
| `Advanced Rocketry: Beyond` / `Aeronauten` / `Stellaris` | CurseForge / Modrinth | Rejeitado | Evitar sistemas espaciais concorrentes e alphas não estabilizados (`EXPLORATION.md`). | `Ad Astra 1.16.26` + `Ad Astra: Planets 1.0.0` |
| `MineJurassic: Hammond's Legacy` (`pOLWb5Z9`) | Modrinth | Não incluído (opcional) | Decorativo opcional fora do sistema genético P0; mantido fora do lock `0.3.0` para evitar excesso de blocos cosméticos redundantes com `Jurassic Reborn`. | `Jurassic Reborn 1.4.2` + coleção de decoração da Fase 2 |

## Notas técnicas registradas na Fase 3

1. **Ad Astra: Planets (`1.0.0`, CurseForge `1765411:9323739`):** a página do CurseForge menciona `1.0.1` sem expor o numeric file ID na busca pública; fixada a versão release `1.0.0` (`4.543.128 B`, SHA-1/SHA-512 verificados) que carregou todas as dimensões de planetas e luas externos (Júpiter, Saturno, Urano, Netuno, Plutão, Éris e luas, 107 estruturas, foguetes Tier 5–10) com `Ad Astra 1.16.26`.
2. **The Lost Cities (`1.21-8.4.12`):** configurado em `pack/config/lostcities/common.toml` e `pack/config/lostcities-server.toml` com `selectedProfile = ""` no Overworld (preservando `Regions Unexplored`, `Deeper Oceans` e dungeons) e dimensão dedicada `lostcities:lostcity=default` (acessada por cama sobre `minecraft:diamond_block` cercada por crânios).
3. **Every Compat:** com as madeiras das novas dimensões (`Twilight Forest`, `Aether`, `Deeper and Darker`, `Upgrade Aquatic`, `Jurassic Reborn`), o maior contribuinte de blocos dinâmicos subiu para `Macaw's Furniture` (`3.880` blocos; total do servidor `64.877` blocos). Monitorar uso de RAM no cliente gráfico de 16 GB.
