// Canvas timing adapted from remotion-captions-kit. See CaptionsKit-LICENSE.txt.
function captionStage(lines,heads,v,custom={}){
 const c=document.createElement('canvas');c.width=1440;c.height=880
 const g=c.getContext('2d');g.scale(2,2);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round'
 const clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>easeOutCubic(clamp(x))
 function font(face,size){g.font=size+'px '+face+', Strong'}
 function draw(txt,x,y,color,stroke=0,shadow=0){
  g.save();g.fillStyle=color
  if(shadow){g.shadowColor='rgba(12,6,0,.85)';g.shadowBlur=shadow*2;g.shadowOffsetY=shadow*1.2;g.shadowOffsetX=shadow*.45}
  if(stroke){g.lineWidth=stroke;g.strokeStyle='#170f09bc';g.strokeText(txt,x,y);g.shadowOffsetX=0;g.shadowOffsetY=0;g.shadowBlur=0}
  g.fillText(txt,x,y);g.restore()
 }
 function title(d,t){
  const [a,b,sub,s,k]=d,dt=t-a,enter=ease(dt/.27),exit=ease((b-t)/.12)
  g.save();g.translate(347,(sub?183:158)+17*(1-enter));g.globalAlpha=ease(dt/.1)*exit
  if(sub){font('Book',30);draw(sub,0,-86,'#292526')}
  const face=custom.title||['Ming','Brush','Poster'][v],size=[93,106,106][v],index=s.indexOf(k)
  font(face,size)
  let w=[...s].reduce((sum,ch)=>sum+g.measureText(ch).width,0)
  const scale=Math.min(593/w,1);g.scale(scale,scale)
  let x=-w/2
  for(let i=0;i<s.length;i++){
   const ch=s[i],cw=g.measureText(ch).width,on=i>=index&&i<index+k.length
   const pr=clamp((dt-i*.016)/.26),z=on?.88+.12*easeOutBack(pr):1
   g.save();g.translate(x+cw/2,11*(1-ease(pr)));g.scale(z,z);g.globalAlpha*=ease(pr*2.3)
   draw(ch,0,0,on?['#b41013','#b5250a','#c83c0a'][v]:'#192024',0,v===0?3:1.2)
   g.restore();x+=cw
  }
  g.restore()
 }
 function body(d,t){
  if(d[4])return captionFX(g,d,t,custom.body||['SongSB','Xiao','SongB'][v],custom.accent||['SongB','Xiao','Poster'][v],['#ffb82e','#ffcd61','#ffcb47'][v])
  const [a,b,s,when]=d,parts=s.split('*'),f=custom.body||['SongSB','Xiao','SongB'][v],u=ease((t-a)/.21),e=ease((b-t)/.085),h=clamp((t-when)/.21)
  const measure=i=>font(i===1?(custom.accent||['SongB','Xiao','Poster'][v]):f,i===1?[65,67,68][v]:[50,54,49][v])
  const widths=parts.map((p,i)=>{measure(i);return p?g.measureText(p).width+5:0})
  const w=widths.reduce((x,y)=>x+y,0),sc=Math.min(1,583/w)
  g.save();g.globalAlpha=ease((t-a)/.078)*e;g.translate(347,357+13*(1-u)-4*(1-e));g.scale(sc,sc)
  let x=-w/2
  for(let i=0;i<parts.length;i++){
   const p=parts[i];if(!p)continue
   const key=i===1,z=key?.90+.1*easeOutBack(h):1
   g.save();g.translate(x+widths[i]/2,key?-3*ease(h):0);g.scale(z,z);measure(i)
   draw(p,0,0,key&&h>0?['#ffb82e','#ffcd61','#ffcb47'][v]:'#fffef9',v===2?3.4:2,4.8)
   g.restore();x+=widths[i]
  }
  g.restore()
 }
 return t=>{g.clearRect(0,0,720,440);const pick=ar=>ar.find(([a,b])=>a<=t&&t<b),h=pick(heads),s=pick(lines)
 if(h)title(h,t);if(s)body(s,t);return c}
}
