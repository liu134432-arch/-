// Original offline scene-time effects. Shared by both text families and the local viewer.
function captionFX(g,row,t,font,accentFont,color) {
  const [a,b,marked,when,id]=row
  const [pre,key='',post='']=marked.split('*')
  const text=pre+key+post
  if(!text)return
  const clip=x=>Math.min(1,Math.max(0,x)),ease=x=>1-(1-clip(x))**3
  const duration=Math.min(.42,(b-a)*.6)
  const u=clip((t-a)/duration), p=ease(u)
  const anchor=key&&Number.isFinite(when)?Math.max(a,Math.min(when,b-.01)):a
  const f=clip((t-anchor)/Math.min(.35,(b-anchor)*.8)),h=ease(f)
  const white='#fffcf4', dark='#10151e'
  g.save()
  g.textBaseline='middle';g.textAlign='left';g.lineJoin='round'
  const letters=Array.from(text), start=Array.from(pre).length,stop=start+Array.from(key).length
  const featured=i=>!key||i>=start&&i<stop
  const set=i=>g.font=(key&&featured(i)?'56px '+accentFont:'48px '+font)+', "Microsoft YaHei",sans-serif'
  const widths=letters.map((c,i)=>{set(i);return g.measureText(c).width+2})
  const sum=i=>widths.slice(0,i).reduce((a,b)=>a+b,0)
  const w=sum(letters.length), l=key?sum(start):0, r=key?sum(stop):w, k=r-l
  const sc=Math.min(1,548/w)
  g.translate(349,362);g.scale(sc,sc)
  if(id==='rise'){g.translate(0,32*(1-p));g.globalAlpha=p}
  if(id==='zoom'){const z=.72+.28*p;g.scale(z,z);g.globalAlpha=p}
  if(id==='roll'){g.scale(1,.04+.96*p);g.translate(0,24*(1-p));g.globalAlpha=p}
  g.translate(-w/2,0)
  const rect=(x,y,width,height,c)=>{g.fillStyle=c;g.fillRect(x,y,width,height)}
  const crop=(x,size)=>{g.beginPath();g.rect(x,-100,size,200);g.clip()}
  if(id==='wipe')crop(-7,(w+14)*p)
  if(id==='split')crop(w*(1-p)/2-7*p,(w+14)*p)
  if(id==='pill'&&h>0){g.fillStyle=color;g.beginPath();g.roundRect(l-5,-34,(k+10)*h,68,14);g.fill()}
  if(id==='flag'&&h>0){g.fillStyle='#ba3828';g.beginPath();g.moveTo(l-5,-33);g.lineTo(l+k*h+9,-33);g.lineTo(l+k*h,33);g.lineTo(l-10,33);g.fill()}
  if(id==='bracket'&&h>0){
    for(const side of [-1,1]){
      const x=(side<0?l-8:r+8)+side*30*(1-h)
      rect(x,-33,side*4,66,color)
      for(const y of [-33,29])rect(x,y,-side*13,4,color)
    }
  }
  if(id==='line'&&h>0){g.save();g.translate(l,36);g.rotate(-.022);rect(0,0,k*h,5,color);g.restore()}
  if(id==='ticks'&&h>0){
    rect(l,34,k*h,3,color)
    for(let x=0;x<=k*h;x+=10)rect(l+x,34,2,x%50===0?13:7,color)
  }
  let x=0
  letters.forEach((c,i)=>{
    const hit=featured(i),ww=widths[i],phase=clip((u*1.45-i/letters.length)/.55)
    g.save();set(i);g.translate(x,0)
    if(id==='stagger'){g.translate(0,24*(1-ease(phase)));g.globalAlpha*=phase}
    if(id==='type'&&i>=Math.ceil(u*letters.length))g.globalAlpha=0
    if(hit&&['pulse','stamp'].includes(id)){
      const z=id==='stamp'?1+.28*(1-h):1+.16*Math.sin(f*Math.PI)
      g.translate(ww/2,id==='stamp'?-18*(1-h):-5*Math.sin(f*Math.PI))
      g.scale(z,z);g.translate(-ww/2,0)
      if(id==='stamp')g.globalAlpha*=h
    }
    const on=hit&&f>0
    g.strokeStyle='rgba(10,13,20,.92)';g.lineWidth=5
    g.strokeText(c,0,0)
    g.fillStyle=on&&id!=='karaoke'&&id!=='flag'?color:white
    if(id==='pill'&&on)g.fillStyle=white
    g.fillText(c,0,0)
    if(hit&&id==='karaoke'&&f>0){
      crop(l-x-3,(k+6)*f);g.fillStyle=color;g.fillText(c,0,0)
    }
    if(hit&&id==='pill'&&f>0){
      crop(l-x-5,(k+10)*h);g.fillStyle=dark;g.fillText(c,0,0)
    }
    if(hit&&id==='glint'&&f>0&&f<1){
      const cx=l-x-40+(k+80)*f,shine=g.createLinearGradient(cx-38,0,cx+38,0)
      shine.addColorStop(0,'#ffffff00');shine.addColorStop(.5,'#ffffff');shine.addColorStop(1,'#ffffff00')
      g.fillStyle=shine;g.shadowColor='#ffe8af';g.shadowBlur=13;g.fillText(c,0,0)
    }
    g.restore();x+=ww
  })
  g.restore()
}
