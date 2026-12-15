import {readFileSync,renameSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import {spawnSync} from 'node:child_process';
const dir=dirname(fileURLToPath(import.meta.url)),root=dirname(dir);
const rows=JSON.parse(readFileSync(join(dir,'model-map.json'),'utf8')).models;
const wanted=new Set(process.argv.slice(2));
if([...wanted].some(k=>!rows.some(r=>r.source==='src/'+k+'.sculta')))throw Error('Unknown model');
for(const r of rows){
 const name=r.source.slice(4,-7);
 if(wanted.size&&!wanted.has(name))continue;
 const run=spawnSync(process.execPath,[join(dir,'export.mjs'),name,'model'],{cwd:dir,stdio:['ignore','ignore','inherit']});
 if(run.status!==0)throw Error('Export failed: '+name);
 renameSync(join(dir,name+'.glb'),join(root,r.model));console.log(name);
}
