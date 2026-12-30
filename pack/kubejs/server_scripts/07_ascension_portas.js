// Project Ascension — Portas metálicas que abrem na mão.
// O mcw-doors cria estas portas como porta de ferro: só abrem com redstone. As construções usam centenas delas sem botão.
// A lista fica só em kubejs/config/ascension_portas.json, que o conferidor de estruturas também lê.
//
// - Proteção: o FTB Chunks cancela o clique antes (prioridade HIGH) e um clique cancelado não chega aqui.
// - Bloco na mão, ou agachado com qualquer item: segue o jogo normal e coloca o bloco.
// - O cliente não sabe que a porta abriu e ainda manda, do mesmo clique, o uso do item e a outra mão. Cada resto é barrado uma vez.

const PORTA_BLOCK_ITEM = Java.loadClass("net.minecraft.world.item.BlockItem");
const portaCliques = {}; // jogador -> { tick, restos: mão -> ainda falta chegar o uso do item }

function portaCliqueRecente(player) {
  const clique = portaCliques[player.getStringUuid()];
  return clique && player.server.getTickCount() - clique.tick <= 2 ? clique : null;
}

function portaClique(event) {
  const player = event.player;
  if (event.hand.name() != "MAIN_HAND") {
    if (portaCliqueRecente(player)) {
      player.containerMenu.sendAllDataToRemote();
      event.cancel();
    }
    return;
  }
  const item = player.getMainHandItem();
  if (player.isSpectator() || item.getItem() instanceof PORTA_BLOCK_ITEM) return;
  if (player.isSecondaryUseActive() && !(item.isEmpty() && player.getOffhandItem().isEmpty())) return;

  const estado = event.block.blockState;
  // Sem autor, o som também chega a quem clicou. A outra metade acompanha pela atualização de forma do próprio jogo.
  estado.getBlock().setOpen(null, event.level, estado, event.block.pos, event.block.properties.open != "true");
  portaCliques[player.getStringUuid()] = {
    tick: player.server.getTickCount(),
    restos: { MAIN_HAND: !item.isEmpty(), OFF_HAND: !player.getOffhandItem().isEmpty() },
  };
  player.swing(event.hand, true);
  if (!item.isEmpty()) player.containerMenu.sendAllDataToRemote();
  event.cancel();
}

JsonIO.read("kubejs/config/ascension_portas.json").abrem_na_mao.forEach((id) => BlockEvents.rightClicked(id, portaClique));

ItemEvents.rightClicked((event) => {
  const clique = portaCliqueRecente(event.player);
  const mao = event.hand.name();
  if (!clique || !clique.restos[mao]) return;
  clique.restos[mao] = false;
  event.player.containerMenu.sendAllDataToRemote();
  event.cancel();
});

PlayerEvents.loggedOut((event) => {
  delete portaCliques[event.player.getStringUuid()];
});
