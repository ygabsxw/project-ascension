# Equipamentos das ruínas

[Inventário por variante](cenarios/inventario.md) · [CSV com IDs e coordenadas](cenarios/equipamentos.csv) · [Antes e depois](#cortes-do-visualizador)

A estufa sul do Complexo de Pesquisa corresponde ao print do Cauê. A planta, os quatro canteiros, os dois cultivos, os canais, as lâmpadas e a passarela coincidem. No NBT de `c135a3a`, o ME Drive ficava em (16,4,60), o Mana Pool em (16,4,48) e o Fossil Cleaner em (5,4,60). São coordenadas locais, antes da rotação. Não foi consultado o mundo hospedado para confirmar o ID do chunk.

## Escopo e critérios

Das 43 famílias históricas, 37 ainda usam a integração. São 151 peças distintas, incluindo 15 que já não recebiam equipamento. As outras seis famílias usam 13 modelos manuais da Fase 19. Os 168 registros de pool apontam para 164 arquivos distintos porque quatro modelos da cidade são reutilizados. Os 13 modelos antigos das bases que saíram dos pools continuam disponíveis para partidas iniciadas com eles. Também ficaram intactos os seis tipos adicionais da Fase 17 e os demais modelos externos à integração.

O gerador anterior usava inclusive células ausentes do modelo como se fossem ar. Das 1.803 colocações, 386 ocupavam essas células, 31 substituíam concreto preto e 1.386 ocupavam ar explícito. O CSV registra a origem de cada posição comparando o NBT publicado ao construtor sem os kits. A coluna de tema é uma classificação de projeto. Uma peça pode combinar com o setor e ainda estar mal colocada. Em áreas sem bancada, a classificação é conservadora e considera o equipamento avulso fora da cena escolhida.

As novas [bancadas](../tools/structures_p12/scenarios.py) ocupam 172 blocos de 42 IDs em 71 peças. A contagem inclui as duas metades dos aparelhos altos. As demais peças preservam sua mobília original. A integração mantém as cercas Genesis. No manifest, a lista de recuperáveis continua incluindo materiais dos mods, além dos equipamentos. Os totais do CSV contam apenas as colocações da integração e separam os exemplos manuais da F19.

- Cada grupo tem posição e direção explícitas. O gerador exige parede opaca de dois blocos, piso contínuo e dois espaços livres à frente. A proximidade de baú, escada, porta, encaixe, cama ou terra cultivada bloqueia a colocação. Uma mudança incompatível na planta interrompe a geração.
- Na estufa ficam os canteiros e os mantimentos originais. A bancada de telemetria fica no andar superior, na sala de rádio. Nas cozinhas, a panela fica sobre o fogão e a tábua sobre o armário quando há espaço para a dupla.
- As peças submersas usam células de água explícitas. As boias têm `waterlogged=true` nos naufrágios. O altar exterior fica nas ruínas do santuário. Equipamentos de genética ficam nos laboratórios Genesis e os ME Drives nas salas de servidores do centro de dados.
- A remoção dos kits liberava três pontos antes indisponíveis para placas e estandartes. [A reserva desses pontos](../tools/structures_p12/identity_p18.py) mantém a sinalização na posição original.

## Recuperação e livro

| Busca | Destino garantido nos templates iniciais |
|---|---|
| Heavy Engineering Block | Oficina laranja do bunker |
| Reinforced Turbine Casing | Duas peças em cada usina nuclear e hidrelétrica |
| Fossil Cleaner | Escavação, parque e núcleo de operações Genesis, mesmo sem a ala opcional |
| DNA Processor | Escavação, núcleo e centros de visitantes Genesis |
| Machine Casing, ME Drive e computador | Centro de dados A, B e C |
| Semaphore e Train Signal | Depósito, metrô e monotrilho Genesis |
| Bell Buoy | Porto, cargueiros, navios de pesquisa e docas do farol |
| Sonar, lastro e hélice | Submarinos. A base abissal tem sonar, lastro e difusor |
| Surface Scanner, controlador de destilação, motor diesel, tanque e refinaria | Três variantes da refinaria |
| Pumpjack Base e Pumpjack Bearing | Plataforma de petróleo |
| Oxygen Loader e peças de aviação | Nave lunar e hangar, respectivamente |
| Launch Pad | Baú `mars_launch` no topo da torre marciana, com a tabela original |

Quatro capítulos tiveram apenas o texto ajustado. Os objetivos, IDs, dependências e recompensas continuam os mesmos. Encontrar um bloco no arquivo não comprova seu drop. Os blocos físicos podem já ter sido retirados por outra pessoa.

## Verificação offline

Rodar a partir da raiz, com Python 3.12 e os índices locais dos registros do pack.

```console
python tools/audit_scenarios.py
python tools/compare_scenarios.py c135a3a
python tools/audit_structures.py
python tools/audit_progression.py
```

O teste inicial falhou na estufa com `jurassicreborn:fossil_cleaner fora da Genesis`. A auditoria de cenários confere as 43 famílias, o tema, os conjuntos por posição, as metades das máquinas, os itens prometidos e a união de recuperáveis no manifest. As propriedades das bancadas também foram comparadas ao registro local do Core, com 56.124 blocos.

A comparação decodifica as paletas antes de comparar coordenadas, estados e dados de bloco. Entre os 183 arquivos ativos ou preservados do manifest, 47 ficaram idênticos em bytes. Nos 136 alterados, 5.764.228 posições ficaram iguais e 1.969 mudaram apenas por instalação ou retirada de equipamentos. Permaneceram iguais os 399 baús, 449 referências de loot, 2.859 blocos de porta e 207 jigsaws. A comparação também cobre dimensões, entidades, pesos, pools, biomas, posição, espaçamento e tabelas de loot. A auditoria geral passou com 49 tipos, 174 templates e 56 schematics. A de progressão passou com 1.336 missões, 121 capítulos e 1.769 referências de itens.

Sem teste no jogo, em servidor, de rotação em mundo, de comportamento após atualizações de bloco ou de desmontagem. As imagens são cortes dos NBT. Nenhum acesso ao servidor pago, perfil ou mundo do jogador.

A comparação com `c135a3a` vale até `6d9d8e9`. Depois disso a usina nuclear mudou de forma no [ajuste de terreno](terreno-usina.md) e o script acusa a diferença.

## Instalação em servidor

1. Com o servidor parado, faça backup do mundo, de `kubejs/data/ascension/structure/` e de `config/ftbquests/quests/chapters/`.
2. Copie os 136 NBT alterados de `pack/kubejs/data/ascension/structure/` para a pasta equivalente na raiz do servidor. Copie de `pack/config/ftbquests/quests/chapters/` os quatro arquivos `atlas_expedicoes.snbt`, `exploracao_biomas_estruturas_guia.snbt`, `projeto_genesis.snbt` e `recuperacao_tecnologica.snbt`. O manifest é inventário do pacote. Não é necessário para o jogo.
3. Reinicie e confira o livro e uma estrutura em terreno novo. Em multiplayer, os modelos e as missões vêm do servidor. Não há atualização obrigatória de mods ou recursos do cliente. Quem joga solo precisa das mesmas substituições na instância local.
4. Chunks já gerados ficam como estão. Peças já iniciadas podem combinar partes antigas e novas. Para reverter, pare o servidor e restaure os arquivos de backup. Reverter arquivos não desfaz blocos que já nasceram.

## Cortes do visualizador

As imagens usam os modelos de `tools/visualizador/build.py` e a projeção de `tools/visualizador/template.html`, sem texturas externas. Cada par mantém o mesmo recorte e a mesma câmera. Os destaques indicam equipamentos, inclusive os que a perspectiva esconde parcialmente.

Os PNG não são versionados. Ficam fora do repositório, em `project-ascension-temporario/imagens`, ao lado das cópias de trabalho: `field_lab`, `abandoned_hospital_a`, `industrial_bunker`, `research_vessel_wreck_a`, `abyssal_research_station` e `glacio_cryo_outpost_f19a` (controle sem alteração).
