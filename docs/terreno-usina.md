# Usina nuclear: ajuste ao terreno (piloto para aprovação)

Só a usina nuclear recebeu o ajuste. O estilo da variante A precisa ser aprovado antes de ir para outras construções. Sem teste no jogo ou em servidor.

## O que mudou

- `terrain_adaptation` saiu de `beard_thin` para `none`. O beard aplaina o terreno no retângulo da caixa. A altura de início passou de -3 para -10, por causa das oito camadas de fundação.
- A variante A é o mesmo desenho de antes, [repartido em 22 peças](../tools/structures_p12/usina_terreno.py). A contenção é a raiz. Ruas e trilhas são `terrain_matching`. Torres, turbina, captação, controle, diesel, tanques, administração, guarita, estacionamento e descontaminação ganham a altura do terreno no ponto de ligação. Combustível acompanha a contenção e a subestação acompanha a turbina, por causa dos tubos e da fiação.
- Fora dos prédios a peça não coloca nem apaga blocos. Cada prédio tem piso de borda irregular, fundação própria e talude.
- A cerca externa saiu. Ficaram o portão e trechos soltos na subestação. O canal virou uma bacia fechada com comportas. As pontas das ruas se desfazem em cascalho e terra.
- Ônibus e caminhão saíram da rua para pátios, para o relevo não os entortar.
- A variante B divide a mesma configuração. Recebeu o mínimo para não piorar sem o beard: peça única com fundação, rio fechado e cerca aberta. Ela ainda não está no estilo novo.

Os 19 baús e 2 barris com loot das duas variantes, com as mesmas tabelas, as portas, as placas, os estandartes e as carcaças de turbina foram preservados, com contagem comparada ao modelo anterior. O encaixe de centro segue na mesma coluna. A geração falha se o recorte perder um baú ou uma porta. ID da construção, espaçamento, separação, salt, biomas e missões não mudaram.

## Medidas da prévia (simulação)

| Medida | Plano antes → depois | Inclinado antes → depois |
|---|---|---|
| Maior degrau visível no chão | 1 → 1 | 2 → 5 |
| Terreno natural removido (blocos) | 33.854 → 81 | 75.179 → 2.512 |
| Portas com menos de dois lados livres, de 28 | 2 → 1 | 2 → 1 |
| Terreno acima do piso, no lado alto | | até 10 no depois |

O relevo é sintético e o `beard_thin` do "antes" é uma aproximação. O inclinado sobe cerca de 20 blocos de um lado ao outro. Nele, o lado alto dos prédios grandes fica encostado ou enterrado no morro. Tubos entre peças de alturas diferentes ficam desencontrados, como se tivessem rompido.

```console
python tools/generate_structures.py --only abandoned_nuclear_plant
python tools/previa_terreno.py
python tools/audit_scenarios.py
python tools/audit_structures.py
```

As imagens vão para `project-ascension-temporario/imagens`, fora do repositório.

## Para valer em um servidor

Com o servidor parado e com backup, copiar de `pack/kubejs/data/ascension/`: os `structure/abandoned_nuclear_plant_*.nbt`, a pasta `worldgen/template_pool/abandoned_nuclear_plant/` e `worldgen/structure/abandoned_nuclear_plant.json`. Só área nova muda. O cliente em multiplayer não precisa de nada. Não aplicar antes da aprovação do estilo.
