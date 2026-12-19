// Timing and token motion adapted from Fats403/remotion-captions-kit (MIT).
// See CaptionsKit-LICENSE.txt. The curves are loaded from the pinned ease.ts.
function captionStage(lines,heads,variant,custom={}) {
 const cv=document.createElement('canvas');cv.width=1440;cv.height=880
 const g=cv.getContext('2d',{willReadFrequently:true});g.scale(2,2)
 g.textAlign='center';g.textBaseline='middle';g.lineJoin='round'
 const W='#fffdf4',ink='#141d20',accent=['#fed044','#ffdb97','#ffe339'][variant],red=['#c4290d','#9e2f19','#d62912'][variant]
 const F=custom.title||['Slant','Ming','Strong'][variant],base=custom.body||['Strong','Book','Strong'][variant]
 const clamp=(x)=>Math.max(0,Math.min(1,x)),out=easeOutCubic,back=easeOutBack
 const set=(font,size)=>g.font=size+'px '+font+', "Microsoft YaHei",sans-serif'
 function tx(t,x,y,font,sz,col,stroke=0,shadow=0,w=650) {
   set(font,sz);g.save()
   g.translate(x,y);g.scale(Math.min(1,w/g.measureText(t).width),1)
   if(shadow){g.shadowColor='#100d0be0';g.shadowBlur=shadow*2;g.shadowOffsetY=shadow}
   if(stroke){g.lineWidth=stroke;g.strokeStyle='#120f0cf5';g.strokeText(t,0,0);g.shadowColor='transparent'}
   g.fillStyle=col;g.fillText(t,0,0);g.restore()
 }
 function fill(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
 function brush(x,y,w,h,c,p){
   g.save();g.beginPath();g.rect(x-12,y-h,w*p+20,h*4);g.clip();g.fillStyle=c;g.beginPath()
   for(const [dx,dy] of [[0,0],[.62,-.2],[1,0],[.98,.27],[1,.35],[.93,.56],[.965,.64],[.67,.69],[.22,.84],[-.02,1],[.01,.47]])g.lineTo(x+w*dx,y+h*dy)
   g.fill();g.restore()
 }
 function top(d,t){
  let [a,b,label,txt,focus]=d,ms=(t-a)*1000
  const enter=out(clamp(ms/260)),exit=out(clamp((b-t)/.115)),dec=out(clamp((ms-120)/310))
  g.save();g.globalAlpha=clamp(ms/85)*exit;g.translate(0,(1-enter)*18-6*(1-exit))
  if(variant===0){
   const small=label?1:0,y=small?187:162
   if(label){
    set('Book',31)
    let ww=g.measureText(label).width
    fill(342-ww/2-61,101,41*enter,3,ink);fill(358+ww/2,101,41*enter,3,ink)
    tx(label,350,100,'Book',31,ink)
   }
   let sz=(txt.length>7?69:txt.length>5?83:96)
   if(a>64)sz=Math.min(sz,73)
   set(F,sz)
   const chars=Array.from(txt),width=chars.reduce((sum,ch)=>sum+g.measureText(ch).width,0)
   const k=Math.min(1,589/width)
   g.translate(349,y);g.rotate(-.032);g.scale(k,k)
   let left=-width/2
   const f=txt.indexOf(focus)
   const x1=left+g.measureText(txt.slice(0,f)).width,ww=g.measureText(focus).width
   if(f>=0&&focus)brush(x1-4,sz*.25,ww+10,sz*.27,'#ffca2b',dec)
   chars.forEach((ch,i)=>{
    const w=g.measureText(ch).width,pr=clamp((ms-i*17)/255),marked=i>=f&&i<f+focus.length
    g.save();g.translate(left+w/2,11*(1-out(pr)));g.globalAlpha*=clamp(pr*3.5)
    let scale=marked?.91+.09*back(pr):.98+.02*out(pr)
    g.scale(scale,scale);tx(ch,0,0,F,sz,marked?red:ink);g.restore();left+=w
   })
  }else if(variant===1){
   const y=label?181:155
   if(label)tx(label,344,97,'Book',26,red)
   tx(txt,345,y,F,Math.min(74,540/txt.length),ink,0,0,590)
   fill(345-110*dec,y+58,220*dec,3,red)
   g.save();g.translate(345,y+59);g.rotate(.7854);fill(-6,-6,12,12,red);g.restore()
  }else{
   g.translate(350,158);g.rotate(-.033)
   if(label){
    set('Strong',33);let w=g.measureText(label).width+50
    fill(-w/2,-88,w,50,ink);tx(label,0,-64,'Strong',33,accent)
   }
   let y=label?22:0
   let n=txt.indexOf(focus),sz=Math.min(83,584/txt.length)
   set(F,sz);let tw=g.measureText(txt).width,x=-tw/2
   ;[txt.slice(0,n),focus,txt.slice(n+focus.length)].forEach((str,i)=>{
    let w=g.measureText(str).width
    g.save();g.translate(x+w/2,y)
    const k=i===1?.78+.22*back(clamp((ms-45)/240)):1
    g.scale(k,k);tx(str,0,0,F,sz,i===1?red:ink,0,0,w+1);g.restore()
    x+=w
   })
   fill(-tw/2,y+sz*.62,tw*dec,7,red)
  }
  g.restore()
 }
 function lower(d,t){
   if(d[4])return captionFX(g,d,t,base,custom.accent||base,accent)
   let [a,b,content,when]=d
   const parts=content.split('*'),el=(t-a)*1000
   const intro=out(clamp(el/215)),end=out(clamp((b-t)/.082)),hot=clamp((t-when)/.225)
   let sz=variant===1?44:47
   let widths=parts.map((s,i)=>{set(i===1?(custom.accent||(variant===0?'Slant':base)):base,sz*(i===1?1.15:1));return g.measureText(s).width+(s?4:0)})
   const width=widths.reduce((s,v)=>s+v,0),scale=Math.min(1,573/width)
   g.save()
   g.translate(344,357+14*(1-intro)-6*(1-end));g.scale(scale,scale)
   g.globalAlpha=clamp(el/85)*end
   let x=-width/2
   for(let i=0;i<parts.length;i++){
    const s=parts[i],w=widths[i]
    if(!s)continue
    const key=i===1,pr=key?back(hot):intro,highlight=key&&hot>0
    g.save();g.translate(x+w/2,key?-3*pr:0)
    if(key){
     const k=.96+.07*pr;g.scale(k,k)
     if(variant===2&&hot>0){
       g.save();g.beginPath();g.rect(-w/2-6,-36,(w+12)*out(hot),79);g.clip()
       fill(-w/2-6,-31,w+12,70,'#df3718');g.restore()
     }
    }
    const font=key?(custom.accent||(variant===0?'Slant':base)):base
    tx(s,0,0,font,sz*(key?1.15:1),highlight&&variant!==2?accent:W,variant===1?3.5:variant===2&&key&&hot>.65?0:6,5)
    if(variant===1&&key&&hot>0)fill(-w/2,34,w*out(hot),3,accent)
    g.restore();x+=w
   }
   g.restore()
 }
 return (t)=>{
  g.clearRect(0,0,720,440)
  const h=heads.find(([a,b])=>t>=a&&t<b),s=lines.find(([a,b])=>t>=a&&t<b)
  if(h)top(h,t)
  if(s)lower(s,t)
  return cv
 }
}
