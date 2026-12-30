# Petróleo e petroquímica (Fase 18.1)

Os números vêm das receitas nos JARs do lock. Nada aqui é exigido pela campanha: nenhuma das dez eras, nenhum foguete e nenhuma energia depende de petróleo.

## De onde vem o óleo

| Mod | Fonte | Como localizar | Como extrair |
|---|---|---|---|
| Diesel Generators | Reserva invisível por chunk. Biomas favorecidos: savana, deserto, badlands, planície e todos os oceanos vanilla | `oil_scanner`, clique direito em cada chunk | Coluna reta de tubo até a rocha-mãe, `pumpjack_hole` e pumpjack montado |
| TFMG | Bloco `oil_deposit` junto da rocha-mãe (1 tentativa a cada 4 chunks); poço exposto raro em biomas de deserto (1 em 500) | `surface_scanner`: 25 chunks em volta | `industrial_pipe` do depósito à base e pumpjack de aço |
| PneumaticCraft | Lagos na superfície (1 em 25) e no subsolo, a partir do Y 0 (1 em 6) | Exploração | `gas_lift` com `drill_pipe` |
| Ad Astra | Estrutura `ad_astra:oil_well`, no oceano | Explorer's Compass | Balde ou bomba |
| Oritech | Nascentes (1 em 350; mais comuns no deserto) | Exploração | `pump_block` |
| Modern Industrialization | Não usa depósito | — | `oil_drilling_rig`: 500 mB por ciclo de 200 ticks, 8 EU/t, broca de alumínio com 4% de chance de gastar |
| Industrial Foregoing | Laser de fluido em oceano ou deserto, Y 20 a 60 | — | `fluid_laser_base` com lente preta ou cinza, 50 mB por operação |

As chances são filtros de geração por chunk. O mundo real varia com bioma e altura. **Reservas marítimas já existem** no Diesel Generators, no Ad Astra e no TFMG; nenhuma geração nova foi criada.

## Refino

| Refinaria | Entrada | Saídas (mB) | Condição |
|---|---|---|---|
| Diesel Generators | 100 óleo | 50 diesel, 50 gasolina | aquecido |
| Diesel Generators | 100 óleo | 75 diesel, 75 gasolina | superaquecido (Blaze Cake) |
| TFMG, torre completa | 340 óleo | 120 pesado, 60 diesel, 30 querosene, 10 nafta, 60 gasolina, 60 GLP | calor sob os tanques |
| TFMG, leve | 200 óleo | 150 pesado, 45 diesel, 5 gasolina | menos saídas |
| TFMG, reprocesso | 200 pesado | 100 pesado, 50 diesel, 25 lubrificante, 20 querosene, 5 nafta | torre completa |
| PneumaticCraft, 4 saídas | 10 óleo | 2 diesel, 3 querosene, 3 gasolina, 2 GLP | 373 K ou mais |
| PneumaticCraft, 2 saídas | 10 óleo | 4 diesel, 2 GLP | 373 K ou mais |
| Modern Industrialization | 1.000 óleo | 500 leve, 200 pesado, 300 nafta, todos sulfurosos | torre, 36 EU/t |
| Oritech | 1.000 óleo | 500 pesado, 250 nafta, 250 ácido sulfúrico | 2 módulos |
| Oritech, com catalisador | 1.000 óleo | 500 diesel, 500 nafta, 500 ácido sulfúrico | 2 módulos e Clay Catalyst Beads |
| Ad Astra | 5 óleo | 5 Fuel | 30 FE |

O ganho de volume do Diesel Generators superaquecido e do Oritech com catalisador é nativo dos mods. Eles gastam Blaze Cake e catalisador, e nenhuma receita devolve óleo cru.

O PneumaticCraft ainda converte diesel → querosene → gasolina → GLP, com 80% de volume por passo (573 K, 2 bar). No MI, 12.000 mB de fração sulfurosa e 2.000 mB de hidrogênio dão 12.000 mB limpos e 2.000 mB de ácido.

## Química

| Produto | Rota de petróleo | Rota sem petróleo |
|---|---|---|
| Plástico TFMG | 500 nafta → 250 etileno + 250 propileno → 500 plástico líquido; 90 mB por chapa | — |
| Plástico PneumaticCraft | 100 GLP + 1 carvão → 1.000 mB (1 chapa) | 100 biodiesel + 1 carvão vegetal → 1.000 mB |
| Plástico Oritech | 100 nafta + areia → 2 resinas → 4 chapas | 100 biodiesel + areia → 1 resina; trigo ou biomassa → biopolímero → 1 chapa |
| Plástico Industrial Foregoing | — | látex → borracha seca → forno |
| HDPE (Mekanism) | **nova:** 50 etileno + 10 oxigênio + 1 Substrate → 1 pellet | nativa: 50 Ethene, mesmo custo |
| Borracha TFMG | 250 óleo pesado + 1 enxofre → 1 folha | — |
| Borracha MI | **nova:** 1 folha TFMG → 1 folha MI; nativa: borracha estireno-butadieno, 200 mB → 64 folhas | nativa: 100 óleo sintético + papel → 2 folhas |
| Lubrificante | 1.000 diesel + redstone → 1.000; ou reprocesso do óleo pesado | 1.000 biodiesel + redstone → 1.000 |
| Asfalto | 1.000 pesado → 1 betume → 16 misturas (32 com escória) | — |

## Motores e energia

- **Diesel Engine:** pelo valor de força do arquivo de combustível, diesel 6.144, gasolina e biodiesel 4.096, etanol e óleo vegetal 2.048. O modelo grande chega a 16.384 com diesel.
- **Fuel Generator (Oritech):** 100 mB duram 20 ticks (óleo cru), 40 (nafta ou óleo pesado), 80 (diesel) e 320 (combustível turbinado).
- **Modern Industrialization (EU por mB):** óleo 16, nafta 80, leve 160, pesado 240, diesel 400, diesel turbinado 800.
- **Diesel Generator (IE):** só biodiesel, biodiesel de alta cetanagem e creosoto.
- **Foguetes:** `ad_astra:fuel` aceita `c:fuel`, `c:diesel` e `c:biodiesel`. `rocketnautics:rocket_fuel` aceita diesel, gasolina, querosene, GLP, nafta, hidrogênio, napalm e lava.

## Integração adicionada

Arquivo: `pack/kubejs/server_scripts/05_ascension_phase18_petroleum.js`. Nenhuma receita nativa foi removida.

| Tag | O que entrou | Efeito |
|---|---|---|
| `c:oil` | óleo do Diesel Generators, TFMG, PneumaticCraft e MI | a refinaria e o gerador do Oritech aceitam |
| `c:crude_oil` | óleo do Ad Astra e do Oritech | torres do Diesel Generators, TFMG e PneumaticCraft aceitam |
| `c:heavy_oil` | óleo pesado do Oritech | torre, borracha e betume do TFMG aceitam |
| `c:lubricant` e `c:lubrication_oil` | os lubrificantes do TFMG, PneumaticCraft e MI | upgrades, brocas e potenciômetro |
| `c:plantoil` | óleo vegetal do MI | biodiesel do IE e motores |
| `c:ethanol` | bioetanol do Crafts & Additions | biodiesel do IE e química |
| `c:plastics`, `c:plates/plastic`, `pneumaticcraft:plastic_sheets` | chapas do TFMG, PneumaticCraft e Industrial Foregoing | uma chapa serve no lugar da outra |

**Por que não há laço:**

- Nenhuma receita que lê essas tags devolve óleo cru, plástico em quantidade maior ou etanol.
- O reprocesso de óleo pesado soma 200 mB de saída para 200 mB de entrada.
- `c:ethylene` **não** foi unido a `c:ethene`. A Rotary Condensentrator transformaria o etileno em combustível de alta densidade. A receita de HDPE só o transforma em plástico.
- O bioetanol do Mekanism ficou fora de `c:ethanol`, porque queima como químico, com balanço próprio.
- Nenhum valor de EMC foi criado.

## Comparação honesta

- **Começo barato:** Diesel Generators. Dois produtos, ferro e latão.
- **Mais subprodutos:** TFMG. Exige aço e mais espaço.
- **Sem procurar óleo:** MI. Exige energia, brocas e tratamento com hidrogênio.
- **Menos óleo por chapa de plástico:** Oritech.
- **Sem poço:** etanol e biodiesel. Mais área e tempo, sem limite de reserva.
- **Só energia:** solar, eólica, nuclear e fusão seguem viáveis. Petróleo compensa quando você também usa os subprodutos ou os veículos.

## Projetos e lugares

Schematics: `ascension_oil_well`, `ascension_oil_refinery`, `ascension_tank_farm`, `ascension_fuel_rail_terminal` e `ascension_oil_tanker`. A Refinaria Petroquímica e a Plataforma de Petróleo recebem máquinas recuperáveis do TFMG e do Diesel Generators só em chunks novos.

Quests: `petroleo_extracao_refino`, `petroleo_quimica_aplicacoes` e `petroleo_transporte_projetos`.

## Limites conhecidos

- As máquinas do MI pedem os fluidos do próprio MI. Óleo e diesel de fora não entram nelas.
- Um tanque não mistura fluidos de mods diferentes, mesmo quando estão na mesma tag.
- O óleo só some do mundo se o mod esgotar a reserva: confira no scanner antes de investir.

## Falta testar no jogo

1. Carga do script 05 e das duas receitas (o formato foi copiado da receita nativa e a sintaxe passou no Node).
2. Fluido em veículo físico, trem e navio: montar, mover, desmontar e reabrir o mundo. A quest manda testar com 1 balde.
3. Montagem dos cinco schematics e flutuação do navio-tanque.
4. Produção real de cada torre e consumo dos motores.
5. Localização de `ad_astra:oil_well` com o Explorer's Compass.
