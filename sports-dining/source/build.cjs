const fs=require('fs'),path=require('path'),z=require('zlib'),crypto=require('crypto');
const src=__dirname,root=path.dirname(src),read=p=>fs.readFileSync(path.join(root,p)),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const js=require('esbuild').buildSync({entryPoints:[path.join(src,'viewer.js')],bundle:true,write:false,format:'iife',target:'es2020',legalComments:'inline',nodePaths:(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean),minify:true}).outputFiles[0].text;
const data={};for(const a of ['Field','Stand','Gym','Hall','Kitchen','Campus']){
 const check=JSON.parse(read('checks/'+a+'.json')),glb=read('models/'+a+'.glb');
 if(check.sha256!==hash(glb)||check.sourceSHA256!==hash(read('source/'+a+'.sculta')))throw Error('需复导 '+a);
 data[a]={file:z.gzipSync(glb,{level:8}).toString('base64'),pic:read('previews/'+a+'.png').toString('base64'),n:check.entities};
}
const lic=fs.readFileSync(path.resolve(path.dirname(require.resolve('three')),'../LICENSE'),'utf8');
const raw=read('source/view.html').toString().replace('__DATA__',()=>JSON.stringify(data)).replace('__SCRIPT__',()=>js).replace('</head>',()=>'<!--'+lic+'--></head>');
const html=raw.split(String.fromCharCode(10)).map(line=>line.trimEnd()).join(String.fromCharCode(10));
fs.writeFileSync(path.join(root,'index.html'),html);console.log('HTML bytes',Buffer.byteLength(html));
