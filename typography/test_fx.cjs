const {chromium}=require('playwright-core'),assert=require('node:assert/strict'), path=require('path'),fs=require('fs')
const {pathToFileURL}=require('url')
async function main(){
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']})
 const p=await b.newPage()
 let errors=[]
 p.on('pageerror',err=>errors.push(err.message))
 try{
   await p.goto(pathToFileURL(path.resolve(process.argv[2])).href)
   assert.equal(await p.locator('#items button').count(),16)
   await p.locator('#play').click()
   await p.waitForFunction(()=>typeof src!=='undefined'&&src&&src.buffer)
   const result=await p.evaluate(async()=>{
     const hashes=new Set()
     for(let i=0;i<rows.length;i++){
       await play(i)
       if(!src||!src.buffer||!src.buffer.duration)throw Error('decode '+i)
       frame(.12);const first=g.canvas.toDataURL()
       frame(.61);const mid=g.canvas.toDataURL()
       frame(1.1);const last=g.canvas.toDataURL()
       if(first===mid&&mid===last)throw Error('static '+i)
       hashes.add(first+mid+last)
     }
     return hashes.size
   })
   assert.equal(result,16)
   for(const family of ['motion.js','serif-motion.js']){
     const q=await b.newPage()
     await q.addScriptTag({content:'const easeOutCubic=t=>1-(1-t)**3,easeOutBack=t=>1+2.70158*(t-1)**3+1.70158*(t-1)**2;\n'+['caption-fx.js',family].map(n=>fs.readFileSync(path.join(__dirname,n),'utf8')).join('\n')})
     const count=await q.evaluate(bank=>{
       let n=0
       for(const fx of bank){
         for(const variant of [0,1,2]){
           const r=captionStage([[0,2,'量尺看*完成面*',.5,fx.id]],[],variant)
           const c=r(.65)
           const a=c.getContext('2d').getImageData(0,600,1440,280).data
           if(!a.some((x,i)=>i%4===3&&x))throw Error(fx.id)
           n++
         }
       }
       return n
     },JSON.parse(fs.readFileSync(path.join(__dirname,'caption-fx.json'),'utf8')))
     assert.equal(count,48)
     await q.close()
   }
   assert.deepEqual(errors,[])
   console.log('PASS: 16 distinct effects, 16 local audio decodes, 96 family/variant combinations')
 }finally{await b.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
