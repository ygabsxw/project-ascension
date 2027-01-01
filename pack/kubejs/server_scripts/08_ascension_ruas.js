// O jigsaw projeta cada coluna separadamente. Só depois da decoração
// conhecemos as duas alturas reais, inclusive nas divisas de chunks.
const ruaPos = Java.loadClass('net.minecraft.core.BlockPos')
const ruaChunk = Java.loadClass('net.minecraft.world.level.ChunkPos')
const ruaMateriais = Java.loadClass('net.minecraft.world.level.block.Blocks')
const ruaAltura = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types').MOTION_BLOCKING_NO_LEAVES
const ruaBlocos = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries').BLOCK
const ruaRegistro = Java.loadClass('net.minecraft.core.registries.Registries').STRUCTURE
const ruaId = Java.loadClass('net.minecraft.resources.ResourceLocation')
const ruaDir = Java.loadClass('net.minecraft.core.Direction')
const ruaFace = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties').HORIZONTAL_FACING
const ruaEscada = ruaMateriais.LADDER.defaultBlockState()
const ruaDegrau = ruaMateriais.ANDESITE_STAIRS.defaultBlockState()
const ruaCheio = ruaMateriais.ANDESITE.defaultBlockState()
// [dx, dz, face da escada de mão, sentido em que o degrau sobe]
const ruaLados = [[1, 0, ruaDir.WEST, ruaDir.EAST], [-1, 0, ruaDir.EAST, ruaDir.WEST],
  [0, 1, ruaDir.NORTH, ruaDir.SOUTH], [0, -1, ruaDir.SOUTH, ruaDir.NORTH]]
const ruaEvento = Java.loadClass('net.neoforged.neoforge.event.level.ChunkEvent$Load')
let ruaFalhou = false
const ruaAsfalto = ['minecraft:gray_concrete', 'minecraft:white_concrete', 'minecraft:yellow_terracotta',
  'mcwpaths:andesite_running_bond']
// Só o piso do bairro: cascalho e pedra soltos são terreno. As outras seis
// cidades entram depois de a nuvem aprovar este (os pisos delas estão em 4690168).
const ruaCidades = {
  'ascension:residential_suburb': ['minecraft:gray_terracotta', 'minecraft:andesite']
}

function ruaLigar(chunk, fonte, caixas, pisos) {
  const x0 = chunk.getPos().getMinBlockX(), z0 = chunk.getPos().getMinBlockZ()
  const colunas = {}
  // Ler as quatro bordas, sem pedir carga nem escrever no vizinho.
  for (let i = 0; i < caixas.length; i++) {
    let c = caixas[i]
    for (let x = Math.max(c.minX(), x0-1); x <= Math.min(c.maxX(), x0+16); x++) {
      for (let z = Math.max(c.minZ(), z0-1); z <= Math.min(c.maxZ(), z0+16); z++) {
        let foraX = x < x0 || x >= x0+16, foraZ = z < z0 || z >= z0+16
        if (foraX && foraZ) continue
        let local = !foraX && !foraZ
        let parte = local ? chunk : fonte.getChunkForLighting(x >> 4, z >> 4)
        if (!parte) continue
        let y = parte.getHeight(ruaAltura, x, z)
        let piso = parte.getBlockState(new ruaPos(x, y, z))
        if (pisos.indexOf(String(ruaBlocos.getKey(piso.getBlock()))) < 0) continue
        colunas[(x-x0+1)*18 + (z-z0+1)] = {x:x, y:y, z:z, parte:parte, local:local}
      }
    }
  }
  const linhas = {}
  for (let chave in colunas) {
    let a = colunas[chave]
    if (!a.local) continue
    for (let i = 0; i < ruaLados.length; i++) {
      let lado = ruaLados[i], passo = 18*lado[0] + lado[1], b = colunas[Number(chave) + passo]
      if (!b || b.y-a.y < 2 || b.y-a.y > 18) continue
      if (b.y-a.y <= 3 && ruaLance(chunk, colunas, Number(chave), passo, b.y-a.y, lado)) continue
      let linha = i + ':' + (lado[0] ? a.x : a.z)
      if (!linhas[linha]) linhas[linha] = []
      linhas[linha].push({pos: lado[0] ? a.z : a.x, a: a, b: b, lado: lado})
    }
  }
  // Escada de mão: um ponto só por trecho contínuo, o mais perto do meio que couber.
  for (let linha in linhas) {
    let pontos = linhas[linha].sort((p, q) => p.pos - q.pos), ini = 0
    for (let i = 1; i <= pontos.length; i++) {
      if (i < pontos.length && pontos[i].pos === pontos[i-1].pos + 1) continue
      let meio = (ini + i - 1) >> 1
      for (let d = 0; d < i - ini; d++) {
        if (meio-d >= ini && ruaDeMao(chunk, pontos[meio-d])) break
        if (d && meio+d < i && ruaDeMao(chunk, pontos[meio+d])) break
      }
      ini = i
    }
  }
}

// Desnível de 2 ou 3: lance de degraus dentro deste chunk, sem precisar pular.
function ruaLance(chunk, colunas, chave, passo, alto, lado) {
  const a = colunas[chave], novos = []
  for (let k = 0; k < alto; k++) {
    let c = colunas[chave - k*passo]
    if (!c || !c.local || c.y !== a.y) return false
    let topo = a.y + alto - k
    for (let y = a.y+1; y <= topo+2; y++) {
      let p = new ruaPos(c.x, y, c.z)
      if (!chunk.getBlockState(p).isAir()) return false
      if (y <= topo) novos.push([p, y === topo ? ruaDegrau.setValue(ruaFace, lado[3]) : ruaCheio])
    }
  }
  for (let j = 0; j < novos.length; j++) chunk.setBlockState(novos[j][0], novos[j][1], false)
  return true
}

function ruaDeMao(chunk, ponto) {
  const a = ponto.a, b = ponto.b, lado = ponto.lado, degraus = []
  for (let y = a.y+1; y <= b.y; y++) {
    let p = new ruaPos(a.x, y, a.z), apoio = new ruaPos(b.x, y, b.z)
    if (!chunk.getBlockState(p).isAir() || !b.parte.getBlockState(apoio).isFaceSturdy(b.parte, apoio, lado[2])) return false
    degraus.push(p)
  }
  if (!chunk.getBlockState(new ruaPos(a.x, b.y+1, a.z)).isAir()) return false
  const escada = ruaEscada.setValue(ruaFace, lado[2])
  for (let j = 0; j < degraus.length; j++) chunk.setBlockState(degraus[j], escada, false)
  return true
}

function ruaCarregar(event) {
  if (!event.isNewChunk() || event.getLevel().isClientSide()) return
  const chunk = event.getChunk(), todas = chunk.getAllReferences()
  // O evento roda para todo chunk novo: sem referência de estrutura, nada mais é consultado.
  if (todas.isEmpty()) return
  const nivel = event.getLevel(), estruturas = nivel.registryAccess().registryOrThrow(ruaRegistro)
  const it = todas.keySet().iterator()
  while (it.hasNext()) {
    let bairro = it.next(), pisos = ruaCidades[String(estruturas.getKey(bairro))]
    if (pisos) ruaEstrutura(chunk, nivel, bairro, ruaAsfalto.concat(pisos))
  }
}

function ruaEstrutura(chunk, nivel, bairro, pisos) {
  const refs = chunk.getReferencesForStructure(bairro).iterator()
  while (refs.hasNext()) {
    // Consulta que nunca espera: dentro do carregamento, esperar pode travar o servidor.
    // Se o chunk do início não estiver disponível, este trecho fica sem ligação.
    let ref = refs.nextLong(), fonte = nivel.getChunkSource()
    let origem = fonte.getChunkForLighting(ruaChunk.getX(ref), ruaChunk.getZ(ref))
    if (!origem) continue
    let inicio = origem.getStartForStructure(bairro)
    if (!inicio || !inicio.isValid()) continue
    let pecas = inicio.getPieces(), caixas = []
    for (let i = 0; i < pecas.size(); i++) {
      let p = pecas.get(i)
      if (String(p.getElement().getProjection().getName()) === 'terrain_matching') caixas.push(p.getBoundingBox())
    }
    ruaLigar(chunk, fonte, caixas, pisos)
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
