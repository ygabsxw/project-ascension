# Ascension Core 0.20.2-dev

O projeto conserva Minecraft 1.21.1, NeoForge 21.1.269 e bytecode Java 21. O instalador NeoForge fornece as classes com nomes de desenvolvimento. O Gradle usa essas bibliotecas, os JARs de integração do próprio perfil e Python 3.11+ para gerar dados, sem alterar o build do pacote. A autoria da implementação e das texturas procedurais é do Project Ascension. A licença do módulo permanece reservada ao projeto. O ZIP contém somente conteúdo próprio.

## Fluxo técnico

* Core registra blocos, itens e aba em ascensioncore. O catálogo é gerado por generate/main.py e gear.py. Os nomes, texturas, modelos, loot e receitas saem junto com o JAR. O registro de minerais e o filtro de dimensão ficam no JAR, os pontos de geração no overlay. FTB, Chapters e a qualificação por equipe pertencem ao overlay.
* processes.py alimenta a lista fixa Batch no cliente e no servidor. Este catálogo não muda em um /reload. Distribua o mesmo JAR nos dois lados. Uma receita com item ausente é descartada pelo controlador e pelo plugin JEI. O perfil de referência é o pack completo. Os marcos de KubeJS são necessários para a cadeia survival.
* O bloco Controller guarda a orientação e o estado aceso. Assembly valida as posições relativas dos módulos apenas na área carregada. Processor mantém o inventário e o acumulador no servidor, resolve a receita quando as entradas mudam e só consome os insumos ao terminar um lote com espaço na saída. Confira [INDUSTRY.md](INDUSTRY.md) para portas, custos, diagramas e migração. A montagem usa apenas blocos do jogador e capacidades NeoForge.
* IndustrialMenu transporta os estados pelos slots e propriedades do contêiner. A energia usa duas partes de 16 bits. IndustrialScreen registra a interface exclusivamente no cliente. O JEI usa a mesma lista Batch que o servidor. Não há fluido industrial, pacotes de alteração de receita ou renderer animado por bloco.
* As matrizes em [MATERIALS.md](MATERIALS.md) saem de dados cadastrados no build. Compare o JAR inicial e o revisado com `python3 phase20-integration/tools/gallery.py caminho/antes.jar caminho/depois.jar`. Os arquivos saem em `dist/f20/v2/sheets`. As folhas de UV mostram o atlas plano. As fotografias vêm do cliente real com a sonda isolada descrita em [FASE20_INTEGRATION.md](FASE20_INTEGRATION.md).

## Direção dos equipamentos V2

A leitura começa pelo contorno a distância e termina nas juntas a um bloco do jogador. Usar a grade de 16 px por bloco, grafite nas superfícies de contato, luz de cima à esquerda, aresta fria no metal e um único ponto de maior contraste por mecanismo. Manter folgas no pescoço, na dobra do cotovelo e no interior das pernas. O volume acompanha os pivôs originais. Acessórios, rochas e paletas permanecem como referência de cor. Nenhum efeito depende de shader.

| Linha | Forma dominante, função e acabamento |
|---|---|
| Ascêndio | Exoesqueleto de mina com pala de trabalho, trilhos externos, pistões e apoios de carga turquesa. |
| Abissal | Escafandro compacto, vigia octogonal, cilindros com cintas, nadadeiras e borracha azul-marinho. |
| Lunar | Capacete de EVA leve, visor lavanda de cantos cortados, regulador frontal e mochila clara monobloco. |
| Solar | Couraça de cerâmica empilhada, viseira de fundição, dissipadores horizontais e cortes âmbar. |
| Criogênica | Pontas de gelo inclinadas, couraça em V e grampos de gelo sobre tecido isolante. |
| Vazio | Elmo em meia máscara, ombro deslocado e anel interrompido em torno de uma abertura violeta. |
| Astral | Quilha central, asas curtas varridas para trás, crosta índigo e trilhas pontuais de prata. |
| Interplanetária | Para-sol panorâmico, módulos térmicos aos pares, estojo de viagem, travas de cobre e botas de campo. |
| Ascensão | Moldura branca sobre grafite, núcleo dourado suspenso entre arcos pareados e grevas segmentadas. |

Cada peça precisa se sustentar isolada, com perfil legível também em cinza. Conferir mãos, joelhos, costas, peças mistas e visão de inventário em luz vanilla. Nos utensílios, a lâmina do machado ocupa um lado do olho, a pá abre na ponta e a enxada forma um cotovelo com o cabo. A empunhadura, as ferramentas especiais e os encaixes seguem o esforço da ferramenta.

## Fontes visuais

- `ascension-core/src/main/java/br/ascension/core/client/Suits.java` monta cada peça com os pivôs do humanoide. As superfícies usam recortes das camadas de 64 × 32. O registro do peitoral com tanque passa por `gear/AstraCompat.java`.
- Em `ascension-core/generate/`, `suit_icons.py` desenha as peças de inventário e `gear_art.py` define os contornos e cabos de 16 px. `device_models.py` monta a broca e a multiferramenta final nas duas posições. `gear/DeviceModes.java` lê o modo selecionado no item.
- `industrial_art.py` define painéis, módulos, faces e animações de atividade. As dimensões, orientação e peças exigidas ficam em `Assembly.java`. A forma de colisão das peças passivas está em `IndustrialPart.java`.
- O build inclui os modelos e PNGs em `assets/ascensioncore` no JAR. Faça alterações nos fontes e gere os recursos novamente. As sondas e os perfis descartáveis ficam fora do JAR.
