// Exercita o arquivo real com chunks em memória. Sem NeoForge, geração ou rede.
const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const input = JSON.parse(fs.readFileSync(0, 'utf8'))
const gravados = [], pisos = new Map(), ocupados = new Set(input.obstaculos.map(p => p.join()))
for (const [x,y,z,b] of input.pisos) pisos.set([x,z].join(), {y,b})
const caixas = input.caixas.map(([x,z,X,Z]) => ({
  getBoundingBox: () => ({minX:()=>x, minZ:()=>z, maxX:()=>X, maxZ:()=>Z}),
  getElement: () => ({getProjection: () => ({getName: () => 'terrain_matching'})})
}))
let onLoad
const api = {
  'ChunkEvent$Load': 'ChunkEvent$Load',
  BlockPos: class { constructor(x,y,z) {this.x=x; this.y=y; this.z=z} },
  ChunkPos: {getX:()=>0, getZ:()=>0}, BuiltInRegistries: {BLOCK: {getKey:b=>b}}, ResourceLocation: {},
  Direction: {WEST:'west', EAST:'east', NORTH:'north', SOUTH:'south'},
  Blocks: {LADDER: {defaultBlockState:()=>({setValue:(_,dir)=>dir})},
    ANDESITE_STAIRS: {defaultBlockState:()=>({setValue:(_,dir)=>'degrau:'+dir})},
    ANDESITE: {defaultBlockState:()=>'cheio'}}
}
const js = fs.readFileSync(__dirname + '/../../pack/kubejs/server_scripts/08_ascension_ruas.js','utf8')
vm.runInNewContext(js, {
  console:{error: msg => {throw new Error(msg)}},
  Java:{loadClass:n=>api[n.split('.').pop()] || {}},
  NativeEvents:{onEvent:(name,fn)=>{assert.ok(name.endsWith('ChunkEvent$Load')); onLoad=fn}}
})
function chunk(cx,cz) {
  const local = (x,z) => {assert.equal(x >> 4,cx); assert.equal(z >> 4,cz)}
  return {
    getPos:()=>({getMinBlockX:()=>cx*16, getMinBlockZ:()=>cz*16}),
    getHeight:(_,x,z)=>{local(x,z); return pisos.get([x,z].join())?.y ?? 0},
    getBlockState:({x,y,z})=>{
      local(x,z)
      const piso = pisos.get([x,z].join())
      return {
        isAir:()=>piso && y>piso.y && !ocupados.has([x,y,z].join()),
        isFaceSturdy:()=>piso && y<=piso.y,
        getBlock:()=>piso?.b
      }
    },
    setBlockState:({x,y,z},face)=>{
      local(x,z)
      assert.ok(!ocupados.has([x,y,z].join()))
      ocupados.add([x,y,z].join())
      gravados.push([x,y,z,face])
    },
    getAllReferences:()=>({isEmpty:()=>false, keySet:()=>({iterator:()=>{let ativo=true
      return {hasNext:()=>ativo, next:()=>{ativo=false; return 'ascension:' + input.cidade}}}})}),
    getReferencesForStructure:()=>({iterator:()=>{let ativo=true; return {hasNext:()=>ativo,nextLong:()=>{ativo=false;return 0}}}})
  }
}
const fonte = {
  getChunkForLighting:(x,z)=>Object.assign(chunk(x,z), {getStartForStructure:()=>
    ({isValid:()=>true,getPieces:()=>({size:()=>caixas.length,get:i=>caixas[i]})})}),
  getChunk:()=>assert.fail('getChunk pode esperar dentro do carregamento')
}
const nivel = {isClientSide:()=>false,getChunkSource:()=>fonte,
  registryAccess:()=>({registryOrThrow:()=>({getKey:id=>id})})}
onLoad({isNewChunk:()=>false}) // reabertura de mundo não pode editar nada
for (const chave of new Set(input.pisos.map(([x,y,z])=>[x>>4,z>>4].join()))) {
  const c=chunk(...chave.split(',').map(Number))
  onLoad({isNewChunk:()=>true,getChunk:()=>c,getLevel:()=>nivel})
}
console.log(JSON.stringify(gravados))
