import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {gunzipSync} from 'three/addons/libs/fflate.module.js';
const $=id=>document.getElementById(id), data=JSON.parse($('data').textContent);
const definitions=[
 ['Campus','整校','本部中学部','更新了西侧运动区和餐英厅。主楼等区域沿用既有模型。',[
 ['全景',[-135,318,414],[-24,2,28],45],['北向俯视',[-22,535,25.02],[-22,0,25],43],['运动区',[-8,162,95],[-113,2,-16],56]]],
 ['Field','田径场','西田径场','双色草坪、训练球门和端区标线依据影像补绘。草坪分带数量为估计。',[
 ['全景',[25,119,16],[-120,2,-41],43],['球门',[-99,3,6],[-109,1.5,10],60],['场边',[-79,5.2,-82],[-161,5,-42],46]]],
 ['Stand','西看台','西看台与主席台','沿看台布置蓝、黄、青三色台阶和中央踏步。雨棚跨度、排数与开口尺寸为估计。',[
 ['全景',[-82,31,4],[-167,6,-30],44],['主席台',[-143,6,-30],[-166,5.5,-37],42],['分色台阶',[-150,5.2,-76],[-166,6.3,-59],53]]],
 ['Gym','体育馆','体育馆北立面','参考视频调整宽边五环、幕墙颜色和外机。屋架及其余立面沿用原有模型。',[
 ['北立面',[-130,9,3],[-131,12,63],45],['挑檐',[-92,12,36],[-110,16,62],50],['五环',[-131,11.3,40],[-131,15.5,62],38]]],
 ['Hall','餐英厅','餐英厅首层','开顶展示就餐区与取餐窗。桌凳排布、桌面陈设、管线走向与具体尺寸均有估配。',[
 ['全景',[55,32,-27],[27,1.8,-58],46],['就餐区',[37.2,1.83,-64],[26,1.55,-57],66],['取餐窗',[29,1.95,-54.2],[27.4,2.4,-48.5],62]]],
 ['Kitchen','煎蛋机','智能语音煎蛋机','依据视频重建外壳、铭牌、风扇和接料口。设备位置待核实，单独展示。',[
 ['全景',[-1.65,1.37,2.25],[0,.29,.15],40],['操作面',[.02,.65,1.54],[0,.45,.28],42],['侧面',[-1.41,.77,.49],[0,.31,.035],48]]]
];
let renderer,cam,orbit,scene,light,active,which=1,view=0,mode='3d',seq=0,raf=0,fatal=false;
const cached=new Map(),urls=new Map(),body=document.body,nav=document.querySelector('nav'),help=$('hint').textContent;
function button(node,label,callback){let b=document.createElement('button');b.textContent=label;b.onclick=callback;node.appendChild(b);return b}
function highlight(container,i){[...container.children].forEach((b,k)=>b.setAttribute('aria-pressed',String(k===i)))}
function model(name){if(!urls.has(name)){
 const base=atob(data[name].file),bytes=new Uint8Array(base.length);for(let i=0;i<base.length;i++)bytes[i]=base.charCodeAt(i);
 const blob=new Blob([gunzipSync(bytes)],{type:'model/gltf-binary'});urls.set(name,{blob,url:URL.createObjectURL(blob)});
 }return urls.get(name)}
async function batches(name){
 const original=(await new GLTFLoader().parseAsync(await model(name).blob.arrayBuffer(),'')).scene;
 const groups=new Map(),root=new T.Group();let n=0;original.updateMatrixWorld(true);
 original.traverse(o=>{if(!o.isMesh)return;const id=o.geometry.uuid+o.material.uuid;if(!groups.has(id))groups.set(id,[]);groups.get(id).push(o);n++});
 if(n!==data[name].n)throw Error('实体数量异常');
 for(const list of groups.values()){
 const first=list[0], batch=new T.InstancedMesh(first.geometry,first.material,list.length);
 list.forEach((obj,i)=>batch.setMatrixAt(i,obj.matrixWorld));batch.castShadow=!batch.material.transparent;batch.receiveShadow=batch.castShadow;
 if(batch.material.transparent){batch.material.depthWrite=false;batch.geometry.computeBoundingSphere();batch.userData.panes=list.map(o=>({m:o.matrixWorld.clone(),c:first.geometry.boundingSphere.center.clone().applyMatrix4(o.matrixWorld)}))}
 root.add(batch)}return root
}
function boot(){
 renderer=new T.WebGLRenderer({alpha:true,antialias:true});renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;
 $('mount').replaceChildren(renderer.domElement);renderer.domElement.addEventListener('webglcontextlost',()=>fallback(Error('WebGL 已中断')));
 scene=new T.Scene();cam=new T.PerspectiveCamera();orbit=new OrbitControls(cam,renderer.domElement);orbit.addEventListener('change',requestRender);
 scene.add(new T.HemisphereLight(0xfaffff,0xded8c9,1.87));light=new T.DirectionalLight(0xfff4de,1.93);light.castShadow=true;light.shadow.mapSize.set(2048,2048);light.shadow.bias=-.00023;scene.add(light,light.target);
 const fill=new T.DirectionalLight(0xe1f0ff,.64);fill.position.set(-3,2,-3);scene.add(fill);new ResizeObserver(resize).observe($('mount'));resize();
}
function lens(){const v=definitions[which][4][view],width=which===2&&view===0?1.83:1.58;cam.fov=Math.min(127,Math.atan(Math.tan(v[3]*Math.PI/360)*Math.max(1,width/cam.aspect))*360/Math.PI);cam.updateProjectionMatrix()}
function resize(){if(!renderer||!cam)return;const w=$('mount').clientWidth,h=$('mount').clientHeight;renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));renderer.setSize(w,h);cam.aspect=w/h;lens();requestRender()}
function aim(i){
 view=i;highlight($('modes'),i);if(!active||mode!=='3d')return;
 const [label,eye,target]=definitions[which][4][i],rad=[260,128,66,62,31,1.42][which];
 cam.position.fromArray(eye);orbit.target.fromArray(target);orbit.minDistance=rad*.001;orbit.maxDistance=rad*9;cam.near=rad*.00045;cam.far=rad*14;lens();orbit.update();
 let center=[[-22,0,25],[-119,0,-41],[-167,5,-37],[-131,10,91],[27,1,-58],[0,.3,.18]][which];
 light.target.position.fromArray(center);light.position.copy(light.target.position).add(new T.Vector3(1.2,2.1,which===3?-1.1:1.2).multiplyScalar(rad));
 Object.assign(light.shadow.camera,{left:-rad,right:rad,top:rad,bottom:-rad,near:rad*.1,far:rad*6});light.shadow.camera.updateProjectionMatrix();light.shadow.normalBias=rad*.00036;renderer.shadowMap.needsUpdate=true;
 body.dataset.ready='';requestRender();
}
const temp=new T.Vector3();
function requestRender(){if(raf||!active||mode!=='3d')return;raf=requestAnimationFrame(()=>{raf=0;if(!active||mode!=='3d')return;try{
 cam.updateMatrixWorld();for(let b of active.children)if(b.userData.panes){let p=b.userData.panes;for(let q of p)q.depth=temp.copy(q.c).applyMatrix4(cam.matrixWorldInverse).z;p.sort((a,b)=>a.depth-b.depth);p.forEach((q,i)=>b.setMatrixAt(i,q.m));b.instanceMatrix.needsUpdate=true}
 // 远景提高深度缓冲精度，以免草坪、跑道和薄标线互相穿色。
 const dist=cam.position.distanceTo(orbit.target);
 cam.near=Math.max(which===5?.001:.015,dist*(dist>65?.057:.004));cam.updateProjectionMatrix();
 renderer.render(scene,cam);body.dataset.ready=definitions[which][0]+'-'+view;body.dataset.frame=String(1+Number(body.dataset.frame||0));$('progress').hidden=true
 }catch(e){fallback(e)}})}
function fallback(e){console.warn(e.message);fatal=true;mode='png';jump(which)}
async function jump(i){const token=++seq;which=(i+definitions.length)%definitions.length;view=0;const [name,tab,title,desc,views]=definitions[which],img=mode==='png';
 if(active)scene.remove(active);active=null;body.dataset.ready='';highlight(nav,which);$('modes').replaceChildren();views.forEach((v,j)=>button($('modes'),v[0],()=>aim(j)));$('modes').hidden=img;$('home').hidden=img;
 $('number').textContent=String(which+1).padStart(2,'0');$('title').textContent=title;$('desc').textContent=desc;$('stats').innerHTML='<b>'+data[name].n.toLocaleString('en-US')+'</b> 个实体<br>影像估配 · 单位为米';
 $('save').href=model(name).url;$('save').download=name+'.glb';$('image').textContent=img?'三维视图':'预览图';$('image').hidden=fatal;$('hint').textContent=img?(fatal?'当前环境无法运行三维视图，已显示离线预览图':'Sculta 离线预览图　·　← → 切换模型'):help;
 $('photo').hidden=!img;$('mount').style.visibility=img?'hidden':'visible';$('progress').hidden=img;
 if(img){$('photo').src='data:image/png;base64,'+data[name].pic;$('photo').alt=title+' · Sculta';body.dataset.ready=name+'-png';return}
 try{if(!renderer)boot();if(!cached.has(name))cached.set(name,batches(name));const root=await cached.get(name);if(token!==seq)return;scene.add(root);active=root;aim(view)}catch(e){if(token===seq)fallback(e)}
}
definitions.forEach((v,i)=>button(nav,v[1],()=>jump(i)));$('home').onclick=()=>aim(view);$('image').onclick=()=>{mode=mode==='3d'?'png':'3d';jump(which)};
$('hide').onclick=()=>{$('hide').textContent=body.classList.toggle('clean')?'显示菜单':'净视图'};
window.onkeydown=e=>{if(e.ctrlKey||e.altKey||e.metaKey)return;if(e.key==='ArrowLeft')jump(which-1);if(e.key==='ArrowRight')jump(which+1);if(e.key==='Home')aim(0);if(e.key.toLowerCase()==='h'||(e.key==='Escape'&&body.classList.contains('clean')))$('hide').click()};jump(1);
