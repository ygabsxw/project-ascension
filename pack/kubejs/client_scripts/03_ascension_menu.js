// Gerado por tools/generate_menu.py. Não edite à mão.
// Esconde no menu inicial os botões de outros mods, fora do desenho aprovado. As opções continuam em Mods.
const botoesDeFora = [
  "com.simibubi.create.infrastructure.gui.OpenCreateMenuButton",
  "ace.flight.neoforge.client.FlightConfigMenuButton",
  "com.maxenonyme.createsubmarine.submarine.client.DeepSeasMenuButton",
  "com.ad_astranautics.core.client.notice.AlphaNoticeTitleButtonHandler$WarningIconButton",
  "net.mehvahdjukaar.supplementaries.client.screens.ConfigButton",
];
const TelaInicial = Java.loadClass("net.minecraft.client.gui.screens.TitleScreen");
const estado = { falhou: false };
// O KubeJS não expõe getClass; o texto padrão do objeto começa pelo nome da classe.
// O Rhino não aceita const dentro de try, então o trabalho fica em uma função.
const esconde = (tela) => tela.children().forEach((peca) => {
  if (botoesDeFora.indexOf(String(peca).split("@")[0]) >= 0) peca.visible = false;
});
NativeEvents.onEvent("net.neoforged.neoforge.client.event.ScreenEvent$Render$Pre", (event) => {
  if (estado.falhou) return;
  // Um erro neste evento derruba o jogo: na primeira falha o script desiste e os botões voltam a aparecer.
  try {
    if (event.getScreen() instanceof TelaInicial) esconde(event.getScreen());
  } catch (erro) {
    estado.falhou = true;
    console.warn(`[Project Ascension] Botões de outros mods visíveis no menu: ${erro}`);
  }
});
