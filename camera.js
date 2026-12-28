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
const shelfResize=new ResizeObserver(()=>{
 const fits=collection.scrollWidth<=collection.parentElement.clientWidth
 prev.hidden=next.hidden=fits
 updateArrows()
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
 t3:['<i></i>CONTAX &nbsp; / &nbsp; 2001','T3','康泰时 · 35 mm 袖珍胶片相机','Sonnar T* 35 mm F2.8','4 组 6 片','F2.8 – F16','16 s – 1/1200 s（P）','钛金属外壳','105 × 63 × 30.5 mm','230 g（不含电池）']
}
const homes={tc1:new T.Vector3(75,86,337).setLength(355),t3:new T.Vector3(149,110,313).setLength(355)}
const models={}

renderer.setSize(184,136)
camera.aspect=184/136;camera.fov=14;camera.updateProjectionMatrix()
await Promise.all(['tc1','t3'].map(async id=>{
 const el=$(id==='t3'?'#asset-t3':'#asset')
 const packed=Uint8Array.fromBase64?Uint8Array.fromBase64(el.textContent):decode64(el.textContent)
 el.textContent=''
 const stream=new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))
 const {scene:asset}=await new GLTFLoader().parseAsync(await new Response(stream).arrayBuffer(),'')
 const model=models[id]=asset.getObjectByName(id.toUpperCase())
 camera.position.copy(homes[id]);camera.lookAt(0,0,0)
 model.scale.setScalar(1);scene.add(model)
 renderer.render(scene,camera)
 $('#'+id+' img').src=canvas.toDataURL('image/webp')
 scene.remove(model)
}))
const breakIcon=$('#break path').getAttribute('d')
let active,dispose,exhibitActive
function selectModel(){
 const id=location.hash==='#t3'?'t3':'tc1'
 if(active===id){exhibitActive();return}
 dispose?.()
 active=id
 const item=$('#'+id)
 collection.querySelector('[aria-current]')?.removeAttribute('aria-current')
 item.setAttribute('aria-current','true')
 collection.scrollLeft=item.offsetLeft-collection.offsetLeft+(item.offsetWidth-collection.clientWidth)/2
 document.title=item.textContent+' · Break The Camera 相机博物馆'
 canvas.setAttribute('aria-label',item.textContent+' 交互模型')
 specNodes.forEach((el,i)=>el.innerHTML=specs[id][i])
 show(id)
}
collection.onclick=e=>{
 const item=e.target.closest('button')
 if(!item)return
 if(active===item.id)exhibitActive()
 else location.hash=item.id
}
window.addEventListener('hashchange',selectModel)
selectModel()
function show(id){
const t3=id==='t3',model=models[id].clone(),home=homes[id]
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
const get=name=>model.getObjectByName(name)
const parts=model.children
const [hinge,latch,doorHinge,diskCell,cover,lever,dial,release,slider,shutter,diopter]=
 ['Hinge','Latch','BatteryHinge','Cell','Cover','Lever','Dial','Release','Slider','Shutter','Diopter'].map(get)
const latchRest=latch.position.y,latchTravel=latch.userData.stroke
const rearPivots=parts.flatMap(p=>p.children).filter(o=>o.userData.control==='door'&&o.name.endsWith('Pivot'))
const lockPivot=get('BatteryLockPivot')
const blades=[0,1,2].map(i=>get('Iris'+i))
const lensGlass=Array.from({length:t3?6:5},(_,i)=>get('Glass'+i))
const glassSpread={value:0},focusRest=lensGlass[1].position.z
const curtains=[0,1].map(i=>get('Curtain'+i))
const step=2*Math.PI/7,fStops=t3?[2.8,4,5.6,8,11,16]:[3.5,5.6,8,16]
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
for(const m of [ti,rubber,silver]){
 const isGrip=m===rubber
 m.customProgramCacheKey=()=>isGrip?'pebble':'satin'
 m.onBeforeCompile=s=>{
  s.uniforms.grit={value:surface}
  s.vertexShader='varying vec3 localMM;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalMM=position;')
  s.fragmentShader='varying vec3 localMM; uniform sampler2D grit;\n'+s.fragmentShader.replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   vec2 coord=(localMM.xy+localMM.z*vec2(.37,.86));
   float stipple=texture2D(grit,coord/${isGrip?'153.':'24.'}).r-.5;
   ${isGrip?`vec2 cell=coord*vec2(1.53,2.98);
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
   diffuseColor.rgb*=1.+stipple*${isGrip?'1.32':'.27'}+hairline*.05;`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    normal=normalize(normal+vec3(dFdx(stipple),dFdy(stipple),0.)*${isGrip?'.83':'.039'});`)
 }
}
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
const releaseY={value:latchRest+.51}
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
const portShade={value:1}
const fascia=get('Fascia').children.find(o=>o.material===ti)
const skin=fascia.material=ti.clone()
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
const surface=grain(1);surface.colorSpace=T.NoColorSpace
// The pupil, LCD and indicator light change with the controls.
const lcd=texture(t3?680:384,t3?230:480,()=>{})
const screen=new T.Mesh(new T.PlaneGeometry(...(t3?[22.6,7.7]:[12.76,15.73])),new T.MeshStandardMaterial({map:lcd,emissiveMap:lcd,roughness:.67,envMapIntensity:.34}))
screen.position.set(...(t3?[36.55,31.22,6.2]:[36.38,29.443,-1]));screen.rotation.x=-Math.PI/2;screen.rotation.z=Math.PI
get('Display').add(screen)
if(!t3)mats.Coating.envMapIntensity=.19
const backPane=get('BackWindowPivot').children.find(o=>o.material===(t3?mats.Smoked:mats.Window))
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
const lcdCover=get('Display').children.find(o=>o.material===mats.Window)
lcdCover.material=mats.Window.clone()
lcdCover.material.opacity=.058
lcdCover.material.envMapIntensity=.25

mats.LensGlass.opacity=.16
mats.LensGlass.envMapIntensity=.42
mats.Bulb.onBeforeCompile=s=>{
 s.vertexShader='varying vec2 lampUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n lampUV=(position.xy-'+(t3?'vec2(37.03,21.38)':'vec2(36.,23.17)')+')/vec2(8.2,3.65);')
 s.fragmentShader='varying vec2 lampUV;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
  float rim=smoothstep(.48,1.,abs(lampUV.y));
  float reflector=.36+.32*exp(-pow(abs(lampUV.y+.26)*2.1,2.))+.47*smoothstep(.71,1.,abs(lampUV.x));
  outgoingLight*=vec3(1.,.926,.837)*reflector*(1.-.76*rim);
  #include <opaque_fragment>`)
}
mats.Bulb.emissive.setScalar(1.24)
for(const [i,g] of lensGlass.entries()){
 const surface=g.children[0]
 surface.renderOrder=8-i
 const m=surface.material=surface.material.clone()
 m.side=T.DoubleSide
 m.customProgramCacheKey=()=> 'glass'+i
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
    outgoingLight=mix(outgoingLight,glassColor*(.7+.53*normal.y)+2.7*strip+flare+edge*1.34,spread);
    diffuseColor.a=mix(diffuseColor.a,min(1.,.31+edge*.83+strip*.58+smoothstep(.967,1.,length(diskUV))*.41),spread);
    #include <opaque_fragment>`)
 }
}
// Distances from the actual assembly seats, in the camera's local millimetres.
// X runs across the film, Y is vertical and +Z points towards the subject.
const [lx,ly]=t3?[-3.05,-6.55]:[-.5,-1.6]
const viewQ=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(home,new T.Vector3(),camera.up))
const lensBase=new Set('Chassis PCB ControlFlex Carrier Actuator Linkage FilmGate'.split(' '))
const mechanism=new Set('Chassis BatteryCradle FilmGate GuideRails LightTunnel RewindFork DXContacts LatchReceiver HingePin FinderHousing FinderObjective PrismClip PrismHood FinderBridge FinderFlex Sprocket Takeup DriveMotor PCB FPC ControllerPCB RearPCB DisplayRibbon Wiring ControlFlex Carrier Helix Linkage Actuator Shield Transport BearingPlate AFMask AFCondenser0 AFCondenser1 Rangefinder Finder ReturnPrism FinderFrame FlashModule Xenon FlashPCB Capacitor Encoder ReleaseContact LensMount'.split(' '))
$('#circuits').hidden=$('#transport').hidden=!t3
const fixedLeg=get('FlexLeg0'),movingLeg=get('FlexLeg1')
const shutterGroup=parts.filter(p=>p.name==='Leaf'||p.userData.system==='shutter')
if(t3)for(const p of parts)if(p.userData.system&&p.userData.system!=='shutter')mechanism.add(p.name)
$('#wellView').textContent=t3?'片仓特写':'片仓仰视'
if(t3)lensBase.add('LensMotor')
if(t3)for(const name of ['ShutterFlex','BarrierDrive','Assist','Meter','ModeDial','ControlDeck','Eyepiece','CartridgeSpring'])mechanism.add(name)
const identity=new T.Quaternion(),pose=new T.Quaternion(),shift=new T.Vector3()
let view='all',closeStudy=false,bare=false,portrait=false,unit=1
for(const p of parts){
 p.center=new T.Box3().setFromObject(p,true).getCenter(new T.Vector3())
 p.optic=p.userData.lensStation!==undefined
 if(p.optic)p.center.set(lx,ly,p.center.z)
 p.offset=new T.Vector3()
 p.delay=p.userData.delay
}
function prepareLayout(){
 portrait=innerHeight>innerWidth*1.23
 main.classList.toggle('vertical',portrait)
 const circuits=view==='circuits'
 const transport=view==='transport',bottom=view==='bottom'
 bare=bottom||transport||circuits||view==='bareFront'||view==='bareBack'
 const lens=view==='optics',core=view==='mechanics'
 main.classList.toggle('optical',lens)
 const direction=bottom?new T.Vector3(0,-1,.29):closeStudy?circuits?new T.Vector3(.04,1,.44):new T.Vector3(-.24,.21,1):transport?new T.Vector3(.17,-.39,1):circuits?new T.Vector3(-.14,.87,1):bare?new T.Vector3(.025,.055,view==='bareFront'?1:-1):lens?new T.Vector3(1,.064,.365):core?new T.Vector3(.46,.52,1):new T.Vector3(1,.54,.71)
 pose.copy(viewQ)
 if(portrait&&lens)pose.multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,1),-Math.PI/2))
 pose.multiply(new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(direction,new T.Vector3(),camera.up)).invert())
 shift.set(-lx,lens?-ly:core&&t3?-14:core||bare?0:-3,bare?0:lens?(t3?-81:-75):core?-6:-18)
 // Center the longer T3 stack with its bottom cover below the gear train.
 if(t3&&view==='all')shift.y=8
 if(bottom)shift.set(0,28,0)
 if(closeStudy)shift.set(...(circuits?[1,-15,0]:[-5.6,6.55,-9]))
 for(const p of parts){
  if(bare){
   const group=p.userData.system
   if(bottom)p.inView=group==='bottom'||p.name==='TripodSocket'||p.name==='RewindFork'
   else if(closeStudy&&circuits)p.inView=['PCB','ShutterFlex'].includes(p.name)
   else if(closeStudy)p.inView=p.optic||(group==='focus'&&p.name!=='Linkage')
   else if(transport)p.inView=['transport','focus','bottom'].includes(group)||['Takeup','Sprocket','RewindFork','TripodSocket'].includes(p.name)
   else if(circuits)p.inView=shutterGroup.includes(p)||['DXContacts','DriveMotor','MotorFlex','LensMotor'].includes(p.name)||group==='electrical'||!!p.userData.estimated&&!['transport','focus','sensors'].includes(group)
   else p.inView=mechanism.has(p.name)||p.optic
   p.offset.set(0,0,0)
   continue
  }
  p.inView=lens?p.optic||lensBase.has(p.name):!core||mechanism.has(p.name)
  if(!p.inView)continue
  if(p.optic&&view!=='all')p.offset.set(0,0,(lens?p.userData.lensStation+17:12)-p.center.z)
  else if(lens)p.offset.set(0,0,0)
  else p.offset.fromArray(p.userData.explode)
  if(core&&p.name==='BarrierDrive')p.offset.z+=26
  if(core)p.offset.multiplyScalar(.92)
 }
}
const line=new T.Line(new T.BufferGeometry().setFromPoints([new T.Vector3(lx,ly,-3),new T.Vector3(lx,ly,174)]),
 new T.LineDashedMaterial({color:0x9b9487,dashSize:1.12,gapSize:1,transparent:true,opacity:.68}))
line.computeLineDistances();scene.add(line)
function guides(){
 $('#views').hidden=!open||progress!==1
 $('#sectionButton').hidden=view!=='optics'||!open||progress!==1||!!inspection
 const study=['circuits','transport','bottom'].includes(view)
 $('#demo').hidden=!study||progress!==1||!open||!!inspection
 $('#studyNote').hidden=$('#studyTools').hidden=$('#demo').hidden
 if(closeStudy&&view==='circuits')$('#demo').hidden=true
 line.visible=view==='optics'&&progress===1&&!inspection
 line.quaternion.copy(model.quaternion)
 line.scale.copy(model.scale);line.position.copy(model.position)
}
const exterior=new Set(['Crown','Base','Fascia','Chassis','Rear','DialAssembly','BatteryLock','TripodSocket','RewindKey','CornerCap','BackWindow','HingePin','DiopterWheel','AFGlass','AFMask','AFCondenser0','AFCondenser1','Rangefinder','VFGlass','Grip','LampBezel','Diffuser','ShutterCap','AFKey','SlideKey','LCDPanel','RearKeys','Eyepiece','BatteryDoor'])
function visibility(){
 if(t3)fixedLeg.visible=movingLeg.visible=!!inspection||!closeStudy||view!=='circuits'
 const reveal=t3||progress>0||hinge.rotation.y>.001||doorHinge.rotation.x>.001||doorOpen||cellOpen
 for(const p of parts){
  p.visible=inspection?p===inspection:progress===1?p.inView:reveal||p.optic||exterior.has(p.name)||(p.name==='Shield'&&extension<1)
 }
 portShade.value=extension*Math.max(0,1-progress*12)
 glassSpread.value=bare?0:T.MathUtils.smoothstep(progress,.32,.97)
 guides()
}
const doorAngle=t3?2.52:2.04
let swing=0,doorOpen=false,cellOpen=false,inspection=null
// The second separation follows each assembly's own axis, so it remains
// coherent when the viewer orbits a selected part.
const nested=t3?{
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
function separate(k){
 for(const {node,axis,rest,travel} of detailNodes)node.position[axis]=rest+travel*k
}
function inspect(part){
 separate(0);detailNodes=[];detail=0
 $('#status').hidden=true
 controls.minDistance=part?4:97
 if(!part){
  const dir=camera.position.clone().sub(controls.target).normalize()
  controls.target.set(0,0,0);camera.position.copy(dir.multiplyScalar(355))
 }else{
  spin(false)
  if(nested[part.name]){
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
  bounds.getCenter(controls.target)
  const size=bounds.getSize(new T.Vector3()).length()
  camera.position.copy(controls.target).addScaledVector(dir,Math.max(5,size*355*unit/Math.min(innerWidth*.84,innerHeight*.69)))
 }
 inspection=part;shadowsDirty=true
 visibility()
 controls.update();fit()
}
const shadow=document.createElement('div')
shadow.style.cssText='position:absolute;left:50%;transform:translate(-50%,-50%);background:radial-gradient(ellipse,#362d2342,transparent 69%);pointer-events:none'
canvas.before(shadow)
let shadowsDirty=true,open=false,progress=0,dirty=true,last=0
let w,h,cx,cy,bodyScale
function measure(){
 w=main.clientWidth
 h=main.matches('.exploded,.back')?innerHeight:Math.min(main.clientHeight,stage.offsetTop+stage.offsetHeight+132)
 cx=stage.offsetLeft+stage.offsetWidth/2
 cy=stage.offsetTop+stage.offsetHeight/2
 bodyScale=Math.min(stage.offsetWidth/126,stage.offsetHeight/99)
 renderer.setSize(w,h)
}
function fit(){
 const k=progress*progress*(3-2*progress)
 const doorFactor=T.MathUtils.smoothstep(Math.abs(hinge.rotation.y),0,doorAngle)

 const openScale=Math.min(w/221,h/128)
 const [wide,high]=view==='bottom'?[110,46]:closeStudy?(view==='circuits'?[46,36]:[71,65]):view==='transport'?[106,84]:bare?[124,82]:view==='all'?(t3?[395,286]:[365,254]):view==='optics'?(t3?[229,96]:[211,90]):(t3?[278,214]:[274,159])
 const vertical=portrait&&view==='optics'
 const available=Math.max(120,h-(h<620?102:w<850?262:201))
 const explodedScale=vertical?Math.min(w/high,available/wide):Math.min(w/wide,available/high)
 // Longer effective focal length in break mode keeps parallel assemblies readable.
 const scale=1-.51*k
 unit=T.MathUtils.lerp(T.MathUtils.lerp(bodyScale,openScale,doorFactor),explodedScale,k)/scale
 const centered=Math.max(k,doorFactor)
 const middle=T.MathUtils.lerp(cy,h*(.476-.026*doorFactor),centered)
 const center=T.MathUtils.lerp(cx,w/2,centered)
 shadow.style.left=center+'px' 
 camera.aspect=w/h;camera.fov=T.MathUtils.radToDeg(2*Math.atan(h/(2*unit*355)))
 camera.setViewOffset(w,h,w/2-center,h/2-middle,w,h)
 const magnification=355/camera.position.distanceTo(controls.target)
 main.classList.toggle('macro',magnification>1.24)
 camera.updateProjectionMatrix()
 shadow.style.width=unit*scale*magnification*(134+100*k)+'px';shadow.style.height=unit*magnification*14+'px'
 const assembly=view==='all'&&!inspection
 shadow.style.top=middle+unit*scale*magnification*T.MathUtils.lerp(41,107,k)+'px'
 shadow.style.opacity=(1-k)*(1-doorFactor*.79)+(assembly?.44*k:0)
 if(k>0)shadow.style.height=unit*scale*magnification*(14+9*k)+'px'
 for(const g of parts){
  const phase=T.MathUtils.smoothstep(progress,g.delay,1-(.21-g.delay)*.62)
  g.position.copy(g.offset).multiplyScalar(phase)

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
 model.quaternion.slerpQuaternions(identity,pose,k)
 model.scale.setScalar(scale)
 model.position.copy(shift).multiplyScalar(scale*k).applyQuaternion(model.quaternion)
 model.position.x+=doorFactor*(t3?-42:34);model.position.z+=doorFactor*26
 dirty=true
}
function resize(){if(inspection)inspect(null);prepareLayout();shadowsDirty=true;measure();fit()}
function spin(v){controls.autoRotate=v;$('#spin').setAttribute('aria-pressed',String(v))}
// Use the meridians exported with each actual glass mesh. The scale is
// shared across the two axes and cemented pairs meet without an air gap.
const sectionDialog=$('#sectionDialog')
$('#sectionButton').onclick=()=>{
 spin(false)
 const svg=$('#meridian')
 svg.replaceChildren()
 const el=(tag,attrs,text)=>{
  const o=document.createElementNS(svg.namespaceURI,tag)
  for(const [k,v] of Object.entries(attrs))o.setAttribute(k,v)
  if(text)o.textContent=text
  svg.appendChild(o)
 }
 const pt=(z,r)=>t3?[320+r*21,275+(22-z)*21]:[325+(9.5-z)*25,270-r*25]
 const line=(z,r,z2,r2,color,width,dash='')=>{
  const [x1,y1]=pt(z,r),[x2,y2]=pt(z2,r2)
  el('line',{x1,y1,x2,y2,stroke:color,'stroke-width':width,'stroke-dasharray':dash})
 }
 const label=(x,y,s,fill='#374856')=>el('text',{x,y,fill,'font-size':16,'text-anchor':'middle'},s)
 for(const [i,glass] of lensGlass.entries()){
  const data=glass.userData.section,points=[]
  for(let j=0;j<data.length;j+=2)points.push([data[j],data[j+1]])
  const reflect=a=>a.map(([z,r])=>[z,-r]).reverse()
  const path=a=>a.map(([z,r])=>pt(z,r).join(',')).join(' ')
  el('polygon',{points:path([...points,...reflect(points)]),stroke:'#253f51','stroke-width':1.7,'stroke-linejoin':'round',fill:(t3?['#a4e6ef','#beecf7','#98dce9','#79c8dd','#a4e6ef','#79c8dd']:['#dbeaf7','#c5e1f6','#b5d8ef','#a5cfe9','#c5e1f6'])[i]})
  for(const side of glass.userData.aspheres||[]){
   const a=side?points.slice(-33):points.slice(0,33)
   el('polyline',{points:path(side?[...a,...reflect(a)]:[...reflect(a),...a]),fill:'none',stroke:'#d5582a','stroke-width':3})
  }
  const z=(points[0][0]+points.at(-1)[0])/2
  const [sx,sy]=pt(z,t3?-8.72:9)
  label(sx,sy+5,'G'+(i+1))
 }
 line(t3?32:20,0,t3?12:-1,0,'#466476',1.2,'10 4 2 4')
 for(const z of t3?[19.5,19.95,20.34]:[10.48,10.17]){
  for(const sign of [-1,1])line(z,sign*(t3?1.9:1.42),z,sign*(t3?5.76:5.3),'#be3e2e',t3?4.8:3.8)
 }
 label(t3?320:65,t3?45:250,t3?'入光 ↓':'入光 →')
 if(t3){label(529,324,'光圈与快门','#be3e2e');label(320,510,'胶片侧')}
 else{label(576,250,'胶片侧');label(305,450,'光圈 / 快门','#be3e2e')}
 $('#sectionTitle').textContent=t3?'Sonnar T✻ 35 mm F2.8':'G-ROKKOR 28 mm F3.5'
 $('#sectionInfo').textContent=t3?'4 组 6 片 · G3–G4、G5–G6 共用胶合面':'5 组 5 片 · 橙色标示 G3 双面和 G4 后侧非球面'
 sectionDialog.showModal()
}
const rearView=new T.Vector3(...(t3?[-87,30,-337]:[-36,101,-315])).setLength(355)
const rearDetails=[$('#corner'),$('#wellView'),$('#padView')]
for(const btn of rearDetails)btn.dataset.label=btn.textContent
function reset(){
 for(const btn of rearDetails){
  btn.setAttribute('aria-pressed','false')
  btn.textContent=btn.dataset.label
 }
 if(inspection)inspect(null)
 camera.up.set(0,1,0)
 spin(false);camera.position.copy(doorOpen?rearView:home);camera.zoom=1;controls.target.set(0,0,0);controls.update();fit()}
controls.addEventListener('change',fit)
controls.addEventListener('start',()=>{spin(false);tip.hidden=true})
window.addEventListener('resize',resize,{signal})
$('#reset').onclick=reset
$('#spin').onclick=()=>spin(!controls.autoRotate)
const tip=$('output'),ray=new T.Raycaster()
const focusStudy=$('#focusStudy'),bottomStudy=$('#bottomStudy')
bottomStudy.onclick=()=>setView(view==='bottom'?'transport':'bottom')
focusStudy.onclick=()=>setView(view,!closeStudy)
function setView(id,close=false){
 if(inspection)inspect(null)
 demoStart=null;demo.disabled=false
 view=id;closeStudy=close
 const bottom=view==='bottom'
 bottomStudy.hidden=!bottom&&(view!=='transport'||close)
 bottomStudy.textContent=bottom?'返回传动全景':'底部传动'
 focusStudy.hidden=bottom
 focusStudy.textContent=close?'返回全景':view==='transport'?'镜筒轮系特写':'主板特写'
 demo.textContent=bottom?'演示过片':close?'演示镜筒驱动':view==='transport'?'联动演示':'演示伸缩、快门与过片'
 $('#studyNote').textContent=bottom?'底部拆机实拍复原 · 齿数、传动比与隐藏连接推定':close?(view==='circuits'?'拆机图 18 / 29 · 封装外形可见，型号未核实':'左上为镜头组马达 · 右下带轮与齿轮的连接路径推定'):view==='transport'?'镜头组与底部传动马达 · 齿数和传动比推定':'主板与线束据拆机图 · 芯片型号与隐藏走线未核实'
 for(const btn of document.querySelectorAll('#views button'))btn.setAttribute('aria-pressed',btn.id===(bottom?'transport':id))
 tip.hidden=true;shadowsDirty=true
 prepareLayout();reset()
}
for(const btn of document.querySelectorAll('#views button')){
 btn.setAttribute('aria-pressed',btn.id===view)
 btn.onclick=()=>setView(btn.id)
}
function backControls(){
 main.classList.toggle('back',doorOpen)
 $('#backTools').classList.toggle('open',doorOpen)
 measure()
 for(const btn of rearDetails)btn.hidden=!doorOpen
 $('#door').textContent=doorOpen?'合上机背':'打开机背'
}
function closeUp(x,y,z,dx,dy,dz,distance){
 spin(false)
 controls.target.set(x,y,z)
 camera.position.set(dx,dy,dz).setLength(distance).add(controls.target)
 controls.update();fit()
}
for(const btn of rearDetails)btn.onclick=()=>{
 const active=btn.getAttribute('aria-pressed')==='true'
 reset()
 if(active)return
 btn.setAttribute('aria-pressed','true')
 btn.textContent='机背全景'
 if(t3){
  if(btn.id==='corner')closeUp(3,-5,11,.37,.24,-1,181)
  else if(btn.id==='wellView')closeUp(-69,-6,21,-.12,.085,-1,181)
  else closeUp(42,-5,-13,-.68,.1,-1,177)
 }else if(btn.id==='corner')closeUp(-10,0,26,-.30,.34,-1,188)
 else if(btn.id==='wellView'){
  camera.up.set(.049,.999,0)
  closeUp(5,3.2,26,-.186,-.194,-1,192)
 }
 else closeUp(-55,-2,-4,.76,.28,-1,182)
}
$('#door').onclick=()=>action('door')
$('#break').onclick=()=>{
 if(inspection)inspect(null)
 doorOpen=cellOpen=false
 open=!open
 main.classList.toggle('exploded',open)
 $('#views').hidden=true;$('#backTools').hidden=open
 backControls();setView('all')
 tip.hidden=true;cancelShot();$('#status').hidden=true
 $('#break span').textContent=open?'ASSEMBLE':'BREAK'
 $('#break path').setAttribute('d',open?'M3 3l6 6M4 9h5V4m12-1-6 6m5 0h-5V4M3 21l6-6m-5 0h5v5m12 1-6-6m5 0h-5v5':breakIcon)

}
const names={diopter:'屈光度调节',door:'机背锁扣 · 打开或关闭后盖',battery:'电池盖 · 打开或关闭电池仓',rewind:'手动回卷',shutter:'快门 · 按住对焦，松开拍摄',aperture:'光圈环 · 点击或左右拖动',selector:'选择拨杆 · 左右拖动',dial:'功能拨盘 · 点击或拖动换档',release:'拨盘解锁',lamp:'防红眼灯',flash:'闪光模式',af:'恢复自动对焦',light:'顶屏背光',power:'电源',spot:'点测光'}
if(t3)Object.assign(names,{dial:'电源与光圈 · 点击或拖动换挡',power:'电源 · 开关镜头',mode:'模式选择',selector:'模式调节轮 · 点击或拖动',af:'AFL · 对焦锁定',battery:'旋锁电池盖 · 打开或关闭电池仓'})
const modes=['HOLD','闪光','防红眼','自拍','ISO','对焦','曝光补偿']
const values=[['锁定'],['禁闪','强制闪光','夜景人像'],['关闭','开启'],['关闭','2 s','10 s'],[25,50,100,200,400,800,1600,3200],['AF','0.45 m','0.6 m','1 m','2 m','5 m','∞'],Array.from({length:17},(_,i)=>((i-8)/2>0?'+':'')+(i-8)/2+' EV')]
const selections=[0,0,0,0,4,0,8]
let power=true,lit=false,spot=false,mode=2,stop=0,frames=0,pressed=false,busy=false
let dialAngle=0,extension=1,pressTime=0,flashTime=0,leverTime=0,leverDir=1,focusTime=0,lockTime=0
const flashModes=['自动闪光','防红眼自动闪光','禁闪','强制闪光','夜景人像']
const barrier=t3?[0,1,2,3].map(i=>get('Barrier'+i)):[]
const trap=get('LightTrap'),rearSleeve=get('RearSleeve'),leafStation=get('Leaf'),driveRing=get('DriveRing'),drum=get('Drum'),fork=get('ForkShaft')
const flexEnd=movingLeg?.position.z
let filmTravel=0,demoStart=null
const demo=$('#demo')
// The underside study starts just before the film advance phase.
demo.onclick=()=>{demoStart=performance.now()-(view==='bottom'?2620:0);demo.disabled=true}
const [motorShaft,lensShaft,focusRing,wiper,brush]=['MotorSpindle','LensSpindle','FocusRing','Wiper','FocusBrush'].map(get)
const filmGears=[]
if(t3)model.traverse(o=>{if(o.userData.filmRatio)filmGears.push(o)})
const gearTrain=t3?['FocusPinion','Reducer1','Reducer2','Reducer3','Reducer4','Reducer5','Reducer6','PulleySpindle'].map(get):[]
const closing=t3?[0,1,2].map(i=>get('ClosingPetal'+i)):[]
const vanes=t3?Array.from({length:5},(_,i)=>get('Vane'+i)):[]
const petals=t3?[0,1,2].map(i=>get('Petal'+i)):[]
const battery={travel:0}
let flashMode=0,program=true
if(t3){
 values[6]=Array.from({length:13},(_,i)=>((i-6)/3).toFixed(1)+' EV');selections[6]=6
 values[5]=['AF','0.4 m','0.5 m','0.7 m','1 m','2 m','5 m','∞']
 mode=0;modes[7]='长时间曝光';values[7]=[1,2,4,8,15,30,60,120,180].map(n=>n+' s');selections[7]=0
}
let messageTimeout,job,gesture
function message(text){
 const msg=$('#status');msg.textContent=text;msg.hidden=false
 clearTimeout(messageTimeout);messageTimeout=setTimeout(()=>msg.hidden=true,2000)
}
function display(){
 const c=lcd.image.getContext('2d'),value=values[mode][selections[mode]]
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
 stop=(next+4)%4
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
 pressed=true;focusTime=performance.now()+240;message(selections[5]?'手动对焦 · '+values[5][selections[5]]:'AF · 已锁定对焦')
}
function cancelShot(){
 clearTimeout(job);pressed=busy=false;flashTime=pressTime=focusTime=0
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
  if(selections[1]){
   flashTime=performance.now()+175;bulb.material.emissive.setHex(0xffffff).multiplyScalar(6)
   const p=bulb.getWorldPosition(new T.Vector3()).project(camera)
   $('#flare').style.background='radial-gradient(circle at '+(p.x+1)*50+'% '+(1-p.y)*50+'%,#fff 1%,#fff9 10%,#fff0 37%)'
   $('#flare').hidden=false
  }
  if(t3)filmTravel+=38
  frames++;message('已曝光  '+String(frames).padStart(2,'0')+' / 36 · '+(t3&&program?'P':'F'+fStops[stop])+' · '+(t3?flashModes[flashMode]:values[1][selections[1]]))
  selections[3]=0;display()
  job=setTimeout(()=>{busy=false;if(frames>=36){filmTravel=frames=0;display()}},450)
 }
 expose()
}
function action(id,dir=1){
 if(open||progress)return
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
function hitTest(e){
 const x=e.clientX,y=e.clientY-canvas.getBoundingClientRect().top
 ray.setFromCamera(new T.Vector2(x/w*2-1,1-y/h*2),camera)
 let obj=ray.intersectObjects(parts.filter(p=>p.visible))[0]?.object
 while(obj&&obj!==model){
  if(!progress&&obj.userData.control&&(obj.userData.control!=='door'||obj===latch||doorOpen))return obj.userData.control
  if(progress===1&&obj.parent===model)return obj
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
function hover(e){
 tip.hidden=true
 if(e.buttons||gesture)return
 const id=hitTest(e)
 canvas.style.cursor=id?(open?(inspection?'zoom-out':'zoom-in'):'pointer'):'grab'
 if(!id||inspection||progress&&progress!==1||open&&!t3)return
 tip.textContent=open?id.userData.title+(id.userData.basis?.startsWith('minoltakid')?' · 拆机图 '+id.userData.basis.slice(11).split(' · ')[0]:''):names[id];tip.hidden=false
 tip.style.left=Math.min(e.clientX+14,innerWidth-tip.offsetWidth-10)+'px'
 tip.style.top=Math.max(8,e.clientY-48)+'px'
}
function finishGesture(e){
 if(!gesture||gesture.pointer!==e.pointerId)return
 const {id,moved,travel}=gesture;gesture=null;controls.enabled=true;pressed=false
 if(e.type==='pointerup'&&(!moved||travel>=.8))action(id)
}
canvas.addEventListener('pointerdown',e=>{
 if(e.button!==0||open||progress||gesture||!e.isPrimary)return
 const id=hitTest(e)
 if(!id)return
 spin(false);controls.enabled=false;tip.hidden=true
 gesture={id,x:e.clientX,y:e.clientY,pointer:e.pointerId,moved:false}
 if(id==='door'&&!doorOpen){
  const a=latch.localToWorld(new T.Vector3()).project(camera)
  const b=latch.localToWorld(new T.Vector3(0,-latchTravel,0)).project(camera)
  gesture.axis=new T.Vector2((b.x-a.x)*w/2,(a.y-b.y)*h/2)
 }
 canvas.setPointerCapture(e.pointerId)
 if(id==='shutter')focusPress()
},{capture:true,signal})
canvas.onpointermove=e=>{
 if(!gesture){hover(e);return}
 if(gesture.pointer!==e.pointerId)return
 const {x,y,id}=gesture,dx=e.clientX-x,dy=e.clientY-y
 if(gesture.axis){
  const axis=gesture.axis
  gesture.travel=T.MathUtils.clamp((dx*axis.x+dy*axis.y)/Math.max(1,axis.lengthSq()),0,1)
  if(Math.hypot(dx,dy)>5)gesture.moved=true
  latch.position.y=latchRest-latchTravel*gesture.travel
  shadowsDirty=dirty=true
  return
 }
 if(!['aperture','dial','selector'].includes(id)){
  if(Math.hypot(dx,dy)>16){gesture.moved=true;pressed=false}return
 }
 let delta=Math.abs(dx)>Math.abs(dy)?dx:dy
 if(!t3&&id==='selector'){
  const a=slider.localToWorld(new T.Vector3()).project(camera)
  const b=slider.localToWorld(new T.Vector3(1,0,0)).project(camera)
  const axis=new T.Vector2((b.x-a.x)*w,(a.y-b.y)*h).normalize()
  delta=axis.x*dx+axis.y*dy
 }
 if(Math.abs(delta)<(id==='selector'?10:21))return
 const dir=Math.sign(delta)
 if(id==='aperture'&&power&&!busy)changeStop(T.MathUtils.clamp(stop+dir,0,3))
 else action(id,dir)
 Object.assign(gesture,{x:e.clientX,y:e.clientY,moved:true})
}
canvas.onpointerup=finishGesture;canvas.onpointercancel=finishGesture;canvas.onlostpointercapture=finishGesture
canvas.onpointerleave=()=>tip.hidden=true
let pickStart
canvas.addEventListener('pointerdown',e=>{pickStart=progress===1&&e.isPrimary?[e.clientX,e.clientY]:null},{signal})
canvas.onclick=e=>{
 if(progress!==1||!pickStart||Math.hypot(e.clientX-pickStart[0],e.clientY-pickStart[1])>5)return
 const part=hitTest(e)
 tip.hidden=true
 if(inspection||part)inspect(inspection?null:part)
}
window.addEventListener('keydown',e=>{
 if(sectionDialog.open||e.repeat||['SELECT','BUTTON'].includes(e.target.tagName))return
 if(e.code==='Space'){e.preventDefault();action('shutter')}
 if(e.key==='ArrowRight'||e.key==='ArrowLeft')action('selector',e.key==='ArrowRight'?1:-1)
},{signal})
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
 if(swing!==Number(doorOpen)){
  swing=T.MathUtils.clamp(swing+(doorOpen?1:-1)*dt/1.12,0,1)
  hinge.rotation.y=(t3?-1:1)*doorAngle*T.MathUtils.smoothstep(swing,0,1)
  shadowsDirty=true
  for(const pivot of rearPivots)pivot.rotation.y=hinge.rotation.y
  fit()
 }
 if(!gesture?.axis)move(latch.position,'y',latchRest-(doorOpen?latchTravel:0))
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
  const elapsed=demoStart===null?0:t-demoStart
  const running=demoStart!==null&&!(view==='circuits'&&closeStudy)&&['circuits','transport','bottom'].includes(view)&&!inspection&&elapsed<4130
  const pull=running?T.MathUtils.smoothstep(elapsed,0,810)-T.MathUtils.smoothstep(elapsed,990,1840):0
  if(demoStart!==null){
   if(!running){if(elapsed>=4130&&!closeStudy)filmTravel+=38;demoStart=null;demo.disabled=false}
   if(view==='circuits'||closeStudy){
    for(const g of parts)if(g.optic&&g.inView)g.position.z=-g.userData.stroke*pull
   }
   dirty=shadowsDirty=true
  }
  movingLeg.position.z=flexEnd+(view==='circuits'?leafStation.position.z:-travel)
  const fold=Math.acos((movingLeg.position.z-fixedLeg.position.z)/(2*fixedLeg.userData.span))
  fixedLeg.rotation.y=fold
  movingLeg.rotation.y=-fold
  wiper.rotation.y=dial.rotation.y
  // Separate shafts for the base and lens motors. Hidden reductions are illustrative.
  const feed=running&&!closeStudy?T.MathUtils.smoothstep(elapsed,2780,4020):0
  const advance=running?filmTravel+38*feed:t<pressTime?Math.max(0,filmTravel-38):filmTravel
  move(drum.rotation,'y',-advance/6.65,12)
  move(fork.rotation,'y',-advance/10,12)
  for(const wheel of filmGears)wheel.rotation.y=fork.rotation.y*wheel.userData.filmRatio
  motorShaft.rotation.z=-6*fork.rotation.y
  focusRing.rotation.z=2.19*(running?1-pull:T.MathUtils.smoothstep(extension,.22,1))
  lensShaft.rotation.z=8*focusRing.rotation.z
  for(const wheel of gearTrain)wheel.rotation.z=focusRing.rotation.z*wheel.userData.driveRatio
  brush.position.z=-9.11*(1-focusRing.rotation.z/2.19)
  // One bank opens, the other closes. Cock the first before releasing the second.
  const shot=running?elapsed-2000:pressTime?t-pressTime+190:-1
  const split=open&&!bare&&!inspection
  const aOpen=shot>=0&&shot<(running?980:285)
  const bClosed=shot>=(running?470:190)&&shot<(running?1160:370)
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
   const r=running?5.87-4.31*(T.MathUtils.smoothstep(elapsed,1590,2020)-T.MathUtils.smoothstep(elapsed,2630,3030)):split?2.8:Math.max(0,7.14*2.8/fStops[stop]-1.27)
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
 move(shutter.position,'y',t<pressTime?-.64:pressed?-.35:0,42)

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
 events.abort();controls.dispose();shadow.remove();scene.remove(model,line)
 line.geometry.dispose();line.material.dispose()
 clearTimeout(messageTimeout);cancelShot()
 main.classList.remove('back','exploded','optical','macro')
 $('#studyTools').hidden=$('#sectionButton').hidden=$('#studyNote').hidden=$('#demo').hidden=true;$('#demo').disabled=false
 $('#views').hidden=true;$('#backTools').hidden=false;$('#backTools').classList.remove('open')
 $('#break span').textContent='BREAK'
 $('#break path').setAttribute('d',breakIcon)
 for(const btn of rearDetails)btn.textContent=btn.dataset.label
 tip.hidden=$('#status').hidden=true
 new Set([...resources.values(),screen.material,skin,backPane.material,lcdCover.material,...lensGlass.map(g=>g.children[0].material)]).forEach(m=>m.dispose())
 surface.dispose();lcd.dispose();screen.geometry.dispose()
}
function frame(t){
 if(signal.aborted)return
 const dt=Math.min(.1,(t-last)/1000);last=t
 if(progress!==Number(open)&&!swing){progress=T.MathUtils.clamp(progress+(open?1:-1)*dt/1.44,0,1);shadowsDirty=progress===Number(open);fit()}
 mechanisms(t,dt)
 controls.update(dt)
 if(dirty){
  const moving=progress>0&&progress<1||detail>0&&detail<1
  renderer.shadowMap.enabled=innerWidth>750&&!moving
  if(shadowsDirty&&!moving){renderer.shadowMap.needsUpdate=true;shadowsDirty=false}
  visibility()
  renderer.render(scene,camera)
  $('#loading').hidden=true
  dirty=false
 }
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)


}
}
start().catch(error=>{
 console.error(error)
 document.querySelector('#loading').textContent='模型加载失败，请使用支持 WebGL 2 的新版浏览器'
})
