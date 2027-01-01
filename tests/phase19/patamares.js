const fs = require('fs'), vm=require('vm')
const data = JSON.parse(fs.readFileSync(0, 'utf8'))
const codigo = fs.readFileSync(data.script,'utf8')
vm.runInThisContext(codigo.split('// NeoForge')[0])
const caixas=data.boxes.map(c => patCaixa(...c))
const {x0,z0,sx,sz}=data
const pesos=[]
for(let x=x0; x<x0+sx; x++)
  for(let z=z0; z<z0+sz; z++) pesos.push(patPeso(x,z,caixas))
let saida=[]
for(const nat of data.terrenos) {
  let altura=nat.slice(), escadas=[]
  for(let a=x0&~15;a<x0+sx;a+=16) for(let b=z0&~15;b<z0+sz;b+=16){
    let cols=[]
    for(let x=a;x<a+16;x++) for(let z=b;z<b+16;z++) {
      let p=(x-x0)*sz+z-z0
      if(x<x0||z<z0||x>=x0+sx||z>=z0+sz||pesos[p]<0||(pesos[p]>=1 && x!==data.cx && z!==data.cz))continue
      altura[p]=patCota(nat[p],0,pesos[p])
      cols[16*(x-a)+z-b]={x,z,y:altura[p],mudou:altura[p]!==nat[p]}
    }
    patTrilhas(a,b,cols,(de,ate)=>escadas.push([de.x,de.z,de.y,ate.y]),data.cx,data.cz)
  }
  saida.push([altura,escadas])
}
process.stdout.write(JSON.stringify(saida))
