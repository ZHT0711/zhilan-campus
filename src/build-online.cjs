// Optional network entry. The verified offline index and all Sculta sources stay untouched.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto'),build=require('esbuild');
const src=__dirname,root=path.dirname(src),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const realRoot=fs.realpathSync(root);
const withinRoot=p=>p===realRoot||p.startsWith(realRoot+path.sep);
function destination(name){
 if(path.isAbsolute(name)||name.split(/[\\/]/).some(p=>!p||p==='.'||p==='..'))throw Error('Unsafe output path');
 const dest=path.resolve(root,name),relative=path.relative(root,dest);
 if(relative==='..'||relative.startsWith('..'+path.sep)||path.isAbsolute(relative))throw Error('Output path escapes repository');
 // Validate existing ancestors before mkdir, including sibling-prefix and link escapes.
 let current=root;
 for(const part of relative.split(path.sep)){
  current=path.join(current,part);const stat=fs.lstatSync(current,{throwIfNoEntry:false});if(!stat)continue;
  if(stat.isSymbolicLink()||!withinRoot(fs.realpathSync(current)))throw Error('Output path escapes repository');
 }
 return dest;
}
function inputPath(name){
 const file=destination(name);
 if(!fs.existsSync(file)||!withinRoot(fs.realpathSync(file)))throw Error('Input path escapes repository');
 return file;
}
const json=name=>JSON.parse(fs.readFileSync(inputPath('src/'+name),'utf8'));
const views=json('views.json').views,models=json('model-map.json').models,previews=json('preview-map.json'),camera=json('camera-map.json');
if(!camera.complete||camera.view_count!==views.length||camera.captures.length!==views.length)throw Error('Incomplete actual-camera mapping');
 for(const name of ['viewer.js','visual-lighting.mjs','template.html'])
  if(camera.display_sources?.[name]!==hash(fs.readFileSync(inputPath('src/'+name))))throw Error('Display source changed; regenerate actual-camera PNGs: '+name);
const outputs=new Map,assetPaths={},assetProofs={},picPaths={},viewPaths={},modelProof=[],pngProof=[];
const legacy=require(inputPath('src/build-history-online.cjs'))({inputPath,hash});
for(const [name,bytes]of legacy.outputs)outputs.set(name,bytes);
for(const name of [...new Set(views.map(v=>v[6]||'Campus'))]){
 if(!/^[A-Za-z][A-Za-z0-9]*$/.test(name))throw Error('Unsafe model name');
 const row=models.find(m=>m.model==='models/'+name+'.glb');if(!row)throw Error('Missing Sculta model: '+name);
 const bytes=fs.readFileSync(inputPath(row.model));if(hash(bytes)!==row.model_sha256)throw Error('Changed Sculta model: '+name);
 const packed=z.gzipSync(bytes,{level:7}),output='web-assets/'+name+'.glb.gz';
 if(!z.gunzipSync(packed).equals(bytes))throw Error('Compression changed geometry');
 outputs.set(output,packed);assetPaths[name]=output;
 assetProofs[name]={bytes:bytes.length,sha256:row.model_sha256,packed_bytes:packed.length,packed_sha256:hash(packed)};
 modelProof.push({name,output,bytes:packed.length,sha256:hash(packed),model_bytes:bytes.length,model_sha256:row.model_sha256});
}
for(const row of previews){
 const output='src/'+row.output,bytes=fs.readFileSync(inputPath(output));
 if(hash(bytes)!==row.sha256)throw Error('Changed preset: '+row.key);
 picPaths[row.key]=output;
}
const seen=new Set;
for(const row of camera.captures){
 if(seen.has(row.index)||!views[row.index]||row.title!==views[row.index][0]||row.model!==(views[row.index][6]||'Campus'))throw Error('Camera/view mismatch');seen.add(row.index);
 if(!/^[A-Za-z0-9.-]+\.png$/.test(row.output))throw Error('Unsafe PNG name');
 const output='src/view-previews/'+row.output,bytes=fs.readFileSync(inputPath(output));
 const model=models.find(m=>m.model==='models/'+row.model+'.glb');
 if(hash(bytes)!==row.output_sha256||!model||row.source_sha256!==model.model_sha256)throw Error('Stale actual-camera PNG');
 viewPaths[row.index]=output;pngProof.push({index:row.index,output,sha256:row.output_sha256,model_sha256:row.source_sha256});
}
for(const name of ['online-assets.mjs','online-keyboard.js'])inputPath('src/'+name);
let viewer="import {createOnlineAssetStore} from './online-assets.mjs';\nimport {installOnlineKeyboard} from './online-keyboard.js';\n"+fs.readFileSync(inputPath('src/viewer.js'),'utf8');
function replaceOnce(old,value){if(viewer.split(old).length!==2)throw Error('Viewer contract changed: '+old.slice(0,45));viewer=viewer.replace(old,value);}
const preload=`const onlineAssets=createOnlineAssetStore({paths:assets,proofs:onlineData.modelProofs,urls,decode:gunzipSync,
 onState:(name,state)=>{if(name===asset()){sr.assetLoad=state.phase;sr.assetError=state.error}}});
const preload=name=>onlineAssets.preload(name);
`;
replaceOnce('function attach(name){',preload+'function attach(name){');
replaceOnce('async function read(name){','async function read(name){\n await preload(name);');
replaceOnce(' })());\n return cache.get(name)',` })().catch(error=>{
  cache.delete(name);onlineAssets.invalidate(name);throw error
 }));
 return cache.get(name)`);
replaceOnce("'data:image/png;base64,'+(viewpics[current]||pics[v[5]])","(viewpics[current]||pics[v[5]])");
replaceOnce("$('photos').hidden=!showImage();","$('photos').hidden=!(showImage()||activeAsset!==name);");
replaceOnce('async function jump(i){',`function onlinePhotoError(){
 const image=$('photo'),v=info(),preset=pics[v[5]];
 if(preset&&image.getAttribute('src')!==preset){
  sr.viewImage='preset-fallback';image.src=preset;
  status.textContent='当前机位图未载入，显示预设图（不作为当前机位证据）。';
 }else{
  sr.viewImage='unavailable';image.alt=v[0]+' · 图集资源未载入';
  status.textContent='图集资源未载入，请检查网络或下载当前 GLB。';
 }
}
$('photo').onerror=onlinePhotoError;
async function jump(i){`);
replaceOnce("$('download').href=attach(name).url;","$('download').href='models/'+name+'.glb';");
replaceOnce('try{\n  if(!renderer)init();',"try{\n  if(!renderer)init();\n  await preload(name);if(token!==seq)return;\n  $('download').href=attach(name).url;");
replaceOnce('sourceInfo:async()=>{','sourceInfo:async()=>{\n  const sourceName=asset();await preload(sourceName);');
replaceOnce('const b=await attach(asset()).blob.arrayBuffer()','const b=await attach(sourceName).blob.arrayBuffer()');
replaceOnce("sr.fallback='true';jump(current);","sr.fallback='true';sr.loadError=e?.message||'Three-dimensional view unavailable';jump(current);");
replaceOnce("status.textContent='当前使用离线图集，可浏览、缩放和下载。用 Chrome 或 Edge 打开可重试三维。'",`const error=e?.message||'';
 const reason=/timed out/.test(error)?'网络响应超时':/checksum|size|GLB/.test(error)?'模型文件校验失败':/HTTP/.test(error)?'模型下载失败':'三维显示暂不可用';
 status.textContent=reason+'，已显示图集。点击「三维漫游」可重试，也可下载当前模型。'`);
replaceOnce("if(!loaded)status.textContent='正在载入离线三维模型，可先看图集。';","if(!loaded)status.textContent='正在载入三维模型，可先看图集。';");
replaceOnce('loaded=true;activeAsset=name;',"sr.fallback='false';sr.loadError='';loaded=true;activeAsset=name;");
replaceOnce('status.textContent=v[4];setupCamera();vis()','status.textContent=v[4];setupCamera();vis();return token');
replaceOnce('await jump(5);if(lite||current!==5||!loaded)return;',"const tourSequence=await jump(5);if(tourSequence!==seq||lite||current!==5||!loaded||activeAsset!==asset())return;");
const oldKeyboard=`addEventListener('keydown',e=>{
 if(e.key==='Escape'){panel();document.body.classList.remove('quiet');if(touring)jump(1);return}
 if(['INPUT','SELECT'].includes(e.target.tagName))return;
 if(e.key==='0')jump(0);if(e.key==='ArrowRight')jump(current+1);if(e.key==='ArrowLeft')jump(current-1);if(e.code==='KeyH')document.body.classList.toggle('quiet')
});`;
replaceOnce(oldKeyboard,`installOnlineKeyboard({jump,getCurrent:()=>current,isTouring:()=>touring,closePanels:()=>panel(),
 restoreInterface:()=>document.body.classList.remove('quiet'),toggleInterface:()=>document.body.classList.toggle('quiet')});`);
const bundle=build.buildSync({absWorkingDir:src,stdin:{contents:viewer,resolveDir:src,sourcefile:'online-viewer.js',loader:'js'},
 define:{__roofcam__:JSON.stringify(json('roof_fit.json').viewer),__gatecam__:JSON.stringify(json('gate_fit.json').viewer)},
 // Keep shader string values intact, but encode multiline literals as escaped strings.
 // The generated file then meets the same whitespace checks as maintained sources.
 bundle:true,format:'iife',write:false,minify:true,legalComments:'inline',target:'es2020',
 supported:{'template-literal':false}}).outputFiles[0].text;
const bundleBytes=Buffer.from(bundle),bundleOutput='web-assets/viewer-'+hash(bundleBytes)+'.js';
// Keep the maintenance alias; returning browsers request immutable content-addressed bytes.
outputs.set('web-assets/viewer.js',bundleBytes);
outputs.set(bundleOutput,bundleBytes);
let html=fs.readFileSync(inputPath('src/template.html'),'utf8');
const mobileCSS=fs.readFileSync(inputPath('src/online-mobile.css'));
if(html.split('</style>').length!==2)throw Error('Viewer style contract changed');
html=html.replace('</style>','\n'+mobileCSS.toString('utf8')+'\n</style>');
const data={assets:assetPaths,modelProofs:assetProofs,pics:picPaths,viewpics:viewPaths,routes:json('routes.json')};
html=html.replace('const assets=__assets__,pics=__pics__,viewpics=__viewpics__,routes=__routes__;','const onlineData='+JSON.stringify(data)+';const assets=onlineData.assets,pics=onlineData.pics,viewpics=onlineData.viewpics,routes=onlineData.routes;')
 .replace('<script>__js__</script>','<script src="'+bundleOutput+'" defer></script>')
 .replace('src="data:image/png;base64,__crest__"','src="src/previews/Emblem.png"')
 .replace('src="data:image/png;base64,__cover__"','src="src/previews/Block.png"')
 .replace('离线页面内置 Sculta 导出的模型与图集。','网络入口按需加载 Sculta 模型与图集；离线单文件保留于 index.html。');
const historyHref='href="history/ChangdeZhilanSchoolViewer.html"';
if(html.split(historyHref).length!==2)throw Error('Historical link contract changed');
html=html.replace(historyHref,'href="history/site.html"');
if(/__(?:assets|pics|viewpics|routes|js|crest|cover)__/.test(html))throw Error('Unresolved network-entry placeholder');
html=html.replace(/\r\n/g,'\n').split('\n').map(s=>s.replace(/[ \t]+$/,'')).join('\n');
outputs.set('site.html',Buffer.from(html));
const manifest={version:14,runtime_revision:15,appearance_revision:18,entry:'site.html',view_count:views.length,model_count:modelProof.length,
 html_bytes:Buffer.byteLength(html),html_sha256:hash(Buffer.from(html)),bundle_output:bundleOutput,bundle_sha256:hash(bundleBytes),
 offline_html_sha256:hash(fs.readFileSync(inputPath('index.html'))),
 core_viewer_sha256:hash(fs.readFileSync(inputPath('src/viewer.js'))),
 online_modules:{assets_sha256:hash(fs.readFileSync(inputPath('src/online-assets.mjs'))),keyboard_sha256:hash(fs.readFileSync(inputPath('src/online-keyboard.js'))),mobile_css_sha256:hash(mobileCSS)},
 source_models:'unchanged Sculta GLBs; gzip payloads verified byte-for-byte',
 source_cameras:'unchanged core views initializer; network I/O, keyboard handling and tour-start ownership differ',
 runtime_integrity:'Compressed and decoded SHA-256 checked before parsing; bounded body size and 20000ms request deadline; failed requests permit retry',
 png_origin:'actual-camera PNGs recaptured from the current offline daylight viewer; GPU-dependent pixels',
 appearance_source_sha256:hash(fs.readFileSync(inputPath('src/visual-lighting.mjs'))),
 display_sources:camera.display_sources,models:modelProof,pngs:pngProof};
manifest.historical_companion={entry:legacy.manifest.entry,manifest:'history/web-assets/manifest.json',view_count:34,archive_sha256:legacy.manifest.archive_sha256};
outputs.set('web-assets/manifest.json',Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
if(process.argv.includes('--check')){
 for(const [name,bytes]of outputs)if(!fs.readFileSync(destination(name)).equals(bytes))throw Error('Network entry does not rebuild byte-for-byte: '+name);
 console.log('Verified network entry:',views.length,'views,',modelProof.length,'exact Sculta payloads,',manifest.html_bytes,'HTML bytes');
}else{
 for(const [name,bytes]of outputs){const dest=destination(name);fs.mkdirSync(path.dirname(dest),{recursive:true});
  if(!withinRoot(fs.realpathSync(path.dirname(dest))))throw Error('Output path escapes repository');
  destination(name);
  fs.writeFileSync(dest,bytes);
 }
 console.log('Built',manifest.html_bytes,'byte network entry; offline HTML and geometry unchanged');
}
