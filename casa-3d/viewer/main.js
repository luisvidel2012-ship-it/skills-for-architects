import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
// nombre de capa: [etiqueta, color, opacidad, contorno, estructura metálica]
const LAYERS = {
  terreno:['Terreno',0x6b5441], cimientos:['Fundación corrida',0x9b9a95,1,1], radier:['Radier',0xb0afaa,1,1], encofrado:['Encofrado de fundación (tablas)',0xd9b073,1,1], muros_ext:['Muros exteriores (OSB)',0xf3f3ef,1,1],
  revestimiento:['Revestimiento exterior (tablas)',0xf8f8f4],
  tabiques:['Tabiques interiores (OSB)',0xe9e7e0,1,1], muros_estructura:['Estructura de muros (Metalcon)',0xaab0b6,1,0,1],
  frontones:['Frontones',0xf3f3ef,1,1], ventanas_marcos:['Marcos de ventana (madera)',0xb9631a], ventanas_vidrio:['Vidrios',0x7f97a8,.45],
  puertas:['Puertas',0xa85a1a], estructura_techo:['Estructura de techo (Metalcon)',0xb7bdc3,1,0,1], cubierta:['Cubierta',0x26272a,1,1],
  madera:['Tapacanes y aleros (madera)',0xb9631a]
};
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x8fbbe6);
const cam = new THREE.PerspectiveCamera(40, 1, 0.5, 120);
const rd = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true}); rd.localClippingEnabled = true;
rd.shadowMap.enabled = true; document.getElementById('v').appendChild(rd.domElement);
scene.add(new THREE.HemisphereLight(0xffffff, 0x6b5441, 1.5));
const sun = new THREE.DirectionalLight(0xffffff, 2.0); sun.position.set(-12,18,-10); sun.castShadow = true; sun.shadow.bias=-0.0005; sun.shadow.normalBias=0.01;
sun.shadow.mapSize.set(4096,4096); Object.assign(sun.shadow.camera,{left:-20,right:20,top:20,bottom:-20,near:1,far:60}); scene.add(sun);
const ctl = new OrbitControls(cam, rd.domElement); ctl.maxPolarAngle = Math.PI/2.02;
const dimGroups = {recintos:new THREE.Group(), ejes:new THREE.Group(), alturas:new THREE.Group(), vanos:new THREE.Group()}; Object.values(dimGroups).forEach(g=>scene.add(g));
const P3 = p => new THREE.Vector3(p[0]/100, p[2]/100, p[1]/100);
function label(lines, pos, h, fg, bg, depth){ lines = [].concat(lines); const c=document.createElement('canvas'), x=c.getContext('2d'); const fs=44;
  x.font=`600 ${fs}px system-ui,sans-serif`; const w=Math.max(...lines.map(l=>x.measureText(l).width))+28, ht=lines.length*fs*1.15+18;
  c.width=Math.ceil(w); c.height=Math.ceil(ht); x.font=`600 ${fs}px system-ui,sans-serif`; x.fillStyle=bg; x.beginPath(); x.roundRect(0,0,c.width,c.height,12); x.fill();
  x.fillStyle=fg; x.textBaseline='middle'; lines.forEach((l,i)=>x.fillText(l,14,9+fs*1.15*(i+.5)));
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c), depthTest:!!depth, transparent:true})); sp.position.copy(pos);
  sp.scale.set(h*c.width/c.height, h, 1); sp.renderOrder=10; return sp; }
const dimMat = new THREE.LineBasicMaterial({color:0xc0392b, depthTest:false, transparent:true});
function dimLine(g, d){ const a=P3(d.p0), b=P3(d.p1), o=P3(d.off).sub(new THREE.Vector3(0,0,0)); const A=a.clone().add(o), B=b.clone().add(o);
  const pts=[a,A, A,B, b,B]; const t=B.clone().sub(A).normalize(); const n=new THREE.Vector3().crossVectors(t,new THREE.Vector3(0,1,0)); if(n.lengthSq()<.01) n.set(1,0,0); n.normalize().multiplyScalar(.07);
  [A,B].forEach(p=>pts.push(p.clone().sub(n),p.clone().add(n)));
  const l=new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), dimMat); l.renderOrder=9; g.add(l);
  const mid=A.clone().add(B).multiplyScalar(.5); g.add(label(d.t, mid.add(new THREE.Vector3(0,.12,0)), .3, '#7a1f12', 'rgba(255,255,255,.92)')); }
(window.DIMS.ejes||[]).forEach(d=>dimLine(dimGroups.ejes,d)); (window.DIMS.alturas||[]).forEach(d=>dimLine(dimGroups.alturas,d));
window.DIMS.ejes_x.forEach(([k,x])=>dimGroups.ejes.add(label(k, P3([x,-285,0]), .42, '#fff', '#2d6cdf')));
window.DIMS.ejes_y.forEach(([k,y])=>dimGroups.ejes.add(label(k, P3([-285,y,0]), .42, '#fff', '#2d6cdf')));
const fm = v => (v/100).toFixed(2).replace('.',',');
window.DIMS.recintos.forEach(r=>{ const g=dimGroups.recintos, b=r.L?r.rect:r.box; const w=b[2]-b[0], l=b[3]-b[1];
  if (w>=150 && l>=150) { dimLine(g,{p0:[b[0],b[1]+35,2],p1:[b[2],b[1]+35,2],off:[0,0,0],t:fm(w)+' m'});
    dimLine(g,{p0:[b[0]+22,b[1],2],p1:[b[0]+22,b[3],2],off:[0,0,0],t:fm(l)+' m'}); }
  const lines=[r.nombre, fm(w)+' x '+fm(l)+' m'+(r.L?' (en L)':''), 'área '+fm(r.m2*100).replace(/,(\d)\d$/,',$1')+' m²'];
  lines[2]='área '+r.m2.toFixed(1).replace('.',',')+' m²'; if (r.m2<3) lines.pop();
  g.add(label(lines, P3([r.c[0], r.c[1], 4]), (r.m2<3?.16:.25)*lines.length, '#10331f', 'rgba(222,244,228,.95)')); });
window.DIMS.vanos.forEach(d=>dimGroups.vanos.add(label(d.t, P3(d.p), .26, '#1b3a57', 'rgba(255,255,255,.9)', true)));
const soil = new THREE.Mesh(new THREE.PlaneGeometry(60,60), new THREE.MeshStandardMaterial({color:0x2a2522, roughness:1})); soil.rotation.x=-Math.PI/2; soil.position.set(5.4,-.41,4.8); soil.receiveShadow=true; soil.visible=false; scene.add(soil);
const photoBox = document.createElement('div'); photoBox.id='ph'; photoBox.style.cssText='position:fixed;right:12px;bottom:12px;display:none;background:#fffe;padding:8px;border-radius:8px;box-shadow:0 1px 6px #0003;max-width:60vw';
photoBox.innerHTML='<div style="font-weight:600;margin-bottom:4px">Fundación en obra (fotos)</div><div id="phs" style="display:flex;gap:6px"></div><div id="phc" style="font-size:11px;margin-top:4px;color:#333"></div>'; document.body.appendChild(photoBox);
(window.PHOTOS||[]).forEach(p=>{ const im=document.createElement('img'); im.src=p.src; im.style.cssText='height:130px;border-radius:4px;cursor:zoom-in'; im.title=p.cap;
  im.onclick=()=>{ const big=im.style.height==='130px'; document.querySelectorAll('#phs img').forEach(x=>x.style.height='130px'); if(big){ im.style.height='55vh'; im.style.cursor='zoom-out'; } document.getElementById('phc').textContent=p.cap; };
  document.getElementById('phs').appendChild(im); });
const clip = new THREE.Plane(new THREE.Vector3(0,-1,0), 10); const groups = {}, edges = {}, inputs = {};
function view(p, t){ cam.position.set(...p); ctl.target.set(...(t||[5.4,1.2,4.8])); ctl.update(); }
const views = {Isométrica:[-9,11,22], 'Sur-Este':[22,10,22], 'Norte-Oeste':[-8,9,-12], Planta:[5.4,24,5.5], Frente:[5.4,3,24]};
new GLTFLoader().load('data:model/gltf-binary;base64,'+GLB, g => {
  g.scene.traverse(o => { if (!o.isMesh) return; const n=o.name||o.parent.name; const L=LAYERS[n]; if(!L) return;
    o.geometry = o.geometry.toNonIndexed(); o.geometry.deleteAttribute('normal'); o.geometry.computeVertexNormals();
    o.material = new THREE.MeshStandardMaterial({color:L[1], roughness:L[4]?.5:.85, metalness:L[4]?.55:0, transparent:!!L[2]&&L[2]<1, opacity:L[2]||1, side:THREE.FrontSide, shadowSide:THREE.BackSide,
      clippingPlanes: n==='terreno'?[]:[clip]});
    o.castShadow = !['terreno','muros_estructura','ventanas_vidrio'].includes(n); o.receiveShadow = true; groups[n]=o;
    if (L[3]) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 28), new THREE.LineBasicMaterial({color:0x2a2f33, transparent:true, opacity:.3, clippingPlanes:[clip]})); o.add(e); edges[n]=e; } });
  scene.add(g.scene);
  const ui = document.getElementById('ui');
  Object.entries(LAYERS).forEach(([k,L]) => { const l=document.createElement('label'); l.innerHTML=`<input type=checkbox checked> ${L[0]}`; inputs[k]=l.firstChild;
    l.firstChild.onchange = e => { if(groups[k]) groups[k].visible = e.target.checked; }; ui.appendChild(l); });
  [['recintos','Medidas de sala y cuartos (interiores)'],['ejes','Ejes y cotas generales'],['alturas','Alturas y alero'],['vanos','Medidas de vanos (ancho x alto, cm)']].forEach(([k,t])=>{ const l=document.createElement('label'); l.innerHTML=`<input type=checkbox checked> ${t}`;
    l.firstChild.onchange=e=>{dimGroups[k].visible=e.target.checked}; inputs['dim_'+k]=l.firstChild; ui.appendChild(l); });
  const vb = document.getElementById('vb');
  const setAll=(on, only)=>{ Object.keys(LAYERS).forEach(k=>{ const v = only? only.includes(k) : on[k]!==false; if(groups[k]) groups[k].visible=v; if(inputs[k]) inputs[k].checked=v; }); };
  const dimsOn=v=>{ Object.entries(dimGroups).forEach(([k,g])=>{ g.visible=v; if(inputs['dim_'+k]) inputs['dim_'+k].checked=v; }); };
  const ob=document.createElement('button'); ob.textContent='Fundación en obra'; ob.style.fontWeight='600';
  ob.onclick=()=>{ setAll(null,['cimientos','encofrado']); dimsOn(false); soil.visible=true; photoBox.style.display='block'; view([3,7,20],[5.4,0,4.8]); }; vb.appendChild(ob);
  const full=document.createElement('button'); full.textContent='Casa completa';
  full.onclick=()=>{ setAll({encofrado:false}); dimsOn(true); dimGroups.vanos.visible=false; if(inputs.dim_vanos) inputs.dim_vanos.checked=false; soil.visible=false; photoBox.style.display='none'; view(views['Isométrica']); }; vb.appendChild(full);
  window.__obra=()=>ob.click();
  const pb=document.createElement('button'); pb.textContent='Planta con medidas'; pb.style.fontWeight='600';
  pb.onclick=()=>{ ['cubierta','estructura_techo','frontones','madera','revestimiento'].forEach(k=>{}); dimGroups.vanos.visible=false; if(inputs.dim_vanos) inputs.dim_vanos.checked=false;
    ['cubierta','estructura_techo','frontones','madera','revestimiento'].forEach(k=>{ if(groups[k]) groups[k].visible=false; if(inputs[k]) inputs[k].checked=false; });
    view([5.4,25,5.6],[5.4,0,4.8]); }; vb.appendChild(pb); window.__planta = ()=>pb.click(); Object.entries(views).forEach(([k,p]) => { const b=document.createElement('button'); b.textContent=k; b.onclick=()=>view(p); vb.appendChild(b); });
  const sl = document.getElementById('cut'); sl.oninput = () => { clip.constant = +sl.value; document.getElementById('cv').textContent = sl.value>=10 ? 'sin corte' : (+sl.value).toFixed(2)+' m'; };
  window.__set = (k,v)=>{ if(groups[k]) groups[k].visible=v; }; window.__view = (p,t)=>view(p,t); window.__cut = v=>{clip.constant=v};
  view(views['Isométrica']); window.__edges = edges; window.__groups = groups; window.__ready = true;
});
function rs(){ const w=innerWidth, h=innerHeight; rd.setSize(w,h); cam.aspect=w/h; cam.updateProjectionMatrix(); } rs(); addEventListener('resize', rs);
(function loop(){ requestAnimationFrame(loop); ctl.update(); rd.render(scene,cam); })();
