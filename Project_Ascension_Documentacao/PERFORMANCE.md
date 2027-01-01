# Performance, Distant Horizons e perfis de hardware

Alvos citados pelo usuário: Macs Apple Silicon M5 16 GB e Legion (i9/RTX 4070 Laptop, 16 GB; hardware real a confirmar), outros desktops possivelmente disponíveis. Não assumir GPU dedicada no Mac nem mesmo desempenho. Priorizar estabilidade e simulação; número de mods não é meta rígida.

## Ajustes por máquina

A pasta `ajustes/` do cliente contém a ferramenta de prévia e aplicação dos perfis Performance, Balanced e Quality. Ela preserva teclas, volume, VSync, distância de simulação e saves. Siga o `LEIA-ME.txt` da instância para aplicar com o jogo fechado. Os valores, a matriz de hardware e a sequência de teste estão no [guia de cliente da Fase 22](../docs/f22-cliente.md).

## Atalhos de desempenho no cliente

`kubejs/client_scripts/02_ascension_desempenho.js` contorna três mods que refaziam contas na abertura e no JEI. Não muda item, receita, tag nem rede, e não vai para o servidor. Se um mod mudar por dentro, o script avisa no log do KubeJS e o jogo segue pelo caminho lento. Ao atualizar Lightman's Currency, Farmer's Delight ou Every Compat, procure `Atalho ignorado` em `logs/kubejs/client.log`. Números em [otimizacao-resultado.md](../docs/otimizacao-resultado.md).

## Ponto de partida no Mac de 16 GB

A otimização anterior observou que `-XX:ReservedCodeCacheSize=400M` evitou três coletas forçadas ligadas ao cache de código em uma rodada comparativa, sem diferença visível no tempo total. O heap vivo observado no mundo de teste ficou perto de 5,5 GB. Esses números descrevem o ambiente anterior. [Medições da otimização](../docs/otimizacao-resultado.md)

- Use Java 21 ARM64. Comece com **8.704 MiB** de heap máximo, **2.048 MiB** de mínimo se o launcher permitir e `-XX:+UseStringDeduplication`. O limite de heap cobre objetos Java. Texturas, OpenGL, física nativa e outras alocações do processo também ocupam memória. Observe a pressão de memória no Monitor de Atividade durante o jogo. [Memória nativa da JVM](https://docs.oracle.com/en/java/javase/21/vm/native-memory-tracking.html)
- Os pacotes aplicam **6 chunks de renderização**, **5 de simulação**, **60 FPS com VSync** e **dois trabalhadores de construção de malha do Sodium** em instalações novas. Em uma instalação existente, aplique o perfil optativo da sua máquina ou ajuste as opções no jogo. Priorize uma janela de tamanho moderado em uma tela Retina.
- **Core** inclui os mods de desempenho fixados no lock e dispensa o Distant Horizons. Use **Visual** para vista longa com Distant Horizons. Ele começa com **64 chunks de LOD**, **geração distante desativada**, **dois trabalhadores do DH** e shaders desligados. Com a geração distante desligada, o DH desenha LODs a partir dos chunks que o jogo já carregou. A simulação continua limitada aos chunks do Minecraft.
- O log do perfil instalado registrou uma exceção no renderizador de objetos genéricos do DH em OpenGL no Mac. O Visual desativa a renderização de objetos genéricos do próprio DH, que inclui efeitos distantes de nuvens e faróis. O terreno em LOD e os efeitos normais do jogo continuam disponíveis. Evite executar o Chunky, o servidor dedicado ou outra instância do Minecraft durante uma partida local.

## Distant Horizons (requisito visual)
DH 3.5.0-1.21.1 e 3.4.1 são releases encontradas para NeoForge. DH usa LOD de terreno; distância visual não equivale a chunks ativos/simulação. Cliente-only guarda LODs de regiões exploradas; servidor+cliente pode distribuir LODs se geração distante está configurada conforme docs. Testar mapa, cidades, oceanos, avião, submarino, mudança dimensão, save/reload, cache em disco.
O SSRD (Separate Sable Render Distance) saiu do pacote em 31/12/2026, em todos os perfis: ele fazia a água piscar. Veículos Sable passam a usar a distância de renderização normal. Não instalar Voxy/Ecstatic junto sem necessidade.
Iris e três shaders vêm em `core` e `visual`, desligados por padrão (problemas de Aeronautics e DH exige shader específico). Níveis e limites no [guia dos shaders](../docs/shaders.md). Não usar OptiFine. Distant Generation limitado/desligado por padrão, especialmente enquanto servidor gera chunks e entidades; quando usar Chunky, não rodar geração distante concorrente. LOD não deve ser obrigação para quests ou servidor.

## Apple Silicon: risco prioritário
Há relatos de falha nativa Rapier/Sable ao carregar mundo em Macs M1/M2/M4 com builds anteriores. Não comprova bug no M5, nem que versão atual corrija. Antes de gerar todo conteúdo dependente:
- instância mínima Java 21 arm64 + NeoForge + Create + Sable + Aero, carregar mundo, montar veículo, movimentar, salvar/reabrir;
- testar DH/Sodium incrementalmente;
- se falhar, registrar crash e versão, buscar fix compatível documentado (motor alternativo Jolt ainda experimental; não usar como solução automática), usar PC Windows quando disponível ou reduzir stack sem perder save. Não instalar JARs nativos de fonte não confiável; servidor remoto não garante ausência de crash de cliente.

## Performance de mundo
ModernFix/FerriteCore/ImmediatelyFast/Entity Culling/Spark/Sodium e outros só se compatíveis. Evitar mods duplicados de entidades/render. Worldgen balanceado, poucos grandes POIs por área, raridade, spawn e densidade de criaturas, chunks forçados limitados. Pré-geração moderada apenas após confirmar mods e seed e com espaço disponível; não iniciar raio enorme automaticamente.
Realizar smoke test em base normal, grande veículo, cidade, parque e expedição: FPS/frame pacing, memória, TPS/MSPT e lag de geração (Spark), salvar/reabrir, sem regressões evidentes. Alvo servidor 20 TPS/50 ms por tick em carga normal, não promessa. Só medir comparações se necessária para decisão. Documentar resultados reais; preferir fix da causa antes de retirar conteúdo central.
