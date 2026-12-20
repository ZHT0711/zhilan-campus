const fs=require('fs'),build=require('esbuild'),z=require('zlib'),path=require('path'),crypto=require('crypto'),vm=require('vm');

const source=__dirname,root=path.dirname(source);
const js=build.buildSync({absWorkingDir:__dirname,define:{__roofcam__:JSON.stringify(JSON.parse(fs.readFileSync(path.join(source,'roof_fit.json'),'utf8')).viewer),__gatecam__:JSON.stringify(JSON.parse(fs.readFileSync(path.join(source,'gate_fit.json'),'utf8')).viewer)},nodePaths:(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean),entryPoints:['viewer.js'],bundle:true,format:'iife',write:false,minify:true,legalComments:'inline',target:'es2020'}).outputFiles[0].text;
const assets={},pics={};
for(const a of ['FourStairs','RearStairs']){assets[a]=z.gzipSync(fs.readFileSync(path.join(root,'models',a+'.glb')),{level:7}).toString('base64');pics[a]=fs.readFileSync(path.join(source,'previews',a+'.png')).toString('base64');}
for(const a of ['Campus','Block','North','Gate','Annex','Tablet','Route','Circuit','DiningOpen','StudyOpen','ShopOpen','Gallery','Dining'])assets[a]=z.gzipSync(fs.readFileSync(path.join(root,'models',a+'.glb')),{level:7}).toString('base64');
for(const a of ['GymOpen','GymRoof','DiningDetail','DiningCeiling14','StandBase','FrontStairDetail'])assets[a]=z.gzipSync(fs.readFileSync(path.join(root,'models',a+'.glb')),{level:7}).toString('base64');
for(const a of ['Campus','Pond','Poet','Yard','North','Court','Block','Bridges','West','Office','Library','Chengyun','Gym','Gate','GateIso','Fold','Soffit','Emblem','Title','Annex','Tablet','Water','Pavilion','Dorm','Track','Main','Plan','Route','StudyOpen','Dining','DiningOpen','Gallery','ShopOpen','Bridge','Stairs','Corridor','Circuit','Stand','NorthCourt','Auxiliary'])pics[a]=fs.readFileSync(path.join(source,'previews',a+'.png')).toString('base64');
for(const a of ['GymOpen','GymRoof','DiningDetail','DiningCeiling14','StandBase','FrontStairDetail'])pics[a]=fs.readFileSync(path.join(source,'previews',a+'.png')).toString('base64');
const viewpics={},captureDir=path.join(__dirname,'view-previews'),captureMap=path.join(captureDir,'camera-map.json');
const viewArray=fs.readFileSync(path.join(source,'viewer.js'),'utf8').match(/const views=(\[[\s\S]*?\n\]);/);
if(!viewArray)throw Error('Missing view array');
const viewCount=vm.runInNewContext(viewArray[1],{__roofcam__:JSON.parse(fs.readFileSync(path.join(source,'roof_fit.json'),'utf8')).viewer,__gatecam__:JSON.parse(fs.readFileSync(path.join(source,'gate_fit.json'),'utf8')).viewer}).length;
if(process.env.ZHILAN_BOOTSTRAP!=='1'&&fs.existsSync(captureMap)){
 const map=JSON.parse(fs.readFileSync(captureMap,'utf8')),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
 if(!map.complete||map.view_count!==viewCount||map.captures.length!==viewCount)throw Error('Incomplete camera captures');
 const normalizedJS=js.replace(/\r\n/g,'\n').split('\n').map(s=>s.replace(/[ \t]+$/,'')).join('\n').trim();
 if(hash(Buffer.from(normalizedJS))!==map.input_viewer_bundle_sha256)throw Error('Display changed; regenerate actual-camera captures');
 for(const r of map.captures){
  if(path.basename(r.output)!==r.output||r.index<0||r.index>=viewCount||viewpics[r.index])throw Error('Invalid camera mapping');
  const b=fs.readFileSync(path.join(captureDir,r.output));
  if(hash(b)!==r.output_sha256||hash(z.gunzipSync(Buffer.from(assets[r.model],'base64')))!==r.source_sha256)throw Error('Stale camera capture');
  viewpics[r.index]=b.toString('base64');
 }
}
const route=JSON.parse(fs.readFileSync(path.join(source,'routes.json'),'utf8'));
if(route.errors.length)throw new Error('Route check failed');
const lic=fs.readFileSync(path.join(path.dirname(require.resolve('three')),'..','LICENSE'),'utf8');
let html=fs.readFileSync(path.join(source,'template.html'),'utf8').replace('__crest__',()=>fs.readFileSync(path.join(source,'previews/Emblem.png')).toString('base64')).replace('__assets__',()=>JSON.stringify(assets)).replace('__routes__',()=>JSON.stringify(route)).replace('__cover__',()=>pics.Block).replace('__pics__',()=>JSON.stringify(pics)).replace('__viewpics__',()=>JSON.stringify(viewpics)).replace('__js__',()=>js).replace('</head>',()=>'<!--'+lic+'--></head>');
html=html.replace(/\r\n/g,'\n').split('\n').map(s=>s.replace(/[ \t]+$/,'')).join('\n');
if(process.env.ZHILAN_NORMALIZE_HTML==='1')html=html.replace(/\r\n/g,'\n').split('\n').map(s=>s.replace(/[ \t]+$/,'')).join('\n');
fs.writeFileSync(process.env.ZHILAN_HTML_OUTPUT||path.join(root,'index.html'),html);
console.log(Buffer.byteLength(html));
