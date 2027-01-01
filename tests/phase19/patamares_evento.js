// node tests/phase19/patamares_evento.js — exercita o listener sem um servidor.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')
const pack = path.resolve(__dirname, '../../pack')
const solo = 'minecraft:grass_block'
class Pos {
  constructor(x,y,z) { Object.assign(this,{x,y,z}) }
  getX() { return this.x }
  getZ() { return this.z }
}
function estado(id) {
  return {
    id, getBlock: () => id, isAir: () => id === 'minecraft:air',
    hasBlockEntity: () => id === 'minecraft:barrel',
    getFluidState: () => ({isEmpty: () => id !== 'minecraft:water'}),
    isFaceSturdy: () => id === solo || id === 'minecraft:stone',
    setValue: (_, face) => ({...estado(id), face})
  }
}
function bloco(id) { return {defaultBlockState: () => estado(id)} }
const api = {
  BlockPos: Pos, ChunkPos: {asLong: (x,z) => x+','+z},
  ChunkStatus: {STRUCTURE_STARTS:1,STRUCTURE_REFERENCES:2},
  BuiltInRegistries: {BLOCK:{get:bloco,getKey:id=>id}}, ResourceLocation: {parse:id=>id},
  Direction: {NORTH:'n',SOUTH:'s',WEST:'w',EAST:'e'},
  Blocks: {AIR:bloco('minecraft:air'), LADDER:bloco('minecraft:ladder'), STONE:bloco('minecraft:stone')}
}
let listener
const ctx = vm.createContext({
  Java: {loadClass: id => api[id.split('.').pop()] || {}},
  JsonIO: {read: f => JSON.parse(fs.readFileSync(path.join(pack,f),'utf8'))},
  NativeEvents: {onEvent: (_,cb) => { listener = cb }},
  console: {error: msg => assert.fail(msg)}
})
vm.runInContext(fs.readFileSync(path.join(pack,'kubejs/server_scripts/09_ascension_patamares.js'),'utf8'),ctx)
for (const [giro, ret] of Object.entries({
  NONE:[11,22,13,24], CLOCKWISE_90:[6,21,8,23],
  CLOCKWISE_180:[7,16,9,18], COUNTERCLOCKWISE_90:[12,17,14,19]
})) assert.deepEqual(Array.from(ctx.patGirar([1,2,3,4],10,20,giro)).slice(0,4),ret)
function iter(arr) {
  let k=0
  return {hasNext:()=>k<arr.length,next:()=>arr[k++],nextLong:()=>arr[k++]}
}
function caixa(a,b,c,d,e,f) {
  return {minX:()=>a,minY:()=>b,minZ:()=>c,maxX:()=>d,maxY:()=>e,maxZ:()=>f}
}
function rodada({novo=true,topo=42,cobertura=solo,bloqueio,proteger=false,disponivel=true,dim='minecraft:overworld'}={}) {
  const alvo = 'ascension:genesis_island_complex'
  const peça = {
    getElement: () => 'Single[Left[ascension:genesis_ops_hub]]',
    getBoundingBox: () => caixa(-44,70,-16,2,94,30),
    getPosition: () => new Pos(-44,70,-16), getRotation: () => ({name: () => 'NONE'})
  }
  const origem = {getStartForStructure: () => ({
    isValid:()=>true,getPieces:()=>({size:()=>1,get:()=>peça}),
    getBoundingBox:()=>caixa(8,40,0,9,90,15)
  })}
  const refs = arr => ({
    getAllReferences:()=>({keySet:()=>({iterator:()=>iter(arr)})}),
    getReferencesForStructure:tipo=>({iterator:()=>iter([tipo===alvo ? 12 : 24])})
  })
  const gravados = new Map()
  const chunk = {
    ...refs(proteger ? ['minecraft:village'] : []),
    getMinBuildHeight:()=>-64, getMaxBuildHeight:()=>320, getHeight:()=>topo,
    getPos:()=>({getMinBlockX:()=>0,getMinBlockZ:()=>0}),
    getBlockState:({x,y,z})=>gravados.get([x,y,z].join()) ||
      estado(bloqueio && x===6 && y===topo-2 ? bloqueio :
        y>topo ? 'minecraft:air' : y===topo ? cobertura : 'minecraft:stone'),
    setBlockState:({x,y,z},s)=>{
      assert(x>=3 && x<=15 && z>=0 && z<=15)
      if (proteger) assert(x!==8 && x!==9)
      gravados.set([x,y,z].join(),s)
    }
  }
  const mapa = {getVisibleChunkIfPresent: key => ({
    getChunkIfPresentUnchecked: status => status===1 ? (disponivel ? origem : null) :
      key==='-1,0' ? refs([alvo]) : null
  })}
  const nivel = {
    isClientSide:()=>false, dimension:()=>({location:()=>dim}),
    getChunkSource:()=>({chunkMap:mapa}), registryAccess:()=>({registryOrThrow:()=>({getKey:id=>id})})
  }
  listener({isNewChunk:()=>novo,getLevel:()=>nivel,getChunk:()=>chunk})
  return gravados
}
assert.equal(rodada({novo:false}).size,0)
assert.equal(rodada({disponivel:false}).size,0)
assert.equal(rodada({topo:70}).size,0)
const descida = rodada({proteger:true})
assert.equal(descida.get('3,70,1').id,solo)
assert([...descida.values()].some(s=>s.id==='minecraft:ladder' && s.face==='e'))
assert.equal(rodada({dim:'ad_astra:mars'}).get('3,50,1').id,'ad_astra:mars_stone')
const gelo = rodada({dim:'ad_astra:glacio',cobertura:'ad_astra:permafrost'})
assert.equal(gelo.get('3,70,1').id,'ad_astra:permafrost')
assert.equal(gelo.get('3,50,1').id,'ad_astra:glacio_stone')
assert.equal(rodada({cobertura:'minecraft:water'}).size,0)
assert.equal(rodada({cobertura:'minecraft:powder_snow'}).size,0)
assert.equal(rodada({dim:'minecraft:the_nether'}).size,0)
for (const bloqueio of ['minecraft:water','minecraft:barrel','minecraft:bricks']) {
  const corte = rodada({topo:95,bloqueio})
  assert.equal(corte.get('3,95,1').id,'minecraft:air')
  assert.equal(corte.get('3,70,1').id,solo)
  assert(![...corte.keys()].some(k=>k.startsWith('6,')))
}
console.log('OK: rotações, halo, corte, aterro, escadas, dimensão, proteção e chunks antigos.')
