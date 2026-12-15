// Append inside viewer.js module scope, before bundling. Read-only snapshots.
Object.defineProperty(window,'__cameraCapture',{configurable:false,get:()=>Object.freeze({
 version:1,count:views.length,index:current,title:info()[0],model:asset(),
 ready:!!(renderer&&loaded&&!lite&&!pending&&+sr.captureSequence===seq&&sr.captureModel===asset()
  &&sr.captureCamera===JSON.stringify([...cam.position.toArray(),...orbit.target.toArray(),cam.fov,cam.aspect])
  &&objects.some(([n,r])=>n===asset()&&r.visible)),
 fallback:lite,frame:+sr.frame||0,calls:+sr.calls||0,selected:+sr.selected,
 rendered:sr.view===undefined?null:+sr.view,sequence:seq,renderSequence:+sr.captureSequence,
 renderModel:sr.captureModel,statistics:{...sr},
 eye:cam?cam.position.toArray():null,target:orbit?orbit.target.toArray():null,
 quaternion:cam?cam.quaternion.toArray():null,up:cam?cam.up.toArray():null,
 fov:cam?.fov,aspect:cam?.aspect,near:cam?.near,far:cam?.far,
 presetEye:info()[1].slice(),presetTarget:info()[2].slice(),presetFov:info()[3],
 sourceInfo:async()=>{
  const b=await attach(asset()).blob.arrayBuffer(),u=new Uint8Array(b),d=new DataView(b);
  if(d.getUint32(0,true)!==0x46546c67)throw Error('Source is not GLB');
  const j=JSON.parse(new TextDecoder().decode(u.slice(20,20+d.getUint32(12,true))));
  const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
  return {sha256:sha,bytes:b.byteLength,generator:j.asset?.generator,asset:j.asset};
 }
})});
