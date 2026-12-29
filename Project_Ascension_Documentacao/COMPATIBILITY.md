# Compatibilidade e resolução de versões

## Matriz de risco
| Componente | Evidência inicial | Ação |
|---|---|---|
| Create/Aeronautics/Sable | suporte oficial 1.21.1; Aeronautics contém Simulated/Offroad | Resolver cadeia exata de Create, Sable, Flywheel/Ponder; inspecionar metadados; lançar mundo estático e móvel |
| Deep Seas | 3.4.8 release, apesar do nome BETA; correções de física/servidor | Validar submarino selado, oxigênio, pressão, transição água, save/reload |
| Steam 'n' Rails | 1.8.0 C6 release com nota alpha | Validar versão de Create e trilhos/deslocamento |
| Ad Astra + Planets | suporte nativo, 1.16.26+ e 1.0.1 citados | Testar primeiro foguete, retorno, lista de destinos, minérios, dimensões e integrações declaradas; fixar addons |
| Cosmonautics + Ad Astra | não existe ponte confirmada; changelog Cosmonautics recente | Sandbox separado; se funcionar manter funções distintas. Ponte Java só depois de prova técnica, não bloquear campanha |
| Oritech + Sable | compat addon corrige parcialmente; lasers/desmontagem ainda têm ressalvas | Bases estáticas suportadas primeiro; não prometer móveis completos; scripts não corrigem mixins nativos |
| Draconic | 3.1.4.633 beta, usado em packs; código do reator existe | Validar dependências, Fusion Crafting, Energy Core, módulos, Chaos Guardian e reator; não assumir paridade completa |
| Jurassic Reborn | 1.4.2 release (164 MB aprox.) | DNA, ovos, entidades, contenção, servidor, desempenho; reserva Jurassic Revived/Unusual Prehistory 2 sem duplicação |
| Ender IO / Actually Additions | beta 8.2.15 / 1.3.26 encontrados | Verificar recipes/conduits/máquinas; evitar duplicação e conflito de materiais |
| Botania Revived / Alex's ports / Ice and Fire | ports comunitários; não são oficiais | Validar licença, Citadel/Patchouli/Curios e addon Aero compat; manter somente se estável |
| FTB + veículos | Aeronautics: Claims declara FTB Chunks | Testar proteção por equipe em sublevel e transição de claim; configurar servidor |
| ProjectE | PE1.1.0 release; custom_emc.json | Controle explícito, sem mapeamento automático indesejado, testar ciclo de receitas |
| Distant Horizons + SSRD + Sodium + Sable | DH 3.5.0 release; SSRD 2.1.1 corrigiu DH 3.4.0; DH 3.3.2 rejeita SSRD <=1.8.6 | Encontrar par explicitamente compatível e testar; não assumir última combinação; opção fallback |
| Apple Silicon | relatos de erro Rapier nativo em Sable em M1/M2/M4 (versões anteriores) | Testar no M5 real no início; não afirmar que é bug universal/corrigido; servidor não resolve necessariamente crash cliente |
| Worldgen Lost Cities, Deeper Oceans, biomas, dungeons | arquivos existem, combinação não confirmada | Validar seeds e perfis, biomas/altura/estrutura, colisão, memória; escolher um perfil coerente |

## Método de resolver
1. Consultar versão e arquivos oficiais para 1.21.1 NeoForge; ler dependências, manifests e changelog. Não usar JAR Fabric/Forge apenas por ter “1.21.1”.
2. Registrar candidatos no catálogo; fixar IDs/hash/lado. Confirmar licença e estratégia Modrinth/CurseForge (não redistribuir JARs sem autorização).
3. Montar núcleo mínimo em instância isolada e testar cliente e servidor dedicado. Adicionar pacotes por categoria: render/física, tech, espaço, worldgen, natureza/creatures, decor, quests.
4. Ao falhar, ler latest.log/crash-report, separar pacote problemático e corrigir versões ou remover candidato redundante. Guardar reprodução mínima e motivo. Não atualizar todos os mods simultaneamente.
5. Comprimir verificações em gates: boot, mundo, core gameplay, servidor e reabertura. Registrar ambiente e resultado. Evidência de outra máquina não é teste próprio.
6. Testar antes de lançar, não após iniciar o save definitivo. Atualizações que mudem worldgen ou registros exigem backup e mundo temporário.
7. Se só houver ambiente remoto sem GPU/Mac, concluir artefatos e orientar teste local; não declarar “passou”.

## Fallbacks
- Falha DH/SSRD: preservar Sable/Aeronautics; perfil sem DH ou combinação anterior verificada, comunicar ao usuário (DH é desejado).
- Falha Cosmonautics: Ad Astra + Planets mantém jornada; nenhuma quest obrigatória usa foguete físico.
- Deep Seas ou Jurassic falharem: tentar versão compatível e correção upstream; manter mar/genes como objetivos, comunicar redução importante; não inserir mod descontinuado desconhecido.
- Shaders e Iris opcionais; sem shaders default. Não instalar ports de alto risco sem necessidade.
- FTB stages não compatíveis: KubeJS + recipes materiais e advancement/quest server, sem bloqueios rígidos extras. Validar equipe; só adicionar Java quando necessário.
