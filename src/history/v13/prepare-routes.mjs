// Refresh the observation logs consumed by route_test.py from actual Sculta.
import {writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import {spawnSync} from 'node:child_process';
const dir=dirname(fileURLToPath(import.meta.url));
const target=process.argv[2]==='v12'?join(dir,'history/v12'):dir;
for(const name of ['Prototypes','Campus']){
 const run=spawnSync(process.execPath,[join(dir,'export.mjs'),name,'audit'],{cwd:target,encoding:'utf8',maxBuffer:16*1024*1024});
 if(run.status!==0)throw Error(run.stderr||run.stdout);
 writeFileSync(join(target,name+'.log'),run.stdout);console.log(name,run.stdout.split('\n')[0]);
}
