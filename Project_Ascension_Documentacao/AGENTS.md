# AGENTS.md — Project Ascension

## Missão

Entregar um modpack Minecraft Java original, jogável do início ao endgame, mantendo a preferência por tecnologia, Create, exploração e quests didáticas. Leia README.md e todos os documentos do projeto antes de implementar. A documentação é o brief, não código já implementado.

## Regras de projeto

- Minecraft 1.21.1 + NeoForge 21.1.x + Java 21. Não migrar loader ou versão sem justificar e obter decisão do usuário. Resolver versões exatas para a plataforma; evitar “latest” sem lock.
- Prioridades: estabilidade e diversão > quantidade de mods. O núcleo inclui Create/Aeronautics/Sable, Mekanism, AE2, tecnologia variada, Ad Astra, Draconic, ProjectE balanceado, FTB, exploração, Jurassic Reborn, decoração e Distant Horizons. A inclusão final depende de validação.
- Dez eras flexíveis com marcos, caminhos alternativos e quests opcionais. Não exigir todos os mods. GregTech fora. Não transformar o pacote num expert grind.
- Não bloquear decoração, exploração básica, sobrevivência vanilla ou qualidade de vida sem razão. Equipamentos OP são recompensas atingíveis. Não criar metas arbitrárias de milhões de itens.
- Quests e textos originais em português brasileiro, preservando nomes pesquisáveis no JEI. Ensinar a usar, não só pedir itens. Design visual original; não copiar ATM, Create Astral, mapas de jogos, franquias, quests, texturas, logos ou música protegida. Construir parques e cidades com identidade própria, sem reproduzir cenários específicos de franquias. Usar mods disponibilizados em fontes autorizadas e respeitar licenças.
- Separar funcionalidades verificadas de hipóteses. Nunca afirmar compatibilidade por igualdade de versão. Nunca inventar IDs, receitas, configurações ou resultados; consultar registros do jogo, schemas, documentação ou arquivos efetivos.
- Preservar singleplayer e servidor dedicado; progresso de era por equipe e equivalente solo; salvar estado no servidor; não confiar em lógica cliente. Tratar transferência de equipe, reconexão, morte e atualização de mundo.
- Criar instâncias de teste independentes. Nunca executar comandos destrutivos em instalações pessoais, apagar mundos, publicar, enviar credenciais, comprar serviços ou mexer em outras pastas sem autorização. Não armazenar tokens nem JARs de mods no Git.
- Usar APIs oficiais/manifestos permitidos (CurseForge/Modrinth); não contornar restrições de distribuição. Fixar versão, ID de projeto/arquivo, fonte, lado e hash verificável. Se download manual for exigido, listar itens e continuar o restante.
- Usar verificações de alto valor: startup, servidor, receita crítica, missão e regressão relevante. Evitar rodadas infinitas de testes/documentação; não transformar tarefa em experimento científico. Se o ambiente não puder rodar o cliente, registrar isso e fornecer passos manuais direcionados.
- Trabalhar por fases conforme ROADMAP.md; não parar por escolhas reversíveis. Se surgir incompatibilidade, corrigir, trocar candidato redundante, ou isolar módulo experimental. Não retirar um pilar principal silenciosamente. Alternativa de core que muda o gameplay exige comunicar.
- Não fazer commit/push/publicação automaticamente; deixar alterações organizadas para revisão do usuário. Atualizar PROGRESS.md em cada marco, com estado, decisões, arquivos, próxima ação e bloqueios. Não marcar pronto sem evidência.

## Arquitetura esperada (adaptar ao launcher real)

```
README.md AGENTS.md ... (brief)
pack/                     # manifesto/lock e overrides
  config/
  defaultconfigs/
  kubejs/
    startup_scripts/
    server_scripts/
    client_scripts/
    assets/
    data/
  datapacks/               # ou mecanismo de distribuição global validado
  resourcepacks/
  schematics/
docs/                      # evidências, changelog e manual
tools/                     # resolução, auditoria, geração de estruturas/quests
tests/                     # fixtures e checks de alto valor
dist/                      # saídas locais ignoradas pelo Git
PROGRESS.md
```

Usar pasta real de FTB Quests gerada/exportada pelo mod; não pressupor formato ou path sem validar na versão instalada. Dados canônicos legíveis (por exemplo JSON/YAML) geram SNBT/receitas quando útil; manter IDs estáveis, determinísticos e sem duplicidade. Alterações server/client em arquivos diferentes, scripts idempotentes; evitar duplicar receita vanilla/mod.

## Definition of Done

Manifesto reproduzível + export cliente/servidor, inicialização real ou bloqueio honesto, progressão sem ciclos nem softlocks conhecidos, capítulos tutorais, geração e loot validados em mundo novo, base estática e veículos, multiplayer quando disponível, modo de desempenho com DH, manual e lista de limitações. Pacote incremental jogável antes de perseguir as metas de quantidade.
