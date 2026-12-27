<script setup lang="ts">
import {defineAsyncComponent,ref,computed,watch} from 'vue'
import Rules from './Rules.vue'
import Weapons from './Weapons.vue'
import Battle from './Battle.vue'
import Field from './Map.vue'
const Editor=defineAsyncComponent(()=>import('./Editor.vue'))
const raw=ref(false)
const configuring=ref(false)
const mapTarget=ref<{id:string}|null>(null)
const routes=ref<any>(null)
const points=ref<number[][]>([])
const drawing=ref(false)
const rulesOpen=ref(false)
const notice=ref('')
const developer=computed(()=>history.value?.role==='developer')
const admin=location.pathname.startsWith('/admin')
const party=ref(new URLSearchParams(location.search).get('side')==='red'?'red':'blue')
const world=ref<any>(),online=ref(false),selected=ref(admin?'hq_blue':'hq_'+party.value)
watch(()=>world.value?.battle!=null,()=>{points.value=[];drawing.value=false})
const scene=computed(()=>world.value?.scene)
const unit=computed(()=>scene.value?.objects[selected.value])
const kind=computed(()=>unit.value&&scene.value.packs[scene.value.pack].types[unit.value.kind])
function connect(){
 const ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/api/live')
 ws.onmessage=e=>{
  const incoming=JSON.parse(e.data)
  const current=world.value
  if(!online.value||!current||incoming.revision>current.revision||
     (incoming.revision===current.revision&&incoming.tick>=current.tick)){
   world.value=incoming
  }
  online.value=true
 }
 ws.onclose=()=>{online.value=false;setTimeout(connect,1500)}
}
connect()
const token=ref(''),history=ref<any>(),error=ref(''),seed=ref(42)
const draft=ref(''),base=ref(0)
function load(){
 draft.value=JSON.stringify(scene.value,null,2)
 base.value=world.value.revision
}
watch(()=>world.value?.revision,()=>{if(!base.value)load()})
async function request(action='',params={}){
 error.value=''
 notice.value=''
 try{
 const headers={'Authorization':'Bearer '+token.value,'Content-Type':'application/json'}
 if(action==='routes'){
 const result=await fetch('/api/admin/routes',{headers})
 if(!result.ok)throw Error('Routen nicht verfügbar')
 routes.value=await result.json()
 return
 }
 if(action==='draft'){
 const result=await fetch('/api/admin/rules',{method:'POST',headers,body:JSON.stringify(params)})
 if(!result.ok)throw Error('Version abgelehnt. Name und Werte prüfen.')
 notice.value='Version #'+(await result.json()).id+' gespeichert'
 }else if(action){
 const revision=action==='edit'?base.value:world.value.revision
 const result=await fetch('/api/admin',{method:'POST',headers,body:JSON.stringify({action,revision,...params})})
 const data=await result.json()
 if(!result.ok)throw Error(Array.isArray(data.detail)?data.detail.map((d:any)=>d.loc.join('.')+' '+d.msg).join(' · '):data.detail)
 world.value=data
 routes.value=null
 if(["training","reset","restore","new"].includes(action))mapTarget.value=null
 if(action==='weapons')notice.value='Gefechtswerte übernommen'
 configuring.value=false
 load()
 }
 const result=await fetch('/api/admin',{headers})
 if(!result.ok)throw Error('Zugang verweigert')
 history.value=await result.json()
 }catch(e){error.value=String(e)}
}
function edit(){
 try{request('edit',{scene:JSON.parse(draft.value)})}catch(e){error.value=String(e)}
}
</script>
<template>
<header><strong><b>◈</b> Conquer the Map</strong><small>{{admin?'ADMIN · ':''}}{{world?.battle?'GEFECHT / 01':'SANDBOX / 00'}}</small><span :class="{active:online}">{{online?'● Online':'○ Verbinden …'}}</span></header>
<main v-if="world" :class="{admin}">
<aside v-if="admin">
<h2>Entwicklung</h2>
<form v-if="!history" @submit.prevent="request()"><input v-model="token" type="password" placeholder="Admin-Token"><button>Anmelden</button></form>
<template v-else>
<p>{{({developer:'Entwicklung',editor:'Redaktion',reader:'Lesen'} as Record<string,string>)[history.role]}}</p>
<button @click="history=null;token='';rulesOpen=false;notice='';error=''">Abmelden</button>
<template v-if="developer">
<h3>Szenario</h3>
<button @click="request('training',{seed})">Freies Gefecht</button>
<button @click="request('training',{seed,scripted:true})">Skriptgefecht</button>
<button @click="request('training',{seed,river:true})">Flussgefecht</button>
<button @click="request('training',{seed,economy:true})">Wirtschaftsgefecht</button>
<label>Skinset
<select aria-label="Skinset" :value="world.skin" @change="request('skin',{skin:($event.target as HTMLSelectElement).value})">
<option value="modern-military">Taktische Symbole</option>
<option value="modern-military-3d">3D-Figuren</option>
<option value="contrast">Kontrastkarte</option>
</select></label>
<h3>Spielzeit</h3>
<button class="primary" @click="request(world.status==='running'?'pause':'start')">{{world.status==='running'?'Pause':'Start'}}</button>
<button @click="request('step')">+1 Tick</button>
<button v-for="s in [1,2,4]" :key="s" :class="{active:s===world.speed}" @click="request('speed',{speed:s})">{{s}}×</button>
<h3>Lauf · Seed {{world.seed}}</h3>
<input type="number" v-model="seed" min="0"><button @click="request('new',{seed})">Sandbox neu</button>
<button @click="request('reset')">Zurücksetzen</button><button @click="request('end')">Beenden</button>
<h3>Snapshots</h3>
<button @click="request('snapshot')">Speichern</button>
<div v-for="[id,tick] in history.snapshots" :key="id">#{{id}} · Tick {{tick}} <button @click="request('restore',{snapshot:id})">Laden</button></div>
</template>
<template v-if="world.battle">
<button @click="request('routes')">Routen prüfen</button>
<p v-if="routes">Tick {{routes.tick}} · {{routes.units[selected]?.reason|| (routes.units[selected]?.next?'Nächster Abschnitt auf der Karte':'Kein Marschschritt für diese Einheit')}}</p>
</template>
<p v-if="routes?.units[selected]?.shot">{{routes.units[selected].shot}}</p>
<h3>Protokoll</h3><div v-for="([a,t,actor],i) in history.events" :key="i">{{t}} · {{a}} · {{actor}}</div>
</template>
<span role="status">{{notice}}</span><p role="alert">{{error}}</p>
</aside>
<section>
<div class="bar"><strong>Sektor 01</strong><span>{{({paused:'Pause',running:'Aktiv',ended:'Beendet'} as Record<string,string>)[world.status]}} · {{world.speed}}×</span><code>Tick {{world.tick}}</code></div>
<div v-if="!admin&&world.battle" class="view-side"><label>Ansicht
<select v-model="party"><option value="blue">Blau</option><option value="red">Rot</option></select>
</label></div>
<Field :flipped="!admin&&party==='red'" :skin="world.skin" :events="world.battle?.events" :run="world.battle?.event_generation" :route="admin&&history?routes?.units[selected]:null" @target="world.battle&&(mapTarget={id:$event})" :points="points" :drawing="drawing" @point="points.length<12&&points.push($event)" :scene="scene" :selected="selected" @select="selected=$event"/>
<footer v-if="unit"><div><small>{{unit.side==='blue'?'BLAU':'ROT'}} / {{selected}}</small><h2>{{kind.name}}</h2></div><code>{{unit.hp}} / {{kind.hp}} HP<br>{{unit.x}} · {{unit.y}}</code></footer>
<footer v-else>Objekt auf der Karte auswählen</footer>
<Battle v-model:side="party" :map-target="mapTarget" v-model:points="points" v-model:drawing="drawing" v-if="world.battle&&(!admin||!history)" :world="world" admin-token="" :desktop="false"/>
</section>
<aside v-if="admin&&history&&world.battle">
<button v-if="developer" @click="configuring=!configuring">{{configuring?'Zurück zu Befehlen':'Gefechtswerte'}}</button>
<Weapons v-if="configuring&&developer" :world="world" @save="request('weapons',$event)"/>
<Battle v-model:side="party" :map-target="mapTarget" v-else v-model:points="points" v-model:drawing="drawing" :world="world" :admin-token="developer?token:''" desktop/>
</aside>
<aside v-else-if="admin&&history">
<button v-if="developer" @click="rulesOpen=!rulesOpen">{{rulesOpen?'Zum Szenario':'Regelversionen'}}</button>
<Rules v-if="rulesOpen||!developer" :current="scene.rules" :active="world.rule_version" :paused="world.status==='paused'"
 :versions="history.versions" :role="history.role" @refresh="request()" @save="request('draft',$event)" @activate="request('activate',{version:$event})"/>
<template v-else>
<h2>Szenario</h2>
<p>Zum Bearbeiten pausieren. Andere Aktionen laden den Entwurf neu.</p>
<button @click="raw=!raw;load()">{{raw?'Formular':'JSON'}}</button><button @click="load">Neu laden</button>
<template v-if="raw">
<textarea v-model="draft" spellcheck="false" aria-label="Szenario"></textarea>
<button @click="edit">Übernehmen</button>
</template>
<Suspense v-else><Editor v-model:draft="draft" :selected="selected" @save="edit"/></Suspense>
</template>
</aside>
</main>
</template>
