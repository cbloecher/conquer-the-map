import {createApp} from 'vue'
import App from './App.vue'
async function mount(){
 const app=createApp(App)
 if(location.pathname.startsWith('/admin')){
  const {createVuetify}=await import('vuetify')
  await import('vuetify/styles')
  app.use(createVuetify({theme:{defaultTheme:'dark'},defaults:{
   VTextField:{density:'compact',variant:'outlined'},
   VSelect:{density:'compact',variant:'outlined'}
  }}))
 }
 await import('./style.css')
 app.mount('#app')
}
mount()
