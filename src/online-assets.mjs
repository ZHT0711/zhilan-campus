// Verify network bytes before decompression or GLTF parsing; one request per model.
export function createOnlineAssetStore({paths,proofs,urls,decode,
 fetchImpl=(...args)=>fetch(...args),digest=bytes=>crypto.subtle.digest('SHA-256',bytes),
 urlAPI=URL,timeoutMs=20000,timers={setTimeout:(...args)=>setTimeout(...args),clearTimeout:id=>clearTimeout(id)},onState=()=>{}}){
 const pending=new Map,has=(object,key)=>Object.prototype.hasOwnProperty.call(object,key);
 if(!Number.isFinite(timeoutMs)||timeoutMs<=0||timeoutMs>20000)throw Error('Invalid model deadline');
 const emit=(name,phase,error='')=>onState(name,{phase,error});
 const sha=async bytes=>Array.from(new Uint8Array(await digest(bytes)),n=>n.toString(16).padStart(2,'0')).join('');
 function reference(name){
  if(!/^[A-Za-z][A-Za-z0-9]*$/.test(name)||!has(paths,name)||paths[name]!=='web-assets/'+name+'.glb.gz'||!has(proofs,name))throw Error('Unknown online model');
  const proof=proofs[name];
  if(!proof||![proof.bytes,proof.packed_bytes].every(n=>Number.isSafeInteger(n)&&n>=20&&n<=268435456)||
   ![proof.sha256,proof.packed_sha256].every(s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s)))throw Error('Invalid model reference');
  return proof;
 }
 async function body(response,limit,controller){
  const declared=Number(response.headers?.get('content-length'));
  if(declared>limit)throw Error('Model response exceeds expected size');
  if(!response.body?.getReader){
   const bytes=new Uint8Array(await response.arrayBuffer());
   if(bytes.length>limit)throw Error('Model response exceeds expected size');
   return bytes;
  }
  const reader=response.body.getReader(),parts=[];let size=0;
  try{
   for(;;){const {done,value}=await reader.read();if(done)break;
    size+=value.length;
    if(size>limit){controller.abort();throw Error('Model response exceeds expected size')}
    parts.push(value);
   }
  }finally{reader.releaseLock()}
  const bytes=new Uint8Array(size);let offset=0;
  for(const part of parts){bytes.set(part,offset);offset+=part.length}
  return bytes;
 }
 function preload(name){
  const proof=reference(name);
  if(urls.has(name)){emit(name,'verified');return Promise.resolve(urls.get(name))}
  if(pending.has(name))return pending.get(name).promise;
  const attempt={controller:new AbortController,expired:false,promise:null,reject:null};
  const interruption=new Promise((_,reject)=>{attempt.reject=reject});
  const timer=timers.setTimeout(()=>{
   attempt.expired=true;attempt.controller.abort();attempt.reject(Error('Model request timed out'));
  },timeoutMs);
  const operation=(async()=>{
   const response=await fetchImpl(paths[name],{signal:attempt.controller.signal,cache:'no-cache'});
   if(!response.ok)throw Error('Model HTTP '+response.status);
   const packed=await body(response,Math.max(proof.bytes,proof.packed_bytes),attempt.controller);
   let data=packed;
   if(packed[0]===31&&packed[1]===139){
    if(packed.length!==proof.packed_bytes||await sha(packed)!==proof.packed_sha256)throw Error('Model gzip checksum mismatch');
    // The verified trailer bounds fflate's output allocation to the known GLB size.
    if(new DataView(packed.buffer,packed.byteOffset,packed.byteLength).getUint32(packed.length-4,true)!==proof.bytes)throw Error('Model gzip size mismatch');
    data=decode(packed,{out:new Uint8Array(proof.bytes)});
   }
   if(data.length!==proof.bytes)throw Error('Model decoded size mismatch');
   const header=new DataView(data.buffer,data.byteOffset,data.byteLength);
   if(header.getUint32(0,true)!==0x46546c67||header.getUint32(4,true)!==2||header.getUint32(8,true)!==data.length)throw Error('Invalid Sculta GLB header');
   if(await sha(data)!==proof.sha256)throw Error('Model GLB checksum mismatch');
   if(pending.get(name)!==attempt||attempt.controller.signal.aborted)throw Error('Model request cancelled');
   const blob=new Blob([data],{type:'model/gltf-binary'}),entry={blob,url:urlAPI.createObjectURL(blob)};
   urls.set(name,entry);emit(name,'verified');return entry;
  })();
  attempt.promise=Promise.race([operation,interruption]).catch(error=>{
   const failure=attempt.expired?Error('Model request timed out'):error;
   if(pending.get(name)===attempt)emit(name,'error',failure.message);
   throw failure;
  }).finally(()=>{
   timers.clearTimeout(timer);
   if(pending.get(name)===attempt)pending.delete(name);
  });
  pending.set(name,attempt);emit(name,'loading');return attempt.promise;
 }
 function invalidate(name){
  const attempt=pending.get(name);
  if(attempt){pending.delete(name);attempt.controller.abort();attempt.reject(Error('Model request cancelled'))}
  const entry=urls.get(name);if(entry)urlAPI.revokeObjectURL(entry.url);urls.delete(name);
 }
 return Object.freeze({preload,invalidate,get pendingCount(){return pending.size}});
}
