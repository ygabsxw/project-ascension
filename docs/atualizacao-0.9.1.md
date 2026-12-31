# Atualização 0.9.1

Branch `integracao/atualizacao-0.9.1`, a partir da versão que o servidor usa hoje (`c135a3a`). **Nada desta atualização foi testado em jogo.** Os pacotes gerados saem com `0.9.1` no nome: não misture com os de `0.9.0`.

Ordem: **servidor primeiro, com backup; jogadores depois.**

## O que muda para o jogador

**Mapa**

- O JourneyMap entra no lugar do Xaero. Em instalação nova: vírgula abre o mapa, `Insert` cria um ponto, `Home` lista os pontos e `Ctrl+J` mostra ou esconde o minimapa.
- O pacote não leva os pontos salvos no Xaero para o JourneyMap. Anote antes os que importam.
- O minimapa some com o inventário ou um baú aberto.

**Inventário**

- Saem os botões de criativo, dia, noite, chuva e a lixeira duplicada, a barra de perfis e os botões de edição. As teclas não mudam.
- As opções da barra da FTB e do JourneyMap passam a ser as do pacote.

**Imagem e desempenho**

- A água deixa de piscar: o SSRD saiu. Veículos distantes perdem a distância de desenho própria que ele dava.
- Shaders em `core` e `visual`, **desligados**. A tecla **K** liga o Complementary Reimagined. No Mac, prefira o MakeUp ([guia](shaders.md)).
- Quem já joga deve apagar a tecla "Recarregar sombreadores" (padrão **R**) em Controles.
- Abertura do jogo e JEI mais rápidos.

**Construções e loot**

- A usina nuclear passa a acompanhar o relevo, e a Nexus Tower e os fósseis de planície e de penhasco deixam de nascer em cima dela e das outras construções grandes.
- O bunker industrial e o laboratório de campo ganham mobília. No bunker, os cubos de cor no alto das estantes viram livros e caixotes, e não nasce mais broto do Biomes O' Plenty no piso, o que passa a valer para os cômodos com teto das outras construções.
- Seis construções do espaço foram redesenhadas.
- Em órbita e na Lua, as nossas construções ficam mais raras e afastadas entre si: ao menos 18,5 chunks (296 blocos) de um ponto sorteado ao outro. Esse afastamento não vale para as do Ad Astra ([detalhes](#órbita-e-lua)).
- Máquinas acima da era de cada lugar viraram blocos decorativos.
- Os barris das construções passam a ter loot, e o loot dos baús segue a era do lugar.
- Missões de atlas, exploração e recuperação tecnológica foram ajustadas.

**O que vale só em área nova:** construções redesenhadas, mobília e barris com loot. O que já foi gerado fica como está. As posições de algumas construções mudam em área não visitada. Baús ainda fechados em área antiga sorteiam pelas tabelas novas.

## Mods que entram e saem

| Lado | Sai | Entra | Total |
|---|---|---|---|
| Servidor (todos os perfis) | SSRD, Xaero's Minimap, Xaero's World Map | nenhum | 336 |
| Cliente `core` | os três acima | JourneyMap, Iris, Iris Flywheel Compat e 3 shaders | 370 mods + 3 shaders |
| Cliente `visual` | os três acima | JourneyMap e 3 shaders | 371 mods + 3 shaders |
| Cliente `fallback` | os dois Xaero | JourneyMap | 368 mods |

Versões: JourneyMap `6.0.12`; Iris `1.8.14-beta.1`; Iris Flywheel Compat `2.4.0`. O `fallback` já não tinha o SSRD.

Arquivos que saem:

- `SSRD-2.1.3-1.21.1.jar`
- `xaerominimap-neoforge-1.21.1-26.6.0.jar`
- `xaeroworldmap-neoforge-1.21.1-1.47.0.jar`

## Antes de parar ou reiniciar

**Antes de parar ou reiniciar o servidor:** todos saem, espere 2 minutos, rode `save-all flush` no console e só então `stop`. Jogando sozinho no PC, saia da Lua e espere 2 minutos no mundo normal antes de fechar. É uma limitação conhecida: depois de passar pela Lua, o salvamento ainda pode travar, e a causa está aberta. O servidor dedicado sem jogadores fechou 5 de 5 vezes, em até 5,2 s.

## 1. Servidor

Precisa de Java 21 e Python 3.11 ou mais novo, como antes. Gere o pacote no repositório com `python3 tools/pack.py --profile core build`; sai `dist/project-ascension-0.9.1-core-server.zip`, com o SHA-256 em `dist/SHA256-core.txt`.

1. Pare o servidor com `stop` e espere o processo terminar.
2. Faça o backup: `python3 tools/backup.py save . ../antes-0.9.1.zip`. Ele não inclui os mods: **copie também a pasta `mods/`**. Em painel de hospedagem, baixe mundo, `mods/`, `config/` e `kubejs/`.
3. Apague de `mods/` os três arquivos listados acima. Apague `config/ssrd-common.toml`.
4. Copie do ZIP novo, por cima: `config/`, `kubejs/`, `tools/` e `server-lock.json`. **Não troque** `server.properties`, `eula.txt` nem os argumentos de Java. Se quiser que a lista de servidores mostre a versão nova, mude só a linha `motd` para `Project Ascension 0.9.1`.
5. Confira com `python3 tools/install_server.py --verify`. Ele recusa JAR sobrando e arquivo diferente do lock.
6. Ligue o servidor e procure erros em `logs/latest.log` antes de liberar os jogadores.

Não pré-gere terreno (Chunky) antes de validar a atualização.

## 2. Jogadores

Só depois do servidor. Todos precisam atualizar antes de voltar a entrar.

- **Pelo `.mrpack`:** importe como instância nova. Copie da antiga o que quiser manter (capturas, `options.txt`). Se copiar o `options.txt`, apague a tecla de recarregar shaders.
- **Atualizando a pasta atual:** apague os três JARs, acrescente os mods da tabela e copie `config/`, `journeymap/config/` e `kubejs/` do pacote novo.
- **Pelo CurseForge:** o `tools/pack.py` não gera esse ZIP; ele é montado à parte. O JAR do JourneyMap **não pode ir dentro do ZIP**: entra no `manifest.json` por projeto e arquivo, para ser baixado da fonte. Os shaders Complementary seguem a mesma regra. O Ad Astranautics continua em `overrides/mods`.

## Como voltar atrás

1. Pare o servidor.
2. Restaure o backup feito antes da atualização (mundo, `config/`, `kubejs/`) e a pasta `mods/` copiada.
3. Os jogadores voltam para o pacote anterior (`c135a3a`).

**Não abra na versão antiga um mundo que já rodou na nova.** Voltar significa perder o que foi feito depois do backup.

## O que falta testar no servidor da nuvem

Geração da usina e do aviário, em Linux com JDK 21:

```console
git switch integracao/atualizacao-0.9.1 && git pull --ff-only
python3 tests/geracao/teste_geracao.py --eula --usinas --minutos 60 --por-relevo-prioridade 10
```

Fora desse comando, falta conferir:

- o servidor subir com 336 mods e sem erro de loot, estrutura ou bloco no log;
- entrada com cada perfil, JourneyMap, botões do inventário e minimapa;
- água sem piscar e shader ligando e desligando;
- barris e baús abrindo em área nova;
- as seis construções do espaço: `/locate`, nascimento e acesso aos baús (o comando acima mede só o Overworld);
- as missões ajustadas.

## Órbita e Lua

Vem de `d212de4`, sem a parte que mexia nos conjuntos do Ad Astra: com ela, o jogo travava em "Saving worlds" (testes K2 a K4 do Dev Mine). Sem ela, o mundo fechou em 8,18 s, numa rodada só (K4, R2). Os dados desta parte são iguais aos daquela rodada, mas o conjunto integrado **não foi testado em jogo**: repetir o fechamento do mundo com a Lua carregada.

Fica sem garantia a distância de 296 blocos entre as nossas construções da Lua e as do Ad Astra, e entre as três do Ad Astra:

- `ad_astra:moon_dungeon` continua cedendo às nossas cinco da Lua, como antes: não nasce a até 6 a 8 chunks (96 a 128 blocos) do ponto sorteado de uma delas.
- `ad_astra:lunarian_village` e `ad_astra:lunar_tower` não têm regra nenhuma: podem nascer em cima das nossas.

Não recolocar essa parte sem repetir os testes K2 a K4.

## Colisão da usina com outros mods

Na terceira rodada do teste de geração (`docs/teste-geracao-resultado-3.md`, branch `claude/teste-geracao-3`), 2 de 10 usinas tiveram construção de outro mod por cima. A correção está nesta branch e **ainda não foi testada em jogo**.

- `ars_additions:nexus_tower`, `unusual_prehistory:plains_fossil` e `unusual_prehistory:cliff_fossil` passam a ceder lugar às **11 construções com alcance de 64 blocos ou mais**, a usina entre elas. As nossas não mudam. Junto da usina, a torre não nasce a até 6 chunks do ponto sorteado; os fósseis, a até 5.
- Estimativa pela grade de sorteio, sem considerar biomas: a torre fica com pelo menos 63% da frequência e o fóssil com 67%. O de planície é alvo de missão.
- O teste de geração reprova a usina acima de 100 blocos visíveis perdidos (peças rígidas, acima do piso, expostos ao ar, sem terreno natural nem água). O total perdido fica só como referência, porque minério e terra passam de 7 mil em toda usina (rodada 4). O `Medicao.java` alterado não foi compilado.

Casos a repetir, todos com o comando acima: seed `20261230`, usina A em (5656, 3112) e em (−1992, 4440); e a soma de pelo menos 10 usinas nas seeds `19001918` e `20261230`.

As contagens de usina das rodadas anteriores, inclusive as 10 do mínimo, saíram de um sorteio em várias threads, que não se repete (a mesma seed chegou a dar 8, 10 e 11 bairros no teste do subúrbio). O teste agora sorteia a usina em uma thread e repete em ordem inversa: falta a nuvem contar de novo.

Construções já geradas continuam como estão.
