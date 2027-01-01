// Exercita o arquivo real com chunks em memória. Sem NeoForge, geração ou rede.
const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const editor = require('./editor_bairro_mock.js')
const input = JSON.parse(fs.readFileSync(0, 'utf8'))
const gravados = [], pisos = new Map(), ocupados = new Set(input.obstaculos.map(p => p.join()))
for (const [x,y,z,b] of input.pisos) pisos.set([x,z].join(), {y,b})
let tick, unload, noEvento = false, leituras = 0
let onLoad
const api = {
  'ChunkEvent$Load': 'ChunkEvent$Load',
  BlockPos:editor.BlockPos,
  'Heightmap$Types':{MOTION_BLOCKING_NO_LEAVES:'MOTION_BLOCKING_NO_LEAVES'},
  ChunkPos: {getX:()=>0, getZ:()=>0}, BuiltInRegistries: {BLOCK: {getKey:b=>b}}, ResourceLocation: {},
  Direction: {WEST:'west', EAST:'east', NORTH:'north', SOUTH:'south'},
  Blocks: {POLISHED_TUFF:"minecraft:polished_tuff",LADDER: {defaultBlockState:()=>({setValue:(_,dir)=>dir})},
    ANDESITE_STAIRS: {defaultBlockState:()=>({setValue:(_,dir)=>'degrau:'+dir})},
    ANDESITE: {defaultBlockState:()=>'cheio'}}
}
const js = fs.readFileSync(__dirname + '/../../pack/kubejs/server_scripts/08_ascension_ruas.js','utf8')
vm.runInNewContext(js, {
  global:editor.globalJS,
  console:{error: msg => {throw new Error(msg)}},
  Java:{loadClass:n=>api[n.split('.').pop()] || {}},
  ServerEvents:{tick:fn=>{tick=fn},unloaded:fn=>{unload=fn}},
  NativeEvents:{onEvent:(name,fn)=>{assert.ok(name.endsWith('ChunkEvent$Load')); onLoad=fn}}
})
function chunk(cx,cz) {
  const local = (x,z) => {assert.equal(x >> 4,cx); assert.equal(z >> 4,cz)}
  return editor.local({
    getPos:()=>({getMinBlockX:()=>cx*16, getMinBlockZ:()=>cz*16}),
    getHeight:(_,x,z)=>{assert.ok(!noEvento); leituras++;local(x,z); return pisos.get([x,z].join())?.y ?? 0},
    getBlockState:({x,y,z})=>{
      local(x,z)
      const piso = pisos.get([x,z].join())
      return {
        is:b=>piso && y===piso.y && piso.b===b,
        isAir:()=>piso && y>piso.y && !ocupados.has([x,y,z].join()),
        isFaceSturdy:()=>piso && y<=piso.y,
        getBlock:()=>piso?.b
      }
    },
    getAllReferences:()=>({isEmpty:()=>false, keySet:()=>({iterator:()=>{let ativo=true
      return {hasNext:()=>ativo, next:()=>{ativo=false; return 'ascension:' + input.cidade}}}})}),
    getReferencesForStructure:()=>({iterator:()=>{let ativo=true; return {hasNext:()=>ativo,nextLong:()=>{ativo=false;return 0}}}})
  },({x,y,z},face)=>{
      local(x,z)
      assert.ok(!ocupados.has([x,y,z].join()))
      ocupados.add([x,y,z].join())
      gravados.push([x,y,z,face])
    })
}
let tentativas=0, localPendente=3
const fonte = {
  getChunkNow:(x,z)=>localPendente-->0?null:chunk(x,z), ...editor.luz(),
  getChunkForLighting:(x,z)=>{
    assert.ok(!noEvento)
    if (tentativas++ < 4) return null
    if (tentativas < 12) return {hasPrimedHeightmap:()=>false, getHeight:()=>assert.fail('mapa não pronto')}
    return chunk(x,z)
  },
  getChunk:()=>assert.fail('consulta bloqueante')
}
const nivel = {isClientSide:()=>false,getChunkSource:()=>fonte,
  registryAccess:()=>({registryOrThrow:()=>({getKey:id=>id})})}
onLoad({isNewChunk:()=>false}) // reabertura de mundo não pode editar nada
for (const chave of new Set(input.pisos.map(([x,y,z])=>[x>>4,z>>4].join()))) {
  const c=chunk(...chave.split(',').map(Number))
  noEvento=true
  onLoad({isNewChunk:()=>true,getChunk:()=>c,getLevel:()=>nivel})
}
noEvento=false
for(let i=0;i<165;i++) tick({server:{overworld:()=>nivel}})
assert.equal(leituras===0,input.cidade!=='residential_suburb')
unload()
console.log(JSON.stringify(gravados))
