# Performance, Distant Horizons e perfis de hardware

Alvos citados pelo usuário: Macs Apple Silicon M5 16 GB e Legion (i9/RTX 4070 Laptop, 16 GB; hardware real a confirmar), outros desktops possivelmente disponíveis. Não assumir GPU dedicada no Mac nem mesmo desempenho. Priorizar estabilidade e simulação; número de mods não é meta rígida.

## Ponto de partida no Mac de 16 GB

- Use Java 21 ARM64. Comece com **8.704 MiB** de heap máximo, **2.048 MiB** de mínimo se o launcher permitir e `-XX:+UseStringDeduplication`. O limite de heap cobre objetos Java. Texturas, OpenGL, física nativa e outras alocações do processo também ocupam memória. Observe a pressão de memória no Monitor de Atividade durante o jogo. [Memória nativa da JVM](https://docs.oracle.com/en/java/javase/21/vm/native-memory-tracking.html)
- Os pacotes aplicam **6 chunks de renderização**, **5 de simulação**, **60 FPS com VSync** e **dois trabalhadores de construção de malha do Sodium** em instalações novas. Em um perfil existente, ajuste essas opções no jogo. Priorize uma janela de tamanho moderado em uma tela Retina.
- **Core** inclui os mods de desempenho fixados no lock e dispensa os três JARs visuais. Use **Visual** para vista longa com Distant Horizons. Ele começa com **64 chunks de LOD**, **geração distante desativada**, **dois trabalhadores do DH** e shaders desligados. Com a geração distante desligada, o DH desenha LODs a partir dos chunks que o jogo já carregou. A simulação continua limitada aos chunks do Minecraft.
- O log do perfil instalado registrou uma exceção no renderizador de objetos genéricos do DH em OpenGL no Mac. O Visual desativa a renderização de objetos genéricos do próprio DH, que inclui efeitos distantes de nuvens e faróis. O terreno em LOD e os efeitos normais do jogo continuam disponíveis. Evite executar o Chunky, o servidor dedicado ou outra instância do Minecraft durante uma partida local.

## Distant Horizons (requisito visual)
DH 3.5.0-1.21.1 e 3.4.1 são releases encontradas para NeoForge. DH usa LOD de terreno; distância visual não equivale a chunks ativos/simulação. Cliente-only guarda LODs de regiões exploradas; servidor+cliente pode distribuir LODs se geração distante está configurada conforme docs. Testar mapa, cidades, oceanos, avião, submarino, mudança dimensão, save/reload, cache em disco.
SSRD (Separate Sable Render Distance) amplia renderização de sublevels Sable/veículos com DH e Sodium, dependendo de versão. Changelog DH 3.3.2 declara SSRD <=1.8.6 incompatível; SSRD 2.1.1 corrigiu DH 3.4.0 especificamente. Não assumir DH 3.5.0 compatível com qualquer SSRD mais antigo; find tuple real de versões Create/Sable/Aero/Sodium/DH/SSRD. Se necessário usar combinação anterior comprovada; se incompatível, perfil sem SSRD ou sem DH preservando veículos e mapa. Não instalar Voxy/Ecstatic junto sem necessidade.
Iris/shaders opcionais, desligados padrão (problemas de Aeronautics, SSRD em desenvolvimento e DH exige shader específico). Não usar OptiFine. Distant Generation limitado/desligado por padrão, especialmente enquanto servidor gera chunks e entidades; quando usar Chunky, não rodar geração distante concorrente. LOD não deve ser obrigação para quests ou servidor.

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
- testar DH/Sodium/SSRD incrementalmente;
- se falhar, registrar crash e versão, buscar fix compatível documentado (motor alternativo Jolt ainda experimental; não usar como solução automática), usar PC Windows quando disponível ou reduzir stack sem perder save. Não instalar JARs nativos de fonte não confiável; servidor remoto não garante ausência de crash de cliente.

## Performance de mundo
ModernFix/FerriteCore/ImmediatelyFast/Entity Culling/Spark/Sodium e outros só se compatíveis. Evitar mods duplicados de entidades/render. Worldgen balanceado, poucos grandes POIs por área, raridade, spawn e densidade de criaturas, chunks forçados limitados. Pré-geração moderada apenas após confirmar mods e seed e com espaço disponível; não iniciar raio enorme automaticamente.
Realizar smoke test em base normal, grande veículo, cidade, parque e expedição: FPS/frame pacing, memória, TPS/MSPT e lag de geração (Spark), salvar/reabrir, sem regressões evidentes. Alvo servidor 20 TPS/50 ms por tick em carga normal, não promessa. Só medir comparações se necessária para decisão. Documentar resultados reais; preferir fix da causa antes de retirar conteúdo central.
