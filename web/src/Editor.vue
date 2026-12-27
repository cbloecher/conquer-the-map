<script setup lang="ts">
import {computed,ref,watch} from 'vue'
import {VTextField,VSelect,VCheckbox,VBtn} from 'vuetify/components'
import {artwork,root} from './art'
const props=defineProps<{draft:string,selected:string}>()
const emit=defineEmits(['update:draft','save'])
const icons=await artwork('modern-military')
const symbols=Object.entries(icons).filter(([,v])=>!v.src.startsWith('terrain/')).map(([value,v])=>({value,title:v.label}))
const data=ref(JSON.parse(props.draft))
const pack=computed(()=>data.value.packs[data.value.pack])
const tab=ref('objects'),id=ref(props.selected),newId=ref('')
const sections:Record<string,string>={objects:'Objekte',types:'Typen',packs:'Pakete',factions:'Fraktionen'}
const group=computed(()=>data.value[tab.value]??pack.value[tab.value])
const item=computed(()=>group.value[id.value])
function pick(){id.value=Object.keys(group.value)[0]}
watch(tab,pick)
watch(()=>props.selected,key=>{if(tab.value==='objects')id.value=key})
watch(()=>props.draft,text=>{
 if(text!==JSON.stringify(data.value,null,2)){
  data.value=JSON.parse(text)
  if(!item.value)pick()
 }
})
watch(data,()=>emit('update:draft',JSON.stringify(data.value,null,2)),{deep:true})
const valid=computed(()=>/^[a-z][a-z0-9_-]{0,31}$/.test(newId.value)&&!(newId.value in group.value))
function duplicate(){
 if(!valid.value)return
 group.value[newId.value]=JSON.parse(JSON.stringify(item.value))
 id.value=newId.value
 newId.value=''
}
function remove(){
 delete group.value[id.value]
 pick()
}
</script>
<template>
<div class="editor">
<v-select label="Bereich" v-model="tab" :items="Object.entries(sections).map(([value,title])=>({value,title}))"/>
<v-select label="ID" v-model="id" :items="Object.keys(group)"/>
<template v-if="item!==undefined">
<template v-if="tab==='objects'">
<v-select label="Partei" :items="['blue','red']" v-model="item.side"/>
<v-select label="Typ" :items="Object.keys(pack.types)" v-model="item.kind"/>
<v-text-field v-for="k in ['x','y','hp']" :key="k" :label="k.toUpperCase()" type="number" v-model.number="item[k]"/>
</template>
<v-text-field v-else-if="tab==='factions'" label="Fraktion" v-model="group[id]"/>
<template v-else>
<v-text-field label="Name" v-model="item.name"/>
<template v-if="tab==='types'">
<img width="44" :src="root('modern-military')+icons[item.symbol].src" :alt="item.symbol">
<v-select label="Symbol" :items="symbols" v-model="item.symbol"/>
<v-text-field label="Max. HP" type="number" v-model.number="item.hp"/>
<v-checkbox label="Gebäude" v-model="item.building"/>
</template>
</template>
<v-text-field label="Neue ID für Kopie" v-model="newId"/>
<v-btn :disabled="!valid" @click="duplicate">Kopieren</v-btn>
<v-btn :disabled="Object.keys(group).length<2||id===data.pack&&tab==='packs'||id===data.faction&&tab==='factions'" @click="remove">Löschen</v-btn>
</template>
<v-btn block color="#c4ed82" @click="emit('save')">Übernehmen</v-btn>
</div>
</template>
