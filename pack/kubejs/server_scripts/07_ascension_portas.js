// Project Ascension — Portas metálicas que abrem na mão.
// O mcw-doors cria estas portas como porta de ferro: só abrem com redstone. As construções usam centenas delas sem botão.
// A lista fica só em kubejs/config/ascension_portas.json, que o conferidor de estruturas também lê.
//
// - Proteção: o FTB Chunks cancela o clique antes (prioridade HIGH) e um clique cancelado não chega aqui.
// - Bloco na mão, ou agachado com qualquer item: segue o jogo normal e coloca o bloco.
// - O cliente não sabe que a porta abriu e ainda manda o uso do item e a outra mão. Esse resto do mesmo clique é barrado.

const PORTA_BLOCK_ITEM = Java.loadClass("net.minecraft.world.item.BlockItem");
const portaUltimoClique = {};

function portaAcabouDeAbrir(player) {
  const antes = portaUltimoClique[player.getStringUUID()];
  const passou = antes === undefined ? 99 : player.server.tickCount - antes;
  return passou >= 0 && passou <= 2;
}

function portaClique(event) {
  const player = event.player;
  if (event.hand.name() != "MAIN_HAND") {
    if (portaAcabouDeAbrir(player)) {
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
  portaUltimoClique[player.getStringUUID()] = player.server.tickCount;
  player.swing(event.hand, true);
  if (!item.isEmpty()) player.containerMenu.sendAllDataToRemote();
  event.cancel();
}

JsonIO.read("kubejs/config/ascension_portas.json").abrem_na_mao.forEach((id) => BlockEvents.rightClicked(id, portaClique));

ItemEvents.rightClicked((event) => {
  if (portaAcabouDeAbrir(event.player)) {
    event.player.containerMenu.sendAllDataToRemote();
    event.cancel();
  }
});
