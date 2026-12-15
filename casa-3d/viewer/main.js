import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
// nombre de capa: [etiqueta, color, opacidad, contorno, estructura metálica]
const LAYERS = {
  terreno:['Terreno',0x6b5441], cimientos:['Fundación y radier',0x9b9a95,1,1], muros_ext:['Muros exteriores (OSB)',0xf3f3ef,1,1],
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
const clip = new THREE.Plane(new THREE.Vector3(0,-1,0), 10); const groups = {}, edges = {};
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
  Object.entries(LAYERS).forEach(([k,L]) => { const l=document.createElement('label'); l.innerHTML=`<input type=checkbox checked> ${L[0]}`;
    l.firstChild.onchange = e => { if(groups[k]) groups[k].visible = e.target.checked; }; ui.appendChild(l); });
  const vb = document.getElementById('vb'); Object.entries(views).forEach(([k,p]) => { const b=document.createElement('button'); b.textContent=k; b.onclick=()=>view(p); vb.appendChild(b); });
  const sl = document.getElementById('cut'); sl.oninput = () => { clip.constant = +sl.value; document.getElementById('cv').textContent = sl.value>=10 ? 'sin corte' : (+sl.value).toFixed(2)+' m'; };
  window.__set = (k,v)=>{ if(groups[k]) groups[k].visible=v; }; window.__view = (p,t)=>view(p,t); window.__cut = v=>{clip.constant=v};
  view(views['Isométrica']); window.__edges = edges; window.__groups = groups; window.__ready = true;
});
function rs(){ const w=innerWidth, h=innerHeight; rd.setSize(w,h); cam.aspect=w/h; cam.updateProjectionMatrix(); } rs(); addEventListener('resize', rs);
(function loop(){ requestAnimationFrame(loop); ctl.update(); rd.render(scene,cam); })();
