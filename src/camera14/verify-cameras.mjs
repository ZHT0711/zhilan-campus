import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {dirname,join,basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {spawnSync} from 'node:child_process';
const here=dirname(fileURLToPath(import.meta.url)),src=dirname(here),root=dirname(src);
const json=p=>JSON.parse(readFileSync(p,'utf8')),hash=b=>createHash('sha256').update(b).digest('hex');
const map=json(join(src,'view-previews/camera-map.json')),views=json(join(src,'views.json')).views;
if(!map.complete||map.view_count!==views.length||map.captures.length!==views.length)throw Error('Incomplete camera map');
const html=readFileSync(join(root,'index.html'),'utf8');
const match=html.match(/(?:const\s+|,)viewpics=(\{[\s\S]*?\}),routes=/);
const embedded=html.match(/const assets=(\{[\s\S]*?\}),pics=/);
if(!match||!embedded)throw Error('Missing index-keyed gallery or Sculta assets');
const pics=JSON.parse(match[1]),assets=JSON.parse(embedded[1]);
const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\s*>/gi)];
const bundle=hash(Buffer.from(scripts.at(-1)[1].trim()));
if(bundle!==map.input_viewer_bundle_sha256)throw Error('Camera captures use a different viewer bundle');
const seen=new Set;
for(const r of map.captures){
 if(seen.has(r.index)||r.index<0||r.index>=views.length)throw Error('Duplicate or invalid camera index');seen.add(r.index);
 const v=views[r.index];
 if(r.title!==v[0]||r.model!==(v[6]||'Campus'))throw Error('Camera/view mismatch');
 if(!r.ready||r.calls<=0||r.rendered!==r.index||r.selected!==r.index||r.rendered_frames_after_ready<map.frames_required)throw Error('Insufficient rendered-frame evidence');
 if(![...r.eye,...r.target,r.fov,r.aspect].every(Number.isFinite)||r.aspect!==1)throw Error('Invalid camera parameters');
 for(const [key,value]of [['presetEye',v[1]],['presetTarget',v[2]],['presetFov',v[3]]])
  if(key in r&&JSON.stringify(r[key])!==JSON.stringify(value))throw Error('Captured preset changed');
 if(basename(r.output)!==r.output)throw Error('Unsafe camera PNG path');
 const png=readFileSync(join(src,'view-previews',r.output));
 if(hash(png)!==r.output_sha256||png.readUInt32BE(16)!==1180||png.readUInt32BE(20)!==1180)throw Error('Camera PNG changed');
 if(!pics[r.index]||!Buffer.from(pics[r.index],'base64').equals(png))throw Error('Embedded gallery does not match capture');
 const glb=readFileSync(join(root,'models',r.model+'.glb'));
 if(hash(glb)!==r.source_sha256||!gunzipSync(Buffer.from(assets[r.model],'base64')).equals(glb))throw Error('Sculta source model changed');
}
const bootstrap=join(root,'.rebuild-check/bootstrap.html');
const prepare=spawnSync(process.execPath,[join(here,'prepare-capture.mjs')],{cwd:root,stdio:'inherit'});
if(prepare.status!==0||!existsSync(bootstrap)||hash(readFileSync(bootstrap))!==map.html_sha256)throw Error('Capture bootstrap does not rebuild byte-for-byte');
const result={passed:true,view_count:views.length,png_count:seen.size,viewport:[1180,1180],
 viewer_bundle_sha256:bundle,bootstrap_html_sha256:map.html_sha256,
 pixel_replay:'Browser/GPU-dependent; stored capture hashes and source models verified'};
mkdirSync(join(root,'.rebuild-check'),{recursive:true});
writeFileSync(join(root,'.rebuild-check/cameras.json'),JSON.stringify(result,null,2)+'\n');
console.log('Verified',seen.size,'actual-camera PNGs, embedded gallery, models and bootstrap');
