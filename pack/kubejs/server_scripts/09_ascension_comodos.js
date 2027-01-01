// Uma copa pode avançar do chunk vizinho depois da última etapa de decoração.
// Só corrigir tronco/folha sobre ar coberto do NBT, durante a primeira carga.
// A máscara é gerada por tools/mascaras_cidades.py, sem ler arquivos do mundo.
const comodosMascaras = JsonIO.read('kubejs/config/ascension_comodos.json')
const comodosPos = Java.loadClass('net.minecraft.core.BlockPos')
const comodosChunk = Java.loadClass('net.minecraft.world.level.ChunkPos')
const comodosTags = Java.loadClass('net.minecraft.tags.BlockTags')
const comodosAr = Java.loadClass('net.minecraft.world.level.block.Blocks').CAVE_AIR.defaultBlockState()
const comodosRegistro = Java.loadClass('net.minecraft.core.registries.Registries').STRUCTURE
const comodosCarga = Java.loadClass('net.neoforged.neoforge.event.level.ChunkEvent$Load')
const comodosIDs = /^ascension:(residential_suburb|abandoned_hospital|shopping_arcade|metro_station_ruin|p19_city_(rescue_hq|sports_ground|mangrove_clinic))$/
const comodosFila = []
let comodosTempo = 0, comodosErro = false

function comodosNovo(event) {
  if (!event.isNewChunk() || event.getLevel().isClientSide()) return
  const c = event.getChunk(), refs = c.getAllReferences()
  if (refs.isEmpty()) return
  const it = refs.keySet().iterator(), reg = event.getLevel().registryAccess().registryOrThrow(comodosRegistro)
  while (it.hasNext()) {
    const tipo = it.next()
    if (!comodosIDs.test(String(reg.getKey(tipo)))) continue
    const origens = c.getReferencesForStructure(tipo).iterator()
    while (origens.hasNext() && comodosFila.length < 512) {
      const ref = origens.nextLong(), p = c.getPos()
      comodosFila.push({x:p.getMinBlockX(), z:p.getMinBlockZ(), tipo:tipo,
        cx:comodosChunk.getX(ref), cz:comodosChunk.getZ(ref), fim:comodosTempo+200, i:0})
    }
  }
}

function comodosSetores(t, inicio) {
  const lista = inicio.getPieces(), setores = []
  for (let i=0; i<lista.size(); i++) {
    const p = lista.get(i), box = p.getBoundingBox()
    if (box.minX()>t.x+15 || box.maxX()<t.x || box.minZ()>t.z+15 || box.maxZ()<t.z) continue
    const id = /ascension:([a-z0-9_]+)/.exec(String(p.getElement()))
    const m = id && comodosMascaras[id[1]]
    if (!m) continue
    const r = String(p.getRotation()).toUpperCase(), pos = p.getPosition()
    const a = r==='NONE' ? 1 : r==='CLOCKWISE_180' ? -1 : 0
    const b = r==='CLOCKWISE_90' ? 1 : r==='COUNTERCLOCKWISE_90' ? -1 : 0
    if (!a && !b) continue
    const x = pos.getX(), z = pos.getZ(), y = pos.getY()
    // Inverso da rotação do jigsaw. Cada eixo cobre no máximo três setores.
    const u = a*(t.x-x) + b*(t.z-z) + Math.min(0,15*(a+b))
    const v = a*(t.z-z) - b*(t.x-x) + Math.min(0,15*(a-b))
    for (let i0=u>>3; i0<=((u+15)>>3); i0++) {
      for (let j0=v>>3; j0<=((v+15)>>3); j0++) {
        const s = m[i0+','+j0]
        if (s) setores.push({x:x,y:y,z:z,a:a,b:b,dados:String(s),k:0})
      }
    }
  }
  return setores
}

function comodosVegetal(estado) {
  return estado.is(comodosTags.LEAVES) || estado.is(comodosTags.LOGS)
}

function comodosFaixa(t, c, escrever, s) {
  const k = s.k, d = s.dados
  s.k += 8
  const y = s.y+parseInt(d.slice(k,k+2),16), v = parseInt(d.slice(k+2,k+4),16)
  if (y<c.getMinBuildHeight() || y>=c.getMaxBuildHeight()) return
  const sec = c.getSectionIndex(y)
  if (t.secoes[sec] === undefined) t.secoes[sec] = c.getSection(sec).maybeHas(comodosVegetal)
  if (!t.secoes[sec]) return
  const fim = parseInt(d.slice(k+6,k+8),16)
  for (let u=parseInt(d.slice(k+4,k+6),16); u<=fim; u++) {
    const x = s.x+s.a*u-s.b*v, z = s.z+s.b*u+s.a*v
    if (x<t.x || x>t.x+15 || z<t.z || z>t.z+15) continue
    const pos = new comodosPos(x,y,z)
    const estado = c.getBlockState(pos)
    if (!comodosVegetal(estado) || estado.hasBlockEntity()) continue
    if (estado.getFluidState().isEmpty()) escrever(pos,comodosAr)
  }
}

function comodosPasso(server) {
  comodosTempo++
  if (!comodosFila.length) return
  const fonte = server.overworld().getChunkSource(), prazo = Date.now()+2
  let n = Math.min(6,comodosFila.length), saldo = 96
  while (n-- > 0 && saldo>0 && Date.now()<prazo) {
    const t = comodosFila.shift()
    if (t.fim < comodosTempo) continue
    const c = fonte.getChunkNow(t.x>>4,t.z>>4)
    const escrever = c && global.ascensionEditorBairro(c, fonte)
    if (!escrever) {
      if (!t.partes && t.fim > comodosTempo) comodosFila.push(t)
      continue
    }
    if (!t.partes) {
      const origem = fonte.getChunkForLighting(t.cx,t.cz)
      const inicio = origem && origem.getStartForStructure(t.tipo)
      if (!inicio || !inicio.isValid()) {
        if (t.fim-comodosTempo>0) comodosFila.push(t)
        continue
      }
      t.partes = comodosSetores(t,inicio)
      t.secoes = {}
    }
    while (t.i<t.partes.length && saldo>0 && Date.now()<prazo) {
      const s = t.partes[t.i]
      comodosFaixa(t,c,escrever,s)
      saldo--
      if (s.k>=s.dados.length) t.i++
    }
    if (t.i<t.partes.length) comodosFila.push(t)
  }
}

function comodosFalha(e) {
  if (!comodosErro) console.error('ascension_comodos: '+e)
  comodosErro = true
}
NativeEvents.onEvent(comodosCarga, e => {
  try { comodosNovo(e) } catch (erro) { comodosFalha(erro) }
})
ServerEvents.tick(e => {
  try { comodosPasso(e.server) } catch (erro) { comodosFalha(erro) }
})
ServerEvents.unloaded(() => { comodosFila.length=0 })
