import {loadSculta} from 'sculta-3d';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {dirname,join,resolve,sep} from 'node:path';
const dir=dirname(fileURLToPath(import.meta.url)),root=dirname(dir);
const hash=b=>createHash('sha256').update(b).digest('hex');
const rows=JSON.parse(readFileSync(join(dir,'preview-map.json'),'utf8'));
const requested=new Set(process.argv.slice(2)),results=[];
if([...requested].some(k=>!rows.some(r=>r.key===k)))throw Error('Unknown preview');
const engine=await loadSculta();
for(const row of rows){
 if(requested.size&&!requested.has(row.key))continue;
 if(row.kind&&row.kind!=='sculta-preset')throw Error('Snapshots are not presets');
 for(const path of [row.source,row.output])if(!resolve(dir,path).startsWith(dir+sep))throw Error('Unsafe path');
 const session=engine.createSession(),lines=readFileSync(join(dir,row.source),'utf8').trim().split(/\r?\n/);
 for(let i=0;i<lines.length;i+=2450){
  const obs=session.eval(lines.slice(i,i+2450).join('\n'),{dialect:'pipe',strict:true});
  if(!obs.ok)throw Error(row.key+': '+obs.text);
 }
 const png=session.exportScenePngBytes(row.size,row.view),sha256=hash(png);
 const original=readFileSync(join(dir,row.output));
 if(hash(original)!==row.sha256||sha256!==row.sha256)throw Error('Preview differs: '+row.key);
 results.push({key:row.key,sha256,byte_exact:true});console.log(row.key,'byte-exact');
}
mkdirSync(join(root,'.rebuild-check'),{recursive:true});
writeFileSync(join(root,'.rebuild-check/previews.json'),JSON.stringify(results,null,2)+'\n');
