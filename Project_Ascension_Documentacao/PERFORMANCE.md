# Performance, Distant Horizons e perfis de hardware

Alvos citados pelo usuário: Macs Apple Silicon M5 16 GB e Legion (i9/RTX 4070 Laptop, 16 GB; hardware real a confirmar), outros desktops possivelmente disponíveis. Não assumir GPU dedicada no Mac nem mesmo desempenho. Priorizar estabilidade e simulação; número de mods não é meta rígida.

## Ajustes por máquina

O pacote cliente leva a pasta `ajustes/` na raiz da instância, com um `LEIA-ME.txt` e duas opções prontas: `windows-placa-dedicada` e `mac-apple-silicon`. Nada é aplicado sozinho. Em instalação nova, copie os arquivos antes de abrir o jogo. Quem já joga muda os valores no menu, porque trocar o `options.txt` apaga teclas e volume.

| Ajuste | Padrão do pack | Windows com placa dedicada | Mac Apple Silicon |
|---|---|---|---|
| Distância de renderização | 6 | 10 | 6 |
| Distância de simulação | 5 | 5 | 5 |
| FPS máximo, com VSync | 60 | 120 | 60 |
| Partículas | padrão do jogo | todas | reduzidas |
| Mipmap | padrão do jogo (4) | 4 | 2 |
| Sombras de entidades | ligadas | ligadas | desligadas |
| Distância de entidades | 100% | 100% | 75% |
| Trabalhadores do Sodium | 2 | 4 | 2 |
| Memória máxima | 8.704 MiB | 8.704 MiB (16 GB) ou 10.240 MiB (32 GB) | 8.704 MiB |

- **Estimativa, não medição:** os valores de vídeo saem do tamanho das texturas e do que cada opção desenha. Ninguém mediu FPS com eles.
- **Ajuste de memória em teste** com `-XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30`. Com limite de 9.216 MiB, o G1 comprometeu de 6.112 a 7.408 MiB no mundo para ~4,6 GiB vivos. A soma de RSS e swap caiu cerca de 2,3 GiB em média nas duas rodadas. O RSS isolado aumentou no mundo e caiu no menu. As pausas de GC no carregamento somaram em média 2,1 s a mais no teste de menu. Mantenha a memória mínima baixa e valide sem paginação antes de adotar. Números em [ram-resultado.md](../docs/ram-resultado.md).
- **Argumentos do Java:** `-XX:+UseStringDeduplication -XX:ReservedCodeCacheSize=400M`. Com 400 MB, as coletas forçadas pelo cache de código caíram de 3 para 0 em uma rodada de cada. O tempo total não mudou de forma visível.
- **Memória:** o mundo local usou ~5,5 GB de heap vivo. Abaixo de 7 GB, as pausas crescem. Acima do necessário, o processo cresce junto e, no Mac, disputa memória com o vídeo.
- **Mac:** com mipmap 2, o atlas de blocos usa menos memória. Todos os ajustes cabem no OpenGL 4.1.

## Cópia das pinturas na RAM

`kubejs/client_scripts/03_ascension_pinturas.js` fecha, depois do envio para a placa, os pixels das 394 pinturas paradas. São 221 MiB a menos (182 MiB vistos no processo, numa medida dentro da mesma rodada). Recarga de recursos e troca de mipmap releem do disco e fecham de novo. Se falhar, o log do KubeJS mostra `Atalho ignorado (pinturas)` e o jogo segue como antes. Os atlas de blocos ficam como estão.

## Atalhos de desempenho no cliente

`kubejs/client_scripts/02_ascension_desempenho.js` contorna três mods que refaziam contas na abertura e no JEI. Não muda item, receita, tag nem rede, e não vai para o servidor. Se um mod mudar por dentro, o script avisa no log do KubeJS e o jogo segue pelo caminho lento. Ao atualizar Lightman's Currency, Farmer's Delight ou Every Compat, procure `Atalho ignorado` em `logs/kubejs/client.log`. Números em [otimizacao-resultado.md](../docs/otimizacao-resultado.md).

## Ponto de partida no Mac de 16 GB

- Use Java 21 ARM64. Comece com **8.704 MiB** de heap máximo, **2.048 MiB** de mínimo se o launcher permitir e `-XX:+UseStringDeduplication`. O limite de heap cobre objetos Java. Texturas, OpenGL, física nativa e outras alocações do processo também ocupam memória. Observe a pressão de memória no Monitor de Atividade durante o jogo. [Memória nativa da JVM](https://docs.oracle.com/en/java/javase/21/vm/native-memory-tracking.html)
- Os pacotes aplicam **6 chunks de renderização**, **5 de simulação**, **60 FPS com VSync** e **dois trabalhadores de construção de malha do Sodium** em instalações novas. Em um perfil existente, ajuste essas opções no jogo. Priorize uma janela de tamanho moderado em uma tela Retina.
- **Core** inclui os mods de desempenho fixados no lock e dispensa o Distant Horizons. Use **Visual** para vista longa com Distant Horizons. Ele começa com **64 chunks de LOD**, **geração distante desativada**, **dois trabalhadores do DH** e shaders desligados. Com a geração distante desligada, o DH desenha LODs a partir dos chunks que o jogo já carregou. A simulação continua limitada aos chunks do Minecraft.
- O log do perfil instalado registrou uma exceção no renderizador de objetos genéricos do DH em OpenGL no Mac. O Visual desativa a renderização de objetos genéricos do próprio DH, que inclui efeitos distantes de nuvens e faróis. O terreno em LOD e os efeitos normais do jogo continuam disponíveis. Evite executar o Chunky, o servidor dedicado ou outra instância do Minecraft durante uma partida local.

## Distant Horizons (requisito visual)
DH 3.5.0-1.21.1 e 3.4.1 são releases encontradas para NeoForge. DH usa LOD de terreno; distância visual não equivale a chunks ativos/simulação. Cliente-only guarda LODs de regiões exploradas; servidor+cliente pode distribuir LODs se geração distante está configurada conforme docs. Testar mapa, cidades, oceanos, avião, submarino, mudança dimensão, save/reload, cache em disco.
O SSRD (Separate Sable Render Distance) saiu do pacote em 31/12/2026, em todos os perfis: ele fazia a água piscar. Veículos Sable passam a usar a distância de renderização normal. Não instalar Voxy/Ecstatic junto sem necessidade.
Iris e três shaders vêm em `core` e `visual`, desligados por padrão (problemas de Aeronautics e DH exige shader específico). Níveis e limites no [guia dos shaders](../docs/shaders.md). Não usar OptiFine. Distant Generation limitado/desligado por padrão, especialmente enquanto servidor gera chunks e entidades; quando usar Chunky, não rodar geração distante concorrente. LOD não deve ser obrigação para quests ou servidor.

## Perfis iniciais (estimativa, ajustar em máquina real)
| Perfil | RAM cliente | Distância real | Simulação | DH LOD | Notas |
|---|---|---|---|---|---|
| Mac 16GB / Legion 16GB | iniciar em 8.704 MiB | 6 chunks | 5 | 64 no Visual | sem shaders, dois trabalhadores de malha |
| PC 32GB | 8–12 GB | 10–14 | 6–8 | 96–192 | aumentar um parâmetro por vez |
| Fallback | 6–8 GB | 6–8 | 4–5 | desligado | Aeronautics sem DH se necessário |
| Servidor dedicado 1–2 | iniciar 6–10 GB | 8–10 | 5–6 | opcional, contar cache/CPU | preferir máquina separada |

Esses valores são propostas de configuração, não exigência ou benchmark garantido. Reservar RAM para OS, GPU unificada, JVM nativa e aplicativos. Java 21 nativo compatível arquitetura; não impor JVM flags exóticas. Consultar logs GC se necessário. Evitar alocar RAM toda. Testar SSD e espaço LOD; cap de distância pragmático, limpar cache somente com backup/instrução quando necessário. Separar servidor/cliente e não deixar render/force-load ilimitado.

## Apple Silicon: risco prioritário
Há relatos de falha nativa Rapier/Sable ao carregar mundo em Macs M1/M2/M4 com builds anteriores. Não comprova bug no M5, nem que versão atual corrija. Antes de gerar todo conteúdo dependente:
- instância mínima Java 21 arm64 + NeoForge + Create + Sable + Aero, carregar mundo, montar veículo, movimentar, salvar/reabrir;
- testar DH/Sodium incrementalmente;
- se falhar, registrar crash e versão, buscar fix compatível documentado (motor alternativo Jolt ainda experimental; não usar como solução automática), usar PC Windows quando disponível ou reduzir stack sem perder save. Não instalar JARs nativos de fonte não confiável; servidor remoto não garante ausência de crash de cliente.

## Performance de mundo
ModernFix/FerriteCore/ImmediatelyFast/Entity Culling/Spark/Sodium e outros só se compatíveis. Evitar mods duplicados de entidades/render. Worldgen balanceado, poucos grandes POIs por área, raridade, spawn e densidade de criaturas, chunks forçados limitados. Pré-geração moderada apenas após confirmar mods e seed e com espaço disponível; não iniciar raio enorme automaticamente.
Realizar smoke test em base normal, grande veículo, cidade, parque e expedição: FPS/frame pacing, memória, TPS/MSPT e lag de geração (Spark), salvar/reabrir, sem regressões evidentes. Alvo servidor 20 TPS/50 ms por tick em carga normal, não promessa. Só medir comparações se necessária para decisão. Documentar resultados reais; preferir fix da causa antes de retirar conteúdo central.
