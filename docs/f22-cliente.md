# Fase 22 · Cliente e renderização

Os perfis `core`, `visual` e `fallback` ainda compartilham o dedicado. Em cada cliente, a pasta `ajustes/` oferece 12 combinações de hardware e qualidade. Aplique com o jogo fechado e use a prévia para revisar os campos. Os valores são pontos de partida para teste em GPU real.

## Hardware e shaders

| Máquina | Perfil | Chunks reais / LOD | FPS máximo | Mipmap | Threads Sodium / DH | Shader opcional e nível interno |
|---|---|---:|---:|---:|---:|---|
| Apple Silicon M5, 16 GB | Performance | 6 / 48 | 60 | 2 | 2 / 2 | MakeUp · Shadowless Low |
| Apple Silicon M5, 16 GB | Balanced | 8 / 64 | 60 | 2 | 2 / 2 | MakeUp · Shadowless Medium |
| Apple Silicon M5, 16 GB | Quality | 10 / 80 | 60 | 3 | 2 / 2 | Reimagined · Low |
| GTX 1650 Super, 4 GB VRAM, 16 GB | Performance | 6 / 48 | 60 | 2 | 2 / 2 | MakeUp · Shadowless Low |
| GTX 1650 Super, 4 GB VRAM, 16 GB | Balanced | 8 / 64 | 60 | 3 | 2 / 2 | MakeUp · Low |
| GTX 1650 Super, 4 GB VRAM, 16 GB | Quality | 10 / 64 | 60 | 4 | 2 / 2 | Reimagined · Low |
| Legion i9-13900HX e RTX 4070 Laptop, 16 GB | Performance | 8 / 64 | 60 | 3 | 3 / 2 | MakeUp · Shadowless Low |
| Legion i9-13900HX e RTX 4070 Laptop, 16 GB | Balanced | 10 / 80 | 90 | 4 | 3 / 2 | Reimagined · Medium |
| Legion i9-13900HX e RTX 4070 Laptop, 16 GB | Quality | 12 / 96 | 90 | 4 | 4 / 2 | Unbound · Medium |
| RTX 5060, 8 GB VRAM, 32 GB | Performance | 8 / 64 | 60 | 3 | 3 / 2 | MakeUp · Shadowless Low |
| RTX 5060, 8 GB VRAM, 32 GB | Balanced | 12 / 96 | 120 | 4 | 4 / 2 | Reimagined · Medium |
| RTX 5060, 8 GB VRAM, 32 GB | Quality | 14 / 112 | 120 | 4 | 4 / 3 | Unbound · High |

O limite de FPS configura o teto. A frequência do monitor, VSync, a carga da cena e o driver continuam determinando os FPS reais. Performance usa partículas reduzidas, alcance de entidades de 85%, mistura de biomas 3×3 e LOD de até quatro blocos por amostra horizontal. Balanced e Quality usam partículas normais, alcance de 100%, mistura 5×5 e LOD de até dois blocos. Geração distante e objetos genéricos do DH ficam desligados em todos os presets para evitar concorrência de geração e a exceção de OpenGL observada no Mac. A distância de simulação local e a do dedicado continuam com seus próprios valores.

## Aplicação e reversão

Com o jogo fechado, na pasta da instância que contém `mods/`, rode o comando para ver a prévia. Adicione `--aplicar` para salvar. Python 3.11 ou superior.

```sh
python3 ajustes/aplicar_perfil.py . mac-apple-silicon performance
```

```powershell
py -3 ajustes/aplicar_perfil.py . windows-rtx4070-laptop balanced
```

O script opera em campos específicos de `options.txt` e das configurações dos mods. Cada alteração salva uma cópia dos arquivos originais em `backup-ajustes-*` na instância. Restaure esses arquivos com o jogo fechado para voltar aos valores anteriores. Se você já alterou outras preferências depois da aplicação, restaure só as chaves indicadas pela prévia.

Comece com shaders desligados. Se quiser selecionar o ZIP recomendado para o próximo teste, adicione `--preparar-shader` com `--aplicar` no `core` ou `visual`. O ajuste deixa Iris desligado e mantém as opções personalizadas do shader. Para testar, ligue no jogo e escolha o nível interno da tabela no menu do shader. No Mac Retina, mantenha uma janela moderada e anote a resolução do framebuffer ao comparar configurações.

## Sobreposição confirmada

A análise dos JARs fixados de Particular 1.6.3 e Falling Leaves 2.6.0 confirmou duas rotinas de partículas para folhas no cliente. O config novo deixa `general.enabledEffects.fallingLeaves = false` no Particular. O Falling Leaves continua ativo e os efeitos de água, neve, poeira e veículos do Particular permanecem disponíveis. Em instâncias existentes, a ferramenta aplica esse campo quando os dois JARs fixados e a configuração correspondente estão presentes. O ganho de frames ainda precisa ser medido. [Particular 1.6.3 para NeoForge 1.21.1](https://modrinth.com/mod/particular-reforged/version/uxteaTuj)

## Revisão da pilha de renderização

| Mod fixado | Trabalho que reduz | Decisão nesta fase |
|---|---|---|
| Sodium 0.8.15 | Construção de malhas de chunks e descarte de geometria | Ajustar o número de trabalhadores para dividir a CPU com DH e Flywheel. |
| Entity Culling 1.12.3 | Busca assíncrona de entidades e block entities ocultas por cenário | Manter a política atual. Investigar exceções de visibilidade antes de aumentar o descarte. |
| ImmediatelyFast 1.6.16 | Lotes de partículas, entidades, HUD, texto e envio de buffers à GPU | Manter os ajustes estáveis. No config gerado em 0.9.0 os lotes e uploads rápidos já estavam ativos e as opções de compatibilidade preservadas. |
| Dynamic FPS 3.11.4 | Renderização com a janela fora de foco, inatividade ou bateria | Manter. Os testes devem usar a janela em foco e, no notebook, a mesma condição de energia. |
| Flywheel e Iris Flywheel Compat 2.4.0 | Instâncias de blocos de máquinas e contraptions, com integração Iris | Manter o backend automático. Em um log histórico do M5, o Iris Flywheel Compat caiu para o backend Flywheel `instancing`. |
| Distant Horizons 3.5.0 | Geometria LOD para terreno fora da distância real | Manter opcional no Visual, com limites de alcance e threads por hardware. |

As áreas se cruzam em entidades, mas Entity Culling decide **o que desenhar** e ImmediatelyFast agrupa **os desenhos que chegam ao renderizador**. Não houve evidência que justificasse trocar um pelo outro. Se peças somem mesmo sem shaders, compare em instância descartável com o descarte de entidades ou block entities alterado, um recurso por vez. O log histórico do Mac também registrou avisos de shaders do Veil sem impedir o menu. Use reprodução em jogo para separar esses avisos de um defeito que afete veículos. [Entity Culling](https://modrinth.com/mod/entityculling) · [ImmediatelyFast](https://modrinth.com/mod/immediatelyfast) · [Dynamic FPS](https://modrinth.com/mod/dynamic-fps)

## Sequência curta de medição

1. Compare em cópias da mesma instância, com a mesma resolução, Java nativo e o mesmo mundo. Fixe shaders desligados e escolha `core` para a primeira comparação. Separe a primeira abertura da segunda, com o cache já criado.
2. Meça em cada configuração uma passagem de 60 segundos pela mesma rota, depois que o JEI concluir. Use o gráfico de frame times do Minecraft para observar picos. Quando houver captura de frame times disponível, registre média e 1% lows com o mesmo método em todas as passagens. No macOS, anote a pressão de memória e swap. No Windows, anote a VRAM dedicada e a memória do sistema.
3. Repita em base Create/AE2 ativa, floresta com fauna e percurso com cidade, oceano e veículo. Compare `visual` na mesma rota e com o mesmo cache LOD de partida. Troque de dimensão e retorne. Observe também um cenário na Lua ou órbita em um mundo descartável.
4. Com Iris, ligue um shader por vez e confirme asas, balões, vidro, água, blocos móveis, máquinas, mobs e partículas de veículos. Se houver ausência ou água piscando, repita no mesmo ponto com Iris desligado e, se persistir, no `fallback`. Preserve a construção e guarde `logs/latest.log`.
5. Em base com dois jogadores, registre também MSPT do dedicado para distinguir um pico de simulação de uma queda de frames. Compare primeiro Performance e Balanced. Use Quality depois de confirmar folga na cena pesada.

O guia anterior documenta inicialização dos três shaders em OpenGL por software. Essa evidência cobre compilação naquele ambiente. Os ZIPs fixados em lock foram conferidos pelos hashes e contêm os níveis indicados para cada shader. Compatibilidade visual, ganhos de FPS e estabilidade no hardware da tabela permanecem pendentes. [Guia dos shaders](shaders.md) · [Medições anteriores](otimizacao-resultado.md)

O Iris Flywheel Compat existente cobre o backend Flywheel. As peças do Aeronautics que passam por Veil continuam com risco de shader, conforme o projeto. O Iris Veil Compat é um candidato isolado para reproduções desse problema. Ele injeta código no pipeline do Iris e requer teste com as versões fixadas e os três shaders antes de entrar no pacote. O SSRD continua ausente devido à cintilação da água já observada. [Create Aeronautics](https://modrinth.com/mod/create-aeronautics) · [Iris Veil Compat](https://modrinth.com/project/iris-veil-compat)
