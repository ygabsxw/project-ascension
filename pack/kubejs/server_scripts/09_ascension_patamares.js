// A linha da divisa recebe o mesmo peso nos dois chunks, sem ler o chão do vizinho.
function patEixo(x) {
  return x + (x - Math.floor(x / 16) * 16) / 15
}

// Coordenadas inclusivas da peça. O arco arredonda quinas, e a ondulação
// desaparece tanto junto ao piso quanto no encontro com o terreno natural.
function patCaixa(x1, z1, x2, z2) {
  return [x1,z1,x2,z2,patEixo(x1),patEixo(z1),patEixo(x2),patEixo(z2)]
}

function patPeso(x, z, caixas) {
  let u = patEixo(x), v = patEixo(z), menor = 256
  for (let i = 0; i < caixas.length; i++) {
    let c = caixas[i]
    if (x >= c[0] && x <= c[2] && z >= c[1] && z <= c[3]) return -1
    let dx = Math.max(c[4]-u, 0, u-c[6]), dz = Math.max(c[5]-v, 0, v-c[7])
    menor = Math.min(menor, dx*dx + dz*dz)
  }
  if (menor >= 256) return 1
  let t = Math.max(0, (Math.sqrt(menor) - 1.1) / 14.9)
  let curva = Math.sin(u*.23 + v*.13) + Math.cos(v*.19 - u*.15)
  return t + Math.min(t, 1-t) * .065 * curva
}

function patCota(y, piso, peso) {
  return Math.round(piso + (y-piso)*peso)
}

// Nas encostas íngremes, distribuir trilhas de subida nas duas direções.
// Só se apoiam em células locais já prontas. Não esperam o chunk ao lado.
function patTrilhas(x0, z0, alturas, subir, cx, cz) {
  for (let a = 0; a < 2; a++) {
    let salto = a ? 1 : 16
    for (let k = 0; k < 16; k++) {
      if ((a ? x0+k-cx : z0+k-cz) !== 0) continue
      for (let i = 0; i < 15; i++) {
        let j = a ? 16*k+i : k+16*i
        let l = alturas[j], r = alturas[j+salto]
        if (!l || !r || (!l.mudou && !r.mudou) || Math.abs(l.y-r.y) < 2) continue
        let de = l.y < r.y ? l : r, ate = de === l ? r : l
        if (ate.y-de.y <= 10) subir(de, ate)
      }
    }
  }
}


// A rotação do jigsaw usa a origem local do molde, não o mínimo da caixa girada.
function patGirar(r, x, z, giro) {
  if (giro === 'CLOCKWISE_90') return patCaixa(x-r[3],z+r[0],x-r[1],z+r[2])
  if (giro === 'CLOCKWISE_180') return patCaixa(x-r[2],z-r[3],x-r[0],z-r[1])
  if (giro === 'COUNTERCLOCKWISE_90') return patCaixa(x+r[1],z-r[2],x+r[3],z-r[0])
  return patCaixa(x+r[0],z+r[1],x+r[2],z+r[3])
}

// NeoForge 21.1. Só no primeiro carregamento do chunk e sem carregar vizinhos.
const patCfg = JsonIO.read('kubejs/config/ascension_patamares.json')
const patPos = Java.loadClass('net.minecraft.core.BlockPos')
const patChunk = Java.loadClass('net.minecraft.world.level.ChunkPos')
const patStatus = Java.loadClass('net.minecraft.world.level.chunk.status.ChunkStatus')
const patAlt = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types').WORLD_SURFACE
const patReg = Java.loadClass('net.minecraft.core.registries.Registries').STRUCTURE
const patBlocos = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries').BLOCK
const patId = Java.loadClass('net.minecraft.resources.ResourceLocation')
const patDir = Java.loadClass('net.minecraft.core.Direction')
const patFace = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties').HORIZONTAL_FACING
const patMC = Java.loadClass('net.minecraft.world.level.block.Blocks')
const patAr = patMC.AIR.defaultBlockState()
const patLadder = patMC.LADDER.defaultBlockState()
const patRochas = {
  'minecraft:overworld': patMC.STONE.defaultBlockState(),
  'ad_astra:mars': patBlocos.get(patId.parse('ad_astra:mars_stone')).defaultBlockState(),
  'ad_astra:glacio': patBlocos.get(patId.parse('ad_astra:glacio_stone')).defaultBlockState()
}
const patSolo = /^(minecraft:(grass_block|dirt|coarse_dirt|podzol|rooted_dirt|mud|clay|stone|andesite|diorite|granite|tuff|deepslate|calcite|sandstone|red_sandstone|sand|red_sand|gravel|snow_block|packed_ice|blue_ice|ice|terracotta|[a-z_]+_terracotta)|ad_astra:(mars_stone|mars_sand|glacio_stone|permafrost))$/
const patPlanta = /^minecraft:(snow|short_grass|tall_grass|fern|large_fern|dead_bush|dandelion|poppy|cornflower|oxeye_daisy|azure_bluet|allium|[a-z_]+_tulip|[a-z_]+_leaves|[a-z_]+_log|vine)$/
let patErro = false

function patNome(estado) {
  return String(patBlocos.getKey(estado.getBlock()))
}

function patNatural(estado) {
  if (estado.isAir()) return true
  if (estado.hasBlockEntity() || !estado.getFluidState().isEmpty()) return false
  let nome = patNome(estado)
  return patSolo.test(nome) || patPlanta.test(nome)
}

// Valida a coluna inteira antes de escrever. Não copia minérios, líquidos ou vegetação.
function patColuna(chunk, x, z, piso, peso, rocha) {
  let topo = chunk.getHeight(patAlt, x, z), y = topo
  if (topo < chunk.getMinBuildHeight() || topo > piso+128) return null
  let pele = chunk.getBlockState(new patPos(x,y,z))
  while (patPlanta.test(patNome(pele)) && patNatural(pele) && topo-y < 32) {
    pele = chunk.getBlockState(new patPos(x,--y,z))
  }
  if (!patSolo.test(patNome(pele)) || !patNatural(pele) || Math.abs(y-piso) > 128) return null
  let alvo = patCota(y,piso,peso)
  if (alvo === y) return {x:x,z:z,y:y,mudou:false}
  if (alvo < chunk.getMinBuildHeight() || alvo+2 >= chunk.getMaxBuildHeight()) return null
  // Se o corte expõe uma cavidade ou um fluido, deixa o solo onde estava.
  if (alvo < y) {
    let apoio = chunk.getBlockState(new patPos(x,alvo-1,z))
    if (apoio.isAir() || !patNatural(apoio)) return null
    for (let h = y-1; h >= alvo; h--) {
      if (!patNatural(chunk.getBlockState(new patPos(x,h,z)))) return null
    }
  }
  for (let h = topo; h > alvo; h--) chunk.setBlockState(new patPos(x,h,z),patAr,false)
  for (let h = y+1; h < alvo; h++) chunk.setBlockState(new patPos(x,h,z),rocha,false)
  chunk.setBlockState(new patPos(x,alvo,z),pele,false)
  return {x:x,z:z,y:alvo,mudou:true}
}

function patSubir(chunk, de, ate) {
  let face = de.x < ate.x ? patDir.WEST : de.x > ate.x ? patDir.EAST :
    de.z < ate.z ? patDir.NORTH : patDir.SOUTH
  for (let y = de.y+1; y <= ate.y+2; y++) {
    let p = new patPos(ate.x,y,ate.z)
    if (!chunk.getBlockState(new patPos(de.x,y,de.z)).isAir()) return
    let apoio = chunk.getBlockState(p)
    if (y <= ate.y && !apoio.isFaceSturdy(chunk,p,face)) return
    if (y > ate.y && !apoio.isAir() && patNome(apoio) !== 'minecraft:ladder') return
  }
  let escada = patLadder.setValue(patFace,face)
  for (let y = de.y+1; y <= ate.y; y++) chunk.setBlockState(new patPos(de.x,y,de.z),escada,false)
}

function patMontar(inicio, x0, z0) {
  let pecas = inicio.getPieces(), caixas = []
  for (let i = 0; i < pecas.size(); i++) {
    let p = pecas.get(i), b = p.getBoundingBox()
    if (b.minX() > x0+31 || b.maxX() < x0-16 || b.minZ() > z0+31 || b.maxZ() < z0-16) continue
    let id = String(p.getElement()).match(/ascension:[a-z0-9_./-]+/)
    let planta = id && patCfg.plantas[id[0]]
    if (!planta) throw Error('molde sem planta: ' + p.getElement())
    let o = p.getPosition(), giro = String(p.getRotation().name())
    planta.forEach(r => {
      let c = patGirar(r,o.getX(),o.getZ(),giro)
      if (c[0] <= x0+31 && c[2] >= x0-16 && c[1] <= z0+31 && c[3] >= z0-16) caixas.push(c)
    })
  }
  let b = pecas.get(0).getBoundingBox()
  return {caixas:caixas, piso:b.minY(), cx:Math.floor((b.minX()+b.maxX())/2), cz:Math.floor((b.minZ()+b.maxZ())/2)}
}

function patPresente(mapa, chave, estado) {
  let holder = mapa.getVisibleChunkIfPresent(chave)
  return holder && holder.getChunkIfPresentUnchecked(estado)
}

function patCarregar(event) {
  if (!event.isNewChunk() || event.getLevel().isClientSide()) return
  let nivel = event.getLevel()
  let dim = typeof nivel.dimension === 'function' ? nivel.dimension().location() : nivel.dimension
  let rocha = patRochas[String(dim)]
  if (!rocha || rocha.isAir()) return
  let chunk = event.getChunk(), pos = chunk.getPos(), x0 = pos.getMinBlockX(), z0 = pos.getMinBlockZ()
  let mapa = nivel.getChunkSource().chunkMap, reg = nivel.registryAccess().registryOrThrow(patReg)
  let alvos = [], outros = [], vistos = {}
  // Com adaptação none a referência termina na caixa. Só consultar os oito
  // vizinhos já disponíveis, nunca pedir geração ou esperar por um futuro.
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      let local = dx === 0 && dz === 0
      let parte = local ? chunk : patPresente(mapa,patChunk.asLong((x0>>4)+dx,(z0>>4)+dz),patStatus.STRUCTURE_REFERENCES)
      if (!parte) continue
      let it = parte.getAllReferences().keySet().iterator()
      while (it.hasNext()) {
        let tipo = it.next(), id = String(reg.getKey(tipo)), alvo = patCfg.alvos[id]
        if (!local && !alvo) continue
        let refs = parte.getReferencesForStructure(tipo).iterator()
        while (refs.hasNext()) {
          let chave = refs.nextLong(), k = id + '/' + chave
          if (vistos[k]) continue
          vistos[k] = true
          if (alvo) alvos.push([tipo,chave])
          else outros.push([tipo,chave])
        }
      }
    }
  }
  if (!alvos.length) return
  let lotes = [], protegidos = []
  for (let i = 0; i < alvos.length+outros.length; i++) {
    let alvo = i < alvos.length, ref = alvo ? alvos[i] : outros[i-alvos.length]
    let origem = patPresente(mapa,ref[1],patStatus.STRUCTURE_STARTS)
    if (!origem) return
    let inicio = origem.getStartForStructure(ref[0])
    if (!inicio || !inicio.isValid()) return
    if (alvo) lotes.push(patMontar(inicio,x0,z0))
    else protegidos.push(inicio.getBoundingBox())
  }
  let cols = []
  for (let j = 0; j < lotes.length; j++) cols.push([])
  for (let x = x0; x < x0+16; x++) {
    for (let z = z0; z < z0+16; z++) {
      let menor = 1, indice = -1
      for (let j = 0; j < lotes.length; j++) {
        let peso = patPeso(x,z,lotes[j].caixas)
        // Incluir o pé natural da última escada, mesmo quando a cota não muda.
        if (peso < menor || (indice < 0 && (x === lotes[j].cx || z === lotes[j].cz))) { menor = peso; indice = j }
      }
      if (indice < 0 || menor < 0) continue
      let piso = lotes[indice].piso, seguro = true
      for (let j = 0; j < protegidos.length; j++) {
        let b = protegidos[j]
        if (x >= b.minX() && x <= b.maxX() && z >= b.minZ() && z <= b.maxZ() &&
            b.minY() <= Math.max(piso+12,chunk.getHeight(patAlt,x,z)+12) &&
            b.maxY() >= Math.min(piso,chunk.getHeight(patAlt,x,z))) seguro = false
      }
      if (seguro) cols[indice][16*(x-x0)+z-z0] = patColuna(chunk,x,z,piso,menor,rocha)
    }
  }
  for (let j = 0; j < lotes.length; j++) {
    patTrilhas(x0,z0,cols[j],(de,ate) => patSubir(chunk,de,ate),lotes[j].cx,lotes[j].cz)
  }
}

NativeEvents.onEvent(Java.loadClass('net.neoforged.neoforge.event.level.ChunkEvent$Load'), event => {
  try {
    patCarregar(event)
  } catch (erro) {
    if (!patErro) console.error('ascension_patamares: ' + erro)
    patErro = true
  }
})
