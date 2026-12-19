// Local-only UI and font role smoke tests using synthetic graphics in cache.
const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('assert'),{execFileSync}=require('child_process')
const root=path.resolve(__dirname,'../..'),dir=fs.mkdtempSync(path.join(root,'cache/check-assets-'))
async function main(){
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-component-update']})
 try{
 const p=await b.newPage()
 await p.route(/^https?:/,r=>r.abort())
 p.setDefaultTimeout(7000)
 await p.goto(pathToFileURL(path.join(root,'音效库/试听.html')).href)
 for(const [src,q] of [['音效合集','Whoosh 23'],['百万剪辑狮的音效库','打字单个'],['百万剪辑狮的音效库','alarm.caf']]){
  await p.selectOption('#src',src);await p.fill('#q',q)
  await p.locator('.play').first().click()
  await p.waitForFunction(()=>document.querySelector('#player').currentTime>0)
  console.log(src,q,await p.locator('#now').textContent())
  await p.evaluate(()=>{const el=document.querySelector('#player');el.pause();el.currentTime=0})
 }
 await p.goto(pathToFileURL(path.join(root,'cache/字体预览.html')).href)
 await p.fill('#q','庞门');await p.waitForFunction(()=>document.querySelector('aside')?.style.fontFamily)
 assert((await p.locator('strong').first().textContent()).includes('庞门'))
 const jpg=await p.evaluate(()=>{let c=document.createElement('canvas');c.width=1080;c.height=1920;let g=c.getContext('2d');g.fillStyle='#dedbd1';g.fillRect(0,0,1080,960);g.fillStyle='#383838';g.fillRect(0,960,1080,960);return c.toDataURL('image/jpeg').split(',')[1]})
 for(let n=0;n<3;n++)fs.writeFileSync(path.join(dir,'source'+n+'.jpg'),Buffer.from(jpg,'base64'))
 }finally{await b.close()}
 fs.writeFileSync(path.join(dir,'frame.html'),'<!doctype html><meta charset="utf-8">')
 const timing={previewTimes:[1,1.5,2],heads:[[0,3,'字体测试','护栏工厂','护栏']],lines:[[0,3,'楼梯*扶手*高度',0.5]],fontChoices:{A:{title:'font-f1b19908afdb0bf4',accent:'font-61996afd2b52e92e'},B:{title:'font-6d1604e62b6e8d1d',body:'font-4aa596a49b15cc45'},C:{title:'font-ec8523db8f8373eb',body:'font-97e5eff6dd208ccb'}}}
 for(const family of ['serif','sans']){
  fs.writeFileSync(path.join(dir,'timing.json'),JSON.stringify({...timing,family}))
  execFileSync(process.execPath,[path.join(__dirname,'render.cjs'),dir,'proof'],{stdio:'inherit'})
  fs.renameSync(path.join(dir,'styles0.jpg'),path.join(dir,family+'.jpg'))
 }
 console.log('PASS catalog',dir)
}
main().catch(e=>{console.error(e);process.exitCode=1})
