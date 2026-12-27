<script setup lang="ts">
import {onMounted,onBeforeUnmount,ref,watch} from 'vue'
import {artwork,root} from './art'
import type {Application,Sprite,Texture} from 'pixi.js'
const props=defineProps<{flipped:boolean,markers:{key:string,x:number,y:number,size:number,color:string,symbol:string}[]}>()
const mount=ref<HTMLElement>()
const fallback=ref(false)
const icons=await artwork
let app:Application|undefined
let textures:Record<string,Texture>={}
const sprites=new Map<string,Sprite>()
let makeSprite:()=>Sprite
function draw(){
 if(!app)return
 const active=new Set(props.markers.map(m=>m.key))
 for(const [key,sprite] of sprites){
  if(!active.has(key)){sprite.destroy();sprites.delete(key)}
 }
 for(const m of props.markers){
  let s=sprites.get(m.key)
  if(!s){
   s=makeSprite()
   s.anchor.set(.5)
   sprites.set(m.key,s)
   app.stage.addChild(s)
  }
  s.texture=textures[m.symbol]
  s.position.set(m.x,m.y)
  s.width=s.height=m.size
  s.tint=m.color
  s.rotation=props.flipped?Math.PI:0
 }
 app.render()
}
watch(()=>[props.markers,props.flipped],draw)
onMounted(async()=>{
 try{
  const {Application,Sprite,Texture}=await import('pixi.js')
  const entries=await Promise.all(Object.entries(icons).map(async ([name,item])=>{
   const img=new Image()
   img.src=root+item.src
   await img.decode()
   return [name,Texture.from(img)] as const
  }))
  textures=Object.fromEntries(entries)
  const renderer=new Application()
  await renderer.init({width:600,height:800,backgroundAlpha:0,autoStart:false,preference:'webgl'})
  if(!mount.value){renderer.destroy(true);return}
  makeSprite=()=>new Sprite()
  app=renderer
  mount.value.appendChild(renderer.canvas)
  draw()
 }catch{
  fallback.value=true
 }
})
onBeforeUnmount(()=>app?.destroy(true,{children:true}))
</script>
<template>
<div ref="mount" class="markers">
 <template v-if="fallback">
  <i v-for="m in markers" :key="m.key" :style="{left:m.x/6+'%',top:m.y/8+'%',width:m.size/6+'%',background:m.color,transform:'translate(-50%,-50%) rotate('+(flipped?180:0)+'deg)',mask:'url('+root+icons[m.symbol].src+') center/contain no-repeat'}"/>
 </template>
</div>
</template>
<style>
.markers,.markers canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.markers i{position:absolute;aspect-ratio:1;transform:translate(-50%,-50%)}
</style>
