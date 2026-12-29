# Estado do desenvolvimento

## 29/12/2026 — Fase 1 · Núcleo e física

**Implementação entregue, aceitação parcial.** Cliente e servidor abriram mundos novos no Apple M5. A propulsão foi validada no servidor. A pilotagem pelo jogador segue pendente. A fase 2 segue por iniciar.

### Versões e decisões

- Minecraft 1.21.1, NeoForge 21.1.269 e Java 21 preservados. O catálogo e o lock em `pack/` cobrem 21 JARs externos no conjunto dos três perfis. O lock registra os IDs ou coordenadas Maven, hashes, dependências e lados. O índice de cada pacote referencia as origens oficiais. [Modrinth](https://modrinth.com/) · [Maven FTB](https://maven.ftb.dev/releases/dev/ftb/mods/)
- Create 6.0.10 inclui Flywheel 1.0.6, Ponder 1.0.82 e Registrate. Aeronautics 1.3.3 inclui Simulated e Offroad. Sable 2.0.7 e Deep Seas 3.4.8 compartilham Sable Companion 1.6.0. Deep Seas tem classificação beta no Modrinth. O manifesto interno limita a exigência de Sodium ao cliente, assim como o SSRD. [Aeronautics](https://modrinth.com/mod/create-aeronautics/version/demX2roU) · [Deep Seas](https://modrinth.com/mod/create-deep-seas/version/ZL3n46XL)
- FTB Library 2101.1.41, Teams 2101.1.12, Chunks 2101.1.25, Quests 2101.1.42, Ultimine 2101.1.17, XMod Compat 21.1.15 e Architectury 13.0.12. AeroClaims 0.9.5 beta tentava usar OPAC por padrão. Em `pack/config/`, definidos FTB Teams, FTB Chunks, 150 claims e 12 chunks forçados por equipe. O servidor confirmou os dois provedores e manteve os limites.
- A primeira tentativa com JEI 19.51.0.418 falhou pelo mínimo 19.53.0.425 do FTB XMod Compat. A conclusão preliminar da fase 0 sobre a faixa declarada pelo JEI foi revista. O NeoForge carregou **JEI 19.76.1.484 + MezzConfig 0.7.6** sem alterações ao JAR. FTB Quests registrou JEI como provedor e ativou a integração KubeJS. KubeJS 2101.7.2-build.381 inclui Better Advanced Tooltips build.1, confirmado no log. Rhino 2101.2.8-build.91 e MezzConfig são beta.
- `tools/pack.py` aceita `--profile core`, `visual` ou `fallback`. Sodium 0.8.15 está nos três clientes. SSRD 2.1.3 está em ambos os lados de core e visual, com distância inicial 64. DH 3.5.0 entra apenas no cliente visual. O autor registra teste com DH 3.5.0 e Sable 2.0.7 em SSRD 2.1.2. Escolhida a correção 2.1.3 para falhas de renderização. A combinação local ainda requer validação visual. [SSRD 2.1.2](https://modrinth.com/mod/ssrd/version/4xMI2jhY) · [SSRD 2.1.3](https://modrinth.com/mod/ssrd/version/tcD1DJlf)

### Evidência local

- macOS 27.3, Apple M5, Temurin 21.0.13.1+2 ARM64. Aceite da EULA autorizado pelo operador exclusivamente em `dist/core/server/eula.txt`. Servidor em loopback, whitelist e autenticação online. Instalação NeoForge copiada do bootstrap para instância independente, com mundo novo. Servidor encerrado via `stop`.
- `python3 tools/pack.py prepare both` por lado e `verify both` em core. Os três builds foram inspecionados quanto a integridade ZIP, ausência de JARs embutidos e correspondência entre índice e lock de servidor. Hashes dos clientes conferidos para core (20), visual (21) e fallback (19). Locks de servidor com 18, 18 e 17 arquivos respectivamente. Apenas o servidor core foi iniciado.
- `./run.sh nogui` atingiu `Done (3.721s)` e inicializou Rapier nas três dimensões. Em chunk temporariamente forçado, `sable assemble area 5 210 5 7 211 9` montou uma plataforma de madeira com assento Create e envelope Aeronautics. AeroClaims detectou o veículo. Com impulso linear (20, 35, 0), X passou de 6,500 para 8,300. Após `save-all flush`, parada e reinício (`Done (1.382s)`), `sable info a3c87da3-fa5d-4d7a-ac76-facc3d73c424` confirmou o mesmo subnível, massa 8,25 e posição (8,300, 201,572, 7,451). Forceload de teste removido.
- Boot com provedores FTB corrigidos atingiu `Done (1.151s)`. NeoForge completou os valores padrão dos dois TOMLs, incorporados ao pacote. Logs locais em `dist/p1/jei-old.log`, `first.log`, `reopen.log` e `ftb.log`. Avisos de refmap sem falha de inicialização observada.
- O perfil CurseForge foi criado com Minecraft 1.21.1 e NeoForge 21.1.269. O painel listou 19 mods. Os 20 JARs e os três arquivos de configuração na pasta do perfil coincidiram byte a byte com o cliente core. A validação do lock também rejeitou em memória o retorno do JEI 19.51.0.418 pelo requisito do XMod Compat.
- Após renovar a sessão, o cliente core abriu `New World` no CurseForge. O log do perfil em `logs/latest.log` registrou Apple M5 OpenGL 4.1 Metal, Sodium 0.8.15, SSRD ativo com solicitação de 64 chunks, 3.013 receitas, Rapier nas três dimensões, entrada do jogador às 00:31:27 e JEI inicializado em 1,325 s. Flywheel selecionou automaticamente instancing ao invés de indirect. Scripts gerados pelo KubeJS carregaram sem erros.
- Segundo ensaio no servidor com `function ascension_test:sled` e `sable info @l`. O trenó de massa 10, com assento, motor criativo Create e hélice Aeronautics, avançou de X 47,069 a X 59,069 até o batente, sem impulso de comando. Registro em `dist/p1/boot.log`. Chunks de teste liberados e servidor encerrado. Datapack em `tests/vehicle/`, excluído dos builds e copiado para o mundo descartável do cliente.

### Bloqueios e próximas três ações

1. **Alta · Veículo no cliente.** O macOS não expôs a janela Java à automação. Confirmar visualmente a corrida do trenó e a pilotagem no perfil **Project Ascension Fase 1**. [Guia de teste](../README.md)
2. **Alta · Gameplay e multiplayer.** Testar cinética, casco e mergulho em Deep Seas, Ultimine, equipe, permissões e rejoin. O servidor registrou zero jogadores durante os testes.
3. **Média · Renderização.** Comparar core, visual e fallback no cliente M5 e, quando disponível, no Windows. Registrar artefatos e eventuais falhas antes de fechar a aceitação da fase 1.

## Histórico da fase 0

**29/12/2026 · Fase 0 — Bootstrap concluído.** Validação de runtime parcial. O cliente gráfico e a abertura de mundo no servidor seguem pendentes.

## Entregas e decisões

- Mantidas as decisões do brief consolidado em 28/12/2026. A raiz agora tem instruções para o projeto, guia de instalação e regras para excluir instalações de teste, JARs, saves e logs do Git.
- `pack/catalog.json` documenta os candidatos avaliados no bootstrap. `pack/lock.json` fixa Minecraft 1.21.1, NeoForge 21.1.269, Java 21, FerriteCore 7.0.3 para ambos os lados e Mouse Tweaks 2.26.1 para o cliente. Modrinth fornece artefatos primários com IDs, tamanho e SHA-1/SHA-512. O instalador do NeoForge tem SHA-1 conferido contra o Maven oficial e SHA-256 calculado a partir do mesmo arquivo. FerriteCore declara NeoForge `[21.1.218,)` e Minecraft `[1.21.1,1.22)` no JAR. Mouse Tweaks é classificado como exclusivamente cliente no Modrinth e declara o mod ID `mousetweaks` no JAR. A API não declara dependências adicionais para os dois arquivos selecionados. [NeoForge 21.1.269](https://maven.neoforged.net/releases/net/neoforged/neoforge/21.1.269/) · [FerriteCore 7.0.3](https://modrinth.com/mod/ferrite-core/version/x7kQWVju) · [Mouse Tweaks 2.26.1](https://modrinth.com/mod/mouse-tweaks/version/9I21YYxf)
- JEI segue como candidato P0 para a fase 1. Os JARs 19.76.1.484, 19.64.0.455 e 19.51.0.418 trazem a faixa `[1.21, 1.21.1)` no manifesto interno, que exclui o limite 1.21.1. Os três arquivos ficaram fora do lock. Mouse Tweaks cobre o teste de separação por lado. [JEI 19.76.1.484](https://modrinth.com/mod/jei/version/Eynzc0hl) · [JEI 19.64.0.455](https://modrinth.com/mod/jei/version/iv3KiVkE) · [JEI 19.51.0.418](https://modrinth.com/mod/jei/version/ufHUqt9b)
- `tools/pack.py` valida o lock, gera o `.mrpack` para Prism e uma lista derivada para servidor, e prepara os dois perfis locais com verificação de hashes. O [README da raiz](../README.md) cobre também a instalação manual em perfil novo do CurseForge. Os JARs ficam em `dist/`. O servidor de teste usa loopback, whitelist e autenticação online.

## Evidências

- Ambiente local macOS 27.3 ARM64, Python 3.14.7. O Java do sistema era 26. Temurin 21.0.13.1+2 ARM64 foi baixado da Adoptium, conferido por SHA-256 e executado de `dist/bootstrap/runtime/`. [Build Temurin testada](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13.1%2B2)
- `python3 tools/pack.py check`, `build`, `prepare both` e `verify both` passaram. O cliente isolado contém dois JARs. O servidor contém somente FerriteCore. Dois builds geraram um `.mrpack` idêntico byte a byte. O índice e o lock derivado foram conferidos contra o lock principal quanto a plataforma, arquivos, URLs, tamanhos, hashes e lados. [Especificação do .mrpack](https://support.modrinth.com/en/articles/8802351-modrinth-modpack-format-mrpack)
- O instalador oficial com `--installServer .` concluiu em `dist/bootstrap/server/`. `./run.sh nogui` com Temurin 21 detectou Minecraft 1.21.1, NeoForge 21.1.269 e FerriteCore 7.0.3 e parou no aviso de EULA, com `eula=false`. Logs locais em `dist/bootstrap/neoforge-install.log` e `dist/bootstrap/server-smoke.log`.
