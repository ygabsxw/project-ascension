# Equipamento e oficina · Fase 21

A [matriz de peças](F21_GEAR.csv) cruza os perfis de `Gear` e `Modules`, o catálogo gerado e as 80 linhas de [EQUIPMENT.csv](EQUIPMENT.csv). A coluna de módulos lista opções **individuais** no namespace `ascensioncore`, em peça nova, sem afixo ou encantamento e com Ad Astra instalado. São 861 combinações aceitas entre 2.480 pares possíveis. A capacidade na linha limita o conjunto simultâneo. Consulte [MODULES.csv](MODULES.csv) para insumos, pontos, FE por ação e evolução, e [RECIPES.csv](RECIPES.csv) para ingredientes. A durabilidade-base é o valor de registro mesmo nas peças inquebráveis. A velocidade de ferramenta indica a mineração em bloco adequado.

## Escolhas de equipamento

| Família | Pontos do traje | Motivo para conservar |
|---|---:|---|
| Ascêndio | 4 | Picareta com bônus de 25% na rocha profunda. Velocidade I e Reserva cabem juntas. |
| Abissal | 4 | Capacete com bônus de fôlego e Respiração aquática em um encaixe. O peitoral e a picareta aceleram a mineração submersa. |
| Lunar | 4 | O peitoral consome o oxigênio real do tanque de 2.400 mB com traje pressurizado. Suporte à vida reduz o consumo no vácuo e usa FE. O primeiro acesso usa o traje nativo. |
| Solar | 5 | Picareta para basalto e rochas quentes, espada contra alvos incendiados. O peitoral tem mitigação térmica própria. |
| Criogênica | 5 | Bônus de 40% em gelo ou neve, botas para neve fofa e lentidão da espada em criaturas elegíveis. |
| Interplanetária | 6 | Reparo natural e escavação em área na broca e escavadeira. O peitoral aceita Voo assistido ou Escudo I. |
| Vazio | 7 | Alcance adicional e reparo natural, com quatro pontos por ferramenta. |
| Astral | 8 | Proteção contra desgaste desde a fabricação e área 5×5 com módulo. A espada recebe bônus contra alvos do End definidos na tag. |
| Ascensão | 12 | Três pontos por peça. No peitoral, escolha Escudo II, Voo orbital ou Síntese. A multiferramenta de oito pontos permite combinar área ampla, filtro, coleta, fundição e Fortuna II. |

A armadura básica continua protegendo sem carga. Vazio e Interplanetária pagam 240 FE por ponto de reparo a cada segundo, antes da Eficiência. Só atuam na mão principal ou vestidas. Indestrutibilidade custa um ponto e mantém o dano anterior durante o uso. Desativá-la ou retirá-la devolve o desgaste. O traje Solar completo e o Criogênico completo têm tags distintas para calor e frio no Ad Astra. Nenhum deles fornece o tanque Lunar. Use proteção e oxigênio nativos nas primeiras expedições.

Os comparativos da [V3](EQUIPMENT.md) continuam úteis porque os atributos físicos e a arte foram preservados. A velocidade-base de Ascêndio é 9,5 frente a 9 da netherita. Solar e Criogênica oferecem 2.360 e 2.040 usos, perto dos 2.031 da netherita e abaixo dos 4.500 lunares. Medir desgaste até o primeiro retorno de Vênus e Glacio antes de recalibrar. Silent Gear varia por peças, MekaSuit depende de energia, Draconic oferece escudos e coleta extrema e Infinity tem alcance maior. O Core mantém os nichos locais e o custo por uso. Não há medição comparativa de tempo de combate nesta matriz.

## Mudanças funcionais

* **Escudo.** Uma segunda peça carregada não reinicia a reserva após um golpe. O servidor considera tanto a dívida da peça quanto a do usuário, usando a maior. Escudo I absorve até 35% com seis pontos e Escudo II até 45% com dez. Cada ponto usado, arredondado para cima, custa 400 FE antes de Eficiência e retorna em 40 ticks. O tooltip informa a reserva da peça. Dano que ignora efeitos ou invulnerabilidade também ignora os campos naturais.
* **Persistência.** `ascensioncore:shield_recovery` continua na peça e também registra o prazo nos dados persistentes do jogador. `ascensioncore:flight_ticks` guarda o tempo de impulso até pousar. Dados ausentes começam zerados. A visão noturna do módulo é retirada na saída ou mudança de dimensão, com verificação da instância do efeito para preservar poções. O voo continua limitado ao Mundo Normal com voo permitido, espaço carregado, permissão do claim, corrida, visão para cima e energia. O impulso acaba em até 20 ou 120 ticks pagos. Não concede voo criativo.
* **Compatibilidade.** O afixo e a gema Radial do Apotheosis 8.9.1 podem iniciar quebras extras ao receber o evento de quebra. A estação recusa Área nessa combinação. Se Radial entrar depois, o módulo fica suspenso e recuperável. A seleção ativa de Ultimine ainda bloqueia o corte. A ferramenta precisa continuar na mão principal. O filtro só atua no corte do Core.
* **Serviço.** A estação também valida vida e dimensão. Reativar um módulo exige compatibilidade atual. Conflitos externos aparecem no tooltip da peça. Uma versão ou encaixe desconhecido preserva os dados, bloqueia o serviço e suspende a ativação modular. Reserva desligada ou retirada conserva até o novo teto de carga.
* **Energia.** O anel e a Síntese transferem exatamente o saldo aceito, sem desconto de Eficiência no débito. Custos inválidos são rejeitados. O salto verifica o custo líquido antes de se mover. Escudo, Voo e Síntese disputam pontos e carga do peitoral.

## Evidência e roteiro de regressão

A matriz estática cobre os 80 modelos e arquivos de receita. As classes modificadas e a sonda foram compiladas isoladamente com `javac --release 21`. Para o resultado de execução no perfil de teste, consulte [o registro da fase](PROGRESS_F21_GPT.md). O ensaio `f20test industry` inclui a matriz de encaixe e retirada, escudo entre dois jogadores simulados, componente desconhecido, desgaste sem FE, encantamento, reparo com 239 e 240 FE e o afixo Radial real aplicado a uma cópia técnica. `f20test drill` cobre a estação, o claim e os 25 alvos. Preserve o mundo do ensaio para a retomada indicada em [INDUSTRY.md](INDUSTRY.md).

Antes de liberar, confirmar em cópia privada com duas contas a gema Radial, excesso de drops no inventário cheio, logout e troca de dimensão com visão e poções, troca de peitoral após o golpe, reconexão no ar, transferência de módulos e concorrência na estação. Conferir a proteção de atmosfera na viagem real, inclusive o retorno após gastar FE e O₂. O ensaio sintético não comprova essas condições de partida.
