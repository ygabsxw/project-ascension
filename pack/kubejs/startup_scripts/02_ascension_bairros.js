// Apenas os dois acabamentos de geração em chunks FULL novos do Overworld.
// LevelChunkMixin do Sable 2.0.7 intercepta LevelChunk.setBlockState e pode
// pedir geração vizinha. A seção atualiza a paleta e os contadores locais.
// Não usar para fluidos, entidades de bloco ou blocos que precisem de onPlace.
const bairroSecao = Java.loadClass('net.minecraft.core.SectionPos')
const bairroTipos = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types')
const bairroMapas = [bairroTipos.MOTION_BLOCKING, bairroTipos.MOTION_BLOCKING_NO_LEAVES,
  bairroTipos.OCEAN_FLOOR, bairroTipos.WORLD_SURFACE]

// let dentro das arrows: no Rhino, const em função chamada várias vezes não é confiável.
// Preparar uma vez por fatia da fila. Nunca reter o chunk entre ticks.
global.ascensionEditorBairro = (chunk, fonte) => {
  let mapas = []
  for (let i=0; i<bairroMapas.length; i++) {
    if (!chunk.hasPrimedHeightmap(bairroMapas[i])) return null
    mapas.push(chunk.getOrCreateHeightmapUnprimed(bairroMapas[i]))
  }
  let luz = fonte.getLightEngine(), ceu = chunk.getSkyLightSources()
  let x0 = chunk.getPos().getMinBlockX(), z0 = chunk.getPos().getMinBlockZ()
  return (pos, estado) => {
    let x = pos.getX()-x0, y = pos.getY(), z = pos.getZ()-z0
    if (x<0 || x>15 || z<0 || z>15 || y<chunk.getMinBuildHeight() || y>=chunk.getMaxBuildHeight()) return false
    let secao = chunk.getSection(chunk.getSectionIndex(y))
    let vazia = secao.hasOnlyAir()
    secao.setBlockState(x, y & 15, z, estado)
    chunk.setUnsaved(true)
    for (let j=0; j<mapas.length; j++) mapas[j].update(x, y, z, estado)
    if (vazia !== secao.hasOnlyAir()) luz.updateSectionStatus(bairroSecao.of(pos), !vazia)
    ceu.update(chunk, x, y, z)
    luz.checkBlock(pos)
    fonte.blockChanged(pos)
    return true
  }
}
