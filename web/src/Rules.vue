<script setup lang="ts">
import {computed,ref} from 'vue'
type Rules={patrol_interval:number,patrol_step:number}
type Version={id:number,name:string,rules:Rules,author:string}
const props=defineProps<{versions:Version[],role:string,current:Rules,active:number|null,paused:boolean}>()
defineEmits(['save','activate','refresh'])
const name=ref('')
const draft=ref({...props.current})
const choice=ref<number|null>(null)
const options=computed(()=>[...props.versions,{id:0,name:'Standard',rules:{patrol_interval:10,patrol_step:6},author:'system'}])
const selected=computed(()=>options.value.find(v=>v.id===choice.value))
function copy(){
 if(!selected.value)return
 draft.value={...selected.value.rules}
 name.value=selected.value.name.slice(0,42)+' – Kopie'
}
</script>
<template>
<div class="rules">
<h2>Patrouillenregeln</h2>
<p>Aktiv · {{active===null?'Szenario':'#'+active}} · alle {{current.patrol_interval}} Ticks um {{current.patrol_step}} Einheiten</p>
<button @click="$emit('refresh')">Liste aktualisieren</button>
<label>Version vergleichen
<select v-model="choice">
<option :value="null">Auswählen</option>
<option v-for="v in options" :key="v.id" :value="v.id">#{{v.id}} · {{v.name}}</option>
</select></label>
<template v-if="selected">
<p>Intervall {{current.patrol_interval}} → {{selected.rules.patrol_interval}} Ticks<br>
Schrittweite {{current.patrol_step}} → {{selected.rules.patrol_step}}</p>
<button v-if="role==='developer'" :disabled="!paused||active===choice" @click="$emit('activate',choice)">In Pause aktivieren</button>
<button v-if="role!=='reader'" @click="copy">Als Vorlage</button>
</template>
<form v-if="role!=='reader'" @submit.prevent="$emit('save',{name,rules:draft})">
<h3>Neue Version</h3>
<label>Name<input required maxlength="50" v-model.trim="name"></label>
<label>Intervall in Ticks<input required type="number" min="1" max="600" v-model.number="draft.patrol_interval"></label>
<label>Schrittweite<input required type="number" min="1" max="30" v-model.number="draft.patrol_step"></label>
<button class="primary">Version speichern</button>
</form>
</div>
</template>
<style scoped>
label{display:block;margin:10px 0}
input,select{display:block;width:96%;padding:10px;border:1px solid #415650;background:#1d302d;color:inherit;border-radius:6px}
button:disabled{opacity:.5;cursor:default}
</style>
