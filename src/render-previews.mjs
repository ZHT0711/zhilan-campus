import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import {spawnSync} from 'node:child_process';
const dir=dirname(fileURLToPath(import.meta.url));
const wanted=new Set(process.argv.slice(2));
const rows=JSON.parse(readFileSync(join(dir,'preview-map.json'),'utf8'));
if([...wanted].some(k=>!rows.some(r=>r.key===k)))throw Error('Unknown preview key');
for(const r of rows){
 if(wanted.size&&!wanted.has(r.key))continue;
 const run=spawnSync(process.execPath,[join(dir,'export.mjs'),r.source.replace(/\.sculta$/,''),'fast',r.output.replace(/\.png$/,''),String(r.size),r.view],{cwd:dir,stdio:['ignore','ignore','inherit']});
 if(run.status!==0)throw Error('Preview failed: '+r.key);
 console.log(r.key,r.source,r.view,r.size);
}
