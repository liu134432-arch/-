// Local WebGL renderer. The host supplies a trusted preset and two equal-size images.
function makeRenderer(canvas) {
  const gl=canvas.getContext('webgl',{alpha:false,antialias:false,preserveDrawingBuffer:true})
  if(!gl) throw Error('请在支持 WebGL 的 Chrome 或 Edge 中打开')
  const shader=(kind,src)=>{
    const s=gl.createShader(kind)
    gl.shaderSource(s,src);gl.compileShader(s)
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s))
    return s
  }
  const vert=shader(gl.VERTEX_SHADER,'attribute vec2 vertex;varying vec2 vUV;void main(){vUV=vertex*.5+.5;gl_Position=vec4(vertex,0.,1.);}')
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW)
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true)
  const tex=[0,1].map(()=>gl.createTexture())
  const programs=new Map()
  function compile(item){
    const fs=shader(gl.FRAGMENT_SHADER,[
      'precision highp float; varying vec2 vUV;uniform float progress,ratio;uniform sampler2D uA,uB;',
      'vec4 getFromColor(vec2 x){return texture2D(uA,x);}',
      'vec4 getToColor(vec2 x){return texture2D(uB,x);}',item.code,
      'void main(){if(progress<=0.) gl_FragColor=getFromColor(vUV);else if(progress>=1.) gl_FragColor=getToColor(vUV);else gl_FragColor=transition(vUV);}'
    ].join('\n'))
    const p=gl.createProgram()
    gl.attachShader(p,vert);gl.attachShader(p,fs);gl.linkProgram(p);gl.deleteShader(fs)
    if(!gl.getProgramParameter(p,gl.LINK_STATUS)) throw Error(item.id+' '+gl.getProgramInfoLog(p))
    programs.set(item.id,p)
    return p
  }
  return function(item,progress,a,b){
    if(gl.isContextLost()) throw Error('WebGL 渲染中断')
    const p=programs.get(item.id)||compile(item)
    gl.viewport(0,0,canvas.width,canvas.height);gl.useProgram(p)
    const attr=gl.getAttribLocation(p,'vertex')
    gl.enableVertexAttribArray(attr);gl.vertexAttribPointer(attr,2,gl.FLOAT,false,0,0)
    const loc=k=>gl.getUniformLocation(p,k)
    for(const [i,image] of [a,b].entries()){
      gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,tex[i])
      if(image){
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR)
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR)
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE)
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
      }
      gl.uniform1i(loc(i?'uB':'uA'),i)
    }
    gl.uniform1f(loc('progress'),progress);gl.uniform1f(loc('ratio'),canvas.width/canvas.height)
    for(const [key,val] of Object.entries(item.params)){
      if(typeof val==='boolean')gl.uniform1i(loc(key),+val)
      else if(Array.isArray(val))gl['uniform'+val.length+'fv'](loc(key),val)
      else gl.uniform1f(loc(key),val)
    }
    gl.drawArrays(gl.TRIANGLES,0,3)
    const error=gl.getError()
    if(error)throw Error(item.id+' WebGL '+error)
  }
}
