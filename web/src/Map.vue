<script setup lang="ts">
import Markers from './Markers.vue'
import {computed,onBeforeUnmount,onMounted,ref,watch} from 'vue'
const props=defineProps<{scene:any, skin:string, events?:any[], run?:number, flipped:boolean, route?:any, selected:string,points:number[][],drawing:boolean,compact?:boolean,focus?:number[]|null,cover?:number}>()
const emit=defineEmits(['select','point','target','source','blank'])
let origin:number[]|undefined
function press(e:PointerEvent){
 pointers.set(e.pointerId,[e.clientX,e.clientY])
 origin=pointers.size===1?[e.clientX,e.clientY]:undefined
}
function release(e:PointerEvent){
 pointers.delete(e.pointerId)
 if(props.drawing&&origin&&Math.hypot(e.clientX-origin[0],e.clientY-origin[1])<7){
  const rect=(e.currentTarget as HTMLElement).querySelector('.board')!.getBoundingClientRect()
  let px=Math.round((e.clientX-rect.left)*600/rect.width)
  let py=Math.round((e.clientY-rect.top)*800/rect.height)
  if(props.flipped){px=600-px;py=800-py}
  if(px>=16&&px<=584&&py>=16&&py<=784)emit('point',[px,py])
 }
 origin=undefined
}
const pack=computed(()=>props.scene.packs[props.scene.pack])
const scale=ref(1), x=ref(0), y=ref(0)
const frame=ref<HTMLElement>()
let before:number[]|null=null
watch(()=>props.flipped,()=>{x.value=y.value=0})
const pointers=new Map<number,number[]>()
// Auf dem Handy füllt die Karte die Höhe. Bis 1,25 bleiben HQs, Quellen und Hill vollständig sichtbar.
const fit=ref(1)
function reset(){
 const box=frame.value,board=box?.querySelector<HTMLElement>('.board')
 const next=props.compact&&box&&board?.offsetHeight?Math.min(1.25,Math.max(1,box.clientHeight/board.offsetHeight)):1
 if(scale.value===fit.value||scale.value===1){scale.value=next;x.value=y.value=0}
 fit.value=next
}
let watcher:ResizeObserver|undefined
onMounted(()=>{watcher=new ResizeObserver(()=>{if(!before)reset()});watcher.observe(frame.value!)})
onBeforeUnmount(()=>watcher?.disconnect())
function zoom(f:number){
 if(!f){scale.value=fit.value;x.value=y.value=0;return}
 scale.value=Math.min(4,Math.max(1,scale.value*f))
 if(scale.value===1)x.value=y.value=0
}
function distance(){
 const [a,b]=[...pointers.values()]
 return Math.hypot(a[0]-b[0],a[1]-b[1])
}
function move(e:PointerEvent){
 const p=pointers.get(e.pointerId)
 if(!p)return
 const d=pointers.size===2?distance():0
 pointers.set(e.pointerId,[e.clientX,e.clientY])
 if(d)zoom(distance()/d)
 else{
  const el=e.currentTarget as HTMLElement
  const dx=(scale.value-1)*el.clientWidth/2,dy=(scale.value-1)*el.clientHeight/2
  x.value=Math.max(-dx,Math.min(dx,x.value+e.clientX-p[0]))
  y.value=Math.max(-dy,Math.min(dy,y.value+e.clientY-p[1]))
 }
}
const contrast=computed(()=>props.skin==='contrast')
const blue=computed(()=>contrast.value?'#5fffee':'#66ceff')
const red=computed(()=>contrast.value?'#ffcd55':'#ff8777')
const figures=computed(()=>props.skin==='modern-military-3d')
// Abstand von der Mitte bis unter die Figur, zugleich Trefferradius.
const foot=(o:any)=>pack.value.types[o.kind].symbol==='hq'?50:34
// Blickrichtung aus der Bewegung. Ansicht 0 zeigt nach rechts, weiter gegen den Uhrzeigersinn.
const facing=ref<Record<string,number>>({})
let anchors:Record<string,number[]>={}
// Gemessener Abstand der Serverstände. Figuren und Lebensbalken gleiten im selben Takt.
const pace=ref(110)
let stamp=0
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches
let stored:string|null=null
try{stored=localStorage.getItem('ctm-effects')}catch{}
const effects=ref(stored?stored==='on':!calm)
// Im bewegten Skinset gleitet die Position, sonst steht sie als Attribut.
const place=(o:any)=>lively.value
 ?{style:{transform:`translate(${o.x}px,${o.y}px)`,transition:`transform ${pace.value}ms linear`}}
 :{transform:`translate(${o.x},${o.y})`}
function toggleEffects(){
 effects.value=!effects.value
 try{localStorage.setItem('ctm-effects',effects.value?'on':'off')}catch{}
}
const lively=computed(()=>figures.value&&effects.value)
defineExpose({figures,effects,toggleEffects})
// Rückt das gewählte Ziel in den freien Teil der Karte, solange unten ein Blatt offen ist.
const glide=ref(false)
let settle=0
watch(()=>[props.focus?.[0],props.focus?.[1],props.cover],()=>{
 const point=props.focus,box=frame.value
 if(!point&&!before)return
 glide.value=true
 clearTimeout(settle)
 settle=window.setTimeout(()=>{glide.value=false},280)
 if(!point){[x.value,y.value]=before!;before=null;return}
 if(!box)return
 before??=[x.value,y.value]
 const size=box.querySelector<HTMLElement>('.board')!.offsetHeight/800*scale.value,sign=props.flipped?-1:1
 y.value=-(props.cover??0)/2-(point[1]-400)*size*sign
 if(scale.value>1)x.value=-(point[0]-300)*size*sign
})
onBeforeUnmount(()=>clearTimeout(settle))
watch(()=>props.scene.objects,(objects:any)=>{
 const now=performance.now(),gap=now-stamp
 stamp=now
 if(gap<400)pace.value=Math.min(220,Math.max(90,pace.value*.8+gap*1.1*.2))
 const next:Record<string,number[]>={},views:Record<string,number>={}
 for(const id in objects){
  const {x,y,side}=objects[id],from=anchors[id]??[x,y],dx=x-from[0],dy=y-from[1]
  const moved=Math.hypot(dx,dy)>=5
  next[id]=moved?[x,y]:from
  views[id]=moved?(Math.round(Math.atan2(-dy,dx)*4/Math.PI)+8)%8:facing.value[id]??(side==='blue'?2:6)
 }
 anchors=next
 facing.value=views
},{immediate:true})
const markers=computed(()=>[
 ...props.scene.terrain.filter((t:any)=>t.kind!=='river').map((t:any,i:number)=>({
  key:'t:'+i,x:t.x,y:t.y,radius:t.radius,view:i%8,size:t.kind==='hill'?58:t.radius*1.55,
  color:t.kind==='hill'?'#dfeca0':t.kind==='source'?'#f3bd64':'#abb9b4',symbol:t.kind
 })),
 ...Object.entries(props.scene.objects).map(([key,o]:[string,any])=>({
  key,x:o.x,y:o.y,view:facing.value[key]??0,health:o.hp/pack.value.types[o.kind].hp,size:40,color:o.side==='blue'?blue.value:red.value,symbol:pack.value.types[o.kind].symbol
 }))
])
</script>
<template>
<div ref="frame" class="field" :data-skin="skin" @wheel.prevent="zoom($event.deltaY<0?1.2:1/1.2)"
 @pointerdown="press"
 @pointermove="move" @pointerup="release" @pointercancel="pointers.delete($event.pointerId)" @pointerleave="pointers.delete($event.pointerId)">
<div class="board" :class="{glide}" :data-facing="flipped?'red':'blue'" :style="{transform:'translate('+x+'px,'+y+'px) scale('+scale+') rotate('+(flipped?180:0)+'deg)'}">
<svg viewBox="0 0 600 800">
<defs>
 <pattern id="grid" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M50 0H0V50" stroke="#90bca622" fill="none"/></pattern>
 <pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="#adc2ad55"/></pattern>
 <radialGradient id="land"><stop :stop-color="contrast?'#303254':'#31493f'"/><stop offset="1" :stop-color="contrast?'#111226':'#182c29'"/></radialGradient>
</defs>
<rect width="600" height="800" fill="url(#land)" @click="!drawing&&emit('blank')"/>
<g v-for="(c,i) in [[-40,170],[640,630],[35,780],[565,20],[300,400]]" :key="i" :transform="'translate('+c+') rotate('+i*57+')'">
 <path v-for="j in 14" :key="j" d="M-145 0C-145-100 -15-88 45-110S210-15 145 50S15 92-77 82S-145 32-145 0Z" :transform="'scale('+(j*.13)+')'" fill="none" stroke="#a9c49b20" vector-effect="non-scaling-stroke"/>
</g>
<rect width="600" height="800" fill="url(#grid)" pointer-events="none"/>
<g v-for="(a,i) in scene.terrain" :key="i" :transform="'translate('+a.x+','+a.y+')'">
 <g v-if="a.kind==='hill'" data-map-target="hill" @click="!drawing&&emit('target','hill')" fill="#dfeca0" text-anchor="middle">
  <circle :r="a.radius" fill="#d2ed7610" stroke="#ccdf90" stroke-dasharray="6 6" stroke-width="2"/>
 </g>
 <g v-else-if="a.kind==='source'" :data-source="i" fill="#f3bd64" @click="!drawing&&emit('source',Number(i))"><circle r="38" fill="transparent"/><circle :r="a.radius" fill="#fac96016" stroke="#f3bd64"/></g>
 <circle v-else-if="a.kind==='river'" :r="a.radius" fill="#43809a"/>
 <circle v-else :r="a.radius" fill="#233332" stroke="#81928b"/>
</g>
<g v-for="(o,id) in scene.objects" :key="id" :data-unit="id" v-bind="place(o)" :color="o.side==='blue'?blue:red" style="cursor:pointer" @click="!drawing&&(emit('select',id),String(id).startsWith('hq_')&&emit('target',id))">
 <template v-if="figures">
  <ellipse v-if="selected===id" :rx="foot(o)*1.15" :ry="foot(o)*.9" fill="#ffffff18" stroke="white" stroke-width="2"/>
  <circle :r="foot(o)" fill="transparent"/>
 </template>
 <circle v-else-if="selected===id" r="34" fill="none" stroke="white" stroke-width="2"/>
 <rect v-if="contrast" x="-26" y="-26" width="52" height="52" rx="8" fill="#111226" stroke="currentColor" stroke-width="3"/>
 <circle v-else-if="!figures" r="26" fill="#102020" stroke="currentColor" stroke-width="3"/>
 <rect v-if="!figures" x="-18" :y="flipped?-33:29" height="4" :width="36*o.hp/pack.types[o.kind].hp" fill="currentColor"/>
</g>
<g pointer-events="none">
<template v-if="route?.next&&scene.objects[selected]">
<line :x1="scene.objects[selected].x" :y1="scene.objects[selected].y" :x2="route.next[0]" :y2="route.next[1]" stroke="#fff" stroke-width="4"/>
<line :x1="route.next[0]" :y1="route.next[1]" :x2="route.goal[0]" :y2="route.goal[1]" stroke="#fff" opacity=".5" stroke-dasharray="5 6" stroke-width="3"/>
</template>
<polyline v-if="points.length" :points="points.map(p=>p.join(',')).join(' ')" fill="none" stroke="#f8ef91" stroke-width="3" stroke-dasharray="6 4"/>
<g v-for="(p,i) in points" :key="i" :transform="'translate('+p+')'">
<circle r="16" fill="#efe77c"/><text :transform="flipped?'rotate(180)':undefined" text-anchor="middle" y="6" fill="#132323" font-size="18">{{i+1}}</text>
</g></g>
</svg>
<Suspense><Markers :markers="markers" :flipped="flipped" :skin="skin" :lively="lively" :pace="pace" :events="events??[]" :run="run??0"/></Suspense>
<svg v-if="figures" class="bars" viewBox="0 0 600 800">
<g v-for="(o,id) in scene.objects" :key="id" v-bind="place(o)">
 <rect x="-19" :y="flipped?-foot(o)-5:foot(o)-1" height="6" width="38" fill="#0c1614"/>
 <rect :x="flipped?18-36*o.hp/pack.types[o.kind].hp:-18" :y="flipped?-foot(o)-4:foot(o)" height="4" :width="36*o.hp/pack.types[o.kind].hp" :fill="o.side==='blue'?blue:red"/>
</g>
</svg></div>
<div class="zoom" @pointerup.stop @pointerdown.stop><button @click="zoom(1.3)">+</button><button @click="zoom(1/1.3)">−</button><button v-if="!compact||scale!==fit||x||y" aria-label="Ganze Karte" @click="zoom(0)">⌖</button><button v-if="figures&&!compact" :aria-pressed="effects" :title="effects?'Effekte an':'Effekte aus'" aria-label="Bewegungseffekte" :style="{opacity:effects?1:.45}" @click="toggleEffects">✦</button></div>
</div>
</template>
<style scoped>
.glide{transition:transform .25s ease-out}
.bars{position:absolute;inset:0;pointer-events:none}
</style>
