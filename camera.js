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
const controls=new OrbitControls(camera,canvas)
Object.assign(controls,{enablePan:false,enableDamping:true,dampingFactor:.14,minDistance:97,maxDistance:680,autoRotateSpeed:.65})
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
const packed=Uint8Array.fromBase64?Uint8Array.fromBase64($('#asset').textContent):decode64($('#asset').textContent)
function decode64(base64){
 const raw=atob(base64),out=new Uint8Array(raw.length)
 for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i)
 return out
}
$('#asset').textContent=''
const stream=new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))
const {scene:asset}=await new GLTFLoader().parseAsync(await new Response(stream).arrayBuffer(),'')
const model=asset.getObjectByName('TC1')
model.scale.setScalar(1);scene.add(model);model.updateMatrixWorld(true)
const get=name=>model.getObjectByName(name)
const parts=model.children
const [hinge,latch,doorHinge,diskCell,cover,lever,dial,release,slider,shutter,diopter]=
 ['Hinge','Latch','BatteryHinge','Cell','Cover','Lever','Dial','Release','Slider','Shutter','Diopter'].map(get)
const latchRest=latch.position.y,latchTravel=latch.userData.stroke
const rearPivots=parts.flatMap(p=>p.children).filter(o=>o.userData.control==='door'&&o.name.endsWith('Pivot'))
const lockPivot=get('BatteryLockPivot')
const blades=[0,1,2].map(i=>get('Iris'+i))
const lensGlass=[0,1,2,3,4].map(i=>get('Glass'+i))
const glassSpread={value:0},focusRest=lensGlass[1].position.z
const curtains=[0,1].map(i=>get('Curtain'+i))
const step=2*Math.PI/7,fStops=[3.5,5.6,8,16]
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
mats.ReleaseTrack.onBeforeCompile=s=>{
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
   vec2 v=abs(localMM.xy-vec2(2.8,-.51))-vec2(12.45,7.95);
   float separation=max(0.,length(max(v,vec2(0.)))-2.63);
   outgoingLight*=1.-portShade*.61*exp(-separation*.81);
   #include <opaque_fragment>`)
}
const surface=grain(1);surface.colorSpace=T.NoColorSpace
// The pupil, LCD and indicator light change with the controls.
const lcd=texture(384,480,()=>{})
const screen=new T.Mesh(new T.PlaneGeometry(12.76,15.73),new T.MeshStandardMaterial({map:lcd,emissiveMap:lcd,roughness:.67,envMapIntensity:.34}))
screen.position.set(36.38,29.443,-1);screen.rotation.x=-Math.PI/2;screen.rotation.z=Math.PI
get('Display').add(screen)
mats.Coating.envMapIntensity=.19
const backPane=get('BackWindowPivot').children.find(o=>o.material===mats.Window)
backPane.material=mats.Window.clone()
backPane.material.color.setHex(0x181419)
backPane.material.opacity=.66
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
mats.Coating.onBeforeCompile=s=>{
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
 s.vertexShader='varying vec2 ocularUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n ocularUV=(position.xy-vec2(19.79,22.93))/vec2(4.8,4.1);')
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
 s.vertexShader='varying vec2 lampUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n lampUV=(position.xy-vec2(36.,23.17))/vec2(8.2,3.65);')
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
  s.vertexShader='varying vec2 diskUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n diskUV=position.xy/'+[5.67,4.70,3.95,5.15,7.57][i]+';')
  s.fragmentShader='uniform float spread; varying vec2 diskUV;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 eye=inverseTransformDirection(normalize(vViewPosition),viewMatrix);
    vec2 q=diskUV+(eye.xy-.28)*${(.53+i*.21).toFixed(2)};
    float glint=1.-smoothstep(.035,.21,length((q-vec2(-.28,.37))*vec2(1.,2.65)));
    float reflection=1.-smoothstep(.036,.24,length((q-vec2(.24,-.45))*vec2(1.,3.1)));
    float rim=exp(-pow(abs((length(diskUV)-.84)/.074),2.));
    outgoingLight=outgoingLight*.24+vec3(.021,.042,.076)*rim+vec3(.32,.48,.6)*glint+vec3(.176,.06,.26)*reflection;
    float edge=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
    float flare=pow(max(0.,dot(normal,normalize(vec3(-.32,.64,.72)))),22.);
    vec3 coat=mix(vec3(.009,.01,.041),vec3(.046,.017,.079),length(diskUV));
    outgoingLight+=coat*.32+vec3(.32,.12,.58)*glint;
    diffuseColor.a=.31+.42*glint+.29*reflection+.16*rim;
    vec3 glassColor=mix(vec3(.076,.091,.104),vec3(.139,.135,.169),normal.y*.5+.5);
    vec3 reflected=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    float strip=exp(-pow(abs((reflected.x+.4*reflected.y-.22)/.18),2.));
    if(eye.z<0.)outgoingLight=outgoingLight*.19+vec3(.012,.006,.004);
    outgoingLight=mix(outgoingLight,glassColor*(.7+.53*normal.y)+2.7*strip+flare+edge*1.34,spread);
    diffuseColor.a=mix(diffuseColor.a,min(1.,.31+edge*.83+strip*.58+smoothstep(.967,1.,length(diskUV))*.41),spread);
    #include <opaque_fragment>`)
 }
}
// Distances from the actual assembly seats, in the camera's local millimetres.
// X runs across the film, Y is vertical and +Z points towards the subject.
const home=new T.Vector3(75,86,337).setLength(355)
const viewQ=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(home,new T.Vector3(),camera.up))
const lensBase=new Set('Chassis PCB ControlFlex Carrier Actuator Linkage FilmGate'.split(' '))
const mechanism=new Set('Chassis BatteryCradle FilmGate GuideRails LightTunnel RewindFork DXContacts LatchReceiver HingePin FinderHousing FinderObjective PrismClip PrismHood FinderBridge FinderFlex Sprocket Takeup DriveMotor PCB FPC ControllerPCB RearPCB DisplayRibbon Wiring ControlFlex Carrier Helix Linkage Actuator Shield Transport BearingPlate AFMask AFCondenser0 AFCondenser1 Rangefinder Finder ReturnPrism FinderFrame FlashModule Xenon FlashPCB Capacitor Encoder ReleaseContact LensMount'.split(' '))
const identity=new T.Quaternion(),pose=new T.Quaternion(),shift=new T.Vector3()
let view='all',bare=false,portrait=false,unit=1
for(const p of parts){
 p.center=new T.Box3().setFromObject(p,true).getCenter(new T.Vector3())
 p.optic=p.userData.lensStation!==undefined
 if(p.optic)p.center.set(-.5,-1.6,p.center.z)
 p.offset=new T.Vector3()
 p.delay=p.userData.delay
}
function prepareLayout(){
 portrait=innerHeight>innerWidth*1.23
 main.classList.toggle('vertical',portrait)
 bare=view==='bareFront'||view==='bareBack'
 const lens=view==='optics',core=view==='mechanics'
 main.classList.toggle('optical',lens)
 const direction=bare?new T.Vector3(.025,.055,view==='bareFront'?1:-1):lens?new T.Vector3(1,.064,.365):core?new T.Vector3(.46,.52,1):new T.Vector3(1,.54,.71)
 pose.copy(viewQ)
 if(portrait&&lens)pose.multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,1),-Math.PI/2))
 pose.multiply(new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(direction,new T.Vector3(),camera.up)).invert())
 shift.set(.5,lens?1.6:core||bare?0:-3,bare?0:lens?-75:core?-6:-18)
 for(const p of parts){
  if(bare){
   p.inView=mechanism.has(p.name)||p.optic
   p.offset.set(0,0,0)
   continue
  }
  p.inView=lens?p.optic||lensBase.has(p.name):!core||mechanism.has(p.name)
  if(!p.inView)continue
  if(p.optic&&view!=='all')p.offset.set(0,0,(lens?p.userData.lensStation+17:12)-p.center.z)
  else if(lens)p.offset.set(0,0,0)
  else p.offset.fromArray(p.userData.explode)
  if(core)p.offset.multiplyScalar(.92)
 }
}
const line=new T.Line(new T.BufferGeometry().setFromPoints([new T.Vector3(-.5,-1.6,-3),new T.Vector3(-.5,-1.6,174)]),
 new T.LineDashedMaterial({color:0x9b9487,dashSize:1.12,gapSize:1,transparent:true,opacity:.68}))
line.computeLineDistances();scene.add(line)
function guides(){
 $('#views').hidden=!open||progress!==1
 line.visible=view==='optics'&&progress===1&&!inspection
 line.quaternion.copy(model.quaternion)
 line.scale.copy(model.scale);line.position.copy(model.position)
}
const exterior=new Set(['Crown','Base','Fascia','Chassis','Rear','DialAssembly','BatteryLock','TripodSocket','RewindKey','CornerCap','BackWindow','HingePin','DiopterWheel','AFGlass','AFMask','AFCondenser0','AFCondenser1','Rangefinder','VFGlass','Grip','LampBezel','Diffuser','ShutterCap','AFKey','SlideKey','LCDPanel','RearKeys','Eyepiece','BatteryDoor'])
function visibility(){
 const reveal=progress>0||hinge.rotation.y>.001||doorHinge.rotation.x>.001||doorOpen||cellOpen
 for(const p of parts){
  p.visible=inspection?p===inspection:progress===1?p.inView:reveal||p.optic||exterior.has(p.name)||(p.name==='Shield'&&extension<1)
 }
 portShade.value=extension*Math.max(0,1-progress*12)
 glassSpread.value=bare?0:T.MathUtils.smoothstep(progress,.32,.97)
 guides()
}
const doorAngle=2.04
let swing=0,doorOpen=false,cellOpen=false,inspection=null
// The second separation follows each assembly's own axis, so it remains
// coherent when the viewer orbits a selected part.
const nested={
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
 const doorFactor=T.MathUtils.smoothstep(hinge.rotation.y,0,doorAngle)

 const openScale=Math.min(w/221,h/128)
 const [wide,high]=bare?[124,82]:view==='all'?[365,254]:view==='optics'?[211,90]:[274,159]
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
 model.position.x+=doorFactor*34;model.position.z+=doorFactor*26
 dirty=true
}
function resize(){if(inspection)inspect(null);prepareLayout();shadowsDirty=true;measure();fit()}
function spin(v){controls.autoRotate=v;$('#spin').setAttribute('aria-pressed',String(v))}
const rearView=new T.Vector3(-36,101,-315).setLength(355)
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
window.addEventListener('resize',resize)
$('#reset').onclick=reset
$('#spin').onclick=()=>spin(!controls.autoRotate)
const tip=$('output'),ray=new T.Raycaster()
function setView(id){
 if(inspection)inspect(null)
 view=id
 for(const btn of document.querySelectorAll('#views button'))btn.setAttribute('aria-pressed',btn.id===id)
 tip.hidden=true;shadowsDirty=true
 prepareLayout();reset()
}
for(const btn of document.querySelectorAll('#views button'))btn.onclick=()=>setView(btn.id)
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
 if(btn.id==='corner')closeUp(-10,0,26,-.30,.34,-1,188)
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
 $('#break path').setAttribute('d',open?'M3 3l6 6M4 9h5V4m12-1-6 6m5 0h-5V4M3 21l6-6m-5 0h5v5m12 1-6-6m5 0h-5v5':'M9 9 3 3m0 5V3h5m7 6 6-6m-5 0h5v5M9 15l-6 6m5 0H3v-5m12-1 6 6m0-5v5h-5')

}
const names={diopter:'屈光度调节',door:'机背锁扣 · 打开或关闭后盖',battery:'电池盖 · 打开或关闭电池仓',rewind:'手动回卷',shutter:'快门 · 按住对焦，松开拍摄',aperture:'光圈环 · 点击或左右拖动',selector:'选择拨杆 · 左右拖动',dial:'功能拨盘 · 点击或拖动换档',release:'拨盘解锁',lamp:'防红眼灯',flash:'闪光模式',af:'恢复自动对焦',light:'顶屏背光',power:'电源',spot:'点测光'}
const modes=['HOLD','闪光','防红眼','自拍','ISO','对焦','曝光补偿']
const values=[['锁定'],['禁闪','强制闪光','夜景人像'],['关闭','开启'],['关闭','2 s','10 s'],[25,50,100,200,400,800,1600,3200],['AF','0.45 m','0.6 m','1 m','2 m','5 m','∞'],Array.from({length:17},(_,i)=>((i-8)/2>0?'+':'')+(i-8)/2+' EV')]
const selections=[0,0,0,0,4,0,8]
let power=true,lit=false,spot=false,mode=2,stop=0,frames=0,pressed=false,busy=false
let dialAngle=0,extension=1,pressTime=0,flashTime=0,leverTime=0,leverDir=1,focusTime=0,lockTime=0
let messageTimeout,job,gesture
function message(text){
 const msg=$('#status');msg.textContent=text;msg.hidden=false
 clearTimeout(messageTimeout);messageTimeout=setTimeout(()=>msg.hidden=true,2000)
}
function display(){
 const c=lcd.image.getContext('2d'),value=values[mode][selections[mode]]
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
  frames++;message('已曝光  '+String(frames).padStart(2,'0')+' / 36 · F'+fStops[stop]+' · '+values[1][selections[1]])
  selections[3]=0;display()
  job=setTimeout(()=>{busy=false;if(frames>=36){frames=0;display()}},450)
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
 if(id==='power'){
  cancelShot();power=!power;lit=false;message(power?'开机 · 镜头伸出':'关机 · 镜头收回');display();return
 }
 if(!power){message('已关机 · 请先打开电源');return}
 if(busy&&!['light','flash','lamp'].includes(id))return
 switch(id){
 case 'rewind': frames=0;message('计数已复位');break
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
 if(!id||open||progress)return
 tip.textContent=names[id];tip.hidden=false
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
},true)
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
 if(id==='selector'){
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
canvas.addEventListener('pointerdown',e=>{pickStart=progress===1&&e.isPrimary?[e.clientX,e.clientY]:null})
canvas.onclick=e=>{
 if(progress!==1||!pickStart||Math.hypot(e.clientX-pickStart[0],e.clientY-pickStart[1])>5)return
 const part=hitTest(e)
 tip.hidden=true
 if(inspection||part)inspect(inspection?null:part)
}
window.addEventListener('keydown',e=>{
 if(e.repeat||['SELECT','BUTTON'].includes(e.target.tagName))return
 if(e.code==='Space'){e.preventDefault();action('shutter')}
 if(e.key==='ArrowRight'||e.key==='ArrowLeft')action('selector',e.key==='ArrowRight'?1:-1)
})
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
  hinge.rotation.y=doorAngle*T.MathUtils.smoothstep(swing,0,1)
  shadowsDirty=true
  for(const pivot of rearPivots)pivot.rotation.y=hinge.rotation.y
  fit()
 }
 if(!gesture?.axis)move(latch.position,'y',latchRest-(doorOpen?latchTravel:0))
 releaseY.value=latch.position.y+.51
 move(doorHinge.rotation,'x',cellOpen?1.75:0,10)
 lockPivot.rotation.x=doorHinge.rotation.x
 move(diskCell.position,'y',cellOpen?-15:0,7)
 const wanted=power||open?1:0
 if(extension!==wanted){
  shadowsDirty=true
  extension=T.MathUtils.clamp(extension+(wanted?1:-1)*dt*1.4,0,1);fit()
 }
 const k=T.MathUtils.smoothstep(extension,0,.54)
 cover.rotation.z=Math.PI/2*k
 cover.position.set(2.4+25.76*k,-3.4*k-6*Math.sin(Math.PI*k),-1.05*k)

 lever.rotation.z=T.MathUtils.damp(lever.rotation.z,-stop*.218,17,dt)
 if(Math.abs(lever.rotation.z+stop*.218)>.0001)dirty=true
 move(dial.rotation,'y',dialAngle)
 move(release.position,'y',t<lockTime?-.42:0,30)
 move(slider.position,'x',t<leverTime?leverDir*1.28:0,32)
 move(shutter.position,'y',t<pressTime?-.64:pressed?-.35:0,42)

 move(lensGlass[1].position,'z',focusRest+(pressed||t<focusTime?.078:0))
 for(const [i,b] of blades.entries())move(b.rotation,'z',open&&!bare ? -.39+i*.43 : stop===i+1?0:1.27+i*.12)
 for(const [index,half] of curtains.entries())move(half.position,'x',(index?1:-1)*(t<pressTime?0:open&&!bare?2.28:5.2),52)
 if(flashTime&&t>flashTime){flashTime=0;bulb.material.emissive.setScalar(1.24);$('#flare').hidden=true;dirty=true}
}
display()
function exhibit(){
 reset()
 spin(!motion.matches)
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
collection.onclick=e=>{
 const item=e.target.closest('button')
 if(!item)return
 collection.querySelector('[aria-current]')?.removeAttribute('aria-current')
 item.setAttribute('aria-current','true')
 collection.scrollTo({left:item.offsetLeft-collection.offsetLeft+(item.offsetWidth-collection.clientWidth)/2,behavior:motion.matches?'instant':'smooth'})
 if(item.id==='tc1')exhibit()
}
resize();exhibit()
function frame(t){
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
  if(!$('#loading').hidden){
   const thumb=document.createElement('canvas')
   thumb.width=184;thumb.height=136
   const px=renderer.getPixelRatio(),size=unit*px
   thumb.getContext('2d').drawImage(canvas,cx*px-57.5*size,cy*px-42.5*size,115*size,85*size,0,0,184,136)
   $('#thumb').src=thumb.toDataURL()
   $('#loading').hidden=true
  }
  dirty=false
 }
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)


}
start().catch(error=>{
 console.error(error)
 document.querySelector('#loading').textContent='模型加载失败，请使用支持 WebGL 2 的新版浏览器'
})
