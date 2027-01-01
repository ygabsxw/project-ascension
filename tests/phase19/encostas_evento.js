// Regressão de 472b3d5. Controle positivo com o listener reprovado e
// uma única reentrada simulada pela primeira escrita, sem abrir servidor.
const {execFileSync} = require('node:child_process')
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
const nome = 'kubejs/server_scripts/09_ascension_patamares.js'
const antigo = f => execFileSync('git',['show','3a5a289:pack/'+f],{cwd:pack,encoding:'utf8'})
let listener
const ctx = vm.createContext({
  Java: {loadClass: id => api[id.split('.').pop()] || {}},
  JsonIO: {read: f => JSON.parse(antigo(f))},
  NativeEvents: {onEvent: (_,cb) => { listener = cb }},
  console: {error: msg => assert.fail(msg)}
})
function iter(arr) {
  let k=0
  return {hasNext:()=>k<arr.length,next:()=>arr[k++],nextLong:()=>arr[k++]}
}
function caixa(a,b,c,d,e,f) {
  return {minX:()=>a,minY:()=>b,minZ:()=>c,maxX:()=>d,maxY:()=>e,maxZ:()=>f}
}
function rodada(cobertura, proteger=false) {
  const topo = 42
  const alvo = 'ascension:genesis_island_complex'
  const peça = {
    getElement: () => 'Single[Left[ascension:genesis_ops_hub]]',
    getBoundingBox: () => caixa(-44,70,-16,2,94,30),
    getPosition: () => new Pos(-44,70,-16), getRotation: () => ({name: () => 'NONE'})
  }
  const origem = {getStartForStructure: () => ({
    isValid:()=>true,getPieces:()=>({size:()=>1,get:()=>peça}),
    getBoundingBox:()=>caixa(6,-45,0,6,320,15)
  })}
  const refs = arr => ({
    getAllReferences:()=>({keySet:()=>({iterator:()=>iter(arr)})}),
    getReferencesForStructure:tipo=>({iterator:()=>iter([tipo===alvo ? 12 : 24])})
  })
  const gravados = new Map()
  const chunk = {
    ...refs(proteger ? ['bettermineshafts:mineshaft_dripstone'] : []),
    getMinBuildHeight:()=>-64, getMaxBuildHeight:()=>320, getHeight:(_,x)=>x===6 && cobertura==='minecraft:oak_leaves' ? topo+6 : topo,
    getPos:()=>({getMinBlockX:()=>0,getMinBlockZ:()=>0}),
    getBlockState:({x,y,z})=>gravados.get([x,y,z].join()) ||
      estado(x===6 && cobertura==='minecraft:oak_leaves' && y===topo+6 ? cobertura :
        y>topo ? 'minecraft:air' : y<topo ? 'minecraft:stone' : x===6 ? cobertura : solo),
    setBlockState:({x,y,z},s)=>{
      assert(x>=3 && x<=15 && z>=0 && z<=15)
      if (!pedidos) {
        pedidos++
        // Interromper a cadeia no segundo nível.
        listener(evento)
      }
      gravados.set([x,y,z].join(),s)
    }
  }
  const mapa = {getVisibleChunkIfPresent: key => ({
    getChunkIfPresentUnchecked: status => status===1 ? origem :
      key==='-1,0' ? refs([alvo]) : null
  })}
  const nivel = {
    isClientSide:()=>false, dimension:()=>({location:()=>'minecraft:overworld'}),
    getChunkSource:()=>({chunkMap:mapa}), registryAccess:()=>({registryOrThrow:()=>({getKey:id=>id})})
  }
  const evento = {isNewChunk:()=>true,getLevel:()=>nivel,getChunk:()=>chunk}
  let pedidos = 0
  if (listener) listener(evento)
  return {pedidos, gravados}
}
const casos = ['regions_unexplored:grass_sprouts','regions_unexplored:windswept_grass',
  'biomesoplenty:bush','biomesoplenty:violet','minecraft:moss_carpet',
  'minecraft:powder_snow','minecraft:oak_leaves',solo]
vm.runInContext(antigo(nome),ctx)
assert.equal(typeof listener,'function')
for (const c of casos) {
  const {pedidos, gravados} = rodada(c,c===solo)
  assert.equal(pedidos,1)
  assert([...gravados.keys()].some(k=>k.startsWith('5,')))
  assert(![...gravados.keys()].some(k=>k.startsWith('6,')),c)
}
// O piloto não deve instalar o manipulador nem outro script equivalente.
listener = undefined
assert(!fs.existsSync(path.join(pack,nome)))
execFileSync('git',['diff','--exit-code','c1e8ef2','--','kubejs/server_scripts','kubejs/startup_scripts'],{cwd:pack})
for (const c of casos) {
  const {pedidos, gravados} = rodada(c,c===solo)
  assert.equal(pedidos,0)
  assert.equal(gravados.size,0)
}
console.log('Controle antigo reproduziu 8 colunas puladas e 8 reentradas simuladas. Piloto sem listener.')
