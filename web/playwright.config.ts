import {defineConfig} from '@playwright/test'
export default defineConfig({
 timeout:180000,expect:{timeout:45000},use:{baseURL:'http://127.0.0.1:5182'},
 webServer:[
 {timeout:180000,command:'cd ../backend && .venv/bin/uvicorn app.main:app --port 8012',env:{CTM_ADMIN_TOKEN:'test-only',DATABASE_URL:':memory:'},url:'http://127.0.0.1:8012/health'},
 {timeout:180000,command:'npm run dev -- --host 127.0.0.1 --port 5182 --strictPort',env:{API_URL:'http://127.0.0.1:8012'},url:'http://127.0.0.1:5182'}
 ]})
