// O gancho do Sable é em LevelChunk. A seção recebe coordenadas locais.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict')
const tipos = ['MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES','OCEAN_FLOOR','WORLD_SURFACE']
const globalJS = {}
const api = {'Heightmap$Types':Object.fromEntries(tipos.map(t=>[t,t])),SectionPos:{of:p=>p}}
const path = __dirname+'/../../pack/kubejs/startup_scripts/02_ascension_bairros.js'
vm.runInNewContext(fs.readFileSync(path,'utf8'), {
  global:globalJS, Java:{loadClass:n=>api[n.split('.').pop()]}
})

class BlockPos {
  constructor(x,y,z){this.x=x;this.y=y;this.z=z}
  getX(){return this.x}
  getY(){return this.y}
  getZ(){return this.z}
}

function local(c, escrever) {
  let salvo=false, atualizadas=new Set(), ceu=false, ultima
  const {getMinBlockX, getMinBlockZ}=c.getPos()
  const anterior=c.getSection
  function verificar(x,y,z){
    assert.deepEqual([getMinBlockX()+x,y,getMinBlockZ()+z],ultima)
  }
  return Object.assign(c,{
    getMinBuildHeight:()=>-64,getMaxBuildHeight:()=>320,
    getSectionIndex:y=>(y>>4)+4,
    getSection:i=>{
      let vazia=true
      return {...(anterior?anterior(i):{}),hasOnlyAir:()=>vazia,
        setBlockState:(x,y,z,b)=>{
          assert.ok([x,y,z].every(k=>k>=0 && k<16))
          ultima=[getMinBlockX()+x,16*(i-4)+y,getMinBlockZ()+z]
          vazia=salvo=ceu=false
          atualizadas.clear()
          escrever(new BlockPos(...ultima),b)
        }}
    },
    setBlockState:()=>assert.fail('escrita via LevelChunk interceptada pelo Sable'),
    setUnsaved:v=>{salvo=v},
    hasPrimedHeightmap:t=>tipos.includes(t),
    getOrCreateHeightmapUnprimed:t=>({update:(x,y,z)=>{verificar(x,y,z);atualizadas.add(t)}}),
    getSkyLightSources:()=>({update:(chunk,x,y,z)=>{
      assert.equal(chunk,c)
      verificar(x,y,z)
      assert.ok(salvo)
      assert.deepEqual(atualizadas,new Set(tipos))
      ceu=true
    }}),
    conferido:()=>ceu
  })
}

function luz(){
  let status, luz
  return {
    getLightEngine:()=>({
      updateSectionStatus:(pos,vazia)=>{assert.equal(vazia,false);status=pos},
      checkBlock:p=>{assert.equal(status,p);luz=p}
    }),
    blockChanged:p=>{assert.equal(luz,p);luz=status=null}
  }
}

if (require.main===module) {
  let n=0
  const c=local({getPos:()=>({getMinBlockX:()=>-32,getMinBlockZ:()=>16})},p=>{
    assert.deepEqual([p.x,p.y,p.z],[-17,-47,16]); n++
  })
  const edit=globalJS.ascensionEditorBairro(c,luz())
  assert.equal(edit(new BlockPos(-16,-47,16),'pedra'),false)
  assert.equal(edit(new BlockPos(-17,-65,16),'pedra'),false)
  assert.equal(edit(new BlockPos(-17,-47,16),'pedra'),true)
  assert.equal(n,1)
  assert.ok(c.conferido())
  c.hasPrimedHeightmap=()=>false
  assert.equal(globalJS.ascensionEditorBairro(c,luz()),null)
  console.log('Escrita na seção, quatro mapas, luz, persistência, cache e limites conferidos.')
}
module.exports={globalJS,BlockPos,local,luz}
