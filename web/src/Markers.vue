<script setup lang="ts">
import {onMounted,onBeforeUnmount,ref,shallowRef,watch} from 'vue'
import {artwork,root,type Art,type Artwork,type Series} from './art'
import {createMotion,type Frames,type Rows} from './motion'
import type {Application,Container,Sprite,Texture} from 'pixi.js'
type Marker={key:string,x:number,y:number,size:number,color:string,symbol:string,view:number,radius?:number}
const props=defineProps<{flipped:boolean,skin:string,lively:boolean,pace:number,markers:Marker[]}>()
const mount=ref<HTMLElement>()
const fallback=ref(false)
// Motive und Pfad wechseln gemeinsam, erst wenn alles geladen ist.
const current=shallowRef<{icons:Artwork,path:string}>({icons:await artwork(props.skin),path:root(props.skin)})
type Views={base:Texture[],team:Texture[]}
type Figure={group:Container,base:Sprite,team:Sprite,turret:Sprite,turretTeam:Sprite}
let pixi:typeof import('pixi.js')|undefined
let app:Application|undefined
let textures:Record<string,Views>={}
const loaded:Record<string,Promise<Record<string,Views>>>={}
const figures=new Map<string,Figure>()
let motion:ReturnType<typeof createMotion>|undefined
const frames=new Map<string,Frames|null>()

const width=(m:Marker,art:Art)=>art.size?art.size*(m.radius&&art.radius?m.radius/art.radius:1):m.size
function view(m:Marker,art:Art){
 if(!art.cell)return 0
 // Gelände variiert, Gebäude ohne turn zeigen immer ihre Vorderseite.
 if(!art.turn)return m.radius?m.view:0
 return (m.view+(props.flipped?4:0))%8
}
async function load(path:string,icons:Artwork){
 const {Texture,Rectangle}=pixi!
 const views=async(src:string|undefined,cell?:number)=>{
  if(!src)return []
  const img=new Image()
  img.src=path+src
  await img.decode()
  const whole=Texture.from(img)
  return cell?Array.from({length:8},(_,i)=>new Texture({source:whole.source,frame:new Rectangle(i*cell,0,cell,cell)})):[whole]
 }
 return Object.fromEntries(await Promise.all(Object.entries(icons).map(async([name,art])=>{
  const [base,team]=await Promise.all([views(art.src,art.cell),views(art.team,art.cell)])
  return [name,{base,team}] as const
 })))
}
// Bildfolgen erst laden, wenn ein Motiv tatsächlich auf der Karte steht.
function animation(symbol:string,art:Art,path:string):Frames|undefined{
 const id=path+symbol
 if(!frames.has(id)){
  frames.set(id,null)
  const cut=async(series:Series|undefined):Promise<Rows|undefined>=>{
   if(!series)return undefined
   const {Texture,Rectangle}=pixi!,cell=art.cell!
   const rows=async(src:string)=>{
    const img=new Image()
    img.src=path+src
    await img.decode()
    const source=Texture.from(img).source
    return Array.from({length:series.frames},(_,y)=>Array.from({length:series.views},(_,x)=>new Texture({source,frame:new Rectangle(x*cell,y*cell,cell,cell)})))
   }
   const [base,team]=await Promise.all([rows(series.src),rows(series.team)])
   return{base,team}
  }
  Promise.all([cut(art.move),cut(art.turret)]).then(([move,turret])=>{frames.set(id,{move,turret});draw()})
   .catch(error=>{console.error('Bildfolge nicht geladen',symbol,error)})
 }
 return frames.get(id)??undefined
}
// Bis Ereignisse das echte Ziel liefern: nächster Gegner in Panzerreichweite, sonst Fahrtrichtung.
const SIGHT=130
function goal(m:Marker){
 let best=SIGHT,angle=-m.view*Math.PI/4
 for(const o of props.markers){
  if(o.radius||o.color===m.color)continue
  const d=Math.hypot(o.x-m.x,o.y-m.y)
  if(d<best){best=d;angle=Math.atan2(o.y-m.y,o.x-m.x)}
 }
 return angle
}
function paint(ms:number){
 if(!app||!pixi)return false
 const {icons,path}=current.value,live=props.lively&&!!motion
 let busy=false
 for(const m of props.markers){
  const f=figures.get(m.key)
  if(!f)continue
  const art=icons[m.symbol],set=textures[m.symbol],i=view(m,art),size=width(m,art)
  let base=set.base[i],team:Texture|undefined=set.team[i],x=m.x,y=m.y
  let turret:Texture|undefined,turretTeam:Texture|undefined
  if(live&&!m.radius){
   const anim=art.move||art.turret?animation(m.symbol,art,path):undefined
   const a=motion!.target(m.key,m.x,m.y,props.pace)
   busy=motion!.step(a,art,ms,props.flipped?1:-1,art.turret?goal(m):undefined)||busy
   x=a.x
   y=a.y
   if(anim?.move&&(a.idle<120||anim.turret)){
    const row=Math.floor(a.dist/art.move!.length!*art.move!.frames)%art.move!.frames
    base=anim.move.base[row][i]
    team=anim.move.team[row][i]
   }
   if(anim?.turret){
    const n=art.turret!.views,v=(Math.round(-a.aim/(2*Math.PI)*n)+(props.flipped?n/2:0)+4*n)%n
    turret=anim.turret.base[0][v]
    turretTeam=anim.turret.team[0][v]
   }
  }
  f.base.texture=base
  f.base.tint=art.cell?'#ffffff':m.color
  f.team.visible=!!team
  if(team)f.team.texture=team
  f.turret.visible=f.turretTeam.visible=!!turret
  if(turret){f.turret.texture=turret;f.turretTeam.texture=turretTeam!}
  f.team.tint=f.turretTeam.tint=m.color
  for(const s of [f.base,f.team,f.turret,f.turretTeam]){
   // Der Bodenpunkt der Figuren liegt bei 60 % der Zellhöhe.
   s.anchor.set(.5,art.cell?.6:.5)
   s.width=s.height=size
  }
  f.group.position.set(x,y)
  f.group.rotation=props.flipped?Math.PI:0
  f.group.zIndex=(m.radius?-5000:0)+(props.flipped?-y:y)
 }
 if(live)busy=motion!.particles(ms)||busy
 return busy
}
// Der Takt läuft nur, solange sich etwas bewegt.
function tick(){
 if(!paint(Math.min(100,app!.ticker.deltaMS)))app!.stop()
}
function draw(){
 if(!app||!pixi)return
 const active=new Set(props.markers.map(m=>m.key))
 for(const [key,figure] of figures){
  if(!active.has(key)){figure.group.destroy({children:true});figures.delete(key);motion?.forget(key)}
 }
 for(const m of props.markers){
  if(figures.has(m.key))continue
  const f={group:new pixi.Container(),base:new pixi.Sprite(),team:new pixi.Sprite(),turret:new pixi.Sprite(),turretTeam:new pixi.Sprite()}
  f.group.addChild(f.base,f.team,f.turret,f.turretTeam)
  figures.set(m.key,f)
  app.stage.addChild(f.group)
 }
 if(props.lively){
  if(!app.ticker.started)app.start()
 }else{
  app.stop()
  motion?.clear()
  paint(0)
  app.render()
 }
}
async function change(skin:string){
 const path=root(skin)
 try{
  const icons=await artwork(skin)
  if(pixi&&!fallback.value){
   const next=await (loaded[path]??=load(path,icons))
   if(root(props.skin)!==path)return
   textures=next
  }
  if(root(props.skin)===path)current.value={icons,path}
  draw()
 }catch(error){
  delete loaded[path]
  console.error('Skinset nicht geladen',skin,error)
 }
}
watch(()=>[props.markers,props.flipped,props.lively],draw)
watch(()=>props.flipped,()=>{motion?.clear()},{flush:'sync'})
watch(()=>props.skin,change)
onMounted(async()=>{
 try{
  pixi=await import('pixi.js')
  const renderer=new pixi.Application()
  await renderer.init({width:600,height:800,resolution:2,backgroundAlpha:0,autoStart:false,preference:'webgl'})
  if(!mount.value){renderer.destroy(true);return}
  renderer.stage.sortableChildren=true
  const {icons,path}=current.value
  textures=await (loaded[path]=load(path,icons))
  if(!mount.value){renderer.destroy(true);return}
  motion=createMotion(pixi,renderer.stage)
  renderer.ticker.maxFPS=60
  renderer.ticker.add(tick)
  app=renderer
  mount.value.appendChild(renderer.canvas)
  draw()
 }catch{
  fallback.value=true
 }
 if(root(props.skin)!==current.value.path)await change(props.skin)
})
onBeforeUnmount(()=>app?.destroy(true,{children:true}))
function place(m:Marker){
 const art=current.value.icons[m.symbol]
 return{left:m.x/6+'%',top:m.y/8+'%',width:width(m,art)/6+'%',zIndex:Math.round((m.radius?0:1000)+(props.flipped?800-m.y:m.y)),
  transform:'translate(-50%,-50%) rotate('+(props.flipped?180:0)+'deg)'+(art.cell?' translateY(-10%)':'')}
}
// Ohne WebGL: Symbole als Maske, Figuren als Bildausschnitt mit eingefärbter Farbebene.
function layer(m:Marker,team:boolean){
 const {icons,path}=current.value,art=icons[m.symbol]
 if(!art.cell)return team?{display:'none'}:{background:m.color,mask:`url(${path+art.src}) center/contain no-repeat`}
 const src=team?art.team:art.src
 if(!src)return{display:'none'}
 const image=`url(${path+src}) ${view(m,art)/7*100}% 0/800% 100% no-repeat`
 return team?{background:`${image},${m.color}`,backgroundBlendMode:'multiply',mask:image}:{background:image}
}
</script>
<template>
<div ref="mount" class="markers" :data-lively="lively">
 <template v-if="fallback">
  <i v-for="m in markers" :key="m.key" :style="place(m)"><b :style="layer(m,false)"/><b :style="layer(m,true)"/></i>
 </template>
</div>
</template>
<style>
.markers,.markers canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.markers i{position:absolute;aspect-ratio:1}
.markers b{position:absolute;inset:0}
</style>
