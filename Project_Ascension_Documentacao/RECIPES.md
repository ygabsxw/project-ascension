# Crafts, materiais e integração técnica

Objetivo: integrar mods pontualmente, preservar receitas básicas e especialidades. Não mudar centenas de receitas por capricho. KubeJS startup para itens originais, server scripts para recipes/tags/loot conforme API disponível; addons Create/Mekanism somente se validados. Para serializer sem suporte direto usar receita JSON/autorizada e schema real, não inventar IDs nem assinaturas. JEI deve exibir alternativas e mudanças. Obter dumps de registros/recipes da versão instalada antes de escrever. Namespace original, IDs determinísticos, nomes PT-BR e inglês quando útil.

## Materiais
Unificar ferro/cobre/bronze/estanho/zinco/aço/alumínio, ligas, pós, placas, engrenagens e combustíveis usando tags e ferramenta de unificação selecionada. Definir um minério gerado por material comum; migrar suportes ao adicionar mods; manter recursos extraterrestres e especiais distintos. Excluir IDs inexistentes. Evitar conflito de fluidos petróleo/diesel/combustível espacial; conversão explícita se compatível, sem duplicar valor/energia.

## Exemplos conceituais (propostas, não receitas prontas)
| Componente próprio | Como se obtém | Uso |
|---|---|---|
| Mechanical Assembly | Create sequenced assembly OU metalurgia/pressa alternativa verificável | marco mecânico e peças |
| Digital Processor | alternativas Mekanism/MI/Oritech | AE2/RS avançados e marco digital |
| Pressure Alloy | liga e catalisador descoberto em ruína marinha OU rota equivalente em exploração | equipamentos de profundidade avançados |
| Aerospace Controller | processador, liga, energia/linha de montagem; todos disponíveis na Terra | primeiro foguete/infraestrutura |
| Lunar/Martian Sample | primeira expedição; depois receita de processamento e automação liberada | tiers seguintes e ligas espaciais |
| Quantum Core | componentes de AE2/MI/Mekanism + metal extraterrestre + processamento avançado | Draconic avançado |
| Ascension Core | produção automatizada, exploração de destinos, marco de boss, energia e integração tecnológica | objetivo final original |

Não usar nomes/IDs acima como registro real sem implementar. Quantidades inicialmente pequenas/médias, escaladas via playtest. Alternativas de rota precisam ter custo/utilidade semelhantes. Não exigir tecnologia avançada para fabricar o primeiro item que a desbloqueia. Não bloquear primeiro foguete com minérios de planeta que ele acessa; não exigir submarino profundo para fabricar o primeiro casco. Não obrigar Project Genesis/magia inteira para tech.

## Interações
- Create deve ser relevante: montagem, transporte, peças, fabricação aeroespacial e logística, não apenas máquinas iniciais. Permitir FE/SU via addons definidos, sem conversão gratuita infinita.
- Mekanism química/nuclear; MI produção em escala; Oritech tecnologia futurista; IE aço e multiblocos; PneumaticCraft pressão; IF recursos; AE2/RS logística/autocrafting; Draconic energia/equipamentos. Usar balanceamento específico em vez de receita que exige todos.
- Ad Astra: Planets declara recipes opcionais Create, Mekanism, IE, MI, Ender IO, PneumaticCraft, IF, Bees, Mystical Agriculture, Productive Metalworks, Replication, AE2/Apotheosis etc. Auditar cada uma; integração nativa não é necessariamente balanceada para este pack.
- Restringir mapeamento EMC, sementes/abelhas, mineração digital/laser e replicação antes de descoberta legítima. Garantir alternativas se o loot não aparecer (mapa/locator/quest repetível/rota de exploração equivalente).
- Dungeons, bosses e expedições entregam amostras, projetos e catalisadores; loot coerente, sem máquinas endgame precoces. Itens de equipamento antecipado podem ficar guardados; não remover do inventário.
- Decoração comum e construções não recebem gates artificiais. Bibliotecas de schematic usam materiais existentes. Veículos com payload pesado não presumem funcionamento de toda máquina.

## Verificação
Gerar índice de ingresso/saída de receitas, ausência de referências inválidas, ciclos e duplicações, rotas alternativas reais e recipe viewer. Testar recipes prioritárias nas máquinas, não apenas craft grid; mudanças de tags/EMC reavaliadas após reload/restart. Testar crafting automatizado e não usar bypass por máquina externa. Incluir relatório de mudanças e rationale por categoria.

## Fase 18 — receitas novas
Nenhuma receita nativa foi removida. As sete rotas são alternativas, sem catalisador e sem ganho sobre a rota nativa.

| ID | Entrada → saída | Script |
|---|---|---|
| `ascension:p18_hdpe_from_ethylene` | etileno (TFMG), oxigênio e Substrate → HDPE Pellet | `05_ascension_phase18_petroleum.js` |
| `ascension:p18_mi_rubber_from_petroleum` | borracha TFMG → folha de borracha MI | `05_ascension_phase18_petroleum.js` |
| `ascension:p18_electron_tube_silicon` | vidro, silício, redstone e chapa de ferro → 2 Electron Tubes | `06_ascension_phase18_research.js` |
| `ascension:p18_peripheral_casing_polymer` | aço, chapa de plástico e circuito básico do Mekanism → 2 Peripheral Casings | `06_ascension_phase18_research.js` |
| `ascension:p18_storage_disc_batch` | ferro, chapa de plástico e circuito do Jurassic Reborn → 4 Storage Discs | `06_ascension_phase18_research.js` |
| `ascension:p18_sturdy_sheet_steel` | pó de obsidiana e chapa de aço, aquecidos → Sturdy Sheet | `06_ascension_phase18_research.js` |
| `ascension:p18_polymer_resin_ethanol` | areia e 250 mB de etanol, aquecidos → Polymer Resin | `06_ascension_phase18_research.js` |

Quantidades e comparação de custo: `PETROCHEMISTRY.md` e `RESEARCH.md`. Há ainda 8 receitas de cortador de pedra (`p18_doc_*`) que copiam a primeira pista de cada organização.
