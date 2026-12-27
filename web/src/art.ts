// Einträge mit cell sind Streifen aus acht Ansichten, siehe public/art/modern-military-3d/README.md.
export type Series={src:string,team:string,views:number,frames:number,length?:number}
export type Art={src:string,label:string,team?:string,cell?:number,size?:number,radius?:number,turn?:boolean,
 move?:Series,turret?:Series,trail?:{kind:'track'|'wheel',half:number,rear:number}}
export type Artwork=Record<string,Art>
export const root=(skin:string)=>skin==='modern-military-3d'?'/art/modern-military-3d/':'/art/modern-military/'
const manifests:Record<string,Promise<Artwork>>={}
export function artwork(skin:string){
 const path=root(skin)
 return manifests[path]??=fetch(path+'manifest.json').then(response=>{
  if(!response.ok)throw Error('Symbolverzeichnis fehlt')
  return response.json()
 }).catch(error=>{
  delete manifests[path]
  throw error
 })
}
