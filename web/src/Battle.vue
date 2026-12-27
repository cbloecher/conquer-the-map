<script setup lang="ts">
import {computed,ref,watch} from 'vue'
const props=defineProps<{world:any,mapTarget:{id:string}|null,adminToken:string,playerToken?:string,desktop:boolean,points:number[][],drawing:boolean}>()
const side=defineModel<string>('side',{required:true})
const emit=defineEmits(['update:points','update:drawing'])
const escort=ref('')
const resource=ref<number|null>(null)
const product=ref('rifle')
const quantity=ref(1)
const candidates=computed(()=>Object.keys(props.world.scene.objects).filter(id=>{
 const unit=props.world.scene.objects[id]
 return unit.side===side.value&&b.value.weapons[unit.kind]
}))
const profile=ref('defensive')
const profiles={defensive:'Defensiv',aggressive:'Aggressiv',mission:'Missionsorientiert',avoid:'Ausweichend'}
const globals:Record<string,string>={retreat:'Rückzug zum HQ',rally:'Am Hill sammeln',stop:'Entsendung stoppen',defend:'HQ verteidigen',resume:'Aufträge fortsetzen'}
const b=computed(()=>props.world.battle)
const source=ref('')
const commandToken=computed(()=>props.adminToken||props.playerToken||'')
watch(candidates,ids=>{if(!ids.includes(escort.value))escort.value=''})
const counts=ref<Record<string,number>>({rifle:1,armor:0,gun:0})
const route=ref('direct'),message=ref('')
type Panel = 'orders'|'economy'|'global'|'log'
const panel=ref<Panel|null>(props.desktop?(b.value.scripted||b.value.winner?'log':'orders'):null)
const panels=computed<{id:Panel,label:string}[]>(()=>[
 ...(!b.value.scripted&&!b.value.winner?[
  {id:'orders' as const,label:'Aufträge'},
  ...(b.value.economy?[{id:'economy' as const,label:'Wirtschaft'}]:[]),
  {id:'global' as const,label:'Globale Befehle'}
 ]:[]),
 {id:'log',label:'Kampflog'}
])
watch(panels, items=>{
 if(panel.value&&!items.some(item=>item.id===panel.value))panel.value=props.desktop?'log':null
})
const buttonLabels:Record<Panel,string>={orders:'Aufträge',economy:'Wirtschaft',global:'Global',log:'Kampflog'}
const buttonIcons:Record<Panel,string>={
 orders:'M3 19 20 4M10 4h10v10M3 12v7h7',
 economy:'M3 8h18v13H3zM2 4h20v4H2zM9 12h6',
 global:'M5 22V3m0 1h14l-4 5 4 5H5',
 log:'M9 5h12M9 12h12M9 19h12M3 5h1M3 12h1M3 19h1',
}
function togglePanel(next:Panel){
 panel.value=!props.desktop&&panel.value===next?null:next
 message.value=''
}
const selectedTarget=ref('')
watch(()=>props.mapTarget,target=>{
 if(!target||b.value.winner||b.value.scripted)return
 selectedTarget.value=target.id
 source.value=''
 panel.value='orders'
})
const labels:Record<string,string>={escort:'Eskorte',patrol:'Patrouille',hill:'Hill halten',attack:'HQ angreifen',recall:'Rückruf',red:'Rot',blue:'Blau',neutral:'Neutral',direct:'Direkt',west:'West',east:'Ost'}
const types=computed(()=>props.world.scene.packs[props.world.scene.pack].types)
const orders=computed(()=>Object.keys(b.value.orders).filter(id=>b.value.orders[id].side===side.value))
function available(kind:string){
 const order=b.value.orders[source.value]
 return order?order.members.filter((id:string)=>props.world.scene.objects[id]?.kind===kind).length:
 Object.keys(b.value.pool).filter(id=>id.startsWith(side.value+'_')&&b.value.pool[id]===kind).length
}
const pack=computed(()=>Object.fromEntries(Object.entries(counts.value).filter(([,n])=>n>0)))
const invalid=computed(()=>!Object.keys(pack.value).length||Object.entries(counts.value).some(([k,n])=>!Number.isInteger(n)||n<0||n>available(k)))
function draw(value:boolean){
 emit('update:drawing',value)
 if(value)route.value='direct'
 if(!props.desktop)panel.value=value?null:'orders'
}
watch(side,()=>{source.value='';message.value='';emit('update:points',[])})
watch(orders,()=>{if(!orders.value.includes(source.value))source.value=''})
const busy=ref(false)
const confirmedRevision=ref(0)
watch(()=>props.world.battle.event_generation,()=>{confirmedRevision.value=0})
async function send(mission:string){
 busy.value=true
 try{
 const global=mission in globals
 const production=mission==='produce'
 const collect=mission==='collect'
 const payload=production?{kind:product.value,count:quantity.value}:global?{command:mission}:{package:mission==='collect'?{collector:1}:pack.value,mission,resource:mission==='collect'?resource.value:null,escort:mission==='escort'?escort.value:null,route:mission==='escort'||collect?'direct':route.value,profile:profile.value,points:mission==='escort'||collect?[]:props.points,source:collect?null:source.value||null}
 const url=production?'/api/production':global?'/api/global':'/api/orders'
 const generation=b.value.event_generation
 const commandSide=side.value
 const auth=commandToken.value
 const submit=(revision:number)=>fetch(url,{method:'POST',
  headers:{Authorization:'Bearer '+auth,'Content-Type':'application/json'},
  body:JSON.stringify({side:commandSide,...payload,revision,generation})})
 let result=await submit(Math.max(props.world.revision,confirmedRevision.value))
 let data=await result.json()
 if(result.status===409&&data.detail?.generation===generation&&typeof data.detail?.revision==='number'){
  result=await submit(data.detail.revision)
  data=await result.json()
 }
 if(result.ok){
  if(b.value.event_generation===generation)confirmedRevision.value=data.revision
  message.value=production?'Produktion eingeplant':global?globals[mission]:'Auftrag erteilt'
  if(!global&&!production&&!collect){emit('update:points',[]);draw(false)}
 }else{
  const detail=data.detail
  message.value=typeof detail==='string'?detail:'Eingaben prüfen'
 }
 }catch{message.value='Verbindung prüfen'}
 finally{busy.value=false}
}
</script>
<template>
<div class="battle">
<div class="summary">
<strong v-if="b.winner">Ende · {{labels[b.winner]||b.winner}}</strong>
<span v-else>Hill · {{labels[b.hill]||b.hill}} {{b.control_ticks? (b.control_ticks/10).toFixed(1)+' s':''}}</span>
<template v-if="drawing"><button @click="emit('update:points',points.slice(0,-1))">↶ {{points.length}}</button><button @click="draw(false)">Fertig</button></template>
<span v-if="b.scripted">Skriptgefecht</span>
</div>
<nav v-if="!drawing" class="battle-menu" aria-label="Spielmenü">
 <button v-for="item in panels" :key="item.id" :aria-label="item.label"
  :aria-pressed="panel===item.id" @click="togglePanel(item.id)">
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
   <path :d="buttonIcons[item.id]" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
  </svg>
  <span>{{buttonLabels[item.id]}}</span>
 </button>
</nav>
<div v-if="panel&&!drawing" class="commands" :class="{sheet:!desktop}">
<div class="panel-heading">
 <h3>{{panels.find(item=>item.id===panel)?.label}}</h3>
 <button v-if="!desktop" aria-label="Menü schließen" @click="panel=null">Schließen</button>
</div>
<template v-if="panel!=='log'">
<label v-if="desktop">Partei<select v-model="side"><option value="blue">Blau</option><option value="red">Rot</option></select></label>
<p v-if="!commandToken">Über die Lobby der Partie beitreten.</p>
<p v-else-if="world.status!=='running'">Die Partie ist pausiert.</p>
</template>
<template v-if="panel==='orders'">
<p v-if="selectedTarget">Kartenziel · {{selectedTarget==='hill'?'Hill':selectedTarget==='hq_blue'?'Blaues HQ':'Rotes HQ'}}
<button @click="selectedTarget=''">Ziel lösen</button></p>
<p v-if="selectedTarget==='hq_'+side">Für einen Angriff die gegnerische Partei auswählen.</p>
<label>Auswahl<select v-model="source"><option value="">HQ-Pool</option><option v-for="id in orders" :key="id" :value="id">#{{id}} · {{labels[b.orders[id].mission]}} {{b.orders[id].escort||""}} ({{b.orders[id].members.length}})</option></select></label>
<label v-for="k in Object.keys(b.weapons)" :key="k">{{types[k].name}} · {{available(k)}} verfügbar<input v-model.number="counts[k]" :aria-label="types[k].name" type="number" min="0" :max="available(k)"></label>
<label>Profil<select v-model="profile"><option v-for="(name,k) in profiles" :key="k" :value="k">{{name}}</option></select></label>
<label>Route<select v-model="route" :disabled="!!points.length"><option v-for="r in ['direct','west','east']" :key="r" :value="r">{{labels[r]}}</option></select></label>
<button @click="draw(!drawing)">{{drawing?'Fertig zeichnen':'Wegpunkte setzen'}} ({{points.length}}/12)</button>
<button v-if="points.length" @click="emit('update:points',[])">Leeren</button>
<p v-if="source">Eine Teilmenge teilt den Auftrag. Die übrigen Einheiten behalten ihr Ziel.</p>
<button v-for="m in (source?['hill','attack','patrol','recall']:['hill','attack','patrol'])" :key="m"
 v-show="!selectedTarget||(selectedTarget==='hill'?m==='hill':m==='attack')"
 :disabled="(selectedTarget==='hq_'+side)||!commandToken||busy||world.status!=='running'||invalid||drawing||(m==='patrol'&&points.length<2)||(!source&&b.overrides[side]==='stop')" @click="send(m)">{{labels[m]}}</button>
<template v-if="candidates.length&&!selectedTarget">
<label>Begleitziel<select v-model="escort">
<option value="">Einheit wählen</option>
<option v-for="id in candidates" :key="id" :value="id">{{types[world.scene.objects[id].kind].name}} · {{id}}</option>
</select></label>
<button :disabled="!escort||!commandToken||busy||invalid||drawing||world.status!=='running'||(!source&&b.overrides[side]==='stop')" @click="send('escort')">Eskorte</button>
<p v-if="escort">Folgt dem Ziel direkt. Bei Zielverlust kehrt die Eskorte zum HQ zurück.</p>
</template>
<p v-if="b.blocked.length">Blockiert · {{b.blocked.join(', ')}}</p>
</template>
<template v-else-if="panel==='economy'&&b.economy">
<p>{{b.economy.stock[side]}} Rohstoff</p>
<label>Quelle<select aria-label="Quelle" v-model="resource"><option :value="null">Quelle wählen</option>
<option v-for="(remaining,index) in b.economy.sources" :key="index" :value="Number(index)" :disabled="!remaining">
{{world.scene.terrain[index].x}} / {{world.scene.terrain[index].y}} · {{remaining}} Rohstoff</option></select></label>
<button :disabled="!commandToken||busy||resource===null||world.status!=='running'||!Object.keys(b.pool).some(id=>id.startsWith(side+'_')&&b.pool[id]==='collector')||b.overrides[side]==='stop'" @click="send('collect')">Sammeln</button>
<label>Produktion<select v-model="product">
<option v-for="(recipe,id) in b.economy.recipes" :key="id" :value="id">{{types[id].name}} · {{recipe.cost}}</option>
</select></label>
<label>Stückzahl<input type="number" min="1" max="12" v-model.number="quantity"></label>
<button :disabled="!commandToken||busy||world.status!=='running'||!Number.isInteger(quantity)||quantity<1||quantity>12" @click="send('produce')">Produktion einplanen</button>
<ul v-if="b.economy.queue[side].length">
<li v-for="(item,index) in b.economy.queue[side]" :key="index">{{types[item.kind].name}} ·
{{item.finishes!==null? 'Fertig in '+((item.finishes-world.tick)/10).toFixed(1)+' s': b.economy.stock[side]<b.economy.recipes[item.kind].cost?'Rohstoff fehlt':'Wartet auf Produktionsplatz'}}</li>
</ul>
</template>
<template v-else-if="panel==='global'">
<p v-if="b.overrides[side]">Aktiv · {{globals[b.overrides[side]]}}</p>
<button v-for="(name,key) in globals" :key="key" :disabled="!commandToken||busy||world.status!=='running'" @click="send(String(key))">{{name}}</button>
</template>
<template v-else-if="panel==='log'">
 <p v-if="!b.log.length">Noch keine Gefechtsereignisse.</p>
 <div v-for="(line,index) in [...b.log].reverse()" :key="index"><code>{{line}}</code></div>
</template>
<p v-if="message" aria-live="polite">{{message}}</p>
</div>
</div>
</template>
<style scoped>
.summary,label{display:flex;align-items:center;justify-content:space-between}
.summary{padding:4px 10px;background:#1a2826}
.battle-menu{display:flex;justify-content:center;gap:6px;padding:5px;background:#1a2826}
.battle-menu button{display:grid;place-content:center;justify-items:center;gap:3px;flex:0 1 62px;aspect-ratio:1;margin:0;padding:3px;min-height:48px;font-size:10px;line-height:1.15}
.battle-menu svg{width:24px;height:24px}
.battle-menu span{color:inherit}
.battle-menu button[aria-pressed=true]{background:#c4ed82;color:#142118;font-weight:700}
.panel-heading{display:flex;justify-content:space-between;align-items:center}
.sheet{position:absolute;bottom:100px;left:0;right:0;max-height:70%;overflow:auto;background:#142421f7;padding:15px;z-index:3}
select{max-width:65%;background:#213632;color:white;border:1px solid #415650;padding:9px;border-radius:6px;margin:3px}
button:disabled{opacity:.45}
button:enabled{color:#c4ed82}
</style>
