<script setup lang="ts">
import {defineAsyncComponent,ref,computed,watch} from 'vue'
import Rules from './Rules.vue'
import Weapons from './Weapons.vue'
import Battle from './Battle.vue'
import Field from './Map.vue'
const Editor=defineAsyncComponent(()=>import('./Editor.vue'))
const raw=ref(false)
const configuring=ref(false)
const adminTab=ref('game')
const adminTabs=computed(()=>[
 ...(developer.value?[{id:'game',label:'Partie'},...(world.value?.battle?[{id:'commands',label:'Befehle'}]:[]),{id:'snapshots',label:'Snapshots'}]:[]),
 {id:'diagnostics',label:'Diagnose'}
])
const mapTarget=ref<{id:string}|null>(null)
const routes=ref<any>(null)
const points=ref<number[][]>([])
const drawing=ref(false)
const rulesOpen=ref(false)
const notice=ref('')
const developer=computed(()=>history.value?.role==='developer')
const admin=location.pathname.startsWith('/admin')
const lobbyPage=location.pathname==='/'
const gamePath=/^\/game\/(\d+)\/?$/.exec(location.pathname)
const gameId=gamePath?Number(gamePath[1]):null
const sessionKey=gameId===null?'ctm.partyToken':'ctm.game.'+gameId
const params=new URLSearchParams(location.search)
const party=ref(params.get('side')==='red'?'red':'blue')
const playerToken=ref('')
const playerName=ref('')
const lobby=ref<{game:string|null,game_id:number|null,seats:Record<string,string>}|null>(null)
async function refreshLobby(){
 try{
  const result=await fetch('/api/lobby')
  if(result.ok){
   const next=await result.json()
   lobby.value=next
   if(!joined.value&&next.seats[party.value]){
    const alternative=party.value==='blue'?'red':'blue'
    if(!next.seats[alternative])party.value=alternative
   }
  }
 }catch{ /* The next refresh retries after reconnect. */ }
}
async function claimSeat(){
 if(!lobby.value||joining.value)return
 joining.value=true
 partyError.value=''
 try{
  const result=await fetch('/api/lobby/join',{method:'POST',
   headers:{'Content-Type':'application/json'},
   body:JSON.stringify({name:playerName.value,side:party.value,start:!lobby.value.game})})
  const data=await result.json()
  if(!result.ok)throw Error(typeof data.detail==='string'?data.detail:'Name und Platz prüfen')
  sessionStorage.setItem('ctm.game.'+data.game_id,data.token)
  location.assign('/game/'+data.game_id)
 }catch(e){partyError.value=String(e)}
 finally{joining.value=false;void refreshLobby()}
}
const joined=ref(false)
const joinedName=ref('')
const partyError=ref('')
const joining=ref(false)
async function joinParty(){
 joining.value=true
 partyError.value=''
 try{
  const result=await fetch('/api/party',{headers:{Authorization:'Bearer '+playerToken.value.trim()}})
  if(!result.ok)throw Error('Partei-Token wurde abgelehnt')
  const identity=await result.json()
  party.value=identity.side
  joinedName.value=identity.name||''
  playerToken.value=playerToken.value.trim()
  sessionStorage.setItem(sessionKey,playerToken.value)
  selected.value='hq_'+party.value
  joined.value=true
 }catch(e){leaveParty();partyError.value=String(e)}
 finally{joining.value=false}
}
function leaveParty(){
 joined.value=false
 playerToken.value=''
 sessionStorage.removeItem(sessionKey)
}
const releasing=ref(false)
async function releaseParty(){
 if(releasing.value||!window.confirm('Platz freigeben? Ein anderer Spieler kann ihn danach übernehmen.'))return
 releasing.value=true
 partyError.value=''
 try{
  const result=await fetch('/api/lobby/leave',{method:'POST',
   headers:{Authorization:'Bearer '+playerToken.value}})
  if(!result.ok)throw Error('Platz konnte nicht freigegeben werden')
  leaveParty()
  location.assign('/')
 }catch(e){partyError.value=String(e)}
 finally{releasing.value=false}
}
const world=ref<any>(),online=ref(false),selected=ref(admin?'hq_blue':'hq_'+party.value)
watch(()=>world.value?.battle?.event_generation,(next,previous)=>{
 if(!admin&&joined.value&&previous!==undefined&&next!==previous)void joinParty()
})
watch(()=>world.value?.status,status=>{
 if(!admin&&status==='ended'){leaveParty();void refreshLobby()}
})
watch(()=>world.value?.battle!=null,()=>{points.value=[];drawing.value=false})
const gameMatches=computed(()=>gameId===null||world.value?.battle?.event_generation===gameId)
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
if(lobbyPage){
 void refreshLobby()
 setInterval(refreshLobby,2000)
}else{
 connect()
 if(!admin&&gameId!==null){
  playerToken.value=sessionStorage.getItem(sessionKey)||''
  if(playerToken.value)void joinParty()
 }
}
const token=ref(''),history=ref<any>(),error=ref(''),seed=ref(42)
watch(adminTabs,tabs=>{
 if(!tabs.some(tab=>tab.id===adminTab.value))adminTab.value=tabs[0].id
})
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
 if(action==='skin')notice.value='Skinset übernommen'
 if(action==='weapons')notice.value='Gefechtswerte übernommen'
 configuring.value=false
 load()
 }
 const result=await fetch('/api/admin',{headers})
 if(!result.ok)throw Error('Zugang verweigert')
 history.value=await result.json()
 }catch(e){error.value=String(e)}
}
const skinPending=ref(false)
async function changeSkin(event:Event){
 const select=event.currentTarget as HTMLSelectElement
 skinPending.value=true
 try{
  await request('skin',{skin:select.value})
 }finally{
  select.value=world.value.skin
  skinPending.value=false
 }
}
function edit(){
 try{request('edit',{scene:JSON.parse(draft.value)})}catch(e){error.value=String(e)}
}
</script>
<template>
<header>
 <strong><b>◈</b> Conquer the Map</strong>
 <small v-if="admin">Admin</small>
 <nav v-if="!admin&&!lobbyPage" class="title-actions" aria-label="Partie-Navigation">
  <a href="/" class="title-icon" aria-label="Zur Lobby" title="Zur Lobby">
   <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11 12 3l9 8M5 10v11h14V10M10 21v-7h4v7"/></svg>
  </a>
  <button v-if="joined" class="title-icon" type="button" aria-label="Platz freigeben" title="Platz freigeben"
   :disabled="releasing" @click="releaseParty">
   <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4H4v16h8m-2-8h11m-4-4 4 4-4 4"/></svg>
  </button>
 </nav>
</header>
<main v-if="lobbyPage" class="lobby-page">
<form class="lan-lobby" @submit.prevent="claimSeat">
 <h2>LAN-Lobby</h2>
 <span v-if="lobby">{{lobby.game==='running'?'Partie läuft':lobby.game==='paused'?'Partie pausiert':'Keine laufende Partie'}}</span>
 <a v-if="lobby?.game_id!=null" :href="'/game/'+lobby.game_id">Partie #{{lobby.game_id}} öffnen</a>
 <span v-if="lobby">Blau · {{lobby.seats.blue||'frei'}} · Rot · {{lobby.seats.red||'frei'}}</span>
 <input v-model.trim="playerName" placeholder="Dein Name" aria-label="Dein Name" maxlength="50" required>
 <label>Platz <select v-model="party"><option value="blue" :disabled="!!lobby?.seats.blue">Blau</option><option value="red" :disabled="!!lobby?.seats.red">Rot</option></select></label>
 <button :disabled="joining||!lobby||!!lobby.seats[party]">{{lobby?.game?'Beitreten':'Spiel starten'}}</button>
 <small v-if="partyError" role="alert">{{partyError}}</small>
</form>
</main>
<main v-else-if="world&&!gameMatches" class="lobby-page">
 <div class="lan-lobby"><h2>Diese Partie ist nicht mehr aktuell.</h2></div>
</main>
<main v-else-if="world" :class="{admin}">
<aside v-if="admin" class="admin-tools">
<h2>Entwicklung</h2>
<form v-if="!history" @submit.prevent="request()"><input v-model="token" type="password" placeholder="Admin-Token"><button>Anmelden</button></form>
<template v-else>
<p>{{({developer:'Entwicklung',editor:'Redaktion',reader:'Lesen'} as Record<string,string>)[history.role]}}</p>
<button @click="history=null;token='';rulesOpen=false;notice='';error=''">Abmelden</button>
<nav class="admin-tabs" aria-label="Admin-Bereiche">
<button v-for="tab in adminTabs" :key="tab.id" :aria-pressed="adminTab===tab.id" @click="adminTab=tab.id">{{tab.label}}</button>
</nav>
<div v-if="developer" v-show="adminTab==='game'" class="admin-panel">
<h3>Szenario</h3>
<button @click="request('training',{seed})">Freies Gefecht</button>
<button @click="request('training',{seed,scripted:true})">Skriptgefecht</button>
<button @click="request('training',{seed,river:true})">Flussgefecht</button>
<button @click="request('training',{seed,economy:true})">Wirtschaftsgefecht</button>
<h3>Spielzeit</h3>
<button class="primary" @click="request(world.status==='running'?'pause':'start')">{{world.status==='running'?'Pause':'Start'}}</button>
<button @click="request('step')">+1 Tick</button>
<button v-for="s in [1,2,4]" :key="s" :class="{active:s===world.speed}" @click="request('speed',{speed:s})">{{s}}×</button>
<h3>Lauf · Seed {{world.seed}}</h3>
<input type="number" v-model="seed" min="0"><button @click="request('new',{seed})">Sandbox neu</button>
<button @click="request('reset')">Zurücksetzen</button><button @click="request('end')">Beenden</button>
</div>
<div v-if="developer" v-show="adminTab==='snapshots'" class="admin-panel">
<h3>Speicherstände</h3>
<button @click="request('snapshot')">Speichern</button>
<div v-for="[id,tick] in history.snapshots" :key="id">#{{id}} · Tick {{tick}} <button @click="request('restore',{snapshot:id})">Laden</button></div>
</div>
<div v-if="developer&&world.battle" v-show="adminTab==='commands'" class="admin-panel">
<Battle v-model:side="party" :map-target="mapTarget" v-model:points="points" v-model:drawing="drawing" :world="world" :admin-token="token" desktop/>
</div>
<div v-show="adminTab==='diagnostics'" class="admin-panel">
<template v-if="world.battle">
<button @click="request('routes')">Routen prüfen</button>
<p v-if="routes">Tick {{routes.tick}} · {{routes.units[selected]?.reason|| (routes.units[selected]?.next?'Nächster Abschnitt auf der Karte':'Kein Marschschritt für diese Einheit')}}</p>
</template>
<p v-if="routes?.units[selected]?.shot">{{routes.units[selected].shot}}</p>
<h3>Protokoll</h3><div v-for="([a,t,actor],i) in history.events" :key="i">{{t}} · {{a}} · {{actor}}</div>
</div>
</template>
<span role="status">{{notice==='Skinset übernommen'?'':notice}}</span><p role="alert">{{error}}</p>
</aside>
<section>
<div class="bar map-header">
 <div class="map-title">
  <strong>Sektor 01</strong>
  <strong v-if="!admin&&joined" class="map-player" :data-party="party">
   {{joinedName||'Spieler'}} ({{party==='blue'?'Blau':'Rot'}})
  </strong>
 </div>
 <div class="map-meta">
  <span>{{({paused:'Pause',running:'Aktiv',ended:'Beendet'} as Record<string,string>)[world.status]}} · {{world.speed}}×</span>
  <code>Tick {{world.tick}}</code>
  <span :class="{active:online}">{{online?'● Online':'○ Verbinden …'}}</span>
 </div>
</div>
<div v-if="admin&&developer" class="view-side skin-picker">
<label>Karten-Skin
<select aria-label="Skinset" :value="world.skin" :disabled="skinPending" @change="changeSkin">
<option value="modern-military">Taktische Symbole</option>
<option value="modern-military-3d">3D-Figuren</option>
<option value="contrast">Kontrastkarte</option>
</select></label>
<span aria-live="polite">{{skinPending?'Wird übernommen …':notice}}</span>
</div>
<p v-if="!admin&&partyError" class="map-feedback" role="alert">{{partyError}}</p>
<Field :flipped="!admin&&party==='red'" :skin="world.skin" :events="world.battle?.events" :run="world.battle?.event_generation" :route="admin&&history?routes?.units[selected]:null" @target="world.battle&&(mapTarget={id:$event})" :points="points" :drawing="drawing" @point="points.length<12&&points.push($event)" :scene="scene" :selected="selected" @select="selected=$event"/>
<footer v-if="unit"><div><small>{{unit.side==='blue'?'BLAU':'ROT'}} / {{selected}}</small><h2>{{kind.name}}</h2></div><code>{{unit.hp}} / {{kind.hp}} HP<br>{{unit.x}} · {{unit.y}}</code></footer>
<footer v-else>Objekt auf der Karte auswählen</footer>
<Battle v-model:side="party" :map-target="mapTarget" v-model:points="points" v-model:drawing="drawing" v-if="world.battle&&(!admin||!history)" :world="world" admin-token="" :player-token="joined?playerToken:''" :desktop="false"/>
</section>
<aside v-if="admin&&history&&world.battle" class="admin-properties">
<h2>Eigenschaften</h2>
<dl v-if="unit" class="object-details">
 <dt>Objekt</dt><dd>{{kind.name}} · {{selected}}</dd>
 <dt>Partei</dt><dd>{{unit.side==='blue'?'Blau':'Rot'}}</dd>
 <dt>Trefferpunkte</dt><dd>{{unit.hp}} / {{kind.hp}}</dd>
 <dt>Position</dt><dd>{{unit.x}} / {{unit.y}}</dd>
</dl>
<p v-else>Ein Objekt auf der Karte auswählen.</p>
<button v-if="developer" @click="configuring=!configuring">{{configuring?'Zurück zu Befehlen':'Gefechtswerte'}}</button>
<Weapons v-if="configuring&&developer" :world="world" @save="request('weapons',$event)"/>

</aside>
<aside v-else-if="admin&&history" class="admin-properties">
<h2>Eigenschaften</h2>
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
