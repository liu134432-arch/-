const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url')
const P=path.join,read=f=>fs.readFileSync(f,'utf8'),d=path.resolve(process.argv[2]),timing=JSON.parse(read(P(d,'timing.json')))
const serif=timing.family==='serif'
const bank=JSON.parse(read(P(__dirname,'caption-fx.json')))
for(const [a,b,words,when,fx] of timing.lines){
 if(fx&&!bank.some(p=>p.id===fx))throw Error('未知字幕动效 '+fx)
 if(fx&&words.includes('*')&&(!Number.isFinite(when)||when<a||when>=b||words.split('*').length!==3))throw Error('请核对重点词标记和重音时间 '+words)
}
const write=(name,url)=>fs.writeFileSync(P(d,name),Buffer.from(url.split(',')[1],'base64'))
async function main(){
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-component-update']})
 try{
 const page=await browser.newPage()
 page.on('pageerror',console.error)
 await page.route(/^https?:/,r=>r.abort())
 await page.goto(pathToFileURL(P(d,'frame.html')).href)
 const fonts={Strong:'SourceHanSansCN-Heavy.otf',Book:'SourceHanSansCN-Bold.otf',Slant:'SmileySans-Oblique.ttf',Ming:'SourceHanSerifCN-Heavy.otf'}
 if(serif)Object.assign(fonts,{SongSB:'SourceHanSerifCN-SemiBold.otf',SongB:'SourceHanSerifCN-Bold.otf',Xiao:'ZCOOLXiaoWei-Regular.ttf',Brush:'MaShanZheng-Regular.ttf',Poster:'ZCOOLQingKeHuangYou-Regular.ttf'})
 for(const k of Object.keys(fonts))fonts[k]=pathToFileURL(P(__dirname,'fonts',fonts[k])).href
 const custom=[{},{},{}],labels=[null,null,null]
 if(timing.fontChoices){
  const root=path.resolve(__dirname,'../..')
  const db=JSON.parse(read(P(root,'cache/font-index.json')))
  const {createHash}=require('crypto')
  for(const [letter,roles] of Object.entries(timing.fontChoices)){
   const v=['A','B','C'].indexOf(letter)
   if(v<0)throw Error('字体方案须为 A、B 或 C')
   const names=[]
   for(const [role,id] of Object.entries(roles)){
    const r=db[id]
    if(!['title','body','accent'].includes(role)||!r?.browser||r.restricted||!/^cache\/font-files\/[a-f0-9]{64}\.[ot]tf$/.test(r.file))throw Error('字体或用途不可用 '+id)
    const file=P(root,r.file)
    if(createHash('sha256').update(fs.readFileSync(file)).digest('hex')!==r.sha256)throw Error('字体文件变更 '+id)
    const alias=letter+role
    custom[v][role]=alias
    fonts[alias]=pathToFileURL(file).href
    names.push(r.name)
   }
   if(names.length)labels[v]=letter+'    '+[...new Set(names)].join(' · ')
  }
 }
 await page.evaluate(async fonts=>{for(const [k,url] of Object.entries(fonts)){const f=new FontFace(k,'url("'+url+'")');document.fonts.add(await f.load())}},fonts)
 const ease=read(P(__dirname,'../tools/remotion-captions-kit/src/ease.ts'))
 if(!ease.includes('easeOutCubic')||!ease.includes('1.70158'))throw Error('unexpected easing module')
 const curves='const easeOutCubic=t=>1-(1-t)**3;const easeOutBack=t=>1+2.70158*(t-1)**3+1.70158*(t-1)**2;'
 await page.addScriptTag({content:curves+read(P(__dirname,'caption-fx.js'))+read(P(__dirname,serif?'serif-motion.js':'motion.js'))})
 await page.evaluate(({lines,heads,custom})=>{window.renders=[0,1,2].map(v=>captionStage(lines,heads,v,custom[v]))},{...timing,custom})
 if(process.argv[3]==='proof'){
 const result=await page.evaluate(async ({images,times,serif,labels})=>{
  const bg=await Promise.all([0,1,2].map(async i=>{let im=new Image;im.src=images[i];await im.decode();return im}))
  return bg.map((im,row)=>{
   const sheet=document.createElement('canvas');sheet.width=1386;sheet.height=881;const g=sheet.getContext('2d')
   g.fillStyle='#15171a';g.fillRect(0,0,1386,881)
   for(let i=0;i<3;i++){
    const canvas=renders[i](times[row]),x=i*462+6
    g.drawImage(im,x,68,450,800)
    g.drawImage(canvas,0,0,1440,600,x,68,450,187.5)
    g.drawImage(canvas,0,600,1440,280,x,68+540,450,87.5)
    g.font='24px Book';g.fillStyle='#ffde77';g.fillText(labels[i]||(serif?["A    思源宋体  ·  对标白金","B    站酷小薇  ·  毛笔标题","C    思源粗宋  ·  黄油体重音"]:['A    得意黑  ·  笔刷强调','B    思源宋体  ·  细线跟读','C    思源黑体  ·  色块重音'])[i],x+12,43,428)
   }
   return sheet.toDataURL('image/jpeg',.96)
  })
 },{serif,labels,times:timing.previewTimes||[3.45,9.72,68.98],images:[0,1,2].map(i=>'data:image/jpeg;base64,'+fs.readFileSync(P(d,'source'+i+'.jpg')).toString('base64'))})
 result.forEach((u,i)=>write('styles'+i+'.jpg',u));return
 }
 const variant=+process.argv[3],start=+process.argv[4]||0,end=+process.argv[5]||4494
 const seq=[]
 if(timing.lines.some(x=>x[4])){
   const cues=timing.lines.filter(x=>x[4]).map(([a,b,words,when,id])=>{
      const fx=bank.find(x=>x.id===id)
      const at=['rise','wipe','type','split','roll','stagger','zoom'].includes(id)||!words.includes('*')?a:when
      return {id,action:fx.name,at_ms:Math.round(at*1000),end_ms:Math.round(b*1000),search:fx.query,proposed:fx.sound,words,status:'按实际动作复听、确认许可并补全配声记录'}
   })
   fs.writeFileSync(P(d,'caption-cues-'+variant+'.json'),JSON.stringify(cues,null,2))
 }
 function anim(t,items,top){
   const i=items.findIndex(([a,b])=>a<=t&&t<b)
   if(i===-1)return '-'
   const [a,b,words,when,fx]=items[i]
   if(!top&&fx){
     const anchor=words.includes('*')?when:a
     return t-a<.43||t>=anchor&&t-anchor<.36?'frame'+t:'still'+i+(t<anchor?'pre':'post')
   }
   return t-a<(top?.48:.22)||b-t<.118||(!top&&words.includes('*')&&t>=when&&t-when<.23)?'frame'+t:'still'+i
 }
 for(let f=start;f<end;f++){
  let t=(f+.5)/60,code=anim(t,timing.heads,true)+'_'+anim(t,timing.lines,false)
  if(seq.length&&seq.at(-1).code===code){seq.at(-1).count++;continue}
  seq.push({t,count:1,code,name:'t'+f+'.png'})
 }
 let idx=0
 const out=P(d,'layer'+variant)
 fs.mkdirSync(out,{recursive:true})
 for(let item of seq){
  if(!fs.existsSync(P(out,item.name))){
   const url=await page.evaluate(({v,t})=>renders[v](t).toDataURL(),{v:variant,t:item.t})
   write('layer'+variant+'/'+item.name,url)
  }
  if(++idx%240===0)console.log(idx,seq.length)
 }
 fs.writeFileSync(P(d,'layer'+variant+'-'+start+'.ffconcat'),'ffconcat version 1.0\n'+seq.map(e=>"file 'layer"+variant+"/"+e.name+"'\noption framerate 60\nduration "+(e.count/60).toFixed(8)+"\n").join(''))
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
