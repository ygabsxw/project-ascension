// Orthographic preview of the native cuboids and 4x4 atlas tiles embedded from the JAR.
// Resolve depth per pixel so blades and rivets can intersect at any viewing angle.
function texel(a,b,f){
  return a>b?a-1-Math.floor(f*(a-b)):Math.floor(a+f*(b-a));
}
function drawTool(canvas, tool, atlas, yaw, pitch, roll) {
  const size=canvas.width, ctx=canvas.getContext('2d');
  const cache=tool.background;
  const frame=cache?cache.working:ctx.createImageData(size,size);
  const depth=cache?cache.z:new Float32Array(size*size).fill(-Infinity);
  if(cache){frame.data.set(cache.frame.data);depth.set(cache.depth)}
  const rad=Math.PI/180, ax=pitch*rad, ay=yaw*rad, az=roll*rad;
  const scale=size/(tool.span||(tool.cube?29:19));
  const turn=(x,y,a)=>[x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a)];
  const sub=(a,b)=>a.map((n,i)=>n-b[i]);
  for (const [x,y,z,w,h,d,tilt,tile,tint,itemAtlas,placement,quad,glow] of tool.parts) {
    const nodes=Array.from({length:quad?3:8},(_,i)=>{
      let [a,b]=turn((i&1?1:-1)*w/2,(i&2?1:-1)*h/2,rad*tilt);
      let c=z+(i&4?1:-1)*d/2;
      if(quad) [a,b,c]=quad[i];
      if(placement){
        const [tx,ty,tz,k,flat]=placement;
        a+=x; b+=y;
        if(flat) [b,c]=[c,-b];
        a=tx+k*a; b=ty+k*b; c=tz+k*c;
      }else [a,b]=turn(a+x,b+y,az);
      [c,a]=turn(c,a,ay);
      [b,c]=turn(b-(tool.rise||0),c,ax);
      return [size/2+a*scale,size/2-b*scale,c*scale];
    });
    // Three indices per face: top left, top right, bottom left.
    const faces=quad?[[0,1,2]]:[[6,7,4],[3,2,1],[2,6,0],[7,3,5],[2,3,6],[4,5,0]];
    for (const [face,[l,r,b]] of faces.entries()) {
      const uv=Array.isArray(tile) && tile[face];
      if(tool.cube && !uv) continue;
      const p=nodes[l], u=sub(nodes[r],p), v=sub(nodes[b],p);
      const det=u[0]*v[1]-u[1]*v[0];
      if(det<.001) continue;
      const nx=u[2]*v[1]-u[1]*v[2], ny=u[0]*v[2]-u[2]*v[0];
      const light=.72+.48*Math.max(0,(-.46*nx-.68*ny+.58*det)/Math.hypot(nx,ny,det));
      const low=i=>Math.max(0,Math.floor(p[i]+Math.min(0,u[i])+Math.min(0,v[i])));
      const high=i=>Math.min(size,Math.ceil(p[i]+Math.max(0,u[i])+Math.max(0,v[i])));
      const x0=low(0), x1=high(0), y0=low(1), y1=high(1);
      for(let j=y0;j<y1;j++) for(let i=x0;i<x1;i++){
        const dx=i+.5-p[0], dy=j+.5-p[1];
        const s=(dx*v[1]-dy*v[0])/det, t=(dy*u[0]-dx*u[1])/det;
        if(s<0 || s>=1 || t<0 || t>=1) continue;
        const k=j*size+i, near=p[2]+s*u[2]+t*v[2];
        if(near<=depth[k]) continue;
        const rgb=uv ? (itemAtlas||atlas)[texel(uv[1],uv[3],t)][texel(uv[0],uv[2],s)]
                     : atlas[tile][(t*4|0)*4+(s*4|0)];
        if(!rgb) continue;
        depth[k]=near;
        for(let c=0;c<3;c++){
          let value=rgb[c]*(tint?tint[c]:light);
          if(glow) value=value*glow.tint[c]*(1-glow.flash)+255*glow.flash;
          frame.data[4*k+c]=value;
        }
        frame.data[4*k+3]=255;
      }
    }
  }
  for(const [x,y,z,r,opacity] of tool.steam||[]){
    const [side,sx]=turn(z,x,ay), [sy,near]=turn(y,side,ax);
    const cx=size*.5+sx*scale,cy=size*.5-sy*scale,R=r*scale;
    // Soft stepped edges and a cooler shadow on the underside of each puff.
    const grain=Math.max(1,Math.round(R/5));
    for(let j=Math.max(0,Math.floor(cy-R));j<Math.min(size,cy+R);j++){
      for(let i=Math.max(0,Math.floor(cx-R));i<Math.min(size,cx+R);i++){
        const k=j*size+i;
        if(near*scale<depth[k]) continue;
        const dx=(Math.floor(i/grain)*grain+grain*.5-cx)/R;
        const dy=(Math.floor(j/grain)*grain+grain*.5-cy)/R;
        const alpha=opacity*Math.min(1,(1-dx*dx-dy*dy)*2);
        if(alpha<=0) continue;
        const base=(1-alpha)*frame.data[k*4+3]/255,total=alpha+base;
        for(let c=0;c<3;c++) frame.data[k*4+c]=(frame.data[k*4+c]*base+(213+10*c-18*dy)*alpha)/total;
        frame.data[k*4+3]=total*255;
      }
    }
  }
  ctx.putImageData(frame,0,0);
  return {frame,depth};
}

const {families,specials,accessories,minerals,star,cartridges,workshop}=JSON.parse(document.querySelector('#forge-data').textContent);
// Preserve baked faces with compound rotations, including mirrored limbs.
for(const piece of workshop.gear){
  if(!piece.short) continue;
  piece.parts=piece.parts.map(box=>[...box.slice(0,8),null,null,null,box[8]]);
  const family=families.find(f=>piece.id.startsWith(f.family+'_'));
  family.tools.push({...piece,id:'ascensioncore:'+piece.id,suit:true,span:21,cube:true});
}
const preview=document.querySelector('#preview');
const rack=document.querySelector('#rack');
const names=['Picareta','Machado','Espada','Pá','Enxada'];
const familyPicker=document.querySelector('#alloy');
const slider=document.querySelector('#azimuth');
const deposit=document.querySelector('#deposit');
for(const group of minerals) deposit.add(new Option(group.title));
const starSelector=document.querySelector('#star-series');
const starButtons=starSelector.querySelectorAll('button');
let starPage=0;
const grade=document.querySelector('#module-grade');
const stationControls=document.querySelector('#station-controls');
const stationModule=document.querySelector('#station-module');
const stationIndex=workshop.items.findIndex(tool=>tool.screens);
for(const module of cartridges) stationModule.add(new Option('T'+module.tier+' · '+module.title,module.id));
stationModule.value='ascensioncore:module_efficiency';
function replayStation(){
  alternate=true;
  paused=false;
  motionTime=0;
  refresh();
}
const stationGear=document.querySelector('#station-gear');
function filterGear(){
  const previous=stationGear.value;
  stationGear.replaceChildren();
  workshop.gear.forEach((piece,i)=>{
    if(piece.fits.includes(stationModule.value)) stationGear.add(new Option(piece.title,i));
  });
  const keep=Array.from(stationGear.options).find(o=>o.value===previous);
  const preferred=Array.from(stationGear.options).find(o=>workshop.gear[o.value].id.startsWith('ascension_'));
  (keep||preferred||stationGear.options[0]).selected=true;
}
filterGear();
stationModule.onchange=()=>{filterGear(); replayStation()};
stationGear.onchange=replayStation;
document.querySelector('#station-repeat').onclick=replayStation;
const assemblyView=document.querySelector('#assembly-view');
const assemblyButtons=assemblyView.querySelectorAll('button');
let assembled=true, closeup=false, stacked=false;
const stackView=document.querySelector('#stack-view');
const stackButtons=stackView.querySelectorAll('button');
stackButtons.forEach((b,i)=>b.onclick=()=>{stacked=!!i; refresh()});
assemblyButtons.forEach((b,i)=>b.onclick=()=>{assembled=i===0; closeup=i===2; refresh()});
for(const tool of workshop.items) tool.atlas=workshop.atlas;
const collections={
  '#industria':{items:workshop.items,labels:['Repouso','Em operação'],roll:0},
  '#modulos':{items:cartridges,labels:[],roll:0},
  '#estrela':{get items(){return star[starPage]},labels:[],roll:0},
  '#materiais':{labels:[],roll:0,mineral:true},
  '#ferramentas':{labels:['Atual','3D anterior'],roll:-27},
  '#especiais':{items:specials,labels:['Individual','Área'],roll:-27},
  '#acessorios':{items:accessories,labels:['Desligado','Ligado'],roll:0}
};
function currentFamily(){
  return currentSet.mineral?minerals[deposit.selectedIndex]:families[familyPicker.selectedIndex];
}
let currentSet=collections['#ferramentas'];
let selected=0, pitch=12, roll=currentSet.roll, alternate=false;
const versions=document.querySelector('.versions');
const versionButtons=versions.querySelectorAll('button');
versionButtons.forEach((button,i)=>button.onclick=()=>{
  alternate=i===1;
  if(currentSet.items===workshop.items && selected===stationIndex) motionTime=0;
  paused=false;
  refresh();
});
for(const family of families) familyPicker.add(new Option(family.title));
const buttons=Array.from({length:Math.max(cartridges.length,names.length,specials.length,accessories.length,...minerals.map(m=>m.tools.length),...star.map(group=>group.length))},(_,index)=>{
  const button=document.createElement('button');
  button.innerHTML='<canvas width="144" height="144"></canvas><span></span>';
  button.onclick=()=>{
    const tools=currentSet.items||currentFamily().tools;
    const changePose=!!tools[selected]?.suit!==!!tools[index].suit;
    selected=index;
    if(changePose) resetView();
    if(currentSet.items===workshop.items && (tools[index].screens||tools[index].effect||tools[index].structure)){
      if(tools[index].stack) stacked=tools[index].effect==='coil';
      motionTime=0;
      alternate=!reduceMotion.matches;
      paused=false;
      resetView();
    }
    refresh();
  };
  rack.append(button);
  return button;
});
starButtons.forEach((button,i)=>button.onclick=()=>{
  if(starPage===i) return;
  starPage=i;
  selected=i===1?star[1].findIndex(t=>t.id==='ascensioncore:ascension_star'):0;
  refresh();
});
function resetView(){
  const industrial=currentSet.items===workshop.items;
  if(industrial && selected===stationIndex){
    slider.value=-30;
    pitch=32;
    roll=0;
    return;
  }
  slider.value=industrial?-37:currentSet.items===cartridges?-30:-26;
  pitch=industrial?(selected===0?31:20):currentSet.mineral?20:12;
  roll=(currentSet.items||currentFamily().tools)[selected]?.suit?0:currentSet.roll;
}
function showForge(hash){
  const station=hash==='#estacao';
  const next=station?collections['#industria']:collections[hash];
  if(station){
    currentSet=next;
    selected=stationIndex;
    alternate=!reduceMotion.matches;
    paused=false;
    motionTime=0;
    resetView();
  }else if (next!==currentSet){
    currentSet=next;
    selected=0;
    starPage=0;
    assembled=true;
    closeup=false;
    alternate=hash==='#industria' && !reduceMotion.matches;
    paused=false;
    resetView();
  }
  const section=document.querySelector(hash);
  const forge=document.querySelector('.forge');
  if(forge.parentElement!==section) section.querySelector('p').after(forge);
  document.querySelector('.series').hidden=!!currentSet.items||!!currentSet.mineral;
  document.querySelector('#mineral-series').hidden=!currentSet.mineral;
  starSelector.hidden=hash!=='#estrela';
  versions.setAttribute('aria-label',currentSet.items?'Modo de uso':'Versão do modelo');
  refresh();
}
// Cache both the colour and depth of stationary parts while the camera is still.
// A moving punch behind a column must disappear behind it at every angle.
let background=null, animationFrame=0, lastFrame=0, motionTime=0;
const pauseMotion=document.querySelector('#pause-motion');
const reduceMotion=window.matchMedia('(prefers-reduced-motion: reduce)');
let paused=false, inView=true;
pauseMotion.onclick=()=>{
  paused=!paused;
  refresh();
};
function stroke(ticks){
  const t=ticks%32, u=Math.max(0,Math.min(1,(t-3)/7,(26-t)/12));
  return u*u*(3-2*u);
}
function panelLight(parts,boxes,[dx,dy,dz],tint=[1,1,1]){
  for(const [x,y,z,...rest] of boxes) parts.push([x+dx,y+dy,z+dz,...rest,tint]);
}
function pressure(parts,ticks,pos,delay){
  panelLight(parts,workshop.effects.retort[Math.floor((ticks+delay)%32/4)],pos);
}
function resonate(parts,ticks,pos,bridge=false){
  panelLight(parts,workshop.effects.resonance[Math.floor((ticks+(bridge?32:0))%40/4)],pos);
}
function winding(parts,ticks,[ox,oy,oz],tower){
  const wave=(tower?ticks%40/4:ticks%20/5)-1;
  if(!tower && wave>1){
    const glow=Math.min(wave-1,3-wave);
    panelLight(parts,workshop.effects.tip,[ox,oy,oz],[.58+.42*glow,.39+.61*glow,.22+.78*glow*glow]);
  }
  for(let i=0;i<(tower?8:2);i++){
    const d=wave-i;
    if(d<=-1 || d>=2) continue;
    const intensity=d<0?1+d:1-d/2, height=.92*intensity;
    const y=3.5+3*(i%4)+16*Math.floor(i/4)+(.95-height)*Math.max(-1,Math.min(1,d));
    const tint=[.86+.14*intensity,.28+.72*intensity,.07+.87*intensity*intensity];
    for(const [x,,z,w,h,depth,angle,uv] of workshop.effects.band)
      parts.push([ox+x,oy+y-8,oz+z,w,h*height,depth,angle,uv,tint]);
  }
}
function grilles(parts,ticks,bases){
  for(let i=0;i<4;i++){
    const d=ticks%32/6.4-1-i;
    if(d<=-1 || d>=2) continue;
    const intensity=d<0?1+d:1-d/2;
    const tint=[.3+.5*intensity,.48+.52*intensity,.28+.58*intensity];
    for(const [ox,oy,oz] of bases){
      for(const [x,,z,w,h,depth,angle,uv] of workshop.effects.green)
        parts.push([ox+x,oy+5.6875+.875*i-8,oz+z,w,h*.27*intensity,depth,angle,uv,tint]);
    }
  }
}
function punch(parts,ticks,[ox,oy,oz]){
  const travel=3*stroke(ticks+32+7*oz/16);
  for(const [x,y,z,...rest] of workshop.effects.punch) parts.push([x+ox,y+oy-travel,z+oz,...rest]);
}
function displayPart(tool){
  const pair=stacked && tool.stack;
  const parts=(pair||tool.parts).slice();
  if(alternate){
    if(tool.effect==='press') punch(parts,motionTime,[0,0,0]);
    if(tool.effect==='grille') grilles(parts,motionTime,[[0,0,0]]);
    if(tool.effect==='coil') winding(parts,motionTime,[0,pair?-8:0,0],!!pair);
    if(tool.effect==='resonance') resonate(parts,motionTime,[0,0,0]);
    if(tool.effect==='retort'){
      pressure(parts,motionTime,[0,pair?-8:0,0],12);
      if(pair) pressure(parts,motionTime,[0,8,0],8);
    }
  }
  drawTool(preview,{parts,cube:true,span:pair?40:28},tool.atlas,+slider.value,pitch,roll);
}
function machinery(tool,ticks){
  const parts=[], steam=[];
  if(tool.bases && (assembled || closeup)){
    grilles(parts,ticks,closeup?[[0,0,0]]:tool.bases);
    if(closeup) return {parts,steam};
  }
  if(tool.rotor){
    const angle=ticks%80*4.5, r=angle*Math.PI/180;
    if(!closeup) for(const [x,y,z,w,h,d,,tile] of tool.rotor){
      const a=x*.95,b=(y-1.5)*.95;
      parts.push([a*Math.cos(r)-b*Math.sin(r),1.5+a*Math.sin(r)+b*Math.cos(r),z,
                  w*.95,h*.95,d,angle,tile]);
    }
    if(closeup) winding(parts,ticks,[0,-8,0],true);
    else if(assembled){
      for(const pos of tool.coils) if(pos[1]===0) winding(parts,ticks,pos,pos[2]<0);
      for(const pos of tool.casings) resonate(parts,ticks,pos,pos[1]>0);
    }
  }else if(tool.gripper){
    for(const [x,y,...rest] of tool.gripper) parts.push([x,y+1-2*stroke(ticks),...rest]);
    if(assembled) for(const pos of tool.heads) punch(parts,ticks,pos);
  }else{
    // The offline demonstration uses a 100-tick Ascendium batch.
    const age=ticks%100;
    if(age<22){
      const intensity=Math.min(1,(age+1)/3,(22-age)/10);
      panelLight(parts,workshop.effects.bolt,[0,0,0],[1,.65+.35*intensity,.12+.8*intensity]);
    }
    if(assembled) for(const pos of tool.retorts)
      pressure(parts,ticks,pos,(pos[0]>0?16:0)+12-pos[1]/4);
    // The column caps alternate every 16 ticks, with a smaller bleed at the panel.
    for(const [i,[x,y,z]] of tool.vents.entries()){
      const side=Math.sign(x), phase=(ticks+16*i)%32;
      const p=phase/17;
      if(p<1) steam.push([side*(5.5+.6*p),7.5+6*p,4.6+p, .45+1.25*p,.68*(1-p)]);
      if(assembled) for(let n=0;n<3;n++){
        const f=((phase+32-2*n)%32)/24;
        if(f>=1) continue;
        const spread=1+2.4*f;
        // Uneven lobes separate as the exhaust rises and dissipates.
        for(let j=0;j<3;j++){
          const angle=j*2.1+n+f*2;
          steam.push([x+side*(2.4*f+Math.sin(angle)*spread*.76),
                      y+.5+11*f+Math.cos(angle)*spread*.65,z+Math.sin(5*f+n+j)*spread*.65,
                      spread*(1-j*.13),.58*(1-f)]);
        }
      }
    }
  }
  return {parts,steam};
}
function displayStation(tool){
  const screen=tool.screens[stationModule.value];
  const age=motionTime%100-8;
  const parts=tool.parts.slice();
  // Native model coordinates are relative to (8,8,8). Mirror StationRenderer.
  function item(model,placement,glow){
    for(const box of model.parts) parts.push([...box.slice(0,8),null,model.atlas,placement,box[11],glow]);
  }
  function ease(start,end){
    const t=Math.max(0,Math.min(1,(age-start)/(end-start)));
    return t*t*(3-2*t);
  }
  if(age<80){
    const gear=workshop.gear[stationGear.value];
    const pulse=ease(41,48)*(1-ease(48,56));
    const glow=pulse>0?{tint:screen.signal.map(c=>1-pulse+pulse*c/255),flash:Math.round(pulse*12)/20}:null;
    const scale=gear.upright ? .34 : .47;
    item(gear,[0,3.64+scale*gear.depth,gear.upright?4.25:3.5,scale,!gear.upright],glow);
    const front=(age-28)/2-1;
    for(let i=0;i<8;i++){
      const d=front-i;
      if(d<=-1 || age>=57) continue;
      const gain=(d<0?1+d:1-.32*Math.min(1,d/3))*(1-ease(49,57));
      const core=.39*Math.max(0,1-Math.abs(d))+.22*ease(44,48)*(1-ease(48,53));
      const tint=screen.signal.map((c,j)=>Math.min(1,core+(1-gain)*[.12,.16,.2][j]+gain*c/255));
      panelLight(parts,tool.rails[i===0?0:i===7?2:1],[0,0,i*.75],tint);
    }
    for(const box of screen.parts) parts.push([...box,[1,1,1]]);
    if(age>=0 && age<66){
      const y=7.73+4*(1-ease(5,28))-9.35*ease(49,66);
      item(cartridges[stationModule.selectedIndex],[.25,y,-1.8,.5,false]);
    }
    const t=age-28;
    for(const [i,model] of tool.contacts.entries()){
      if(t<i*4 || t>=46) continue;
      const flash=Math.max(0,1-Math.abs(t-20)/5);
      const brightness=Math.min(1,(t-4*i)/2,(46-t)/10);
      const tint=screen.signal.map(c=>(c+(255-c)*flash)*brightness/255);
      for(const box of model) parts.push([...box,tint]);
    }
  }
  drawTool(preview,{parts,cube:true,span:31,rise:1},tool.atlas,+slider.value,pitch,roll);
}
function paintMachine(tool){
  const span=assembled?tool.span:closeup && tool.rotor?40:29, center=assembled?tool.center:[0,0,0];
  const offset=([x,y,z,...rest])=>[x-center[0],y-center[1],z-center[2],...rest];
  const key=[tool.id,assembled,closeup,slider.value,pitch,roll].join('/');
  if(background?.key!==key){
    const parts=closeup?tool.closeup:assembled?tool.structure.concat(tool.variant).map(offset):tool.variant;
    background={key,...drawTool(preview,{parts,cube:true,span},tool.atlas,+slider.value,pitch,roll)};
    background.working=preview.getContext('2d').createImageData(preview.width,preview.height);
    background.z=new Float32Array(background.depth.length);
  }
  const {parts,steam}=machinery(tool,motionTime);
  drawTool(preview,{parts:parts.map(offset),steam:steam.map(offset),cube:true,span,background},
           tool.atlas,+slider.value,pitch,roll);
}
function animate(now){
  if(!inView || document.hidden || !alternate || paused || currentSet.items!==workshop.items ||
     preview.closest('section').hidden) return;
  if(!lastFrame) lastFrame=now;
  if(now-lastFrame>=1000/30-1){
    motionTime=(motionTime+Math.min(100,now-lastFrame)/50)%1600;
    lastFrame=now;
    paint();
  }
  animationFrame=requestAnimationFrame(animate);
}
function scheduleMotion(){
  cancelAnimationFrame(animationFrame);
  lastFrame=0;
  if(!pauseMotion.hidden && !paused && !document.hidden) animationFrame=requestAnimationFrame(animate);
}
document.addEventListener('visibilitychange',scheduleMotion);
new IntersectionObserver(([entry])=>{
  inView=entry.isIntersecting;
  scheduleMotion();
}).observe(preview);
function paint(){
  const family=currentFamily();
  const tool=(currentSet.items||family.tools)[selected];
  if(tool.effect) return displayPart(tool);
  if(tool.screens && alternate) return displayStation(tool);
  if(tool.structure && alternate) return paintMachine(tool);
  if(tool.structure && closeup){
    drawTool(preview,{parts:tool.closeup,cube:true,span:tool.rotor?40:29},tool.atlas,+slider.value,pitch,roll);
    return;
  }
  const parts=alternate ? (tool.variant||tool.previous) : tool.parts;
  if(tool.structure && assembled){
    const boxes=parts.concat(tool.structure).map(([x,y,z,...rest])=>
      [x-tool.center[0],y-tool.center[1],z-tool.center[2],...rest]);
    drawTool(preview,{parts:boxes,cube:true,span:tool.span},tool.atlas,+slider.value,pitch,roll);
  }else drawTool(preview,{parts,cube:tool.cube,span:tool.screens?31:tool.span,rise:tool.screens?1:0},tool.atlas||family.atlas,+slider.value,pitch,roll);
}
function refresh(){
  const family=currentFamily();
  const tools=currentSet.items||family.tools, tool=tools[selected];
  stationControls.hidden=!tool.screens;
  const labels=tool.screens?['Repouso','Instalação']:currentSet.labels;
  versionButtons.forEach((b,i)=>b.textContent=labels[i]);
  versions.hidden=!(tool.variant||tool.previous||tool.screens||tool.effect);
  if(versions.hidden) alternate=false;
  versionButtons.forEach((b,i)=>b.setAttribute('aria-pressed',i===Number(alternate)));
  assemblyView.hidden=!tool.structure;
  stackView.hidden=!tool.stack;
  stackButtons.forEach((b,i)=>b.setAttribute('aria-pressed',i===Number(stacked)));
  pauseMotion.hidden=!((tool.structure||tool.screens||tool.effect) && alternate);
  pauseMotion.textContent=paused?'Retomar animação':'Pausar animação';
  if(!tool.structure) background=null;
  scheduleMotion();
  assemblyButtons[2].textContent=tool.rotor?'Torre':'Base';
  assemblyButtons.forEach((b,i)=>b.setAttribute('aria-pressed',i===(closeup?2:assembled?0:1)));
  grade.hidden=tools!==cartridges;
  if(!grade.hidden) grade.textContent='T'+tool.tier+' · '+tool.target+' · '+tool.points+(tool.points==='1'?' ponto':' pontos');
  const state=versions.hidden?'':' · '+labels[Number(alternate)];
  preview.setAttribute('aria-label',tool.title+state);
  document.querySelector('.swatch').hidden=!!tool.cube;
  if(tool.sprite) document.querySelector('#original').src=tool.sprite;
  starButtons.forEach((b,i)=>b.setAttribute('aria-pressed',i===starPage));
  if(currentSet.mineral) document.querySelector('#site').textContent=family.site;
  document.querySelector('#forge-title').textContent=tool.screens && preview.closest('section').id==='estacao'
    ? cartridges[stationModule.selectedIndex].title : tool.title;
  document.querySelector('#forge-detail').textContent=tool.detail||family.detail;
  for(const [i,b] of buttons.entries()){
    b.hidden=!tools[i];
    if(b.hidden) continue;
    b.setAttribute('aria-pressed',i===selected);
    if(tools===cartridges && b.dataset.cartridge===tools[i].id) continue;
    b.dataset.cartridge=tools===cartridges?tools[i].id:'';
    b.title=tools[i].title;
    b.setAttribute('aria-label',tools[i].title);
    b.lastChild.textContent=tools[i].short||names[i]||tools[i].title;
    const parts=(alternate && tools[i].variant)||tools[i].parts;
    drawTool(b.firstChild,{parts:tools[i].structure?tools[i].parts:parts,cube:tools[i].cube,span:tools[i].suit?tools[i].span:undefined},tools[i].atlas||family.atlas,-25,currentSet.mineral?21:14,currentSet.roll && !tools[i].suit? -38:0);
  }
  paint();
}
familyPicker.onchange=()=>{
  const tools=currentFamily().tools;
  const slot=buttons[selected].lastChild.textContent;
  const match=tools.findIndex(t=>t.suit && t.short===slot);
  selected=match>=0?match:tools[0].suit?0:selected;
  resetView();
  refresh();
};
deposit.onchange=()=>{
  if(selected>=currentFamily().tools.length) selected=0;
  refresh();
};
slider.oninput=paint;
for(const b of document.querySelectorAll('[data-view]')){
  b.onclick=()=>{
    if(b.dataset.view==='perspective') resetView();
    else {
      const [y,x,z]=b.dataset.view.split(',').map(Number);
      slider.value=y; pitch=x; roll=z;
    }
    paint();
  };
}
let drag=null;
preview.onpointerdown=e=>{
  drag=[e.clientX,e.clientY,+slider.value,pitch];
  preview.setPointerCapture(e.pointerId);
};
preview.onpointermove=e=>{
  if(!drag || !preview.hasPointerCapture(e.pointerId)) return;
  slider.value=Math.round(((drag[2]+(e.clientX-drag[0])*.83)%360+540)%360-180);
  pitch=Math.min(85,Math.max(-85,drag[3]+(e.clientY-drag[1])*.6));
  paint();
};
preview.onlostpointercapture=()=>{drag=null};
refresh();

// Keep the searchable item list in sync with the viewer.
function linkTool(tool,i,hash,j){
  const group=collections[hash];
  const card=document.querySelector('[data-item="'+tool.id+'"]');
  const icon=document.createElement('canvas');
  icon.width=icon.height=104;
  drawTool(icon,tool,tool.atlas||families[j].atlas,-22,14,group.roll && !tool.suit? -38:0);
  card.querySelector('img').replaceWith(icon);
  const link=document.createElement('a');
  link.href=hash;
  link.textContent='Ver em 3D';
  link.onclick=()=>{
    if(hash==='#estrela') starPage=j;
    else if(group.mineral) deposit.selectedIndex=j;
    else if(!group.items) familyPicker.selectedIndex=j;
    currentSet=group;
    assembled=true;
    closeup=false;
    selected=i;
    paused=false;
    alternate=!!(tool.screens||tool.effect) && !reduceMotion.matches;
    stacked=tool.effect==='coil';
    motionTime=0;
    resetView();
  };
  card.append(link);
  if(hash==='#modulos'){
    const moduleCard=document.querySelector('[data-module="'+tool.id+'"]');
    const button=document.createElement('button');
    button.textContent='Ver em 3D';
    button.setAttribute('aria-label','Ver '+tool.title+' em 3D');
    button.onclick=()=>{
      link.onclick();
      refresh();
      preview.closest('.forge').scrollIntoView({block:'center'});
      buttons[i].focus({preventScroll:true});
    };
    moduleCard.append(button);
    const thumb=document.createElement('canvas');
    thumb.width=thumb.height=icon.width;
    thumb.getContext('2d').drawImage(icon,0,0);
    moduleCard.querySelector('img').replaceWith(thumb);
  }
}
minerals.forEach((family,j)=>family.tools.forEach((tool,i)=>linkTool(tool,i,'#materiais',j)));
families.forEach((family,j)=>family.tools.forEach((tool,i)=>linkTool(tool,i,'#ferramentas',j)));
for(const [hash,group] of Object.entries(collections)){
  if(hash==='#estrela') star.forEach((page,j)=>page.forEach((tool,i)=>linkTool(tool,i,hash,j)));
  else group.items?.forEach((tool,i)=>linkTool(tool,i,hash));
}
