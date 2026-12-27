import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
const M=(c,r=.75,m=0,flat=false)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,flatShading:flat})
const dark=M('#2a3032',.9),metal=M('#77807d',.5,.3),skin=M('#e0a880'),sand=M('#b9ab84',.95),conc=M('#a9ada3',.95),wood=M('#8d6a45',.9),glass=M('#1d3442',.2,.4),black=M('#15191a')
const add=(g,geo,m,x,y,z,rx=0,ry=0,rz=0)=>{const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.castShadow=o.receiveShadow=true;g.add(o);return o}
const B=(g,m,w,h,d,x,y,z,r=.08,rz=0,ry=0)=>add(g,new RoundedBoxGeometry(w,h,d,2,Math.min(r,w/2.01,h/2.01,d/2.01)),m,x,y,z,0,ry,rz)
// Zylinder: Achse 'x','y','z'
const C=(g,m,r,l,x,y,z,a='y',r2=r,seg=20)=>add(g,new T.CylinderGeometry(r2,r,l,seg),m,x,y,z,a==='z'?Math.PI/2:0,0,a==='x'?-Math.PI/2:0)
const S=(g,m,r,x,y,z,sy=1)=>{const o=add(g,new T.SphereGeometry(r,20,14),m,x,y,z);o.scale.y=sy;return o}
const limb=(g,m,r,a,b)=>{const A=new T.Vector3(...a),Bv=new T.Vector3(...b),d=Bv.clone().sub(A);const o=add(g,new T.CapsuleGeometry(r,d.length(),4,10),m,0,0,0);o.position.copy(A).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return o}
const prism=(g,m,pts,depth,x=0,y=0,z=0)=>{const s=new T.Shape(pts.map(p=>new T.Vector2(...p)));const e=new T.ExtrudeGeometry(s,{depth,bevelEnabled:true,bevelSize:.05,bevelThickness:.05,bevelSegments:2});e.translate(0,0,-depth/2);return add(g,e,m,x,y,z)}
// Spielerflächen sind Graustufen. Der Client multipliziert sie mit der Spielerfarbe.
const main=M('#d8d8d8',.75),lite=M('#ffffff',.7),deep=M('#7c7c7c',.85),t={main,lite,deep}
const teamMats=new Set([main,lite,deep])
const olive=M('#6f7a3c',.7),yellow=M('#f2c230',.6),burnt=M('#4a4743',1),rust=M('#7d5a42',1),grass=M('#5f8a58',.95,0,true),stone=M('#8b9791',.95,0,true),brick=M('#a8674c',.95)
function wrench(s){const w=new T.Group();s.add(w);w.position.set(.75,1.0,.35);C(w,metal,.11,1.7,0,.2,0);add(w,new T.TorusGeometry(.26,.11,8,18,Math.PI*1.5),metal,0,1.3,0,0,.3,Math.PI*.75);return w}
function soldier(g,ox,oz,kind='rifle',k=1){
 const s=new T.Group();s.position.set(ox,0,oz);s.scale.setScalar(k);g.add(s)
 for(const z of[1,-1]){let fx=z>0?.28:-.35,fy=0;if(pose.walk!==null){const a=pose.walk*Math.PI*2+ox*1.3+(z>0?0:Math.PI);fx=Math.sin(a)*.62;fy=Math.max(0,Math.cos(a))*.38}
  limb(s,t.deep,.17,[-.05,.85,z*.2],[fx*.45+.12*(fy>0),.52+fy*.4,z*.22]);limb(s,t.deep,.17,[fx*.45+.12*(fy>0),.52+fy*.4,z*.22],[fx,.22+fy,z*.24]);B(s,black,.5,.2,.28,fx+.08,.1+fy,z*.24)}
 if(pose.walk!==null)s.position.y=Math.abs(Math.sin(pose.walk*Math.PI*2+ox*1.3))*-.1
 B(s,t.main,.55,.85,.75,0,1.3,0,.2);S(s,skin,.3,.06,2.02,0)
 if(kind==='worker'){
  S(s,yellow,.42,0,2.12,0,.85);C(s,yellow,.5,.07,.06,2.08,0);for(const z of[-.2,.2])B(s,yellow,.6,.8,.12,0,1.32,z,.03);B(s,wood,.6,.14,.8,0,.95,0)
  limb(s,t.main,.13,[0,1.55,.42],[.65,1.35,.38]);limb(s,t.main,.13,[0,1.55,-.42],[.15,1.0,-.6]);wrench(s);return}
 B(s,sand,.6,.14,.8,0,.98,0);S(s,t.main,.42,0,2.12,0,.85);C(s,t.main,.47,.07,.03,2.08,0)
 if(kind==='rifle'){B(s,sand,.3,.65,.55,-.4,1.35,0,.12);limb(s,t.main,.13,[0,1.55,.42],[.6,1.3,.2]);limb(s,t.main,.13,[0,1.55,-.42],[.8,1.38,0]);B(s,black,1.25,.17,.13,.8,1.42,.08);B(s,black,.13,.3,.1,.85,1.24,.08);C(s,metal,.045,.5,1.6,1.45,.08,'x')}
 else{limb(s,t.main,.13,[0,1.55,.42],[.45,1.75,.5]);limb(s,t.main,.13,[0,1.55,-.42],[.7,1.7,.3]);C(s,dark,.2,2.7,.15,2.0,.52,'x');C(s,sand,.3,.35,-1.3,2.0,.52,'x',.2);C(s,olive,.29,.3,1.6,2.0,.52,'x');add(s,new T.ConeGeometry(.29,.5,16),olive,2.0,2.0,.52,0,0,-Math.PI/2)}
}
// Haltung für das nächste render(): walk 0–1 im Laufzyklus oder null, track 0–1 je Kettenglied, part all|hull|turret.
export const pose={walk:null,track:0,part:'all'}
export const models={
 infantry(){const g=new T.Group();soldier(g,1.05,0,'rifle',1.3);soldier(g,-.8,1.3,'rifle',1.3);soldier(g,-.8,-1.3,'rifle',1.3);return g},
 'anti-tank'(){const g=new T.Group();soldier(g,.5,.95,'tube',1.4);soldier(g,-.5,-1.05,'tube',1.4);return g},
 worker(){const g=new T.Group();soldier(g,-.3,-.2,'worker',1.75);B(g,wood,.9,.6,.7,1.3,.3,-1.1);return g},
 artillery(){const g=new T.Group()
  for(const z of[-1.05,1.05]){C(g,black,.85,.36,.3,.85,z,'z');C(g,metal,.5,.42,.3,.85,z,'z');C(g,t.lite,.2,.5,.3,.85,z,'z');limb(g,t.deep,.16,[0,.75,z*.5],[-2.9,.15,z*1.25]);B(g,dark,.25,.5,.6,-2.9,.25,z*1.25)}
  C(g,dark,.14,2.2,.3,.85,0,'z');B(g,t.main,.22,1.5,2.3,.75,1.55,0,.06,.18);const b=new T.Group();g.add(b);b.position.set(.2,1.45,0);b.rotation.z=.42
  B(b,t.main,1.5,.55,.6,-.3,0,0,.1);C(b,t.lite,.2,3.2,1.7,.05,0,'x',.17);C(b,dark,.3,.5,3.4,.05,0,'x');B(b,metal,1.6,.18,.3,.9,-.25,0,.05);return g},
 collector(){const g=new T.Group();B(g,t.deep,3.2,.5,1.3,-.5,.95,0,.1);for(const x of[-1.5,.6])for(const z of[-.95,.95]){C(g,black,.68,.5,x,.68,z,'z');C(g,yellow,.3,.56,x,.68,z,'z')}
  B(g,t.main,1.6,.8,1.5,-1.3,1.55,0,.15);B(g,glass,1.0,1.0,1.25,.05,1.85,0,.06);B(g,t.main,1.25,.18,1.5,.05,2.45,0,.06);for(const x of[-.4,.5])for(const z of[-.6,.6])B(g,t.main,.12,1.1,.12,x,1.85,z,.03)
  C(g,dark,.09,.7,-1.6,2.2,.4);for(const z of[-.55,.55]){limb(g,t.lite,.13,[.5,1.4,z],[2.0,1.15,z])}
  B(g,metal,.14,1.0,2.5,2.05,.85,0,.04);B(g,metal,1.1,.14,2.5,2.55,.4,0,.04,.12);for(const z of[-1.2,1.2])B(g,metal,1,.6,.1,2.5,.7,z,.04)
  const o=M('#f3b04e',.35,.1,true);for(const[x,y,z,r]of[[2.5,.85,-.55,.48],[2.6,.85,.45,.52],[2.4,1.2,0,.4]])add(g,new T.DodecahedronGeometry(r,0),o,x,y,z,r*3,x,z);return g},
 station(){const g=new T.Group();B(g,conc,5.6,.25,4.2,0,.12,0,.05);for(const x of[-2.3,2.3])for(const z of[-1.5,.3])B(g,metal,.2,2.5,.2,x,1.4,z,.03)
  prism(g,t.main,[[-2.75,2.5],[2.75,2.5],[0,3.55]],2.4,0,0,-.6);for(const x of[-1.65,-.75,.15]){C(g,x<0?t.deep:dark,.42,1.1,x,.8,-.3);C(g,metal,.44,.06,x,1.05,-.3);C(g,metal,.44,.06,x,.6,-.3)}
  C(g,t.lite,.55,1.9,-1.3,.85,1.35,'x');for(const x of[-1.9,-.7])B(g,dark,.18,.5,1.0,x,.45,1.35,.03)
  B(g,wood,1,.9,.9,1.5,.7,1.1,.05);B(g,wood,.8,.7,.7,1.5,1.5,1.05,.05);B(g,sand,1.2,.8,.9,1.4,.65,-.4,.05);return g},
 wreck(){const g=new T.Group();const a=new T.Group(),b=new T.Group();g.add(a,b);a.position.set(-1.05,0,.1);a.rotation.set(0,.18,.05);b.position.set(1.35,-.05,-.1);b.rotation.set(.12,-.35,-.16)
  for(const[h,x]of[[a,-.2],[b,.2]]){for(const z of[-1.05,1.05]){B(h,dark,1.8,.8,.7,x,.45,z,.35);for(const d of[-.5,.35])C(h,rust,.28,.78,x+d,.45,z,'z')}B(h,burnt,1.7,.7,1.7,x,.95,0,.08);add(h,new T.DodecahedronGeometry(.55,0),burnt,x*-3.2,.85,.4,1,2,.5)}
  const u=new T.Group();g.add(u);u.position.set(-1.0,1.55,-.3);u.rotation.set(.35,.6,.25);prism(u,rust,[[-1,0],[.9,0],[.6,.75],[-.8,.75]],1.4);C(u,burnt,.15,1.2,1.4,.35,0,'x');const p=C(g,burnt,.14,1.5,1.3,.15,2.0,'x');p.rotation.y=.5
  for(const[x,z]of[[.1,1.6],[-.1,-1.6],[2.6,1.5]])add(g,new T.DodecahedronGeometry(.25,0),rust,x,.15,z,x,z,1);return g},
 construction(){const g=new T.Group();B(g,conc,4.8,.22,4,0,.11,0,.05);B(g,brick,2.6,1.1,.35,-.8,.75,-1.3,.03);B(g,brick,.35,.7,2.3,-1.95,.55,-.2,.03);B(g,brick,1.0,.55,.35,-1.6,1.5,-1.3,.03)
  for(const x of[-1.4,.2])for(const z of[.2,1.3])B(g,wood,.13,2.3,.13,x,1.3,z,.02);for(const y of[1.25,2.35]){B(g,wood,1.9,.1,1.35,-.6,y,.75,.02)}limb(g,wood,.06,[-1.4,.2,1.35],[.2,2.3,1.35])
  B(g,dark,.9,.3,.9,1.6,.35,-.7);B(g,t.main,.32,4,.32,1.6,2.4,-.7,.03);const j=new T.Group();g.add(j);j.position.set(1.6,4.3,-.7);j.rotation.y=Math.PI-.45;B(j,t.main,3.6,.25,.28,1.2,0,0,.03);B(j,t.deep,.7,.55,.6,-.8,-.05,0,.05);B(j,t.lite,.45,.5,.45,0,-.3,.25,.05);C(j,black,.035,1.2,2.6,-.65,0);B(j,metal,.7,.3,.35,2.6,-1.35,0,.04);return g},
 hill(){const g=new T.Group();for(const[r,y,h]of[[4.2,.2,.4],[3.3,.6,.4]]){C(g,grass,r,h,0,y,0,'y',r*.93,14)}
  for(const[x,z,r,h]of[[-.5,-.7,1.7,2.6],[1.35,-.1,1.25,1.7]]){add(g,new T.ConeGeometry(r,h,7),stone,x,.8+h/2,z,0,x*2,0)}
  for(const[x,z,r]of[[-2.4,.9,.4],[-1.7,1.7,.3],[2.5,1.2,.35]])add(g,new T.DodecahedronGeometry(r,0),stone,x,.85,z,x,z,1);return g},
 tank(){const g=new T.Group(),hull=pose.part!=='turret',tur=pose.part!=='hull'
  if(hull){const link=M('#69716d',.7),L=3.6,R=.5,P=2*L+2*Math.PI*R,N=22
   for(const z of[-1.2,1.2]){B(g,black,4.55,.9,.6,0,.52,z,.45)
    for(let i=0;i<5;i++){const x=-1.7+i*.85;C(g,metal,.3,.7,x,.48,z,'z');for(let k=0;k<3;k++){const a=k*2.094-pose.track*P/N/.3;C(g,black,.07,.76,x+Math.cos(a)*.17,.48+Math.sin(a)*.17,z,'z')}}
    for(let i=0;i<N;i++){let d=((i+pose.track)/N*P)%P,x,y,a=0;if(d<L){x=-L/2+d;y=R}else if(d<L+Math.PI*R){a=(d-L)/R;x=L/2+Math.sin(a)*R;y=Math.cos(a)*R}else if(d<2*L+Math.PI*R){x=L/2-(d-L-Math.PI*R);y=-R}else{a=Math.PI+(d-2*L-Math.PI*R)/R;x=-L/2+Math.sin(a)*R;y=Math.cos(a)*R}
     B(g,link,.37,.12,.7,x,.52+y,z,.03,-a)}}
   prism(g,t.main,[[-2.1,.45],[1.7,.45],[2.3,.85],[1.5,1.3],[-2.15,1.3]],1.6);B(g,sand,.5,.35,1.2,-1.85,1.45,0);for(const z of[-.45,.45])C(g,dark,.14,.5,-2.3,1.15,z,'x')}
  if(tur){prism(g,t.main,[[-1.25,1.35],[1.0,1.35],[1.15,1.65],[.65,2.1],[-1.0,2.1]],1.65);C(g,t.deep,.36,.5,1.15,1.75,0,'x');C(g,t.lite,.15,2.4,2.4,1.75,0,'x');C(g,dark,.23,.42,3.55,1.75,0,'x');C(g,t.lite,.36,.16,-.25,2.22,.32);C(g,dark,.24,.18,-.25,2.24,.32);C(g,metal,.03,1.3,-.9,2.7,-.6)}
  return g},
 supply(){const g=new T.Group();B(g,dark,4.6,.25,1.2,0,.75,0)
  for(const x of[-1.6,-.6,1.55])for(const z of[-.85,.85]){C(g,black,.5,.42,x,.5,z,'z');C(g,metal,.22,.46,x,.5,z,'z')}
  B(g,t.main,1.25,1.0,1.9,1.55,1.4,0,.15);B(g,t.main,.95,.75,1.8,1.4,2.15,0,.15);B(g,glass,.08,.48,1.5,1.89,2.17,0);B(g,glass,.55,.42,1.84,1.45,2.17,0);B(g,dark,.1,.35,1.3,2.18,1.3,0)
  for(const z of[-.7,.7])S(g,M('#fff3c4'),.13,2.18,1.3,z)
  B(g,t.deep,3.0,.4,2.0,-.75,1.08,0);const e=new T.CylinderGeometry(1,1,2.9,24,1,false,0,Math.PI);const c=add(g,e,sand,-.75,1.75,0,0,0,Math.PI/2);c.scale.set(.95,1,1);B(g,sand,2.9,.65,2.0,-.75,1.5,0,.03)
  for(const x of[-2.0,-1.2,-.35,.5]){const r=add(g,new T.TorusGeometry(1.0,.055,8,24,Math.PI),t.lite,x,1.75,0,0,Math.PI/2);r.scale.y=.97};return g},
 tower(){const g=new T.Group();C(g,conc,1.9,.5,0,.25,0,'y',1.75,8);C(g,conc,1.35,1.5,0,1.2,0,'y',1.05,8);C(g,t.main,1.12,.25,0,2.0,0)
  for(let i=0;i<12;i++){const a=i/12*Math.PI*2;if(i%6)B(g,sand,.75,.36,.45,Math.cos(a)*2.05,.22,Math.sin(a)*2.05,.18,0,-a+Math.PI/2)}
  prism(g,t.main,[[-1.1,2.15],[.95,2.15],[1.15,2.6],[.7,3.2],[-.9,3.2]],1.6);for(const z of[-.38,.38]){C(g,dark,.13,1.9,1.9,2.7,z,'x');C(g,metal,.19,.35,2.8,2.7,z,'x')}
  B(g,t.lite,.6,.2,.6,-.3,3.3,0);return g},
 hq(){const g=new T.Group();B(g,conc,6.2,.3,5,0,.15,0,.05);B(g,conc,5.2,1.7,3.9,0,1.1,0,.08);B(g,t.main,5.5,.35,4.2,0,2.05,0,.1);B(g,conc,2.7,1.2,2.4,-.7,2.8,-.3,.08);B(g,t.main,3,.28,2.7,-.7,3.5,-.3,.1)
  for(const x of[-1.5,-.7,.1])B(g,glass,.6,.5,.1,x,2.85,.92,.02);B(g,glass,.1,.5,1.6,.67,2.85,-.3,.02)
  B(g,dark,1.5,1.25,.12,0,.9,1.96,.04);for(let i=0;i<3;i++)B(g,t.lite,1.4,.06,.05,0,.55+i*.35,2.04,.01);for(const x of[-1.85,1.85])B(g,glass,.85,.55,.1,x,1.25,1.95,.02);for(const z of[-1.1,.1,1.2])B(g,glass,.1,.5,.65,2.6,1.25,z,.02)
  C(g,metal,.09,1.1,1.75,2.7,-.8);const d=add(g,new T.SphereGeometry(.85,24,10,0,Math.PI*2,0,1.1),M('#dfe5e0',.6),1.75,3.35,-.8,0,0,0);d.material.side=T.DoubleSide;d.rotation.set(Math.PI-.75,0,-.55)
  C(g,metal,.05,2,-1.7,4.5,-1);for(const y of[4.7,5.1])B(g,metal,.7,.05,.05,-1.7,y,-1)
  B(g,wood,.7,.6,.7,2.3,.6,2.1);B(g,wood,.55,.5,.55,1.55,.55,2.2);return g},
 rock(){const g=new T.Group(),m=stone;for(const[r,x,z,s]of[[1.5,0,0,.8],[.9,1.5,.7,.8],[.7,-1.4,.8,.7],[1,-.8,-1,.9]]){const o=add(g,new T.DodecahedronGeometry(r,0),m,x,r*s*.55,z,r,x,z);o.scale.y=s}return g},
 source(){const g=new T.Group(),m=M('#f3b04e',.35,.1,true);for(const[h,x,z,rx,rz]of[[2.6,0,0,0,.05],[1.7,.9,.3,.1,-.4],[1.6,-.85,.35,.15,.4],[1.3,.2,.95,.45,-.1],[1.4,-.3,-.8,-.4,.1]]){C(g,m,.42,h,x,h/2,z,'y',.36,6).rotation.set(rx,0,rz);const c=add(g,new T.ConeGeometry(.36,.5,6),m,0,h/2+.25,0);g.children.at(-2).add(c)}return g}
}

// Zeigt je Zelle: Bodenursprung bei (0.5, ANCHOR), gemeinsame Kamera und Sonne für alle Motive.
export const PITCH=.9,ANCHOR=.6
const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap
const canvas=n=>{const c=document.createElement('canvas');c.width=c.height=n;return c}
const SS=2 // Überabtastung
export function render(kind,view,px,span){
 const n=px*SS,s=new T.Scene(),hemi=new T.HemisphereLight('#e9f4ff','#4a5a48',1.9);s.add(hemi)
 const sun=new T.DirectionalLight('#fff1d6',3.1);sun.position.set(-6,11,5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048)
 Object.assign(sun.shadow.camera,{left:-9,right:9,top:9,bottom:-9});sun.shadow.normalBias=.03;s.add(sun)
 const g=models[kind]();g.rotation.y=view*Math.PI/4;s.add(g)
 const f=new T.Mesh(new T.PlaneGeometry(40,40),new T.ShadowMaterial({opacity:.42}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;s.add(f)
 const h=span/2,off=(ANCHOR-.5)*span,cam=new T.OrthographicCamera(-h,h,h+off,-h+off,.1,80)
 cam.position.set(0,30*Math.sin(PITCH),30*Math.cos(PITCH));cam.lookAt(0,0,0);renderer.setSize(n,n,false)
 const shot=()=>{renderer.render(s,cam);const c=canvas(n);c.getContext('2d').drawImage(renderer.domElement,0,0);return c}
 f.visible=false;const fig=shot();f.visible=true;const full=shot()
 // Deckung der Spielerfläche: Spielermaterial weiß, alles andere schwarz, ohne Licht.
 f.visible=false;const keep=new Map,w=new T.MeshBasicMaterial({color:'#fff'}),b=new T.MeshBasicMaterial({color:'#000'})
 g.traverse(o=>{if(o.isMesh){keep.set(o,o.material);o.material=teamMats.has(o.material)?w:b}});const cover=shot();keep.forEach((m,o)=>o.material=m)
 g.traverse(o=>{if(o.isMesh)o.geometry.dispose()})
 const base=canvas(n),x=base.getContext('2d');x.drawImage(full,0,0)
 const sil=canvas(n),y=sil.getContext('2d');y.drawImage(fig,0,0);y.globalCompositeOperation='source-in';y.fillStyle='#0c1614';y.fillRect(0,0,n,n)
 const r=n/span*.075;for(let i=0;i<16;i++)x.drawImage(sil,Math.cos(i*Math.PI/8)*r,Math.sin(i*Math.PI/8)*r);x.drawImage(fig,0,0)
 const team=canvas(n),z=team.getContext('2d'),a=fig.getContext('2d').getImageData(0,0,n,n),c=cover.getContext('2d').getImageData(0,0,n,n)
 let any=false;for(let i=0;i<a.data.length;i+=4){const l=Math.round(.3*a.data[i]+.59*a.data[i+1]+.11*a.data[i+2]);a.data[i]=a.data[i+1]=a.data[i+2]=l;const v=c.data[i]*c.data[i+3]/255;a.data[i+3]=v;any||=v>0}
 z.putImageData(a,0,0)
 const out=q=>{const o=canvas(px),d=o.getContext('2d');d.imageSmoothingQuality='high';d.drawImage(q,0,0,px,px);return o}
 return{base:out(base),team:any?out(team):null}
}
