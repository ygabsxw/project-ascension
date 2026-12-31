// O jigsaw projeta cada coluna separadamente. Só depois da decoração
// conhecemos as duas alturas reais, inclusive nas divisas de chunks.
const ruaPos = Java.loadClass('net.minecraft.core.BlockPos')
const ruaChunk = Java.loadClass('net.minecraft.world.level.ChunkPos')
const ruaInicio = Java.loadClass('net.minecraft.world.level.chunk.status.ChunkStatus').STRUCTURE_STARTS
const ruaAltura = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types').MOTION_BLOCKING_NO_LEAVES
const ruaBlocos = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries').BLOCK
const ruaRegistro = Java.loadClass('net.minecraft.core.registries.Registries').STRUCTURE
const ruaId = Java.loadClass('net.minecraft.resources.ResourceLocation').parse('ascension:residential_suburb')
const ruaDir = Java.loadClass('net.minecraft.core.Direction')
const ruaFace = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties').HORIZONTAL_FACING
const ruaEscada = Java.loadClass('net.minecraft.world.level.block.Blocks').LADDER.defaultBlockState()
const ruaLados = [[1, 0, ruaDir.WEST], [-1, 0, ruaDir.EAST], [0, 1, ruaDir.NORTH], [0, -1, ruaDir.SOUTH]]
const ruaEvento = Java.loadClass('net.neoforged.neoforge.event.level.ChunkEvent$Load')
let ruaFalhou = false
const ruaPisos = ['minecraft:gray_concrete', 'minecraft:white_concrete', 'minecraft:yellow_terracotta',
  'minecraft:gray_terracotta', 'minecraft:andesite', 'mcwpaths:andesite_running_bond']

function ruaLigar(chunk, fonte, caixas) {
  const x0 = chunk.getPos().getMinBlockX(), z0 = chunk.getPos().getMinBlockZ()
  const colunas = {}
  // Ler as quatro bordas, sem pedir carga nem escrever no vizinho.
  for (let i = 0; i < caixas.length; i++) {
    const c = caixas[i]
    for (let x = Math.max(c.minX(), x0-1); x <= Math.min(c.maxX(), x0+16); x++) {
      for (let z = Math.max(c.minZ(), z0-1); z <= Math.min(c.maxZ(), z0+16); z++) {
        const foraX = x < x0 || x >= x0+16, foraZ = z < z0 || z >= z0+16
        if (foraX && foraZ) continue
        const local = !foraX && !foraZ
        const parte = local ? chunk : fonte.getChunkForLighting(x >> 4, z >> 4)
        if (!parte) continue
        const y = parte.getHeight(ruaAltura, x, z)
        const piso = parte.getBlockState(new ruaPos(x, y, z))
        if (ruaPisos.indexOf(String(ruaBlocos.getKey(piso.getBlock()))) < 0) continue
        colunas[(x-x0+1)*18 + (z-z0+1)] = {x:x, y:y, z:z, parte:parte, local:local}
      }
    }
  }
  for (let chave in colunas) {
    const a = colunas[chave]
    if (!a.local) continue
    for (let i = 0; i < ruaLados.length; i++) {
      const lado = ruaLados[i], b = colunas[Number(chave) + 18*lado[0] + lado[1]]
      if (!b || b.y-a.y < 2 || b.y-a.y > 18) continue
      // Uma escada de serviço em cada três colunas, com apoio até o topo.
      // Em passagens estreitas, manter a última coluna do trecho.
      const lateral = lado[0] ? 1 : 18
      const prox = colunas[Number(chave)+lateral], alto = colunas[Number(chave)+lateral+18*lado[0]+lado[1]]
      if ((lado[0] ? a.z : a.x) % 3 && prox && alto && alto.y-prox.y >= 2) continue
      const degraus = []
      for (let y = a.y+1; y <= b.y; y++) {
        const p = new ruaPos(a.x, y, a.z), apoio = new ruaPos(b.x, y, b.z)
        if (!chunk.getBlockState(p).isAir() || !b.parte.getBlockState(apoio).isFaceSturdy(b.parte, apoio, lado[2])) break
        degraus.push(p)
      }
      if (degraus.length !== b.y-a.y || !chunk.getBlockState(new ruaPos(a.x,b.y+1,a.z)).isAir()) continue
      const escada = ruaEscada.setValue(ruaFace, lado[2])
      for (let j = 0; j < degraus.length; j++) chunk.setBlockState(degraus[j], escada, false)
      break
    }
  }
}

function ruaCarregar(event) {
  if (!event.isNewChunk() || event.getLevel().isClientSide()) return
  const chunk = event.getChunk(), nivel = event.getLevel()
  if (chunk.getAllReferences().isEmpty()) return
  const bairro = nivel.registryAccess().registryOrThrow(ruaRegistro).get(ruaId)
  if (!bairro) return
  const refs = chunk.getReferencesForStructure(bairro).iterator()
  while (refs.hasNext()) {
    // A referência já existe. Consultar só os metadados de início, nunca FULL.
    const ref = refs.nextLong(), fonte = nivel.getChunkSource()
    const origem = fonte.getChunk(ruaChunk.getX(ref), ruaChunk.getZ(ref), ruaInicio, false)
    if (!origem) continue
    const inicio = origem.getStartForStructure(bairro)
    if (!inicio || !inicio.isValid()) continue
    const pecas = inicio.getPieces(), caixas = []
    for (let i = 0; i < pecas.size(); i++) {
      const p = pecas.get(i)
      if (String(p.getElement().getProjection().getName()) === 'terrain_matching') caixas.push(p.getBoundingBox())
    }
    ruaLigar(chunk, fonte, caixas)
  }
}

// O ouvinte nativo do KubeJS não captura exceções: sem isto, um erro aqui
// sobe para o carregamento do chunk. Perder a escada é melhor que derrubar.
NativeEvents.onEvent(ruaEvento, event => {
  try {
    ruaCarregar(event)
  } catch (erro) {
    if (!ruaFalhou) console.error('ascension_ruas: escadas desligadas neste trecho: ' + erro)
    ruaFalhou = true
  }
})
