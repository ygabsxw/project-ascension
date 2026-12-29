# Project Ascension

A **fase 7 · Balanceamento e endgame** (`0.7.0`) mantém os 226 mods para Minecraft Java **1.21.1**, NeoForge **21.1.269** e **Java 21**. As 185 missões em português orientam a progressão por dez eras. Use o ProjectE para materiais comuns, escolha Mekanism ou Oritech para a Matriz Cósmica e conclua o Núcleo da Ascensão pelo Chaos Guardian ou pela mesa extrema do Re:Avaritia. O núcleo é reutilizável na produção de Infinity Ingots.

[Resultados e limitações](Project_Ascension_Documentacao/PROGRESS.md) · [Arquitetura da Fase 4](docs/phase4-progression.md) · [Livro de Quests da Fase 5](docs/phase5-questbook.md) · [Estruturas & Schematics da Fase 6](docs/phase6-structures.md)

## Escolher o perfil

| Perfil | Cliente | Servidor | Uso |
|---|---:|---:|---|
| `core` | 225 | 217 | Primeiro teste no Mac ou Windows, Sodium e SSRD |
| `visual` | 226 | 217 | Acrescenta Distant Horizons no cliente. Usa o mesmo servidor de core |
| `fallback` | 224 | 216 | Se houver falha do SSRD, use este perfil nos dois lados. Mantém Sodium para Deep Seas |

As contagens indicam JARs externos. No Mac de 16 GB e no Legion de 16 GB, comece com 8 GB de heap, 8 chunks de renderização e 5 de simulação. Use Java ARM64 no Apple Silicon e x64 no Legion. O SSRD começa em 64 chunks. Ao testar o perfil visual, selecione 64 chunks de LOD, qualidade baixa e geração distante desligada. São parâmetros iniciais para o teste, sem shaders. [Perfis de hardware](Project_Ascension_Documentacao/PERFORMANCE.md)

## Instalar o cliente

1. Na raiz do projeto, com Python 3.11 ou superior, rode `python3 tools/pack.py build`. Para outro perfil, use por exemplo `python3 tools/pack.py --profile visual build`. No Windows, pode usar `py -3` em lugar de `python3`.
2. No Prism Launcher, use **Add Instance → Import** com `dist/project-ascension-0.7.0-core.mrpack` ou o arquivo do perfil escolhido. Confira o Java em **Edit → Settings → Java → Test**. O índice referencia Modrinth, Maven oficial do FTB, CurseForge CDN (`ProjectE`, `Ad Astra: Planets`, `The Twilight Forest`) e GitHub Releases (`ExtendedAE`). A importação ainda precisa de validação no launcher. [Importar no Prism](https://prismlauncher.org/wiki/help-pages/zip-import/)
3. Para CurseForge ou se o launcher recusar a origem Maven, crie um perfil vazio com as versões acima. Execute `python3 tools/pack.py --profile core prepare client` e copie as pastas `mods`, `config`, `kubejs` e `schematics` de `dist/core/client/` para o perfil novo antes de abri-lo. Substitua `core` pelo perfil desejado no comando e no caminho. [Criar perfil no CurseForge](https://support.curseforge.com/support/solutions/articles/9000196904-creating-a-custom-profile-modpack)
4. Entre com a conta licenciada, crie um mundo descartável no criativo e siga o roteiro abaixo. Mantenha cada perfil em uma instância separada.

## Servidor dedicado local

Execute na raiz com Java 21 no PATH. A instalação exige internet. O teste local usa apenas 127.0.0.1, autenticação online e whitelist.

```sh
java -version
python3 tools/pack.py prepare server
python3 tools/pack.py verify server
cd dist/core/server
java -jar ../downloads/neoforge-21.1.269-installer.jar --installServer .
```

Em uma instância já instalada com essa versão, pule a instalação. Execute `./run.sh nogui` no macOS/Linux ou `.\run.bat nogui` no Windows. O operador de uma nova instância deve ler e aceitar a EULA para que o servidor carregue o mundo. Aguarde `Done`, use `whitelist add NomeDoJogador` no console e conecte-se pelo endereço `127.0.0.1` na mesma máquina. Encerre com `stop`. [Servidor NeoForge](https://docs.neoforged.net/user/docs/server/)

Neste Mac, para reabrir o servidor já preparado, execute a partir da raiz em um terminal novo:

```sh
export PATH="$PWD/dist/bootstrap/runtime/jdk-21.0.13.1+2-jre/Contents/Home/bin:$PATH"
cd dist/core/server
./run.sh nogui
```

## Roteiro de validação no cliente

- Em `core`, consulte uma receita no JEI (incluindo os itens `ascension:*` e suas rotas alternativas) e use a rotação de uma roda d'água para acionar uma prensa do Create. Abra o livro **FTB Quests** (6 grupos, 28 capítulos, 185 missões em PT-BR — comece por *Bem-vindo, FTB & Sobrevivência* e *Mapa Geral das Dez Eras*), teste os 5 schematics prontos na **Schematic Table** do Create, confira `/locate structure ascension:field_lab` (ou `abyssal_research_station` / `genesis_digsite_lab` / `lunar_crashed_probe`) e teste o desbloqueio de estágios em equipe (`Chapters` + `FTB Teams`), claim e reconexão.
- Use o Ponder da versão instalada para montar um veículo do Aeronautics. Pilote, faça uma curva, pouse e salve. Reabra e confira posição, assento, montagem e controle. No servidor de teste, a plataforma sem motor está perto de X 8, Y 202, Z 7. Confira acesso aos controles dentro e fora do claim com outro jogador quando disponível.
- Em Deep Seas, teste casco, vedação, oxigênio, imersão, retorno à superfície e reabertura. Registre qualquer falha com o perfil e o `logs/latest.log` da instância.
- Em `visual`, observe o veículo cruzar a distância normal de renderização e voltar. Verifique desaparecimento, duplicação e oclusão pelo terreno. Se falhar, repita em `core`. Se persistir, compare com `fallback` nos dois lados.

### Teste reproduzível de propulsão

O [datapack de teste](tests/vehicle/pack.mcmeta) fica fora dos pacotes. Use exclusivamente em um mundo descartável novo, no criativo, com comandos habilitados. Ele cria uma pista de gelo e dois batentes entre X 32–62, Y 240–244 e Z 32–40 no Overworld. Reserve essa área livre e execute uma única vez por mundo.

1. Copie a pasta `tests/vehicle` para `datapacks/ascension_test` dentro do mundo. No perfil local autorizado, ela já foi instalada em `New World`.
2. Use `/reload` e depois `/function ascension_test:start`. O comando teleporta o jogador à pista e agenda a montagem do trenó. Aguarde dez segundos e olhe para o batente em X 62. Consulte `/sable info @l` para obter a posição do último veículo montado.
3. No servidor dedicado, com os chunks da pista carregados, pode-se executar `function ascension_test:sled` diretamente pelo console. A posição observada no servidor passou de X 47,07 até o batente em X 59,07. O motor criativo alimenta a hélice de madeira. O ensaio cobre montagem, propulsão e colisão. A pilotagem requer teste separado.

## Manutenção

`check` valida os metadados e dependências do perfil. `build` gera o índice e o lock de servidor offline. `prepare both` baixa os arquivos fixados e instala as configurações ausentes. `verify both` confere os hashes dos JARs, a presença das configurações e o instalador. Configurações locais existentes são preservadas. Caso o perfil tenha JARs extras ou divergentes, use uma nova instância ou guarde os arquivos em separado antes de repetir. [Catálogo](pack/catalog.json) · [Lock](pack/lock.json) · [Roadmap](Project_Ascension_Documentacao/ROADMAP.md)
