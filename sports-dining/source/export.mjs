// Sculta 0.4.6. Source geometries and instances, in batches as in the original project.
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath,pathToFileURL} from 'node:url';import {createHash} from 'node:crypto';import {gunzipSync} from 'node:zlib';
const dir=path.dirname(fileURLToPath(import.meta.url)),root=path.dirname(dir),read=x=>fs.readFileSync(path.join(dir,x)),sha=b=>createHash('sha256').update(b).digest('hex');
const enginePath=process.env.SCULTA_MODULE;
const {loadSculta}=await import(enginePath?pathToFileURL(enginePath).href:'sculta-3d'); const engine=await loadSculta();
for(const sub of ['models','previews','checks'])fs.mkdirSync(path.join(root,sub),{recursive:true});
function strict(lines){const sess=engine.createSession();let log='';for(let i=0;i<lines.length;i+=2450){let obs=sess.eval(lines.slice(i,i+2450).join('\n'),{strict:true,dialect:'pipe'});if(!obs.ok)throw Error(obs.text);log+=obs.text+'\n'}return [sess,log]}
function check(name,view,size){
const orig=name=='Baseline',buf=orig?gunzipSync(read('original.sculta.gz')):read(name+'.sculta');const lines=buf.toString('utf8').trim().split(/\r?\n/);let proof=[lines[0]],count=0;const entities=new Map();
for(let l of lines.slice(1)){
 const a=l.match(/^inst\((.*),at=\[(.*)\],group="(.*)",name="i(\d+)"\)$/);
 if(a){const xyz=a[2].match(/\([^()]+\)/g);proof.push('p'+a[4]+' = '+a[1]+' | move'+xyz[0]+' | group("'+a[3]+'")');count+=xyz.length;entities.set(a[4],a[3]);}
 else {if(!l.startsWith('p'))throw Error(l.slice(0,80));proof.push(l);count++;entities.set(l.split(' ')[0].slice(1),l.split('group("')[1].split('"')[0])}
}
if(entities.size!==proof.length-1)throw Error('duplicate id');
const test=strict(proof)[1],ok=[...test.matchAll(/^- p(\d+): .*?WT=ok NM=0 B=0 /gm)];if(new Set(ok.map(q=>q[1])).size!==proof.length-1)throw Error(name+' prototype check '+ok.length+' / '+(proof.length-1));
const [session,log]=strict(lines),glb=Buffer.from(session.exportSceneBytes('glb'));const j=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)).toString());const nodes=j.nodes.filter(n=>n.mesh!==undefined);if(nodes.length!==count||glb.readUInt32LE(8)!==glb.length||glb.readUInt32LE(4)!==2)throw Error(name+' failed node/GLB validation '+nodes.length+' / '+count);
const issues=session.lint({includeRawBox:false}).findings,overlap=issues.filter(r=>r.code==='PART_INTERSECTION');const group=s=>entities.get(s.split('_')[0].slice(1));const fx=overlap.map(x=>{const ids=x.part.split('<->');return {parts:x.part,groups:ids.map(group)}});
const counts={};for(let r of issues)counts[r.code]=(counts[r.code]||0)+1;
const result={name,sha256:sha(glb),sourceSHA256:sha(buf),entities:count,prototypes:ok.length,strict:true,WT:'ok',NM:0,B:0,lint:counts,intersections:fx};
if(!orig){fs.writeFileSync(path.join(root,'models',name+'.glb'),glb);fs.writeFileSync(path.join(root,'previews',name+'.png'),session.exportScenePngBytes(size,view));}
fs.writeFileSync(path.join(root,'checks',name+'.json'),JSON.stringify(result,null,2));console.log(name,count,ok.length,counts,glb.length,sha(glb).slice(0,12));
}
const tasks={Kitchen:['iso',1440],Field:['iso',1900],Stand:['iso',1600],Gym:['back',1600],Hall:['iso',1600],Campus:['iso',2048],Baseline:[]};for (let key of process.argv.length>2?process.argv.slice(2):Object.keys(tasks))check(key,...tasks[key]);
