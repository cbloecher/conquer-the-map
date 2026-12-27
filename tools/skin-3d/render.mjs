// Rendert alle Motive nach web/public/art/modern-military-3d. Browser: Playwright-Chromium oder CHROME_PATH.
import {chromium} from '@playwright/test'
import {createServer} from 'node:http'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import {dirname,join,normalize} from 'node:path'
import {fileURLToPath} from 'node:url'
const here=dirname(fileURLToPath(import.meta.url)),out=join(here,'../../web/public/art/modern-military-3d')
const SCALE=11 // Karteneinheiten je Modelleinheit
// Pfad, Bezeichnung, Zellbreite in Modelleinheiten, Pixel je Zelle, Zusatzangaben
const items={
 infantry:['units/infantry','Infanterie',10.4,224,{turn:true}],
 tank:['units/tank','Panzer',11,192,{turn:true}],
 hq:['buildings/hq','Hauptquartier',12.5,256,{scale:1.3}],
 tower:['buildings/tower','Geschützturm',10.4,192,{turn:true}],
 supply:['units/supply','Versorger',9.4,192,{turn:true}],
 hill:['terrain/hill','Hill',11.5,256,{radius:4.2}],
 source:['terrain/source','Rohstoffquelle',7.4,160,{radius:1.7}],
 rock:['terrain/rock','Fels',7.8,192,{radius:2.3}],
 'anti-tank':['units/anti-tank','Panzerabwehr',11.4,192,{turn:true}],
 artillery:['units/artillery','Artillerie',12.4,192,{turn:true}],
 collector:['units/collector','Sammler',8.8,192,{turn:true}],
 worker:['units/worker','Werker',10,192,{turn:true}],
 station:['buildings/station','Versorgungsstation',10.5,224,{}],
 wreck:['terrain/wreck','Wrack',8.8,192,{turn:true}],
 construction:['terrain/construction','Baustelle',12.6,224,{}],
}
// Zusätzliche Bildfolgen: frames Zeilen je Zyklus, length ist die Strecke eines Zyklus in Karteneinheiten.
const walk=length=>({move:{views:8,frames:8,length,poses:Array.from({length:8},(_,i)=>({walk:i/8}))}})
const series={
 infantry:walk(30),'anti-tank':walk(33),worker:walk(40),
 tank:{move:{views:8,frames:4,length:5.2,poses:[0,1,2,3].map(i=>({track:i/4,part:'hull'}))},turret:{views:16,frames:1,poses:[{part:'turret'}]}},
}
// Staub und Spuren: halbe Spurweite und Abstand zum Heck in Karteneinheiten.
const trails={tank:{kind:'track',half:13,rear:25},supply:{kind:'wheel',half:9,rear:24},collector:{kind:'wheel',half:10,rear:20},artillery:{kind:'wheel',half:11,rear:24}}
const server=createServer(async(q,r)=>{try{const p=normalize(decodeURIComponent(new URL(q.url,'http://x').pathname)),d=await readFile(join(here,p));r.setHeader('Content-Type',p.endsWith('.html')?'text/html':'text/javascript');r.end(d)}catch{r.statusCode=404;r.end()}})
await new Promise(d=>server.listen(0,'127.0.0.1',d))
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader',...(process.env.CI_NO_SANDBOX?['--no-sandbox']:[])]})
const page=await browser.newPage();page.on('pageerror',e=>{throw e})
await page.goto(`http://127.0.0.1:${server.address().port}/render.html`);await page.waitForFunction(()=>window.ready)
const manifest={}
for(const [key,[path,label,span,px,{scale=1,radius,turn}]] of Object.entries(items)){
 const s=await page.evaluate(a=>window.sheet(...a),[key,px,span])
 await mkdir(dirname(join(out,path)),{recursive:true})
 for(const [k,suffix] of [['base',''],['team','-team']])if(s[k])await writeFile(join(out,path+suffix+'.webp'),Buffer.from(s[k].split(',')[1],'base64'))
 const extra={}
 for(const [name,{poses,...info}] of Object.entries(series[key]??{})){
  const f=await page.evaluate(a=>window.series(...a),[key,px,span,info.views,poses]),file=path+'-'+name
  await writeFile(join(out,file+'.webp'),Buffer.from(f.base.split(',')[1],'base64'))
  await writeFile(join(out,file+'-team.webp'),Buffer.from(f.team.split(',')[1],'base64'))
  extra[name]={src:file+'.webp',team:file+'-team.webp',...info}
 }
 if(trails[key])extra.trail=trails[key]
 manifest[key]={src:path+'.webp',...(s.team&&{team:path+'-team.webp'}),label,cell:px,size:Math.round(span*SCALE*scale),...(turn&&{turn}),...(radius&&{radius:Math.round(radius*SCALE)}),...extra}
}
await writeFile(join(out,'manifest.json'),'{\n'+Object.entries(manifest).map(([k,v])=>`  ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')+'\n}\n')
await browser.close();server.close()
