import {loadSculta} from 'sculta-3d';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
const dir=dirname(fileURLToPath(import.meta.url)),root=dirname(dir);
const hash=b=>createHash('sha256').update(b).digest('hex');
const engine=await loadSculta(),rows=JSON.parse(readFileSync(join(dir,'model-map.json'),'utf8')).models;
const requested=new Set(process.argv.slice(2)),results=[];
if([...requested].some(k=>!rows.some(r=>r.source==='src/'+k+'.sculta')))throw Error('Unknown model');
for(const row of rows){
 const name=row.source.slice(4,-7);if(requested.size&&!requested.has(name))continue;
 const input=readFileSync(join(root,row.source));
 if(hash(input)!==row.source_sha256)throw Error('Source changed: '+name);
 const s=engine.createSession(),lines=input.toString('utf8').trim().split(/\r?\n/);
 let last;const health=new Set();
 for(let i=0;i<lines.length;i+=2450){
  last=s.eval(lines.slice(i,i+2450).join('\n'),{dialect:'pipe',strict:true});
  if(!last.ok)throw Error(name+': '+last.text);
  for(const m of last.text.matchAll(/^- ([^:\n]+):[^\n]+WT=ok NM=0 B=0 /gm))health.add(m[1]);
 }
 const header=last.text.match(/parts=(\d+)(?: insts=(\d+))?/);
 if(!header||health.size!==Number(header[1]))throw Error('Unverified part health: '+name);
 const output=s.exportSceneBytes('glb'),actual=hash(output),same=actual===row.model_sha256;
 results.push({name,parts:Number(header[1]),instances:Number(header[2]||0),WT:'ok',NM:0,B:0,sha256:actual,byte_exact:same});
 console.log(name,Number(header[1])+Number(header[2]||0),same?'byte-exact':'MISMATCH');
 if(!same)throw Error('GLB differs from original: '+name);
}
mkdirSync(join(root,'.rebuild-check'),{recursive:true});
writeFileSync(join(root,'.rebuild-check/models.json'),JSON.stringify(results,null,2)+'\n');
