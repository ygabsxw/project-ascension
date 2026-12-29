# Catálogo de mods candidatos

**Não é manifesto nem garantia de instalação.** Prioridade P0 = núcleo desejado (pode bloquear release se ausente); P1 = recomendado; P2 = opcional/experimental. “Encontrado” significa arquivo/página da plataforma consultado, não que todos funcionem juntos. Antes de instalar, resolver dependências, versão/loader, lados, licença e incompatibilidades conforme COMPATIBILITY.md. Bibliotecas contam na meta 350–500; não incluir duplicatas só para atingir número.

## Núcleo e infraestrutura (P0)
- NeoForge 21.1.x, Java 21; Minecraft 1.21.1.
- Create 6.x (versão exigida pelos addons); Create Aeronautics 1.3.3+mc1.21.1 (candidato encontrado); Sable 2.0.7 (candidato, não presumir par válido); Simulated e Offroad são seções do Aeronautics, verificar empacotamento real para evitar duplicar IDs.
- FTB Library, FTB Teams, FTB Chunks, FTB Quests, FTB Ultimine, FTB XMod Compat e dependências; Chapters (Game Stages for NeoForge); KubeJS, Rhino e integrações Create/Mekanism quando compatíveis; datapacks, JEI, Jade. FTB Essentials P1.
- AllTheOres/Almost Unified (escolher estratégia de materiais e tags; não duplicar geração sem motivo); Polymorph; Curios; bibliotecas conforme manifestos (GeckoLib, Resourceful Lib/Config, Common Storage Lib, Architectury, Patchouli, etc. somente quando exigidas).
- Distant Horizons (P0 visual desejado; 3.5.0 e 3.4.1 release encontrados), Sodium par compatível, Separate Sable Render Distance/SSRD (P1 forte; resolver em conjunto, não assumir 3.5.0 + SSRD 2.1.1). Sem shaders por padrão.

## Engenharia Create
| Subgrupo | Candidatos |
|---|---|
| P0 | Create, Aeronautics/Sable, Deep Seas (3.4.8 release encontrada; submarinos e barcos), Steam 'n' Rails (1.8.0 C6 encontrado, changelog menciona alpha; validar), The Factory Must Grow (1.2.0 release), Diesel Generators (1.3.16), Crafts & Additions |
| P1 | New Age, Connected, Enchantment Industry, Big Cannons, Copycats+, Design n' Decor, Deco, Slice & Dice, Garnished, Ultimate Factory, Power Loader, Transmission, Jetpack, Stuff & Additions, Gadgets & Gizmos, Rechiseled: Create |
| P2 | Propulsion, Flight Control, Aero Reformation, Aero Cables, Aeroworks, add-ons de física adicionais (somente se arquivos atuais confirmados); Create Cosmonautics (26.12.310 candidato atualizado; sem ponte Ad Astra confirmada); Aeronauten alpha e outros foguetes adiados |
| Compat | Aeronautics: Claims, Aeronautics: Compatibility, Oritech Sable Compat, SSRD. Saero se usar Xaero e se compatível. |

Unificar óleo/diesel/combustíveis, aço, placas e pressões; não presumir que todos os motores e máquinas funcionam em sub-levels.

## Tech, máquinas, energia, logística
| Prioridade | Candidatos |
|---|---|
| P0 | Mekanism + Generators + Tools + Additions; Modern Industrialization; Oritech; Immersive Engineering; Industrial Foregoing; PneumaticCraft: Repressurized; Ender IO (8.2.15-beta); AE2; Powah; Extreme Reactors; Draconic Evolution (3.1.4.633 beta + Brandon's Core/CodeChicken Lib conforme manifestos); ProjectE (PE1.1.0); Re:Avaritia |
| P1 | Mekanism More Machine (avaliar receitas redundantes), Extended Industrialization, Actually Additions (1.3.26 beta), Just Dire Things, Refined Storage + add-ons, Extended AE, Advanced AE, Functional Storage, Sophisticated Storage, Sophisticated Backpacks, Pipez, LaserIO, Modular Routers, XNet, Flux Networks, Super Factory Manager, Integrated Dynamics + Crafting/Tunnels/Terminals, CC: Tweaked + Advanced Peripherals, RFTools Builder, QuarryPlus, Productive Metalworks, Replication, Hostile Neural Networks, Productive Bees, Mystical Agriculture + Mystical Agradditions, Silent Gear |
| P2 | Advanced Generators (port não oficial 1.21.1, redundante), Bigger Reactors, Modular Powersuits, ExtraStorage, Industrial Foregoing add-ons, RFTools outros módulos, ProjectE Integration (8.3.1 encontrado; só se controle EMC mantido), ProjectE add-ons (não incluir aceleração exorbitante indiscriminadamente) |

## Espaço e oceanos
- P0: Ad Astra 1.16.26 + Ad Astra: Planets 1.0.1 (exige Ad Astra 1.16.26+), Create Deep Seas, YUNG's Better Ocean Monuments, When Dungeons Arise: Seven Seas, Hybrid Aquatic.
- P1: Underwater Village, Deeper Oceans, Aquaculture 2, Upgrade Aquatic; avaliar integração de profundidade e worldgen. Deep Seas inclui mecânicas próprias de oxigênio/pressão e possui sistema abissal conforme versão. Não pressupor compatibilidade com todos os biomas.
- P2: Create Cosmonautics, Advanced Rocketry: Beyond, Stellaris, Ad Astra Per Spatium e outros addons apenas se arquivo 1.21.1 e necessidade real. Escolher Ad Astra como principal; evitar sistemas espaciais duplicados. Aeronauten alpha adiado.

## Genética, fauna e natureza
- P0: Jurassic Reborn 1.4.2 release de 1.21.1 NeoForge; uma campanha original de engenharia genética. Jurassic Revived beta é reserva, não instalar os dois por padrão. MineJurassic: Hammond's Legacy é decoração complementar, não substituto do sistema genético; verificar termos. Unusual Prehistory 2 reserva.
- P1: Alex's Mobs e Alex's Caves (ports comunitários 1.21.1, Citadel port, addon de cooperação Sable), Ice and Fire port comunitário, Naturalist, Hybrid Aquatic, Aquaculture 2; Wings/animais só se complementares sem duplicação excessiva.
- P1/P2: Regions Unexplored, Biomes O' Plenty, Terralith (datapack ou arquivo NeoForge correto), Deeper Oceans, Incendium, Nullscape, Serene Seasons, Dynamic Trees (somente com addons de madeira/biomas adequados). Escolher combinação coerente, não instalar três worldgens principais automaticamente.
- Agricultura/comida: Farmer's Delight e addons, Let's Do: Vinery, Meadow, HerbalBrews, BloomingNature, Slice & Dice, Garnished, Productive Bees, Mystical Agriculture; limitar duplicatas e lag de entidades.

## Magia, bosses e exploração terrestre
P1: Ars Nouveau e addons (Ars Elemental, etc.), Iron's Spells 'n Spellbooks, Occultism, Forbidden & Arcanus, EvilCraft, Mahou Tsukai, Neo Vitae (alternativa Blood Magic), Botania Revived (port 3.0.3 release identificado), Apotheosis, Artifacts, Relics.
P1: Twilight Forest, Aether, L'Ender's Cataclysm, Mowzie's Mobs, Deeper and Darker, Ice and Fire; When Dungeons Arise, Dungeons and Taverns, Dungeon Crawl, coleção YUNG's Better (Mineshafts, Dungeons, Strongholds, etc.), Repurposed Structures; The Lost Cities (perfil raro no Overworld ou dimensão dedicada conforme testes), MineColonies opcional, Mining Dimension opcional com recursos restritos. Lootr.
P2: outros mods de dimensão e estruturas só se conteúdo distinto, geração segura e integração de loot.

## Decoração / construção (P1 salvo riscos)
MrCrayfish's Furniture: Refurbished; Handcrafted; Another Furniture; Supplementaries; Beautify; Cluttered; Chipped; FramedBlocks; Rechiseled; Decorative Blocks; Amendments; Every Compat; Factory Blocks; SecurityCraft; Building Gadgets 2; Construction Wand (ou alternativa 1.21.1). Coleção Macaw's: Roofs, Bridges, Doors, Windows, Furniture, Lights and Lamps, Fences and Walls, Paths and Pavings, Stairs, Trapdoors, Paintings, Holidays (selecionar versões reais). Create Deco/Design n' Decor/Copycats+ / Rechiseled: Create. LittleTiles P2 (risco em veículos), Let's Do decorativo. Schematicannon + biblioteca original de schematics. Sem bloqueio de era para itens cosméticos.

## Qualidade de vida, ambiência e performance
P1: Waystones (interdimensional tardio), Corpse ou equivalente, Xaero's Minimap/World Map ou mapa único compatível, Nature's Compass, Explorer's Compass, Mouse Tweaks, Controlling, Simple Voice Chat, Jade + complementos, JEI + Just Enough Mekanism Multiblocks, AppleSkin, Lootr, Sophisticated Backpacks/Storage. AmbientSounds, Sound Physics Remastered, Falling Leaves, Particular, Visuality, Snow! Real Magic!, FancyMenu (branding original).
Performance: ModernFix, FerriteCore, ImmediatelyFast, Entity Culling, Spark, Sodium, Lithium/alternativas apenas se arquivo compatível, Chunky opcional, All The Leaks ou equivalentes se comprovado. DH/SSRD ver PERFORMANCE.md. Evitar OptiFine, múltiplos renderizadores/LOD e mods de otimização sobrepostos; Iris opcional experimental.

## Exclusões explícitas
GregTech CEu Modern (complexidade/redundância); Thermal Expansion original (sem 1.21.1 identificado); Create: Astral (modpack Fabric 1.18.2, referência apenas); Botania original (sem versão alvo, avaliar Revived); Fossils and Archeology Revival (1.20.1 encontrado, usar Jurassic Reborn); Jurassic Revived por padrão (reserva); ports/alphas não aprovados; arquivos de ATM não redistribuídos.

## Entregável operacional
Criar catálogo machine-readable com: nome, projeto/slug/ID exatos, fonte, versão, loader, MC, dependências obrigatórias/opcionais, lado, licença, hash, prioridade, estado (candidate/resolved/installed/verified/rejected), motivo. Lock cliente e servidor; IDs de receita/máquina extraídos do jogo real; relatório de candidatos rejeitados e alternativa. Não usar IDs/versões presumidos deste catálogo como lock final.
