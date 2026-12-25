import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {RectAreaLightUniformsLib} from 'three/addons/lights/RectAreaLightUniformsLib.js'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
const $=id=>document.getElementById(id)
const q=new URLSearchParams(location.search),film=false,wrap=$('views')
const v=(...a)=>new T.Vector3(...a),half=Math.PI/2
let pos=Number(q.get('p')??44),shot=q.get('view')||'match',running=false,start=0,ticket=0,ready=false
if(!['match','rim','cover'].includes(shot))shot='match'
if(film)document.body.classList.add('film')
const init=async()=>{
const r=new T.WebGLRenderer({antialias:true,alpha:false,preserveDrawingBuffer:film,powerPreference:'high-performance'})
r.setPixelRatio(film?1:Math.min(window.devicePixelRatio,1.5))
r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.24;r.autoClear=false
wrap.insertBefore(r.domElement,wrap.firstChild)
const scene=new T.Scene(),c=new T.OrthographicCamera(-.42,.42,.2,-.2,.01,20)
const pm=new T.PMREMGenerator(r),room=new RoomEnvironment()
scene.environment=pm.fromScene(room,.033).texture;scene.environmentIntensity=.77
pm.dispose();room.dispose()
const light=(a,p,t)=>{const l=new T.DirectionalLight(t,p);l.position.set(...a);scene.add(l)}
light([-2.5,4,-1],1.22,0xf1f5ff);light([2,1,2],1.52,0xfff4e2)
scene.add(new T.HemisphereLight(0xf2f5f7,0xc8cdda,.79))
RectAreaLightUniformsLib.init()
const panel=new T.RectAreaLight(0xfff9f0,11.9,.61,2.9)
scene.add(panel)
const load=new GLTFLoader(),items=[]
let landscape=true,w=0,h=0,rects=[],center=v(),distance=1.65
const shots={
match:[466,254.5,-19.4,[-.82,-.355,-1],12.4,.211,.202],
rim:[437,250.9,-18.74,[-1.14,-.436,-1],16.55,.227,.14],
cover:[466,255.7,-18.9,[-1.14,-.436,-1],16.55,.715,.298]}
const fit=()=>{
 const [x,y,z,eye,roll,span,height]=shots[shot],ratio=rects[0][2]/rects[0][3]
 center.set((x-466)/100,(255.7-y)/100,(z+18.25)/100)
 const a=Math.max(span,height*ratio)
 c.left=-a/2;c.right=a/2;c.top=a/(ratio*2);c.bottom=-c.top
 c.position.copy(center).add(v(...eye).normalize().multiplyScalar(2.8))
 c.up.set(0,1,0);c.lookAt(center);c.rotateZ(roll*Math.PI/180)
 c.updateProjectionMatrix();c.updateMatrixWorld()
 for(let el of document.querySelectorAll('[data-shot]'))el.setAttribute('aria-pressed',el.dataset.shot===shot)
 $('title1').textContent=({match:'中央折面',rim:'右上转角',cover:'合盖全貌'})[shot]
}
function paint(){
 if(!ready)return
 $('progress').value=pos
 $('fill').style.width=pos+'%'
 $('progress').setAttribute('aria-valuetext','灯位 '+Math.round(pos)+'%')
 let a=(-.28+1.50*pos/100)
 panel.position.copy(center).add(v(Math.sin(a),.28-.49*pos/100,-Math.cos(a)).multiplyScalar(distance));panel.lookAt(center)
 r.setScissorTest(true)
 for(let i=0;i<2;i++){
  items[0].visible=!i;items[1].visible=!!i
  const [x,y,u,v]=rects[i]
  r.setViewport(x,y,u,v);r.setScissor(x,y,u,v)
  r.setClearColor(0xe2e6e3);r.clear();r.render(scene,c)
 }
 r.setScissorTest(false)
}
function size(){
 const w0=wrap.clientWidth,h0=wrap.clientHeight
 if(!w0||!h0)return
 w=w0;h=h0;landscape=film||w/h>1.25
 wrap.classList.toggle('stack',!landscape)
 r.setSize(w,h,false)
 const x=w>>1,y=h>>1
 rects=landscape?[[0,0,x,h],[x,0,w-x,h]]:[[0,y,w,h-y],[0,0,w,y]]
 fit();paint()
}
const files=window.lightFiles
for(const g of await Promise.all(files.map(url=>load.loadAsync(url)))){
 const a=g.scene;items.push(a);scene.add(a)
 a.traverse(o=>{if(o.isMesh){o.frustumCulled=false}})
}
function pause(){running=false;cancelAnimationFrame(ticket);$('play').textContent='播放扫光';$('play').setAttribute('aria-pressed',false)}
function play(){
 if(running){pause();return}
 start=performance.now()-Math.acos(1-pos/50)*4200/Math.PI
 $('play').textContent='暂停';$('play').setAttribute('aria-pressed',true);running=true
 function draw(t){
  if(!running)return
  pos=50-50*Math.cos(Math.PI*(t-start)/4200)
  paint();ticket=requestAnimationFrame(draw)
 }
 ticket=requestAnimationFrame(draw)
}
$('play').onclick=play
$('progress').oninput=e=>{pause();pos=+e.target.value;paint()}
document.querySelectorAll('[data-shot]').forEach(el=>el.onclick=()=>{shot=el.dataset.shot;fit();paint()})
wrap.onpointerdown=e=>{if(e.button!==0)return;pause();wrap.setPointerCapture(e.pointerId);wrap.onpointermove=t=>{if(!wrap.hasPointerCapture(t.pointerId))return;pos=Math.max(0,Math.min(100,100*(t.clientX-wrap.getBoundingClientRect().left)/wrap.clientWidth));paint()}}
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
ready=true;size();if(!film)new ResizeObserver(size).observe(wrap)
$('load').hidden=true;document.querySelectorAll('button,input').forEach(e=>e.disabled=false)
window.expose=(percent,view)=>{pause();pos=percent;if(view&&shot!==view){shot=view;fit()}paint();return film?r.domElement.toDataURL('image/png').split(',')[1]:true}
window.done=true
}
init().catch(e=>{$('load').innerHTML='当前设备无法加载 3D 扫光。<a href="../video/Focus.mp4">观看对照短片</a>';console.error(e)})
