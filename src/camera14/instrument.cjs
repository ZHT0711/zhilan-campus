// No files written; input/output JSON protocol. Uses installed esbuild/three.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),build=require('esbuild');
const req=JSON.parse(fs.readFileSync(0,'utf8'));
const source=fs.readFileSync(req.source,'utf8'),hook=fs.readFileSync(path.join(__dirname,'capture-hook.js'),'utf8');
const define={};
for(const [macro,file] of [['__roofcam__','roof_fit.json'],['__gatecam__','gate_fit.json']]) {
 if(source.includes(macro))define[macro]=JSON.stringify(JSON.parse(fs.readFileSync(path.join(path.dirname(req.source),file),'utf8')).viewer);
}
const options={absWorkingDir:path.dirname(req.source),nodePaths:(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean),
 stdin:{contents:source+'\n'+hook,resolveDir:path.dirname(req.source),sourcefile:'capture-viewer.js',loader:'js'},
 define,bundle:true,format:'iife',write:false,minify:true,legalComments:'inline',target:'es2020'};
const original=build.buildSync({...options,stdin:{...options.stdin,contents:source}}).outputFiles[0].text;
const marker='renderer.render(scene,cam);';
if(source.split(marker).length!==2)throw Error('Expected one render completion marker; apply readonly patch in parent viewer');
const mark=marker+"sr.captureSequence=String(seq);sr.captureModel=asset();sr.captureCamera=JSON.stringify([...cam.position.toArray(),...orbit.target.toArray(),cam.fov,cam.aspect]);";
const instrumented=build.buildSync({...options,stdin:{...options.stdin,contents:source.replace(marker,mark)+'\n'+hook}}).outputFiles[0].text;
process.stdout.write(JSON.stringify({original,instrumented,source_sha256:crypto.createHash('sha256').update(source).digest('hex')}));
