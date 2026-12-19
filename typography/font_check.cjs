// Exercise the same FontFace API and offline renderer used for subtitle previews.
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{chromium}=require('playwright-core')
const root=path.resolve(__dirname,'../..'),file=name=>path.join(root,'cache',name)
async function main(){
 const db=JSON.parse(fs.readFileSync(file('font-index.json'),'utf8')), results={}
 const keys=Object.keys(db).filter(k=>!db[k].restricted)
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-component-update']})
 try{
 for(let i=0;i<keys.length;i+=8){
  const page=await browser.newPage()
  await page.route(/^https?:/,r=>r.abort())
  await page.goto(pathToFileURL(path.join(root,'animation/sound/listen.html')).href)
  for(const k of keys.slice(i,i+8)){
   if(!/^cache\/font-files\/[a-f0-9]{64}\.[ot]tf$/.test(db[k].file))throw Error(k)
   results[k]=await page.evaluate(async ([key,url])=>{
    try{
     const f=await new FontFace(key,'url("'+url+'")').load()
     document.fonts.add(f)
     const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
     ctx.font='40px '+key
     ctx.fillText('护栏工厂 123',0,60)
     if(!ctx.getImageData(0,0,300,100).data.some(x=>x))throw Error('empty')
     document.fonts.delete(f)
     return true
    }catch(e){return String(e)}
   },[k,pathToFileURL(path.join(root,db[k].file)).href])
  }
  await page.close()
 }
 }finally{await browser.close()}
 fs.writeFileSync(file('font-browser.json'),JSON.stringify(results,null,2))
 console.log('Checked',keys.length,'Failed',keys.filter(k=>results[k]!==true).map(k=>[k,db[k].name,results[k]]))
}
main().catch(e=>{console.error(e);process.exitCode=1})
