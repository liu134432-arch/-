import {eio,eo,seg,lerp} from '/core/lib.js'
const qs=new URLSearchParams(location.search), signal='#'+(qs.get('color')||'FF542D')
const title=qs.get('title')||'每日排单表', endline=qs.get('line')||'新订单，排在最后'
const c=document.querySelector('canvas').getContext('2d'), ink='#152020', paper='#F4F2EB', gray='#5C6866'
window.DUR=Number(qs.get('seconds')||6)
const box=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(x,y,w,h)}
function label(s,x,y,size,col=ink,max=942,weight=700,align='left'){
  c.fillStyle=col;c.textAlign=align;c.textBaseline='middle'
  c.font=weight+' '+size+'px "Arial", "Microsoft YaHei", sans-serif'
  if(c.measureText(s).width>max)c.font=weight+' '+Math.floor(size*max/c.measureText(s).width)+'px "Arial","Microsoft YaHei",sans-serif'
  c.fillText(s,x,y)
}
function line(x,y,X,Y,color=ink,w=5){
  c.strokeStyle=color;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.stroke()
}
function arrow(x,y,n,col,angle=0){
  c.save();c.translate(x,y);c.rotate(angle)
  line(-n/2,0,n/2,0,col,7);line(0,-n/2,n/2,0,col,7);line(0,n/2,n/2,0,col,7)
  c.restore()
}
function row(i,t){
  const isNew=i===3, y=518+i*216
  const into=isNew?eio(seg(t,2.02,2.73)):eo(seg(t,.03+i*.15,.62+i*.15))
  const active=i===0, fg=active?paper:ink
  c.save();c.translate(70+lerp(isNew?1020:-180,0,into),y);c.globalAlpha=into
  box(0,0,940,198,isNew?signal:active?ink:'#E2E4DE')
  label('0'+(i+1),31,102,100,fg)
  box(186,34,2,130,active?'#53615F':isNew?'#B53B1B':'#B3B8AF')
  // Abstract order slips, with registration lines distinct from text.
  const cx=236
  for(let k=0;k<10;k++)box(cx+k*11,65, k%3===0?8:k%2===0?3:5,45,fg)
  label('A – 0'+(i+1),cx,138,23,fg,150,600)
  label(isNew?'新订单':active?'生产中':'待生产',411,101,57,fg,265)
  if(active){
    for(let k=0;k<6;k++)box(742+25*k,66,16,66,k<2+Math.floor(t*1.35)%5?signal:'#3A4746')
  }else if(isNew){
    arrow(812,99,66,ink,Math.PI-Math.PI/2*eio(seg(t,2.78,3.2)))
  }else{
    for(let k=0;k<3;k++)box(784+k*27,91,14,14,'#939F98')
  }
  c.restore()
}
function render(time){
 const t=time*6/window.DUR
 box(0,0,1080,1920,paper)
 const x=70
 for(let k=0;k<4;k++)box(x+k*15,138,9,45,signal)
 label('车间排产    /    流程示意',151,162,30,gray,570,600)
 label('QUEUE   /   01',1010,162,30,ink,240,700,'right')
 box(x,217,940,5,ink)
 label(title,x-5,334-26*eo(seg(t,0,.52)),114,ink,938)
 label('生产顺序',x,457,34,gray)
 label('共 0'+(t<2.64?3:4)+' 单',1010,457,34,gray,240,600,'right')
 if(t<2.73){
   c.save();c.setLineDash([14,11]);c.lineWidth=3;c.strokeStyle='#B7BEB7';c.strokeRect(72,1168,936,194);c.restore()
   label('+',540,1265,78,'#A2ADA6',80,400,'center')
 }
 for(let i=0;i<4;i++)row(i,t)
 const a=eio(seg(t,3.12,3.65)),z=eio(seg(t,4.8,5.42))
 box(x,1451,940,4,ink);box(x,1451,940*a,5,signal)
 c.save();c.beginPath();c.rect(x,1475,940,147);c.clip()
 label('按顺序生产',x,1549-a*170,74,ink,795)
 label(endline,x,1719-a*170,74,ink,795)
 arrow(963,1549,70,signal,Math.PI/2+a*Math.PI/2+z*Math.PI/2)
 c.restore()
 for(let j=0;j<4;j++){
   const begin=3.35+j*.31
   box(70+j*236,1660,225,14,'#CED2CA')
   box(70+j*236,1660,225*eo(seg(t,begin,begin+.35)),14,j===3?signal:ink)
 }
}
window.render=render
await document.fonts.ready
render(0)
window.READY=true
