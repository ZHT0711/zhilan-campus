// Inspect public text and readable PNG/GLB/HTML metadata, without emitting sensitive values.
import {readFileSync,readdirSync,mkdirSync,writeFileSync} from 'node:fs';
import {dirname,join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {gunzipSync,inflateSync} from 'node:zlib';
const root=dirname(dirname(fileURLToPath(import.meta.url)));
const privatePattern=/(\u0073kowosy|(?<![A-Za-z0-9])[A-Z]:[\\/]|file:\/\/\/|\/(?:Users|home)\/[^\s/]+\/|github\u005fpat_|gh[pousr]_[A-Za-z0-9]{30}|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|\u0041gentMemory|\u0041gent\u8bb0\u5fc6\u5e93|Cookie\s*[:=]|Bearer\s+[A-Za-z0-9._-]{20})/i;
const seen=new Set,stats={text_files:0,glb_metadata:0,png_files:0,png_readable_chunks:0,embedded_resources:0,compressed_resources:0};
const hash=b=>createHash('sha256').update(b).digest('hex');
function inspectText(text,label){if(privatePattern.test(text))throw Error('Private content detected in '+label);}
function glb(bytes,label){
 if(bytes.length<20||bytes.toString('ascii',0,4)!=='glTF'||bytes.readUInt32LE(8)!==bytes.length)throw Error('Invalid GLB: '+label);
 const length=bytes.readUInt32LE(12);
 if(bytes.readUInt32LE(16)!==0x4e4f534a||20+length>bytes.length)throw Error('Invalid GLB JSON chunk: '+label);
 inspectText(bytes.toString('utf8',20,20+length),label+' metadata');stats.glb_metadata++;
}
function png(bytes,label){
 if(bytes.length<24||bytes.subarray(0,8).toString('hex')!=='89504e470d0a1a0a')throw Error('Invalid PNG: '+label);
 stats.png_files++;
 for(let p=8;p<bytes.length;){
  if(p+12>bytes.length)throw Error('Truncated PNG: '+label);
  const size=bytes.readUInt32BE(p),kind=bytes.toString('ascii',p+4,p+8);
  if(p+size+12>bytes.length)throw Error('Truncated PNG chunk: '+label);
  const data=bytes.subarray(p+8,p+8+size);let readable;
  if(kind==='tEXt'||kind==='eXIf')readable=data.toString('utf8');
  else if(kind==='zTXt'){
   const zero=data.indexOf(0);if(zero<0||data[zero+1]!==0)throw Error('Invalid zTXt: '+label);
   readable=data.subarray(0,zero).toString('utf8')+' '+inflateSync(data.subarray(zero+2),{maxOutputLength:1048576}).toString('utf8');
  }else if(kind==='iTXt'){
   const zero=data.indexOf(0);if(zero<0||zero+3>data.length)throw Error('Invalid iTXt: '+label);
   const languageEnd=data.indexOf(0,zero+3),translatedEnd=data.indexOf(0,languageEnd+1);
   if(languageEnd<0||translatedEnd<0)throw Error('Invalid iTXt fields: '+label);
   const value=data.subarray(translatedEnd+1);
   readable=data.subarray(0,zero).toString('utf8')+' '+data.subarray(zero+3,translatedEnd).toString('utf8')+' '+
    (data[zero+1]?inflateSync(value,{maxOutputLength:1048576}):value).toString('utf8');
  }
  if(readable!==undefined){inspectText(readable,label+' '+kind);stats.png_readable_chunks++;}
  p+=size+12;if(kind==='IEND')break;
 }
}
function binary(bytes,label){
 const digest=hash(bytes);if(seen.has(digest))return;seen.add(digest);
 if(bytes.subarray(0,4).toString('ascii')==='glTF')glb(bytes,label);
 else if(bytes.subarray(0,8).toString('hex')==='89504e470d0a1a0a')png(bytes,label);
 else throw Error('Unexpected embedded format: '+label);
}
function html(text,label){
 const assets=text.match(/const assets=(\{[\s\S]*?\}),pics=/);
 const pics=text.match(/,pics=(\{[\s\S]*?\}),(?:viewpics|routes)=/);
 const viewpics=text.match(/(?:const\s+|,)viewpics=(\{[\s\S]*?\}),routes=/);
 for(const [kind,match]of [['assets',assets],['pics',pics],['viewpics',viewpics]]){
  if(!match)continue;
  for(const [key,value]of Object.entries(JSON.parse(match[1]))){
   const bytes=Buffer.from(value,'base64');binary(kind==='assets'?gunzipSync(bytes):bytes,label+' '+kind+'/'+key);stats.embedded_resources++;
  }
 }
 for(const match of text.matchAll(/data:image\/png;base64,([A-Za-z0-9+/=]+)/g)){binary(Buffer.from(match[1],'base64'),label+' PNG');stats.embedded_resources++;}
 // The original 34-view page uses srcs=[gzip GLBs], rather than assets/pics.
 // Match only the short signature; a multi-megabyte repeated regex can overflow V8's stack.
 for(const match of text.matchAll(/["'](?:H4sI|iVBORw0KGgo|Z2xURg)/g)){
  const start=match.index+1,end=text.indexOf(text[match.index],start);
  if(end<0)throw Error('Unclosed inline resource: '+label);
  const encoded=text.slice(start,end);
  if(encoded.length<100||/[^A-Za-z0-9+/=]/.test(encoded))continue;
  const bytes=Buffer.from(encoded,'base64');
  binary(bytes[0]===31&&bytes[1]===139?gunzipSync(bytes):bytes,label+' inline resource');stats.embedded_resources++;
 }
}
function walk(dir){for(const entry of readdirSync(dir,{withFileTypes:true})){
 if(['.git','node_modules','.rebuild-check','.camera-capture','__pycache__'].includes(entry.name))continue;
 const path=join(dir,entry.name),label=relative(root,path).split('\\').join('/');
 if(entry.isSymbolicLink())throw Error('Public tree contains a link: '+label);
 if(entry.isDirectory()){walk(path);continue;}
 const bytes=readFileSync(path);
 if(/\.glb\.gz$/i.test(entry.name)){
  binary(gunzipSync(bytes,{maxOutputLength:268435456}),label+' decoded');stats.compressed_resources++;
 }
 else if(/\.(?:png|glb)$/i.test(entry.name))binary(bytes,label);
 else if(/\.(?:py|js|mjs|cjs|css|html|md|json|sculta|txt|yml|yaml)$/.test(entry.name)||['.gitignore','.gitattributes','.nojekyll'].includes(entry.name)){
  const text=bytes.toString('utf8');inspectText(text,label);stats.text_files++;
  if(entry.name.endsWith('.html'))html(text,label);
 }
}}
walk(root);
const result={passed:true,...stats,scope:'Public tree text plus readable PNG/GLB, decoded gzip GLBs and inline HTML resources',
 limitations:'Pattern-based inspection; not a guarantee against unknown encodings or sensitive information visible in pixels'};
mkdirSync(join(root,'.rebuild-check'),{recursive:true});
writeFileSync(join(root,'.rebuild-check/public.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
