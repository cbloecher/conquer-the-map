<script setup lang="ts">
import {ref,computed,watch} from 'vue'
import Field from './Map.vue'
const admin=location.pathname.startsWith('/admin')
const world=ref<any>(),online=ref(false),selected=ref('hq_blue')
const scene=computed(()=>world.value?.scene)
const unit=computed(()=>scene.value?.objects[selected.value])
const kind=computed(()=>unit.value&&scene.value.packs[scene.value.pack].types[unit.value.kind])
function connect(){
 const ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/api/live')
 ws.onmessage=e=>{online.value=true;world.value=JSON.parse(e.data)}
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
 try{
 const headers={'Authorization':'Bearer '+token.value,'Content-Type':'application/json'}
 if(action){
 const revision=action==='edit'?base.value:world.value.revision
 const result=await fetch('/api/admin',{method:'POST',headers,body:JSON.stringify({action,revision,...params})})
 const data=await result.json()
 if(!result.ok)throw Error(Array.isArray(data.detail)?data.detail.map((d:any)=>d.loc.join('.')+' '+d.msg).join(' · '):data.detail)
 world.value=data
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
function copy(group:string){
 try{
 const data=JSON.parse(draft.value)
 const items=group==='objects'||group==='packs'?data[group]:data.packs[data.pack][group]
 const source=prompt('Vorlage: '+Object.keys(items).join(', '),group==='objects'?selected.value:Object.keys(items)[0])
 if(!source||!Object.hasOwn(items,source))return
 const id=prompt('Neue ID (Kleinbuchstaben)')
 if(!id||id in items)return
 items[id]=items[source]
 draft.value=JSON.stringify(data,null,2)
 }catch(e){error.value=String(e)}
}
</script>
<template>
<header><strong><b>◈</b> Conquer the Map</strong><small>{{admin?'ADMIN · ':''}}SANDBOX / 00</small><span :class="{active:online}">{{online?'● Online':'○ Verbinden …'}}</span></header>
<main v-if="world" :class="{admin}">
<aside v-if="admin">
<h2>Entwicklung</h2>
<form v-if="!history" @submit.prevent="request()"><input v-model="token" type="password" placeholder="Admin-Token"><button>Anmelden</button></form>
<template v-else>
<h3>Spielzeit</h3>
<button class="primary" @click="request(world.status==='running'?'pause':'start')">{{world.status==='running'?'Pause':'Start'}}</button>
<button @click="request('step')">+1 Tick</button>
<button v-for="s in [1,2,4]" :key="s" :class="{active:s===world.speed}" @click="request('speed',{speed:s})">{{s}}×</button>
<h3>Lauf · Seed {{world.seed}}</h3>
<input type="number" v-model="seed" min="0"><button @click="request('new',{seed})">Neu</button>
<button @click="request('reset')">Zurücksetzen</button><button @click="request('end')">Beenden</button>
<h3>Snapshots</h3>
<button @click="request('snapshot')">Speichern</button>
<div v-for="[id,tick] in history.snapshots" :key="id">#{{id}} · Tick {{tick}} <button @click="request('restore',{snapshot:id})">Laden</button></div>
<h3>Protokoll</h3><div v-for="([a,t],i) in history.events" :key="i">{{t}} · {{a}}</div>
</template>
<p role="alert">{{error}}</p>
</aside>
<section>
<div class="bar"><strong>Sektor 01</strong><span>{{({paused:'Pause',running:'Aktiv',ended:'Beendet'} as Record<string,string>)[world.status]}} · {{world.speed}}×</span><code>Tick {{world.tick}}</code></div>
<Field :scene="scene" :selected="selected" @select="selected=$event"/>
<footer v-if="unit"><div><small>{{unit.side==='blue'?'BLAU':'ROT'}} / {{selected}}</small><h2>{{kind.name}}</h2></div><code>{{unit.hp}} / {{kind.hp}} HP<br>{{unit.x}} · {{unit.y}}</code></footer>
<footer v-else>Objekt auf der Karte auswählen</footer>
</section>
<aside v-if="admin&&history">
<h2>Szenario · JSON</h2>
<p>In Pause bearbeiten. Zum Löschen Eintrag entfernen. Andere Aktionen laden den Entwurf neu.</p>
<template v-for="(label,key) in {packs:'Paket',factions:'Fraktion',types:'Typ',objects:'Objekt'}" :key="key"><button @click="copy(key)">+ {{label}}</button></template>
<textarea v-model="draft" spellcheck="false" aria-label="Szenario"></textarea>
<button class="primary" @click="edit">Übernehmen</button><button @click="load">Neu laden</button>
</aside>
</main>
</template>
