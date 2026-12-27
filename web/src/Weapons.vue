<script setup lang="ts">
import {computed,ref} from 'vue'
type Weapon={
 speed:number,reach:number,minimum:number,cooldown:number,accuracy:number,spread:number,radius:number,
 moving_fire:boolean,indirect:boolean,damage:Record<string,number>
}
const props=defineProps<{world:any}>()
defineEmits(['save'])
const fields=[
 ['speed','Tempo je Tick',1,12],
 ['reach','Reichweite',1,1000],
 ['minimum','Mindestreichweite',0,999],
 ['cooldown','Schussintervall in Ticks',1,600],
 ['accuracy','Trefferchance (%)',0,100],
 ['radius','Kollisionsradius',8,24],
 ['spread','Schadensstreuung (± %)',0,100],
] as const
const types=computed(()=>props.world.scene.packs[props.world.scene.pack].types)
const weapons=ref<Record<string,Weapon>>(JSON.parse(JSON.stringify(props.world.battle.weapons)))
const selected=ref(Object.keys(weapons.value)[0])
const weapon=computed(()=>weapons.value[selected.value])
const revision=ref(props.world.revision)
function reload(){
 weapons.value=JSON.parse(JSON.stringify(props.world.battle.weapons))
 revision.value=props.world.revision
}
</script>
<template>
<form @submit.prevent="$emit('save',{revision,weapons})">
<h3>Gefechtswerte · beide Parteien</h3>
<label>Angreifer<select v-model="selected">
<option v-for="(_,id) in weapons" :key="id" :value="id">{{types[id].name}}</option>
</select></label>
<label v-for="[key,title,min,max] in fields" :key="key">{{title}}
<input type="number" required :min="min" :max="max" v-model.number="weapon[key]"></label>
<label>Feuer in Bewegung<input type="checkbox" v-model="weapon.moving_fire"></label>
<label>Indirektes Feuer<input type="checkbox" v-model="weapon.indirect"></label>
<h3>Schaden je Zieltyp</h3>
<label v-for="(_,target) in weapon.damage" :key="target">{{types[target].name}}
<input required type="number" min="0" max="100000" v-model.number="weapon.damage[target]" :aria-label="'Schaden gegen '+types[target].name"></label>
<p v-if="world.status!=='paused'">Zum Bearbeiten zuerst pausieren.</p>
<p v-else-if="revision!==world.revision">Stand geändert. Werte neu laden.</p>
<p v-else-if="weapon.minimum>weapon.reach">Mindestreichweite zu groß.</p>
<button type="submit" class="primary" :disabled="revision!==world.revision||world.status!=='paused'||weapon.minimum>weapon.reach">Alle Werte anwenden</button>
<button type="button" @click="reload">Neu laden</button>
</form>
</template>
<style scoped>
label{display:flex;align-items:center;justify-content:space-between;margin:5px 0}
select{background:#213632;color:white;padding:8px;border-radius:6px}
button:disabled{opacity:.5}
input[type=checkbox]{width:20px;height:20px}
</style>
