import type {Container,Sprite,Texture} from 'pixi.js'
import type {Art} from './art'
type Pixi=typeof import('pixi.js')
export type Rows={base:Texture[][],team:Texture[][]}
export type Frames={move?:Rows,turret?:Rows}
type Actor={x:number,y:number,fromX:number,fromY:number,toX:number,toY:number,t:number,span:number,
 dist:number,idle:number,aim:number,trail:number,hx:number,hy:number,kick:number}

const TELEPORT=90 // Größere Sprünge sind Neustart oder Snapshot, keine Bewegung.
const MARKS=260,DUST=140

export function softTexture(pixi:Pixi){
 const c=document.createElement('canvas')
 c.width=c.height=64
 const g=c.getContext('2d')!,r=g.createRadialGradient(32,32,2,32,32,32)
 r.addColorStop(0,'#fff')
 r.addColorStop(.5,'#ffffff99')
 r.addColorStop(1,'#fff0')
 g.fillStyle=r
 g.fillRect(0,0,64,64)
 return pixi.Texture.from(c)
}

// Rein darstellend: glättet Serverpositionen und zeichnet Staub und Spuren. Kein Einfluss auf das Spiel.
export function createMotion(pixi:Pixi,stage:Container){
 const actors=new Map<string,Actor>()
 const marks=new pixi.Container(),dust=new pixi.Container()
 marks.zIndex=-2000
 dust.zIndex=100000
 stage.addChild(marks,dust)
 const soft=softTexture(pixi)
 type Puff={s:Sprite,vx:number,vy:number,size:number,grow:number,age:number,life:number,alpha:number}
 const puffs:Puff[]=[],spare:Sprite[]=[]
 const rand=(a:number,b:number)=>a+(b-a)*Math.random()
 function puff(x:number,y:number,tint:string,alpha:number,size:number,rise:number,life:number){
  if(puffs.length>=DUST)return
  const s=spare.pop()??new pixi.Sprite(soft)
  s.anchor.set(.5)
  s.tint=tint
  s.position.set(x,y)
  s.alpha=0
  dust.addChild(s)
  puffs.push({s,vx:rand(-5,5),vy:rise*rand(.6,1.2),size,grow:size*1.6,age:0,life:life*rand(.8,1.3),alpha})
 }
 function mark(x:number,y:number,angle:number,wheel:boolean){
  const s=marks.children.length>=MARKS?marks.removeChildAt(0) as Sprite:new pixi.Sprite(pixi.Texture.WHITE)
  s.anchor.set(.5)
  s.tint='#0c1512'
  s.position.set(x,y)
  s.width=wheel?3.6:1.8
  s.height=wheel?3:7
  s.rotation=angle
  marks.addChild(s)
  // Älteste Spuren verblassen, ohne dass dafür ein Takt laufen muss.
  const n=marks.children.length
  s.alpha=wheel?.28:.42
  for(let i=0;i<Math.min(60,n-MARKS+60);i++)marks.children[i].alpha=Math.min(marks.children[i].alpha,.42*i/60)
 }
 function target(key:string,x:number,y:number,pace:number){
  let a=actors.get(key)
  if(!a){
   a={x,y,fromX:x,fromY:y,toX:x,toY:y,t:1,span:pace,dist:0,idle:999,aim:NaN,trail:0,hx:0,hy:0,kick:0}
   actors.set(key,a)
  }else if(a.toX!==x||a.toY!==y){
   if(Math.hypot(x-a.x,y-a.y)>TELEPORT)Object.assign(a,{x,y,t:1})
   else a.t=0
   Object.assign(a,{fromX:a.x,fromY:a.y,toX:x,toY:y,span:pace})
  }
  return a
 }
 // Ein Schritt für eine Einheit. Liefert, ob sie noch in Bewegung ist.
 function step(a:Actor,art:Art,ms:number,up:number,goal:number|undefined,quick:boolean){
  const px=a.x,py=a.y
  if(a.t<1){
   a.t=Math.min(1,a.t+ms/a.span)
   a.x=a.fromX+(a.toX-a.fromX)*a.t
   a.y=a.fromY+(a.toY-a.fromY)*a.t
  }
  const dx=a.x-px,dy=a.y-py,m=Math.hypot(dx,dy)
  if(m>.001){
   a.dist+=m
   a.idle=0
   // Richtung weich nachführen, damit Spuren in Kurven nicht springen.
   a.hx=a.hx*.8+dx/m*.2
   a.hy=a.hy*.8+dy/m*.2
   const trail=art.trail
   if(trail){
    a.trail+=m
    if(a.trail>=(trail.kind==='track'?4:3.4)){
     a.trail=0
     const n=Math.hypot(a.hx,a.hy)||1,ux=a.hx/n,uy=a.hy/n,angle=Math.atan2(uy,ux)
     for(const side of [-1,1]){
      const x=a.x-ux*trail.rear*.7-uy*trail.half*side,y=a.y-uy*trail.rear*.6+ux*trail.half*.85*side
      mark(x,y,angle,trail.kind==='wheel')
      if(Math.random()<.45)puff(x-ux*trail.rear*.4,y-uy*trail.rear*.4,'#b09d74',.42,rand(6,10),up*7,.9)
     }
     if(trail.kind==='track'&&Math.random()<.5)puff(a.x-ux*trail.rear,a.y-uy*trail.rear+up*10,'#3c403d',.3,rand(4,6),up*13,.8)
    }
   }
  }else a.idle+=ms
  a.kick=Math.max(0,a.kick-ms/280)
  let turning=false
  if(art.turret&&goal!==undefined){
   if(Number.isNaN(a.aim))a.aim=goal
   const d=((goal-a.aim+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI,max=ms/1000*(quick?14:2.6)
   a.aim+=Math.max(-max,Math.min(max,d))
   turning=Math.abs(d)>.01
  }
  return a.t<1||a.idle<250||turning||a.kick>0
 }
 function particles(ms:number){
  const dt=ms/1000
  for(let i=puffs.length-1;i>=0;i--){
   const p=puffs[i]
   p.age+=dt
   if(p.age>=p.life){
    dust.removeChild(p.s)
    spare.push(p.s)
    puffs.splice(i,1)
    continue
   }
   p.s.x+=p.vx*dt
   p.s.y+=p.vy*dt
   p.size+=p.grow*dt
   p.s.width=p.s.height=p.size*2
   p.s.alpha=p.alpha*Math.min(1,p.age*8)*(1-p.age/p.life)
  }
  return puffs.length>0
 }
 function clear(){
  actors.clear()
  for(const s of marks.removeChildren())s.destroy()
  for(const p of puffs)p.s.destroy()
  puffs.length=0
  dust.removeChildren()
 }
 return{target,step,get:(key:string)=>actors.get(key),particles,clear,forget:(key:string)=>actors.delete(key),keys:()=>actors.keys()}
}
