# Fase 12 — guia dos construtores procedurais

> **Atualização da fase 19.** As proibições gerais de máquinas abaixo são históricas.
> Para modelos novos, siga o [contrato atual](../../Project_Ascension_Documentacao/FASE19_CONTRACT.md).
> Use máquinas reais registradas, desenergizadas e vazias, com recuperação seletiva desde a fase 16.
> A vistoria por filtros regrava os NBT selecionados. Para inspecionar arquivos existentes sem alterações,
> use `python3 tools/visualizador/build.py --only <slug> --out dist/p19/view.html`.

Este guia vale para todo código em `tools/structures_p12/`. Ele define o padrão de qualidade,
as ferramentas e as regras técnicas das estruturas naturais (mundo) e dos schematics (jogador).

## Ferramentas

| Arquivo | Função |
|---|---|
| `kit.py` | Estados (`S`, `stair`, `slab`), colocação segura (`put`, `fill`, `walls`, `ring`), `Building` (fachada com relevo, janelas recuadas, pilastras, faixas, cornija, platibanda, telhados, entradas, escada em U), estilos (`MODERN_OFFICE`, `CIVIC_STONE`, `BRICK_TOWNHOUSE`, `HOSPITAL_WHITE`, `INDUSTRIAL_STEEL`, `LAB_CLEAN`, `TIMBER_MEDIEVAL`, `TROPICAL_PARK`, `SPACE_HAB`, `OCEAN_ATLANTEAN`), paisagismo (`tree`, `shrub`, `plant`, `scatter_plants`, `overgrow_ground`, `hedge`, `street_lamp`, `bench`, `planter`), objetos (`car`, `truck`, `crate_stack`, `hvac`, `water_tank`, `tank`, `pipe_run`), passes finais (`weather`, `connect`, `finish`). |
| `interiors.py` | `plan_corridor` (divide um andar em salas ao longo de um corredor, com portas, passagens das entradas e núcleos de escada), `Room` + `furnish` com 24 funções de sala (bedroom, living, kitchen, bathroom, office, classroom, ward, lab, server, control, storage, shop, cafe, workshop, lobby, archive, dorm, locker, clinic, pharmacy, garage, generator, pump, cell), `place_room_loot`, `corridor_dressing`. |
| `common.py` | Listas de biomas verificadas, `place_jigsaw`, `place_safe_loot` e primitivas antigas (ainda válidas). |
| `vistoria.py` | Ciclo rápido: gera só os modelos filtrados, grava NBT e pools, valida IDs e propriedades contra os JARs, testa a caminhada das bordas até cada baú e fotografa no visualizador (Chrome headless). |
| `jigsaw_preview.py` | Montador offline de jigsaw (regras rígidas do 1.21.1) para ver a cidade/distrito inteiro e encontrar encaixes sem peça. |
| `../block_states.py` | Cache `dist/p12/blockstates.json` com IDs e propriedades de 39 mil blocos dos JARs do perfil Core. `python3 tools/block_states.py mcwroofs:gray` lista nomes e propriedades. |

### Ciclo de vistoria

```bash
python3 tools/structures_p12/vistoria.py city_lot_school --views iso iso2 --cut 6 10
python3 tools/structures_p12/vistoria.py abandoned_modern_city --views top iso --zoom 1   # monta o jigsaw
python3 tools/structures_p12/vistoria.py --builder structures_p12.meu_modulo:minha_funcao  # protótipo
```

* Vistas: `iso`, `iso2`, `iso3`, `iso4` (quatro quadrantes), `top`, `low`. `--cut Y` fotografa a planta
  com tudo acima da camada Y removido: use uma camada por andar (pé + 1) para ver mobiliário e circulação.
  `--nowater` esconde água (estruturas submersas). Imagens em `dist/p12/shots/<id>__<vista>.png`;
  abra-as com a ferramenta de leitura de arquivos e **olhe** cada uma.
* `OK` exige: 0 estados inválidos e todos os baús acessíveis a pé desde as bordas.
* Filtros são substrings de ID: use IDs específicos para não regravar arquivos de outra família.
* Não rodar `tools/generate_structures.py` nem `tools/audit_structures.py` durante o trabalho paralelo:
  eles reescrevem o manifesto inteiro. A integração final roda uma vez.

## Padrão de qualidade (obrigatório)

Uma estrutura só está pronta quando, nas fotos, parece obra de um builder experiente:

1. **Volume**: nada de caixa única. Combine corpos de alturas diferentes, alas, recuos nos andares
   altos, torre de escada, marquises, varandas, anexos técnicos, pátios.
2. **Fachada com profundidade**: use o anel de relevo do `Building` (pilastras, peitoris, cornija,
   faixas), janelas recuadas, ritmos diferentes por função (fita contínua em escritório, janelas
   verticais em residencial, vitrines no térreo comercial, aberturas altas em galpão).
3. **Identidade por categoria**: cada família tem paleta, silhueta e detalhes próprios. Variações de
   uma família mudam planta, volume e programa, não só cor.
4. **Interior completo**: todo espaço coberto tem função legível, circulação (corredor, escada real em
   U, não escada de mão como acesso principal), portas, iluminação e mobiliário dos mods de decoração.
   Salas técnicas, manutenção, depósitos, banheiros, copa e áreas de serviço contam a rotina do lugar.
5. **Exterior**: calçadas, pisos (`mcwpaths`), postes, bancos, vegetação, cercas, sinalização
   (placards do Create Deco, quadros, bandeiras), tubulações, passarelas (`createdeco` catwalks,
   `immersiveengineering` andaimes), tanques, cabos, veículos.
6. **Abandono coerente** (estruturas naturais): `weather()` com intensidade adequada ao bioma e à
   história, mais detalhes à mão: desabamentos localizados, móveis tombados, vidros quebrados,
   vegetação entrando por aberturas, raízes, poças, equipamentos largados no meio de uma tarefa.
   Debris só com carpetes/lajes para não bloquear o caminho.
7. **Narrativa ambiental**: cada estrutura conta o que aconteceu sem depender de texto (evacuação
   às pressas, barricada, laboratório lacrado, vazamento, acidente, fuga de animal, inundação).
   Escreva a história em uma docstring curta do construtor e materialize-a em pelo menos três pontos.
8. **Loot temático e distribuído**: baús/barris onde a história justifica (armário da enfermaria,
   cofre da administração, oficina), com tabelas da própria estrutura. Um ponto de interesse
   "difícil" (sala trancada, cofre no subsolo, topo da torre) guarda a melhor recompensa.
9. **Terreno**: chão do modelo na camada `g`; poucos blocos de fundação abaixo (a adaptação
   `beard_thin`/`beard_box` completa o terreno). `start_y = -(g + 1)` com `WORLD_SURFACE_WG` deixa o
   piso rente ao solo. Sem paredes de terra/pedra expostas acima do chão.

### Naturais × schematics

* **Naturais** (`pack/kubejs/data/ascension/structure/`): abandonadas, com loot, vegetação invasiva,
  danos e história. Usam blocos de qualquer mod do perfil Core, exceto máquinas funcionais.
* **Schematics** (`pack/schematics/`): plantas limpas e completas para o jogador imprimir no
  Schematicannon. Sem `LootTable`, sem jigsaw, sem degradação, sem vegetação invasiva. Material
  justo e obtível na era indicada; evitar blocos caros sem motivo. Interiores mobiliados e
  funcionais (camas, bancadas, baús vazios, fornalhas). Veículos têm instruções de montagem em
  `VEHICLE_ASSEMBLY`.

## Regras técnicas

* Determinismo: `rng = random.Random(<semente fixa por modelo>)`. Nunca usar `random` global.
* Termine todo construtor com `finish(c)` (conecta cercas, painéis, grades e muros; peças de jigsaw
  são colocadas com formas conhecidas, então os estados precisam estar explícitos).
* Máquinas: proibido colocar blocos que caem como máquina útil (Mekanism, AE2, Oritech, MI, IE
  multiblocos, máquinas Jurassic Reborn `dna_*`, Ad Astra `oxygen_*`, prensas/misturadores do Create).
  Use cenografia: `factory_blocks:*`, `createdeco:*`, `immersiveengineering:sheetmetal_*`,
  `steel_scaffolding_*`, `create:industrial_iron_block`, `create:fluid_pipe`, eixos/engrenagens em
  pequena quantidade. Blocos proibidos no auditor: spawners, TNT, comandos, structure blocks,
  chunk loaders.
* Loot: chave da tabela em `loot.py` (`p12_*`) ou nova tabela no dicionário `EXTRA_LOOT` do módulo
  da família (mesclado em `__init__.py`; mesma chave substitui). Itens precisam existir nos dumps
  (`dist/p12/live_registries.json`, `dist/p9`, `dist/p10`). Itens de marco (`ascension:*`) só onde a
  era e a dimensão justificam; nada de antimatéria, núcleos de era ou endgame.
* Tampa livre sobre baús (use `kit.loot`), portas protegidas, escadas com 3 de altura livre.
* Jigsaw: bloco `minecraft:jigsaw` com `orientation` `<frente>_up` na borda da peça, frente
  apontando para fora. O filho precisa de um jigsaw com `name` igual ao `target` do pai e frente
  oposta; ele é colocado no bloco à frente do jigsaw do pai. Caixas não podem se sobrepor.
  `final_state` `minecraft:air` (ou o bloco do piso). Profundidade máxima 20, distância ≤ 128.
* Tamanho: estruturas principais podem ter 80–150 blocos de lado (a cidade montada pode passar de
  200); mantenha o total de blocos razoável (alvo < 250 mil não-ar por estrutura completa).
* IDs: manter os IDs `ascension:<estrutura>` existentes e as chaves de spec. Locais de modelos podem
  mudar, mas atualize `elements`/`extra_pools`.
* Não editar `kit.py`, `interiors.py`, `common.py`, `loot.py` ou módulos de outra família no
  trabalho paralelo: crie auxiliares no próprio módulo e relate melhorias desejadas no kit.
