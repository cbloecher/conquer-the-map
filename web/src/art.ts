export type Artwork = Record<string,{src:string,label:string}>
export const root = '/art/modern-military/'
export const artwork:Promise<Artwork> = fetch(root+'manifest.json').then(async response=>{
 if(!response.ok) throw Error('Symbolverzeichnis fehlt')
 return response.json()
})
