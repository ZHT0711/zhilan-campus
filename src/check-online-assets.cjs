// Actual network failure contracts, with the same fflate decoder as the viewer.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const crypto=require('node:crypto'),zlib=require('node:zlib');
const {pathToFileURL}=require('node:url');
const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const fixture=Buffer.alloc(28);fixture.write('glTF');fixture.writeUInt32LE(2,4);
fixture.writeUInt32LE(28,8);fixture.writeUInt32LE(8,12);fixture.writeUInt32LE(0x4e4f534a,16);fixture.write('{"a":1} ',20);
const packed=zlib.gzipSync(fixture),proof={bytes:fixture.length,sha256:hash(fixture),packed_bytes:packed.length,packed_sha256:hash(packed)};
let create,decode,passed=0;
function response(bytes=packed,status=200){return new Response(bytes,{status})}
function harness(options={}){
 const urls=new Map,requests=[],created=[],revoked=[],states=[];
 const {fetchImpl:customFetch,...settings}=options;
 const store=create({paths:{Test:'web-assets/Test.glb.gz'},proofs:{Test:proof},urls,decode,
  digest:bytes=>crypto.webcrypto.subtle.digest('SHA-256',bytes),
  fetchImpl:async(...args)=>{requests.push(args);return customFetch?customFetch(...args):response()},
  urlAPI:{createObjectURL(blob){created.push(blob);return 'blob:verified-'+created.length},revokeObjectURL(url){revoked.push(url)}},
  onState:(name,state)=>states.push({name,...state}),...settings});
 return {store,urls,requests,created,revoked,states};
}
async function check(name,fn){await fn();passed++;console.log('PASS '+name)}
(async()=>{
 ({createOnlineAssetStore:create}=await import(pathToFileURL(path.join(__dirname,'online-assets.mjs')).href));
 ({gunzipSync:decode}=await import('three/addons/libs/fflate.module.js'));
 await check('Concurrent consumers share one download and one verified Blob',async()=>{
  const h=harness(),a=h.store.preload('Test'),b=h.store.preload('Test');assert.equal(a,b);
  const [first,second]=await Promise.all([a,b]);assert.equal(first,second);
  assert.equal(h.requests.length,1);assert.equal(h.created.length,1);
  assert.deepEqual(Buffer.from(await first.blob.arrayBuffer()),fixture);
  assert.ok(h.requests[0][1].signal instanceof AbortSignal);assert.equal(h.requests[0][1].cache,'no-cache');
  assert.equal(h.store.pendingCount,0);assert.equal(h.states.at(-1).phase,'verified');
  assert.equal(await h.store.preload('Test'),first);assert.equal(h.requests.length,1);
 });
 await check('HTTP-decoded raw GLB is accepted only with exact source bytes',async()=>{
  const h=harness({fetchImpl:async()=>response(fixture)});await h.store.preload('Test');assert.equal(h.created.length,1);
 });
 await check('Changed GLB with intact magic is rejected before a Blob exists',async()=>{
  const changed=Buffer.from(fixture);changed[changed.length-1]^=1;
  const h=harness({fetchImpl:async()=>response(changed)});
  await assert.rejects(h.store.preload('Test'),/GLB checksum/);assert.equal(h.created.length,0);assert.equal(h.urls.size,0);
 });
 await check('Changed gzip is rejected before decompression',async()=>{
  const changed=Buffer.from(packed);changed[changed.length-1]^=1;let decoded=0;
  const h=harness({fetchImpl:async()=>response(changed),decode:()=>{decoded++;throw Error('must not decode')}});
  await assert.rejects(h.store.preload('Test'),/gzip checksum/);assert.equal(decoded,0);assert.equal(h.created.length,0);
 });
 await check('HTTP failure is shared and a later retry downloads successfully',async()=>{
  let calls=0;const h=harness({fetchImpl:async()=>response(packed,++calls===1?503:200)});
  const outcomes=await Promise.allSettled([h.store.preload('Test'),h.store.preload('Test')]);
  assert.ok(outcomes.every(r=>r.status==='rejected'&&/HTTP 503/.test(r.reason.message)));
  assert.equal(h.store.pendingCount,0);await h.store.preload('Test');assert.equal(calls,2);assert.equal(h.created.length,1);
 });
 await check('Unknown model or malformed reference never starts network I/O',async()=>{
  const h=harness();for(const name of ['Unknown','../Test','__proto__','constructor'])assert.throws(()=>h.store.preload(name),/Unknown/);
  const malformed=harness({proofs:{Test:{...proof,bytes:NaN}}});assert.throws(()=>malformed.store.preload('Test'),/reference/);
  assert.equal(h.requests.length,0);assert.equal(malformed.requests.length,0);
 });
 await check('Oversized Content-Length is rejected without reading its body',async()=>{
  let read=0;const h=harness({fetchImpl:async()=>({ok:true,headers:{get:()=>String(proof.packed_bytes+100)},arrayBuffer:async()=>{read++;return new ArrayBuffer(0)}})});
  await assert.rejects(h.store.preload('Test'),/expected size/);assert.equal(read,0);
 });
 await check('An oversized streamed body aborts the request',async()=>{
  const h=harness({fetchImpl:async()=>response(new Uint8Array(proof.packed_bytes+100))});
  await assert.rejects(h.store.preload('Test'),/expected size/);assert.ok(h.requests[0][1].signal.aborted);assert.equal(h.created.length,0);
 });
 await check('Truncated raw GLB never reaches parsing',async()=>{
  const h=harness({fetchImpl:async()=>response(fixture.subarray(0,20))});
  await assert.rejects(h.store.preload('Test'),/decoded size/);assert.equal(h.created.length,0);
 });
 await check('Even a matching hash cannot authorize an invalid GLB header',async()=>{
  const invalid=Buffer.from(fixture);invalid.writeUInt32LE(1,4);
  const h=harness({fetchImpl:async()=>response(invalid),proofs:{Test:{...proof,sha256:hash(invalid)}}});
  await assert.rejects(h.store.preload('Test'),/GLB header/);assert.equal(h.created.length,0);
 });
 await check('A stalled fetch times out, aborts, and does not poison retry',async()=>{
  let resolveOld,calls=0;
  const h=harness({timeoutMs:30,fetchImpl:()=>++calls===1?new Promise(resolve=>{resolveOld=resolve}):Promise.resolve(response())});
  await assert.rejects(h.store.preload('Test'),/timed out/);assert.ok(h.requests[0][1].signal.aborted);
  assert.equal(h.store.pendingCount,0);const newer=await h.store.preload('Test');
  resolveOld(response());await new Promise(resolve=>setTimeout(resolve,10));
  assert.equal(h.urls.get('Test'),newer);assert.equal(h.created.length,1);assert.equal(h.store.pendingCount,0);
 });
 await check('Deadline covers response-body stalls after headers arrive',async()=>{
  const h=harness({timeoutMs:30,fetchImpl:async()=>({ok:true,headers:{get:()=>null},arrayBuffer:()=>new Promise(()=>{})})});
  await assert.rejects(h.store.preload('Test'),/timed out/);assert.equal(h.created.length,0);assert.equal(h.store.pendingCount,0);
 });
 await check('Invalidation cancels an old attempt without deleting a new one',async()=>{
  let resolveOld,calls=0;const h=harness({fetchImpl:()=>++calls===1?new Promise(resolve=>{resolveOld=resolve}):Promise.resolve(response())});
  const old=h.store.preload('Test');const rejection=assert.rejects(old,/cancelled/);h.store.invalidate('Test');
  const newer=await h.store.preload('Test');resolveOld(response());await rejection;await new Promise(resolve=>setTimeout(resolve,10));
  assert.equal(h.urls.get('Test'),newer);assert.equal(h.created.length,1);assert.equal(h.store.pendingCount,0);
 });
 await check('Invalidating parsed-model failure revokes the old URL and permits retry',async()=>{
  const h=harness();const old=await h.store.preload('Test');h.store.invalidate('Test');
  assert.deepEqual(h.revoked,[old.url]);const fresh=await h.store.preload('Test');assert.notEqual(fresh.url,old.url);assert.equal(h.requests.length,2);
 });
 const root=path.dirname(__dirname),manifest=JSON.parse(fs.readFileSync(path.join(root,'web-assets/manifest.json'),'utf8'));
 await check('All published Sculta model payloads pass the real decoder and byte checks',async()=>{
  for(const row of manifest.models){
   const source=fs.readFileSync(path.join(root,'models',row.name+'.glb')),gzip=fs.readFileSync(path.join(root,row.output));
   const urls=new Map,store=create({paths:{[row.name]:row.output},proofs:{[row.name]:{bytes:source.length,sha256:row.model_sha256,packed_bytes:gzip.length,packed_sha256:row.sha256}},urls,decode,
    digest:bytes=>crypto.webcrypto.subtle.digest('SHA-256',bytes),
    fetchImpl:async()=>response(gzip),urlAPI:{createObjectURL:()=> 'blob:check',revokeObjectURL(){}}});
   assert.deepEqual(Buffer.from(await (await store.preload(row.name)).blob.arrayBuffer()),source,row.name);store.invalidate(row.name);
  }
  assert.equal(manifest.models.length,21);
 });
 console.log(JSON.stringify({passed:true,checks:passed,published_model_payloads:manifest.models.length,unit_deadline_ms:30,runtime_deadline_ms:20000}));
})().catch(error=>{console.error(error);process.exitCode=1});
