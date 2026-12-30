# Contrato F19 v1 · base 0b51650

Compatível com Minecraft Java 1.21.1, NeoForge 21.1.269 e Java 21. Fase 18 em desenvolvimento. Compartilhar este arquivo antes da produção. Alterações de interface exigem acordo nos dois diários.

## Fronteira dos arquivos

- Claude mantém geradores em `tools/structures_p19/`, metadados em `pack/structures/f19/<slug>.json`, arquivos de conteúdo abaixo e PROGRESS_F19_CLAUDE.md. Usar slug `p19_[a-z0-9_]+`. Prefixo `p19_link_` reservado ao Codex.
- Sob `pack/kubejs/data/ascension/`, Claude entrega `structure/<slug>.nbt`, `worldgen/template_pool/<slug>.json` e `loot_table/chests/<slug>.json`. Uma peça por ID. Uma ficha por peça, raiz ou planta. Schematics em `pack/schematics/ascension_<slug>.nbt`. Originais CC0-1.0 como o manifesto legado. Não versionar JARs, caches ou texturas extraídas.
- Codex mantém ferramentas comuns, índices, distribuição, vias, `worldgen/structure`, `worldgen/structure_set`, `tags/worldgen/biome/has_structure` e PROGRESS_F19_GPT.md. Nenhum dos dois deve regenerar manifest.json legado, alterar lock, quests, receitas, pesquisas, organizações ou petróleo durante a produção paralela. Novos vínculos ficam nos diários. Não executar merge.

## Ficha JSON UTF-8

Exemplo de interface, com IDs de projeto ilustrativos. Campos obrigatórios mesmo para listas vazias, exceto floors e placement. Dimensões XYZ, mods, materiais por estado base e tabelas de loot são derivados do NBT. Nome completo no catálogo natural é ascension:<slug>. Planta usa ascension_<slug>.

```json
{
  "id":"p19_oficina", "kind":"natural", "title":"Oficina de manutenção",
  "category":"ferrovia", "function":"Reparo de vagões", "organization":"Ascension Industries",
  "era":3, "dimension":"minecraft:overworld", "biomes":["minecraft:plains"],
  "equipment":["create:shaft"], "decoration":["create:industrial_iron_block"],
  "recoverable":["create:shaft"], "recovery":"Usar chave do Create e conferir reinstalação.",
  "manual":["Ligar transmissão após o reparo."], "compatibility":"Core · sem alimentação",
  "validation":"pendente", "floors":[["Oficina",0,6,4]],
  "placement":{"ground":2,"mode":"land","spacing":64,"depth":2,"radius":80}
}
```

- kind = natural, piece ou schematic. Apenas natural tem placement e exige pool inicial homônimo (mesmo sem filhos). piece não gera sozinha. Para schematic, biomes pode ser vazio, recoverable é vazio e manual descreve insumos, orientação, energia, partida e limitações. Organização pode ser vazia. validation = pendente, visual, colocado ou operado. Registrar evidência antes de promover. floors traz nome, base, topo e corte inicial inclusivos.
- mode = land (solo), coast (nível da água), seabed (fundo), orbit ou fixed (nos dois, ground é Y absoluto). fixed serve ao Nether, que não tem superfície útil para o gerador. coast e seabed ignoram o alagamento do terreno, então o interior nasce seco. Com ground ≥ 10 (subsolo ou palafita) o registro não faz aterro. Nos três primeiros, ground é índice do piso, Y relativo = −ground−1. Usar biomas registrados específicos da dimensão. Tags de bioma não restringem dimensões que reutilizam o mesmo bioma. Órbita somente ad_astra:orbit, sem generalizar para ad_astranautics:space. Espaçamento em chunks, mínimo 32, 48 para grandes e 72 para raros ou avançados. Salt estável derivado pelo registro. Evitar distribuição independente de cada lote. O espaçamento da ficha é o nominal: `tools/f19/spacing.py` afasta umas das outras e grava o final em `pack/structures/spacing.json`, que pode ficar abaixo desses mínimos para manter a quantidade por área. Depois de criar ou mudar uma construção, rode `tools/f19/catalog.py --write`.
- Template gzip DataVersion 3955 via nbt_lib.StructureCanvas, sem entidades, NBT de bloco apenas jigsaw ou baú/barril com id e LootTable ascension:chests/p19_*. Nada de Items, energia, fluidos, programas, UUID, comandos, spawners, loaders, criativos, inventário, aceleradores ou blocos de fim de jogo. Loot vanilla de baú, entradas minecraft:item simples, sem marcos, cópias de NBT ou máquinas avançadas. Verificar Lootr, ferramenta, queda, EMC e recolocação no jogo. Não declarar toda uma namespace recuperável.
- Projetos Create usam o mesmo formato sem jigsaw, loot ou NBT de bloco. Fornecer materiais à custa do jogador. Para multipartes sem suporte usar marcador de cor e indicar coordenada, ID real, quantidade, orientação e custo em manual. Verificar Schematicannon, componentes e operação separadamente.
- Pool como field_lab.json, single_pool_element, rigid, processors e fallback minecraft:empty. Conectores horizontais via structures_p12.common.place_jigsaw, borda externa, orientation north_up/south_up/east_up/west_up, joint aligned, final_state minecraft:air, frente oposta e name do filho igual ao target do pai. Entrada terminal com pool minecraft:empty. Para lote regional, entrada central na borda norte em Y=ground+1, name ascension:p19_link_gate, largura livre 3, máximo 25×32×29 XYZ, sem filhos. Propor associação de lote no diário.
- Limites por composição de referência de fase 19, até 250 mil blocos não ar, 64 peças, raio 116 com adaptação, profundidade 12. Orçamento inicial de 64 equipamentos declarados por peça e 16 recipientes de loot. Medir entidades de bloco reais no dedicado, inclusive decoração. Sem tick global ou geração remota. Rever exceções em conjunto.
- Integração pelo humano após entrega dos arquivos. Rodar `python3 tools/f19/catalog.py`, `python3 tools/visualizador/build.py` e auditorias legadas. O catálogo lê as fichas independentes. Opção --write registra worldgen após validação. Usar servidor descartável com tests/phase19/registry.js para gerar kubejs/f19_registry.json e copiar para dist/p19/registry.json. Repetir após mudança de lock. Validar chunks novos, reabertura, cliente, duas equipes, loot, montagem e TPS antes de consolidar. Sem retrogen.

## Ferramentas entregues e reprodução do catálogo

O extrator de teste agora também exporta f19_states.json e f19_items.json. Copiar os três JSONs de kubejs para dist/p19/ como registry.json, states.json e items.json, sem o prefixo f19_. Pode-se usar o arquivo local de transferência de registros em vez de iniciar outro servidor da mesma base. Não instalar o extrator no pacote de jogo. No cliente Core já preparado, rodar `python3 tools/block_states.py` e depois `python3 tools/f19/catalog.py --inventory`. O primeiro lê modelos locais, o segundo cruza os dados com o servidor. Só o servidor confirma ID e propriedades. Em outra máquina, usar os JSONs da mesma versão ou gerar de novo. A ferramenta aceita apenas NBT do contrato e tabelas simples com 1–4 pools, 1–5 rolls inteiros por pool, entradas name/type e weight opcional.

- `python3 tools/f19/find.py jurassicreborn --role genética --limit 12` pesquisa o catálogo. A função é uma sugestão pelo nome. Item associado não garante drop ou receita.
- Com tools no PYTHONPATH, importar `f19.kit.module`, `service_bay` e `station`. Exemplo de uso em piso liberado, com states carregado de dist/p19/states.json, `station(c, (16,4,11), 'samples', states, 2)`. Retorna IDs para equipment, reserva frente e fundo durante a colocação e rejeita colisão. Opções samples, genetics, kitchen, workshop, control, life_support e marine. O lote de triagem usa samples. Revisar custo e disponibilidade de cada bloco antes de autorizar recuperação. Cabos, programação, montagem e alimentação ficam com o jogador.
- `python3 tools/visualizador/build.py --only p19_link --seed 2 --out dist/p19/view.html` mostra as peças e uma montagem. O parâmetro escolhe uma composição plausível. Não reproduz o gerador aleatório do jogo. Para conferir uma planta isolada, filtrar seu slug.
- `python3 tests/phase19/check.py` verifica distribuição, paletas, composições, trilhos, acesso aproximado ao loot, kits e rotações. Em produção paralela use só --only no visualizador. A opção --write do catálogo pertence ao integrador.

## Entrega à outra branch

O arquivo local dist/p19/kit-claude.zip contém esta referência, os registros do Core, o índice de busca, kit.py, find.py e o extrator de teste. Não inclui JARs, imagens, mundos nem fontes compartilhadas alteradas. Abrir primeiro em pasta separada e copiar apenas arquivos novos. Com a base 0b51650, o kit usa os auxiliares existentes para rotação horizontal comum. A rotação adicional de trilhos, o compilador global e a prévia completa ficam na branch do Codex até integração humana. Não enviar o ZIP como modpack. Os registros são da fase 17 e devem ser atualizados quando o lock mudar.
