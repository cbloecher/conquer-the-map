import {defineConfig} from 'vite'
import vue from '@vitejs/plugin-vue'
export default defineConfig({plugins:[vue()],optimizeDeps:{include:['pixi.js','vuetify','vuetify/components']},server:{proxy:{'/api':{target:process.env.API_URL||'http://127.0.0.1:8000',ws:true}}}})
