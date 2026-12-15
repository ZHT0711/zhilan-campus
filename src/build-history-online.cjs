// Companion network entry for the exact archived 34-view page, without changing its bytes.
const fs=require('node:fs'),z=require('node:zlib'),esbuild=require('esbuild');
module.exports=function buildHistory({inputPath,hash}){
 const original=fs.readFileSync(inputPath('history/ChangdeZhilanSchoolViewer.html'));
 const archiveSHA='243aaaf9e53184f46b6bf28292e2ca4d07ff07aba38a32adb662816165baf706';
 if(hash(original)!==archiveSHA)throw Error('Historical source changed; review before rebuilding network companion');
 const html=original.toString('utf8'),blocks=[];
 for(let pos=0;;){const start=html.indexOf('<script>',pos);if(start<0)break;
  const end=html.indexOf('</script>',start);if(end<0)throw Error('Unclosed archived script');
  blocks.push({start,end:end+9,code:html.slice(start+8,end)});pos=end+9;
 }
 if(blocks.length!==2)throw Error('Archived script layout changed');
 const prefix='const srcs=',source=blocks[0].code,finish=source.indexOf('];')+1;
 if(!source.startsWith(prefix)||finish<1)throw Error('Archived model table changed');
 const literal=source.slice(prefix.length,finish);
 // The source table contains only quoted base64; do not evaluate arbitrary source code.
 if(!/^\['[A-Za-z0-9+/=]+'(?:,'[A-Za-z0-9+/=]+')*\]$/.test(literal))throw Error('Unsafe archived model table');
 const encoded=JSON.parse(literal.replaceAll("'",'"'));
 if(encoded.length!==3)throw Error('Archived model count changed');
 const outputs=new Map,models=[],runtimePaths=[];
 for(let i=0;i<encoded.length;i++){
  const packed=Buffer.from(encoded[i],'base64'),bytes=z.gunzipSync(packed,{maxOutputLength:268435456});
  if(bytes.toString('ascii',0,4)!=='glTF'||bytes.readUInt32LE(8)!==bytes.length)throw Error('Invalid archived GLB');
  const name=['LegacyCampus','LegacyStudy','LegacyBanners'][i],output='history/web-assets/'+name+'.glb.gz';
  outputs.set(output,packed);
  const chunks=[];
  if(packed.length>4000000){
   for(let offset=0;offset<packed.length;offset+=3200000){
    const part=packed.subarray(offset,Math.min(offset+3200000,packed.length)),index=chunks.length;
    const partPath=output+'.part-'+String(index).padStart(2,'0')+'.bin';
    outputs.set(partPath,part);chunks.push({index,output:partPath,bytes:part.length,sha256:hash(part)});
   }
   if(!Buffer.concat(chunks.map(c=>outputs.get(c.output))).equals(packed))throw Error('Historical gzip chunk assembly changed bytes');
   runtimePaths.push(chunks.map(c=>c.output.slice('history/'.length)));
  }else runtimePaths.push('web-assets/'+name+'.glb.gz');
  models.push({index:i,name,output,gzip_bytes:packed.length,gzip_sha256:hash(packed),model_bytes:bytes.length,model_sha256:hash(bytes),chunks});
 }
 let script=blocks[1].code;
 const start=script.indexOf('Vi=[['),end=script.indexOf('],n0=',start);
 if(start<0||end<0)throw Error('Archived view table changed');
 const viewSource=script.slice(start+3,end+1);
 const tokens=viewSource.match(/"(?:\\.|[^"\\])*"|-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[\[\],]|\s+/g)||[];
 if(tokens.join('')!==viewSource)throw Error('Archived view table is not plain numeric/string data');
 const views=JSON.parse(tokens.map(t=>t.startsWith('-.')?'-0'+t.slice(1):t.startsWith('.')?'0'+t:t).join(''));
 if(views.length!==34||views.some(v=>v.length!==5||typeof v[0]!=='string'||v[1].length!==3||v[2].length!==3||!v[1].concat(v[2],[v[3]]).every(Number.isFinite)))throw Error('Invalid archived views');
 function once(old,value){if(script.split(old).length!==2)throw Error('Archived viewer contract changed');script=script.replace(old,value);}
 once('let e=atob(srcs[i]),t=new Uint8Array(e.length);for(let r=0;r<e.length;r++)t[r]=e.charCodeAt(r);let n=await new Response(new Blob([t]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();',
  'const paths=Array.isArray(srcs[i])?srcs[i]:[srcs[i]],pieces=await Promise.all(paths.map(async path=>{const response=await fetch(path);if(!response.ok)throw Error("Historical model HTTP "+response.status);return new Uint8Array(await response.arrayBuffer())})),bytes=new Uint8Array(pieces.reduce((size,part)=>size+part.length,0));let offset=0;for(const part of pieces){bytes.set(part,offset);offset+=part.length}let n=bytes[0]===31&&bytes[1]===139?await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer():bytes.buffer;if(new DataView(n).getUint32(0,true)!==0x46546c67)throw Error("Not an archived GLB");const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",n)),value=>value.toString(16).padStart(2,"0")).join("");if(digest!==legacyModelHashes[i])throw Error("Historical model checksum mismatch");');
 once('o0().catch',`Object.defineProperty(window,'__legacyCapture',{get:()=>({
  ready:Ju&&Ye('waiting').hidden&&(+document.body.dataset.frame||0)>0,
  index:je,view_count:Vi.length,frame:+document.body.dataset.frame||0,
  calls:Xt?.info?.render?.calls||0,eye:At?.position?.toArray(),target:ft?.target?.toArray(),
  fov:At?.fov,title:Vi[je]?.[0],model:gt?1:0
 })});o0().catch`);
 const bundle=esbuild.transformSync(script,{minify:true,legalComments:'inline',target:'es2020',supported:{'template-literal':false}}).code;
 outputs.set('history/web-assets/viewer.js',Buffer.from(bundle));
 let page=html.slice(0,blocks[0].start)+'<script>const srcs='+JSON.stringify(runtimePaths)+';</script><script>const legacyModelHashes='+JSON.stringify(models.map(m=>m.model_sha256))+';</script>'+html.slice(blocks[0].end,blocks[1].start)+
  '<script src="web-assets/viewer.js" defer></script>'+html.slice(blocks[1].end);
 page=page.replace('<title>常德芷兰实验学校 · 本部建筑图集</title>','<title>常德芷兰实验学校 · 历史34机位网络版</title>')
  .replace('柳叶大道本部　/　三维建筑图集','历史原版34机位　/　非当前校准模型')
  .replace('<h2>关于这座模型</h2>','<h2>关于这座历史模型</h2><p>本页按需读取原版模型，保留原34个机位与渲染逻辑；不代表当前校准版。旧本部模型压缩约12.4MB，分块并行加载后按原字节拼接；三维初始化仍受网速与设备影响。</p><a href="../site.html">返回当前75机位 ↗</a><br><a href="ChangdeZhilanSchoolViewer.html" download>下载原版离线文件（原字节）</a>');
 page=page.replace(/\r\n/g,'\n').split('\n').map(s=>s.replace(/[ \t]+$/,'')).join('\n');
 outputs.set('history/site.html',Buffer.from(page));
 const manifest={kind:'archived-34-view-network-companion',entry:'history/site.html',archive:'history/ChangdeZhilanSchoolViewer.html',archive_sha256:archiveSHA,
  view_count:34,html_bytes:Buffer.byteLength(page),html_sha256:hash(Buffer.from(page)),bundle_sha256:hash(Buffer.from(bundle)),
  original_viewer_sha256:hash(Buffer.from(blocks[1].code)),view_source_sha256:hash(Buffer.from(viewSource)),views,models,
  provenance:'Exact gzip/GLB payloads extracted from original archived page; historical legacy meshes, not newly generated Sculta geometry',
  changes:'Only model I/O, read-only capture hook and clearly labelled network/archive links; original model bytes, camera table and rendering operations retained',
  runtime_integrity:'Each decoded GLB SHA-256 must equal the original archived model hash embedded in HTML before parsing or rendering',
  limitations:'Small document loading is not proof of completed 12.4MB model transfer or real-world accuracy; verify actual render readiness separately'};
 outputs.set('history/web-assets/manifest.json',Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
 return {outputs,manifest};
};
