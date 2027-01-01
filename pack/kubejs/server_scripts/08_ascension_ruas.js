// O jigsaw projeta cada coluna separadamente. Só depois da decoração
// conhecemos as duas alturas reais, inclusive nas divisas de chunks.
const ruaPos = Java.loadClass('net.minecraft.core.BlockPos')
const ruaMateriais = Java.loadClass('net.minecraft.world.level.block.Blocks')
const ruaAltura = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types').MOTION_BLOCKING_NO_LEAVES
const ruaRegistro = Java.loadClass('net.minecraft.core.registries.Registries').STRUCTURE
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
// O molde marca um caminho de largura 1, incluindo as derivações para os lotes.
// Só a coluna baixa é dona do lance, mesmo se passar no canto de quatro chunks.
// A fila não guarda chunks, níveis ou jogadores. O evento não lê terreno.
// Faixas de suburbio.rua, relativas a ascension:centro. Indexar uma vez
// as quatro rotações e só ler os pontos possíveis, sem consultar a origem.
const ruaChunk = Java.loadClass('net.minecraft.world.level.ChunkPos')
const ruaMapa = {}
// No Rhino, const em laço guarda o primeiro valor. Declarar fora e atribuir dentro.
function ruaPonto(x,z) {
  let k, p, antigo
  for (let r=0; r<4; r++) {
    k = (x>>4)+','+(z>>4)
    p = (x&15)+16*(z&15)
    if (!ruaMapa[k]) ruaMapa[k] = []
    if (ruaMapa[k].indexOf(p)<0) ruaMapa[k].push(p)
    antigo = x
    x = -z
    z = antigo
  }
}
for (let x=-51;x<=52;x++) ruaPonto(x,-2)
for (let z=-5;z<=5;z++) {
  ruaPonto(0,z)
  if (z<=-2) { ruaPonto(-42,z); ruaPonto(42,z) }
  if (z>=-2) { ruaPonto(-48,z); ruaPonto(48,z) }
}
for (let x=-30; x<=30; x+=60) {
  for (let z=-2;z<=52;z++) ruaPonto(x,z)
  for (let i=-4;i<=4;i++) { ruaPonto(x+i,34); ruaPonto(x+i,51) }
}
const ruaFila = []
let ruaTick = 0
// BlockState.is(Block) é ambíguo no Rhino (Block x HolderSet).
const ruaPisoGuia = String(ruaMateriais.POLISHED_TUFF)
function ruaGuia(parte, x, z, local) {
  if (!parte || !parte.hasPrimedHeightmap(ruaAltura)) return null
  const y = parte.getHeight(ruaAltura, x, z)
  const piso = parte.getBlockState(new ruaPos(x, y, z))
  if (String(piso.getBlock()) !== ruaPisoGuia) return null
  return {x:x, y:y, z:z, parte:parte, local:local}
}

function ruaLigar(chunk, fonte, a, escrever) {
  let pendente = false
  let lado, x, z, local, viz, b
  for (let i = 0; i < ruaLados.length; i++) {
    lado = ruaLados[i]
    x = a.x+lado[0]
    z = a.z+lado[1]
    local = (x>>4) === (a.x>>4) && (z>>4) === (a.z>>4)
    // getNow no futuro já existente. Nunca inicializar heightmap de vizinho.
    viz = local ? chunk : fonte.getChunkForLighting(x>>4, z>>4)
    if (!local && (!viz || !viz.hasPrimedHeightmap(ruaAltura))) { pendente = true; continue }
    b = ruaGuia(viz, x, z, local)
    if (!b || b.y-a.y < 2 || b.y-a.y > 18) continue
    if (b.y-a.y <= 3 && ruaLance(chunk, a, b.y-a.y, lado, escrever)) return true
    if (ruaDeMao(chunk, {a:a,b:b,lado:lado}, escrever)) return true
  }
  return !pendente
}

// Desnível de 2 ou 3: lance de degraus dentro deste chunk, sem precisar pular.
function ruaLance(chunk, a, alto, lado, escrever) {
  const novos = []
  let x, z, c, topo, p
  for (let k = 0; k < alto; k++) {
    x = a.x-k*lado[0]
    z = a.z-k*lado[1]
    if ((x>>4) !== (a.x>>4) || (z>>4) !== (a.z>>4)) return false
    c = k ? ruaGuia(chunk, x, z, true) : a
    if (!c || !c.local || c.y !== a.y) return false
    topo = a.y + alto - k
    for (let y = a.y+1; y <= topo+2; y++) {
      p = new ruaPos(c.x, y, c.z)
      if (!chunk.getBlockState(p).isAir()) return false
      if (y <= topo) novos.push([p, y === topo ? ruaDegrau.setValue(ruaFace, lado[3]) : ruaCheio])
    }
  }
  for (let j = 0; j < novos.length; j++) escrever(novos[j][0], novos[j][1])
  return true
}

function ruaDeMao(chunk, ponto, escrever) {
  const a = ponto.a, b = ponto.b, lado = ponto.lado, degraus = []
  let p, apoio
  for (let y = a.y+1; y <= b.y; y++) {
    p = new ruaPos(a.x, y, a.z)
    apoio = new ruaPos(b.x, y, b.z)
    if (!chunk.getBlockState(p).isAir() || !b.parte.getBlockState(apoio).isFaceSturdy(b.parte, apoio, lado[2])) return false
    degraus.push(p)
  }
  if (!chunk.getBlockState(new ruaPos(a.x, b.y+1, a.z)).isAir()) return false
  const escada = ruaEscada.setValue(ruaFace, lado[2])
  for (let j = 0; j < degraus.length; j++) escrever(degraus[j], escada)
  return true
}

function ruaCarregar(event) {
  if (!event.isNewChunk() || event.getLevel().isClientSide()) return
  const chunk = event.getChunk(), todas = chunk.getAllReferences()
  if (todas.isEmpty() || ruaFila.length >= 512) return
  const estruturas = event.getLevel().registryAccess().registryOrThrow(ruaRegistro)
  const it = todas.keySet().iterator()
  let bairro, pos, refs, ref, x, z, faixa
  while (it.hasNext()) {
    bairro = it.next()
    if (String(estruturas.getKey(bairro)) !== 'ascension:residential_suburb') continue
    pos = chunk.getPos()
    refs = chunk.getReferencesForStructure(bairro).iterator()
    while (refs.hasNext()) {
      ref = refs.nextLong()
      x = pos.getMinBlockX()
      z = pos.getMinBlockZ()
      faixa = ruaMapa[((x>>4)-ruaChunk.getX(ref))+','+((z>>4)-ruaChunk.getZ(ref))]
      if (faixa) ruaFila.push({x:x, z:z, faixa:faixa, i:0, fim:ruaTick+160, borda:[]})
    }
    return
  }
}

function ruaProcessar(server) {
  ruaTick++
  if (!ruaFila.length) return
  const fonte = server.overworld().getChunkSource(), prazo = Date.now()+2
  let resto = 256, turnos = Math.min(8, ruaFila.length)
  let t, chunk, escrever, tentativas, n, pos, a
  while (turnos-- > 0 && resto > 0 && Date.now() < prazo) {
    t = ruaFila.shift()
    if (t.fim < ruaTick) continue
    chunk = fonte.getChunkNow(t.x>>4, t.z>>4)
    // O evento pode preceder a disponibilidade de FULL no cache local.
    // Repetir só antes de iniciar o lote, nunca pedir a carga ou retomar após descarga.
    escrever = chunk && global.ascensionEditorBairro(chunk, fonte)
    if (!escrever) {
      if (!t.i && t.fim > ruaTick) ruaFila.push(t)
      continue
    }
    tentativas = t.borda.length
    n = 0
    while (resto > 0 && (t.i < t.faixa.length || n < tentativas)) {
      if (t.i < t.faixa.length) pos = t.faixa[t.i++]
      else { pos = t.borda.shift(); n++ }
      a = ruaGuia(chunk, t.x+(pos&15), t.z+(pos>>4), true)
      if (a && !ruaLigar(chunk, fonte, a, escrever)) t.borda.push(pos)
      resto--
      if (!(resto & 7) && Date.now() >= prazo) break
    }
    if (t.i < t.faixa.length || t.borda.length) ruaFila.push(t)
  }
}

function ruaErro(erro) {
  if (!ruaFalhou) console.error('ascension_ruas: ' + erro)
  ruaFalhou = true
}
NativeEvents.onEvent(ruaEvento, event => {
  try {
    ruaCarregar(event)
  } catch (erro) { ruaErro(erro) }
})
ServerEvents.tick(event => {
  try { ruaProcessar(event.server) } catch (erro) { ruaErro(erro) }
})
ServerEvents.unloaded(() => { ruaFila.length = 0 })
