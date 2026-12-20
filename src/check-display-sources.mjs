import {readFileSync,writeFileSync,mkdirSync,mkdtempSync,copyFileSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import assert from 'node:assert/strict';
const src=dirname(fileURLToPath(import.meta.url)),root=dirname(src),out=join(root,'.rebuild-check/visual18');
mkdirSync(out,{recursive:true});
const files=['build-online.cjs','views.json','model-map.json','preview-map.json','camera-map.json','viewer.js','visual-lighting.mjs','template.html'];
const before=new Map(files.map(name=>[name,readFileSync(join(src,name))])),cases=[];
for(const changed of ['viewer.js','visual-lighting.mjs','template.html']){
 const scratch=mkdtempSync(join(out,'stale-')),destination=join(scratch,'src');mkdirSync(destination);
 for(const name of files)copyFileSync(join(src,name),join(destination,name));
 writeFileSync(join(destination,changed),Buffer.concat([before.get(changed),Buffer.from('\n')]));
 const run=spawnSync(process.execPath,[join(destination,'build-online.cjs')],{encoding:'utf8',env:{...process.env,NODE_PATH:join(root,'node_modules')}});
 assert.notEqual(run.status,0);
 assert.ok(run.stderr.includes('Display source changed; regenerate actual-camera PNGs: '+changed),run.stderr);
 cases.push({source:changed,stale_capture_rejected:true});
}
for(const [name,bytes]of before)assert.ok(readFileSync(join(src,name)).equals(bytes),'Source changed during negative check');
writeFileSync(join(out,'display-guards.json'),JSON.stringify({passed:true,cases,input_sources_unchanged:true},null,2)+'\n');
console.log('Passed 3 stale display-source negative checks; inputs unchanged');
