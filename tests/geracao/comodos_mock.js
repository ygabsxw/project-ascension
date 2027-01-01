// Reproduz intrusões depois de colocar o NBT. Não simula o custo do NeoForge.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict')
const editor = require('./editor_bairro_mock.js')
const pasta = __dirname+'/../../pack/kubejs/'
const dados = JSON.parse(fs.readFileSync(pasta+'config/ascension_comodos.json'))
const js = fs.readFileSync(pasta+'server_scripts/09_ascension_comodos.js','utf8')
// Setor só de dígitos: o JsonIO.read do KubeJS o transforma em número e estraga a máscara.
const soDigitos = '01020304050607071003000110040202'
assert.match(soDigitos,/^\d+$/)
const reaisSoDigitos = Object.values(dados).flatMap(Object.values).filter(s=>/^\d+$/.test(s)).length
assert.ok(reaisSoDigitos>0)
dados.residential_suburb_so_digitos = {'0,0':soDigitos}
// Como o readJson: JsonElement com .get, e String() de texto vem entre aspas. Não há read.
const elemento = v => v===undefined ? null : typeof v==='string'
  ? {getAsString:()=>v,toString:()=>JSON.stringify(v)}
  : {get:k=>elemento(Object.hasOwn(v,k)?v[k]:undefined)}
let load, tick, unload
const api = {
  Blocks:{CAVE_AIR:{defaultBlockState:()=> 'ar'}},
  BlockPos:editor.BlockPos,
  ChunkPos:{getX:()=>0,getZ:()=>0}
}
vm.runInNewContext(js,{
  global:editor.globalJS,
  console:{error:e=>assert.fail(e)},JsonIO:{readJson:()=>elemento(dados)},
  Java:{loadClass:n=>api[n.split('.').pop()]||{}},
  NativeEvents:{onEvent:(_,f)=>{load=f}},ServerEvents:{tick:f=>{tick=f},unloaded:f=>{unload=f}}
})
// O script lê o texto da lista de tags; o mock só distingue folha e tronco.
const estadoComTags = id => ({getTags:()=>({toList:()=>{
  const nome={folha:'minecraft:leaves',tronco:'minecraft:logs'}[id]||'minecraft:stone'
  return '[TagKey[minecraft:block / '+nome+']]'
}})})
let total=0
for (const [id,m] of Object.entries(dados)) {
  for(const [rot,a,b] of [['NONE',1,0],['CLOCKWISE_90',0,1],['CLOCKWISE_180',-1,0],['COUNTERCLOCKWISE_90',0,-1]]){
    const pontos=new Map(), chunks=new Set()
    for (const s of Object.values(m)) for (let i=0;i<s.length;i+=8) {
      const [y,v,u,w]=s.slice(i,i+8).match(/../g).map(n=>parseInt(n,16))
      for(const j of [u,w]){
        const x=-7+a*j-b*v,z=13+a*v+b*j
        pontos.set([x,y+52,z].join(),j===u?'folha':'tronco')
        chunks.add([x>>4,z>>4].join())
      }
    }
    const chaves=[...pontos.keys()]
    pontos.set(chaves[0],'pedra')
    const protegidos = new Map(chaves.slice(0,3).map(k=>[k,pontos.get(k)]))
    const p={getRotation:()=>rot,getPosition:()=>({getX:()=>-7,getY:()=>52,getZ:()=>13}),
      getBoundingBox:()=>({minX:()=>-200,minZ:()=>-200,maxX:()=>200,maxZ:()=>200}),
      getElement:()=> 'Single['+'ascension:'+id+']'}
    const iter=v=>({iterator:()=>{let ok=true;return{hasNext:()=>ok,next:()=>{ok=false;return v},nextLong:()=>{ok=false;return 0}}}})
    const key=q=>[q.x,q.y,q.z].join()
    const chunk=(x,z)=>editor.local({
      getPos:()=>({getMinBlockX:()=>x*16,getMinBlockZ:()=>z*16}),
      getAllReferences:()=>({isEmpty:()=>false,keySet:()=>iter('ascension:'+id.match(/^(residential_suburb|abandoned_hospital|shopping_arcade|metro_station_ruin|p19_city_(rescue_hq|sports_ground|mangrove_clinic))/)[1])}),
      getReferencesForStructure:()=>iter(0),getMinBuildHeight:()=>-64,getMaxBuildHeight:()=>320,getSectionIndex:y=>y>>4,getSection:()=>({maybeHas:f=>f(estadoComTags('folha'))}),
      getBlockState:q=>({...estadoComTags(pontos.get(key(q))),hasBlockEntity:()=>key(q)===chaves[1],getFluidState:()=>({isEmpty:()=>key(q)!==chaves[2]})}),
    },(q,v)=>{assert.equal(x,q.x>>4);assert.equal(z,q.z>>4);assert.equal(v,'ar');assert.ok(['folha','tronco'].includes(pontos.get(key(q))));pontos.delete(key(q));total++})
    let atraso=2, localPendente=3
    const fonte={getChunkNow:(x,z)=>localPendente-->0?null:chunk(x,z),...editor.luz(),getChunkForLighting:()=>atraso-->0?null:{
      getStartForStructure:()=>({isValid:()=>true,getPieces:()=>({size:()=>1,get:()=>p})})}}
    const nivel={isClientSide:()=>false,getChunkSource:()=>fonte,registryAccess:()=>({registryOrThrow:()=>({getKey:x=>x})})}
    load({isNewChunk:()=>false})
    for (const k of chunks)load({isNewChunk:()=>true,getLevel:()=>nivel,getChunk:()=>chunk(...k.split(',').map(Number))})
    for(let i=0;i<205;i++)tick({server:{overworld:()=>nivel}})
    assert.deepEqual(pontos,protegidos,id+' '+rot)
    unload()
  }
}
console.log(Object.keys(dados).length,'máscaras x 4 rotações (1 sintética só de dígitos;',
  reaisSoDigitos,'setores reais só de dígitos). Intrusões removidas:',total)
