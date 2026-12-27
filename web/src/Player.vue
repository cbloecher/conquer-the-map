<script setup lang="ts">
import {computed,nextTick,onBeforeUnmount,ref,watch} from 'vue'
import Field from './Map.vue'
import {artwork,root,type Artwork} from './art'
import {useCommands} from './commands'
import {createSound,shotSound} from './sound'
const props=defineProps<{world:any,online:boolean,joined:boolean,name:string,token:string,error:string}>()
const side=defineModel<string>('side',{required:true})
const emit=defineEmits(['release'])
const enemy=computed(()=>side.value==='blue'?'red':'blue')
const flipped=computed(()=>side.value==='red')
const scene=computed(()=>props.world.scene)
const objects=computed<Record<string,any>>(()=>scene.value.objects)
const types=computed(()=>scene.value.packs[scene.value.pack].types)
const b=computed(()=>props.world.battle)
const economy=computed(()=>b.value?.economy)
const icons=ref<Artwork>({})
artwork('modern-military').then(value=>{icons.value=value}).catch(()=>{})
const icon=(kind:string)=>{
 const src=icons.value[types.value[kind]?.symbol??kind]?.src
 return src?{'--icon':`url(${root('modern-military')}${src})`}:{}
}
// Nach Spielende verliert der Browser seinen Platz, das Ergebnis bleibt trotzdem persönlich.
const played=ref(false)
watch(()=>props.joined,value=>{if(value)played.value=true},{immediate:true})
const {busy,send}=useCommands(()=>props.world,()=>props.token)
const live=computed(()=>props.joined&&props.world.status==='running'&&!b.value?.scripted&&!b.value?.winner)
const hint=computed(()=>!props.joined?'Du schaust zu.':props.world.status==='paused'?'Die Partie ist pausiert.':'')

type Tab='map'|'troops'|'base'|'news'
const tab=ref<Tab>('map')
const tabs=computed(()=>[
 {id:'map',label:'Karte',path:'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zM9 3v15M15 6v15'},
 {id:'troops',label:'Truppen',path:'M8 11a3.5 3.5 0 1 0 0-7 3.500 3.500 0 0 0 0 7M2 20c0-4 2.500-6 6-6s6 2 6 6M16 5a3 3 0 0 1 0 6M17 14c3 .5 5 2.500 5 6'},
 ...(economy.value?[{id:'base',label:'Basis',path:'M4 21V9l8-5 8 5v12M9 21v-7h6v7'}]:[]),
 {id:'news',label:'Meldungen',path:'M9 6h12M9 12h12M9 18h12M4 6h.01M4 12h.01M4 18h.01'},
] as {id:Tab,label:string,path:string}[])
function open(next:Tab){tab.value=next;sheet.value=null;menu.value=false;if(next==='news')seen.value=news.value.length}
const menu=ref(false)
const field=ref<InstanceType<typeof Field>>()

const sound=createSound(),{on:audible,played:sounds}=sound
onBeforeUnmount(sound.dispose)
const toast=ref<{text:string,bad:boolean}|null>(null)
let timer=0
function say(text:string,bad=false){
 toast.value={text,bad}
 clearTimeout(timer)
 timer=window.setTimeout(()=>{toast.value=null},bad?5000:2600)
}
onBeforeUnmount(()=>clearTimeout(timer))
async function run(path:'orders'|'global'|'production',payload:object,done:string){
 const problem=await send(path,side.value,payload)
 say(problem??done,!!problem)
 sound.play(problem?'denied':'order')
 return !problem
}

// Blätter über der Karte
type Goal='hill'|'attack'|'escort'|'recall'
type Sheet={type:'send',goal:Goal,source:string,escort:string}|{type:'unit',id:string}|{type:'source',index:number}
const sheet=ref<Sheet|null>(null)
const selected=ref('')
const counts=ref<Record<string,number>>({})
const fighters=computed(()=>b.value?Object.keys(b.value.weapons).filter(k=>types.value[k]?.symbol!=='collector'):[])
const collectorKind=computed(()=>Object.keys(types.value).find(k=>types.value[k].symbol==='collector')??'collector')
const pool=(kind:string)=>b.value?Object.keys(b.value.pool).filter(id=>id.startsWith(side.value+'_')&&b.value.pool[id]===kind).length:0
const members=(id:string,kind?:string):string[]=>(b.value?.orders[id]?.members??[]).filter((m:string)=>objects.value[m]&&(!kind||objects.value[m].kind===kind))
const offered=computed(()=>{
 const source=sheet.value?.type==='send'?sheet.value.source:''
 return fighters.value.map(kind=>({kind,max:source?members(source,kind).length:pool(kind)})).filter(x=>!source||x.max)
})
const chosen=computed(()=>Object.fromEntries(offered.value.map(({kind,max})=>[kind,Math.min(max,counts.value[kind]??0)] as const).filter(([,n])=>n>0)))
const total=computed(()=>Object.values(chosen.value).reduce((a,n)=>a+n,0))
const amount=(n:number)=>n===1?'1 Einheit':n+' Einheiten'
const profile=ref('defensive')
const profiles:Record<string,[string,string]>={defensive:['Halten','Bei Gegnern anhalten und feuern'],aggressive:['Jagen','Gegner in der Nähe verfolgen'],mission:['Durch\u00adbrechen','Weiterziehen, nur im Fahren feuern'],avoid:['Meiden','Gegnern möglichst ausweichen']}
const route=ref<'direct'|'left'|'right'|'own'>('direct')
const routeNames={direct:'Direkt',left:'Links herum',right:'Rechts herum',own:'Eigene Strecke'}
const more=ref(false),patrol=ref(false)
watch(more,async open=>{if(open){await nextTick();panel.value?.scrollTo({top:panel.value.scrollHeight,behavior:'smooth'})}})
const points=ref<number[][]>([]),drawing=ref(false)
const distinct=computed(()=>new Set(points.value.map(String)).size)
watch(points,()=>{if(distinct.value<2)patrol.value=false},{deep:true})
const blockedByStop=computed(()=>b.value?.overrides[side.value]==='stop')

function openSend(goal:Goal,source='',escort=''){
 tab.value='map'
 more.value=false
 patrol.value=false
 points.value=[]
 route.value='direct'
 sheet.value={type:'send',goal,source,escort}
 if(source){
  profile.value=b.value.orders[source].profile
  counts.value=Object.fromEntries(fighters.value.map(k=>[k,members(source,k).length]))
 }else if(!total.value){
  const first=offered.value.find(x=>x.max)
  if(first)counts.value={...counts.value,[first.kind]:1}
 }
}
function everyone(){counts.value=Object.fromEntries(offered.value.map(x=>[x.kind,x.max]))}
function step(kind:string,max:number,by:number){
 counts.value={...counts.value,[kind]:Math.max(0,Math.min(max,Math.min(max,counts.value[kind]??0)+by))}
}
function pickRoute(next:keyof typeof routeNames){
 route.value=next
 if(next==='own'){drawing.value=true}
 else points.value=[]
}
// Dieselben Sperren wie der Server, damit die Rückmeldung sofort kommt.
function addPoint(point:number[]){
 if(points.value.length>=12)return say('Mehr als zwölf Punkte gehen nicht',true)
 const room=Math.max(16,...Object.keys(chosen.value).map(k=>b.value.weapons[k].radius))
 const near=(o:any,r:number)=>Math.hypot(o.x-point[0],o.y-point[1])<=r
 if(scene.value.terrain.some((t:any)=>['rock','river'].includes(t.kind)&&near(t,t.radius+room)))return say('Dort ist ein Hindernis',true)
 if(['hq_blue','hq_red'].some(id=>near(objects.value[id],room+18)))return say('Zu nah am HQ',true)
 points.value.push(point)
}
function endDrawing(){
 drawing.value=false
 if(!points.value.length)route.value='direct'
}
const title=computed(()=>{
 const s=sheet.value
 if(s?.type!=='send')return ''
 if(patrol.value&&s.goal!=='recall')return 'Strecke ablaufen'
 return s.goal==='recall'?'Zurück ins HQ':s.goal==='hill'?'Zum Hill':s.goal==='attack'?'Zum gegnerischen HQ':'Begleitschutz für '+nameOf(s.escort)
})
const subtitle=computed(()=>{
 const s=sheet.value
 if(s?.type!=='send')return ''
 if(patrol.value&&s.goal!=='recall')return 'Immer wieder von Punkt zu Punkt'
 return s.goal==='recall'?'Der Rest behält seinen Auftrag':s.goal==='hill'?'Einnehmen und halten':s.goal==='attack'?'Angreifen, bis es ausgeschaltet ist':'Mitgehen und verteidigen'
})
async function deploy(){
 const s=sheet.value
 if(s?.type!=='send'||!total.value)return
 const escort=s.goal==='escort',home=s.goal==='recall',n=total.value
 const lane=route.value==='left'?(flipped.value?'east':'west'):route.value==='right'?(flipped.value?'west':'east'):'direct'
 const ok=await run('orders',{package:chosen.value,mission:patrol.value&&!home?'patrol':s.goal,source:s.source||null,profile:profile.value,
  route:escort||home?'direct':lane,points:escort||home?[]:points.value,escort:escort?s.escort:null,resource:null},
  amount(n)+(home?(n===1?' kehrt zurück':' kehren zurück'):patrol.value?' auf Patrouille':s.goal==='hill'?' auf dem Weg zum Hill':s.goal==='attack'?' auf dem Weg zum gegnerischen HQ':' als Begleitschutz'))
 if(ok&&sheet.value===s){sheet.value=null;points.value=[];selected.value=''}
}
async function recall(order:string){
 const pack:Record<string,number>={}
 for(const id of members(order))pack[objects.value[id].kind]=(pack[objects.value[id].kind]??0)+1
 const n=members(order).length
 if(await run('orders',{package:pack,mission:'recall',source:order},amount(n)+(n===1?' kehrt zurück':' kehren zurück')))sheet.value=null
}

// Karte
const nameOf=(id:string)=>types.value[objects.value[id]?.kind]?.name??'Einheit'
const orderOf=(id:string)=>b.value?Object.keys(b.value.orders).find(o=>b.value.orders[o].members.includes(id))??'':''
function target(id:string){
 if(!b.value||b.value.winner)return
 const goal=id==='hill'?'hill':id==='hq_'+enemy.value?'attack':null
 if(!goal)return
 // Ist das Blatt schon offen, ändert der Tipp nur das Ziel und behält die Auswahl.
 if(sheet.value?.type==='send'&&sheet.value.goal!=='escort')sheet.value.goal=goal
 else openSend(goal)
}
function select(id:string){
 selected.value=id
 if(id==='hq_'+enemy.value&&b.value&&!b.value.winner)return
 if(id==='hq_'+side.value&&economy.value&&props.joined)return open('base')
 sheet.value={type:'unit',id}
}
watch(objects,now=>{
 if(sheet.value?.type==='unit'&&!now[sheet.value.id])sheet.value=null
 if(sheet.value?.type==='send'&&sheet.value.source&&!b.value?.orders[sheet.value.source])sheet.value=null
 if(sheet.value?.type==='send'&&sheet.value.escort&&!now[sheet.value.escort]){sheet.value=null;say('Die Einheit ist nicht mehr im Feld',true)}
 if(selected.value&&!now[selected.value])selected.value=''
})
watch(()=>b.value?.event_generation,()=>{sheet.value=null;points.value=[];drawing.value=false;news.value=[];seen.value=0;cursor=-1})
const focus=computed<number[]|null>(()=>{
 const s=sheet.value
 if(!s||drawing.value||tab.value!=='map')return null
 const at=s.type==='source'?scene.value.terrain[s.index]:s.type==='unit'?objects.value[s.id]:
  s.goal==='hill'?scene.value.terrain.find((t:any)=>t.kind==='hill'):objects.value[s.goal==='attack'?'hq_'+enemy.value:s.goal==='recall'?'hq_'+side.value:s.escort]
 return at?[at.x,at.y]:null
})
const panel=ref<HTMLElement>(),cover=ref(0)
const observer=new ResizeObserver(()=>{cover.value=panel.value?.offsetHeight??0})
watch(panel,(now,old)=>{if(old)observer.unobserve(old);if(now)observer.observe(now);else cover.value=0})
onBeforeUnmount(()=>observer.disconnect())

// Truppen
const describe=(ids:string[])=>{
 const n:Record<string,number>={}
 for(const id of ids)n[objects.value[id].kind]=(n[objects.value[id].kind]??0)+1
 return Object.entries(n).map(([k,c])=>c+' '+types.value[k].name).join(', ')
}
const missions:Record<string,string>={hill:'Hill halten',attack:'HQ angreifen',recall:'Rückkehr zum HQ',patrol:'Patrouille',escort:'Begleitschutz',collect:'Rohstoff holen'}
const troops=computed(()=>!b.value?[]:Object.keys(b.value.orders).filter(id=>b.value.orders[id].side===side.value).map(id=>{
 const order=b.value.orders[id],ids=members(id)
 const hill=scene.value.terrain.find((t:any)=>t.kind==='hill')
 const near=ids.some(m=>Math.hypot(objects.value[m].x-hill.x,objects.value[m].y-hill.y)<=hill.radius)
 const fighting=b.value.events.some((e:any)=>e.type==='shot'&&ids.includes(e.source))
 const load=ids.reduce((sum,m)=>sum+(economy.value?.cargo[m]??0),0)
 const state=fighting?'kämpft':ids.length&&ids.every(m=>b.value.blocked.includes(m))?'kommt nicht durch':order.mission==='collect'?(load?load+' geladen':'unterwegs'):order.mission==='hill'&&near?'am Hill':'unterwegs'
 const max=ids.reduce((sum,m)=>sum+types.value[objects.value[m].kind].hp,0)
 return{id,mission:order.mission,ids,kind:objects.value[ids[0]]?.kind,label:missions[order.mission],text:ids.length?describe(ids):'',state,health:max?ids.reduce((sum,m)=>sum+objects.value[m].hp,0)/max:0}
}).filter(t=>t.ids.length))
const ready=computed(()=>Object.keys(b.value?.weapons??{}).map(k=>[k,pool(k)] as const).filter(([,n])=>n).map(([k,n])=>n+' '+types.value[k].name).join(', '))
const globals:Record<string,[string,string]>={retreat:['Alle zurück','Alle ziehen sich zurück'],rally:['Alle zum Hill','Alle sammeln sich am Hill'],defend:['HQ verteidigen','Alle verteidigen das HQ'],stop:['Niemand rückt aus','Ausrücken ist gesperrt']}
const override=computed(()=>b.value?.overrides[side.value]??'')
const command=(key:string)=>run('global',{command:key},key==='resume'?'Aufträge laufen weiter':globals[key][1])
function show(id:string){tab.value='map';selected.value=id;sheet.value={type:'unit',id}}

// Basis
const stock=computed(()=>economy.value?.stock[side.value]??0)
const queue=computed(()=>economy.value?.queue[side.value]??[])
const seconds=(ticks:number)=>Math.max(0,Math.ceil(ticks/10))+' s'
function whereIs(t:any){
 const x=flipped.value?600-t.x:t.x,y=flipped.value?800-t.y:t.y
 return (y<270?'oben':y>530?'unten':'Mitte')+(x<300?' links':' rechts')
}
const sources=computed(()=>economy.value?Object.entries<number>(economy.value.sources).map(([i,left])=>({index:Number(i),left,place:whereIs(scene.value.terrain[Number(i)]),busy:troops.value.filter(t=>t.mission==='collect'&&b.value.orders[t.id].resource===Number(i)).length})):[])
const freeCollectors=computed(()=>pool(collectorKind.value))
const movable=computed(()=>sheet.value?.type==='source'?troops.value.find(t=>t.mission==='collect'&&b.value.orders[t.id].resource!==(sheet.value as any).index):undefined)
async function collect(index:number,source=''){
 if(await run('orders',{package:{[collectorKind.value]:1},mission:'collect',resource:index,source:source||null},'Sammler unterwegs'))sheet.value=null
}

// Meldungen
const news=ref<{id:number,time:string,text:string,tone:string,tick:number,count:number}[]>([]),seen=ref(0)
let cursor=-1,hill='',shelled:Record<string,number>={},making:{kind:string,at:number}|null=null,serial=0,left:Record<string,number>={}
const clock=(tick:number)=>Math.floor(tick/600)+':'+String(Math.floor(tick/10)%60).padStart(2,'0')
function report(text:string,tone='',tick=props.world.tick){
 const same=news.value.slice(-4).find(n=>n.text===text&&tick-n.tick<40)
 if(same){same.count++;return}
 news.value=[...news.value,{id:serial++,time:clock(tick),text,tone,tick,count:1}].slice(-60)
 if(tab.value==='news')seen.value=news.value.length
}
const colour=(s:string)=>s==='blue'?'Blau':'Rot'
// Kartenposition für links und rechts, aus Sicht des Spielers.
const across=(x:number)=>(flipped.value?600-x:x)/600
let kinds:Record<string,string>={},spots:Record<string,number[]>={}
function hear(battle:any,after:number){
 kinds={...kinds,...battle.pool}
 for(const id in objects.value)kinds[id]=objects.value[id].kind
 const symbol=(id:string)=>types.value[kinds[id]]?.symbol??''
 for(const e of battle.events){
  if(e.id<=after)continue
  const later=Math.random()*.12
  if(e.type==='shot'){
   sound.play(shotSound(symbol(e.source)),across(e.from[0]),later)
   if(e.damage>0&&!['infantry','worker'].includes(symbol(e.target)))sound.play('impact',across(e.to[0]),later+.12)
  }else sound.play(['infantry','worker','anti-tank'].includes(types.value[e.kind]?.symbol)?'impact':'explosion',across(e.at[0]),later+.25)
 }
}
function engines(){
 let moving=0
 const now:Record<string,number[]>={}
 for(const [id,o] of Object.entries(objects.value)){
  now[id]=[o.x,o.y]
  const before=spots[id]
  if(before&&(before[0]!==o.x||before[1]!==o.y)&&['tank','supply','artillery','collector'].includes(types.value[o.kind].symbol))moving++
 }
 spots=now
 sound.drive(props.world.status==='running'?moving:0)
}
watch(()=>props.world.status,status=>{if(status!=='running')sound.drive(0)})
watch(()=>b.value?.winner,(now,before)=>{
 if(!now||before===undefined)return
 if(['hq_blue','hq_red'].some(id=>!(objects.value[id]?.hp>0)))sound.play('collapse')
 if(now!=='unentschieden')sound.play(!played.value||now===side.value?'victory':'defeat',.5,1.2)
})
watch(()=>props.world,()=>{
 const battle=b.value
 if(!battle)return
 const newest=battle.events.length?battle.events[battle.events.length-1].id:0
 const own=played.value
 const current=queue.value[0]?.finishes!=null?{kind:queue.value[0].kind,at:queue.value[0].finishes}:null
 if(cursor<0){
  cursor=newest;hill=battle.hill;shelled={};making=current;left={...(economy.value?.sources??{})}
  return
 }
 hear(battle,cursor)
 engines()
 for(const e of battle.events){
  if(e.id<=cursor)continue
  if(e.type==='destroyed')report((own?(e.side===side.value?'Verloren: ':'Zerstört: '):colour(e.side)+' verliert: ')+types.value[e.kind].name,e.side===side.value?'bad':'good',e.tick)
  else if(e.target.startsWith('hq_')&&e.tick-(shelled[e.target]??-999)>100){
   const mine=e.target==='hq_'+side.value
   report(own?(mine?'Dein HQ wird beschossen':'Deine Truppen beschießen das gegnerische HQ'):'HQ '+colour(e.target.slice(3))+' wird beschossen',mine?'bad':'good',e.tick)
   if(own&&mine)sound.play('alarm')
   shelled[e.target]=e.tick
  }
 }
 cursor=Math.max(cursor,newest)
 if(battle.hill!==hill){
  hill=battle.hill
  if(hill===side.value)sound.play('hill-won')
  else if(own&&hill===enemy.value)sound.play('hill-lost')
  report(hill==='neutral'?'Der Hill ist frei':hill==='umkämpft'?'Der Hill ist umkämpft':own?(hill===side.value?'Du hältst den Hill':'Der Gegner hält den Hill'):colour(hill)+' hält den Hill',hill===side.value?'good':hill===enemy.value?'bad':'')
 }
 if(making&&own&&props.world.tick>=making.at&&current?.at!==making.at){report(types.value[making.kind].name+' ist fertig','good');sound.play('ready')}
 making=current
 for(const [i,n] of Object.entries<number>(economy.value?.sources??{})){
  if(!n&&left[i])report('Quelle '+whereIs(scene.value.terrain[Number(i)])+' ist leer')
  left[i]=n
 }
})
const fresh=computed(()=>Math.max(0,news.value.length-seen.value))
const result=computed(()=>{
 const w=b.value?.winner
 if(!w)return ''
 return w==='unentschieden'?'Unentschieden':played.value?(w===side.value?'Gewonnen':'Verloren'):colour(w)+' gewinnt'
})
</script>
<template>
<div class="player" :data-status="world.status" :data-tick="world.tick" :data-speed="world.speed" :data-sounds="sounds">
<header class="top">
 <button class="chip who" aria-label="Partiemenü" :aria-expanded="menu" @click="menu=!menu"><i class="dot" :class="played?side:'none'"/><span>{{played?(name||(side==='blue'?'Blau':'Rot')):'Zuschauer'}}</span></button>
 <span class="gap"/>
 <span v-if="!online" class="chip warn" role="status">Verbinde …</span>
 <span v-else-if="world.status==='paused'" class="chip warn">Pause</span>
 <span v-if="b" class="chip" aria-label="Hill"><i class="dot" :class="b.hill==='umkämpft'?'both':b.hill==='neutral'?'none':b.hill"/><span>Hill{{b.hill==='umkämpft'?' umkämpft':b.control_ticks?' '+clock(b.control_ticks):''}}</span></span>
 <span v-if="economy" class="chip" aria-label="Rohstoff"><i class="gem"/><span>{{stock}}</span></span>
</header>
<div v-if="menu" class="menu">
 <p>{{({paused:'Pausiert',running:'Läuft',ended:'Beendet'} as Record<string,string>)[world.status]}} · Tempo {{world.speed}}× · {{clock(world.tick)}}</p>
 <button v-if="!played" @click="side=enemy;menu=false">Karte drehen</button>
 <button v-if="field?.figures" :aria-pressed="field.effects" @click="field.toggleEffects()">Bewegungseffekte {{field.effects?'an':'aus'}}</button>
 <button :aria-pressed="audible" @click="sound.toggle()">Ton {{audible?'an':'aus'}}</button>
 <a href="/">Zur Lobby</a>
 <button v-if="joined" class="danger" @click="emit('release')">Platz freigeben</button>
</div>
<div class="stage">
 <Field ref="field" v-show="tab==='map'" compact :flipped="flipped" :skin="world.skin" :events="b?.events" :run="b?.event_generation" :scene="scene"
  :selected="selected" :points="points" :drawing="drawing" :focus="focus" :cover="cover"
  @point="addPoint" @target="target" @select="select" @source="economy&&(selected='',sheet={type:'source',index:$event})" @blank="sheet=null;selected='';menu=false"/>
 <div v-if="override&&joined&&tab==='map'&&!drawing" class="banner"><span>{{globals[override][1]}}</span><button :disabled="!live||busy" @click="command('resume')">Aufheben</button></div>
 <p v-if="error" class="banner" role="alert">{{error}}</p>

 <section v-if="tab==='troops'" class="page" aria-label="Truppen">
  <h2>Truppen</h2>
  <p v-if="hint" class="soft">{{hint}}</p>
  <p v-if="b?.scripted" class="soft">Vorführung: Beide Seiten spielen automatisch.</p>
  <p v-if="!troops.length" class="empty">Noch niemand unterwegs.</p>
  <div v-for="t in troops" :key="t.id" class="row troop">
   <button class="plain" @click="show(t.ids[0])">
    <span class="icon" :class="side" :style="icon(t.kind)"/>
    <span class="text"><b>{{t.label}}</b><span>{{t.text}} · {{t.state}}</span><span class="health"><i :class="side" :style="{width:t.health*100+'%'}"/></span></span>
   </button>
   <div v-if="joined&&!b?.scripted" class="orders">
    <button v-if="types[t.kind].symbol!=='collector'" :aria-label="'Neues Ziel: '+t.label+', '+t.text" :disabled="!live||busy" @click="openSend(t.mission==='hill'?'attack':'hill',t.id)">Neues Ziel</button>
    <button v-if="t.mission!=='recall'" :disabled="!live||busy" @click="recall(t.id)">Zurück</button>
   </div>
  </div>
  <h3>Im HQ bereit</h3>
  <p>{{ready||'Niemand'}}</p>
  <button v-if="joined&&!b?.scripted" class="go" :disabled="!live||!fighters.some(k=>pool(k))" @click="openSend('hill')">Ziel wählen</button>
  <template v-if="!b?.scripted">
  <h3>Befehl an alle</h3>
  <div class="grid"><button v-for="(text,key) in globals" :key="key" :aria-pressed="override===key" :disabled="!live||busy" @click="command(override===key?'resume':String(key))">{{text[0]}}</button></div>
  <p v-if="override" class="soft">{{globals[override][1]}}. Nochmals tippen hebt den Befehl auf.</p>
  </template>
 </section>

 <section v-if="tab==='base'&&economy" class="page" aria-label="Basis">
  <h2>Basis</h2>
  <p v-if="hint" class="soft">{{hint}}</p>
  <h3>Bauen</h3>
  <div v-for="(recipe,kind) in economy.recipes" :key="kind" class="row">
   <span class="icon" :class="side" :style="icon(String(kind))"/>
   <span class="text"><b>{{types[kind].name}}</b><span>{{seconds(recipe.ticks)}}{{stock<recipe.cost?' · Rohstoff reicht noch nicht':''}}</span></span>
   <button class="price" :aria-label="types[kind].name+' bauen, '+recipe.cost+' Rohstoff'" :disabled="!live||busy||queue.length>=24" @click="run('production',{kind,count:1},types[kind].name+' eingeplant')"><i class="gem"/>{{recipe.cost}}</button>
  </div>
  <h3>In Arbeit</h3>
  <p v-if="!queue.length" class="soft">Nichts geplant</p>
  <div v-for="(item,index) in queue" :key="index" class="row slim">
   <b>{{types[item.kind].name}}</b><span>{{item.finishes!==null?'fertig in '+seconds(item.finishes-world.tick):stock<economy.recipes[item.kind].cost?'wartet auf Rohstoff':'wartet'}}</span>
  </div>
  <h3>Rohstoffquellen</h3>
  <p class="soft">{{freeCollectors?freeCollectors+(freeCollectors===1?' Sammler wartet':' Sammler warten')+' im HQ':'Kein Sammler im HQ'}}</p>
  <div v-for="s in sources" :key="s.index" class="row">
   <span class="icon gold" :style="icon('source')"/>
   <span class="text"><b>{{s.place}}</b><span>{{s.left?'noch '+s.left:'leer'}}{{s.busy?' · Sammler vor Ort':''}}</span></span>
   <button :aria-label="'Sammler zur Quelle '+s.place" :disabled="!live||busy||!freeCollectors||!s.left||blockedByStop" @click="collect(s.index)">Schicken</button>
  </div>
 </section>

 <section v-if="tab==='news'" class="page" aria-label="Meldungen">
  <h2>Meldungen</h2>
  <p v-if="!news.length" class="empty">Noch nichts passiert.</p>
  <div v-for="n in [...news].reverse()" :key="n.id" class="row slim note" :class="n.tone"><time>{{n.time}}</time><span>{{n.text}}{{n.count>1?' ('+n.count+'×)':''}}</span></div>
 </section>

 <div v-if="drawing" ref="panel" class="sheet draw">
  <p><b>Strecke antippen</b><br><span class="soft">{{points.length?points.length+' von 12 Punkten':'Ein Punkt nach dem anderen'}}</span></p>
  <button :disabled="!points.length" aria-label="Letzten Punkt entfernen" @click="points.pop()">↶</button>
  <button class="go" @click="endDrawing">Fertig</button>
 </div>
 <div v-else-if="sheet&&tab==='map'" ref="panel" class="sheet" role="dialog" :aria-label="title||'Details'">
  <button class="close" aria-label="Schließen" @click="sheet=null;selected=''">×</button>
  <template v-if="sheet.type==='send'">
   <h2>{{title}}</h2><p class="soft">{{subtitle}}</p>
   <div v-if="sheet.goal!=='escort'" class="seg" :class="sheet.source?'three':'two'"><button :aria-pressed="sheet.goal==='hill'" @click="sheet.goal='hill'">Hill</button><button :aria-pressed="sheet.goal==='attack'" @click="sheet.goal='attack'">Gegner-HQ</button><button v-if="sheet.source" :aria-pressed="sheet.goal==='recall'" @click="sheet.goal='recall'">Zurück</button></div>
   <p v-if="hint||b.scripted" class="soft">{{b.scripted?'Vorführung: Beide Seiten spielen automatisch.':hint}}</p>
   <template v-if="blockedByStop&&!sheet.source"><p>Ausrücken ist gesperrt.</p><button class="go" :disabled="!live||busy" @click="command('resume')">Sperre aufheben</button></template>
   <template v-else-if="!offered.some(x=>x.max)"><p>Niemand ist im HQ bereit.</p><button v-if="economy" class="go" @click="open('base')">Zur Basis</button></template>
   <template v-else>
   <div v-for="x in offered" :key="x.kind" class="row unit">
    <span class="icon" :class="side" :style="icon(x.kind)"/>
    <span class="text"><b>{{types[x.kind].name}}</b><span>{{x.max}} {{sheet.source?'im Trupp':'im HQ'}}</span></span>
    <span class="stepper"><button :aria-label="types[x.kind].name+' weniger'" :disabled="!chosen[x.kind]" @click="step(x.kind,x.max,-1)">−</button><output :aria-label="types[x.kind].name">{{chosen[x.kind]??0}}</output><button :aria-label="types[x.kind].name+' mehr'" :disabled="(chosen[x.kind]??0)>=x.max" @click="step(x.kind,x.max,1)">+</button></span>
   </div>
   <template v-if="sheet.goal!=='escort'&&sheet.goal!=='recall'">
    <button class="fold" :aria-expanded="more" @click="more=!more"><span>Verhalten und Weg</span><span>{{profiles[profile][0].replace('\u00ad','')}} · {{routeNames[route]}} {{more?'▴':'▾'}}</span></button>
    <template v-if="more">
     <div class="seg"><button v-for="(text,key) in profiles" :key="key" :aria-pressed="profile===key" @click="profile=String(key)">{{text[0]}}</button></div>
     <p class="soft tight">{{profiles[profile][1]}}</p>
     <div class="seg"><button v-for="(text,key) in routeNames" :key="key" :aria-pressed="route===key" @click="pickRoute(key)">{{text}}</button></div>
     <label v-if="distinct>1" class="check"><input v-model="patrol" type="checkbox">Strecke ständig ablaufen</label>
    </template>
   </template>
   <div class="final"><button v-if="total<offered.reduce((a,x)=>a+x.max,0)" @click="everyone">Alle</button><button class="go" :disabled="!live||busy||!total" @click="deploy">{{total?amount(total)+(sheet.goal==='recall'?' zurückrufen':sheet.source?' umleiten':' entsenden'):'Einheiten wählen'}}</button></div>
   </template>
  </template>
  <template v-else-if="sheet.type==='unit'&&objects[sheet.id]">
   <div class="row unit"><span class="icon" :class="objects[sheet.id].side" :style="icon(objects[sheet.id].kind)"/>
    <span class="text"><b>{{nameOf(sheet.id)}}</b><span>{{!b?(objects[sheet.id].side==='blue'?'Blau':'Rot'):objects[sheet.id].side===side?(troops.find(t=>t.id===orderOf((sheet as any).id))?.label??(played?'Deine Basis':'')):played?'Gegner':objects[sheet.id].side==='blue'?'Blau':'Rot'}}</span>
    <span class="health"><i :class="objects[sheet.id].side" :style="{width:objects[sheet.id].hp/types[objects[sheet.id].kind].hp*100+'%'}"/></span></span>
    <span class="hp">{{objects[sheet.id].hp}} / {{types[objects[sheet.id].kind].hp}}</span></div>
   <div v-if="joined&&objects[sheet.id].side===side&&orderOf(sheet.id)" class="final">
    <button v-if="b.orders[orderOf(sheet.id)].mission!=='recall'" :disabled="!live||busy" @click="recall(orderOf(sheet.id))">{{members(orderOf(sheet.id)).length>1?'Alle zurück':'Zurückrufen'}}</button>
    <button v-if="types[objects[sheet.id].kind].symbol!=='collector'" :disabled="!live||busy" @click="openSend('hill',orderOf(sheet.id))">{{members(orderOf(sheet.id)).length>1?'Aufteilen':'Umleiten'}}</button>
    <button :disabled="!live||busy" @click="openSend('escort','',sheet.id)">Begleiten</button>
   </div>
   <p v-if="joined&&orderOf(sheet.id)&&members(orderOf(sheet.id)).length>1" class="soft tight">Trupp: {{describe(members(orderOf(sheet.id)))}}. Mit Aufteilen bekommt nur ein Teil ein neues Ziel.</p>
  </template>
  <template v-else-if="sheet.type==='source'&&economy">
   <h2>Rohstoffquelle</h2><p class="soft">{{economy.sources[sheet.index]?'Noch '+economy.sources[sheet.index]+' Rohstoff':'Leer'}}</p>
   <p v-if="hint" class="soft">{{hint}}</p>
   <button v-if="freeCollectors" class="go" :disabled="!live||busy||!economy.sources[sheet.index]||blockedByStop" @click="collect(sheet.index)">Sammler schicken</button>
   <button v-else-if="movable" class="go" :disabled="!live||busy||!economy.sources[sheet.index]" @click="collect(sheet.index,movable.id)">Sammler hierher umleiten</button>
   <p v-else class="soft">Kein freier Sammler. In der Basis kannst du einen bauen.</p>
  </template>
 </div>
 <div v-if="result" class="result" role="status"><h2>{{result}}</h2><a href="/">Zur Lobby</a></div>
 <p v-if="toast" class="toast" :class="{bad:toast.bad,low:override&&tab==='map'}" role="status">{{toast.text}}</p>
</div>
<nav v-if="b" class="tabs" aria-label="Spielmenü" :style="{gridTemplateColumns:'repeat('+tabs.length+',1fr)'}">
 <button v-for="t in tabs" :key="t.id" :aria-label="t.label" :aria-pressed="tab===t.id" @click="open(t.id)">
  <span class="mark"><svg viewBox="0 0 24 24" aria-hidden="true"><path :d="t.path"/></svg><em v-if="t.id==='troops'&&troops.length">{{troops.length}}</em><em v-if="t.id==='news'&&fresh" class="hot">{{fresh>9?'9+':fresh}}</em></span>
  {{t.label}}
 </button>
</nav>
</div>
</template>
<style scoped>
.player{position:fixed;inset:0;width:min(100vw,640px);margin:auto;display:flex;flex-direction:column;background:#121c1a;color:#e2eee9;font-size:15px;line-height:1.35}
.player :is(p,span,h3){color:inherit}.player b{color:inherit;font-size:16px}.player p{margin:4px 0}
.player button{min-height:44px;margin:0;padding:0 13px;border:0;border-radius:11px;background:#25393a;color:#c4ed82;font-weight:600;font-size:14px;max-width:none}
.player button:disabled{opacity:.4;cursor:default}
.player button:focus-visible,.player a:focus-visible{outline:2px solid #e2eee9;outline-offset:2px}
.player button[aria-pressed=true]{background:#c4ed82;color:#142118}
.player .soft{color:#a1b5b0;font-size:14px}.tight{margin-top:6px}
h2{font-size:20px;margin:0}h3{margin:20px 0 4px;font:600 13px system-ui;letter-spacing:0;text-transform:none;color:#a1b5b0!important}
.top{height:auto;min-height:52px;flex:none;justify-content:flex-start;gap:6px;padding:4px 10px;background:#15221f;border:0}
.gap{flex:1}
.player .chip{display:flex;align-items:center;gap:6px;min-height:32px;padding:0 10px;border-radius:16px;background:#1f312d;color:#e2eee9;font-weight:600;font-size:14px;white-space:nowrap}
.player .who{min-height:44px;border-radius:22px;min-width:0}.who span{overflow:hidden;text-overflow:ellipsis;max-width:26vw}
.player .warn{background:#5a4a1f}
.dot{flex:none;width:10px;height:10px;border-radius:50%;background:#61736e}.dot.blue,.health .blue{background:#66ceff}.dot.red,.health .red{background:#ff8777}.dot.both{background:linear-gradient(90deg,#66ceff 50%,#ff8777 50%)}
.gem{flex:none;width:10px;height:13px;background:#f3bd64;clip-path:polygon(50% 0,100% 30%,80% 100%,20% 100%,0 30%)}
.menu{position:absolute;z-index:9;top:54px;left:8px;width:250px;padding:10px;display:grid;gap:8px;background:#1f312d;border-radius:14px;box-shadow:0 8px 28px #0009}
.menu a,.result a{display:grid;place-items:center;min-height:44px;border-radius:11px;background:#25393a;color:#c4ed82;font-weight:600;text-decoration:none}
.player .danger{color:#ff9b89}
.stage{position:relative;flex:1;min-height:0;display:flex}
.stage>:deep(.field){flex:1}
.page{position:absolute;inset:0;width:auto;display:block;overflow:auto;padding:14px 14px 28px}
.empty{padding:18px 0;color:#a1b5b0!important}
.row{display:flex;align-items:center;gap:10px;min-height:58px;padding:6px 0;border-top:1px solid #263834}
h3+.row,h2+.row,.soft+.row{border-top:0}.row.slim{min-height:40px;justify-content:space-between}
.text{display:grid;flex:1;min-width:0}.text>span{color:#a1b5b0;font-size:14px}
.player .plain{flex:1;min-width:0;display:flex;align-items:center;gap:10px;padding:0;background:none;color:inherit;text-align:left;font-weight:400}
.icon{flex:none;width:42px;height:42px;border-radius:10px;background:#102020;display:grid;place-items:center;color:#66ceff!important}.icon.red{color:#ff8777!important}.icon.gold{color:#f3bd64!important}
.icon::before{content:"";width:28px;height:28px;background:currentColor;mask:var(--icon) center/contain no-repeat}
.health{display:block;height:5px;margin-top:5px;max-width:150px;border-radius:3px;background:#0c1614;overflow:hidden}.health i{display:block;height:100%}
.hp{font-variant-numeric:tabular-nums;color:#a1b5b0!important;margin-right:44px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:6px}.grid button{min-height:48px}
.price{display:flex;align-items:center;gap:7px}
.note{justify-content:flex-start!important;gap:12px}.note time{color:#a1b5b0;font-variant-numeric:tabular-nums}.note.bad span{color:#ff9b89}.note.good span{color:#c4ed82}
.sheet{position:absolute;z-index:4;left:0;right:0;bottom:0;max-height:78%;overflow:auto;padding:14px 14px 12px;background:#1a2826;border-radius:18px 18px 0 0;box-shadow:0 -8px 24px #0006}
.player .close{position:absolute;top:6px;right:8px;width:44px;padding:0;background:none;color:#a1b5b0;font-size:26px;font-weight:400}
.sheet .unit{min-height:54px;padding:4px 0}.soft+.unit,.close+.unit{border-top:0}
.stepper{display:flex;align-items:center}.player .stepper button{width:44px;padding:0;font-size:22px}.stepper output{width:34px;text-align:center;font-size:18px;font-weight:700}
.player .fold{width:100%;display:flex;justify-content:space-between;align-items:center;padding:0;background:none;border-top:1px solid #263834;border-radius:0}
.seg{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:4px}.seg.three{grid-template-columns:repeat(3,1fr);margin:8px 0}.seg.two{grid-template-columns:1fr 1fr;margin:8px 0}.troop{flex-wrap:wrap}.troop .plain{flex:1 0 100%}.orders{display:flex;gap:8px;width:100%;padding-bottom:6px}.orders button{flex:1}.player .seg button{padding:0 4px;font-size:13px;line-height:1.15;hyphens:manual}
.check{display:flex;align-items:center;gap:10px;min-height:44px}.check input{width:22px;height:22px;accent-color:#c4ed82}
.final{display:flex;gap:8px;margin-top:8px}.final:last-child{position:sticky;bottom:-12px;margin:4px 0 -12px;padding:6px 0 12px;background:#1a2826}.final button{flex:1}.final button:first-child:not(:last-child):not(.go){flex:1}
.player .go{flex:3!important;width:100%;min-height:52px;border-radius:14px;background:#c4ed82;color:#142118;font-size:16px;font-weight:700}
.draw{display:flex;align-items:center;gap:8px}.draw p{flex:1}.player .draw .go{width:auto;flex:none!important}
.banner{position:absolute;z-index:3;top:8px;left:8px;right:8px;margin:0!important;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px 4px 4px 14px;background:#5a4a1f;border-radius:14px;font-weight:600}
.toast{position:absolute;z-index:8;top:8px;left:50%;transform:translateX(-50%);width:max-content;max-width:92%;margin:0!important;padding:12px 16px;border-radius:12px;background:#e2eee9;color:#142118!important;font-weight:600;box-shadow:0 6px 20px #0007;pointer-events:none}.toast.low{top:70px}.toast.bad{background:#ff9b89}
.result{position:absolute;z-index:7;top:50%;left:50%;transform:translate(-50%,-50%);width:240px;padding:20px;display:grid;gap:14px;text-align:center;background:#1a2826f2;border-radius:18px;box-shadow:0 8px 28px #0009}.result h2{font-size:26px}
.tabs{flex:none;display:grid;background:#15221f;border-top:1px solid #293936;padding-bottom:env(safe-area-inset-bottom)}
.player .tabs button{display:grid;justify-items:center;align-content:center;gap:3px;min-height:64px;padding:0;border-radius:0;background:none;color:#a1b5b0;font-size:12px;font-weight:500}
.player .tabs button[aria-pressed=true]{background:none;color:#c4ed82;font-weight:700}
.mark{position:relative;width:24px;height:24px}.mark svg{fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.mark em{position:absolute;top:-6px;left:15px;min-width:17px;height:17px;padding:0 4px;border-radius:9px;background:#c4ed82;color:#142118;font:700 11px/17px system-ui;text-align:center}.mark .hot{background:#ff9b89}
</style>
