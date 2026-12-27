import {ref} from 'vue'

// Sendet Spielerbefehle. Bei veralteter Revision einmal mit dem aktuellen Stand wiederholen.
export function useCommands(world:()=>any,token:()=>string){
 const busy=ref(false)
 let revision=0,generation=-1
 async function send(path:'orders'|'global'|'production',side:string,payload:object):Promise<string|null>{
  busy.value=true
  try{
   const run=world().battle.event_generation,auth=token()
   if(run!==generation){generation=run;revision=0}
   const submit=(current:number)=>fetch('/api/'+path,{method:'POST',
    headers:{Authorization:'Bearer '+auth,'Content-Type':'application/json'},
    body:JSON.stringify({side,...payload,revision:current,generation:run})})
   let result=await submit(Math.max(world().revision,revision)),data=await result.json()
   if(result.status===409&&data.detail?.generation===run&&typeof data.detail?.revision==='number'){
    result=await submit(data.detail.revision)
    data=await result.json()
   }
   if(result.ok){
    if(world().battle?.event_generation===run)revision=data.revision
    return null
   }
   return typeof data.detail==='string'?data.detail:'Befehl nicht möglich. Bitte erneut versuchen.'
  }catch{return 'Keine Verbindung zum Server'}
  finally{busy.value=false}
 }
 return{busy,send}
}
