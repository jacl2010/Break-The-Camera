import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'

async function start(){
const $=s=>document.querySelector(s), canvas=$('canvas'), main=$('main'), stage=$('#stage')
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,innerWidth<750?1.6:1.75))
const scene=new T.Scene(), camera=new T.PerspectiveCamera(22,1,1,1500)
renderer.toneMapping=T.ACESFilmicToneMapping
renderer.toneMappingExposure=.99
// Photographic light tent. The long cards produce moving reflections on the chamfers.
const studio=new T.Scene()
studio.background=new T.Color(.23,.233,.247)
function card(x,y,z,w,h,power,roll=0,tint=0xffffff){
 const o=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(tint).multiplyScalar(power),side:T.DoubleSide}))
 o.position.set(x,y,z);o.lookAt(0,0,0);o.rotateZ(roll);studio.add(o)
}
card(-5,8,3,11,6,5,-.3,0xfff6e8)
card(-4,-2,8,2,13,2.8,-.31)
card(6,1,5,2,14,4,.18,0xe7efff)
card(0,0,-7,14,5,1.25)
card(0,-5,-4,14,1,3)
card(3,7,-6,11,2,6,.1)
card(-6,0,-4,3,10,2.2)
card(1,-6,0,12,6,.54)
const pmrem=new T.PMREMGenerator(renderer)
scene.environment=pmrem.fromScene(studio,.008,.1,50,{size:128}).texture
pmrem.dispose()
function light(x,y,z,n){
 const l=new T.DirectionalLight(0xffffff,n);l.position.set(x,y,z);scene.add(l);return l
}
const key=light(-110,160,125,1.45)
light(95,65,-95,1.1)
light(35,12,100,.31)
renderer.shadowMap.enabled=innerWidth>750
renderer.shadowMap.autoUpdate=false
renderer.shadowMap.type=T.PCFShadowMap
key.castShadow=true
Object.assign(key.shadow.camera,{left:-135,right:135,top:135,bottom:-135,near:10,far:480})
key.shadow.mapSize.set(1024,1024);key.shadow.normalBias=.085;key.shadow.bias=-.00006;key.shadow.radius=3
// Inline compressed GLB keeps the file:// viewer independent of a server.
function decode64(base64){
 const raw=atob(base64),out=new Uint8Array(raw.length)
 for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i)
 return out
}
const collection=$('.collection')
const [prev,next]=document.querySelectorAll('.shelf > button')
function updateArrows(){
 prev.disabled=collection.scrollLeft<=1
 next.disabled=collection.scrollLeft+collection.clientWidth>=collection.scrollWidth-1
}
function centerSelection(){
 const item=collection.querySelector('[aria-current]')
 if(item)collection.scrollLeft=item.offsetLeft-collection.offsetLeft+(item.offsetWidth-collection.clientWidth)/2
}
const shelfResize=new ResizeObserver(()=>{
 const fits=collection.scrollWidth<=collection.parentElement.clientWidth
 prev.hidden=next.hidden=fits
 centerSelection();updateArrows()
})
shelfResize.observe(collection.parentElement)
shelfResize.observe(collection)
collection.onscroll=updateArrows
const motion=matchMedia('(prefers-reduced-motion: reduce)')
for(const arrow of [prev,next])arrow.onclick=()=>{
 collection.scrollBy({left:(arrow===prev?-1:1)*collection.clientWidth*.8,behavior:motion.matches?'instant':'smooth'})
}
const specNodes=document.querySelectorAll('section small,section h1,section p,section dd')
const specs={
 tc1:[...specNodes].map(el=>el.innerHTML),
 t3:['<i></i>CONTAX &nbsp; / &nbsp; 2001','T3','康泰时 · 35 mm 袖珍胶片相机','Sonnar T* 35 mm F2.8','4 组 6 片','F2.8 – F16','16 s – 1/1200 s（P）','钛金属外壳','105 × 63 × 30.5 mm','230 g（不含电池）'],
 xpan:['<i></i>HASSELBLAD &nbsp; / &nbsp; 1998','XPan','哈苏 · 初代双画幅旁轴胶片相机','Hasselblad 45 mm F4','6 组 8 片','F4 – F22','B、8 s – 1/1000 s','钛外壳、铝合金机架','166 × 82 × 51 mm','720 g（机身，不含电池）'],
 rx1:['<i></i>SONY &nbsp; / &nbsp; 2012','RX1','索尼 · 全画幅固定镜头数码相机','Sonnar T* 35 mm F2','7 组 8 片','F2 – F22','30 s – 1/4000 s（随光圈）','镁合金外壳','113.3 × 65.4 × 69.6 mm','453 g（仅机身）']
}
const selectedId=()=>Object.hasOwn(specs,location.hash.slice(1))?location.hash.slice(1):'tc1'
const homes={xpan:new T.Vector3(-138,91,315).setLength(355),rx1:new T.Vector3(142,82,315).setLength(355),tc1:new T.Vector3(75,86,337).setLength(355),t3:new T.Vector3(149,110,313).setLength(355)}
const models={}

const loading=$('#loading'),loadingText=$('#loading span'),loadingProgress=$('#loading progress')
const afterPaint=()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
const assets=(async()=>{
 await afterPaint()
 renderer.setSize(184,136)
 camera.aspect=184/136;camera.fov=14;camera.updateProjectionMatrix()
 let completed=0
 await Promise.all(Object.keys(specs).map(async id=>{
  const el=$(id==='tc1'?'#asset':'#asset-'+id)
  const packed=Uint8Array.fromBase64?Uint8Array.fromBase64(el.textContent):decode64(el.textContent)
  el.textContent=''
  const stream=new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))
  const {scene:asset}=await new GLTFLoader().parseAsync(await new Response(stream).arrayBuffer(),'')
  const model=models[id]=asset.getObjectByName(id.toUpperCase())
  camera.fov=id==='xpan'?21:id==='rx1'?17:14
  if(id==='xpan')for(const p of model.children)p.visible=!p.userData.accessory&&(!p.userData.focal||p.userData.focal===45)
  camera.updateProjectionMatrix()
  camera.position.copy(homes.t3);camera.lookAt(0,0,0)
  model.scale.setScalar(1);scene.add(model)
  renderer.render(scene,camera)
  $('#'+id+' img').src=canvas.toDataURL('image/webp')
  scene.remove(model)
  loadingProgress.value=++completed*80/Object.keys(specs).length
 }))
})()
const breakIcon=$('#break path').getAttribute('d')
let active,dispose,exhibitActive,selection=0
async function selectModel(){
 const id=selectedId()
 if(active===id){exhibitActive();return}
 const request=++selection
 main.classList.add('loading')
 loading.hidden=loadingProgress.hidden=false
 loadingProgress.value=Object.keys(models).length*80/Object.keys(specs).length
 canvas.setAttribute('aria-busy','true')
 dispose?.()
 active=dispose=null
 const item=$('#'+id),name=item.textContent.trim()
 loadingText.textContent='正在加载 '+name+'…'
 collection.querySelector('[aria-current]')?.removeAttribute('aria-current')
 item.setAttribute('aria-current','true')
 centerSelection()
 window.scrollTo(0,0)
 document.title=name+' · Break The Camera 相机博物馆'
 canvas.setAttribute('aria-label',name+' 交互模型')
 specNodes.forEach((el,i)=>el.innerHTML=specs[id][i])
 try{
  await Promise.all([assets,afterPaint()])
  if(request!==selection)return
  loadingProgress.value=85
  await afterPaint()
  if(request!==selection)return
  show(id,()=>{
   loadingProgress.value=100
   requestAnimationFrame(()=>{
    if(request!==selection)return
    loading.hidden=true
    main.classList.remove('loading')
    canvas.setAttribute('aria-busy','false')
   })
  })
  active=id
 }catch(error){
  if(request!==selection)return
  console.error(error)
  loadingText.textContent='模型加载失败，请重试'
  loadingProgress.hidden=true
  canvas.setAttribute('aria-busy','false')
 }
}
collection.onclick=e=>{
 const item=e.target.closest('button')
 if(!item)return
 const id=selectedId()
 if(id===item.id){if(active===id)exhibitActive();else if(loadingProgress.hidden)selectModel()}
 else location.hash=item.id
}
window.addEventListener('hashchange',selectModel)
selectModel()
function show(id,onFirstRender){
const xpan=id==='xpan',rx1=id==='rx1',t3=id==='t3',model=models[id].clone(),home=homes[id]
camera.near=rx1?5:1
const events=new AbortController(),{signal}=events
const resources=new Map()
model.traverse(o=>{
 if(!o.isMesh)return
 const m=o.material
 if(!resources.has(m))resources.set(m,m.clone())
 o.material=resources.get(m)
})
const controls=new OrbitControls(camera,canvas)
Object.assign(controls,{enablePan:false,enableDamping:true,dampingFactor:.14,minDistance:97,maxDistance:680,autoRotateSpeed:.65})
model.scale.setScalar(1);scene.add(model);model.updateMatrixWorld(true)
const byName=new Map()
model.traverse(o=>byName.set(o.name,o))
const get=name=>byName.get(name)
const parts=model.children
if(xpan){
 for(const p of parts){p.position.set(0,0,0);p.visible=true}
 model.updateMatrixWorld(true)
}
const nav=$('nav')
const [hinge,latch,doorHinge,diskCell,cover,lever,dial,release,slider,shutter,diopter]=
 ['Hinge','Latch','BatteryHinge','Cell','Cover','Lever','Dial','Release','Slider','Shutter','Diopter'].map(get)
// Keep the TC-1 guide rail under the thumb rest across its full travel.
if(id==='tc1')get('Selector_Steel').scale.x=.8
const latchRest=rx1?latch.position.x:latch.position.y,latchTravel=rx1?3:latch.userData.stroke
const rearPivots=parts.flatMap(p=>p.children).filter(o=>o.userData.control==='door'&&o.name.endsWith('Pivot'))
const lockPivot=get('BatteryLockPivot')
const blades=[0,1,2].map(i=>get('Iris'+i))
const lensGlass=xpan?parts.flatMap(p=>p.children).filter(o=>o.userData.element):Array.from({length:rx1?8:t3?6:5},(_,i)=>get('Glass'+i))
const glassSpread={value:0},focusRest=lensGlass[1].position.z
const focusDrives=rx1?[0,1].map(i=>{
 const moving=[lensGlass[i+1],get('CellSlide'+i),get('Carriage'+i)]
 return {moving,rest:moving.map(o=>o.position.z),shaft:get('LeadScrew'+i)}
}):[]
const curtains=[0,1].map(i=>get('Curtain'+i))
const step=2*Math.PI/7,fStops=xpan?[4,5.6,8,11,16,22]:rx1?[2,2.8,4,5.6,8,11,16,22]:t3?[2.8,4,5.6,8,11,16]:[3.5,5.6,8,16]
const mats={}
let lamp,bulb
model.traverse(o=>{
 if(!o.isMesh)return
 const m=o.material
 mats[m.name]=m
 m.side=T.FrontSide
 o.castShadow=o.receiveShadow=!m.transparent&&m.name!=='Ink'
 if(m.name==='Bulb')bulb=o
 if(m.name==='Lamp')lamp=o
 if(m.transparent){m.depthWrite=false;m.side=T.DoubleSide;m.forceSinglePass=true}
})
const {Titanium:ti,Leather:rubber,Chrome:silver}=mats
function texture(w,h,draw){
 const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h)
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t
}
function grain(size){
 const map=texture(512,512,(ctx,w,h)=>{
 const a=ctx.createImageData(w,h)
 for(let i=0;i<a.data.length;i+=4){const n=Math.random()*255;a.data.set([n,n,n,255],i)}
 ctx.putImageData(a,0,0)})
 map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(size,size);return map
}
// Microfinish remains fixed to each part. Filter the grain when zoomed out.
for(const m of [xpan?mats.PanTitanium:rx1?mats.Magnesium:ti,rubber,silver]){
 const isGrip=m===rubber
 m.customProgramCacheKey=()=>isGrip?'pebble':'satin'
 m.onBeforeCompile=s=>{
  s.uniforms.grit={value:surface}
  s.vertexShader='varying vec3 localMM;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalMM=position;')
  s.fragmentShader='varying vec3 localMM; uniform sampler2D grit;\n'+s.fragmentShader.replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   vec2 coord=${isGrip&&rx1?'vec2(localMM.x+(localMM.z < -8.?-localMM.z:localMM.z),localMM.y)':'(localMM.xy+localMM.z*vec2(.37,.86))'};
   float stipple=texture2D(grit,coord/${isGrip?(rx1?'121.':'153.'):'24.'}).r-.5;
   ${isGrip?`vec2 cell=coord*${xpan?'vec2(1.44,1.91)':'vec2(1.53,2.98)'};
   vec2 part=fract(cell);
   float pebble=2.;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
    vec2 off=vec2(float(i),float(j));
    vec2 sampleID=(floor(cell)+off+.5)/512.;
    vec2 point=vec2(texture2D(grit,sampleID).r,texture2D(grit,sampleID+.3125).r);
    pebble=min(pebble,length(off+.13+.74*point-part));
   }
   stipple=.47*stipple+.43*(.42-smoothstep(.11,.73,pebble))*(1.-smoothstep(.19,.74,fwidth(cell.y)));`:''}
   float hairline=texture2D(grit,coord/vec2(520.,24.)).r-.5;
   roughnessFactor+=stipple*${isGrip?'.29':'.14'}+hairline*.035;
   diffuseColor.rgb*=1.+stipple*${isGrip?(rx1?'1.7':'1.32'):'.27'}+hairline*.05;`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    normal=normalize(normal+vec3(dFdx(stipple),dFdy(stipple),0.)*${isGrip?'.83':'.039'});`)
 }
}
const surface=grain(1);surface.colorSpace=T.NoColorSpace
const releaseY={value:latchRest+.51},portShade={value:1}
let skin,backPane,lcdCover
if(!rx1&&!xpan){
const finish=ti.onBeforeCompile
ti.customProgramCacheKey=()=>'titanium'
ti.onBeforeCompile=s=>{
 finish(s)
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
   vec3 reflected=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
   float angle=reflected.x+.36*reflected.y;
   float cardLight=exp(-pow(abs((angle+.39)/.092),2.));
   float fillLight=exp(-pow(abs((angle+.108)/.062),2.));
   outgoingLight*=.63+.32*cardLight+.13*fillLight+.09*reflected.y;
   outgoingLight+=vec3(.12,.096,.087)*(.95+.42*reflected.y);
   #include <opaque_fragment>`)
}
// The moving thumb shades the recessed metal track underneath it.
if(!t3)mats.ReleaseTrack.onBeforeCompile=s=>{
 finish(s)
 s.uniforms.releaseY=releaseY
 s.fragmentShader='uniform float releaseY;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
  vec2 q=abs(vec2(-localMM.z-2.73,localMM.y-releaseY)) - vec2(1.49,.49);
  float edge=length(max(q,0.))-.71;
  vec2 wall=abs(vec2(-localMM.z-2.73,localMM.y+16.31))-vec2(1.43,2.36);
  float depth=1.04-length(max(wall,0.));
  outgoingLight*=(1.-.87*exp(-max(0.,edge)*4.))*(1.-.83*exp(-max(0.,depth)*4.));
  #include <opaque_fragment>`)
}
// Soft occlusion from the deployed lens. Fade it as the lens and fascia separate.
const fascia=get('Fascia').children.find(o=>o.material===ti)
skin=fascia.material=ti.clone()
skin.customProgramCacheKey=()=>'lensSeat'
skin.onBeforeCompile=s=>{
 ti.onBeforeCompile(s)
 s.uniforms.portShade=portShade
 s.fragmentShader='uniform float portShade;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   vec2 v=abs(localMM.xy-${t3?'vec2(-3.05,-6.55)':'vec2(2.8,-.51)'})-${t3?'vec2(0.)':'vec2(12.45,7.95)'};
   float separation=max(0.,length(max(v,vec2(0.)))-${t3?19.75:2.63});
   outgoingLight*=1.-portShade*.61*exp(-separation*.81);
   #include <opaque_fragment>`)
}
}
// The pupil, LCD and indicator light change with the controls.
const counter=xpan?texture(216,216,()=>{}):null
const lcd=texture(xpan?540:rx1?960:t3?680:384,rx1?640:xpan?300:t3?230:480,()=>{})
const screen=new T.Mesh(new T.PlaneGeometry(...(xpan?[26.8,15]:rx1?[64.5,43]:t3?[22.6,7.7]:[12.76,15.73])),new T.MeshStandardMaterial({map:lcd,emissiveMap:lcd,roughness:.67,envMapIntensity:.34}))
let counterScreen
if(xpan){
 counterScreen=new T.Mesh(new T.PlaneGeometry(9.6,9.3),new T.MeshStandardMaterial({map:counter,roughness:.55}))
 counterScreen.rotation.set(-Math.PI/2,0,Math.PI)
 counterScreen.position.set(-51,31.44,-10)
 get('Counter').add(counterScreen)
 screen.position.set(77,5.44,-5.6);screen.rotation.y=Math.PI
 mats.PanTitanium.envMapIntensity=.86
 mats.Barrel.envMapIntensity=.65
 mats.Window.opacity=.21
 mats.Finder.onBeforeCompile=s=>{
  s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
   vec3 ray=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
   float glint=exp(-pow(abs((ray.x+.43*ray.y+.16)/.26),2.));
   outgoingLight+=vec3(.012,.008,.02)+vec3(.074,.043,.089)*glint;
   #include <opaque_fragment>`)
 }
 mats.Leather.color.setHex(0x2b2a2d)
 mats.Leather.roughness=.57
}else if(rx1){
 screen.position.set(13.6,-2,-15.52);screen.rotation.y=Math.PI
 screen.material.roughness=.36;screen.material.envMapIntensity=.018
 // The front and top dials share a fine circular machined finish.
 mats.TurnedDial.onBeforeCompile=s=>{
  s.vertexShader='varying vec3 radial;\n'+s.vertexShader.replace('#include <begin_vertex>',`
   #include <begin_vertex>
   radial=mat3(modelViewMatrix)*(abs(position.y)>25.?vec3(position.x,0.,position.z):vec3(position.xy,0.));`)
  s.fragmentShader='varying vec3 radial;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   float r=length(radial);
   vec3 d=radial/max(.01,r);
   float shine=pow(abs(dot(d,normalize(vec3(.74,.38,.23)))),4.);
   float toolMarks=cos(r*86.)*(1.-smoothstep(.02,.08,fwidth(r)));
   outgoingLight*=.89+.52*shine+.105*toolMarks;
   #include <opaque_fragment>`)
 }
 mats.Magnesium.envMapIntensity=.83
 mats.Anodized.envMapIntensity=.68
 mats.Leather.color.setHex(0x1b1c1e)
 mats.Lamp.color.setHex(0x210f0b)
}else{
screen.position.set(...(t3?[36.55,31.22,6.2]:[36.38,29.443,-1]));screen.rotation.x=-Math.PI/2;screen.rotation.z=Math.PI
if(!t3)mats.Coating.envMapIntensity=.19
backPane=get('BackWindowPivot').children.find(o=>o.material===(t3?mats.Smoked:mats.Window))
backPane.material=mats.Window.clone()
backPane.material.color.setHex(0x181419)
backPane.material.opacity=t3?.95:.66
backPane.material.envMapIntensity=.12
mats.FinderGlass.opacity=.078
mats.FinderGlass.envMapIntensity=.31
mats.Window.roughness=.075
mats.Window.color.setHex(0x9496a4)
mats.Window.envMapIntensity=1.35
mats.Condenser.side=T.FrontSide
mats.Condenser.envMapIntensity=.36
mats.Condenser.onBeforeCompile=s=>{
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
  vec3 r=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
  vec2 q=r.xy;
  float spot=exp(-pow(length((q-vec2(.34,.33))*vec2(16.,18.)),2.));
  float halo=exp(-pow(length((q-vec2(.34,.33))*vec2(5.,6.)),2.));
  float bounce=exp(-pow(length((q-vec2(-.066,-.126))*vec2(22.,22.)),2.));
  float edge=exp(-pow(9.*abs(q.x-.54+.06*q.y),2.));
  outgoingLight=.51*outgoingLight+smoothstep(0.,.4,r.z)*(
    vec3(1.,.97,.86)*(2.1*spot+.41*bounce)+vec3(.41,.57,.78)*(.41*halo+.19*edge));
  #include <opaque_fragment>`)
}
if(!t3)mats.Coating.onBeforeCompile=s=>{
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
  vec3 r=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
  vec2 q=r.xy;
  float u=q.x-.48*q.y;
  float card=(1.-smoothstep(.055,.081,abs(u+.265)))*(1.-smoothstep(.15,.225,abs(q.y-.11)));
  float edge=(1.-smoothstep(.018,.03,abs(u+.384)))*(1.-smoothstep(.11,.18,abs(q.y-.064)));
  float fill=(1.-smoothstep(.053,.1,abs(u-.51)))*(1.-smoothstep(.17,.28,abs(q.y+.24)));
  float glint=card*.68+edge*.49+fill*.38;
  float haze=exp(-pow(length((q-vec2(-.19,.19))*vec2(3.6,3.2)),2.));
  outgoingLight=.32*outgoingLight+vec3(.63,.82,1.)*(glint+.043*haze)*smoothstep(0.,.35,r.z);
  #include <opaque_fragment>`)
}
mats.Ocular.onBeforeCompile=s=>{
 s.vertexShader='varying vec2 ocularUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n ocularUV=(position.xy-'+(t3?'vec2(14.,24.52)':'vec2(19.79,22.93)')+')/vec2(4.8,4.1);')
 s.fragmentShader='varying vec2 ocularUV;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
  vec3 r=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
  vec2 q=ocularUV+.41*r.xy;
  float edge=smoothstep(.28,1.17,length(ocularUV));
  float band=exp(-pow((abs(q.y-.16*q.x-.42))/.54,2.));
  outgoingLight=outgoingLight*(.46+.3*q.y)+vec3(.12,.113,.091)*band+vec3(.009,.031,.026);
  outgoingLight*=1.-.59*edge;
  #include <opaque_fragment>`)
}
mats.Lamp.color.setHex(0x100e14)
mats.Prism.envMapIntensity=.7
if(t3){
 ti.color.setHex(0xc2bdb1)
 skin.color.copy(ti.color)
 mats.Prism.opacity=.25
 mats.FinderGlass.opacity=.125
 mats.Smoked.opacity=.57
 mats.Enamel.color.setHex(0x29292c)
}
mats.Window.opacity=.139
mats.Window.onBeforeCompile=s=>{
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
  vec3 r=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
  float card=exp(-pow(length((r.xy-vec2(.13,.19))*vec2(4.6,6.)),2.));
  float rim=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
  float band=exp(-pow(abs((r.y+.53-.22*r.x)/.12),2.));
  outgoingLight+=vec3(.87,.92,1.)*(1.7*card+.36*band+.28*rim);
  diffuseColor.a+=.54*card+.26*band+.17*rim;
  #include <opaque_fragment>`)
}
lcdCover=get('Display').children.find(o=>o.material===mats.Window)
lcdCover.material=mats.Window.clone()
lcdCover.material.opacity=.058
lcdCover.material.envMapIntensity=.25

}
get(xpan?'DisplayPivot':'Display').add(screen)
mats.LensGlass.opacity=.16
mats.LensGlass.envMapIntensity=.42
if(!rx1&&!xpan)mats.Bulb.onBeforeCompile=s=>{
 s.vertexShader='varying vec2 lampUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n lampUV=(position.xy-'+(t3?'vec2(37.03,21.38)':'vec2(36.,23.17)')+')/vec2(8.2,3.65);')
 s.fragmentShader='varying vec2 lampUV;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
  float rim=smoothstep(.48,1.,abs(lampUV.y));
  float reflector=.36+.32*exp(-pow(abs(lampUV.y+.26)*2.1,2.))+.47*smoothstep(.71,1.,abs(lampUV.x));
  outgoingLight*=vec3(1.,.926,.837)*reflector*(1.-.76*rim);
  #include <opaque_fragment>`)
}
if(!xpan)mats.Bulb.emissive.setScalar(1.24)
for(const [index,g] of lensGlass.entries()){
 const i=xpan?g.userData.element-1:index
 const surface=g.children[0]
 surface.renderOrder=(xpan?10:8)-i
 const m=surface.material=surface.material.clone()
 m.side=T.DoubleSide
 m.customProgramCacheKey=()=> 'glass'+(xpan?g.name:i)
 m.onBeforeCompile=s=>{
  s.uniforms.spread=glassSpread
  s.vertexShader='varying vec2 diskUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n diskUV=position.xy/'+g.userData.radius+';')
  s.fragmentShader='uniform float spread; varying vec2 diskUV;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 eye=inverseTransformDirection(normalize(vViewPosition),viewMatrix);
    vec2 q=diskUV+(eye.xy-.28)*${(.53+i*.21).toFixed(2)};
    float glint=1.-smoothstep(.035,.21,length((q-vec2(-.28,.37))*vec2(1.,2.65)));
    float reflection=1.-smoothstep(.036,.24,length((q-vec2(.24,-.45))*vec2(1.,3.1)));
    float rim=exp(-pow(abs((length(diskUV)-.84)/.074),2.));
    outgoingLight=outgoingLight*.24+vec3(.021,.042,.076)*rim+vec3(.32,.48,.6)*glint+vec3(.176,.06,.26)*reflection;
    float edge=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
    float flare=pow(max(0.,dot(normal,normalize(vec3(-.32,.64,.72)))),22.);
    vec3 coat=mix(${t3?'vec3(.009,.015,.019),vec3(.026,.028,.021)':'vec3(.009,.01,.041),vec3(.046,.017,.079)'},length(diskUV));
    outgoingLight+=coat*.32+vec3(.32,.12,.58)*glint;
    diffuseColor.a=.31+.42*glint+.29*reflection+.16*rim;
    vec3 glassColor=mix(vec3(.076,.091,.104),vec3(.139,.135,.169),normal.y*.5+.5);
    vec3 reflected=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    float strip=exp(-pow(abs((reflected.x+.4*reflected.y-.22)/.18),2.));
    if(eye.z<0.)outgoingLight=outgoingLight*.19+vec3(.012,.006,.004);
    ${t3?`if(eye.z<0.){
      outgoingLight+=vec3(.45,.33,.56)*glint+vec3(.07,.12,.08)*reflection;
      diffuseColor.a=.036+glint*.29+reflection*.13;
    }else{
      float bloom=exp(-pow(length((q-vec2(.0,-.28))*vec2(1.84,4.1)),2.));
      outgoingLight=outgoingLight*.49+vec3(.011,.016,.009)+vec3(.025,.05,.118)*bloom;
    }`:''}
    ${rx1?`
    vec2 uv=diskUV-vec2(.03,.12)+eye.xy*.47;
    float blue=exp(-pow(length((uv-vec2(-.31,.2))*vec2(2.,2.7)),2.));
    float lamp=exp(-pow(length((uv-vec2(-.26,.16))*vec2(13.,17.)),2.));
    outgoingLight=outgoingLight*.15+vec3(.001,.002,.004)+vec3(.012,.035,.041)*blue+vec3(.15,.32,.24)*lamp+rim*vec3(.018,.012,.028);
    diffuseColor.a=.48+.21*blue+.2*lamp;
    `:''}
    ${xpan?`
    float spot=exp(-pow(length((diskUV+eye.xy*.59-vec2(-.21,.23))*vec2(2.4,3.4)),2.));
    float greenReturn=exp(-pow(length((diskUV+eye.xy*.45-vec2(.18,-.09))*vec2(3.2,4.7)),2.));
    outgoingLight=outgoingLight*.32+spot*vec3(.069,.034,.061)+rim*vec3(.034,.014,.009)+greenReturn*vec3(.012,.087,.056);
    diffuseColor.a=.37+.32*glint+.16*reflection;
    `:''}
    outgoingLight=mix(outgoingLight,glassColor*(.7+.53*normal.y)+2.7*strip+flare+edge*1.34,spread);
    diffuseColor.a=mix(diffuseColor.a,min(1.,.31+edge*.83+strip*.58+smoothstep(.967,1.,length(diskUV))*.41),spread);
    #include <opaque_fragment>`)
 }
}
// Distances from the actual assembly seats, in the camera's local millimetres.
// X runs across the film, Y is vertical and +Z points towards the subject.
const [lx,ly]=xpan?[5,-9]:rx1?[7.5,0]:t3?[-3.05,-6.55]:[-.5,-1.6]
const viewQ=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(home,new T.Vector3(),camera.up))
const lensBase=new Set('Chassis PCB ControlFlex Carrier Actuator Linkage FilmGate'.split(' '))
const mechanism=new Set('Chassis BatteryCradle FilmGate GuideRails LightTunnel RewindFork DXContacts LatchReceiver HingePin FinderHousing FinderObjective PrismClip PrismHood FinderBridge FinderFlex Sprocket Takeup DriveMotor PCB FPC ControllerPCB RearPCB DisplayRibbon Wiring ControlFlex Carrier Helix Linkage Actuator Shield Transport BearingPlate AFMask AFCondenser0 AFCondenser1 Rangefinder Finder ReturnPrism FinderFrame FlashModule Xenon FlashPCB Capacitor Encoder ReleaseContact LensMount'.split(' '))
const fixedLeg=get('FlexLeg0'),movingLeg=get('FlexLeg1')
if(rx1||xpan){
 mechanism.clear()
 for(const p of parts)if(p.userData.internal)mechanism.add(p.name)
 lensBase.clear()
 if(!xpan)for(const name of ['SensorPCB','Imager','LowPass','Chassis'])lensBase.add(name)
}
if(t3)for(const p of parts)if(p.userData.system&&p.userData.system!=='shutter')mechanism.add(p.name)
if(t3)lensBase.add('LensMotor')
if(t3)for(const name of ['ShutterFlex','BarrierDrive','Assist','Meter','ModeDial','ControlDeck','Eyepiece','CartridgeSpring'])mechanism.add(name)
const identity=new T.Quaternion(),pose=new T.Quaternion(),shift=new T.Vector3()
let view='all',bare=false,portrait=false,unit=1
// Keep each subassembly together and lift it along its mounting axis.
const layers=[
 [0,47,0,'Crown'],
 [0,59,0,'DialAssembly ModeDial ShutterCap AFKey LCDPanel SlideKey Display'],
 [0,32,0,'PCB ControlDeck DisplayRibbon ReleaseContact Encoder ModeEncoder FinderBridge FinderFlex PrismClip FinderReadout'],
 [0,16,0,'Finder FinderFrame FinderHousing FinderObjective ReturnPrism PrismHood Rangefinder AFBoard AFMask AFCondenser0 AFCondenser1 FlashModule FlashPCB Xenon Eyepiece DiopterWheel'],
 [0,0,-18,'FilmGate GuideRails Sprocket'],
 [0,0,-42,'Pressure PressurePlate PadCarrier GuideClip LeafSprings DoorGuide'],
 [0,0,-72,'Rear RearKeys BackWindow CornerCap LatchRail'],
 [0,-17,0,'GearBed DriveMotor MotorFlex Transport BearingPlate'],
 [0,-31,0,'RewindTrain WindingTrain'],
 [0,t3?-46:-34,0,'Base'],
 [0,t3?-57:-46,0,'TripodSocket RewindKey BatteryLock'],
 t3?[48,0,0,'BatteryDoor']:[0,-46,0,'BatteryDoor'],
 t3?[34,0,0,'Battery']:[0,-17,0,'Battery'],
]
for(const [x,y,z,names] of layers){
 for(const name of names.split(' ')){
  const part=parts.find(p=>p.name===name)
  if(part)part.layer=new T.Vector3(x,y,z)
 }
}
for(const p of parts){
 p.center=new T.Box3().setFromObject(p,true).getCenter(new T.Vector3())
 p.optic=p.userData.lensStation!==undefined
 if(p.optic&&!p.userData.explode[1])p.center.set(lx,ly,p.center.z)
 if(rx1||xpan)p.layer=new T.Vector3(...p.userData.layer)
 else if(p.optic)p.layer=new T.Vector3(0,0,p.userData.explode[2]*.58)
 p.offset=new T.Vector3()
 p.delay=p.userData.delay
 if(rx1){
  let assembly=p
  while(assembly.userData.assembly)assembly=get(assembly.userData.assembly)
  p.delay=assembly.userData.delay
  if(['Battery','MemoryCard'].includes(p.name))p.delay=.34
  if(['Base','BatteryDoor','TripodSocket'].includes(assembly.name))p.delay=0
 }
}
function prepareLayout(){
 portrait=innerHeight>innerWidth*1.23
 bare=view==='bareFront'||view==='bareBack'
 const lens=view==='optics',core=view==='mechanics'
 main.classList.toggle('optical',lens&&(!lensOnly||targetProgress===1))
 const direction=bare?new T.Vector3(.025,.055,view==='bareFront'?1:-1):lens?new T.Vector3(1,.064,rx1?.105:xpan?.184:.365):core?new T.Vector3(xpan?.67:.46,xpan?.43:.52,1):new T.Vector3(1,xpan?.42:.54,.71)
 pose.copy(viewQ)
 if(portrait&&lens)pose.multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,1),-Math.PI/2))
 pose.multiply(new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(direction,new T.Vector3(),camera.up)).invert())
 shift.set(-lx,lens?-ly:core&&t3?-14:core||bare?0:-3,bare?0:lens?(t3?-81:-75):core?-6:-18)
 // Center the longer T3 stack with its bottom cover below the gear train.
 if(t3&&view==='all')shift.y=8
 if(xpan)shift.set(lens?-lx:0,lens?-ly:core?-5:view==='all'?(mounted===30?-52:-30):0,lens?-250:view==='all'?-149:0)
 if(rx1)shift.set(lens?-lx:0,view==='all'?7:lens?-4:0,lens?-125:core?26:bare?-7:-83)
 for(const p of parts){
  if(bare){
   p.inView=(mechanism.has(p.name)||!xpan&&p.optic)&&!(rx1&&view==='bareBack'&&['Shield','DisplayRibbon'].includes(p.name))
   p.offset.set(0,0,0)
   continue
  }
  p.inView=lens?p.optic||lensBase.has(p.name):!core||mechanism.has(p.name)
  if(!p.inView)continue
  if(rx1&&lens&&!p.optic)p.offset.set(0,0,({SensorPCB:-27,Imager:-13,LowPass:0,Chassis:13})[p.name]-p.center.z)
  else if(p.optic&&view!=='all')p.offset.set(0,rx1?p.userData.explode[1]:0,(lens?p.userData.lensStation+17:12)-p.center.z)
  else if(lens)p.offset.set(0,0,0)
  else p.offset.fromArray(p.userData.explode)
  if(core&&p.name==='BarrierDrive')p.offset.z+=26
  if(core&&xpan){
   // Leave the film path visible between the two wells. Stagger the rear decks
   // toward the cassette side and keep the motors below their respective loads.
   if(p.name==='FilmGate'||p.name==='PerforationSensor')p.offset.add(new T.Vector3(73,7,-57))
   if(p.name==='ShutterFrame')p.offset.set(13,0,-33)
   if(p.name.startsWith('Blind'))p.offset.add(new T.Vector3(27,0,-34))
   if(p.name.startsWith('MaskSide')||p.name.startsWith('FormatLink')||p.name==='FormatRails')p.offset.add(new T.Vector3(48,0,-41))
   if(p.name==='Motor0')p.offset.set(-85,-48,0)
   if(p.name==='Motor1')p.offset.set(-21,-37,38)
   if(p.name==='ChargeDrive')p.offset.set(-49,-32,37)
   if(p.name==='FrontFPC')p.offset.set(-62,14,43)
   if(p.name==='Takeup')p.offset.set(-80,0,-26)
   if(p.name==='LightBox')p.offset.z=61
  }else if(core&&!rx1)p.offset.multiplyScalar(.92)
 }
}
const line=new T.Line(new T.BufferGeometry().setFromPoints([new T.Vector3(lx,ly,xpan?79:-3),new T.Vector3(lx,ly,xpan?409:rx1?277:174)]),
 new T.LineDashedMaterial({color:0x9b9487,dashSize:1.12,gapSize:1,transparent:true,opacity:.68}))
line.computeLineDistances();scene.add(line)
const viewMenu=$('#views')
const exhibitControls=[$('section'),$('#cameraTools')]
function positionViewPill(){
 if(viewMenu.hidden)return
 const selected=viewMenu.querySelector('[aria-pressed=true]')
 viewMenu.style.setProperty('--pill-left',selected.offsetLeft+'px')
 viewMenu.style.setProperty('--pill-width',selected.offsetWidth+'px')
}
function guides(){
 const assembled=fromPark?0:motion.matches?Number(!open):1-T.MathUtils.smoothstep(progress,0,.5)
 main.style.setProperty('--assembled-ui-opacity',assembled)
 for(const element of exhibitControls)element.inert=open||progress>0
 const reveal=motion.matches?Number(open&&progress===1):T.MathUtils.smoothstep(progress,.5,1)
 const wasHidden=viewMenu.hidden
 viewMenu.hidden=lensOnly||reveal===0
 $('#mountLens').hidden=!lensOnly||!open||progress!==.5||progress!==targetProgress
 if(xpan){
  const alpha=fromPark?0:1-T.MathUtils.smoothstep(progress,0,.35)
  spareImage.hidden=!progress||!alpha
  spareImage.style.opacity=alpha
  for(const button of lensButtons){
   button.style.opacity=alpha
   button.inert=open||progress>0
   if(progress)button.hidden=!alpha
  }
 }
 viewMenu.inert=!open||progress!==1
 viewMenu.style.setProperty('--views-opacity',reveal)
 viewMenu.style.setProperty('--views-offset',12*(1-reveal)+'px')
 if(wasHidden&&!viewMenu.hidden)positionViewPill()
 line.visible=view==='optics'&&progress===1&&!inspection
 line.quaternion.copy(model.quaternion)
 line.scale.copy(model.scale);line.position.copy(model.position)
}
const exterior=new Set(['Crown','Base','Fascia','Chassis','Rear','DialAssembly','BatteryLock','TripodSocket','RewindKey','CornerCap','BackWindow','HingePin','DiopterWheel','AFGlass','AFMask','AFCondenser0','AFCondenser1','Rangefinder','VFGlass','Grip','LampBezel','Diffuser','ShutterCap','AFKey','SlideKey','LCDPanel','RearKeys','Eyepiece','BatteryDoor'])
function visibility(){
 const reveal=xpan||rx1||t3||progress>0||hinge.rotation.y>.001||doorHinge.rotation.x>.001||doorOpen||cellOpen
 for(const p of parts){
  if(xpan){
   const {focal,accessory}=p.userData
   if(lensOnly&&progress>.7&&!focal){p.visible=false;continue}
   if(accessory&&mounted!==accessory&&swap?.next!==accessory){p.visible=false;continue}
   if(focal&&focal!==mounted){p.visible=!fromPark&&!progress&&!doorOpen&&!swing&&!inspection&&(!!swap||!main.classList.contains('macro'));continue}
  }
  p.visible=inspection?p===inspection:progress===1?p.inView:reveal||p.optic||exterior.has(p.name)||(p.name==='Shield'&&extension<1)
 }
 portShade.value=extension*Math.max(0,1-progress*12)
 glassSpread.value=bare?0:T.MathUtils.smoothstep(progress,lensOnly?.55:.32,.97)
 guides()
}
const doorAngle=xpan?2.42:t3?2.52:2.04
let swing=0,doorOpen=false,cellOpen=false,inspection=null
// The second separation follows each assembly's own axis, so it remains
// coherent when the viewer orbits a selected part.
const nested=xpan?{RewindFork:['ForkPlate',1,'y',()=>5],ChargeDrive:['ChargePlate',2,'x',i=>i?7:-7]}:rx1?{Aperture:['Iris',9,'z',i=>(i-4)*3.6],Leaf:['Petal',5,'z',i=>(i-2)*5]}:t3?{
 Barrier:['Barrier',4,'z',i=>(i-1.5)*5],
 Leaf:['Petal',3,'z',i=>(i-1)*7],
 ClosingLeaf:['ClosingPetal',3,'z',i=>(i-1)*7]
}:{
 Lens:['Baffle',5,'z',i=>(i-2)*5.7],
 Spacer:['StopRing',4,'z',i=>(1.5-i)*6.8],
 RearCell:['Seat',5,'z',i=>(i-2)*7.8],
 Transport:['Pinion',8,'y',i=>i<4?5:10],
 Aperture:['Iris',3,'z',i=>-6*(3-i)],
 Leaf:['Curtain',2,'z',i=>5+i*8]
}
let detail=0,detailNodes=[]
const beforeInspection=new T.Vector3()
function separate(k){
 for(const {node,axis,rest,travel} of detailNodes)node.position[axis]=rest+travel*k
}
function inspect(part){
 separate(0);detailNodes=[];detail=0
 $('#status').hidden=true
 controls.minDistance=part?4:97
 if(rx1)camera.near=part ? .5 : 5
 if(!part){
  const dir=camera.position.clone().sub(controls.target).normalize()
  controls.target.set(0,0,0);camera.position.copy(rx1||xpan?beforeInspection:dir.multiplyScalar(355))
 }else{
  spin(false)
  beforeInspection.copy(camera.position)
  if(rx1&&part.name.startsWith('FocusMotor')){
   for(const [prefix,distance] of [['DriveCover',5],['Pickup',-6]]){
    const node=part.getObjectByName(prefix+part.name.at(-1))
    detailNodes.push({node,axis:'y',rest:node.position.y,travel:Math.sign(node.position.y)*distance})
   }
   separate(1)
  }else if(xpan&&part.name==='L'+mounted+'Iris'){
   for(let i=0;i<9;i++){
    const node=get('Blade'+mounted+'_'+i)
    detailNodes.push({node,axis:'z',rest:node.position.z,travel:(i-4)*3.2})
   }
   separate(1)
  }else if(nested[part.name]){
   const [prefix,count,axis,offset]=nested[part.name]
   for(let i=0;i<count;i++){
    const node=get(prefix+i)
    detailNodes.push({node,axis,rest:node.position[axis],travel:offset(i)})
   }
   separate(1)
  }
  model.updateMatrixWorld(true)
  const bounds=new T.Box3().setFromObject(part,true)
  separate(0)
  const dir=camera.position.clone().sub(controls.target).normalize()
  if(xpan){
   if(part.optic)dir.set(.62,.31,1).normalize().applyQuaternion(model.quaternion)
   if(part.name==='PCB'||part.name==='ControlFlex')dir.set(.06,1,.32).normalize().applyQuaternion(model.quaternion)
   if(part.name==='Fascia')dir.set(-.19,.28,-1).normalize().applyQuaternion(model.quaternion)
   if(part.name==='FrontFPC')dir.set(.04,.02,1).normalize().applyQuaternion(model.quaternion)
   if(part.name==='RewindFork')dir.set(.19,-1,.52).normalize().applyQuaternion(model.quaternion)
   if(part.name==='FinderSwitch'||part.name==='RewindIdler')dir.set(.06,1,.38).normalize().applyQuaternion(model.quaternion)
   if(part.name==='ChargeDrive')dir.set(-.81,.22,1).normalize().applyQuaternion(model.quaternion)
   if(part.name==='Blind0'||part.name==='Blind1')dir.set(.19,.09,1).normalize().applyQuaternion(model.quaternion)
   previewStart=performance.now()
  }
  if(rx1&&['PCB','SensorPCB','CardBoard'].includes(part.name))dir.set(-.12,.09,-1).normalize().applyQuaternion(model.quaternion)
  if(rx1&&part.name.startsWith('FocusMotor'))dir.set(.94,.42*Math.sign(part.center.y),-.44).normalize().applyQuaternion(model.quaternion)
  if(rx1&&part.name==='LensFlex')dir.set(.8,.31,-.61).normalize().applyQuaternion(model.quaternion)
  bounds.getCenter(controls.target)
  const size=bounds.getSize(new T.Vector3()).length()
  camera.position.copy(controls.target).addScaledVector(dir,Math.max(5,size*355*unit/Math.min(innerWidth*.84,innerHeight*.69)))
 }
 inspection=part;shadowsDirty=true
 visibility()
 controls.update();fit()
}
const shadow=document.createElement('div')
shadow.className='contact-shadow'
shadow.style.cssText='position:absolute;left:50%;transform:translate(-50%,-50%);background:radial-gradient(ellipse,#362d2342,transparent 69%);pointer-events:none'
canvas.before(shadow)
let shadowsDirty=true,open=false,targetProgress=0,progress=0,dirty=true,last=0,lensOnly=false,fromPark=false
const header=$('header')
let w,h,cx,cy,bodyScale,headerHeight,navStart,navEnd
function measure(){
 headerHeight=header.offsetHeight
 w=main.clientWidth
 h=main.matches('.exploded,.back')?innerHeight:Math.min(main.clientHeight,stage.offsetTop+stage.offsetHeight+132)
 cx=stage.offsetLeft+stage.offsetWidth/2
 cy=stage.offsetTop+stage.offsetHeight/2
 navStart=stage.offsetTop+stage.offsetHeight
 navEnd=innerHeight*(innerHeight<=620?.98:.95)-nav.offsetHeight
 bodyScale=xpan?Math.min(stage.offsetWidth/(w<=900?213:293),stage.offsetHeight/(w<=900?226:203)):rx1?Math.min(stage.offsetWidth/148,stage.offsetHeight/112):Math.min(stage.offsetWidth/126,stage.offsetHeight/99)
 renderer.setSize(w,h)
}
function fit(){
 const k=T.MathUtils.smoothstep(progress,0,.5)
 const spread=T.MathUtils.smoothstep(progress,.5,1)
 const doorFactor=rx1?T.MathUtils.smoothstep(swing,0,1):T.MathUtils.smoothstep(Math.abs(hinge.rotation.y),0,doorAngle)

 const openScale=xpan?Math.min(w/369,(h-headerHeight)/185):rx1?Math.min(w/168,(h-headerHeight)/162):Math.min(w/221,(h-headerHeight)/128)
 const [wide,high]=xpan?(bare?[207,123]:view==='all'?[664,mounted===30?427:374]:view==='optics'?[370,131]:[392,210]):rx1?(bare?[137,90]:view==='all'?[550,338]:view==='optics'?[337,176]:[323,254]):bare?[124,82]:view==='all'?(t3?[395,286]:[365,254]):view==='optics'?(t3?[229,96]:[211,90]):(t3?[278,214]:[274,159])
 const vertical=portrait&&view==='optics'
 const top=headerHeight+60,bottom=(h<620?58:Math.max(76,h*.08+50))
 const available=Math.max(100,h-top-bottom)
 const explodedScale=vertical?Math.min(w/high,available/wide):Math.min(w/wide,available/high)
 // Longer effective focal length in break mode keeps parallel assemblies readable.
 const narrow=w<=900
 const scale=fromPark?.49:1-.51*k
 const parkScale=Math.min((w-(narrow?0:126))/306,available/157)
 const layerScale=lensOnly?parkScale:Math.min(w/(xpan?415:rx1?278:244),available/(xpan?328:rx1?231:201))
 const startScale=fromPark?parkScale:T.MathUtils.lerp(bodyScale,openScale,doorFactor)
 unit=T.MathUtils.lerp(startScale,T.MathUtils.lerp(layerScale,explodedScale,spread),k)/scale
 const centered=fromPark?1:Math.max(k,doorFactor)
 const middle=T.MathUtils.lerp(cy-(xpan&&narrow?bodyScale*40:0),k>0?(h+top-bottom)/2:(h+headerHeight)/2,centered)
 const park=fromPark?1-k:lensOnly?k*(1-spread):0
 const center=T.MathUtils.lerp(cx-(xpan&&!narrow?bodyScale*48:0),w/2,centered)+(narrow?0:park*63)
 nav.style.left=T.MathUtils.lerp(cx,w/2,centered)+'px'
 if(w<=900)nav.style.setProperty('--nav-top',T.MathUtils.lerp(navStart,navEnd,k)+'px')
 shadow.style.left=center+'px'
 camera.aspect=w/h;camera.fov=T.MathUtils.radToDeg(2*Math.atan(h/(2*unit*355)))
 camera.setViewOffset(w,h,w/2-center,h/2-middle,w,h)
 const magnification=355/camera.position.distanceTo(controls.target)
 main.classList.toggle('macro',magnification>1.24)
 camera.updateProjectionMatrix()
 shadow.style.width=unit*scale*magnification*(134+100*k)+'px';shadow.style.height=unit*magnification*14+'px'
 const assembly=view==='all'&&!inspection
 shadow.style.top=middle+unit*scale*magnification*T.MathUtils.lerp(xpan?54:41,T.MathUtils.lerp(t3?89:79,107,spread),k)+'px'
 shadow.style.opacity=fromPark?.44*k:(1-k)*(1-doorFactor*.79)+(assembly?.44*k:0)
 if(k>0)shadow.style.height=unit*scale*magnification*(14+9*k)+'px'
 for(const g of parts){
  const phase=T.MathUtils.smoothstep(progress*2,g.delay,rx1?1:1-(.21-g.delay)*.62)
  g.position.copy(g.offset).multiplyScalar(spread)
  if(g.layer&&!lensOnly)g.position.addScaledVector(g.layer,phase*(1-spread))

  if(rx1||xpan)continue
  const travel=7.96*(1-T.MathUtils.smoothstep(extension,.54,1))*(1-phase)
  if(t3){
   if(g.name==='Linkage')g.position.z-=17.4*(1-T.MathUtils.smoothstep(extension,.22,1))*(1-phase)
   if(g.optic)g.position.z-=g.userData.stroke*(1-T.MathUtils.smoothstep(extension,.22,1))*(1-phase)
   continue
  }
  if(g.optic&&g.name!=='LensMount')g.position.z-=travel
  // The telescoping light trap follows the rear cell while its film-plane edge stays fixed.
  if(g.name==='LightTunnel'){
   g.scale.z=1-travel/9.07
   g.position.z-=9.82*(1-g.scale.z)
  }
 }
 model.quaternion.slerpQuaternions(identity,pose,lensOnly?spread:k)
 model.scale.setScalar(scale)
 model.position.set(0,rx1?12:-4,xpan?-48:-10).lerp(shift,spread).multiplyScalar(scale*k).applyQuaternion(model.quaternion)
 if(xpan){
  model.position.x+=doorFactor*53
  model.position.z+=doorFactor*40
  if(lensOnly&&progress)separateLens(spread)
  if(fromPark)separateLens(k)
  if(!fromPark&&!k&&!doorFactor)placeLenses(narrow,magnification)
  else if(doorFactor||fromPark||progress>=.35)for(const b of lensButtons)b.hidden=true
 }else if(rx1)model.position.y+=doorFactor*14
 else{model.position.x+=doorFactor*(t3?-42:34);model.position.z+=doorFactor*26}
 dirty=true
}
function resize(){positionViewPill();if(inspection)inspect(null);prepareLayout();shadowsDirty=true;measure();fit()}
function spin(v){controls.autoRotate=v;$('#spin').setAttribute('aria-pressed',String(v))}
const rearView=new T.Vector3(...(xpan?[-42,75,-338]:rx1?[-82,-328,-83]:t3?[-87,30,-337]:[-36,101,-315])).setLength(355)
function reset(){
 if(swap)return
 if(inspection)inspect(null)
 camera.up.set(0,1,0)
 spin(false);camera.position.copy(doorOpen?rearView:home);camera.zoom=1;controls.target.set(0,0,0);controls.update();fit()}
controls.addEventListener('change',fit)
controls.addEventListener('start',()=>spin(false))
window.addEventListener('resize',resize,{signal})
$('#reset').onclick=reset
$('#spin').onclick=()=>{if(!swap)spin(!controls.autoRotate)}
const ray=new T.Raycaster()
function setView(id){
 if(inspection)inspect(null)
 view=id
 for(const btn of document.querySelectorAll('#views button'))btn.setAttribute('aria-pressed',btn.id===id)
 positionViewPill()
 shadowsDirty=true
 prepareLayout();reset()
}
for(const btn of document.querySelectorAll('#views button')){
 btn.setAttribute('aria-pressed',btn.id===view)
 btn.onclick=()=>setView(btn.id)
}
function backControls(){
 main.classList.toggle('back',doorOpen)
 $('#detach').hidden=!xpan||doorOpen
 $('#door span').textContent=rx1?(doorOpen?'合上电池仓':'打开电池仓'):doorOpen?'合上机背':'打开机背'
 measure()
}
$('#door').onclick=()=>action('door')
$('#power').onclick=()=>action('power')
function breakTo(next){
 if(progress!==targetProgress||swap)return
 if(inspection)inspect(null)
 doorOpen=cellOpen=false
 targetProgress=next
 $('#mountLens').hidden=true
 open=targetProgress>0
 main.classList.toggle('exploded',open||fromPark)
 backControls();setView(lensOnly?'optics':'all')
 if(xpan&&!progress&&!fromPark&&open)drawLensLayer(spareImage,true)
 cancelShot();$('#status').hidden=true
 $('#break span').textContent=next===1?'ASSEMBLE':open&&!lensOnly?'BREAK':'DISASSEMBLE'
 $('#break path').setAttribute('d',targetProgress===1?'M3 3l6 6M4 9h5V4m12-1-6 6m5 0h-5V4M3 21l6-6m-5 0h5v5m12 1-6-6m5 0h-5v5':breakIcon)

}
$('#break').onclick=()=>{
 if(lensOnly&&progress===.5&&targetProgress===.5){
  lensOnly=false;fromPark=true
  progress=targetProgress=0
 }
 breakTo(targetProgress===1?0:targetProgress+.5)
}
$('#detach').onclick=()=>action('detach')
$('#mountLens').onclick=()=>breakTo(0)
const modes=['HOLD','闪光','防红眼','自拍','ISO','对焦','曝光补偿']
const values=[['锁定'],['禁闪','强制闪光','夜景人像'],['关闭','开启'],['关闭','2 s','10 s'],[25,50,100,200,400,800,1600,3200],['AF','0.45 m','0.6 m','1 m','2 m','5 m','∞'],Array.from({length:17},(_,i)=>((i-8)/2>0?'+':'')+(i-8)/2+' EV')]
const selections=[0,0,0,0,4,0,8]
let power=true,lit=false,spot=false,mode=2,stop=0,frames=0,pressed=false,busy=false
let dialAngle=0,extension=1,pressTime=0,flashTime=0,leverTime=0,leverDir=1,focusTime=0,lockTime=0
const flashModes=['自动闪光','防红眼自动闪光','禁闪','强制闪光','夜景人像']
const barrier=t3?[0,1,2,3].map(i=>get('Barrier'+i)):[]
const trap=get('LightTrap'),rearSleeve=get('RearSleeve'),leafStation=get('Leaf'),driveRing=get('DriveRing'),drum=get('Drum'),fork=get('ForkShaft')
const flexEnd=movingLeg?.position.z
let filmTravel=0
const [motorShaft,lensShaft,focusRing,wiper,brush]=['MotorSpindle','LensSpindle','FocusRing','Wiper','FocusBrush'].map(get)
const filmGears=[]
if(t3)model.traverse(o=>{if(o.userData.filmRatio)filmGears.push(o)})
const gearTrain=t3?['FocusPinion','Reducer1','Reducer2','Reducer3','Reducer4','Reducer5','Reducer6','PulleySpindle'].map(get):[]
const closing=t3?[0,1,2].map(i=>get('ClosingPetal'+i)):[]
const vanes=Array.from({length:rx1?9:t3?5:0},(_,i)=>get((rx1?'Iris':'Vane')+i))
const petals=Array.from({length:rx1?5:t3?3:0},(_,i)=>get('Petal'+i))
const battery={travel:0}
let flashMode=0,program=true
if(t3){
 values[6]=Array.from({length:13},(_,i)=>((i-6)/3).toFixed(1)+' EV');selections[6]=6
 values[5]=['AF','0.4 m','0.5 m','0.7 m','1 m','2 m','5 m','∞']
 mode=0;modes[7]='长时间曝光';values[7]=[1,2,4,8,15,30,60,120,180].map(n=>n+' s');selections[7]=0
}
const [powerLever,modeDial,compensationDial,controlWheel,rearDial,focusMode,stopDial,macroDial,flashHead,flashLower,flashUpper]=
 rx1?['PowerLever','ModeDialPivot','CompensationPivot','ControlWheel','RearDial','FocusModePivot','StopDial','MacroDial','FlashHead','FlashLower','FlashUpper'].map(get):[]
const lampSlides=rx1?parts.flatMap(p=>p.children).filter(o=>o.name.endsWith('Slide')&&o.userData.control==='flash'):[]
const lidPivots=rx1?['LinerPivot','LockSpringPivot'].map(get):[]
const knee=rx1&&get('Knee'),spring=rx1&&get('KneeSpring')
const restKnee=knee&&knee.position.clone()
const upperY=rx1&&flashUpper.position.y
const armSquared=rx1&&restKnee.distanceToSquared(flashLower.position)
function moveFlash(height){
 const a=flashLower.position,b=flashUpper.position
 for(const slide of lampSlides)slide.position.y=height
 b.y=upperY+height-32
 // Intersection of two equal-radius circles in the side elevation.
 const dy=b.y-a.y,dz=b.z-a.z
 const q=-Math.sqrt(armSquared/(dy*dy+dz*dz)-.25)
 const joint=knee.position
 joint.y=(a.y+b.y)/2+dz*q
 joint.z=(a.z+b.z)/2-dy*q
 spring.position.copy(joint)
 for(const arm of [flashLower,flashUpper]){
  const p=arm.position
  const base=arm===flashUpper?upperY:p.y
  arm.rotation.x=Math.atan2(joint.z-p.z,joint.y-p.y)-Math.atan2(restKnee.z-p.z,restKnee.y-base)
 }
 spring.rotation.x=flashLower.rotation.x
}
const rxModes=['P','A','S','M','1','2','3','视频','全景','SCN','AUTO']
const speeds=['1/30','1/60','1/125','1/250','1/500','1/1000','1/2000']
let macro=false,popup=false,ev=0,speed=2,focusAngle=0,overlay='',locked=false
if(rx1){
 mode=0;stop=3
 values[4]=['AUTO',100,200,400,800,1600,3200,6400,12800,25600]
 selections[4]=0;values[5]=['AF','DMF','MF']
}
let messageTimeout,job,gesture
function message(text){
 const msg=$('#status');msg.textContent=text;msg.hidden=false
 clearTimeout(messageTimeout);messageTimeout=setTimeout(()=>msg.hidden=true,2000)
}
// The XPan's three real GLB assemblies share a flange datum. Apply the same
// rigid transform to every optical station until the user requests a breakup.
let mounted=45,swap=null,panorama=true,formatStart=-Infinity,previewStart=-Infinity
let drive=1,evSteps=0,timerStart=null,burstHeld=false
const driveNames=['OFF · 关机','S · 单张','C · 连拍','自拍 · 10 秒']
const driveStops=get('AdvanceDial')?.userData.stops
const evLabel=()=>(evSteps>0?'+':'')+evSteps/2+' EV'
const spare=[30,90],lensButtons=[]
const lensSpecs={30:['5.6','8 组 10 片',45.5],45:['4','6 组 8 片',40],90:['4','7 组 9 片',66]}
const mount=new T.Vector3(lx,ly,23)
const panLenses=new Map()
const spareImage=xpan?document.createElement('canvas'):null
const movingImage=spareImage?.cloneNode()
function drawLensLayer(image,spares){
 // Composite each lens as a whole. Fading each glass or barrel material
 // separately would reveal all the nested parts through the exterior.
 const visible=parts.map(p=>p.visible)
 for(const p of parts)p.visible=spares?spare.includes(p.userData.focal):p.userData.focal===mounted
 renderer.render(scene,camera)
 if(image.width!==canvas.width||image.height!==canvas.height){
  image.width=canvas.width;image.height=canvas.height
  image.style.width=canvas.style.width;image.style.height=canvas.style.height
 }
 const ctx=image.getContext('2d')
 ctx.globalCompositeOperation='copy'
 ctx.drawImage(canvas,0,0)
 parts.forEach((p,i)=>p.visible=visible[i]&&(spares||!p.visible))
 if(spares)renderer.render(scene,camera)
}
if(xpan){
 for(const image of [spareImage,movingImage]){
  image.hidden=true
  image.style.pointerEvents='none'
  image.setAttribute('aria-hidden','true')
 }
 canvas.after(spareImage,movingImage)
 stop=3
 values[4]=[100,80,64,50,40,32,25,'DX',3200,2500,2000,1600,1250,1000,800,640,500,400,320,250,200,160,125]
 selections[4]=0
 for(const f of [30,45,90]){
  const groups=parts.filter(p=>p.userData.focal===f)
  panLenses.set(f,groups)
  for(const p of groups){
   if(!/Optic|Iris|Actuator|Tube|RearCell|Retainer|Helix|Stop|Name/.test(p.name))continue
   for(const o of p.children)o.restZ=o.position.z
  }
 }
 for(const [slot,f] of spare.entries()){
  const button=document.createElement('button')
  button.className='lens-choice'
  button.onclick=()=>exchange(slot)
  main.append(button);lensButtons.push(button)
 }
 lensLabels()
}
function lensLabels(){
 const [aperture,structure]=lensSpecs[mounted]
 specNodes[3].textContent='Hasselblad '+mounted+' mm F'+aperture
 specNodes[4].textContent=structure
 specNodes[5].textContent='F'+aperture+' – F22'
 for(const [i,f] of spare.entries()){
  const button=lensButtons[i]
  button.textContent=f+' mm  F'+lensSpecs[f][0]
  button.title='换上 '+button.textContent
  button.setAttribute('aria-label',button.title)
 }
}
function exchange(slot){
 if(swap||open||progress||doorOpen||swing||busy||!spare[slot])return
 spin(false)
 controls.enabled=false
 swap={slot,next:spare[slot],time:performance.now(),start:camera.quaternion.clone(),distance:camera.position.length()}
 dirty=true
}
function separateLens(spread){
 // Every part follows the same bayonet transform until the whole lens is clear.
 const at=(a,b)=>T.MathUtils.smoothstep(fromPark?.5:progress,a,b)
 const turn=at(.035,.17),pull=at(.17,.3),park=at(.3,.5)
 const q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,1),turn*Math.PI/4)
 q.slerp(new T.Quaternion().setFromEuler(new T.Euler(.15,-.93,0)),park)
 q.slerp(identity,spread)
 const offset=mount.clone().sub(mount.clone().applyQuaternion(q))
 offset.x+=151*park*(1-spread)
 offset.z+=(pull*48-park*24)*(1-spread)
 const start=new T.Vector3(-54*park,-3*park,-18*park).multiplyScalar(model.scale.x).applyQuaternion(model.quaternion)
 if(fromPark)model.position.lerp(start,1-spread)
 else model.position.copy(start).lerp(shift.clone().multiplyScalar(model.scale.x).applyQuaternion(model.quaternion),spread)
 get('LensRelease').position.z=21.8-1.23*(at(0,.035)-at(.23,.3))
 for(const p of parts){
  if(!p.optic&&!fromPark)p.position.set(-235*at(.5,.7),0,0)
  else if(p.userData.focal===mounted){
   p.position.add(offset)
   p.quaternion.copy(q)
  }
 }
}
function placeLenses(narrow,magnification){
 const smooth=(a,b)=>T.MathUtils.smoothstep(swap?.phase||0,a,b)
 const turning=smooth(.12,.26)-smooth(.84,.98)
 const lift=smooth(.26,.38)-smooth(.74,.84)
 const seatQ=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,1),turning*Math.PI/4)
 const dockQ=camera.quaternion.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(.33,-.64,0)))
 const slotX=142
 const center=stage.offsetLeft+stage.offsetWidth/2,mid=stage.offsetTop+stage.offsetHeight/2
 const dockScale=narrow?.61:.66
 for(const [i,button] of lensButtons.entries()){
  button.hidden=!!swap||magnification>1.24
  button.style.left=center+bodyScale*(narrow?(i?49:-49):slotX-48)+'px'
  button.style.top=mid+bodyScale*(narrow?88:-(i?-44:44)+33)+'px'
 }
 for(const [f,groups] of panLenses){
  const old=f===mounted,enter=f===swap?.next
  const i=old?swap?.slot:spare.indexOf(f)
  if(i===undefined){
   for(const p of groups){p.quaternion.identity();p.scale.setScalar(1);p.position.set(0,0,0)}
   continue
  }
  const blend=old?smooth(.38,.74):enter?1-smooth(.38,.74):1
  const q=seatQ.clone().slerp(dockQ,blend)
  const size=T.MathUtils.lerp(1,dockScale,blend)
  const parked=new T.Vector3(narrow?(i?49:-49):slotX,narrow?-95:(i?-44:44),-355)
  parked.applyQuaternion(camera.quaternion).add(camera.position)
  parked.add(new T.Vector3(0,0,-lensSpecs[f][2]*dockScale*.46).applyQuaternion(dockQ))
  const pos=mount.clone()
  pos.z+=lift*39
  pos.lerp(parked,blend)
  // Pass on opposite sides of the line joining the two seats.
  const arc=Math.sin(Math.PI*blend)*(old?1:-1)
  if(old||enter)pos.add(new T.Vector3(narrow?48*arc:0,narrow?(i?0:-18)*arc:41*arc,Math.abs(arc)*31).applyQuaternion(camera.quaternion))
  pos.sub(mount.clone().applyQuaternion(q).multiplyScalar(size))
  for(const p of groups){
   p.position.copy(pos);p.quaternion.copy(q);p.scale.setScalar(size)
  }
 }
 const finder=get('WideFinder')
 const travel=mounted===30?smooth(0,.31):1-smooth(.72,1)
 finder.position.set(0,Math.max(0,travel-.52)*34,-Math.min(1,travel/.52)*31)
 finder.scale.setScalar(1-.9999*T.MathUtils.smoothstep(travel,.52,1))
 finder.position.addScaledVector(new T.Vector3(31,60,0),1-finder.scale.x)
 get('LensRelease').position.z=21.8-1.23*(smooth(.07,.12)-smooth(.29,.35))
}
function panExpose(){
 const holes=panorama?14:8
 timerStart=null
 if(filmTravel+holes>288){busy=burstHeld=false;dirty=true;message('胶卷已拍完');return}
 pressed=false;busy=true;pressTime=performance.now()
 filmTravel+=holes;frames++
 display()
 message((panorama?'宽幅':'标准')+' · '+mounted+' mm · F'+fStops[stop]+(evSteps?' · '+evLabel():''))
 if(!burstHeld)job=setTimeout(()=>{busy=false;dirty=true},drive===2?1000/(panorama?2:3):840)
}
function beginBurst(){
 if(busy||doorOpen||open||progress||swap)return
 burstHeld=true
 panExpose()
}
function advanceBurst(t){
 const period=1000/(panorama?2:3),holes=panorama?14:8
 const due=Math.floor((t-pressTime)/period)
 if(due<1)return
 const shots=Math.min(due,Math.floor((288-filmTravel)/holes))
 filmTravel+=shots*holes;frames+=shots
 pressTime+=shots*period
 if(shots<due){
  busy=burstHeld=false
  message('胶卷已拍完')
 }
 display()
}
function endBurst(){
 if(!burstHeld)return
 const now=performance.now()
 advanceBurst(now)
 burstHeld=false
 job=setTimeout(()=>{busy=false;dirty=true},Math.max(0,pressTime+1000/(panorama?2:3)-now))
}
function panAction(id,dir){
 if(id==='detach'){
  if(!doorOpen&&!swing&&!busy){lensOnly=true;breakTo(.5)}
  return
 }
 if(id?.startsWith('lens'))return exchange(spare.indexOf(Number(id.slice(4))))
 if(id==='door'){
  doorOpen=!doorOpen;cancelShot()
  backControls();reset()
 }else if(doorOpen)return
 else if(id==='drive'||id==='power'){
  const next=id==='power'?(power?0:1):T.MathUtils.clamp(drive+dir,0,3)
  if(next!==drive){cancelShot();drive=next;power=drive!==0}
  message(driveNames[drive])
 }else if(id==='panEV'){
  evSteps=T.MathUtils.clamp(evSteps+dir,-4,4)
  message('曝光补偿 · '+evLabel())
 }else if(id==='light')lit=!lit
 else if(id==='format'){
  if(busy||performance.now()-formatStart<440)return
  panorama=!panorama
  formatStart=performance.now()
  message(panorama?'宽幅 · 24 × 65 mm':'标准 · 24 × 36 mm')
 }else if(id==='iso'){
  selections[4]=(selections[4]+dir+values[4].length)%values[4].length
  message('ISO '+values[4][selections[4]])
 }else if(id==='speed'){
  speed=(speed+dir+16)%16
  message('快门 · '+['A','1/1000','1/500','1/250','1/125','1/60','1/30','1/15','1/8','1/4','1/2','1','2','4','8','B'][(speed+14)%16])
 }else if(id==='aperture'){
  const start=mounted===30?1:0
  changeStop(start+(stop-start+dir+6-start)%(6-start))
 }else if(id==='focus'){
  focusAngle=T.MathUtils.clamp(focusAngle+dir*.14,0,mounted===90?1.422:1.41)
  message('手动对焦 · '+mounted+' mm')
 }else if(id==='shutter'&&power&&!busy){
  if(drive===3){
   if(filmTravel+(panorama?14:8)>288){message('胶卷已拍完');return}
   pressed=false;busy=true;timerStart=performance.now()
   message('自拍 · 10 秒')
   job=setTimeout(panExpose,10000)
  }else panExpose()
 }
 display();dirty=true
}
function panMechanisms(t,move){
 if(swap){
  swap.phase=T.MathUtils.clamp((t-swap.time)/(motion.matches?1250:2650),0,1)
  const amount=T.MathUtils.smoothstep(swap.phase,0,.12)
  camera.quaternion.slerpQuaternions(swap.start,viewQ,amount)
  camera.position.set(0,0,T.MathUtils.lerp(swap.distance,355,amount)).applyQuaternion(camera.quaternion)
  if(swap.phase===1){
   spare[swap.slot]=mounted;mounted=swap.next;swap=null
   controls.enabled=true;shadowsDirty=true
   stop=3;focusAngle=0;lensLabels()
  }
  fit()
 }
 const standard=panorama?0:1
 move(get('AdvanceDial').rotation,'y',driveStops[drive])
 move(get('EVWheel').rotation,'y',-evSteps*Math.PI/9)
 const iso=selections[4]
 move(get('IsoDial').rotation,'z',(iso<7?iso:iso===7?7.5:iso+1)*Math.PI/12)
 move(get('SpeedDial').rotation,'y',(speed-2)*Math.PI/8)
 // Fig. 28, rear view: clockwise from three o'clock (standard) to five (P).
 const switching=t-formatStart
 const turn=T.MathUtils.smoothstep(switching,65,365)
 const format=standard+(1-2*standard)*(1-turn)
 get('FormatLock').position.z=-4.03+.37*(T.MathUtils.smoothstep(switching,0,65)-T.MathUtils.smoothstep(switching,365,440))
 get('FormatDial').rotation.z=-format*Math.PI/3
 get('FormatCam').rotation.z=get('FormatDial').rotation.z
 // Pin in the curved top slot drives the twin ocular carriage.
 const crank=get('FinderArm1')
 move(crank.rotation,'y',mounted===90?-2*Math.atan(6.75/8.25):0)
 get('Magnifier').position.x=47.25-6.75*Math.cos(crank.rotation.y)-8.25*Math.sin(crank.rotation.y)
 move(get('CamLever').rotation,'y',focusAngle*.061)
 move(get('Mirror0').rotation,'y',.79-focusAngle*.009)
 for(const s of [-1,1]){
  const arm=get('FormatArm'+s)
  arm.rotation.z=-s*format*2*Math.atan(7.25/27)
  // The pin describes an arc inside a vertical slot. Only its X travel moves the mask.
  get('MaskPivot'+s).position.x=lx+s*(32.75+7.25*Math.cos(arm.rotation.z))+27*Math.sin(arm.rotation.z)
 }
 for(let i=0;i<2;i++)move(get('FrameMask'+i).position,'x',11+(i?1:-1)*(standard*2.5+(mounted===90?1.8:0)))
 for(const i of [0,2])move(get('FinderArm'+i).rotation,'y',mounted===90?.18:0)
 for(const [f,groups] of panLenses){
  const aperture=f===mounted?stop:3
  move(get('Stop'+f).rotation,'z',(3-aperture)*.236)
  move(get('Focus'+f).rotation,'z',f===mounted?focusAngle:0)
  move(get('Nut'+f).rotation,'z',f===mounted?focusAngle:0)
  // Translate the keyed carrier by the lead of the modelled helicoid.
  const extension=get('L'+f+'Helix').userData.lead*get('Nut'+f).rotation.z/(2*Math.PI)
  for(const p of groups)for(const o of p.children){
   if(o.restZ!==undefined)o.position.z=o.restZ+extension*(1-T.MathUtils.smoothstep(progress,.5,1))
  }
  move(get('Actuator'+f).rotation,'z',(aperture-3)*.009)
  for(let i=0;i<9;i++)move(get('Blade'+f+'_'+i).rotation,'z',(aperture-3)*.078)
 }
 if(burstHeld)advanceBurst(t)
 const countdown=timerStart!==null
 const ms=t-timerStart
 const on=countdown&&(ms<7000||Math.floor(ms/250)%2===0)
 mats.Lamp.emissive.setHex(on?0xff2703:0)
 const elapsed=busy&&!countdown?(t-pressTime)*(drive===2?(panorama?1.68:2.52):1):1000
 const at=(a,b)=>T.MathUtils.smoothstep(elapsed,a,b)
 move(shutter.position,'y',37-(elapsed<140?1:pressed?.6:0),38)
 const elapsedPreview=t-previewStart
 for(let i=0;i<2;i++){
  let stride=i?at(0,115)-at(290,415):at(120,230)-at(435,545)
  if(inspection?.name==='Blind'+i){
   // Slow down the same vertical blade travel for inspection.
   stride=T.MathUtils.smoothstep(elapsedPreview,250,1200)-T.MathUtils.smoothstep(elapsedPreview,1750,2700)
   if(elapsedPreview<2700)dirty=shadowsDirty=true
  }
  for(let j=0;j<4;j++)get('Blind'+i+'Blade'+j).position.y=ly+(j-1.5)*6.1+stride*((i?1:-1)*16-(j-1.5)*5.72)
 }
 // TX-1 §2.4: move three perforations between format centres. On
 // returning to standard, overshoot then approach from the feed direction.
 const change=T.MathUtils.smoothstep(t-formatStart,0,440)
 const compensation=panorama?3*(change-1):-4*T.MathUtils.smoothstep(change,0,.71)+T.MathUtils.smoothstep(change,.71,1)
 if(change<1)dirty=true
 const holes=filmTravel+compensation-(busy&&!countdown?(panorama?14:8)*(1-at(540,830)):0)
 get('Drum').rotation.y=-holes*.41
 const forkPreview=inspection?.name==='RewindFork'?T.MathUtils.smoothstep(elapsedPreview,180,3100):0
 if(inspection?.name==='RewindFork'&&forkPreview<1)dirty=shadowsDirty=true
 const rewind=-holes*.42+forkPreview*Math.PI*2
 get('ForkShaft').rotation.y=rewind
 get('ForkPinion').rotation.y=-rewind*36/17
 get('ForkIdler').rotation.y=rewind*36/17
 get('MotorShaft0').rotation.y=-holes*.41
 // Keep the pair meshed as the plates slide off. Accumulate completed strokes so
 // that a second exposure starts at the preceding tooth phase.
 const inspecting=inspection?.name==='ChargeDrive'
 const preview=inspecting?T.MathUtils.smoothstep(elapsedPreview,250,3200):0
 if(inspecting&&preview<1)dirty=shadowsDirty=true
 const cycle=busy&&!countdown?(at(0,120)+at(425,545))*.5-1:0
 const charge=2*Math.PI*(frames+cycle+preview)
 get('MotorShaft1').rotation.x=charge
 get('ChargeWhite').rotation.x=charge
 get('ChargeBlack').rotation.x=-charge*12/22
 if(busy)dirty=shadowsDirty=true
}

function display(){
 $('#power span').textContent=power?'关机':'开机'
 const c=lcd.image.getContext('2d')
 if(xpan){
  const top=counter.image.getContext('2d')
  for(const ctx of [top,c]){
   ctx.fillStyle=lit&&power?'#a5efc3':'#8b9c95';ctx.fillRect(0,0,540,300)
   ctx.fillStyle='#11191a';ctx.font='bold 62px monospace'
  }
  if(power){
   top.fillText(panorama?'P':'',12,67)
   top.font='bold 146px monospace';top.fillText(String(Math.max(0,Math.floor((288-filmTravel)/(panorama?14:8)))).padStart(2,'0'),21,196)
   c.fillText('ISO',28,79);c.font='112px monospace';c.fillText(String(values[4][selections[4]]),198,116)
   c.lineWidth=8;c.strokeRect(34,223,78,30);c.fillRect(45,233,56,11);c.strokeRect(195,154,311,108)
   if(drive===3){
    c.beginPath();c.arc(72,163,29,0,2*Math.PI);c.moveTo(72,163);c.lineTo(56,145);c.stroke()
   }
  }
  counter.needsUpdate=lcd.needsUpdate=dirty=true
  return
 }
 if(rx1){
  c.fillStyle='#101114';c.fillRect(0,0,960,640)
  if(power){
   // GIG_5220 and DSC2454: compact inverted badges, narrow readouts,
   // and a separate dark exposure strip underneath the live view.
   c.fillStyle='#25272a';c.fillRect(0,0,960,570)
   c.strokeStyle='#ffffff31';c.lineWidth=2
   for(let i=1;i<3;i++){
    c.strokeRect(i*320,0,1,570);c.strokeRect(0,i*190,960,1)
   }
   function readout(s,x,y,size=36,color='#fafafa',width=150){
    c.font='400 '+size+'px "Arial Narrow", Arial, sans-serif'
    c.fillStyle=color
    c.fillText(s,x,y,width)
   }
   function badge(s,x,y,width){
    c.fillStyle='#e1e4e9';c.fillRect(x,y,width,34)
    readout(s,x+4,y+29,31,'#17191c',width-8)
   }
   readout(rxModes[mode],24,66,54,'white',99)
   c.strokeStyle='#f6f6f6';c.lineWidth=3
   c.strokeRect(132,14,47,31);c.fillStyle='#efefef';c.fillRect(141,20,29,18)
   readout(String(frames).padStart(3,'0'),188,44,34)
   badge('3:2',276,12,49);readout('24M RAW+J',333,43,35,'white',171)
   readout('60i',528,42,34);badge('FH',589,12,48)
   c.strokeRect(850,15,74,28);c.fillStyle='white';c.fillRect(856,21,54,16);c.fillRect(926,22,5,13)
   badge(values[5][selections[5]],24,126,68)
   c.strokeRect(24,184,68,39);readout('[  ]',38,214,33)
   if(macro)badge('MACRO',35,466,103)
   if(locked)readout('AEL',820,543)
   if(popup){
    c.fillStyle='#fff';c.beginPath()
    for(const [x,y] of [[41,78],[54,78],[45,91],[58,91],[34,116],[41,99],[31,99]])c.lineTo(x,y)
    c.fill()
   }
   c.strokeStyle=pressed&&selections[5]!==2?'#74e79b':'#e6e6e6';c.lineWidth=3
   c.strokeRect(427,262,106,69)
   const active='#ff9344'
   readout(speeds[speed],70,621,43,mode===2||mode===3?active:'white',142)
   readout('F'+fStops[stop].toFixed(fStops[stop]<10?1:0),297,621,44,mode===1?active:'white',104)
   badge(mode===3?'M.M.':'±',470,586,46)
   readout((ev===0?'±':ev>0?'+':'−')+Math.abs(ev/3).toFixed(1),525,621,42)
   readout('ISO '+values[4][selections[4]],711,621,39,'white',201)
   if(overlay){
    c.fillStyle='#101114ed';c.fillRect(120,208,720,200)
    c.textAlign='center';c.fillStyle='#ff8e3f';c.fillText(overlay,480,320);c.textAlign='start'
   }
  }
  screen.material.emissive.setScalar(power?.83:0)
  lcd.needsUpdate=dirty=true;return
 }
 const value=values[mode][selections[mode]]
 if(t3){
  c.fillStyle='#96a99c';c.fillRect(0,0,680,230)
  if(power){
   c.fillStyle=c.strokeStyle='#263f48';c.lineWidth=7
   const path=(points,fill=false)=>{
    c.beginPath()
    for(const [x,y] of points)c.lineTo(x,y)
    if(fill)c.fill();else c.stroke()
   }
   c.lineJoin='round'
   path([[75,23],[99,23],[84,56],[109,56],[90,91],[104,91],[70,129],[68,88],[78,88],[85,69],[57,69]],true)
   if(flashMode<2||flashMode===4){c.font='52px Arial';c.fillText('AUTO',153,54)}
   if(flashMode===1||flashMode===4){
    c.beginPath();c.moveTo(162,98);c.bezierCurveTo(189,53,230,53,256,98);c.bezierCurveTo(230,137,189,137,162,98);c.stroke()
    c.beginPath();c.arc(209,97,15,0,Math.PI*2);c.fill()
   }else if(flashMode===2){
    c.beginPath();c.arc(81,76,58,0,Math.PI*2);c.stroke();path([[39,35],[123,117]])
   }
   if(flashMode===4){
    c.save();c.translate(66,83);c.scale(.61,.64)
    path([[183,82],[193,101],[216,104],[199,119],[203,141],[183,131],[164,141],[167,119],[151,104],[174,101]],true)
    c.beginPath();c.arc(231,165,15,0,Math.PI*2);c.fill()
    path([[199,206],[203,190],[219,182],[243,182],[259,190],[263,206]],true);c.restore()
   }
   c.strokeRect(35,169,130,45);c.fillRect(21,180,14,23)
   for(let i=0;i<2;i++)path([[45+i*56,204],[55+i*56,179],[101+i*56,179],[91+i*56,204]],true)
   c.font='bold 42px Arial'
   if(mode===3){
    c.beginPath();c.arc(315,183,27,0,Math.PI*2);c.stroke()
    path([[302,158],[315,183],[345,148]])
   }
   const setting=mode===7?'LT '+value:mode===5&&selections[5]?'MF '+value:mode?value:spot?'AFL':''
   c.fillText(setting,mode===3?359:281,203,mode===3?114:313)
   c.beginPath();c.roundRect(461,18,209,142,9);c.stroke()
   // Inclined segmented counter, independent of installed fonts.
   for(const [i,n] of [...String(frames).padStart(2,'0')].entries()){
    c.save();c.translate(491+i*92,36);c.transform(1,0,-.094,1,0,0)
    const bits=[63,6,91,79,102,109,125,7,127,111][Number(n)]
    for(const [j,[u,v,vertical]] of [[5,0,0],[55,4,1],[55,56,1],[5,104,0],[0,56,1],[0,4,1],[5,52,0]].entries()){
     if(!(bits&(1<<j)))continue
     c.save();c.translate(u,v);if(vertical)c.rotate(Math.PI/2)
     path([[0,0],[7,-6],[38,-6],[45,0],[38,6],[7,6]],true);c.restore()
    }
    c.restore()
   }
  }
  lcd.needsUpdate=dirty=true
  return
 }
 const base=power&&lit?'#a6e1bf':'#98aaa7'
 const polarizer=c.createRadialGradient(182,210,35,192,240,305)
 polarizer.addColorStop(0,base);polarizer.addColorStop(.69,lit?'#99d8b6':'#90a39e');polarizer.addColorStop(1,lit?'#699579':'#627572')
 c.fillStyle=polarizer;c.fillRect(0,0,384,480)
 if(power){
  const ink=lit?'#122f27':'#374d58'
  c.fillStyle=c.strokeStyle=ink;c.lineWidth=8;c.lineJoin='round';c.lineCap='round';c.textAlign='center'
  function path(d,fill=false){const p=new Path2D(d);if(fill)c.fill(p);else c.stroke(p)}
  function dot(x,y,r){c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()}
  function label(text,x,y,size){c.font='bold '+size+'px Arial';c.fillText(text,x,y)}
  // Full-segment backlight demonstration. Each symbol shares the ordinary readout.
  if(lit){
   path('M96 30h102v30H96z M96 38H85v14h11')
   path('M166 30h32v30h-50Z',true)
  }
  if(lit||selections[3]||!frames){
   path('M267 57A36 36 0 1 0 324 49 M296 77l-27 -31')
   dot(296,35,9)
  }
  if(lit||selections[1]===2){
   c.beginPath();c.roundRect(29,77,96,85,6);c.fill();c.fillStyle=base
   dot(64,119,15)
   path('M35 157Q36 139 55 139L63 145L70 139Q89 139 91 157Z M100 81L106 98H124L109 109L115 126L100 115L85 126L91 109L76 98H94Z',true)
   c.fillStyle=ink
  }
  if(lit||selections[1])path('M170 99H188L176 130H206L191 157H211L177 189L165 157H176L183 137H156Z',true)
  if(lit||selections[2]){
   path('M245 154Q296 95 346 154Q296 215 245 154Z')
   dot(296,154,21);c.fillStyle=base;dot(296,154,9);c.fillStyle=ink
  }
  if(lit||mode===6||selections[6]!==8){
   path('M36 252V185H104M113 194V261H45M52 224H96M74 204V243')
  }
  if(lit||spot){c.lineWidth=3;path('M139 201H220V261H139Z');label('Tv',180,251,56)}
  if(lit||mode===4)label('ISO',286,250,62)
  const digits=['abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg']
  let readout=String(frames)
  const manual=mode===5&&selections[5]>0
  if(mode===4)readout=String(value)
  if(mode===3&&selections[3])readout=String([0,2,10][selections[3]])
  if(mode===6)readout=String((selections[6]-8)/2)
  if(manual)readout=value.split(' ')[0]
  if(lit)readout='8.888'
  const count=readout.replace('.','')
  const units=lit||manual&&readout!=='∞'
  if(readout==='∞')label('∞',183,365,99)
  else for(let i=0;i<count.length;i++){
   const short=i===3&&units,dx=lit?104+i*68:164+(i-(count.length-1)/2)*69
   c.save();c.translate(dx,282);c.transform(1,0,-.106,1,5,0)
   if(readout.indexOf('.')===i+1)c.fillRect(55,78,12,12)
   for(const id of count[i]==='-'?'g':digits[+count[i]]){
    if(short&&'cde'.includes(id))continue
    const [x,y,rot]=({a:[0,0,0],b:[43,0,1],c:[43,43,1],d:[0,86,0],e:[0,43,1],f:[0,0,1],g:[0,43,0]})[id]
    c.save();c.translate(x,y);if(rot)c.rotate(Math.PI/2)
    path('M2 0L10 -6H33L41 0L33 6H10Z',true);c.restore()
   }
   c.restore()
  }
  if(units){c.font='italic bold 54px Arial';c.fillText('m',322,373)}
  if(lit){
   c.lineWidth=7;path('M74 371H48A24 24 0 1 1 74 347Z');dot(50,347,11)
   for(let i=0;i<3;i++)c.fillRect(84+i*44,387,36,8)
  }
  if(lit||selections[5])label('M.FOCUS',191,452,56)
 }
 lcd.needsUpdate=true
 screen.material.emissive.setHex(power&&lit?0x69dfad:0);screen.material.emissiveMap=lcd
 dirty=true
}
function changeStop(next){
 stop=(next+fStops.length)%fStops.length
 shadowsDirty=true
 message('光圈  F'+fStops[stop]);display()
}
function setMode(i){
 const next=(i+7)%7
 dialAngle+=(i-mode)*step;mode=next;lockTime=performance.now()+190
 message(modes[mode]+' · '+values[mode][selections[mode]]);display()
}
function select(dir){
 leverDir=dir;leverTime=performance.now()+185
 if(!mode){message('HOLD 已锁定 · 先转动功能拨盘');return}
 const n=values[mode].length
 selections[mode]=(selections[mode]+dir+n)%n
 message(modes[mode]+' · '+values[mode][selections[mode]]);display()
}
function focusPress(){
 if(!power||open||busy||pressed||doorOpen)return
 pressed=true;focusTime=performance.now()+240
 if(xpan)return
 if(rx1)display()
 message(rx1?(selections[5]===2?'手动对焦':'已锁定对焦'):selections[5]?'手动对焦 · '+values[5][selections[5]]:'AF · 已锁定对焦')
}
function cancelShot(){
 clearTimeout(job);pressed=busy=false;flashTime=pressTime=focusTime=0
 if(xpan){timerStart=null;burstHeld=false;dirty=true;return}
 lamp.material.emissive.setHex(0);bulb.material.emissive.setScalar(1.24);$('#flare').hidden=true;dirty=true
}
function shoot(){
 if(busy||!power||open)return
 pressed=false;busy=true
 const timer=[0,2,10][selections[3]],pre=selections[2]&&selections[1] ? .6 : 0
 const until=performance.now()+(timer+pre)*1000
 function expose(){
  if(!power||open)return
  const remaining=until-performance.now()
  if(remaining>0){
   lamp.material.emissive.setHex(Math.floor(remaining/180)%2?0xff3903:0x450600)
   message(remaining>pre*1000?'自拍倒计时 · '+Math.ceil(remaining/1000)+' s':'防红眼预闪')
   dirty=true;job=setTimeout(expose,100);return
  }
  lamp.material.emissive.setHex(0)
  pressTime=performance.now()+190
  if(rx1?popup:selections[1]){
   flashTime=performance.now()+175;bulb.material.emissive.setHex(0xffffff).multiplyScalar(6)
   const p=bulb.getWorldPosition(new T.Vector3()).project(camera)
   $('#flare').style.background='radial-gradient(circle at '+(p.x+1)*50+'% '+(1-p.y)*50+'%,#fff 1%,#fff9 10%,#fff0 37%)'
   $('#flare').hidden=false
  }
  if(t3)filmTravel+=38
  frames++;message(rx1?'已拍摄 '+frames+' 张 · F'+fStops[stop]+' · '+speeds[speed]+' s':'已曝光  '+String(frames).padStart(2,'0')+' / 36 · '+(t3&&program?'P':'F'+fStops[stop])+' · '+(t3?flashModes[flashMode]:values[1][selections[1]]))
  selections[3]=0;display()
  job=setTimeout(()=>{busy=false;if(!rx1&&frames>=36){filmTravel=frames=0;display()}},450)
 }
 expose()
}
function action(id,dir=1){
 if(open||progress||swap)return
 if(xpan){panAction(id,dir);return}
 if(rx1){
  overlay=''
  if(id==='battery'||id==='door'){
   cancelShot();doorOpen=!doorOpen
   if(doorOpen)power=false
   backControls();reset()
   message(doorOpen?'电池仓打开 · 已断电':'电池仓已锁定')
  }else if(doorOpen){message('请先合上电池仓');return}
  else if(id==='power'){cancelShot();power=!power;message(power?'已开机':'已关机')}
  else if(id==='flash'){popup=!popup;message(popup?'闪光灯已弹起':'闪光灯已收起')}
  else if(!power){message('已关机 · 请先打开电源');return}
  else if(busy)return
  else switch(id){
   case 'shutter':shoot();break
   case 'dial':mode=(mode+dir+rxModes.length)%rxModes.length;dialAngle+=dir*2*Math.PI/rxModes.length;message('拍摄模式 · '+rxModes[mode]);break
   case 'ev':ev=T.MathUtils.clamp(ev+dir,-9,9);message('曝光补偿 · '+(ev/3).toFixed(1)+' EV');break
   case 'speed':speed=(speed+dir+speeds.length)%speeds.length;message('快门 · '+speeds[speed]+' s');break
   case 'aperture':changeStop(stop+dir);return
   case 'macro':macro=!macro;message(macro?'微距 · 0.2 – 0.35 m':'标准 · 0.3 m – ∞');break
   case 'af':selections[5]=(selections[5]+dir+3)%3;message('对焦 · '+values[5][selections[5]]);break
   case 'focus':
    if(!selections[5]){message('请先将拨盘切换到 DMF 或 MF');break}
    focusAngle+=dir*.23;message(values[5][selections[5]]+' · 手动对焦');break
   case 'ael':locked=!locked;message(locked?'曝光已锁定':'曝光锁定解除');break
   case 'iso':case 'selector':selections[4]=(selections[4]+dir+values[4].length)%values[4].length;message('ISO · '+values[4][selections[4]]);break
   case 'mode':overlay='Fn     ISO '+values[4][selections[4]]+'     '+values[5][selections[5]];break
   case 'menu':overlay='MENU    /    3:2    24M    RAW + JPEG';break
   case 'play':overlay=frames?'DSC '+String(frames).padStart(5,'0'):'暂无影像';break
   case 'delete':if(frames)frames--;message('剩余 '+frames+' 张');break
   case 'ok':message('返回拍摄画面');break
   case 'movie':overlay='MOVIE    /    AVCHD';break
  }
  display();return
 }
 if(id==='door'||id==='battery'){
  if(camera.position.distanceTo(controls.target)<350){camera.position.setLength(355);fit()}
  cancelShot()
  if(id==='door'){
   doorOpen=!doorOpen
   backControls();reset()
   message(doorOpen?'机背已打开':'机背已锁定')
  }else{
   cellOpen=!cellOpen
   if(cellOpen){power=false;lit=false}
   message(cellOpen?'电池仓打开 · 已断电':'电池盖已锁定')
  }
  display();return
 }
 if(cellOpen){message('请先合上电池盖');return}
 if(t3&&id==='dial'&&!busy){
  const current=power?(program?1:stop+2):0
  const index=(current+dir+8)%8
  power=index>0;program=index===1;stop=Math.max(0,index-2)
  message(!power?'关机 · 镜头收回':program?'P · 程序曝光':'光圈优先 · F'+fStops[stop])
  display();return
 }
 if(id==='power'){
  cancelShot();power=!power;lit=false;if(t3){program=true;stop=0}
  message(power?'开机 · 镜头伸出':'关机 · 镜头收回');display();return
 }
 if(!power){message('已关机 · 请先打开电源');return}
 if(busy&&!['light','flash','lamp'].includes(id))return
 if(t3&&id!=='shutter'&&id!=='rewind'){
  if(id==='mode'){
   mode=({0:6,6:3,3:7,7:5,5:0})[mode]
   message(mode?modes[mode]+' · '+values[mode][selections[mode]]:'拍摄模式')
  }else if(id==='flash'){
   flashMode=(flashMode+1)%5;selections[1]=flashMode===4?2:flashMode===3?1:0
   selections[2]=Number(flashMode===1||flashMode===4);message(flashModes[flashMode])
  }else if(id==='af'){spot=!spot;message(spot?'AFL · 已锁定':'AFL · 已释放')}
  else if(id==='selector'){dialAngle+=dir*.28;if(mode)select(dir);else message('请先按 MODE 选择模式')}
  display();return
 }
 switch(id){
 case 'rewind': filmTravel=frames=0;message('计数已复位');break
 case 'shutter': if(doorOpen){pressed=false;message('请合上机背')}else shoot();break
 case 'aperture':changeStop(stop+dir);break
 case 'release':case 'dial':setMode(mode+dir);break
 case 'selector':select(dir);break
 case 'lamp':case 'flash':{
  const index=id==='flash'?1:2
  selections[index]=(selections[index]+1)%values[index].length
  message(modes[index]+' · '+values[index][selections[index]]);break
 }
 case 'diopter': diopter.rotation.z+=dir*Math.PI/6;message('目镜屈光度调节');break
 case 'af': selections[5]=0;message('AF · 自动对焦');break
 case 'spot':spot=!spot;message(spot?'点测光':'分区测光');break
 case 'light':lit=!lit;message(lit?'顶屏背光开启':'顶屏背光关闭');break
 }
 display()
}
function hitTest(e,pick){
 const x=e.clientX,y=e.clientY-canvas.getBoundingClientRect().top
 ray.setFromCamera(new T.Vector2(x/w*2-1,1-y/h*2),camera)
 const hit=ray.intersectObjects(parts.filter(p=>p.visible))[0]
 let obj=hit?.object
 while(obj&&obj!==model){
  if(xpan&&!progress){
   if(obj.name==='Advance'){
    const local=model.worldToLocal(hit.point.clone())
    const dx=-68-local.x,dz=local.z+1
    if(local.y<36)return 'drive'
    if(dz<0){
     const angle=Math.atan2(dx,-dz)
     if(pick)pick.target=driveStops.reduce((i,a,j)=>Math.abs(angle-a)<Math.abs(angle-driveStops[i])?j:i,0)
     return 'drive'
    }
    if(pick)pick.target=Math.round(Math.atan2(dx,dz)*9/Math.PI)
    return 'panEV'
   }
   const f=obj.userData.focal||obj.parent?.userData.focal
   if(f&&f!==mounted)return 'lens'+f
   if((f===mounted||obj.name==='LensRelease')&&!doorOpen&&!swing&&!obj.userData.control)return 'detach'
  }
  if(!progress&&obj.userData.control&&(obj.userData.control!=='door'||obj===latch||doorOpen))return obj.userData.control
  if((progress===1||lensOnly&&progress===.5)&&obj.parent===model)return obj
  obj=obj.parent
 }
 // A click through the clear bore also selects a retainer or shutter.
 if(view==='optics'&&progress===1&&!inspection){
  let best=Infinity,title
  for(const p of parts){
   if(!p.visible||!p.optic)continue
   const v=p.localToWorld(p.center.clone()).project(camera)
   const dx=(v.x+1)*w/2-x,dy=(1-v.y)*h/2-y
   const distance=Math.hypot(dx,dy)
   if(distance<Math.max(14,unit*model.scale.x*4.2)&&distance<best){best=distance;title=p}
  }
  return title
 }
}
function updateCursor(e){
 if(e.buttons||gesture)return
 const id=hitTest(e)
 canvas.style.cursor=id?(open?(inspection?'zoom-out':'zoom-in'):'pointer'):'grab'
}
function finishGesture(e){
 if(!gesture||gesture.pointer!==e.pointerId)return
 const {id,moved,travel,burst,target}=gesture;gesture=null;controls.enabled=true;pressed=false
 if(burst){endBurst();return}
 if(id==='drive'||id==='panEV'){
  if(!moved&&e.type==='pointerup')action(id,target===undefined?0:target-(id==='drive'?drive:evSteps))
  return
 }
 if(rx1&&id==='shutter')display()
 if(e.type==='pointerup'&&(!moved||travel>=.8))action(xpan&&(id==='aperture'||id==='focus')?'detach':id)
}
canvas.addEventListener('pointerdown',e=>{
 if(e.button!==0||open||progress||swap||gesture||!e.isPrimary)return
 const pick={}
 const id=hitTest(e,pick)
 if(!id||id==='detach')return
 spin(false);controls.enabled=false
 gesture={id,x:e.clientX,y:e.clientY,pointer:e.pointerId,moved:false}
 if(id==='drive'||id==='panEV'){
  // Project the left-to-right direction of the rear top view into the current orbit.
  const a=model.localToWorld(new T.Vector3(-68,36,-1)).project(camera)
  const b=model.localToWorld(new T.Vector3(-69,36,-1)).project(camera)
  const axis=new T.Vector2((b.x-a.x)*w/2,(a.y-b.y)*h/2)
  gesture.pitch=T.MathUtils.clamp(axis.length()*(id==='drive'?4.6:2.1),8,46)
  gesture.tangent=axis.normalize()
  gesture.initial=id==='drive'?drive:evSteps
  gesture.target=pick.target
 }
 if((id==='door'||rx1&&id==='battery')&&!doorOpen){
  const a=latch.localToWorld(new T.Vector3()).project(camera)
  const b=latch.localToWorld(rx1?new T.Vector3(latchTravel,0,0):new T.Vector3(0,-latchTravel,0)).project(camera)
  gesture.axis=new T.Vector2((b.x-a.x)*w/2,(a.y-b.y)*h/2)
 }
 canvas.setPointerCapture(e.pointerId)
 if(id==='shutter'){
  if(xpan&&drive===2){gesture.burst=true;beginBurst()}
  else focusPress()
 }
},{capture:true,signal})
canvas.onpointermove=e=>{
 if(!gesture){updateCursor(e);return}
 if(gesture.pointer!==e.pointerId)return
 const {x,y,id}=gesture,dx=e.clientX-x,dy=e.clientY-y
 if(gesture.tangent){
  const delta=dx*gesture.tangent.x+dy*gesture.tangent.y
  const steps=Math.round(delta/gesture.pitch)
  if(Math.hypot(dx,dy)>4)gesture.moved=true
  const next=gesture.initial+steps
  const change=next-(id==='drive'?drive:evSteps)
  if(change)action(id,change)
  return
 }
 if(gesture.axis){
  const axis=gesture.axis
  gesture.travel=T.MathUtils.clamp((dx*axis.x+dy*axis.y)/Math.max(1,axis.lengthSq()),0,1)
  if(Math.hypot(dx,dy)>5)gesture.moved=true
  if(rx1)latch.position.x=latchRest+latchTravel*gesture.travel
  else latch.position.y=latchRest-latchTravel*gesture.travel
  shadowsDirty=dirty=true
  return
 }
 if(!['aperture','dial','selector','ev','focus','speed','af','macro'].includes(id)){
  if(Math.hypot(dx,dy)>16){gesture.moved=true;pressed=false}return
 }
 let delta=Math.abs(dx)>Math.abs(dy)?dx:dy
 if(id==='selector'&&!t3&&!rx1&&!xpan){
  const a=slider.localToWorld(new T.Vector3()).project(camera)
  const b=slider.localToWorld(new T.Vector3(1,0,0)).project(camera)
  const axis=new T.Vector2((b.x-a.x)*w,(a.y-b.y)*h).normalize()
  delta=axis.x*dx+axis.y*dy
 }
 if(Math.abs(delta)<(id==='selector'?10:21))return
 const dir=Math.sign(delta)
 if(!xpan&&id==='aperture'&&power&&!busy)changeStop(T.MathUtils.clamp(stop+dir,0,fStops.length-1))
 else action(id,dir)
 Object.assign(gesture,{x:e.clientX,y:e.clientY,moved:true})
}
canvas.onpointerup=finishGesture;canvas.onpointercancel=finishGesture;canvas.onlostpointercapture=finishGesture
let pickStart
canvas.addEventListener('pointerdown',e=>{
 pickStart=(progress===1||lensOnly&&progress===.5||xpan&&!progress&&!gesture)&&e.isPrimary&&e.button===0?[e.clientX,e.clientY]:null
},{signal})
canvas.onclick=e=>{
 if(!pickStart||progress!==targetProgress||Math.hypot(e.clientX-pickStart[0],e.clientY-pickStart[1])>5)return
 const part=hitTest(e)
 if(!progress){if(part==='detach')action(part);return}
 if(progress===.5){if(lensOnly&&part?.optic)breakTo(1);return}
 if(inspection||part)inspect(inspection?null:part)
}
window.addEventListener('keydown',e=>{
 if(e.repeat||e.target.tagName==='BUTTON')return
 if(e.code==='Space'){
  e.preventDefault()
  if(xpan&&drive===2)beginBurst()
  else action('shutter')
 }
 if(e.key==='ArrowRight'||e.key==='ArrowLeft')action('selector',e.key==='ArrowRight'?1:-1)
},{signal})
if(xpan){
 window.addEventListener('keyup',e=>{if(e.code==='Space')endBurst()},{signal})
 window.addEventListener('blur',endBurst,{signal})
}
function mechanisms(t,dt){
 if(detailNodes.length&&detail<1){
  detail=Math.min(1,detail+dt/.8)
  separate(T.MathUtils.smoothstep(detail,0,1))
  dirty=true;shadowsDirty=detail===1
 }
 function move(obj,key,target,speed=16){
  if(obj[key]===target)return
  shadowsDirty=true
  obj[key]=Math.abs(obj[key]-target)<.0008?target:T.MathUtils.damp(obj[key],target,speed,dt)
  dirty=true
 }
 if(rx1){
  if(swing!==Number(doorOpen)){
   swing=T.MathUtils.clamp(swing+(doorOpen?1:-1)*dt/.9,0,1)
   doorHinge.rotation.z=1.72*T.MathUtils.smoothstep(swing,.16,1)
   for(const pivot of lidPivots)pivot.rotation.z=doorHinge.rotation.z
   shadowsDirty=true;fit()
  }
  if(!gesture?.axis)move(latch.position,'x',latchRest+(doorOpen?latchTravel:0))
  move(powerLever.rotation,'y',power?0:T.MathUtils.degToRad(28))
  move(modeDial.rotation,'y',dialAngle)
  move(compensationDial.rotation,'y',T.MathUtils.degToRad(ev*16))
  move(controlWheel.rotation,'z',selections[4]*.22)
  move(rearDial.rotation,'y',speed*.21)
  move(focusMode.rotation,'z',focusMode.userData.stops[selections[5]])
  move(stopDial.rotation,'z',(stop-3)*.185)
  move(macroDial.rotation,'z',macro?.57:0)
  move(focusRing.rotation,'z',focusAngle)
  move(flashHead.position,'y',popup&&!open?50:32,12)
  moveFlash(flashHead.position.y)
  move(shutter.position,'y',t<pressTime?-.69:pressed?-.31:0,42)
  // Illustrative focus travel, with one revolution per modelled screw pitch.
  const focusTravel=open?0:selections[5]!==2&&(pressed||t<focusTime)?1:Math.tanh(focusAngle)
  for(const [i,{moving,rest,shaft}] of focusDrives.entries()){
   move(moving[0].position,'z',rest[0]+focusTravel*(i?-.12:.15))
   const dz=moving[0].position.z-rest[0]
   for(let j=1;j<moving.length;j++)moving[j].position.z=rest[j]+dz
   shaft.rotation.z=-dz*2*Math.PI*15/18.1
  }
  for(const v of vanes)move(v.rotation,'z',.6*(1-2/fStops[stop]))
  for(const v of petals)move(v.rotation,'z',t<pressTime?.75:-.17,55)
  if(flashTime&&t>flashTime){flashTime=0;bulb.material.emissive.setScalar(1.24);$('#flare').hidden=true;dirty=true}
  return
 }
 if(swing!==Number(doorOpen)){
  swing=T.MathUtils.clamp(swing+(doorOpen?1:-1)*dt/1.12,0,1)
  hinge.rotation.y=(t3?-1:1)*doorAngle*T.MathUtils.smoothstep(swing,0,1)
  shadowsDirty=true
  for(const pivot of rearPivots)pivot.rotation.y=hinge.rotation.y
  fit()
 }
 if(!gesture?.axis)move(latch.position,'y',latchRest-(doorOpen?latchTravel:0))
 if(xpan){panMechanisms(t,move);return}
 releaseY.value=latch.position.y+.51
 const wanted=power||open?1:0
 if(extension!==wanted){
  shadowsDirty=true
  extension=T.MathUtils.clamp(extension+(wanted?1:-1)*dt*1.4,0,1);fit()
 }
 if(t3){
  const cap=get('BatteryCap')
  move(battery,'travel',cellOpen?1:0,5)
  cap.rotation.x=1.02*T.MathUtils.smoothstep(battery.travel,0,.24)
  cap.position.x=36*T.MathUtils.smoothstep(battery.travel,.24,1)
  diskCell.position.x=27*T.MathUtils.smoothstep(battery.travel,.32,1)
  move(dial.rotation,'y',(!power?-1:program?0:stop+1)*Math.PI*26/180)
  move(get('ModeWheel').rotation,'y',dialAngle)
  const k=T.MathUtils.smoothstep(extension,0,.22)
  for(const b of barrier)b.rotation.z=b.userData.opening*k
  driveRing.rotation.z=.16*k
  rearSleeve.position.z=-1.94*(1-T.MathUtils.smoothstep(extension,.22,.48))
  trap.position.z=-5.65+rearSleeve.position.z
  const travel=leafStation.userData.stroke*(1-T.MathUtils.smoothstep(extension,.22,1))
  trap.scale.z=(9.86-travel-trap.position.z)/15.51
  // The shutter connector follows its optical station. Keep both legs the same length.
  movingLeg.position.z=flexEnd-travel
  const fold=Math.acos((movingLeg.position.z-fixedLeg.position.z)/(2*fixedLeg.userData.span))
  fixedLeg.rotation.y=fold
  movingLeg.rotation.y=-fold
  wiper.rotation.y=dial.rotation.y
  const advance=t<pressTime?Math.max(0,filmTravel-38):filmTravel
  move(drum.rotation,'y',-advance/6.65,12)
  move(fork.rotation,'y',-advance/10,12)
  for(const wheel of filmGears)wheel.rotation.y=fork.rotation.y*wheel.userData.filmRatio
  motorShaft.rotation.z=-6*fork.rotation.y
  focusRing.rotation.z=2.19*T.MathUtils.smoothstep(extension,.22,1)
  lensShaft.rotation.z=8*focusRing.rotation.z
  for(const wheel of gearTrain)wheel.rotation.z=focusRing.rotation.z*wheel.userData.driveRatio
  brush.position.z=-9.11*(1-focusRing.rotation.z/2.19)
  // One bank opens, the other closes. Cock the first before releasing the second.
  const shot=pressTime?t-pressTime+190:-1
  const split=open&&!bare&&!inspection
  const aOpen=shot>=0&&shot<285
  const bClosed=shot>=190&&shot<370
  for(const [i,b] of petals.entries()){
   const a=(i+.5)*2*Math.PI/3
   const first=split?3.4:aOpen?7.46:0
   const second=split?3.4:bClosed?0:7.46
   move(b.position,'x',first*Math.cos(a),64)
   move(b.position,'y',first*Math.sin(a),64)
   move(closing[i].position,'x',second*Math.cos(a+Math.PI/3),64)
   move(closing[i].position,'y',second*Math.sin(a+Math.PI/3),64)
  }
  for(const [i,v] of vanes.entries()){
   const r=split?2.8:Math.max(0,7.14*2.8/fStops[stop]-1.27)
   move(v.position,'x',r*Math.cos(i*Math.PI*2/5),36)
   move(v.position,'y',r*Math.sin(i*Math.PI*2/5),36)
  }
 }else{
  move(doorHinge.rotation,'x',cellOpen?1.75:0,10)
  lockPivot.rotation.x=doorHinge.rotation.x
  move(diskCell.position,'y',cellOpen?-15:0,7)
  const k=T.MathUtils.smoothstep(extension,0,.54)
  cover.rotation.z=Math.PI/2*k
  cover.position.set(2.4+25.76*k,-3.4*k-6*Math.sin(Math.PI*k),-1.05*k)

  lever.rotation.z=T.MathUtils.damp(lever.rotation.z,-stop*.218,17,dt)
  if(Math.abs(lever.rotation.z+stop*.218)>.0001)dirty=true
  move(dial.rotation,'y',dialAngle)
  move(release.position,'y',t<lockTime?-.42:0,30)
  move(slider.position,'x',t<leverTime?leverDir*1.28:0,32)
  for(const [i,b] of blades.entries())move(b.rotation,'z',open&&!bare ? -.39+i*.43 : stop===i+1?0:1.27+i*.12)
  for(const [index,half] of curtains.entries())move(half.position,'x',(index?1:-1)*(t<pressTime?0:open&&!bare?2.28:5.2),52)
 }
 // The TC-1 cap stays above the fixed dark rim throughout both press stages.
 move(shutter.position,'y',t<pressTime?(t3?-.64:-.34):pressed?(t3?-.35:-.18):0,42)

 if(!t3)move(lensGlass[1].position,'z',focusRest+(pressed||t<focusTime?.078:0))
 if(flashTime&&t>flashTime){flashTime=0;bulb.material.emissive.setScalar(1.24);$('#flare').hidden=true;dirty=true}
}
display()
function exhibit(){
 reset()
 spin(!motion.matches)
}
exhibitActive=exhibit
backControls();resize();exhibit()
dispose=()=>{
 $('#detach').hidden=$('#mountLens').hidden=true
 spareImage?.remove()
 movingImage?.remove()
 for(const button of lensButtons)button.remove()
 counter?.dispose();counterScreen?.material.dispose();counterScreen?.geometry.dispose()
 events.abort();controls.dispose();shadow.remove();scene.remove(model,line)
 line.geometry.dispose();line.material.dispose()
 clearTimeout(messageTimeout);cancelShot()
 main.classList.remove('back','exploded','optical','macro')
 $('#views').hidden=$('#status').hidden=true
 main.style.removeProperty('--assembled-ui-opacity')
 for(const element of exhibitControls)element.inert=false
 $('#break span').textContent='DISASSEMBLE'
 $('#break path').setAttribute('d',breakIcon)
 canvas.style.cursor=''
 new Set([...resources.values(),screen.material,skin,backPane?.material,lcdCover?.material,...lensGlass.map(g=>g.children[0].material)]).forEach(m=>m?.dispose())
 surface.dispose();lcd.dispose();screen.geometry.dispose()
}
function frame(t){
 if(signal.aborted)return
 const dt=last?(t-last)/1000:1/60;last=t
 if(progress!==targetProgress&&!swing){
  const stepTime=Math.min(.1,dt)
  progress=open?Math.min(targetProgress,progress+stepTime/2.2):Math.max(0,progress-stepTime/1.44)
  if(fromPark&&!progress){
   fromPark=false;lensOnly=open=true
   progress=targetProgress=.5
   setView('optics')
  }else if(lensOnly&&!progress){lensOnly=false;setView('all')}
  shadowsDirty=progress===targetProgress
  fit()
 }
 mechanisms(t,dt)
 controls.update(Math.min(.1,dt))
 if(dirty){
  const moving=!!swap||progress!==targetProgress||detail>0&&detail<1||swing>0&&swing<1||extension>0&&extension<1
  renderer.shadowMap.enabled=innerWidth>750&&!moving
  if(shadowsDirty&&!moving){renderer.shadowMap.needsUpdate=true;shadowsDirty=false}
  visibility()
  if(xpan){
   movingImage.hidden=!fromPark||progress<=0||progress>=.5
   if(!movingImage.hidden){
    movingImage.style.opacity=T.MathUtils.smoothstep(Math.abs(progress-.25),0,.25)
    drawLensLayer(movingImage,false)
   }
  }
  renderer.render(scene,camera)
  onFirstRender?.();onFirstRender=null
  dirty=false
 }
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)


}
}
start().catch(error=>{
 console.error(error)
 document.querySelector('#loading span').textContent='模型加载失败，请使用支持 WebGL 2 的新版浏览器'
 document.querySelector('#loading progress').hidden=true
 document.querySelector('canvas').setAttribute('aria-busy','false')
})
