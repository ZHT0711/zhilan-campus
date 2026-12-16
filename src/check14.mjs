// Read-only reference checks; optional full verification writes only .rebuild-check.
import {readFileSync,writeFileSync,mkdirSync,readdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {dirname,join,resolve,sep} from 'node:path';
import {spawnSync} from 'node:child_process';
const dir=dirname(fileURLToPath(import.meta.url)),root=dirname(dir);
const args=new Set(process.argv.slice(2));
if([...args].some(a=>!['--full','--normalize-html'].includes(a)))throw Error('Unknown option');
const hash=b=>createHash('sha256').update(b).digest('hex');
const json=p=>JSON.parse(readFileSync(p,'utf8'));
const proof=json(join(dir,'reproducibility.json'));
if(proof.version!==14)throw Error('Not a V14 reference');
const models=json(join(dir,'model-map.json')).models,previews=json(join(dir,'preview-map.json'));
const privatePattern=/(\u0073kowosy|(?<![A-Za-z0-9])[A-Z]:[\\/]|file:\/\/\/|github\u005fpat_|gh[pousr]_[A-Za-z0-9]{30}|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|\u0041gentMemory|Cookie\s*[:=]|Bearer\s+[A-Za-z0-9._-]{20})/i;
function scan(base){for(const item of readdirSync(base,{withFileTypes:true})){
 if(['node_modules','.git','.rebuild-check','__pycache__'].includes(item.name))continue;
 const path=join(base,item.name);
 if(item.isSymbolicLink())throw Error('Public source symlink: '+item.name);
 if(item.isDirectory())scan(path);
 else if(/\.(?:py|js|mjs|cjs|css|html|md|json|sculta|txt)$/.test(item.name)&&privatePattern.test(readFileSync(path,'utf8')))
  throw Error('Private content: '+item.name);
}}
// The checker contains the pattern itself; source code checks omit this exact file.
function safePath(base,path){const p=resolve(base,path);if(!p.startsWith(resolve(base)+sep))throw Error('Unsafe manifest path');return p;}
for(const r of models){
 if(hash(readFileSync(safePath(root,r.source)))!==r.source_sha256)throw Error('Source hash changed');
 if(hash(readFileSync(safePath(root,r.model)))!==r.model_sha256)throw Error('Model hash changed');
}
for(const r of previews){
 if(r.kind!=='sculta-preset')throw Error('Snapshot mixed into preview-map');
 const png=readFileSync(safePath(dir,r.output));
 if(hash(png)!==r.sha256||png.readUInt32BE(16)!==r.size||png.readUInt32BE(20)!==r.size)throw Error('Preview mismatch: '+r.key);
 readFileSync(safePath(dir,r.source));
}
const views=json(join(dir,'views.json')).views;
if(proof.model_count!==models.length||proof.preview_count!==previews.length||proof.view_count!==views.length)throw Error('Counts mismatch');
for(const r of views){if(!previews.some(p=>p.key===r[5]))throw Error('Viewer preview missing');
 if(!models.some(m=>m.model==='models/'+(r[6]||'Campus')+'.glb'))throw Error('Viewer model missing');}
for(const version of ['', 'history/v12', 'history/v13']){
 const base=join(dir,version),actual=json(join(base,'routes.json')),expected=json(join(base,'routes.expected.json'));
 if(JSON.stringify(actual)!==JSON.stringify(expected)||actual.errors.length)throw Error('Route mismatch: '+version);
}
const original=readFileSync(join(root,'index.html'));
if(hash(original)!==proof.html_sha256)throw Error('HTML reference changed');
const run=(command,argv,env={})=>{
 const p=spawnSync(command,argv,{cwd:root,stdio:'inherit',env:{...process.env,...env}});
 if(p.status!==0)throw Error('Verification failed: '+argv.join(' '));
};
mkdirSync(join(root,'.rebuild-check'),{recursive:true});
const output=join(root,'.rebuild-check/index.html');
run(process.execPath,[join(dir,'pack.cjs')],{ZHILAN_HTML_OUTPUT:output,ZHILAN_NORMALIZE_HTML:args.has('--normalize-html')?'1':'0'});
if(!readFileSync(output).equals(original))throw Error('HTML does not rebuild byte-for-byte');
if(proof.snapshots_count)run(process.execPath,[join(dir,'camera14/verify-cameras.mjs')]);
let full=false;
if(args.has('--full')){
 run(process.execPath,[join(dir,'verify-rebuild.mjs')]);
 run(process.execPath,[join(dir,'verify-previews.mjs')]);
 for(const version of ['', 'v12','v13']){
  const scratch=join(root,'.rebuild-check','routes-'+(version||'v14'));
  run(process.execPath,[join(dir,'prepare-routes.mjs'),...(version?[version]:[]),'--output',scratch]);
  run(process.env.SCULTA_PYTHON||'python',[join(scratch,'route_test.py')],{
   SCULTA_CLI:process.env.SCULTA_CLI||join(root,'node_modules/sculta-3d/bin/sculta.mjs')});
  const base=join(dir,...(version?['history',version]:[]));
  if(JSON.stringify(json(join(scratch,'routes.json')))!==JSON.stringify(json(join(base,'routes.expected.json'))))throw Error('Recomputed route changed: '+version);
 }
 const mm=json(join(root,'.rebuild-check/models.json')),pp=json(join(root,'.rebuild-check/previews.json'));
 if(mm.length!==models.length||!mm.every(r=>r.byte_exact&&r.WT==='ok'&&r.NM===0&&r.B===0)||pp.length!==previews.length||!pp.every(r=>r.byte_exact))throw Error('Incomplete full proof');
 full=true;
}
// Exclude the checker itself from content scanning; its regex is not a credential.
for(const item of readdirSync(dir,{withFileTypes:true})){
 if(item.name==='check14.mjs')continue;
 const path=join(dir,item.name);if(item.isDirectory())scan(path);
 else if(/\.(?:py|js|mjs|cjs|css|html|md|json|sculta|txt)$/.test(item.name)&&privatePattern.test(readFileSync(path,'utf8')))throw Error('Private content: '+item.name);
}
run(process.execPath,[join(dir,'check-public.mjs')]);
const result={version:14,full,model_count:models.length,preview_count:previews.length,
 view_count:views.length,html_byte_exact:true,html_sha256:hash(original),
 historical_versions:[12,13],current_routes:proof.routes};
writeFileSync(join(root,'.rebuild-check/maintenance14.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
