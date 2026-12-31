// Project Ascension: libera a cópia em RAM das pinturas, só no cliente.
// Depois de ir para a placa de vídeo, o jogo ainda guarda os pixels de cada pintura na memória.
// Pinturas paradas nunca são lidas de novo (o desenho usa só a posição no atlas); as animadas são,
// então ficam como estão. Uma recarga de recursos relê tudo do disco.
// Se algo falhar, o jogo segue como antes. Para desligar, apague este arquivo.
// Medições em docs/ram-resultado.md.

const liberaPinturas = (event) => {
  try {
    const atlas = event.getAtlas();
    if (atlas.location().toString() !== "minecraft:textures/atlas/paintings.png") return;
    const Campos = Java.loadClass("org.apache.commons.lang3.reflect.FieldUtils");
    const conta = { pinturas: 0, pixels: 0 };
    atlas.getTextures().values().forEach((sprite) => {
      const conteudo = sprite.contents();
      if (Campos.readField(conteudo, "animatedTexture", true) !== null) return;
      if (conteudo.name().toString() === "minecraft:missingno") return;
      conta.pinturas++;
      conta.pixels += conteudo.width() * conteudo.height();
      conteudo.close();
    });
    console.info(`[Project Ascension] Pinturas: ${conta.pinturas} cópias em RAM liberadas, ${Math.round(conta.pixels * 4 / 1048576)} MiB.`);
  } catch (erro) {
    console.warn(`[Project Ascension] Atalho ignorado (pinturas): ${erro}`);
  }
};
NativeEvents.onEvent("lowest", "net.neoforged.neoforge.client.event.TextureAtlasStitchedEvent", liberaPinturas);
