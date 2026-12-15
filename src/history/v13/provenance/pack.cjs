const fs=require('fs'),build=require('esbuild'),z=require('zlib'),path=require('path');
process.chdir(__dirname);
const js=build.buildSync({absWorkingDir:__dirname,define:{__roofcam__:JSON.stringify(JSON.parse(fs.readFileSync('roof_fit.json','utf8')).viewer),__gatecam__:JSON.stringify(JSON.parse(fs.readFileSync('gate_fit.json','utf8')).viewer)},nodePaths:(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean),entryPoints:['viewer.js'],bundle:true,format:'iife',write:false,minify:true,legalComments:'inline',target:'es2020'}).outputFiles[0].text;
const assets={},pics={};
for(const a of ['FourStairs','RearStairs']){assets[a]=z.gzipSync(fs.readFileSync(a+'.glb'),{level:7}).toString('base64');pics[a]=fs.readFileSync('web'+a+'.png').toString('base64');}
for(const a of ['Campus','Block','North','Gate','Annex','Tablet','Route','Circuit','DiningOpen','StudyOpen','ShopOpen','Gallery','Dining'])assets[a]=z.gzipSync(fs.readFileSync(a+'.glb'),{level:7}).toString('base64');
for(const a of ['Campus','Pond','Poet','Yard','North','Court','Block','Bridges','West','Office','Library','Chengyun','Gym','Gate','GateIso','Fold','Soffit','Emblem','Title','Annex','Tablet','Water','Pavilion','Dorm','Track','Main','Plan','Route','StudyOpen','Dining','DiningOpen','Gallery','ShopOpen','Bridge','Stairs','Corridor','Circuit','Stand','NorthCourt','Auxiliary'])pics[a]=fs.readFileSync('web'+a+'.png').toString('base64');
const route=JSON.parse(fs.readFileSync('routes.json','utf8'));
if(route.errors.length)throw new Error('Route check failed');
const lic=fs.readFileSync(path.join(path.dirname(require.resolve('three')),'..','LICENSE'),'utf8');
let html=fs.readFileSync('template.html','utf8').replace('__crest__',()=>fs.readFileSync('webEmblem.png').toString('base64')).replace('__assets__',()=>JSON.stringify(assets)).replace('__routes__',()=>JSON.stringify(route)).replace('__cover__',()=>pics.Block).replace('__pics__',()=>JSON.stringify(pics)).replace('__js__',()=>js).replace('</head>',()=>'<!--'+lic+'--></head>');
fs.writeFileSync('ChangdeZhilanSchoolViewer.html',html);
console.log(Buffer.byteLength(html));
