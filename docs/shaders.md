# Shaders

Os shaders vêm nos perfis `core` e `visual`, só no cliente e **desligados**. O servidor não muda. O `fallback` não tem shader.

## Ligar

1. Aperte **K**. O pack começa pelo Complementary Reimagined (equilibrado). No Mac, troque antes para o MakeUp no passo 2; a ferramenta em `ajustes/` pode preparar a seleção com `--preparar-shader`.
2. Para trocar, abra **Opções → Vídeo → Pacotes de sombreadores** e escolha outro. A tecla **O** abre o mesmo menu, mas também abre a tela do Avaritia.
3. Para desligar, aperte **K** de novo.

**Já tinha o pack instalado?** Em **Opções → Controles → Teclas**, procure por "Recarregar sombreadores" e apague a tecla. O padrão é **R**, a mesma da roda de magias, do JEI e de outros mods, e cada toque recarregaria os shaders. Instalação nova já vem sem essa tecla.

A primeira vez de cada shader demora, e a tela pode parar por alguns segundos.

## Qual usar

| Nível | Shader | PC com placa dedicada | Mac M1 ou mais novo |
|---|---|---|---|
| Leve | MakeUp Ultra Fast 9.6c | Sim, se o FPS cair no Reimagined | Comece por este |
| Equilibrado | Complementary Reimagined r5.10.1 | É o inicial. Em placa de 6 GB ou mais | Teste com o perfil **Low** do shader |
| Bonito | Complementary Unbound r5.10.1 | Só com folga de FPS | Não recomendado em 16 GB |

A [matriz da Fase 22](f22-cliente.md#hardware-e-shaders) indica o nível inicial dentro de cada shader, conforme o hardware. A coluna de máquinas é uma **estimativa**. Ninguém mediu FPS com shader neste pack. Os três abriram no `visual` com OpenGL 4.1 simulado em Linux; no Mac real, ainda não foram testados.

Para aliviar: no menu do shader, abra as configurações e escolha um perfil menor. Depois baixe a distância de renderização.

## Se um veículo ou máquina sumir

1. Aperte **K**. Se voltar, o problema é do shader. Seu veículo está inteiro: isso é só desenho.
2. Troque de shader no menu de vídeo e teste de novo.
3. Se continuar sumido com o shader desligado, saia e entre no mundo.
4. Se nem assim voltar, não é o shader. Guarde `logs/latest.log` e avise.

Não desmonte nem reconstrua nada antes do passo 1.

## Limites conhecidos

Lidos na página ou no changelog de cada projeto em 31/12/2026:

- **Create: Aeronautics:** os autores avisam que há problemas visuais com o Iris. Balões, asas e vidros são os mais expostos, porque usam a biblioteca Veil, que desenha fora do shader.
- **Create e Flywheel:** com shader, o Flywheel sozinho perde a otimização. O Iris Flywheel Compat 2.4.0, já incluído, a devolve.
- **Distant Horizons (só no `visual`):** precisa de um shader com programas próprios para ele. Os três têm. No MakeUp, mudar opções do DH pode deixar manchas pretas; desligue e ligue o shader com **K**.
- **Mac:** o sistema para no OpenGL 4.1. O Complementary tem código próprio para Mac e desliga a luz colorida lá. O MakeUp usa GLSL 1.20, mas o autor só declara testes em Windows e Linux.

## Licenças

| Shader | Fonte | Licença | Por que pode entrar |
|---|---|---|---|
| MakeUp Ultra Fast | [Modrinth](https://modrinth.com/shader/makeup-ultra-fast-shaders) | LGPL 3.0 ou posterior | Uso e redistribuição livres |
| Complementary Reimagined | [Modrinth](https://modrinth.com/shader/complementary-reimagined) | Complementary 1.8 | O item 1.2 permite em modpack pelo sistema do Modrinth ou do CurseForge |
| Complementary Unbound | [Modrinth](https://modrinth.com/shader/complementary-unbound) | Complementary 1.8 | A mesma |

O MakeUp é de javiergcim. Os dois Complementary são da equipe Complementary Development.

**Para quem gera o pacote:** o `.mrpack` só aponta o link do Modrinth. No ZIP do CurseForge, os Complementary precisam entrar por projeto e arquivo, na lista do `manifest.json`. A licença não permite colocá-los em `overrides`, nem entregar o arquivo alterado. Quem distribui o pack responde pelos problemas causados pelo shader nele.
