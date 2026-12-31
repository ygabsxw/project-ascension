# Resultado da otimização

31/12/2026, branch `claude/otimizacao`. Causas e método em [otimizacao-diagnostico.md](otimizacao-diagnostico.md).

**Resumo.** O JEI ficou cerca de um terço mais rápido, a recarga de recursos caiu uns 20 s e o jogo abre 20 a 30 s antes na máquina de teste. O cliente novo entrou em um servidor montado de `c135a3a`, sem mudança nele. Três shaders vêm no pacote, desligados. **FPS e aparência não foram medidos**, porque a máquina de teste não tem placa de vídeo.

## Antes e depois

Medido no perfil `core`, na mesma máquina de nuvem: 4 núcleos, 16 GB, OpenGL por software. Os segundos não valem para o seu PC. As faixas juntam rodadas diferentes, e há ruído de até 25 s na abertura.

| Medida | Antes | Depois |
|---|---:|---:|
| Abrir até o menu | 179 a 203 s | 160 a 174 s |
| Etapa de modelos na abertura | 45 s | 15 a 21 s |
| Recarga de recursos (F3+T) | 68 a 73 s | 49 a 54 s |
| JEI, em mundo local | 80 a 91 s | 50 a 54 s |
| Só o Farmer's Delight, no JEI | 23 a 25 s | 0,1 s |
| Ingredientes do JEI, em multijogador | 11,2 s | 5,3 s |
| Fim do JEI até o mundo estável, em multijogador | 87 s | 76 s |
| Heap vivo no mundo local | 5,7 GB | 5,5 GB |
| Memória do processo no mundo local | 12,6 GB | 12,7 a 12,9 GB |
| Abrir o inventário, 1ª e 2ª vez | 651 e 218 ms | 600 a 647 e 126 a 170 ms |

- As duas linhas de multijogador isolam só o atalho do Every Compat, com uma rodada de cada. Cliente e servidor dividiam a mesma máquina, com pouca folga de memória.
- **A memória do processo não caiu.** Quem define esse valor é o limite de memória dado ao Java.

### Nada sumiu do JEI

- Mesmos 77.517 itens e 607 categorias.
- Das 623 linhas comparadas entre antes e depois, 621 são iguais. Nas outras duas, a poção muda de identificador em toda abertura, e a contagem é a mesma. A reciclagem do Immersive Engineering varia entre 765 e 766 também sem a mudança.
- Em multijogador, a lista com e sem o atalho do Every Compat é igual, fora esse identificador de poção.

## O que mudou

**Para todos**
- [Script de cliente](../pack/kubejs/client_scripts/02_ascension_desempenho.js) que evita contas repetidas de Lightman's Currency, Farmer's Delight e Every Compat. Se um desses mods mudar por dentro, o script avisa no log e o jogo segue pelo caminho lento.
- Instalação nova vem sem a tecla **R** do Iris, que batia com a roda de magias e o JEI.

**Por máquina.** A pasta `ajustes/` do cliente traz opções para Windows com placa dedicada e para Mac Apple Silicon. Nada é aplicado sozinho. Os valores de vídeo são **estimativa**. Detalhes em [PERFORMANCE.md](../Project_Ascension_Documentacao/PERFORMANCE.md#ajustes-por-máquina).

**Shaders.** MakeUp (leve), Complementary Reimagined (equilibrado) e Complementary Unbound (bonito), em `core` e `visual`. Iris e Iris Flywheel Compat entram também no `core`, nas versões já travadas. Guia em [shaders.md](shaders.md).

## O que foi testado

| Teste | Resultado |
|---|---|
| Cliente `core` novo em servidor de `c135a3a`, sem alteração | **Entrou nas três rodadas válidas**, passou pelo JEI, ficou no mundo e saiu normalmente |
| `python3 tests/release.py` e `pack.py check` nos quatro perfis | Passou |
| ZIP do servidor comparado com o de `c135a3a`, em `core`, `visual` e `fallback` | Só mudam `CHANGELOG.md` e `tools/pack.py`. A lista de mods virou teste automático |
| Os três shaders no `visual`, com OpenGL 4.1 simulado e Distant Horizons | Compilaram e ligaram, sem cair no modo de reserva do Iris; piso e veículo de teste (Create e Aeronautics) aparecem nas capturas |
| `pack.py prepare` e `verify` com shaders | Baixou do Modrinth, conferiu o hash e recusou um arquivo cortado |
| Ajustes do Mac no jogo | Valores aceitos e mantidos pelo jogo e pelo Sodium |
| Windows, Mac, placa de vídeo real, FPS | **Não testado** |
| Entrada no servidor de vocês | **Não testado** |

Uma quarta tentativa caiu porque o cliente tentou entrar antes de o servidor terminar de abrir. O teste no servidor usou modo offline na mesma máquina e `-Dneoforge.readTimeout=180`, o ajuste que já está em [SERVIDOR.md](../SERVIDOR.md#queda-em-carregando-terreno). Para caber na memória, o cliente usou um pacote de texturas de teste que esconde as texturas de blocos.

O teste dos shaders mostra que eles abrem, não que ficam bonitos ou rápidos. O OpenGL 4.1 foi simulado em Linux; o driver do Mac pode se comportar de outro jeito. Nos Complementary, tirei o JEI e quatro mods ligados a ele, mais o Jurassic Reborn, para caber na memória. Balões, asas, vidros e veículos distantes não foram vistos com shader.

A queda em 30 s que vocês viram **não foi reproduzida nem dada como resolvida**: o JEI mais curto ajuda, mas o ajuste no servidor continua necessário.

## Propostas

Nada aqui foi aplicado. Os itens marcados mexem no servidor.

| Proposta | Motivo |
|---|---|
| Avisar os autores de Lightman's Currency, Farmer's Delight e Every Compat | A correção certa é no mod; o script é um contorno |
| Copycats+ refaz todas as abas na entrada | Cerca de 13 s depois do JEI |
| MineColonies no JEI | Cerca de 8,5 s |
| Sophisticated Backpacks na abertura | Cerca de 6,5 s |
| Pinturas do Jurassic Reborn | Um atlas de 8192×8192, ~268 MB de vídeo |
| Folhas caindo em dobro (Particular e Falling Leaves) | Desligar um dos dois. Ganho não medido |
| Iris Veil Compat ou Aeronautics Iris Fix | Só se veículos sumirem com shader. É mod novo e não foi testado |
| **Servidor:** cálculo do Replication Calculator | Thread ocupada por minutos depois do `Done` |
| **Servidor:** distribuir um `config/neovitae/materials.json` fixo | Quem abre um mundo local na primeira partida ganha 225 itens do Neo Vitae que o servidor não tem. Esse cliente **entra no servidor** (testado), mas o JEI mostra itens que não existem lá |

## Roteiro de teste

Serve para Windows e Mac. Anote os tempos com o celular.

1. Guarde uma cópia da instância atual. Instale o pacote novo em uma instância separada.
2. Abra `ajustes/LEIA-ME.txt` e siga a parte da sua máquina.
3. Abra o jogo. Anote o tempo até o menu, na segunda abertura.
4. Entre no servidor. Anote quanto a tela fica presa e se a conexão cai.
5. No JEI, procure uma receita de tábua do Farmer's Delight e uma peça do Every Compat.
6. Olhe carteiras, cofres e máquinas de venda do Lightman's Currency: a aparência deve ser a de sempre.
7. Em uma base com máquinas e um veículo, anote o FPS com F3.
8. Aperte **K** (MakeUp). Anote o FPS e confira se veículo, máquinas e baús continuam visíveis.
9. No Windows, repita com Reimagined e Unbound. No Mac, só com o Reimagined em **Low**.
10. Se algo falhar, guarde `logs/latest.log` e `logs/kubejs/client.log`, e diga em qual passo.

STATUS: PARCIAL, porque as quatro etapas foram feitas, mas falta testar em Windows e Mac reais: FPS, aparência dos shaders e a entrada no servidor da equipe.
