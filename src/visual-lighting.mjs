import * as T from 'three';

// Display-only daylight study, not the photographed sun position.
// No mesh, material colour, opacity, transmission, or camera is rewritten.
export function shadowPlan(eye,target,aspect=1){
 for(const p of [eye,target])if(!Array.isArray(p)||p.length!==3||![p[0],p[1],p[2]].every(Number.isFinite))throw Error('Invalid lighting point');
 if(!Number.isFinite(aspect)||aspect<=0)throw Error('Invalid lighting aspect');
 const distance=Math.hypot(...eye.map((v,i)=>v-target[i]));
 return {enabled:distance<=180,radius:Math.min(72,Math.max(12,distance*.58)),center:target.slice(),mapSize:1024};
}

export function shadowEligible(geometry,material){
 if(!material||Array.isArray(material)||material.transparent||material.opacity<1)return false;
 if(!geometry?.attributes?.position)return false;
 const bounds=geometry.boundingBox||new T.Box3().setFromBufferAttribute(geometry.attributes.position);
 const size=bounds.getSize(new T.Vector3());
 if(!size)return false;
 const max=Math.max(size.x,size.y,size.z);
 // Tiny lettering is already real geometry; avoid an extra shadow draw for it.
 return Number.isFinite(max)&&max>=.18&&max<=1000;
}

export function makeEnvironmentPixels(width=128,height=64){
 // Bound total allocation, not aspect ratio: at most 8 MiB of RGBA pixels.
 if(!Number.isInteger(width)||!Number.isInteger(height)||width<2||height<2||width*height>2097152)throw Error('Invalid environment size');
 const data=new Uint8Array(width*height*4);
 for(let y=0;y<height;y++){
  const up=Math.cos(Math.PI*(y+.5)/height),horizon=Math.exp(-Math.abs(up)*7);
  const a=up>=0?[122,157,186]:[90,88,78],b=[218,224,222];
  for(let x=0;x<width;x++){
   const offset=(y*width+x)*4;
   for(let c=0;c<3;c++)data[offset+c]=Math.round(a[c]*(1-horizon)+b[c]*horizon);
   data[offset+3]=255;
  }
 }
 return data;
}

export function createVisualLighting(renderer,scene,sky,sun){
 const texture=new T.DataTexture(makeEnvironmentPixels(),128,64,T.RGBAFormat);
 texture.colorSpace=T.SRGBColorSpace;texture.mapping=T.EquirectangularReflectionMapping;texture.needsUpdate=true;
 const generator=new T.PMREMGenerator(renderer);let environment=null;
 try{environment=generator.fromEquirectangular(texture)}
 catch(error){console.warn('Daylight reflection unavailable; retaining original lighting',error.message)}
 finally{generator.dispose();texture.dispose()}
 renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;
 sun.shadow.mapSize.set(1024,1024);sun.shadow.bias=-.00015;sun.shadow.normalBias=.08;
 sun.shadow.camera.near=.5;sun.shadow.camera.far=500;
 scene.add(sun.target);
 let enhanced=!!environment;
 const direction=new T.Vector3(-133,222,140).normalize().multiplyScalar(260);
 return {
  get enhanced(){return enhanced},
  toggle(){if(environment)enhanced=!enhanced},
  update(camera,target,invalidate=false){
   const plan=shadowPlan(camera.position.toArray(),target.toArray(),camera.aspect);
   renderer.toneMapping=enhanced?T.ACESFilmicToneMapping:T.NoToneMapping;
   renderer.toneMappingExposure=1.08;
   scene.environment=enhanced?environment.texture:null;
   scene.environmentIntensity=.52;
   sky.intensity=enhanced?1.48:1.86;sun.intensity=enhanced?2.9:2.68;
   renderer.shadowMap.enabled=sun.castShadow=enhanced&&plan.enabled;
   if(enhanced){
    // Stable world-space sunlight; a bounded shadow frustum follows the view.
    sun.target.position.copy(target);sun.position.copy(target).add(direction);
   }else{sun.target.position.set(0,0,0);sun.position.set(-133,222,140)}
   const s=sun.shadow.camera,r=plan.radius,previous=s.userData.lightingStamp;
   const stamp=JSON.stringify([enhanced,plan.enabled,r,...plan.center]);
   s.left=s.bottom=-r;s.right=s.top=r;s.updateProjectionMatrix();
   if(previous!==stamp||invalidate)renderer.shadowMap.needsUpdate=true;
   s.userData.lightingStamp=stamp;
   return {mode:enhanced?'daylight':'original',shadows:renderer.shadowMap.enabled,radius:r,mapSize:plan.mapSize};
  },
  dispose(){environment?.dispose();sun.shadow.map?.dispose()}
 };
}
