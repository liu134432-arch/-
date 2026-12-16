import { chromium } from 'playwright-core'
import { readFileSync,writeFileSync,existsSync } from 'node:fs'
import { resolve,dirname,join } from 'node:path'
import { fileURLToPath,pathToFileURL } from 'node:url'
const here=dirname(fileURLToPath(import.meta.url))
const executablePath=[process.env.PLAYWRIGHT_CHROME,'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p=>p&&existsSync(p))
const browser=await chromium.launch({executablePath,headless:true,args:['--disable-background-networking','--disable-component-update','--use-angle=swiftshader']})
const data=path=>'data:image/png;base64,'+readFileSync(path).toString('base64')
const save=(path,url)=>writeFileSync(path,Buffer.from(url.split(',')[1],'base64'),{flag:'wx'})
try{
 const page=await browser.newPage({viewport:{width:1240,height:900}})
 await page.route(/^https?:/,r=>r.abort())
 page.on('pageerror',e=>console.error(e.message))
 if(process.argv[2]==='demo'){
  const out=resolve(process.argv[3])
  await page.goto(pathToFileURL(resolve(here,'../../转场预览.html')).href+'?export')
  const list=await page.evaluate(()=>DATA.items.map(({id,ms})=>({id,ms})))
  await page.evaluate(()=>frame(0,.48))
  await page.screenshot({path:join(out,'gallery.png')})
  let seq=0
  for(const [i,s] of list.entries()){
   const frames=Math.round(s.ms*30/1000)
   const hold=Math.floor((54-frames)/2)
   for(let j=0;j<=frames;j++){
    const url=await page.evaluate(({i,t})=>{
     frame(i,t,i%2===1)
     const can=document.createElement('canvas');can.width=540;can.height=960
     const ctx=can.getContext('2d'),item=DATA.items[i]
     ctx.drawImage(screen,0,0);ctx.fillStyle='#0b1926';ctx.fillRect(0,796,540,164)
     ctx.fillStyle='#ff935e';ctx.fillRect(0,796,540*t,4)
     ctx.font='bold 32px "Microsoft YaHei"';ctx.fillStyle='white';ctx.fillText(item.id+'   '+item.name,36,857)
     ctx.font='20px "Microsoft YaHei"';ctx.fillStyle='#bacbd6';ctx.fillText(item.category+'    /    '+item.ms+' ms',36,903)
     return can.toDataURL('image/png')
    },{i,t:j/frames})
    const copies=j===0?hold:j===frames?54-hold-frames+1:1
    for(let k=0;k<copies;k++)save(join(out,String(seq++).padStart(4,'0')+'.png'),url)
   }
   console.log(s.id,seq)
  }
 }else{
  const jobs=JSON.parse(readFileSync(process.argv[2],'utf8'))
  await page.addScriptTag({content:readFileSync(join(here,'engine.js'),'utf8')})
  await page.evaluate(()=>{window.surface=document.createElement('canvas');window.paint=makeRenderer(surface)})
  for(const job of jobs){
   for(let i=0;i<job.count;i++){
    const name=String(i).padStart(4,'0')+'.png'
    const url=await page.evaluate(async ({a,b,item,t})=>{
     const images=await Promise.all([a,b].map(async src=>{let im=new Image();im.src=src;await im.decode();return im}))
     if(surface.width!==images[0].width||surface.height!==images[0].height){
      surface.width=images[0].width;surface.height=images[0].height
     }
     paint(item,t,...images)
     return surface.toDataURL('image/png')
    },{a:data(join(job.dir,'a'+name)),b:data(join(job.dir,'b'+name)),item:job.item,t:(i+1)/(job.count+1)})
    save(join(job.dir,'fx'+name),url)
   }
  }
 }
}finally{await browser.close()}
