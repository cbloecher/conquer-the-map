<script setup lang="ts">
import {computed,ref} from 'vue'
const props=defineProps<{scene:any, selected:string}>()
defineEmits(['select'])
const pack=computed(()=>props.scene.packs[props.scene.pack])
const scale=ref(1), x=ref(0), y=ref(0)
const pointers=new Map<number,number[]>()
function zoom(f:number){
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
const paths:Record<string,string>={
 hq:'M-14 10V-6L0-16L14-6V10H6V0H-6V10Z',
 infantry:'M-13-9H13V9H-13ZM-13-9L13 9M-13 9L13-9',
 tank:'M-7-8H7A8 8 0 0 1 7 8H-7A8 8 0 0 1-7-8ZM0 0H19',
 tower:'M-8 12H8L5-4H-5ZM-10-10H10V-4H-10Z',
 supply:'M-12 0H12M0-12V12'
}
</script>
<template>
<div class="field" @wheel.prevent="zoom($event.deltaY<0?1.2:1/1.2)"
 @pointerdown="pointers.set($event.pointerId,[$event.clientX,$event.clientY])"
 @pointermove="move" @pointerup="pointers.delete($event.pointerId)" @pointercancel="pointers.delete($event.pointerId)" @pointerleave="pointers.delete($event.pointerId)">
<svg viewBox="0 0 600 800" :style="{transform:'translate('+x+'px,'+y+'px) scale('+scale+')'}">
<defs>
 <pattern id="grid" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M50 0H0V50" stroke="#90bca622" fill="none"/></pattern>
 <pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="#adc2ad55"/></pattern>
 <radialGradient id="land"><stop stop-color="#31493f"/><stop offset="1" stop-color="#182c29"/></radialGradient>
</defs>
<rect width="600" height="800" fill="url(#land)"/>
<g v-for="(c,i) in [[-40,170],[640,630],[35,780],[565,20],[300,400]]" :key="i" :transform="'translate('+c+') rotate('+i*57+')'">
 <path v-for="j in 14" :key="j" d="M-145 0C-145-100 -15-88 45-110S210-15 145 50S15 92-77 82S-145 32-145 0Z" :transform="'scale('+(j*.13)+')'" fill="none" stroke="#a9c49b20" vector-effect="non-scaling-stroke"/>
</g>
<rect width="600" height="800" fill="url(#grid)"/>
<g v-for="(a,i) in scene.terrain" :key="i" :transform="'translate('+a.x+','+a.y+')'">
 <g v-if="a.kind==='hill'" fill="#dfeca0" text-anchor="middle">
  <circle :r="a.radius" fill="#d2ed7610" stroke="#ccdf90" stroke-dasharray="6 6" stroke-width="2"/>
  <path d="M-20 1L-5-20L10 1ZM3-10L10-18L23 1H10" fill="none" stroke="currentColor" stroke-width="3"/>
  <text y="25" font-size="16" letter-spacing="3">HILL</text>
 </g>
 <g v-else-if="a.kind==='source'" fill="#f3bd64"><circle :r="a.radius" fill="#fac96016" stroke="#f3bd64"/><path d="M0-12L10-4L0 3L-10-4ZM-10 1L0 8L10 1V6L0 13L-10 6Z"/></g>
 <circle v-else :r="a.radius" fill="url(#hatch)" stroke="#81928b"/>
</g>
<g v-for="(o,id) in scene.objects" :key="id" :transform="'translate('+o.x+','+o.y+')'" :color="o.side==='blue'?'#66ceff':'#ff8777'" style="cursor:pointer" @click="$emit('select',id)">
 <circle v-if="selected===id" r="34" fill="none" stroke="white" stroke-width="2"/>
 <circle r="26" fill="#102020" stroke="currentColor" stroke-width="3"/>
 <path :d="paths[pack.types[o.kind].symbol]" fill="none" stroke="currentColor" stroke-width="3"/>
 <rect x="-18" y="29" height="4" :width="36*o.hp/pack.types[o.kind].hp" fill="currentColor"/>
</g>
</svg>
<div class="zoom"><button @click="zoom(1.3)">+</button><button @click="zoom(1/1.3)">−</button><button @click="zoom(0)">⌖</button></div>
</div>
</template>
