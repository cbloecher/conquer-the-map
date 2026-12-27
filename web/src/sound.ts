import {ref} from 'vue'

// Alle Geräusche der Spieleransicht. Dateien: tools/sound/render.py
export type Sound='rifle'|'cannon'|'howitzer'|'rocket'|'impact'|'explosion'|'collapse'|'order'|'denied'|'ready'|'alarm'|'hill-won'|'hill-lost'|'victory'|'defeat'
const names:(Sound|'engine')[]=['rifle','cannon','howitzer','rocket','impact','explosion','collapse','order','denied','ready','alarm','hill-won','hill-lost','victory','defeat','engine']
const shots:Record<string,Sound>={infantry:'rifle',tank:'cannon',tower:'cannon',artillery:'howitzer','anti-tank':'rocket'}
export const shotSound=(symbol:string):Sound=>shots[symbol]??'rifle'
const volume:Partial<Record<Sound,number>>={rifle:.45,cannon:.6,howitzer:.7,rocket:.5,impact:.35,explosion:.9,alarm:.16,order:.5,denied:.5,ready:.45}
// Mindestabstand gleicher Geräusche in Sekunden, damit große Gefechte nicht übersteuern.
const spacing:Partial<Record<Sound,number>>={rifle:.07,cannon:.06,howitzer:.08,impact:.08,explosion:.1}

export function createSound(){
 let stored:string|null=null
 try{stored=localStorage.getItem('ctm-sound')}catch{}
 const on=ref(stored!=='off')
 const buffers=new Map<string,AudioBuffer>(),last=new Map<string,number>()
 let context:AudioContext|undefined,out:AudioNode|undefined,engine:GainNode|undefined,level=0

 // Browser erlauben Ton erst nach einer Berührung.
 function unlock(){
  if(!on.value)return
  if(!context){
   if(typeof AudioContext==='undefined')return
   context=new AudioContext()
   const limiter=context.createDynamicsCompressor()
   limiter.threshold.value=-14
   limiter.ratio.value=8
   limiter.connect(context.destination)
   out=limiter
   for(const name of names)void load(name)
  }
  if(!document.hidden&&context.state!=='running')void context.resume().catch(()=>{})
 }
 async function load(name:string){
  try{
   const result=await fetch('/sound/'+name+'.mp3')
   if(!result.ok||!context)return
   buffers.set(name,await context.decodeAudioData(await result.arrayBuffer()))
   if(name==='engine')motor()
  }catch{ /* Ohne Ton bleibt das Spiel spielbar. */ }
 }
 function motor(){
  if(!context||!out||engine)return
  const source=context.createBufferSource()
  source.buffer=buffers.get('engine')!
  source.loop=true
  // MP3 hat Leerlauf am Rand. Das Mittelstück ist genau zwei Sekunden periodisch.
  source.loopStart=.15
  source.loopEnd=2.15
  engine=context.createGain()
  engine.gain.value=0
  source.connect(engine).connect(out)
  source.start(0,.15)
  drive(level)
 }
 /** Motorengeräusch nach Zahl der fahrenden Fahrzeuge. */
 function drive(vehicles:number){
  level=vehicles
  if(context&&engine)engine.gain.setTargetAtTime(vehicles?Math.min(.16,.05+.02*vehicles):0,context.currentTime,.35)
 }
 /** x von 0 (links) bis 1 (rechts), delay in Sekunden. */
 function play(name:Sound,x=.5,delay=0){
  const buffer=buffers.get(name)
  if(!on.value||!context||!out||!buffer||context.state!=='running'||document.hidden)return
  const at=context.currentTime+delay
  if(Math.abs(at-(last.get(name)??-9))<(spacing[name]??.05))return
  last.set(name,at)
  const battle=name in spacing||name==='rocket'||name==='collapse'
  const source=context.createBufferSource(),gain=context.createGain(),pan=context.createStereoPanner()
  source.buffer=buffer
  if(battle)source.playbackRate.value=.92+Math.random()*.16
  gain.gain.value=(volume[name]??.7)*(battle?.85+Math.random()*.15:1)
  pan.pan.value=Math.max(-1,Math.min(1,(x-.5)*1.2))
  source.connect(gain).connect(pan).connect(out)
  source.start(at)
  played.value++
 }
 const played=ref(0)
 function toggle(){
  on.value=!on.value
  try{localStorage.setItem('ctm-sound',on.value?'on':'off')}catch{}
  if(on.value)unlock()
  else void context?.suspend()
 }
 const visible=()=>{
  if(document.hidden)void context?.suspend()
  else if(context&&on.value)unlock()
 }
 // pointerdown gilt auf Touchgeräten noch nicht als Freigabe, erst das Loslassen.
 const gestures=['pointerup','click','keydown'] as const
 for(const g of gestures)addEventListener(g,unlock,{capture:true,passive:true})
 document.addEventListener('visibilitychange',visible)
 function dispose(){
  for(const g of gestures)removeEventListener(g,unlock,{capture:true})
  document.removeEventListener('visibilitychange',visible)
  void context?.close()
  context=undefined
 }
 return{on,played,play,drive,toggle,dispose}
}
