// Refresh route observations from actual Sculta; optional scratch output leaves sources immutable.
import {readFileSync,writeFileSync,mkdirSync,existsSync,realpathSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join,resolve,sep} from 'node:path';
import {spawnSync} from 'node:child_process';
const dir=dirname(fileURLToPath(import.meta.url)),root=dirname(dir);
const args=process.argv.slice(2);
let version='';
if(['v12','v13'].includes(args[0]))version=args.shift();
const source=version?join(dir,'history',version):dir;
let target=source;
if(args.length){
 if(args.length!==2||args[0]!=='--output')throw Error('Usage: prepare-routes.mjs [v12|v13] [--output .rebuild-check/subdir]');
 const scratch=join(root,'.rebuild-check');
 target=resolve(args[1]);
 if(!target.startsWith(scratch+sep))throw Error('Scratch route output must stay under .rebuild-check');
 mkdirSync(target,{recursive:true});
 if(!realpathSync(target).startsWith(realpathSync(scratch)+sep))throw Error('Scratch route output escapes through a link');
 for(const name of ['Prototypes.sculta','Campus.sculta','route_test.py','route_support.py','rear_stair_probes.py','routes.expected.json']){
  const file=join(source,name);
  if(existsSync(file))writeFileSync(join(target,name),readFileSync(file));
  else if(name!=='rear_stair_probes.py')throw Error('Missing route input: '+name);
 }
}
for(const name of ['Prototypes','Campus']){
 const run=spawnSync(process.execPath,[join(dir,'export.mjs'),name,'audit'],{cwd:target,encoding:'utf8',maxBuffer:16*1024*1024});
 if(run.status!==0)throw Error(run.stderr||run.stdout);
 writeFileSync(join(target,name+'.log'),run.stdout);console.log(name,run.stdout.split('\n')[0]);
}
