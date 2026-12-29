# Matriz de versões e QA · 0.8.0

Candidata local de 29/12/2026. O [lock](../pack/lock.json) fixa os 226 arquivos possíveis, versões, URLs, IDs, dependências, lados e hashes. O [catálogo](../pack/catalog.json) identifica cada provedor. Preserve a combinação completa ao comparar um problema.

| Grupo | Versões no lock | Cobertura |
|---|---|---|
| Base | Minecraft 1.21.1, NeoForge 21.1.269, Java 21 | Mac Apple M5, Java 21.0.13.1 ARM64, OpenGL 4.1 Metal |
| Memória | ModernFix 5.29.2, recursos do Every Compat em cache | Entrada solo no Mac de 16 GB com 2–9 GiB de heap, deduplicação de strings e modelos sob demanda |
| Física | Create 6.0.10, Aeronautics 1.3.3, Sable 2.0.7, Deep Seas 3.4.8, AeroClaims 0.9.5 | Reabertura no dedicado e consulta do veículo com Sable. Pilotagem e vedação pendentes |
| Vídeo | Sodium 0.8.15, SSRD 2.1.3, DH 3.5.0 | Core com Sodium e SSRD. Visual adiciona DH no cliente. Fallback retira os dois componentes de distância |
| Equipes | FTB Teams 2101.1.12, Chunks 2101.1.25, Quests 2101.1.42, Ultimine 2101.1.17, Chapters 1.8 | Configuração de equipe habilitada, limites base 150/12, 9 estágios e 185 missões carregados. Sem segunda conta |
| Integração | KubeJS 2101.7.2-build.381, JEI 19.76.1.484, Mekanism 10.7.20.86, AE2 19.2.20, RS 2.0.14 | Carregamento de scripts e auditoria de progressão. Automação completa pendente |
| Espaço e exploração | Ad Astra 1.16.26, Planets 1.0.0, Jurassic Reborn 1.4.2, Lost Cities 8.4.12 | Bancada, foguete, extrator de DNA e anquilossauro persistiram no mundo restaurado |
| Objetivo final | ProjectE PE1.1.0, Draconic Evolution 3.1.4.633, Re:Avaritia 1.4.6.r3 | Mantidas as receitas da fase 7, quando seis grades foram simuladas e 42 valores positivos de EMC conferidos. Sem campanha completa |

### Memória e primeira entrada

O cliente inicial de 8 GiB, sem as duas novas configurações, esgotou o heap ao carregar o mundo. Na configuração final, os logs confirmaram que o ModernFix ativou `mixin.perf.dynamic_resources` e que o Every Compat usou `CACHED_FOLDER`. O servidor integrado carregou 28 capítulos e 185 missões e registrou a entrada no mundo restaurado. O SSRD recebeu a solicitação de 64 chunks. A entrada levou cerca de dois minutos e meio neste teste. Na reabertura com cache e outro identificador local, o FTB Teams leu os dados da equipe e a indexação do JEI terminou cerca de 89 segundos após começar. O teste encerrou o processo após a indexação. Houve atraso de ticks durante a inicialização. Esse tempo não mede o desempenho em jogo.

Use os parâmetros de memória do [guia](../README.md). A combinação foi testada em conjunto. Não se determinou o limite mínimo de RAM. Se um bloco tiver modelo ausente ou textura incorreta, registre o ID e teste em uma cópia da instância. Desativar modelos sob demanda pode aumentar bastante o uso de memória. Preserve o perfil funcional.

## Como conferir os arquivos

Execute na raiz com Python 3.11 ou superior.

```sh
python3 tests/release.py
python3 tools/audit_progression.py
python3 tools/audit_structures.py
```

O primeiro comando recria cada perfil duas vezes em `dist/`. Compara os hashes entre builds, lê o índice cliente, os locks de servidor, os arquivos de configuração e os scripts, verifica as exclusões por perfil e testa a recuperação sem sobrescrever o destino. O resultado inclui três pares de pacotes. A partir de `dist/`, use `shasum -a 256 -c SHA256-core.txt` no Mac ou compare a saída de `Get-FileHash -Algorithm SHA256 .\project-ascension-0.8.0-core.mrpack` com o arquivo do perfil no Windows. Para regenerar apenas um perfil, siga o [README](../README.md).

A validação local usou cópias de dependências já instaladas. A conferência cobriu os hashes dos JARs de cada perfil de cliente e do servidor core. O instalador extraído executou a verificação offline e reconheceu o NeoForge existente. A [restauração](../SERVIDOR.md) preservou os arquivos do mundo, incluindo sublevels, excluindo o bloqueio de sessão. Os arquivos e logs de teste ficam fora da distribuição.

## Limites e procedimentos de aceitação

| Prioridade | O que ainda precisa ser confirmado | Como testar ou contornar |
|---|---|---|
| Alta para coop | Dois clientes reais, reconexão e isolamento de equipes | Em cópia local, entrar com duas contas, formar equipe, concluir o marco da picareta e resgatar a era. Conferir o acesso de ambos, morrer, reconectar e reiniciar. Trocar de equipe em cópia descartável e verificar se as permissões acompanham a equipe correta. Testar claim, força de carregamento e controle do veículo com e sem convite. Até lá, preferir solo |
| Média | Importação gráfica no Prism e instalação online em máquina limpa | Usar perfil novo e conferir versão e mods. Se o launcher recusar fontes externas, usar a preparação versionada do README. No servidor usar o instalador do ZIP |
| Média | Windows, desempenho de DH, viagens e veículos em movimento | Testar core primeiro. Em visual, atravessar o limite de renderização e uma dimensão, salvar e reabrir. Se houver falha de renderização, voltar ao core. Se persistir, usar fallback nos dois lados. Evitar mecanismos sensíveis em veículos até testar |
| Média | Campanha, automação e combate | Testar prensa Create, geração de energia, autocrafting AE2 ou RS, aprendizado de ferro e recusa de Calorite na mesa, decolagem e retorno lunar, automação após obter amostra e uma rota de Ascensão. Conferir a devolução do núcleo na bancada antes de automatizar |
| Localizada | Mensagens de terceiros no carregamento | Oito erros de leitura de enchimento do Garnished/Create, três receitas inválidas de integrações ou itens ausentes (Productive Bees, Jurassic Reborn e Farmer’s Delight) e referência do Sable a copycats:copycat_catwalk. Evitar depender dessas receitas ou desse bloco em veículos. Os erros não impediram o carregamento do servidor. Consulte o JEI antes de investir recursos |

Para conferir o conteúdo de exploração, visite uma cidade, um oceano e uma instalação Genesis. Confira os baús por jogador, teste o submarino e o retorno à superfície, pilote um veículo e confira posição e controle após salvar e reabrir. Registre perfil, máquina, posição, comportamento observado e log local. Use sempre mundos descartáveis para testes de falha.
