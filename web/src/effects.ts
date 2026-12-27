import type {Container,Sprite,Texture} from 'pixi.js'
import {softTexture} from './motion'
type Pixi=typeof import('pixi.js')
export type ShotEvent={id:number,tick:number,type:'shot',source:string,target:string,from:number[],to:number[],damage:number}
export type DestroyedEvent={id:number,tick:number,type:'destroyed',target:string,kind:string,side:string,at:number[]}
export type BattleEvent=ShotEvent|DestroyedEvent
type Point={x:number,y:number}

const LIMIT=320,DECALS=40,FLAT=.78 // FLAT: Verkürzung der Tiefe in der schrägen Kamera
// Mündungen je Motiv in Karteneinheiten: Abstand nach vorn, seitlich, Höhe.
const muzzles:Record<string,number[][]>={
 infantry:[[38,0,13],[18,14,13],[18,-14,13]],
 tank:[[40,0,12]],artillery:[[36,0,20]],tower:[[33,4,18],[33,-4,18]],'anti-tank':[[32,10,18]],
}
const heavy=new Set(['tank','artillery','anti-tank'])
const soldiers=new Set(['infantry','anti-tank','worker'])
const rand=(a:number,b:number)=>a+(b-a)*Math.random()

// Spielt Gefechtsereignisse ab. Rein darstellend, der Server hat das Ergebnis bereits festgelegt.
export function createEffects(pixi:Pixi,stage:Container){
 const decals=new pixi.Container(),wrecks:{s:Sprite,age:number,life:number,x:number,y:number,size:number}[]=[]
 const smokes=new pixi.Container(),lights=new pixi.Container()
 decals.zIndex=-1900
 smokes.zIndex=100001
 lights.zIndex=100002
 stage.addChild(decals,smokes,lights)
 const soft=softTexture(pixi)
 let up=-1
 type Particle={s:Sprite,vx:number,vy:number,fall:number,size:number,grow:number,age:number,life:number,alpha:number}
 const particles:Particle[]=[],spare:Sprite[]=[]
 type Shell={s:Sprite,from:Point,to:Point,age:number,life:number,arc:number,length:number,done:()=>void}
 const shells:Shell[]=[]
 let queue:{at:number,run:()=>void}[]=[],clock=0
 const after=(ms:number,run:()=>void)=>{if(queue.length<200)queue.push({at:clock+ms,run})}

 function emit(x:number,y:number,o:{tint:string,size:number,grow:number,life:number,alpha:number,vx?:number,vy?:number,fall?:number,glow?:boolean}){
  if(particles.length>=LIMIT)return
  const s=spare.pop()??new pixi.Sprite(soft)
  s.anchor.set(.5)
  s.tint=o.tint
  s.blendMode=o.glow?'add':'normal'
  s.position.set(x,y)
  s.width=s.height=o.size*2
  s.alpha=o.alpha
  ;(o.glow?lights:smokes).addChild(s)
  particles.push({s,vx:o.vx??0,vy:o.vy??0,fall:o.fall??0,size:o.size,grow:o.grow,age:0,life:o.life,alpha:o.alpha})
 }
 const smoke=(x:number,y:number,k:number,tint:string,alpha=.45)=>emit(x+rand(-5,5)*k,y+rand(-4,4)*k,
  {tint,alpha,size:rand(6,10)*k,grow:rand(9,15)*k,life:rand(.8,1.6),vx:rand(-14,14)*k,vy:up*rand(6,28)*k})
 function sparks(x:number,y:number,n:number,speed:number,tint='#ffc46a'){
  for(let i=0;i<n;i++){
   const a=rand(0,2*Math.PI),v=speed*rand(.3,1)
   emit(x,y,{tint,alpha:1,size:rand(1.6,2.8),grow:-2,life:rand(.2,.5),vx:Math.cos(a)*v,vy:Math.sin(a)*v*FLAT+up*v*.4,fall:-up*170,glow:tint!=='#3a342b'})
  }
 }
 function crater(x:number,y:number,size:number){
  const s=decals.children.length>=DECALS?decals.removeChildAt(0) as Sprite:new pixi.Sprite(soft)
  s.anchor.set(.5)
  s.tint='#080c0a'
  s.alpha=.6
  s.position.set(x,y)
  s.width=size*2
  s.height=size*2*FLAT
  decals.addChild(s)
 }
 function boom(x:number,y:number,k:number){
  emit(x,y+up*4,{tint:'#fff2cc',alpha:1,size:12*k,grow:110*k,life:.14,glow:true})
  for(let i=0;i<9*k;i++)emit(x+rand(-7,7)*k,y+rand(-7,5)*k,{tint:i%2?'#ff8a2a':'#ffc255',alpha:.9,size:rand(5,10)*k,grow:rand(4,12),life:rand(.22,.5),vx:rand(-34,34)*k,vy:rand(-22,22)*k+up*16*k,glow:true})
  for(let i=0;i<7*k;i++)smoke(x,y,1.1*k,i%2?'#3a3936':'#55524b',.5)
  sparks(x,y,Math.round(7*k),125*k)
  sparks(x,y,Math.round(8*k),110*k,'#3a342b')
  crater(x,y,13*k)
 }
 function dirt(x:number,y:number,k:number){
  for(let i=0;i<3+4*k;i++)smoke(x,y,.7*k,i%2?'#7d6c4b':'#97855d',.45)
  sparks(x,y,Math.round(5*k),90*k,'#3a342b')
  if(k>.6)crater(x,y,9*k)
 }
 function flash(x:number,y:number,angle:number,big:boolean){
  const k=big?1.6:.75,cx=Math.cos(angle),cy=Math.sin(angle)
  emit(x,y,{tint:'#ffefb8',alpha:1,size:6*k,grow:45*k,life:.08,glow:true})
  for(let i=0;i<3*k;i++)emit(x,y,{tint:'#ffb04a',alpha:1,size:rand(2.5,4.5)*k,grow:10,life:rand(.07,.16),vx:cx*rand(40,130)*k,vy:cy*rand(40,130)*k,glow:true})
  if(big)for(let i=0;i<6;i++)emit(x,y,{tint:'#c9c6bb',alpha:.4,size:rand(4,7),grow:rand(12,20),life:rand(.5,1),vx:cx*rand(8,46)+rand(-9,9),vy:cy*rand(8,46)+rand(-9,9)+up*6})
 }
 function fly(from:Point,to:Point,speed:number,length:number,arc:number,done:()=>void){
  const s=new pixi.Sprite(pixi.Texture.WHITE)
  s.anchor.set(1,.5)
  s.tint=arc?'#ffd9a0':'#ffeaa6'
  s.blendMode='add'
  s.height=length>20?3.4:2
  s.width=.1
  lights.addChild(s)
  shells.push({s,from,to,age:0,life:Math.max(.05,Math.hypot(to.x-from.x,to.y-from.y)/speed),arc,length,done})
 }
 // Ein Schuss samt Einschlag. Fehlschüsse landen sichtbar neben dem Ziel.
 function shot(symbol:string,from:Point,to:Point,hit:boolean){
  const big=heavy.has(symbol),options=muzzles[symbol]??[[20,0,12]],angle=Math.atan2(to.y-from.y,to.x-from.x)
  const rounds=big?1:3
  for(let i=0;i<rounds;i++)after(i*70,()=>{
   const [ahead,side,height]=options[i%options.length],cx=Math.cos(angle),cy=Math.sin(angle)
   const start={x:from.x+cx*ahead-cy*side,y:from.y+(cy*ahead+cx*side)*FLAT+up*height}
   const miss=hit?0:rand(17,27),turn=rand(0,2*Math.PI),wide=big?5:8
   const end={x:to.x+rand(-wide,wide)+Math.cos(turn)*miss,y:to.y+rand(-wide,wide)*FLAT+Math.sin(turn)*miss*FLAT+(hit?up*8:0)}
   flash(start.x,start.y,Math.atan2(end.y-start.y,end.x-start.x),big)
   fly(start,end,symbol==='artillery'?330:big?950:800,big?34:15,symbol==='artillery'?60:0,()=>{
    if(big)hit?boom(end.x,end.y,symbol==='artillery'?.95:.7):dirt(end.x,end.y,1)
    else hit?sparks(end.x,end.y,3,60):dirt(end.x,end.y,.35)
   })
  })
 }
 function destroy(symbol:string,x:number,y:number,wreck:Texture|undefined,size:number,flipped:boolean){
  if(soldiers.has(symbol)){
   for(let i=0;i<9;i++)smoke(x+rand(-14,14),y+rand(-10,10),.9,i%2?'#8f8264':'#a89a78',.45)
   return
  }
  boom(x,y,1.7)
  if(!wreck)return
  const s=new pixi.Sprite(wreck)
  s.anchor.set(.5,.6)
  s.width=s.height=size
  s.position.set(x,y)
  s.rotation=flipped?Math.PI:0
  s.zIndex=(flipped?-y:y)-1
  stage.addChild(s)
  wrecks.push({s,age:0,life:9,x,y,size})
 }
 // Schwere Schäden qualmen. Wird je Serverstand aufgerufen und ruht daher in der Pause.
 function smolder(x:number,y:number,size:number,ruined:boolean){
  if(Math.random()<(ruined?.8:.3))smoke(x+rand(-size,size)*.25,y+up*size*.12,ruined?1.5:.9,ruined?'#2c2b29':'#4a4843',.45)
  if(ruined&&Math.random()<.6)emit(x+rand(-size,size)*.25,y,{tint:'#ff9a35',alpha:.8,size:rand(5,9),grow:-6,life:rand(.3,.5),vy:up*24,glow:true})
 }
 function update(ms:number){
  const dt=ms/1000
  clock+=ms
  const due=queue.filter(q=>q.at<=clock)
  queue=queue.filter(q=>q.at>clock)
  for(const q of due)q.run()
  for(let i=shells.length-1;i>=0;i--){
   const b=shells[i],before=Math.min(1,b.age/b.life)
   b.age+=dt
   const p=Math.min(1,b.age/b.life),at=(q:number)=>({x:b.from.x+(b.to.x-b.from.x)*q,y:b.from.y+(b.to.y-b.from.y)*q+up*Math.sin(Math.PI*q)*b.arc})
   const a=at(Math.max(0,p-.04)),c=at(p),path=Math.hypot(b.to.x-b.from.x,b.to.y-b.from.y)
   b.s.position.set(c.x,c.y)
   b.s.rotation=Math.atan2(c.y-a.y,c.x-a.x)
   b.s.width=Math.max(.1,Math.min(b.length,path*p))
   if(b.arc&&Math.floor(p*14)!==Math.floor(before*14))emit(c.x,c.y,{tint:'#b9b6ad',alpha:.25,size:3,grow:7,life:.5})
   if(p>=1){
    b.s.destroy()
    shells.splice(i,1)
    b.done()
   }
  }
  for(let i=wrecks.length-1;i>=0;i--){
   const w=wrecks[i]
   w.age+=dt
   w.s.alpha=Math.min(1,(w.life-w.age)/1.5)
   const heat=1-w.age/w.life
   if(Math.random()<dt*11*heat)emit(w.x+rand(-5,5),w.y+up*10,{tint:Math.random()<.5?'#262523':'#3f3d39',alpha:.5,size:rand(6,9),grow:rand(8,12),life:rand(1.6,2.6),vx:rand(14,26),vy:up*rand(62,88)})
   if(heat>.35&&Math.random()<dt*16)emit(w.x+rand(-12,12),w.y+up*6,{tint:Math.random()<.5?'#ff8a2a':'#ffc255',alpha:.85,size:rand(4,8),grow:-6,life:rand(.25,.5),vx:rand(-4,8),vy:up*rand(16,32),glow:true})
   if(w.age>=w.life){w.s.destroy();wrecks.splice(i,1)}
  }
  for(let i=particles.length-1;i>=0;i--){
   const p=particles[i]
   p.age+=dt
   if(p.age>=p.life){
    p.s.removeFromParent()
    spare.push(p.s)
    particles.splice(i,1)
    continue
   }
   p.vy+=p.fall*dt
   if(!p.fall){p.vx*=1-Math.min(.9,1.4*dt);p.vy*=1-Math.min(.9,.7*dt)}
   p.s.x+=p.vx*dt
   p.s.y+=p.vy*dt
   p.size=Math.max(.4,p.size+p.grow*dt)
   p.s.width=p.s.height=p.size*2
   p.s.alpha=p.alpha*Math.min(1,(1-p.age/p.life)*1.6)
  }
  return queue.length+shells.length+wrecks.length+particles.length>0
 }
 function clear(){
  queue=[]
  for(const b of shells)b.s.destroy()
  for(const w of wrecks)w.s.destroy()
  for(const p of particles)p.s.destroy()
  shells.length=wrecks.length=particles.length=0
  for(const s of decals.removeChildren())s.destroy()
 }
 return{shot,destroy,smolder,boom,after,update,clear,face:(value:number)=>{up=value}}
}
